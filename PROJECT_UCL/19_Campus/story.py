"""An edit in world space. A single Blender camera with scene-unit dolly moves and cuts."""
from mathutils import Vector
from math import pi,sin,cos
# seconds, master shot, longitudinal motion, transverse motion, crane
CUTS=[(6,0,0,0,0),(4,41,.57,.84,.31),(5,42,2.76,0,.024),(3,45,.89,.12,0),
      (3,46,.51,-.37,.09),(5,50,1.31,.27,.27),(4,88,.23,.83,.21),(4,38,.59,.39,.081),
      (4,72,.65,-.61,-.057),(4,34,1.375,-.17,-.047),(4,58,1.23,.24,0),
      (4,62,.63,.21,.11),(5,66,1.43,-.375,.51),(5,-1,0,0,0)]
def create(cam,col,views):
    if not all(k in views for _,k,*_ in CUTS if k>0):return []
    movie=cam(120,'Inside Bloomsbury · Twelve rooms',(0,-30,1.7),(0,0,10),29,col)
    data=movie.data;movie['frames']=1440;data.clip_start=.045
    start=1;edits=[]
    for length,k,dolly,slide,crane in CUTS:
        frames=length*24
        if k>0:
            key=views[k];eye=Vector(key['eye']);focus=Vector(key['target']);lens=key['lens']
            forward=(focus-eye).normalized();forward.z=0;forward.normalize()
            right=forward.cross(Vector((0,0,1))).normalized()
            name=key['name']
        else:
            name='Quadrangle' if k==0 else 'Dome'
        edits.append(dict(first=start,last=start+frames-1,camera=k,label=name))
        for j in range(frames):
            v=j/(frames-1);u=.57*v+.43*(.5-.5*cos(pi*v))
            if k==0:
                p=Vector((-2.18+2.1*u,-43.62+8.7*u,1.596+.34*u));q=Vector((0,3.1,9.56+1.69*u));f=26
            elif k<0:
                p=Vector((-31.43+10.37*u,-36.17-3.05*u,25.8+6.73*u));q=Vector((.1,12.11,21.11+2.83*u));f=44
            else:
                p=eye+forward*(dolly*u)+right*(slide*(u-.55))+Vector((0,0,(u-.24)*crane))
                q=focus+right*(slide*(.18-u*.31))+Vector((0,0,.18*crane*u));f=lens
            rot=(q-p).to_track_quat('-Z','Y').to_euler()
            if j:rot.make_compatible(prev)
            prev=rot.copy()
            movie.location=p;movie.rotation_euler=rot;data.lens=f
            for prop in ('location','rotation_euler'):movie.keyframe_insert(data_path=prop,frame=start+j)
            data.keyframe_insert(data_path='lens',frame=start+j)
        start+=frames
    for datablock in (movie,data):
        for layer in datablock.animation_data.action.layers:
            for strip in layer.strips:
                for channel in strip.channelbags:
                    for curve in channel.fcurves:
                        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    assert start==1441
    return edits
