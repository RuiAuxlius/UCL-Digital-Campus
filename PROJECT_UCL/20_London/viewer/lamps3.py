"""Bake the London and Stratford light fields from the per-scene lighting list.

Usage from 20_London:
    ../../.venv/bin/python -B viewer/lamps3.py logs/Rain17.json /tmp/ucl-lamps
No bpy or complete scene required. For additional structural occlusion:
    ../../.venv/bin/python -B viewer/lamps3.py logs/Rain17.json /tmp/ucl-lamps --check --walls /path/to/matching/scene.ucl
Use a UCL444V1 triangle export from the same version. The optional wall pass
compiles the headless, single-thread C++ part of lamps3.hpp in a temporary
directory. It excludes small trim, transparent panes, foliage and luminous
panels, then casts three rays across each area light. A small indirect term
remains behind opaque faces. No GPU, window or changes to the scene file.

Default spacing is 1.65 × 1.65 × 1.05 m. --pitch and --vertical override it.
The coarse grid cannot resolve every narrow partition. Artist fixture labels
separate daylight sources from practical lights, and nearby walk heights
bound the storeys. These are approximations for an interactive display.
The camera tests in lamps3_check.json report local linear irradiance for a
horizontal test plane at eye height, excluding base sky and albedo.

Call once after assembling the Metal source, including material patches:
    from lamps3 import inject
    metal_source = inject(metal_source)
Include lamps3.hpp in the Objective-C++ renderer after gpu, Pass and B:
    Lamps3 lamps;
    lamps.load(folder); // looks for lamps3.ucl. Call after initialising gpu.
    lamps.quality(1);   // -1 disabled, 0 tetrahedral, 1 trilinear, 2 glossy
    lamps.gain(1.f);    // linear gain, clamped to 0–4
For each main pass call lamps.bind(encoder) before drawing geometry, and
lamps.bind(encoder,true) for a cheaper mirror pass. Buffers 8 through 10 are
reserved. Bind even on levels without lights. No shadow-pass calls needed.
No other renderer functions or files are modified.
"""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import re
import struct
import tempfile
from time import monotonic

HERE=Path(__file__).resolve().parent
MAGIC=b'UCLLUX03'
HEAD=struct.Struct('<8s6I8f')
assert HEAD.size==64
CELLS=4
SIDE=CELLS+1
N=SIDE**3
MAX_ENERGY=2.0625

# Skylights and glazing receive the global daylight setting. A shop display
# remains a practical light at night. Values between zero and one represent
# fixtures with both exterior and artificial fill, such as a lantern vault.
DAY=re.compile(r'daylight|skylight|sky bounce|roof *light|sky.*wash|light off the reveal|clerestory|high glass|(?:rear|high) glazing|diffuse window|windows?\b|leaded light|roof lantern|glass reveal')
SHOP=re.compile(r'display window|window • books|window table|reading lamp|shop window|shop display')
BORROWED=re.compile(r'court fill|top light|roof|dome|upper fill|vitreous|high window|garden door|court bounce|north light|glass court')
OPEN=re.compile(r'gate / warm|exterior|streetlight|garden • passage|outdoor|colonnade|sidewalk|pier light|court fill|hotel warm soffit|canopy|signboard|outward')
VOLUME=re.compile(r'vault|atrium|dome|great court|skylight|tall|auditorium|theatre|double.height|drama|nave|lantern|high glass|high bay|stage|balcony|apron')
STAIR=re.compile(r'stair|landing|ramp|spiral|escalator|stepped')

def light_type(label,group,colour):
    name=label.casefold()
    day=0.
    if SHOP.search(name):day=.05
    elif DAY.search(name):day=.96
    elif BORROWED.search(name):day=.62
    elif colour[2]>colour[0]+.06 and colour[1]>.8:day=.39
    exterior=bool(OPEN.search(name))
    # A display behind glass warms adjacent pavement. It does not turn
    # that pavement into the dry interior of the shop.
    room=.025 if exterior else .36 if SHOP.search(name) else .94
    if 'terrace' in group.casefold() and 'passage' not in group.casefold():room*=.54
    return day,room

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def nodes(*lengths):
    # Within a brick X is the fastest-changing index. Duplicate the outermost
    # ring so piecewise interpolation never has to fetch another brick.
    return np.stack(np.indices(lengths[::-1],dtype='i4')[::-1],axis=-1).reshape(-1,3)

