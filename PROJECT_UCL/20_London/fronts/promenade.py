"""Three walks on the public pavement, referenced to the actual study transforms.

The title is also a permanent lookup in viewer/guide3.py. Keep the stationing
(separate from the direction of gaze) stable when changing a camera pan.
Run this file alone to test the surface and cast before a Blender assembly.
"""
from pathlib import Path
import sys, json, math, argparse, subprocess
from shutil import copyfile
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from curb_plans import world, sides, raster, D
L=D/'logs'
# x and y offsets in metres from the street origin. Positive gaze angles turn
# towards a frontage, measured from the nominal forward axis along the pavement.
plans={
 'huntley': (2200,'Huntley Street • University Street past the Ionic porch',22.5,1.637,
    [(-3.73,-3.23),(2.26,-3.41),(7.61,-3.107),(11.85,-2.812),
     (14.13,-2.803),(17.51,-3.09),(21.003,-3.17)],
    [(-3.73,24,13),(-1,27,15),(2,38,19),(5.4,20,11),(7.94,37,15),
     (9.6,55,19),(11.26,89,13),(12.17,91,11),(15.93,29,5),(18.27,24,14),(21.1,13,6)]),
 'malet': (2201,'Malet Place • Torrington Place past Block U',24.,1.638,
    [(50.21,-4.219),(46.52,-4.26),(42.23,-4.614),(35.3,-3.84),(25.13,-3.977),
     (14.32,-4.012),(5.16,-3.673),(1.51,-3.74)],
    [(50.21,41,11),(47.47,62,15),(44.9,47,18),(38.5,20,6),(35,32,10),
     (31.9,50,17),(29,35,16),(24.64,21,14),(21,24,25),(18,32,26),
     (14.6,12,7),(10,23,6),(7.8,53,14),(6,63,17),(3.18,46,5),(1.51,78,4)]),
 'gordon': (2202,'Gordon Square • Nos 16 to 26 by the area railings',25.,1.698,
    [(.101,-4.731),(7.2,-4.827),(18.8,-4.807),(32.02,-4.89),
     (41.4,-4.732),(50.1,-4.952),(60.52,-4.789),(69.9,-4.951),(76.83,-4.8)],
    [(.1,64,14),(1.622,81,15),(5.82,19,9),(11.4,12,8),(16,32,19),
     (20.8,39,22),(24.211,23,10),(27.347,47,12),(30.11,53,11),
     (33.78,22,4),(40.21,16,1),(44.83,35,-3),(47.19,54,-4),(51.02,28,9),
     (54.83,38,24),(57.77,35,25),(61.05,16,10),(65.53,19,7),
     (69.3,29,9),(71.91,45,13),(74.31,56,12),(76.83,87,4)])
}
def station(name,alignment=None):
    index,title,lens,h,stations,pans=plans[name]
    if alignment is not None:stations=alignment
    (a,b),(u,v),_=sides[name]
    direction=math.atan2(v-b,u-a)
    x0=stations[0][0]
    sign=1 if x0<stations[-1][0] else -1
    def y_series(points):
        cols=np.array(points).T
        return PchipInterpolator(sign*(cols[0]-x0),cols[1:].T,axis=0)
    step=abs(stations[-1][0]-x0)
    grid=np.linspace(0.,step,1+math.ceil(step/.018))
    centre=np.column_stack([x0+sign*grid,y_series(stations)(grid)])
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
    size=d[-1]
    n=int(24*size/1.23)+1
    pos=np.linspace(0,size,n)
    at=np.interp(pos,d,grid)
    xy=world(name,np.column_stack([x0+sign*at,y_series(stations)(at)]))
    xyz=np.c_[xy,np.full(n,h)]
    sigma=.329
    pan=gaussian_filter1d(np.radians(y_series(pans)(at)),sigma*24,axis=0,mode='nearest')
    theta=direction+sign*(pan[:,0]-math.pi*.5)
    angles=np.c_[math.pi/2+pan[:,1],np.zeros(n),theta]
    keys=np.r_[np.arange(0,n-1,3),n-1]
    delta=np.diff(angles[keys],axis=0)/np.diff(keys)[:,None]
    p=float(np.linalg.norm(np.degrees(delta),axis=1).max())
    assert p<1.65,(title,p)
    record=dict(id=index,frames=n,length=round(float(size),2),angle_step=p,smoothing=sigma)
    way=xyz[np.r_[np.arange(0,n-1,8),n-1]].round(5).tolist()
    assert abs(sum(math.dist(i,j) for i,j in zip(way,way[1:]))-record['length'])<.01
    return title,trackdict(record,way,lens,keys,xyz,angles)
