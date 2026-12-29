"""Native London traffic archive. Build with the project Python from 20_London.
../../.venv/bin/python -B viewer/traffic3.py logs/Rain17.json /tmp/players3
This constructs only the source fleet, movable signals and their animation.
The large campus .blend is neither needed nor opened. No rendering takes place.
"""
import json
import hashlib
from collections import Counter
from pathlib import Path
from time import monotonic
import math
import argparse
import os
import sys
import struct
import tempfile
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
SIGNALS=('vehRed','vehAmber','vehGreen','walkRed','walkGreen')
GLASS=('coachGlass','coachSolar')
FORMAT=b'UCLTRF03'
HEADER=struct.Struct('<8s6I')
MODEL=struct.Struct('<64s4I4f')
TRACK=struct.Struct('<4I8f')
VERTEX=np.dtype([('p','<3f4'),('n','3i1'),('mat','u1')])
assert VERTEX.itemsize==16 and MODEL.size==96 and HEADER.size==32 and TRACK.size==48

def material(m):
    key=m.name
    n=m.node_tree.nodes['Principled BSDF'].inputs
    def val(k):return n[k].default_value
    base=tuple(val('Base Color')[:3])
    tone=tuple(val('Emission Color')[:3])
    strength=val('Emission Strength') if max(tone)>0 else 0.
    if key in SIGNALS:kind=10+SIGNALS.index(key)
    elif key in GLASS:kind=1+GLASS.index(key)
    elif key in ('coachStop',):kind=3
    elif key in ('coachAngel','coachLamp'):kind=4
    elif key in ('busDestination','busStrip'):kind=5
    else:kind=0
    return [*base,val('Roughness'),*tone,strength,val('Metallic'),val('Coat Weight'),kind,0.]

def array(rows,k,n,dtype='f4'):
    a=np.empty((len(rows),n),dtype)
    rows.foreach_get(k,a.ravel())
    return a

def shape(obj,dg,mat):
    evaluated=obj.evaluated_get(dg)
    me=evaluated.to_mesh()
    try:
        me.calc_loop_triangles()
        triangles=array(me.loop_triangles,'loops',3,'i4')
        ix=array(me.loops,'vertex_index',1,'i4').ravel()
        v=array(me.vertices,'co',3);n=array(me.corner_normals,'vector',3)
        m=np.array(evaluated.matrix_world,dtype='f4')
        p=v@m[:3,:3].T+m[:3,3]
        n=n@np.linalg.inv(m[:3,:3])
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-8)
        data=np.empty(len(ix),VERTEX)
        data['p']=p[ix]
        data['n']=np.rint(np.clip(n,-1.,1.)*127.).astype('i1')
        data['mat']=mat
        _,keep,remap=np.unique(data.view('V16'),return_index=True,return_inverse=True)
        order=np.argsort(keep)
        inverse=np.empty_like(order)
        inverse[order]=np.arange(len(keep))
        return data[keep[order]],inverse[remap.ravel()[triangles]].astype('<u4')
    finally:
        evaluated.to_mesh_clear()

