"""Paths follow the supplied eyes in metres. Bend radii shrink with the adjacent legs."""
import bisect
from math import *
import itertools

FPS=24


def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def hermite(t):
    u=max(0.,min(1.,t))
    return u*u*(3-2*u)


def nearest(angle,reference):
    return reference+remainder(angle-reference,tau)


def angles(a,b):
    x,y,z=(j-i for i,j in zip(a,b))
    return -atan2(x,y),atan2(z,max(.00001,hypot(x,y)))


def rail(points,cut=.26):
    p=[]
    for v in points:
        if not p or dist(p[-1],v)>.002:
            p.append(tuple(v))
    if len(p)<2:raise ValueError('zero length rail')
    out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        ab,bc=dist(a,b),dist(b,c)
        f=min(.425*ab,.425*bc,cut)
        u,v=mix(b,a,f/ab),mix(b,c,f/bc)
        for j in range(11):
            t=j/10.
            m=mix(mix(u,b,t),mix(b,v,t),t)
            if dist(m,out[-1])>1e-6:out.append(m)
    out.append(p[-1])
    ds=[0.]+list(itertools.accumulate(dist(a,b)for a,b in zip(out,out[1:])))
    def at(q):
        if q<=0:return out[0]
        if q>=ds[-1]:return out[-1]
        i=bisect.bisect_right(ds,q)
        return mix(out[i-1],out[i],(q-ds[i-1])/(ds[i]-ds[i-1]))
    return ds[-1],at


def sample(name,points,start,look=None,cut=.26,speed=1.05):
    length,at=rail(points,cut)
    n=max(28,ceil(length/.034))
    pos=[];yaw=[];pitch=[]
    for i in range(n+1):
        s=length*i/n
        pos.append(at(s))
        # Taper the view through a corner while the feet remain on the route.
        a,b=at(s-.36),at(s+.86)
        ang,alt=angles(a,b)
        alt=.42*min(.51,max(-.51,alt))-.076
        if look is not None:
            tx,ty=angles(pos[-1],look)
            t=hermite(1-(length-s)/min(length*.78,2.75))
            ang+=t*remainder(tx-ang,tau)
            alt+=t*(ty-alt)
        yaw.append(nearest(ang,yaw[-1]) if yaw else ang)
        pitch.append(alt)
    def smooth(a,w):
        return [sum(a[min(n,max(0,i+j))]*(w+1-abs(j)) for j in range(-w,w+1))/(w+1)**2 for i in range(n+1)]
    for _ in range(2):
        yaw=smooth(yaw,8)
        pitch=smooth(pitch,6)
    ds=length/n
    unit=[max(ds/speed,hypot(a-b,c-d)/radians(54.))for a,b,c,d in zip(yaw,yaw[1:],pitch,pitch[1:])]
    # Feather speed reductions around every turn. The gaze limit applies to pitch as well.
    for i in range(1,n):unit[i]=max(unit[i],unit[i-1]*.89)
    for i in range(n-2,-1,-1):unit[i]=max(unit[i],unit[i+1]*.89)
    ts=[0.]+list(itertools.accumulate(unit))
    ramp=min(.47,ts[-1]*.22)
    frames=ceil((ts[-1]+ramp)*FPS)
    keys=[]
    for j in range(frames+1):
        t=(ts[-1]+ramp)*j/frames
        if t<ramp:s=t*t/(2*ramp)
        elif t>ts[-1]:s=ts[-1]-(ts[-1]+ramp-t)**2/(2*ramp)
        else:s=t-ramp*.5
        i=min(n-1,max(0,bisect.bisect_right(ts,s)-1))
        f=(s-ts[i])/(ts[i+1]-ts[i])
        r=mix((yaw[i],pitch[i]),(yaw[i+1],pitch[i+1]),f)
        keys.append((start+j,*at(ds*(i+f)),pi/2+r[1],0.,r[0]))
    max_turn=max(degrees(hypot(a[4]-b[4],a[6]-b[6])) for a,b in zip(keys,keys[1:]))
    max_step=max(dist(a[1:4],b[1:4])for a,b in zip(keys,keys[1:]))
    return dict(name=name,eye_nodes=points,length_m=round(length,3),first=start,last=start+frames,
                frames=len(keys),peak_turn_deg=round(max_turn,4),peak_step_m=round(max_step,5),
                target=look,keys=keys)


def rails(module,routes):
    out=[];n=1
    for name,pts in routes.items():
        q=sample(name,pts,n,getattr(module,'LOOK_END',{}).get(name),
                 getattr(module,'CUT',{}).get(name,.26),getattr(module,'SPEED',1.05))
        out.append(q);n=q['last']+1
    return out

