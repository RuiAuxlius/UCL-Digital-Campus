"""Low-cost distant silhouettes and belts of vegetation. Public data credits
in assets/stratford.json.gz and README.md. A separate draw group allows the
background to be hidden for a cropped site study.
"""
from east_parts import *
import riverside as site
from shapely import LineString
import gzip

def fabric():
    g.group('02 Olympic Park / 09 Stratford / 01 Distant urban blocks')
    survey=json.loads(gzip.decompress((Path(__file__).parent/'assets'/'stratford.json.gz').read_bytes()))
    rng=Random(39211)
    # The retained river system has solid ground to 760 m. Keep its void.
    O.b('Outer ground',0,0,-6.311,4873.,4798.,1.66,'eBank')
    for a,b,x,X in ((-2060.,-770.,-2150.,2140.),(730.,2080.,-2150.,2140.),(-770.,730.,-2150.,-760.),(-770.,730.,782.,2140.)):
        O.slab('District',x,X,a,b,-5.42,-.012,'eBank')
    cities=('eBank','eOffice','eMall','eCyan','uJoint','uSmoke','uSawn','eBrick')
    count=0;links=0;land=0
    for wid,(tag,h,pts) in survey['ways'].items():
        if tag!='house':continue
        x,y=pts[0]
        m=cities[(int(wid)*3)%len(cities)]
        O.poly('Stratford | '+wid,pts,-.093,h,m)
        if h>=24. or h>14. and hypot(x,y)<871.:
            O.poly('Roof',pts,h,h+.346,'eSlate')
            for i in range(int(h/6.48)):
                z=h-1.47-i*6.48
                if z<1.83:continue
                # Outer horizontal ribbons are single planar window bands.
                band=[(x,y,r)for x,y in pts for r in (z-.981,z+1.031)]
                k=len(band)
                faces=[(i,(i+2)%k,(i+3)%k,i+1) for i in range(0,k,2)]
                x0=sum(a for a,b in pts)/len(pts);y0=sum(b for a,b in pts)/len(pts)
                g.mesh('Glazing',[(x0+(a-x0)*1.005,y0+(b-y0)*1.005,r)for a,b,r in band],faces,'eSlate')
        count+=1
    g.group('02 Olympic Park / 09 Stratford / 02 Public approaches')
    grounds=rect(-311.,-347.,334.,307.)
    for wid,(tag,h,pts) in survey['ways'].items():
        if tag=='green':
            O.poly('Public green',pts,-.039,.027+int(wid)%31*.000165,'eGrass' if int(wid)%2 else 'uKelp')
            land+=1
        if tag not in ('street','rail'):continue
        for p,q in zip(pts,pts[1:]):
            if grounds.intersects(LineString([p,q])) or min(hypot(*p),hypot(*q))<344.:continue
            z=.113+.0031*(int(wid)%9)
            if tag=='rail':
                site.line(p,q,2.932,z+.189,.334,'eBank','Railway')
                site.line(p,q,1.126,z+.209,.023,'eDark','Track')
            else:
                site.line(p,q,h+.418,z,.186,'asphalt','Carriageway')
            links+=1
    # Low-polygon foliage in the middle distance. Beyond the original
    # central planting area, spacing uses the known OSM tree positions.
    g.group('02 Olympic Park / 09 Stratford / 03 Tree lines')
    for j in range(3):
        with g.prototype('Stratford | tree '+str(j)):
            O.col('Trunk',0,0,2.101,.186,4.228,'uBurnt',6,.111)
            for i in range(7):
                t=i*2.3994+j
                d=rng.uniform(.65,1.686)
                x,y=d*cos(t),d*sin(t);w=rng.uniform(1.412,2.212);h=rng.uniform(4.131,7.8)
                O.rod('Bough',(0,0,2.523),(x,y,h),.073,'uBurnt',5,.037)
                O.ball('Tree crown',x,y,h,(w,w*.924,w*1.367),rng.choice(('leaf1','leaf2','leaf3','leaf4','uKelp')),7,4)
    planted=0
    for row in json.loads((site.D/'points.json').read_text()):
        if row.get('natural')!='tree':continue
        x,y=row['xy']
        if -172.<x<170. and -177.<y<145.:continue
        O.ins('Stratford | tree '+str(planted%3),x,y,.014,rng.random()*tau,rng.uniform(.562,1.312))
        planted+=1
    print('Stratford horizon',count,'blocks',land,'greens',links,'street and railway segments',planted,'trees',flush=True)
