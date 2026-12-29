"""24 fps continuous human-scale camera through the asymmetric entry and dog-leg stairs."""
from math import *
from mathutils import Vector,Euler
import bpy,cameras
# seconds • X Y • heading (degrees from +Y to +X) • eye pitch
P=[(0,-7.55,-67.81,59,2),(2.4,-4.1,-67.83,43,2),(4.8,-1,-67.19,12,4),(6.7,-.44,-65.03,1,5),(11,-.27,-58.54,0,5),(18,.06,-48.22,-3,6),(24,.42,-39.18,-16,7),(29,1.18,-31.82,1,8),(34,3.42,-24.89,15,8),(39,6.39,-18.28,9,6),(44,9.19,-11.95,0,3),(45.5,9.45,-10.04,-2,2),(49,9.45,-6.84,-23,1),(50.5,9.03,-6.07,-69,1),(51.7,8.05,-6.05,-88,2),(54.4,5.85,-6.03,-90,1),(58.5,.74,-6.02,-35,10),(59.9,.03,-5.24,0,12),(64.7,.0,-.76,0,15),(67.5,0,2.67,9,22),(69.25,.2,3.52,49,18),(71.55,.35,3.65,148,4),(73,.36,3.63,180,-5)]
def ease(t):return t*t*(3-2*t)
def interp(t,pts):
    j=next((i for i in range(len(pts)-1) if t<=pts[i+1][0]),len(pts)-2)
    a,b=pts[j:j+2];p=pts[max(0,j-1)];q=pts[min(len(pts)-1,j+2)]
    u=max(0,min(1,(t-a[0])/(b[0]-a[0])));v=ease(u);dt=b[0]-a[0]
    out=[]
    for k in range(1,len(a)):
        ma=(b[k]-p[k])/(b[0]-p[0]);mb=(q[k]-a[k])/(q[0]-a[0])
        if (b[k]-a[k])*(a[k]-p[k])<=0:ma=0
        if (q[k]-b[k])*(b[k]-a[k])<=0:mb=0
        out.append((1-v)*a[k]+v*b[k]+dt*u*(1-u)*((1-u)*ma-u*mb))
    return out
def level(x,y):
    if y<-10.195:return 0
    if x>8.233:return min(1.815,max(0,(y+10.195)*1.815/3.2))
    if x>6.033:return 1.815+min(1,max(0,(8.233-x)/2.2))*.99
    return 2.805+min(1,max(0,(y+5.38)/4.48))*2.64
def pose(f):
    t=(f-1)/24
    if f<=1752:
        x,y,yaw,pitch=interp(t,P);z=level(x,y)+1.673
        E=lambda a,b:ease(max(0,min(1,(t-a)/(b-a))))
        pitch+=49*E(55.75,61.75)+6*E(61.75,64.4)-55*E(64.4,69.3)
        g=min(1,t*.5,max(0,(68-t)*.55))
        return (x+.012*sin(5.28*t)*g,y,z+g*.012*sin(10.56*t)),(radians(90+pitch),.0015*g*sin(5.28*t),radians(-yaw)),23,.044
    if f<=2064:
        u=(f-1753)/311;x=-14.2-17.2*u;y=-17.95-.26*sin(pi*u)-1.25*ease(max(0,(u-.64)/.36))
        return (x,y,1.68+.009*sin(42*pi*u)),(radians(95+.7*sin(pi*u)),0,radians(53+27*ease(u))),25,.058
    if f<=2400:
        u=(f-2065)/335;a=-.6+1.12*ease(u)
        p=(106*sin(a),-23-106*cos(a),90-10*ease(u))
        return p,(Vector((0,-18,3))-Vector(p)).to_track_quat('-Z','Y').to_euler(),38,0
    u=(f-2401)/287
    return (0,-49+6*ease(u),1.72),(radians(93.4),0,0),27,.12
def animate(s):
    c=cameras.get(11);s.frame_start=1;s.frame_end=2688;s.render.fps=24
    for i,n in [(1,'01  Gower Street'),(163,'02  Main Quadrangle'),(1093,'03  Ascending the portico'),(1753,'04  The Slade'),(2065,'05  Aerial'),(2401,'06  A day at UCL')]:
        s.timeline_markers.new(n,frame=i)
    for f in sorted(set(list(range(1,2689,4))+list(range(1748,1759))+list(range(2060,2071))+list(range(2396,2407))+[2688])):
        loc,rot,ln,sh=pose(f);c.location=loc;c.rotation_euler=rot;c.data.lens=ln;c.data.shift_y=sh
        for pr in ['location','rotation_euler']:c.keyframe_insert(data_path=pr,frame=f)
        for pr in ['lens','shift_y']:c.data.keyframe_insert(data_path=pr,frame=f)
    secondary(s)
    s.frame_set(1)
# Independent one-take exploration of the southern campus. Fully editable.
def secondary(s):
    c=cameras.get(21)
    way=[(0,78.18,-67.96,0,4),(8,78.18,-56.94,-4,5),(16,78.17,-44.9,8,6),(23,78.17,-34.54,-9,7),(27,78.05,-28.84,-32,6),(29,76.6,-26.95,-80,3),(31,73.92,-26.68,-49,3),(33,72.1,-25.17,-9,5),(40,72,-14.32,8,6),(44,72.13,-8.44,40,6),(46,73.68,-6.64,83,3),(54,85.81,-6.6,90,4),(66,103.62,-6.6,90,2),(73,114,-6.61,101,5),(81,126,-6.64,72,2),(90,139.6,-6.77,101,6),(98,151.47,-6.94,117,5),(105,161.97,-7.21,96,3),(112,172.06,-6.93,125,11),(120,183.38,-7.28,104,14),(128,195.17,-7.5,79,7),(136,206.68,-7.59,109,15),(144,218.25,-7.62,106,8),(151,228.31,-7.7,85,4),(158.4,238.51,-7.56,106,8),(160,238.65,-7.56,149,9)]
    for f in list(range(1,3841,5))+[3840]:
        t=(f-1)/24;x,y,yaw,pitch=interp(t,way)
        c.location=(x,y,1.683+.011*sin(10.24*t));c.rotation_euler=(radians(90+pitch),0,-radians(yaw))
        for pr in ['location','rotation_euler']:c.keyframe_insert(data_path=pr,frame=f)