class WallSampler:
    """Stream the archived structural geometry through one temporary CPU BVH.
    The acceleration structure is only used at generation time.
    """
    def __init__(self,path,meta,workdir):
        import ctypes as c
        import subprocess,sys
        path=Path(path).resolve()
        if not path.is_file():raise FileNotFoundError(path)
        shared=Path(workdir)/'lamp3visibility.dylib'
        cmd=['xcrun','clang++'] if sys.platform=='darwin' else [os.getenv('CXX','c++')]
        subprocess.run(cmd+['-std=c++17','-O3','-shared','-fPIC','-DUCL_LAMPS_BAKE',
                           '-x','c++','-include',str(HERE/'lamps3.hpp'),'/dev/null','-o',str(shared)],check=True)
        lib=self.lib=c.CDLL(str(shared))
        lib.lamp3Open.argtypes=[c.c_char_p,c.c_void_p,c.POINTER(c.c_uint64)]
        lib.lamp3Open.restype=c.c_void_p
        lib.lamp3Close.argtypes=[c.c_void_p]
        lib.lamp3Close.restype=None
        lib.lamp3Trace.argtypes=[c.c_void_p,c.c_void_p,c.c_void_p,c.c_void_p,c.c_size_t]
        lib.lamp3Trace.restype=None
        lamps=np.array([row[1]for row in meta.get('lighting',[])] or [[0,0,0]],'f4')
        bounds=np.array([lamps.min(axis=0)-31,lamps.max(axis=0)+31],'f4')
        num=c.c_uint64(0)
        self.ref=lib.lamp3Open(os.fsencode(path),bounds.ctypes.data,c.byref(num))
        if not self.ref:raise ValueError('Unable to parse geometry '+str(path))
        self.count=num.value
        self.path=path.name
        self.probes=self.filtered=0
        print('Occlusion •',self.count,'structural triangles from',path.name,flush=True)
    def close(self):
        if self.ref:self.lib.lamp3Close(self.ref)
        self.ref=None
    def weight(self,source,u,v,scatter,relative,energy):
        setup=np.asarray([*source,*u,*v,scatter],'f4')
        positions=np.ascontiguousarray(relative,dtype='f4')
        result=np.ascontiguousarray(energy.copy(),dtype='f4')
        self.lib.lamp3Trace(self.ref,setup.ctypes.data,positions.ctypes.data,result.ctypes.data,result.size)
        self.probes+=int(np.count_nonzero(energy>.00002))
        self.filtered+=int(np.count_nonzero(result<energy))
        return result
    def report(self):
        return dict(archive=self.path,structural_faces=self.count,probe_visits=self.probes,
                    attenuated=self.filtered,rays_per_probe=3)

