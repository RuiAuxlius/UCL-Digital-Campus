"""Geometric check of the lit returns against the scope camera. No Blender.
Not used for final rendering or gallery photography.
"""
from pathlib import Path
import sys,json,math
import numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import geo,westend_arrival as arrival,westend_cafe as cafe,gordon_light as go,campus_api as api,reel
def frames(entries):
    # Project all three depths of the channel letter. y positive is up in
    # normalized image space here. Read out normalized distance to the gate.
    scope=(40/17)
    for j in range(54):
        p,q,mm,sy,F,stop,roll=reel.lens(14,j/53)
        ray=q-p;ray/=np.linalg.norm(ray)
        right=np.cross(ray,[0.,0.,1.]);right/=np.linalg.norm(right)
        up=np.cross(right,ray)
        def project(xyz):
            m=xyz-p
            depth=m@ray
            assert np.min(depth)>2.
            return (np.column_stack([m@right,m@up])/depth[:,None]*mm/36.-[0.,sy])*[1.,scope]+[.5,.5]
        pts=project(np.concatenate([v[0] for v in entries]))
        data=dict(min=pts.min(axis=0).tolist(),max=pts.max(axis=0).tolist())
        if j in (0,27,53):
            vscale=2
            w=1920*vscale;h=816*vscale
            poster=Image.new('RGB',(w,h),(25,27,44))
            a=ImageDraw.Draw(poster)
            for i in range(1,6):
                a.line((w*i/6,0,w*i/6,h),(42,46,68),vscale)
                a.line((0,h*i/6,w,h*i/6),(42,46,68),vscale)
            for xyz,faces,mat in entries:
                pair=(project(xyz)*[w,-h]+[0,h]).round().astype(int)
                for face in faces:
                    a.polygon([tuple(pair[v])for v in face],fill={'btCase':'#18358f','btSide':'#4990f9','btLens':'#ccbc9c'}[mat])
            poster.resize((960,408),Image.Resampling.LANCZOS).save(D/f'tests/gordon_{j:02d}.png')
        yield data
def build():
    outline=arrival.sign()
    solid=0;vol=0;area=0;all_=[]
    for (_,group,m,sm,be),(v,ids,st,n) in geo.DATA.items():
        if 'Cobalt lettering' not in group:continue
        pts=np.frombuffer(v,dtype='f4').reshape(-1,3).astype('f8')
        ix=np.asarray(ids);starts=np.asarray(st)
        assert ix.min()==0 and ix.max()==len(pts)-1
        k=np.arange(len(ix))+1;k[starts[1:]-1]=starts[:-1];k[-1]=starts[-1]
        A=ix.astype('i8');B=ix[k].astype('i8')
        z=np.sort(A*len(pts)+B);assert np.all(z[1:]>z[:-1])
        assert np.array_equal(z,np.sort(B*len(pts)+A))
        x=pts[ix]-pts[0]
        normal=np.add.reduceat(np.cross(x,x[k]),starts)
        a=np.linalg.norm(normal,axis=1)
        assert a.min()>1.e-10
        l=(x[starts]*normal).sum()/6
        assert l>0
        vol+=l;area+=a.sum()/2
        solid+=len(starts)
        all_.append((pts,np.split(ix,starts[1:]),m))
    assert abs(vol-.1689*outline.area)<.00008
    d=list(frames(all_))
    first,last=d[0],d[-1]
    print(solid,'faces',round(vol,6),'m³',first,last)
    print('envelope',np.min([v['min']for v in d],axis=0),np.max([v['max']for v in d],axis=0))
    assert all(min(v['min'])>.065 and max(v['max'])<.932 for v in d)
    for f in [go.clerestory,go.poster_band,go.views]:f()
    go.canopy(True);go.canopy(False)
    from viewer import lamps3
    lamps3.np=np
    meta=dict(lighting=api.AREAS)
    v=lamps3.Fixtures(meta,(1.65,1.65,1.05))
    for a in api.AREAS:v.add(a)
    print('lights',v.sources,'rejected',v.rejected)
    assert not v.rejected
    return dict(letters=dict(closed_shells=len(outline.geoms),counters=sum(len(p.interiors)for p in outline.geoms),
                             face_area=outline.area,width=outline.bounds[2]-outline.bounds[0],height=outline.bounds[3]-outline.bounds[1],
                             mesh_faces=solid,volume=vol,surface=area),fixtures=len(api.AREAS),scope=d)
if __name__=='__main__':
    notes=build()
    (D/'logs/gordon_study.json').write_text(json.dumps(notes,indent=1))