def trackdict(record,way,lens,keys,xyz,angles):
    # Carry the actual positions sampled from the linear F-curves into preflight.
    points=np.stack([np.interp(np.arange(len(xyz)),keys,v[keys]) for v in xyz.T],axis=1)
    return dict(record=record,way=way,lens=lens,keys=keys+1,positions=xyz[keys],angles=angles[keys],trace=points)
def install(info):
    import bpy
    from workshop import frame
    sys.path.insert(0,str(D))
    from fastcurves import curves
    group=bpy.data.collections.new('178   /   Walks • Street studies')
    bpy.context.scene.collection.children.link(group)
    for name in plans:
        title,m=station(name)
        row=m['record']
        assert title not in info['tracks'] and row['id'] not in [x['id']for x in info['tracks'].values()]
        info['tracks'][title]=row
        info['routes'][title]=m['way']
        ob=frame(m['positions'][-1],m['positions'][0],row['id'],title,group,m['lens'])
        ob.rotation_euler=m['angles'][0]
        ob['frames']=row['frames']
        ob['walk_metres']=row['length']
        ob['Peak rotation ° per frame']=row['angle_step']
        ob.data.dof.focus_distance=7.5
        curves(ob,m['keys'],{'location':m['positions'],'rotation_euler':m['angles']})
        print('Walk',title,row,flush=True)
def rehearse(scene,source,radius):
    tag='TerraceTest'
    m=json.loads((L/(scene+'.json')).read_text())
    meta={k:m[k] for k in ('traffic','cycles','actors','seated','sha256')}
    meta.update(name=tag,tracks={})
    cams={};labels={}
    for name in plans:
        title,data=station(name)
        r=data['record'];k=str(r['id'])
        p=data['trace']
        test=raster(source,np.c_[p[:,:2],p[:,2]-1.637],r=radius)
        fail=np.flatnonzero(test[:,1]<.5)
        print(title,round(r['angle_step'],3),'deg/frame',len(p),'poses',len(fail),'blocked',flush=True)
        if len(fail):print('First and last:',p[fail[[0,-1]]],flush=True)
        assert not len(fail) and ((p[:,2]-test[:,0]>1.2)&(p[:,2]-test[:,0]<2.05)).all()
        meta['tracks'][title]=r
        cams[k]=p.astype('<f4');labels[k]=title
    np.savez_compressed(L/(tag+'_eyes.npz'),**cams)
    for suffix,data in [('',meta),('_eyes',labels)]:
        (L/(tag+suffix+'.json')).write_text(json.dumps(data,ensure_ascii=False))
    copyfile(L/(scene+'_motion.npz'),L/(tag+'_motion.npz'))
    subprocess.run([sys.executable,'-B',D/'tools/motioncheck.py',tag],check=True)
    assert not json.loads((L/(tag+'_motion.json')).read_text())['flags']
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--master',default='UCL_012')
    ap.add_argument('--walk',type=Path,default=D/'viewer/build/bloomsbury/walk3.ucl')
    ap.add_argument('--radius',type=float,default=.435)
    a=ap.parse_args()
    rehearse(a.master,a.walk,a.radius)