class Fixtures:
    def __init__(self,meta,spacing):
        self.spacing=np.array(spacing,dtype='f4')
        # The theatre inserts aim these lamps at measured points in the local
        # stage. Keep the hot pool inside the designed full angle, with the
        # same soft feather as the Blender lamp and residual room bounce.
        self.spots={row[0]:(float(row[3]),float(row[4]))
                    for row in meta.get('theatre_cues',{}).get('lighting',())}
        self.offsets=nodes(SIDE,SIDE,SIDE)
        self.steps=np.asarray([p for walk in meta.get('routes',{}).values()
                               for p in walk if len(p)==3],dtype='f4').reshape(-1,3)
        self.levels=self.steps.copy()
        if self.levels.size:self.levels[:,2]-=1.62
        self.bricks={}
        self.stats=Counter()
        self.groups=Counter()
        self.rejected=[]
        self.walls=None
        self.sources=0

    def floor(self,q,t,w,h,label,zone,reach):
        # Infer broad storey boundaries from reviewed walk heights. The
        # envelopes below soften rather than cut stairs and multi-storey voids.
        tall=VOLUME.search(label+' '+zone)
        stair=STAIR.search(label+' '+zone)
        high=max(4.15,min(13.8 if tall else 7.3,
                 3.08+.53*math.sqrt(w*h)+(4.5 if tall else 0.)),q[2]-t[2]+.73)
        low=1.12 if h<1. or 'lamp' in label or 'reading' in label else 1.64
        preferred=max(low,min(high-.31,q[2]-t[2]+1.06))
        delta=q-self.levels
        limit=min(10.,max(4.6,.63*max(w,h)+3.1))
        available=(abs(delta[:,0])<limit)&(abs(delta[:,1])<limit)
        available&=(delta[:,2]>low)&(delta[:,2]<high)
        if not available.any():return q[2]-min(reach,high),False
        d=delta[available]
        # Combine height evidence. Repeated points near doors should not
        # outweigh the track running directly below a source.
        score=(d[:,0]*d[:,0]+d[:,1]*d[:,1])*.146+(d[:,2]-preferred)**2*(.054 if tall else .24)
        z=d[np.argmin(score),2]
        if stair:return q[2]-max(z+1.2,preferred),True
        return q[2]-z,True

    def add(self,entry):
        label,q,power,w,h,target,colour,zone=entry
        q=np.asarray(q,dtype='f4');t=np.asarray(target,dtype='f4')
        c=np.asarray(colour,dtype='f4')
        if q.shape!=(3,) or c.shape!=(3,) or t.shape!=(3,) or not np.isfinite([*q,*t,*c,w,h,power]).all():
            raise ValueError('Malformed light '+label)
        axis=t-q
        path=float(np.linalg.norm(axis))
        if path<.002 or power<=0 or w<=0 or h<=0:
            self.rejected.append(label)
            return
        axis/=path
        xy=math.hypot(axis[0],axis[1])
        side=np.array([-axis[1]/xy,axis[0]/xy,0],dtype='f4') if xy>.05 else np.array([1,0,0],dtype='f4')
        up=np.cross(axis,side)
        key=label.casefold()
        group=zone.casefold()
        day,room=light_type(label,zone,c)
        self.stats['day' if day>.8 else 'mixed' if day>.2 else 'practical']+=1
        self.groups[zone]+=1
        self.sources+=1
        area=max(.075,w*h)
        radius=min(23.,max(4.3,2.86+.416*math.sqrt(power)+.34*math.sqrt(area),1.17*path))
        if label in self.spots: radius=min(radius,max(7.,1.521*path))
        floor,known=self.floor(q,t,w,h,key,group,radius)
        if known:
            self.stats['storey_supported']+=1
            if axis[2]<-.58:
                # In a surveyed hall the fitting should illuminate the floor
                # even if the ceiling is high relative to the lamp wattage.
                radius=max(radius,min(22.,1.26*(float(q[2])-floor)+.53))
        if label in self.spots:floor=min(floor,float(t[2])-1.243)
        if axis[2]>.4:
            floor=max(floor,q[2]-1.38)
            roof=q[2]+min(radius,max(3.85,path+1.42))
        elif axis[2]<-.55:
            roof=q[2]+1.062
        else:
            floor=max(floor,q[2]-h*.48-2.5-max(0.,float(-axis[2])*path))
            roof=q[2]+max(1.98,h*.5+1.7)+max(0.,float(axis[2])*path)
        if room<.1:
            floor=min(floor,q[2]-4.62)
        # Bound the area source by a rounded box in the emitter's local axes.
        reach=np.abs(side)*(.5*w)+np.abs(up)*(.5*h)+radius
        lo=q-reach;hi=q+reach
        lo[2]=max(lo[2],floor-1.12);hi[2]=min(hi[2],roof+.46)
        span=self.spacing*CELLS
        begin=np.floor(lo/span).astype('i4')
        end=np.floor(hi/span).astype('i4')
        if np.max(end-begin)>128:raise ValueError('Unreasonable light reach')
        if (end<begin).any():
            self.rejected.append(label)
            self.sources-=1
            return
        index=begin+nodes(*(end-begin+1))
        delta=(index[:,None,:]*CELLS+self.offsets[None,:,:]).astype('f4')*self.spacing-q
        # Closed form for the squared distance to a rectangular source. Use
        # a finite power density near it, falling as solid angle times cosine.
        along=delta@axis
        du=np.maximum(0.,np.abs(delta@side)-w*.5)
        dv=np.maximum(0.,np.abs(delta@up)-h*.5)
        lateral=du*du+dv*dv
        d2=along*along+lateral
        dz=delta[:,:,2]+q[2]
        vertical=smooth(floor-1.02,floor+.10,dz)*(1.-smooth(roof-.79,roof+.04,dz))
        centre2=np.sum(delta*delta,axis=2)
        source_dist=np.sqrt(centre2+.075)
        facing=np.clip(along/source_dist,0.,1.)
        # A wall or roof behind the emitter receives very little direct light.
        # Directional daylight is more selective than practical fittings.
        cone=(.107-.085*day)+(.893+.085*day)*smooth(-.598,.755,along)
        cone*=.326+.674*np.sqrt(facing)
        if label in self.spots:
            full,blend=self.spots[label]
            rim=math.cos(math.radians(.5*full))
            core=rim+max(.06,min(1.,blend))*(1.-rim)
            # Sparse cells approximate the sub-grid footprint of the source.
            wide=np.linalg.norm(self.spacing)*.212/np.maximum(1.,source_dist)
            cone*=.026+.974*smooth(rim-.18*wide,core+.061*wide,facing)
            self.stats['spot']+=1
        fall=1.-smooth(radius*radius*.297,radius*radius,d2)
        tangent=(2.08+.128*math.sqrt(power)+np.maximum(0.,along)*.434)**2
        fall*=1.-smooth(tangent*.46,tangent*1.46,lateral)
        strength=(.0336*power)/(1.76+.36*area+d2*.69+centre2*.24)
        energy=strength*cone*fall*vertical
        good=energy.max(axis=1)>1.e-7
        if not good.any():
            self.rejected.append(label)
            self.sources-=1
            return
        index=index[good]
        energy=energy[good]
        if self.walls is not None:
            # Three representative rays across each area light. The residual
            # term accounts for diffuse interreflection in adjacent spaces.
            energy=self.walls.weight(q,side*min(1.47,.256*w),up*min(1.33,.28*h),
                                     .073-.045*day,delta[good],energy)
        incoming=-delta[good]/source_dist[good,:,None]
        direct=1./np.sqrt(1.+area*.13/np.maximum(.45,centre2[good]))
        signal=np.empty((*energy.shape,16),dtype='f4')
        # RGB and occupied-room confidence, then the first angular moments.
        # No hard limits on the number of emitters illuminating a cell.
        for k,mix in [(0,1.-day),(4,day)]:
            k0=8+k
            power_at=energy*mix
            rgb=power_at[:,:,None]*c
            y=rgb@np.array([.2126,.7152,.0722],dtype='f4')
            signal[:,:,k:k+3]=rgb
            signal[:,:,k+3]=power_at*room
            signal[:,:,k0:k0+3]=incoming*(y*direct)[:,:,None]
            signal[:,:,k0+3]=y
        for idx,s in zip(map(tuple,index),signal):
            value=self.bricks.get(idx)
            if value is None:self.bricks[idx]=s.copy()
            else:value+=s

    @staticmethod
    def quantize(chunk):
        # The two energy lobes are hue-preserving, smoothly shoulder-compressed
        # and then square-root coded to keep low light gradients above one LSB.
        encoded=np.zeros(chunk.shape,'u1')
        occupied=chunk[:,:,3]+chunk[:,:,7]
        mask=1.-np.exp(-3.28*occupied)
        encoded[:,:,3]=np.rint(255.*mask)
        encoded[:,:,7]=np.rint(255.*np.minimum(1.,.76*occupied))
        for k in (0,4):
            off=8+k
            tint=chunk[:,:,k:k+3]
            primary=tint.max(axis=2)
            v=tint/(MAX_ENERGY+primary[:,:,None])
            encoded[:,:,k:k+3]=np.rint(255.*np.sqrt(np.clip(v,0.,1.)))
            den=np.maximum(.014,chunk[:,:,off+3])
            vec=chunk[:,:,off:off+3]/den[:,:,None]
            encoded[:,:,off:off+3]=np.rint(127.*np.clip(vec,-1.,1.)).astype('i1').view('u1')
            encoded[:,:,off+3]=np.rint(127.*np.minimum(1.,primary))
        return encoded

    def save(self,path,meta):
        indices=np.array(sorted(self.bricks.keys()),dtype='i4').reshape(-1,3)
        if not len(indices):
            indices=np.zeros((1,3),'i4')
            self.bricks[0,0,0]=np.zeros((N,16),'f4')
        origin=indices.min(axis=0)
        shape=indices.max(axis=0)-origin+1
        if np.prod(shape.astype('i8'))>32000000:raise ValueError('Sparse bounds too large')
        world=origin*self.spacing*CELLS
        table=np.zeros(tuple(shape[::-1]),'<u4')
        n=0
        with path.open('wb') as out:
            base=HEAD.size+table.nbytes
            out.seek(base)
            for i in range(0,len(indices),192):
                rows=indices[i:i+192]
                chunk=np.stack([self.bricks[tuple(key)] for key in rows])
                data=self.quantize(chunk)
                keep=data[:,:,:8].any(axis=(1,2))
                kept=rows[keep]-origin
                count=len(kept)
                if count:
                    table[tuple(kept[:,::-1].T)]=np.arange(n+1,n+count+1)
                    out.write(data[keep].tobytes())
                    n+=count
            out.seek(0)
            out.write(HEAD.pack(MAGIC,*shape,n,self.sources,1,*world,MAX_ENERGY,*np.reciprocal(self.spacing),0.))
            out.write(table.tobytes())
        return dict(scene=meta.get('name',''),scene_sha256=meta.get('sha256',''),format=MAGIC.decode(),
                    dimensions=shape.tolist(),spacing=self.spacing.tolist(),origin=world.tolist(),active=n,
                    bytes=path.stat().st_size,emitters=self.sources,statistics=dict(self.stats),
                    zones=dict(self.groups),rejected=self.rejected,
                    occlusion=self.walls.report() if self.walls is not None else None)

