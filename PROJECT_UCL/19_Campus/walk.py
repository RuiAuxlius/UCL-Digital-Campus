"""Arc-length sampling along registered routes, with look-ahead around corners."""
import bisect
from mathutils import Vector
def animate(cam,col,routes):
    result={}
    for i,(title,raw) in enumerate(routes.items(),90):
        points=[Vector(raw[0])];lengths=[0.]
        for value in raw[1:]:
            v=Vector(value);d=(v-points[-1]).length
            if d<.002:continue
            lengths.append(d+lengths[-1]);points.append(v)
        total=lengths[-1]
        def loc(v):
            if v<=0:return points[0].copy()
            if v>=total:return points[-1].copy()
            k=bisect.bisect_right(lengths,v)
            return points[k-1].lerp(points[k],(v-lengths[k-1])/(lengths[k]-lengths[k-1]))
        ob=cam(i,title,points[0],points[1],23.5,col)
        last=int(total*24/1.23)+1;ob['frames']=last;ob['walk_metres']=total
        prev=None
        for frame in list(range(1,last,3))+[last]:
            dist=total*(frame-1)/(last-1)
            v=loc(dist);q=loc(dist+1.38)-loc(dist-.76)
            if q.length<.01:q=loc(dist+.2)-loc(dist-.2)
            q.z*=.58
            rot=q.to_track_quat('-Z','Y').to_euler()
            if prev:rot.make_compatible(prev)
            ob.location=v;ob.rotation_euler=rot
            for name in ('location','rotation_euler'):ob.keyframe_insert(data_path=name,frame=frame)
            prev=rot
        for l in ob.animation_data.action.layers:
            for st in l.strips:
                for b in st.channelbags:
                    for c in b.fcurves:
                        for k in c.keyframe_points:k.interpolation='LINEAR'
        result[title]=dict(id=i,frames=last,length=round(total,2))
    return result