def mesh_record(stream,dg,name,kind,objects,labels,surfaces):
    vertices=[];opaque=[];panes=[]
    total=0
    for obj in objects:
        mat=obj.data.materials[0]
        desc=mat.name
        if desc not in labels:
            labels.append(desc);surfaces.append(material(mat))
        idx=labels.index(desc)
        if idx>255:raise ValueError('Too many vehicle finishes')
        v,f=shape(obj,dg,idx)
        if not len(f):continue
        batch=panes if desc in GLASS else opaque
        batch.append(f+total);total+=len(v);vertices.append(v)
    v=np.concatenate(vertices)
    if not np.isfinite(v['p']).all():raise ValueError('Nonfinite traffic mesh')
    bounds=(np.min(v['p'],axis=0)+np.max(v['p'],axis=0))*.5
    radius=float(np.max(np.linalg.norm(v['p']-bounds,axis=1)))+.019
    solid=sum(x.size for x in opaque);glass=sum(x.size for x in panes)
    stream.write(MODEL.pack(name.encode('utf8'),len(v),solid,glass,kind,*bounds,radius))
    stream.write(v.tobytes())
    for part in opaque+panes:stream.write(part.tobytes())
    return dict(name=name,kind=kind,vertices=len(v),solid=solid//3,glass=glass//3,radius=round(radius,4))

def curves(o):
    active=o.animation_data
    if not active or not active.action:return {}
    return {(c.data_path,c.array_index):c for layer in active.action.layers
            for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves}

def make_keys(item,body,wheels):
    cn=curves(body)
    head=cn['location',0]
    frames=np.array([p.co.x for p in head.keyframe_points],'<f4')
    if frames[0]!=1 or frames[-1]!=1441:raise ValueError('Unexpected driving times')
    def axis(path,j):
        cr=cn.get((path,j))
        if cr is None:return np.full_like(frames,getattr(body,path)[j])
        return np.array([cr.evaluate(float(f)) for f in frames],'<f4')
    tyre=next(o for o in wheels if o.location.y>0)
    rotation=curves(tyre)['rotation_euler',1]
    spin=np.array([rotation.evaluate(float(f)) for f in frames],'<f4')
    return np.column_stack([frames,axis('location',0),axis('location',1),axis('location',2),
                    axis('rotation_euler',2),axis('rotation_euler',1),spin,np.zeros_like(frames)]).astype('<f4')

def signal_keys(bpy):
    data=np.zeros((1441,8),'<f4')
    for i,key in enumerate(SIGNALS):
        tree=bpy.data.materials[key].node_tree
        track=next(iter(curves(tree).values()))
        data[:,i]=[track.evaluate(f+1) for f in range(len(data))]
    return data

# In free exploration, continue from the last filmed stop. Each Gower platoon
# traverses the same carriageway four times through the signal programme.
# Distances between these stops are deliberately unequal to keep the crossing
# clear. The first 1,441 frames stay unchanged. Subsequent periods recycle at
# the outer limits of the model, with a narrow fade zone at the seam.
ROUND=(0.,192.,376.,596.,768.)
CLOCK=(0.,70.,138.5,213.5,280.)
MAIN_PERIOD=6720
BYPASS_PERIOD=2640

def wrap(value,lo,length):
    return lo+((value-lo)%length)

def ramp(t,seconds,extra,speed,wait=None):
    # Velocity follows smoothstep. Its integral is u³ - u⁴/2.
    if wait is None:
        duration=4.
        wait=seconds-extra/speed-duration*.5
    else:duration=2.*(seconds-wait-extra/speed)
    if wait<0. or duration<=0:raise ValueError('Impossible continuation')
    t=max(0.,min(seconds,t)-wait)
    u=min(1.,t/duration)
    return speed*(duration*(u**3-.5*u**4)+max(0.,t-duration))

def displacement(block,seconds):
    import transport
    d0=transport.distance(0.)
    if seconds<=60:return transport.distance(seconds)
    end=transport.distance(60.)
    extra=ROUND[block+1]-ROUND[block]-(end-d0)
    return end+ramp(seconds-60,CLOCK[block+1]-CLOCK[block]-60,extra,5.36,.42)

def continuing(a,strict):
    import transport,euston
    dest=[strict]
    def times(total):
        return sorted(set([*range(0,total,4),total,*[int(f-1) for f in strict[:,0]]]))
    lane=a['lane'];r=a['asset']['r']
    if a['road']=='Gower':
        d0=transport.distance(0.)
        for i in range(4):
            more=[]
            length=round((CLOCK[i+1]-CLOCK[i])*24)
            for frame in times(length):
                if (not i and frame<=1440) or (i and not frame):continue
                d=displacement(i,frame/24.)+ROUND[i]
                xx=wrap(a['base']+lane*d,-154.,768.)
                row=dict(a,base=xx-lane*d0)
                (x,y,z),yaw,_=transport.placement(row,0.)
                more.append([1+round(CLOCK[i]*24)+frame,x,y,z,yaw,0.,(d-d0)/r,0.])
            dest.append(np.array(more,'<f4'))
    else:
        lower=a['road']=='Underpass'
        trip=346. if lower else 327.
        at_rest=euston.drive(60.) if lower else 46.37*4.161
        more=[]
        for frame in range(1444,BYPASS_PERIOD+1,4):
            dist=at_rest+ramp(frame/24.-60,50.,trip-at_rest,4.84 if lower else 4.161)
            yy=wrap(a['base']+lane*dist,-226. if lower else -207.,trip)
            row=dict(a,base=yy)
            (x,y,z),yaw,_=transport.placement(row,0.)
            pitch=euston.tilt(row,0.) if lower else 0.
            more.append([1+frame,x,y,z,yaw,pitch,dist*(1.035 if lower else 1.039)/r,0.])
        dest.append(np.array(more,'<f4'))
    out=np.concatenate(dest)
    if not np.all(np.diff(out[:,0])>0):raise ValueError('Bad motion ordering')
    if max(abs(out[0,1:6]-out[-1,1:6]))>.0006:raise ValueError(('Not periodic',a['label']))
    return out

def cycling(meta,fn):
    import cyclesport as cs,transport
    times=cs.stamps()
    d0=transport.distance(0.)
    reference=np.linspace(15.21,34.9,4100)
    travelled=np.array([transport.distance(t) for t in reference])
    with fn.open('wb') as output:
        output.write(struct.pack('<8s2I',b'UCLBKE03',len(meta['cycles']),MAIN_PERIOD))
        for a in meta['cycles']:
            period=transport.distance(38.)/cs.GEAR[a['model']]
            records=[]
            for i in range(4):
                span=round((CLOCK[i+1]-CLOCK[i])*24)
                extra=ROUND[i+1]-ROUND[i]-transport.distance(60.)+d0
                # End at the same pedal angle as the next filmed acceleration.
                pedal=d0+round((extra-d0)/period)*period
                for frame in sorted(set([*times,*range(1441,span+1)])):
                    if i and not frame:continue
                    t=frame/24.
                    d=displacement(i,t)
                    dist=d+ROUND[i]
                    x=wrap(a['base']+a['lane']*dist,-154.,768.)
                    (xx,yy,zz),angle=cs.placement(dict(a,base=x-a['lane']*d0),0.)
                    if frame<=1440:
                        clip=other=frame+1.;mix=0.
                    elif t<=60.42:
                        # Transfer between two planted stances before rolling.
                        clip=1441.;other=1.+24.*14.864
                        v=min(1.,(t-60.)/.42);mix=v*v*(3.-2.*v)
                    else:
                        travelled_now=max(0.,d-transport.distance(60.))
                        seconds=float(np.interp(pedal*travelled_now/extra,travelled,reference))
                        clip=1.+24.*seconds;other=1.;mix=0.
                        if t<60.6:clip-=24.*.346*(60.6-t)/.18
                        if frame==span:clip=other=1.
                    # Distinct moving windows keep the sign of the correct
                    # travelled distance even when a wheel crosses an edge.
                    fade=min(1.,(xx+154.)/3.1,(614.-xx)/3.1)
                    records.append([1+round(CLOCK[i]*24)+frame,xx,yy,zz,angle,clip,other,mix,dist-d0,fade])
            data=np.asarray(records,'<f4')
            assert abs(data[-1,8]-768.)<.001
            assert np.max(np.abs(data[0,1:5]-data[-1,1:5]))<.0001
            output.write(struct.pack('<4I',len(data),a['model'],a['id'],0))
            output.write(data.tobytes())

def repeat_signals(seq):
    return np.vstack([*[seq[np.minimum(np.arange(round((b-a)*24)),1440)]
              for a,b in zip(CLOCK,CLOCK[1:])],seq[0:1]])

def build(meta,folder):
    import bpy,geo,transport,euston,streets,finishes
    from io import BytesIO
    t=monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=24
    finishes.PALETTE.update(transport.PALETTE)
    finishes.PALETTE.update(streets.PALETTE)
    transport.build()
    geo.group('Animated signal faces')
    for x in streets.crossings:
        for side in (-1,1):
            p=x+1.968*side
            if abs(p+10)<4:transport.signal(p,streets.centre(p)+side*5.716,side)
    for key in list(geo.DATA):
        if key[0] is None and key[2] not in SIGNALS:del geo.DATA[key]
    geo.compile_scene(finishes.material)
    transport.apply_materials()
    report={}
    transport.animate(scene,None,report)
    scene.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    fleet=report['traffic']
    if meta['traffic']!=fleet:raise ValueError('Source fleet and selected scene differ')
    # The instance library is evaluated once, with its bevels, smooth normals,
    # interior seats and passengers, extruded route text and number plates intact.
    models=[];labels=[];surfaces=[];index={}
    images=BytesIO()
    wheel='Traffic · radial wheel'
    for name in sorted(set(item['asset']['name'] for item in fleet)|{wheel}):
        c=bpy.data.collections['Asset · '+name]
        index[name]=len(models)
        models.append(mesh_record(images,dg,name,int(name==wheel),list(c.objects),labels,surfaces))
    lights=bpy.data.collections['Animated signal faces']
    models.append(mesh_record(images,dg,'Main Quad crossing',2,list(lights.objects),labels,surfaces))
    signals=repeat_signals(signal_keys(bpy))
    folder.mkdir(parents=True,exist_ok=True)
    dst=folder/'traffic3.ucl'
    roots=[];checks=[]
    with tempfile.TemporaryDirectory(prefix='traffic-',dir=folder) as tmp:
        src=Path(tmp)/dst.name
        with src.open('wb') as fp:
            fp.write(HEADER.pack(FORMAT,len(models),len(labels),len(fleet),index[wheel],len(signals),1))
            fp.write(np.array(surfaces,'<f4').tobytes())
            fp.write(signals.tobytes())
            fp.write(images.getbuffer())
            for a in fleet:
                col=bpy.data.collections[a['label']]
                body=next(o for o in col.objects if o.get('tyre_radius') is not None)
                rims=[o for o in col.objects if o!=body]
                if len(rims)!=4:raise ValueError('Invalid wheel count')
                keys=continuing(a,make_keys(a,body,rims))
                d=a['asset']
                typ=('Gower','Euston','Underpass').index(a['road'])
                fp.write(TRACK.pack(index[d['name']],a['id'],typ,len(keys),d['r'],*d['axles'],
                              d['track'],d['L'],a['lane'],a['drift'],a['base']))
                fp.write(keys.tobytes())
                roots.append(keys)
                checks.append((body,rims))
        bikes=src.with_name('traffic3_bikes.ucl')
        cycling(meta,bikes)
        audit=verify(meta,roots,checks,scene)
        info=dict(scene=meta['name'],scene_sha256=meta.get('sha256',''),bytes=src.stat().st_size,
            models=models,materials=labels,actors=len(fleet),tyres=len(fleet)*4,
            roads=dict(Counter(o['road'] for o in fleet)),signals=SIGNALS,
            checks=audit,loop_seconds=[280,110],bike_bytes=bikes.stat().st_size,bike_sha256=hashlib.sha256(bikes.read_bytes()).hexdigest(),sha256=hashlib.sha256(src.read_bytes()).hexdigest())
        notes=src.with_suffix('.json')
        notes.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
        os.replace(bikes,folder/bikes.name)
        os.replace(src,dst);os.replace(notes,dst.with_suffix('.json'))
    print('Traffic',len(fleet),'vehicles',len(models),'prototypes incl. lamps',
          '%.2f MiB in %.1f s'%(info['bytes']/1048576,monotonic()-t))
    print('Checks',audit,flush=True)

def key_at(rows,frame):
    frame=np.clip(float(frame),1.,1441.)
    idx=min(len(rows)-2,np.searchsorted(rows[:,0],frame,side='right')-1)
    a,b=rows[idx],rows[idx+1]
    return a+(b-a)*((frame-a[0])/(b[0]-a[0]))

def verify(meta,records,objects,s):
    from mathutils import Euler,Matrix
    peak=bodyerr=0.
    frames=[1.,7.36,107.,221.,406.5,768.,1003.,1352.75,1441.]
    for t in frames:
        s.frame_set(int(t),subframe=t-int(t))
        for k,(ob,rims) in enumerate(objects):
            key=key_at(records[k],t)
            model=meta['traffic'][k]['asset']
            parent=Euler((0,key[5],key[4])).to_matrix().to_4x4()
            parent.translation=key[1:4]
            bodyerr=max(bodyerr,float(np.max(abs(np.array(ob.matrix_world)-np.array(parent)))))
            for tyre in rims:
                sign=1 if tyre.location.y>0 else -1
                wheel=Euler((0,sign*key[6],0 if sign>0 else math.pi)).to_matrix().to_4x4()
                wheel=wheel@Matrix.Scale(model['r'],4)
                wheel.translation=(min(model['axles'],key=lambda x:abs(x-tyre.location.x)),sign*model['track'],model['r'])
                peak=max(peak,float(np.max(abs(np.array(tyre.matrix_world)-np.array(parent@wheel)))))
    if peak>.001 or bodyerr>.001:raise ValueError(('Vehicle transform mismatch',bodyerr,peak))
    return dict(frames=len(frames),bodies=len(records)*len(frames),wheels=4*len(records)*len(frames),
                peak_root=bodyerr,peak_wheel=peak)


# Optional native validation. The outputs are deliberately separate from
# the archive directory so that production data can be checked read-only.
PLAN="""traffic 35 82 37 1.04 1.97 16.76 busday
traffic 35 190 132 2.36 1.95 17.04 busrear
traffic 35 41 21 .69 1.89 14.91 busnight
traffic 1 106 -39 .95 .862 7.93 cabday
traffic 1 118 -51 .61 .892 8.01 cabnight
traffic 7 132 44 .95 1.12 8.81 vanday
traffic 9 56 31 .644 .87 7.58 twoday
cars 0 7 1 87 111 326 1192 1441 3994
cars 1 14 1 87 111 326 1192 1441 1442 1681 2640 2641 3325 5125 6720 6721
clocks 12 1 1441 1441.5 1592 1680 1681 2640 2641 3325 5125 6720 6721
flow 6721
"""

def bounds(archive,meta):
    # Include mirrors, lights and both wheels in the projected vehicle extents.
    size={}
    with archive.open('rb') as stream:
        key,n,m,_,_,clock,_=HEADER.unpack(stream.read(HEADER.size))
        if key!=FORMAT:raise ValueError('Unknown traffic format')
        stream.seek(m*48+clock*32,1)
        for i in range(n):
            label,nv,ni,nw,kind,*_=MODEL.unpack(stream.read(MODEL.size))
            p=np.fromfile(stream,VERTEX,nv)['p']
            stream.seek(4*(ni+nw),1)
            name=label.split(b'\0')[0].decode()
            if kind==0:size[name]=np.max(abs(p),axis=0)
            if kind==1:
                radial=np.max(np.linalg.norm(p[:,[0,2]],axis=1))
                span=np.max(abs(p[:,1]))
    out=[]
    for item in meta['traffic']:
        a=item['asset'];r=a['r']
        rim=[max(map(abs,a['axles']))+r*radial,a['track']+r*span,r*(1+radial)]
        out.append(np.maximum(size[a['name']],rim))
    # The bicycle envelope additionally includes the rider's shoulders.
    return np.array(out+[[1.035,.500,2.1]]*len(meta['cycles'])).T

def separation(data,forward,normal,length,width,height,cars):
    # Separating-axis clearance of oriented ground rectangles. Test only
    # candidates on the same storey, including the London underpass ramps.
    out={}
    radius=np.hypot(length,width)
    for i in range(data.shape[1]-1):
        for k in range(i+1,data.shape[1]):
            delta=data[:,i]-data[:,k]
            reach=radius[i]+radius[k]+7.
            q=(np.abs(delta[:,0])<reach)&(np.abs(delta[:,1])<reach)
            q&=(delta[:,2]<height[k]+.19)&(delta[:,2]>-height[i]-.19)
            if not q.any():continue
            p=delta[q,:2]
            axes=[forward[q,i],forward[q,k],normal[q,i],normal[q,k]]
            def projected(axis,z):
                return (abs((axis*forward[q,z]).sum(axis=1))*length[z]+
                        abs((axis*normal[q,z]).sum(axis=1))*width[z])
            gaps=np.maximum.reduce([abs((p*axis).sum(axis=1))-projected(axis,i)-projected(axis,k)
                                    for axis in axes])
            loc=gaps.argmin()
            pair='cycle_cycle' if i>=cars else 'car_cycle' if k>=cars else 'car_car'
            if gaps[loc]<out.get(pair,[999])[0]:
                out[pair]=[float(gaps[loc]),i,k,int(np.flatnonzero(q)[loc]+1)]
    return out

def actor_clearance(meta,source,pos,forward,side,longitudinal,width):
    paths=np.load(source)
    result={}
    Y=pos[:,:,:2]
    n=len(pos)
    sites=np.min(Y,axis=0);ends=np.max(Y,axis=0)
    for j,item in enumerate(meta['actors']):
        actor=paths['p%d'%j]
        if len(actor)<n:
            if len(actor)==1:actor=np.broadcast_to(actor,(n,3))
            else:actor=actor[np.arange(n)%len(actor)]
        actor=actor[:n]
        low=np.min(actor[:,:2],axis=0);high=np.max(actor[:,:2],axis=0)
        reach=longitudinal+1.5
        keep=np.all((sites-reach[:,None]<=high)&(ends+reach[:,None]>=low),axis=1)
        for k in np.flatnonzero(keep):
            dp=actor[:,:2]-Y[:,k]
            test=(np.abs(dp[:,0])<reach[k])&(np.abs(dp[:,1])<reach[k])&(np.abs(actor[:,2]-pos[:,k,2])<1.92)
            if not test.any():continue
            along=np.maximum(0.,abs((forward[test,k]*dp[test]).sum(axis=1))-longitudinal[k])
            offset=np.maximum(0.,abs((side[test,k]*dp[test]).sum(axis=1))-width[k])
            dis=np.hypot(along,offset)-.265
            loc=dis.argmin()
            kind='car_pedestrian' if k<len(meta['traffic']) else 'cycle_pedestrian'
            if dis[loc]<result.get(kind,[999])[0]:
                result[kind]=[float(dis[loc]),int(k),j,int(np.flatnonzero(test)[loc]+1)]
    paths.close()
    return result

def audit_frames(meta,source,archive,work):
    cars=len(meta['traffic']);bikes=len(meta['cycles'])
    assert cars==55 and bikes==12
    def read(key,*shape):
        arr=np.fromfile(work/('traffic_'+key+'.bin'),'<f4').reshape(*shape)
        if not np.isfinite(arr).all():raise ValueError('Nonfinite '+key)
        return arr
    fleet=read('roots',MAIN_PERIOD+1,cars,8)
    riders=read('cycles',MAIN_PERIOD+1,bikes,20)
    signal=read('signal',MAIN_PERIOD+1,8)
    summary=dict(camera_rate=24,flow_frames=len(fleet),actors=[cars,bikes])
    recorded=read('original',7,cars*80+8)
    continued=read('live',14,cars*80+8)
    assert np.array_equal(recorded[-1],recorded[-2]),'strict tail moved'
    # Fade is confined to the unwrapped road boundaries, free mode only.
    col=np.array([i for i in range(cars*80+8) if i%16!=3 or i>=cars*80])
    assert np.max(np.abs(recorded[:6,col]-continued[:6,col]))<.0001
    movement=np.concatenate([fleet[:,:,:3],riders[:,:,:3]],axis=1)
    front=np.concatenate([fleet[:,:,[4,5]],np.stack([-riders[:,:,5],riders[:,:,4]],axis=2)],axis=1)
    side=np.stack([-front[:,:,1],front[:,:,0]],axis=2)
    length,width,height=bounds(archive,meta)
    assert np.max(np.abs(np.linalg.norm(front,axis=2)-1))<.025
    check=separation(movement,front,side,length,width,height,cars)
    if source.is_file():
        with np.load(source) as cache:
            for mark,poses,count in [('t',fleet,cars),('b',riders,bikes)]:
                actual=np.stack([cache[mark+str(i)][:1441,:3] for i in range(count)],axis=1)
                d=float(np.linalg.norm(actual-poses[:1441,:,:3],axis=2).max())
                assert d<.00025,(mark,d)
                summary['peak_root_mm_'+mark]=d*1000.
        check.update(actor_clearance(meta,source,movement,front,side,length,width))
    summary['clearances_m_and_indices']=check
    assert all(r[0]>=0 for r in check.values()),check
    for name,poses,opacity in [('car',fleet,3),('cycle',riders,11)]:
        delta=np.linalg.norm(np.diff(poses[:,:,:3],axis=0),axis=2)
        i,k=np.where(delta>100)
        peak=max(float(poses[i,k,opacity].max()),float(poses[i+1,k,opacity].max()))
        top=24.*float(delta[delta<100].max())
        summary[name+'_handoffs']=dict(count=len(i),peak_alpha=peak,moving_speed_mps=top)
        assert peak<.003 and top<5.55
    for key,end in [('Gower',MAIN_PERIOD),('Underpass',BYPASS_PERIOD),('Euston',BYPASS_PERIOD)]:
        filt=[x['road']==key for x in meta['traffic']]
        gap=float(abs(fleet[0,filt,:3]-fleet[end,filt,:3]).max())
        assert gap<.0003
        summary['return_mm_'+key]=gap*1000.
    assert abs(riders[0,:,:3]-riders[-1,:,:3]).max()<.0002
    assert np.array_equal(signal[0],signal[-1])
    permitted=signal[:,4]>0
    assert np.all((signal[permitted,0]>0)&(signal[permitted,2]==0))
    assert not np.any((signal[:,0]>0)&(signal[:,2]>0))
    assert len(np.unique(signal,axis=0))==5
    through=[v['road']=='Gower' for v in meta['traffic']]
    summary['green_mins_to_crossing_centre_m']=[
        float(np.min(abs(fleet[permitted][:,through,0]+9.929))),
        float(np.min(abs(riders[permitted,:,0]+9.929)))]
    assert summary['green_mins_to_crossing_centre_m'][0]>6.5
    # Three complete clock boundaries, plus the 60s switch to a live phase.
    timeline=read('clock',12,80*cars+172*bikes)
    frames=timeline[:,:cars*80].reshape(12,cars,5,4,4)
    joints=timeline[:,cars*80:].reshape(12,bikes,172)[:,:,12:].reshape(12,bikes,20,8)
    assert np.max(abs(np.linalg.norm(joints[:,:,:,:4],axis=3)-1.))<.0001
    radii=np.array([q['asset']['r'] for q in meta['traffic']])
    for a,b in [(1,2),(4,5),(6,7),(10,11)]:
        d=np.linalg.norm(frames[a,:,0,0,:3]-frames[b,:,0,0,:3],axis=1)
        assert d.max()<.25
        car_cos=(frames[a,:,1:,1,:3]*frames[b,:,1:,1,:3]).sum(axis=2)/radii[:,None]**2
        assert car_cos.min()>.74
        bike_cos=abs((joints[a,:,:,:4]*joints[b,:,:,:4]).sum(axis=2))
        assert bike_cos.min()>.91
    return summary


def proofs(work,out):
    """Neutral test stage, with no architectural or cinematic post processing."""
    from PIL import Image,ImageDraw,ImageFont
    samples={}
    for row in PLAN.splitlines():
        if not row.startswith('traffic '):continue
        for suffix in ('','_mirror'):
            name=row.split()[-1]+suffix
            raw=np.fromfile(work/(name+'.bin'),'<f2').reshape(768,768,4)
            if not np.isfinite(raw).all():raise ValueError('Nonfinite '+name)
            rgb=np.maximum(0,raw[:,:,:3].astype('f4'))
            assert np.std(rgb)>.025,name
            tone=np.power(rgb/(.74+rgb),1./2.2)
            samples[name]=Image.fromarray(np.clip(tone*255,0,255).astype('u1'))
    cuts=[('busday','01   Archway 390    /    82'),('busrear','02   Staircase    /    190'),
          ('busnight','03   Cabin lighting    /    41'),('cabday','04   Hackney    /    106'),
          ('vanday','05   Van    /    132'),('cabnight_mirror','06   Reflection buffer    /    118')]
    backdrop=Image.new('RGB',(1600,820),'#15202C')
    drawer=ImageDraw.Draw(backdrop)
    def font(size):
        try:return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',size)
        except OSError:return ImageFont.load_default()
    drawer.text((24,16),'LONDON     /     TRAFFIC                                           Metal     +     Neutral stage     /     24 fps',font=font(19),fill='#EEF2F5')
    for i,(key,label) in enumerate(cuts):
        x,y=24+(i%3)*520,65+(i//3)*370
        im=samples[key].resize((512,512),Image.Resampling.LANCZOS)
        backdrop.paste(im.crop((0,94,512,404)),(x,y))
        drawer.text((x+1,y+321),label,font=font(17),fill='#E4EAF1')
    backdrop.save(out/'traffic3_proof.jpg',quality=95,subsampling=0)
    return len(samples)

def tests(path,source,out,existing=False):
    import subprocess
    path=path.resolve();source=source.resolve();out=out.resolve()
    if not existing and out==source:raise ValueError('Select a separate test destination')
    for key in ('traffic3','players3'):
        if json.loads((source/(key+'.json')).read_text())['scene_sha256']!=json.loads(path.read_text())['sha256']:
            raise ValueError('Test manifest does not match '+key)
    out.mkdir(exist_ok=True,parents=True)
    meta=json.loads(path.read_text())
    if not meta.get('traffic') or not meta.get('cycles'):raise ValueError('Bloomsbury traffic manifest required')
    archive=source/'traffic3.ucl'
    with tempfile.TemporaryDirectory(prefix='fleet-',dir=out) as stage:
        scratch=Path(stage)
        work=out if existing else scratch
        if not existing:
            for name in ['traffic3.ucl','traffic3_bikes.ucl','players3.ucl']:
                lib=source/name
                if not lib.is_file():raise FileNotFoundError(lib)
                (work/name).symlink_to(lib)
            plan=work/'proof.txt'
            plan.write_text(PLAN)
            exe=work/'probe'
            subprocess.run(['xcrun','clang++','-std=c++17','-O2','-ffast-math','-DUCL_TRAFFIC3_TEST',
                    '-fobjc-arc','-mmacosx-version-min=14.0','-framework','Metal','-framework','Cocoa',
                    '-framework','ImageIO','viewer/players3_probe.mm','-o',str(exe)],cwd=D,check=True)
            subprocess.run([str(exe),str(work),str(plan)],cwd=D,check=True)
        summary=audit_frames(meta,path.with_name(path.stem+'_motion.npz'),archive,work)
        summary['buffers']=proofs(work,out)
        summary['scene']=meta['name']
        summary['scene_sha256']=meta['sha256']
        print(json.dumps(summary,ensure_ascii=False,indent=2))
        (out/'traffic3_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--probe',type=Path,help='Use existing archives. Build and run offscreen tests in a separate directory')
    parser.add_argument('--existing',action='store_true',help='Analyse existing raw captures at the probe location')
    args=parser.parse_args()
    if args.probe:tests(args.manifest,args.directory,args.probe,args.existing)
    elif args.existing:parser.error('--existing requires --probe')
    else:build(json.loads(args.manifest.read_text()),args.directory)

