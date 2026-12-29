from mathutils import Vector,Euler
from math import radians,pi
def walking(s,tracks):
    cam=next(o for o in s.objects if o.name.startswith('CAM 90 '))
    cam.data.lens=19.75
    # Time as fractional distance, heading clockwise from true north and pitch.
    keys=[(0,-42,15),(.066,-64,23),(.143,-79,22),(.224,-119,26),(.31,-139,23),(.357,-131,21),(.449,-24,15),(.495,11,10),(.557,58,7),(.647,69,11),(.748,81,17),(.85,85,16),(.947,83,13),(1,116,9)]
    f=cam['frames']
    for layer in cam.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    if c.data_path!='rotation_euler':continue
                    for pt in c.keyframe_points:
                        u=(pt.co.x-1)/(f-1);j=next(k for k in range(len(keys)-1) if u<=keys[k+1][0]+1e-5)
                        a,b=keys[j:j+2];q=(u-a[0])/(b[0]-a[0]);q=q*q*(3-2*q)
                        angle=a[1]+q*(b[1]-a[1]);pitch=a[2]+q*(b[2]-a[2])
                        pt.co.y=[radians(90+pitch),0,radians(-angle)][c.array_index]
                    c.update()