def build(src,directory,spacing=(1.65,1.65,1.05),walls=None):
    global np
    import numpy as np
    before=monotonic()
    meta=json.loads(Path(src).read_text())
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    if min(spacing)<.46 or max(spacing)>5.:raise ValueError('Spacing in metres must be 0.46 through 5')
    volume=Fixtures(meta,spacing)
    with tempfile.TemporaryDirectory(prefix='bake-',dir=directory) as tmp:
        if walls:volume.walls=WallSampler(walls,meta,tmp)
        try:
            for row in meta.get('lighting',[]):volume.add(row)
        finally:
            if volume.walls:volume.walls.close()
        path=Path(tmp)/'lamps3.ucl'
        stats=volume.save(path,meta)
        notes=path.with_suffix('.json')
        notes.write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
        os.replace(path,directory/path.name)
        os.replace(notes,directory/notes.name)
    print('Light field • %d emitters, %d zones, %d occupied bricks, %.2f MiB in %.2fs'%
          (stats['emitters'],len(stats['zones']),stats['active'],stats['bytes']/1048576,monotonic()-before))
    if stats['rejected']:print('Ignored',stats['rejected'][:15])
    return stats


def inject(source):
    """Extend the standard renderer or the assembled 19_Campus shader.

    This is a source transformation only. No input shader file is rewritten.
    Leave the renderer's material patches, old fixture declarations and camera
    struct intact but replace the camera-nearest additive light loop.
    """
    if '#define LAMP3_PARAMETERS' in source:return source
    def unique(text,before,after,n=1):
        if text.count(before)!=n:
            raise ValueError('lamps3 injection expected %d × %r, found %d'%(n,before,text.count(before)))
        return text.replace(before,after)
    import crossing15
    shader=crossing15.shader((HERE/'lamps3.metal').read_text())
    source=unique(source,'Buff light(Var o,',shader+'\nBuff light(Var o,LAMP3_PARAMETERS,')
    for start in ('fragment Buff opaque(','fragment half4 reflected('):
        pos=source.find(start)
        if pos<0:raise ValueError('Missing '+start)
        end=source.index('){',pos)
        head=source[pos:end]
        head=unique(head,'Var o[[stage_in]],','Var o[[stage_in]],LAMP3_BINDINGS,')
        source=source[:pos]+head+source[end:]
    source=unique(source,'light(o,','light(o,LAMP3_FORWARD,',2)
    a=source.index('Buff light(Var o,LAMP3_PARAMETERS,')
    b=source.index('fragment Buff opaque(',a)
    fn=source[a:b]
    if 'float3 localLight=0.' in fn:
        start=fn.index('float3 localLight=0.')
        stop=fn.index('if(m==17)',start)
        fn=fn[:start]+fn[stop:]
        fn=fn.replace('if(strength>.4&&dist<33.)wet*=1.-strength;','')
        fn=fn.replace('float indoor = clamp(fit.counts.y,0.,1.);','')
    line='if(dot(N,v)<0)N=-N;'
    fn=unique(fn,line,line+'\n    Lamp3Field localLamps=lamp3Gather(p,N,v,dist,u,LAMP3_FORWARD);')
    fn=fn.replace('if(season==8 && fit.counts.y<.5){','if(season==8){')
    if 'if(season==8){' in fn:
        fn=fn.replace('if(season==8){','if(season==8 && localLamps.indoor<.94f){')
        fn=fn.replace('float settle=smoothstep(.38,.89,N.z+.23*(fleck-.5));',
                      'float settle=smoothstep(.38,.89,N.z+.23*(fleck-.5))*(1.f-localLamps.indoor);')
    marker='c=haze(base*illumination+spec,dist,u);'
    fn=unique(fn,marker,'lamp3Apply(localLamps,m,u.mood.z,illumination,spec,wet);\n    arrival14(p,N,v,m,dist,localLamps,lamp3Fine,lamp3Grid.inverse.w,illumination,spec);\n    '+marker)
    return source[:a]+fn+source[b:]


