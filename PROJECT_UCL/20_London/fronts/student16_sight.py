"""Static visual controls for selected 016 cameras. No renderer or bpy.
Use metre-space camera rays to the five pendants and the entrance letters.
The occlusion check samples the recorded people at every available time.
It deliberately does not classify visibility through vegetation or glass.
"""
import json,math,os
os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
import student16 as m

ORIGIN=np.array((m.X,m.Y,0.))
CAMERAS={nr:(np.array(a)+ORIGIN,np.array(b)+ORIGIN,lens)
         for nr,name,a,b,lens in m.cameras()}
CAMERAS['2602a']=(np.array((31.99,94.6,1.63)),np.array((35.12,87.5,2.2)),17.95)

def project(nr,world):
    p,q,lens=CAMERAS[nr]
    front=q-p;front/=np.linalg.norm(front)
    right=np.cross(front,(0.,0.,1.));right/=np.linalg.norm(right)
    up=np.cross(right,front)
    v=np.asarray(world)-p
    d=v@front
    assert np.min(d)>.02
    return .5+lens/36*np.stack((v@right,-(v@up)*16/9),axis=1)/d[:,None]

def lettering():
    # Mirror the extrusion at the leading face, including real glyph heights.
    y=88.625;h=.196;tracking=.041
    seq=[m.glyph(False,c) for c in 'Student Centre']
    x=m.X+.5*h*(sum(w for w,_,_ in seq)+tracking*(len(seq)-1))
    out=[]
    for w,uv,_ in seq:
        out.extend([(x-h*i,y,3.939+h*j)for i,j in uv])
        x-=h*(w+tracking)
    return np.asarray(out)

def persons():
    path=m.D/'logs/UCL_015_motion.npz'
    actors={}
    with np.load(path)as data:
        for key in data.files:
            if not key.startswith('p'):continue
            p=data[key][:,:3]
            p=p[((p>=(19.,87.8,-.76)) & (p<=(49.,109.,1.))).all(axis=1)]
            if len(p):actors[key]=np.unique(p,axis=0)
    return actors

def check(nr,sign,actors):
    q=project(nr,sign)
    low=q.min(0);high=q.max(0)
    p=CAMERAS[nr][0]
    rays=sign[[sign[:,0].argmin(),sign[:,0].argmax(),sign[:,2].argmin()]]
    rays=np.vstack((rays,sign.mean(0)))
    near=[];contacts=[]
    for key,feet in actors.items():
        # Generous figures for a heavy coat. The umbrella has a separate
        # broader envelope which also bounds the whole body in this test.
        r,h=(.72,2.43)if key=='p136'else(.387,2.005)
        base=np.min(np.linalg.norm(feet[:,:2]-p[:2],axis=1))
        near.append((base,key))
        for i,v in enumerate(rays):
            u=v-p
            # Slab intersections against all available actor positions.
            direction=np.where(abs(u)<1e-9,1e-9,u)
            lo=(feet-p-(r,r,0.))/direction
            hi=(feet-p+(r,r,h))/direction
            start=np.maximum(np.minimum(lo,hi).max(1),0)
            end=np.minimum(np.maximum(lo,hi).min(1),1)
            if np.any(start<=end):contacts.append([key,i])
    dist,key=min(near)
    return dict(camera=nr,letter_bounds_unit=np.stack((low,high)).round(5).tolist(),
                width_4k=round(3840*(high[0]-low[0]),2),
                closest_xy_m=round(float(dist),4),closest=key,possible_intersections=contacts)

def main():
    sign=lettering();actors=persons()
    docs=[check(nr,sign,actors)for nr in ('2602a',2600,2602,2632,2633,2634,2635)]
    points=np.array([j[:3]for j in m.forum.FRONT_ROW])
    fit=project(2631,points)
    fit=fit[fit[:,0].argsort()]
    # The spread is two facing pages. The 16:9 crop does not have the
    # book's aspect. Compare only the horizontal intervals and centres.
    marks=np.array([300.,396.,508.,604.,700.])/1076.
    rms=float(np.sqrt(np.mean((fit[:,0]-marks)**2)))
    report=dict(
      assumptions='Horizontal 36 mm sensor, 16:9 frame. Four sight rays to entrance lettering, UCL_015 sampled figures only. No tree, umbrella geometry or optical simulation.',
      sightlines=docs,forum=dict(camera=2631,projected_xy=fit.round(5).tolist(),
                   nominal_photo_x=marks.round(5).tolist(),rms_fraction_x=round(rms,6)))
    out=m.D/'tests/Student16/sight.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
    print('Horizontal RMS on five shade centres',round(rms,5))
    for d in docs:print(d['camera'],d['width_4k'],d['closest_xy_m'],d['possible_intersections'])
    assert docs[0]['possible_intersections']
    assert all(not row['possible_intersections']for row in docs[1:])
    assert rms<.025 and docs[4]['width_4k']>670

if __name__=='__main__':main()
