"""Removable props in the interval configuration.

Juvenile foliage and a larger rubber plant on irregular branches.
All leaves are individual closed surfaces. No cutout textures.
"""
from bentham16_parts import *

def lamina(p,a,length,width,lift,droop,twist,shade,big,rng):
    # A cupped lamina with a bowed spine. Use a real lower surface
    # so the leaf is also visible from a seated viewpoint.
    ca=cos(a);sa=sin(a)
    vs=[];fs=[];n=7 if big else 6
    across=(-1.,-.41,0.,.48,1.)if big else (-1.,0.,1.)
    count=len(across)
    for j in range(n):
        t=j/(n-1)
        span=sin(pi*t)**.674*(1.048-.251*t)+.021
        l=t*length
        arch=lift*t-droop*t*t+.147*length*sin(pi*t)
        for k,u in enumerate(across):
            side=span*width*u+t**2*length*twist
            z=arch+width*span*(.187*abs(u)+twist*t*u*2.)+.043*width*sin(7*t+u)
            vs.append((p[0]+l*ca-side*sa,p[1]+l*sa+side*ca,p[2]+z))
            if j and k:
                i=j*count+k
                fs.append((i-count-1,i-1,i,i-count))
    count_v=len(vs)
    # Each exposed edge joins to the lower surface. The side faces close
    # both tips, even on leaves less than 50 mm in length.
    edges={}
    for face in fs:
        for m,q in zip(face,face[1:]+face[:1]):
            if (q,m) in edges:edges.pop((q,m))
            else:edges[m,q]=1
    thick=.0013 if big else .00068
    under=[(x,y,z-thick)for x,y,z in vs]
    lower=[tuple(i+count_v for i in reversed(face))for face in fs]
    fs.extend(lower)
    fs.extend([(q,m,count_v+m,count_v+q)for m,q in edges])
    mesh('Cupped leaf',vs+under,fs,shade,True)
    if rng.random()<(.42 if big else .34):
        spine=vs[count//2::count]
        for j in range(2):
            tube(spine[j],spine[j+1],.0013 if big else .00074,'Limebud','Pale midrib',5)

def pot(big=False):
    rng=Random(1937 if big else 1826)
    radius=.186 if big else .066
    height=.376 if big else .123
    scale=height/.123
    f=P
    mat='Cill' if big else 'Madder'
    f.post(0,0,.0025*scale,radius*.813,.005*scale,'Chocolate','Underside',20)
    f.post(0,0,.01*scale,radius*.927,.012*scale,mat,'Saucer',23,radius*.981)
    f.ring(0,0,.016*scale,radius*.967,.002*scale,'Walnut','Saucer lip',23,5)
    f.post(0,0,.063*scale,radius*.691,.104*scale,mat,'Ceramic pot',24,radius*.978)
    f.post(0,0,.115*scale,radius*1.016,.017*scale,mat,'Rim',24,radius*1.027)
    f.post(0,0,.121*scale,radius*.923,.008*scale,'Chocolate','Potting mix',24)
    f.post(0,0,.105*scale,radius*.973,.003*scale,'Earth' if big else 'GlazedRed','Hand-painted band',24)
    f.ring(0,0,.124*scale,radius*.982,.0028*scale,mat,'Rolled edge',23,5)
    for k in range(9):
        ang=k*tau/9
        r=radius*rng.uniform(.538,.809)
        f.post(r*cos(ang),r*sin(ang),.125*scale,.005*scale,.003*scale,rng.choice(('Burr','Coir','Umber')),'Bark',6)
    for k in range(3):
        a=k*2.13+.3
        h=(.99,.85,.733)[k]if big else (.174,.116,.082)[k]
        offset=radius*(.153 if k==0 else .314)
        p=(offset*cos(a),offset*sin(a),height*.983)
        total=7 if big else 5
        for j in range(total):
            t=(j+1)/total
            q=(offset*cos(a)+.156*h*t*cos(a+.81*t),
               offset*sin(a)+.161*h*t*sin(a-.44*t),height+t*h)
            r=(.011 if big else .00272)*(1.026-.491*t)
            tube(p,q,r,'Burr' if big and t<.6 else 'Olive','Woody stem',7,r*.994)
            phi=a+j*2.434+rng.uniform(-.34,.34)
            length=rng.uniform(.169,.257) if big else rng.uniform(.065,.108)
            if j==total-1:length*=.739
            arm=length*.291
            p0=(q[0]+arm*cos(phi),q[1]+arm*sin(phi),q[2]+arm*.753)
            tube(q,p0,r*.475,'Myrtle' if big else 'Olive','Leaf stalk',6,r*.302)
            shade=rng.choice(('Jade','Myrtle','Leaf','Herb','Clover')if t<.78 else('Fern','Olive','Clover','Lichen'))
            curve=(.131+.624*t)*length
            drop=rng.uniform(.261,.613)*length
            lamina(p0,phi,length,length*rng.uniform(.211,.346),curve,drop,rng.uniform(-.243,.182),shade,big,rng)
            p=q

def build():
    group('09 • Interval planting')
    with kit('Window plant'):pot()
    with kit('Rubber plant'):pot(True)
    # The terrace returns are intentionally sparser than the garden side.
    for x,y,n,at,scale in [
        (-10.44,WINS[1],.301,-.172,1.),(-10.44,WINS[0],-.263,-.153,.748),
        (10.44,WINS[0],-.266,-.179,.891),(10.44,WINS[1],.714,-.125,.889)]:
        p=Frame(x,y,a=pi/2 if x<0 else -pi/2)
        p.use('Window plant',n,at,1.0975,.183*x+y,(scale,scale,scale))
    for x,y,a,s in ((-9.25,53.981,.719,1.19),(8.784,39.285,.44,.91),(-5.165,51.34,.08,.79)):
        position('Rubber plant',x,y,0,a,(s,s,s))