class LampField:
    """Read-only CPU mirror of the program. Useful on machines without Metal."""
    def __init__(self,path):
        global np
        import numpy as np
        with open(path,'rb') as src:
            token,x,y,z,n,self.count,revision,*info=HEAD.unpack(src.read(HEAD.size))
            if token!=MAGIC or revision!=1:raise ValueError('Unknown lighting package')
            self.origin=np.array(info[:3])
            self.range=info[3]
            self.rate=np.array(info[4:7])
            self.table=np.fromfile(src,'<u4',count=x*y*z).reshape(z,y,x)
            self.bricks=np.fromfile(src,'u1').reshape(n,N,16)
        if int(self.table.max())!=n:raise ValueError('Invalid brick table')
        self.shape=np.array([x,y,z])
        self.number=n

    def sample(self,xyz,quality=1):
        pts=np.atleast_2d(xyz).astype(float)
        q=(pts-self.origin)*self.rate
        good=np.logical_and(q>=0,q<self.shape*4).all(axis=1)
        buffer=np.zeros((len(pts),16))
        if not good.any() or not self.number:return buffer
        grid=np.floor(q[good]).astype('i4')
        f=q[good]-grid
        ref=self.table[tuple((grid[:,::-1]//4).T)].astype('i4')-1
        valid=ref>=0
        ref=ref[valid]; grid=grid[valid];f=f[valid]
        if not len(ref):return buffer
        offset=np.array([1,5,25])
        start=(grid%4)@offset
        if quality>0:
            order=np.array([0,1,5,6,25,26,30,31])
            ix=start[:,None]+order
            scale=np.where(nodes(2,2,2)[None,:,:],f[:,None],1.-f[:,None]).prod(axis=2)
        else:
            rank=np.argsort(-f,axis=1,kind='stable')
            sorted_f=np.take_along_axis(f,rank,axis=1)
            scale=-np.diff(sorted_f,axis=1,prepend=1.,append=0.)
            ix=np.column_stack([start,start+offset[rank[:,0]],start+31-offset[rank[:,2]],start+31])
        v=self.bricks[ref[:,None],ix]
        rows=np.concatenate([v[:,:,:8].astype(float),v[:,:,8:].view('i1').astype(float)],axis=2)
        vals=(rows*scale[:,:,None]).sum(axis=1)
        vals[:,:8]/=255.
        vals[:,8:]/=127.
        vals[:,:3]=vals[:,:3]**2*self.range
        vals[:,4:7]=vals[:,4:7]**2*self.range
        buffer[np.flatnonzero(good)[valid]]=vals
        return buffer

    def light(self,xyz,normal=(0.,0.,1.),daylight=1.,quality=1):
        point=np.atleast_2d(xyz).astype(float)
        n=np.broadcast_to(np.asarray(normal),point.shape)
        values=self.sample(point+n*.216,quality)
        day=smooth(.038,.998,daylight)
        dark=1.-day
        art=values[:,:3]*((1.-dark)*np.array([.895,.884,.864])+dark*np.array([1.103,1.025,.893]))
        win=values[:,4:7]*((1.-dark)*np.array([.971,1.004,1.056])+dark*np.array([.027,.042,.083]))
        def diffuse(vec,index):
            if quality==0:return (.55+(.145 if index==0 else .113)*n[:,2:3])
            size=np.maximum(1.e-9,np.linalg.norm(vec,axis=1,keepdims=True))
            k=np.clip(size,0.,1.)
            dot=np.clip(np.sum(n*vec,axis=1,keepdims=True)/size,0.,1.)
            return .582*(1.-k)+(.286+.778*dot)*k
        flow=art*diffuse(values[:,8:11],0)+win*diffuse(values[:,12:15],1)
        return flow/(1.+.279*flow.max(axis=1,keepdims=True))

    def seams(self):
        # Interpolating a face from either side must reproduce the same grid
        # samples. Compare all duplicate RGB, room and sky fields as bytes.
        loc=np.argwhere(self.table>0)
        id0=self.table[tuple(loc.T)]-1
        worst=0;edges=0
        cube=nodes(SIDE,SIDE,SIDE)
        strides=(25,5,1)
        for dim in range(3):
            next_loc=loc.copy();next_loc[:,dim]+=1
            valid=next_loc[:,dim]<self.table.shape[dim]
            target=self.table[tuple(next_loc[valid].T)].astype('i4')-1
            a=id0[valid];b=target
            keep=b>=0
            low=np.flatnonzero(cube[:,2-dim]==0)
            high=low+CELLS*strides[dim]
            first=self.bricks[a[keep,None],high,:8]
            last=self.bricks[b[keep,None],low,:8]
            if first.size:worst=max(worst,int(np.max(np.abs(first.astype('i2')-last))))
            if (~keep).any():
                edge=self.bricks[a[~keep,None],high,:8]
                if edge.size:worst=max(worst,int(edge.max()))
            edges+=int(keep.sum())
        return dict(adjacent_faces=edges,peak_byte_difference=worst)

    def report(self,meta):
        cameras=meta.get('cameras',{})
        points=[r['eye'] for r in cameras.values()]
        result=dict(self.seams(),emitters=self.count,bricks=self.number)
        if result['peak_byte_difference']>1:raise ValueError(('Visible brick boundary',result))
        if not points:return result
        values=self.sample(points)
        rgbs=self.light(points)
        dark=self.light(points,daylight=.038)
        cheap=self.light(points,quality=0)
        assert all(np.isfinite(v).all() and np.min(v)>=0 for v in (rgbs,dark,cheap))
        outside=self.sample([self.origin-100.,self.origin+5000.])
        assert not np.any(outside)
        def count(x):return int(np.count_nonzero(x))
        result['cameras']=len(points)
        result['lit_cameras']=count(np.max(rgbs,axis=1)>.015)
        result['day_max']=float(rgbs.max())
        result['night_max']=float(dark.max())
        result['mean_abs_eco_difference']=float(np.mean(abs(cheap-rgbs)))
        result['examples']={}
        for i,(key,cam) in enumerate(cameras.items()):
            if int(key) not in (1,2,4,11,18,28,39,42,43,46,61,63,70,72,83,86,89,185,203,257,514,
                                650,690,691,692,710,780,850,912,915,936,961,1305,1310,1327,1519,1600,1609,1611):continue
            result['examples'][key]=dict(name=cam['name'],room=round(values[i,3],4),
                day_at_eye=np.round(rgbs[i],4).tolist(),night_at_eye=np.round(dark[i],4).tolist())
        return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--walls',type=Path,help='Bake approximate structural occlusion from a UCL444V1 scene.ucl')
    parser.add_argument('--pitch',type=float,default=1.65,help='Horizontal grid spacing in m')
    parser.add_argument('--vertical',type=float,default=1.05,help='Vertical grid spacing in m')
    parser.add_argument('--check',action='store_true',help='Check all shared faces and camera values on the CPU')
    parser.add_argument('--existing',action='store_true',help='Read existing lamps3.ucl instead of rebuilding')
    args=parser.parse_args()
    if not args.existing:
        build(args.manifest,args.out,(args.pitch,args.pitch,args.vertical),args.walls)
    if args.check or args.existing:
        field=LampField(args.out/'lamps3.ucl')
        meta=json.loads(args.manifest.read_text())
        info=json.loads((args.out/'lamps3.json').read_text())
        if meta.get('sha256','')!=info['scene_sha256']:raise ValueError('Test scene differs')
        report=field.report(meta)
        (args.out/'lamps3_check.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
        print({k:v for k,v in report.items() if k!='examples'})

if __name__=='__main__':main()

