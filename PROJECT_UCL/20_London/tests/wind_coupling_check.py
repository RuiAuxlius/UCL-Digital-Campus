"""Low-memory CPU reference for the London optional wind material path.

Run from PROJECT_UCL/20_London with
    python3 -B tests/wind_coupling_check.py --report
No Metal compiler, renderer, Blender, NumPy, large scene or process launch.
Only a few columns of each terrain grid are read. The velocity tests use
prescribed fields, not a substitute for the GPU's numerical solver.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import re
import resource
import struct
import sys
from math import cos,sin,sqrt,pi,floor

T=Path(__file__).resolve().parent
V=T.parent/'viewer'
C=T.parent/'climate'
ZERO=(0.,0.,0.)
OPEN=(0,0,0,0,0)
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def times(s,v):return tuple(s*x for x in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def blend(a,b,x):return plus(times(1-x,a),times(x,b))
def length(v):return sqrt(dot(v,v))
def saturate(x):return min(1.,max(0.,x))
def smooth(a,b,s):
    x=saturate((s-a)/(b-a))
    return x*x*(3-2*x)
def close(a,b,eps=1e-9):
    assert length(sub(a,b))<=eps,(a,b,eps)
def scrub(s):return re.sub(r'\s+','',s)

class Field:
    """Double-precision reference. Every simulated storage access has an index check."""
    def __init__(self,origin=(-9.,-9.),shape=(18,21,36),pitch=1.,extra=4):
        self.o=origin
        self.n=shape
        self.dx=pitch
        self.extra=extra
        self.ds=pitch/extra
        self.reads=0
        self.column=lambda i,j:OPEN
        self.flow=lambda i,j,k:(1.,2.,3.,1.)
    def cell(self,p):
        return ((p[0]-self.o[0])/self.dx,(p[1]-self.o[1])/self.dx,p[2]/self.dx)
    def air(self,p):
        i,j=[floor((p[k]-self.o[k])/self.ds)for k in (0,1)]
        if not (0<=i<self.n[0]*self.extra and 0<=j<self.n[1]*self.extra):return False
        roof,_,_,level,soffit=self.column(i,j)
        return p[2]>.01*roof+.075 or soffit>0 and .01*level+.1<p[2]<.01*soffit-.12
    def fetch(self,index):
        nx,ny,nz=self.n
        assert 0<=index<nx*ny*nz
        self.reads+=1
        return self.flow(index%nx,(index//nx)%ny,index//(nx*ny))
    def sample(self,p,kind):
        nx,ny,nz=self.n
        x,y,z=p
        at=self.cell(p)
        if any(not 0.<=a<n for a,n in zip(at,self.n)) or z<.18 or z>=nz*self.dx-.1:return ZERO
        if not self.air(p):
            if not (kind==24 and -2.15<=x<=0 and -.24<=y<=.88 and 24.48<=z<=26.65
                    and self.air((x,-self.ds,z))):return ZERO
        if kind>=25:
            i,j,k=map(int,at)
            if self.fetch(i+nx*(j+k*ny))[3]<=0.:
                face=x,y-.24,z
                if not self.air(face):return ZERO
                at=self.cell(face)
        rim=min(at[0],nx-at[0],at[1],ny-at[1],nz-at[2])
        if rim<=0:return ZERO
        index=tuple(min(n-1,max(0.,q-.5))for q,n in zip(at,self.n))
        a=tuple(map(int,index))
        b=tuple(min(j+1,n-1) for j,n in zip(a,self.n))
        t=tuple(q-j for q,j in zip(index,a))
        first=a[0]+a[1]*nx+a[2]*nx*ny
        dx=b[0]-a[0];dy=(b[1]-a[1])*nx;dz=(b[2]-a[2])*nx*ny
        tap=[self.fetch(first+u+v+w)for w in (0,dz)for v in (0,dy)for u in (0,dx)]
        owner=sum((1<<i)for i,s in enumerate(t)if s>=.5)
        if tap[owner][3]<=0:return ZERO
        for f in t:tap=[blend(a,b,f) for a,b in zip(tap[::2],tap[1::2])]
        return times(smooth(0.,1.,rim),tap[0][:3])

def displacement(p,kind,t,v,uv=(.5,.5)):
    x,y,z=p
    edge=min(*uv,1-uv[0],1-uv[1])
    if kind==24 and x>=-.042 or kind>=25 and edge<=.029:return ZERO
    speed2=dot(v,v)
    if not 1.e-8<speed2<40000:return ZERO
    dx,dy,dz=axis=times(1/sqrt(speed2),v)
    gain=sqrt(speed2/(16+speed2))
    if kind==4:
        sway=.57*sin(.82*t-.53*x-.143*y)+.43*cos(.311*z+1.097*t)
        tick=sin(dot(p,(1.72,3.15,4.61))+6.87*t)
        b=plus(times(.017+.011*sway,axis),times(tick,(-.004*dy,.004*dx,.003)))
        return times(gain*smooth(.22,3.52,z),b)
    if kind==24:
        u=saturate((-x-.042)/1.94)
        a=6.66*u+.56*(z-25)-1.7951958*t
        b=12.1*u+.93*(z-25)-3.14159265*t
        w=(.098*sin(a)+.037*sin(b))*(.65+.35*abs(dx))
        return times(gain*smooth(0.,1.,u),(u*(.061*dx+.015*dy*sin(a)),.178*dy+w,
                      .081*dz+.028*sin(a-.74)+.01*sin(b-.74)))
    assert 25<=kind<=33
    tight=sin(pi*uv[0])*sin(pi*uv[1])*smooth(.029,.145,edge)
    wave=sin(2.68*t+uv[1]*4.526-uv[0]*2.64-kind*.56)
    return times(gain*tight,(.003*dx,.026*dy+.01*wave*(.36+.64*abs(dx)),.003*dz+.0007*wave))

def test_velocity():
    rng=random.Random(9931)
    checks=0;worst=0
    for pitch in (1.,3.):
        f=Field((-128.,-104.),(89,167,33),pitch)
        def affine(i,j,k):
            return (.65+.062*i-.035*j-.051*k,-.25+.072*k+.021*j,1.7-.023*i+.005*k)
        f.flow=lambda i,j,k:(*affine(i+.5,j+.5,k+.5),1.)
        for p0 in (tuple(rng.uniform(1.1,n-1.1)for n in f.n)for _ in range(240)):
            p=plus(times(pitch,p0),(*f.o,0.))
            v=f.sample(p,4)
            err=length(sub(v,affine(*p0)))
            assert err<1.e-10
            checks+=1;worst=max(worst,err)
        assert f.reads==8*240
        # Three upper corners clamp to the last cell. No wrap or extrapolation.
        x,y,z=plus(times(pitch,f.n),(*f.o,0.))
        for p in ((x,y,z),(x,y-2,z-3),(x-3,y,z-2),(x-2,y-2,z-.01),
                  (f.o[0]-.01,f.o[1]+2,3),(x-9,y-7,-1)):
            assert f.sample(p,4)==ZERO
        assert f.reads==8*240
        close(f.sample((x-.25*pitch,y-.25*pitch,z-.25*pitch),4),
              times(smooth(0.,1.,.25),affine(*(n-.5 for n in f.n))))
    # The solid owns the point at x=0. A fluid point a quarter cell
    # before it receives 0.75 times the free velocity, never a renormalisation.
    f=Field();f.flow=lambda i,j,k:(0.,0.,0.,0.)if i>=9 else(4.,2.,.8,1.)
    close(f.sample((-.25,0.,5.),4),(3.,1.5,.6))
    close(f.sample((0.,0.,5.),4),ZERO)
    close(f.sample((.25,0.,5.),4),ZERO)
    f.flow=lambda i,j,k:(4.,2.,.8,1.)
    f.column=lambda i,j:(1938,0,4,545,1460)
    close(f.sample((0.,0.,5.45),4),ZERO)
    close(f.sample((0.,0.,11.),4),(4.,2.,.8))
    close(f.sample((0.,0.,14.49),4),ZERO)
    close(f.sample((0.,0.,19.5),4),(4.,2.,.8))
    # Old static grids can include the banner itself. The neighbouring
    # ridge is a visibility test only. The wind sample retains its own Y.
    f.column=lambda i,j:(2605 if j==36 else 1938,0,0,0,0)
    f.flow=lambda i,j,k:(0.,float(j),0.,1.)
    close(f.sample((-1.15,.133,25.41),24),(0.,8.633,0.))
    close(f.sample((-1.15,.133,25.41),4),ZERO)
    close(f.sample((1.15,.133,25.41),24),ZERO)
    f.column=lambda i,j:(2700,0,0,0,0)
    close(f.sample((-1.15,.133,25.41),24),ZERO)
    f.column=lambda i,j:OPEN
    close(f.sample((0.,.139,11.),25),(0.,8.639,0.))
    f.flow=lambda i,j,k:(0.,0.,0.,0.)if j==9 else(0.,4.5,0.,1.)
    close(f.sample((0.,.139,11.),25),(0.,4.5*.601,0.))
    f.flow=lambda i,j,k:(0.,0.,0.,0.)if j in (8,9)else(0.,4.5,0.,1.)
    close(f.sample((0.,.139,11.),25),ZERO)
    f.flow=lambda i,j,k:(0.,float(j),0.,1.)
    # Reflected Z belongs to the projection, never to the world sampler.
    v=f.sample((0.,.139,11.),25);assert v[1]>0
    assert f.sample((0.,.139,.015-11),25)==ZERO
    return dict(affine_cases=checks,max_error_mps=worst,solid_owner='zero',
                neighbour='attenuated',old_cloth_roof='adjacent check, velocity at vertex')

def test_motion():
    rng=random.Random(1727)
    examples={}
    points={4:(2.1,-38.73,7.21),24:(-1.95,.19,25.53),29:(.0,.117,10.89)}
    for tag,p in points.items():
        prev=0.
        v0=(0.,4.5,0.)
        t=1.375
        for v in (0.,.5,1.,4.5,8.,18.,50.):
            w=displacement(p,tag,t,(0.,v,0.))
            assert length(w)>=prev;prev=length(w)
        m=displacement(p,tag,t,v0)
        opposite=displacement(p,tag,t,times(-1,v0))
        assert m[1]>0 and opposite[1]<0
        # Even very long playback cannot multiply a velocity perturbation
        # by total elapsed seconds and cause an instantaneous phase jump.
        start=displacement(p,tag,8100.,v0)
        end=displacement(p,tag,8100.,(0.,4.501,0.))
        assert length(sub(end,start))<.00005
        maxima=0.
        for j in range(600):
            w=tuple(rng.uniform(-22.,22.)for _ in range(3))
            now=rng.uniform(0.,120.)
            assert displacement(p,tag,now,ZERO)==ZERO
            d=displacement(p,tag,now,w)
            maxima=max(maxima,length(d))
            if tag==4:assert dot(d,w)>0.
            if tag==24:
                for x in (-.038,-.032,-.026,0.):assert displacement((x,.01,p[2]),tag,now,w)==ZERO
                close(d,displacement((p[0],p[1]-.011,p[2]),tag,now,w))
        assert maxima<(.45 if tag==24 else .043)
        examples[str(tag)]={'point_m':p,'4.5ms_Yplus_mm':times(1000,m),'4.5ms_Yminus_mm':times(1000,opposite),
                            'sampled_max_mm':round(1000*maxima,4)}
    assert displacement((3.,-2.,.216),4,2.,(3,5,.7))==ZERO
    fixed=0
    for i in range(37*88):
        u=(i%37)/36.;v=1.-(i//37)/87.
        if min(u,v,1-u,1-v)<=.029:
            assert displacement((0.,.125,11.),27,2.7,(1.,4.,.28),(u,v))==ZERO
            fixed+=1
    assert fixed==37*88-33*82
    return dict(examples=examples,immobile_banner_vertices_per_panel=fixed,
                analytic_bounds_mm={'foliage':35.,'mast':round(1000*length((.076,.313,.119)),3),
                                    'hangings':round(1000*length((.003,.036,.0037)),3)})


class Window(Field):
    """Only 10 bytes per requested grid column. Mask rebuilt from compute.metal."""
    def __init__(self,key):
        path=C/'assets'/(key+'.grid')
        self.f=path.open('rb',buffering=0)
        magic,w,h,z,e,k,x,y,d,s=struct.unpack('<6i4f',self.f.read(40))
        assert magic==0x55434c33 and k==5 and w==1024 and h==768 and d==s*e and e==4
        super().__init__((x,y),(w//e,h//e,z),d,e)
        self.w=w;self.h=h;self.cache={};self.mask={}
        self.column=self.read
        self.flow=lambda i,j,k:(0.,0.,0.,0.)if self.blocked(i,j,k)else (0.,4.5,0.,1.)
    def read(self,i,j):
        key=(i,j)
        assert 0<=i<self.w and 0<=j<self.h
        if key not in self.cache:
            self.f.seek(40+10*(i+self.w*j))
            self.cache[key]=struct.unpack('<5H',self.f.read(10))
        return self.cache[key]
    def blocked(self,i,j,k):
        key=(i,j,k)
        if key not in self.mask:
            n=0;z=(k+.5)*self.dx*100.
            for dy in range(self.extra):
                for dx in range(self.extra):
                    roof,_,_,level,soffit=self.read(i*self.extra+dx,j*self.extra+dy)
                    if roof>=z and not (soffit>0 and level<z<soffit):n+=1
            self.mask[key]=n>.335*self.extra*self.extra
        return self.mask[key]
    def closed_at(self,p):return self.blocked(*(int(k)for k in self.cell(p)))

def flag(u,t):
    # portico.py / fabric. The vertex count and mast position are fixed.
    return (-.032-1.952*u+.054*sin(t*5.63+u*4.14)*u,
            .021+.326*u+.224*sin(10.28*u+t*.936)*(.69*u+.28)+.07*sin(u*19+t*2.25)*u,
            25.217+1.301*t-.413*u+.088*sin(5.52*u+t*1.76)*u-.07*u*u)
def banner(j,u=.5,v=.5):
    # civic.py / linen. Use the corresponding front air pocket.
    a=sin(pi*u);b=sin(pi*v)
    seam=.0025*(math.exp(-min(u,1-u)*133)+math.exp(-min(v,1-v)*221))
    y=.139-a*b*(.023+.017*sin(u*18.2+2.52*v+j*1.63))-.005*a*sin(v*4+1.78*j)-.002*b*sin(15.36*pi*v+j)
    y+=.002*a*sin(35.38*v+u*14.9+j)+.003*b*sin(86*u+4*v)+seam
    return ((j-4)*2.54+(u-.5)*1.431+.0024*sin(v*18.+j)*b,y,8.862+v*4.073-.006*a*(.7+.3*b))

def test_assets(key):
    grid=Window(key)
    counts=Counter()
    try:
        assert (grid.n,grid.o,grid.dx)==(((256,192,52),(-128.,-104.),1.)if key=='quad'
                                      else((256,192,32),(-256.,-204.),3.))
        for row in range(19):
            for col in range(52):
                p=flag(col/51.,row/18.)
                v=grid.sample(p,24)
                if not grid.air(p):counts['fine_roof_at_flag']+=1
                if v[1]>0:counts['flow_reaches_flag']+=1
                d=displacement(p,24,.93,v)
                if col==0:assert d==ZERO
                elif length(d)>0:counts['free_flag_vertices']+=1
        assert counts['free_flag_vertices']==51*19,counts
        banners=[]
        for j in range(9):
            p=banner(j)
            w=grid.sample(p,j+25)
            assert 0.<w[1]<=4.5+1e-8,(j,p,w)
            banners.append(dict(panel=j+1,centre_blocked=grid.closed_at(p),
                      exposed_blocked=grid.closed_at(sub(p,(0,.24,0))),sample_mps=round(w[1],4)))
        assert all(not(item['centre_blocked'] and item['exposed_blocked'])for item in banners)
        n=len(grid.cache)
        assert n<9000
        return dict(mesh=grid.n,origin_m=grid.o,dx_m=grid.dx,column_m=grid.ds,
            read_bytes=40+10*n,flag_vertices=988,mast_vertices=19,
            fine_roof_at_flag=counts['fine_roof_at_flag'],free_flag_vertices=counts['free_flag_vertices'],
            banners=banners,probe='prescribed +Y 4.5 m/s in fluid cells, zero inside reconstructed solid mask')
    finally:grid.f.close()

def cache_checks():
    h=(V/'wind3.hpp').read_text()
    p=(V/'passes3.hpp').read_text()
    sight=(V/'sight3.hpp').read_text()
    assert 'if(!field)returnsplitBase||colour!=nil;' in scrub(h)
    assert 'return!splitBase||std::memcmp(cachedGrid,&field->uniform,gridBytes)!=0;' in scrub(h)
    assert 'boolupdate=localWind.changed(field)||mode!=modeLast||moved||' in scrub(p)
    assert 'std::memcpy(cachedGrid,&field->uniform,gridBytes);' in scrub(h)
    assert 'splitBase=field!=nullptr;' in scrub(h)
    assert 'returnk==4||(k>=24&&k<=33);' in scrub(h)
    assert 'if(!take(q))push(casters,q.part);' in scrub(sight)
    assert 'Visibility::push(casters,q.part);' in scrub(h)
    assert 'elsecull.shadows(cachedProjection,mode);' in scrub(p)
    for k in 'xyz':
        assert f'c.{k}+r<minimum.{k}||c.{k}-r>maximum.{k}' in scrub(h)
    order=['climateLayer.advance(','field=&climateLayer.scene->e','localWind.extract(cull.visible',
           'localWind.changed(','localWind.refresh(','cull.shadows(','draw3(zpass,',
           'copyFromTexture:shadowBase','shadowOverlay(','localWind.drawShadow(',
           'localWind.drawSurface(p,u,buf,sh,env,atlas,flow,*field,true)',
           'localWind.drawSurface(p,u,buf,sh,env,atlas,flow,*field,false)']
    assert [p.index(n)for n in order]==sorted(p.index(n)for n in order)
    # Same sun for the critical transitions. Cache state is not inferred
    # solely from the apparent mode, so a cloudless mode=1 switch is safe.
    seq=(
      ('ordinary',0,1,False,False,True),
      ('waiting',0,1,False,False,False),
      ('enable',1,1,False,False,True),
      ('flow step',1,1,False,False,False),
      ('campus grid',3,1,False,False,True),
      ('wind reset',3,1,False,False,False),
      ('quad grid',1,1,False,False,True),
      ('move anchor',1,1,True,False,True),
      ('move sun',1,1,False,True,True),
      ('disable',0,1,False,False,True),
      ('ordinary again',0,1,False,False,False),
      ('re-enable',3,1,False,False,True),
      ('async fallback',0,1,False,False,True),
      ('season',0,9,False,False,True))
    previous=None;old=-1;history=[];base=[];dynamic=[]
    source=[(m,(0.,0.,12.),1.)for m in (4,2,2,7,4,8,23,*range(24,34),34,38,4)]
    source.extend([(4,(203.,0.,12.),4.),(4,(-130.,0.,9.),3.),(4,(-390.,0.,9.),2.),
                   (4,(0.,0.,72.),4.),(4,(0.,-145.,15.),2.),(4,(0.,0.,-19.),2.)])
    for event,dx,mode,moved,sun,expected in seq:
        key=None
        if dx:
            dz,x,y=(52,-128.,-104.) if dx==1 else (32,-256.,-204.)
            key=struct.pack('<8I4f',256,192,dz,256*192,1024,768,4,256*192*dz,x,y,dx,dx*.25)
            assert len(key)==48
            lo=(x,y,0.);hi=(x+256*dx,y+192*dx,dz*dx)
        update=previous!=key or old!=mode or moved or sun
        assert update==expected
        if update:
            base=[];dynamic=[]
            for j,(k,c,r) in enumerate(source):
                take=dx and (k==4 or 24<=k<=33)and all(a+r>=u and a-r<=v for a,u,v in zip(c,lo,hi))
                (dynamic if take else base).append(j)
            previous=key;old=mode
        assert not set(base).intersection(dynamic)
        assert sorted(base+dynamic)==list(range(len(source)))
        assert set(source[j][0]for j in dynamic)==({4,*range(24,34)}if dx else set())
        assert [j for j in dynamic if j>=20]=={0:[],1:[21],3:[20,21,23,24]}[dx]
        history.append(dict(event=event,refresh=update,base=len(base),overlay=len(dynamic)))
    return history

def source_checks():
    # String assembly only. Do not run assembly.py's CLI, compile a library,
    # write build/, create any device or open the viewer's geometry data.
    sys.path.insert(0,str(V))
    import assembly
    source=assembly.shader()
    metal=(V/'wind3.metal').read_text()
    h=(V/'wind3.hpp').read_text()
    p=(V/'passes3.hpp').read_text()
    motion=(V.parent.parent/'04_Scripts'/'motion.metal').read_text()
    assert (V/'surface3.metal').read_text() in source
    assert motion[motion.index('vertex float4 depthVert'):motion.index('vertex Var geomVert')] in source
    assert source.count(metal)==1
    for fn in ('windGeometry3','windDepth3','geomVert','depthVert'):
        assert source.count(' '+fn+'(')==1
    assert '[[buffer(6)]]' in metal and 'gridBytes==48' in scrub(h)
    for n in (0,1,2,3,5,6,7,8):assert metal.count(f'[[buffer({n})]]')==2
    assert 'setVertexBuffer:e.terrainoffset:0atIndex:7'in scrub(h)
    assert 'setVertexBuffer:e.flowoffset:0atIndex:8'in scrub(h)
    assert 'setVertexBytes:&e.uniformlength:gridBytesatIndex:6'in scrub(h)
    assert 'Engine *field=nullptr' in p and 'live&&!eastCampus&&climateLayer.requested()' in p
    assert 'motion.y'not in metal and 'motion.z'not in metal and 'motion.w'not in metal
    assert 'windMotion3(p.xyz,kind,o.cloth,motion.x,field,terrain,flow)' in metal
    assert 'windMotion3(p.xyz,kind,windUV3(id,kind),motion.x,field,terrain,flow)' in metal
    assert metal.index('o.loc=p.xyz')<metal.index('if(u.image.z>.5f)')
    assert '=.015f-p.z;' in metal and 'return u.shadow*p;' in metal
    assert 'newBuffer'not in h and '.contents'not in h and 'waitUntilCompleted'not in h
    assert 'sizeof(Column)==10' in scrub((C/'physics.hpp').read_text())
    assert 'solid?0.f:1.f' in (C/'compute.metal').read_text()
    for a,b in (('(',')'),('{','}'),('[',']')):assert metal.count(a)==metal.count(b)
    return dict(assembled_in_memory=True,rendered=False,compiled=False,declared_grid_prefix_bytes=48,
         vertex_field_slots=[6,7,8],shader_sha256=hashlib.sha256(metal.encode()).hexdigest())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',action='store_true')
    parser.add_argument('--skip-grids',action='store_true')
    args=parser.parse_args()
    result=dict(source=source_checks(),sampler=test_velocity(),response=test_motion(),shadow=cache_checks())
    if not args.skip_grids:result['grids']={k:test_assets(k)for k in ('quad','campus')}
    result['max_rss_mib']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(2**20 if sys.platform=='darwin'else 1024),2)
    if args.report:
        (T/'wind_coupling_cpu.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('CPU reference OK',result['sampler']['affine_cases'],'samples',len(result['shadow']),'cache states',result['max_rss_mib'],'MiB')
    for k,q in result.get('grids',{}).items():
        print(k,q['read_bytes'],'bytes;',q['free_flag_vertices'],'free flag vertices;',len(q['banners']),'banners')

