"""Place each exterior in the correct archived grid or its own tangent plane.
Metre geometry is regenerated from the shipped GeoJSON, not a live geocoder.
"""
from math import radians
import json
from shapely.affinity import affine_transform,rotate,translate
from shapely.ops import unary_union
from shapely.geometry import shape
from catalogue import G,ROOT
from fabric import *
from housing import terrace
from street import street
from landmarks import tower,pearl,broadcast,boatshed,observatory

DB=json.loads((G/'register.json').read_text())
GEOS={f['id']:f for f in json.loads((G/'exterior.geojson').read_text())['features']}
def frame(s):return DB['sites'][s]['frame']
def polygon(i,s):
    p=shape(GEOS[i]['geometry'])
    F=frame(s)
    x,y=F['origin_lon_lat'];e,n=F['m_per_degree'];a=radians(F['bearing_of_y'])
    C,S=cos(a),sin(a)
    return affine_transform(p,[C*e,-S*n,S*e,C*n,-C*e*x+S*n*y,-S*e*x-C*n*y])
def info(i):
    return dict(osm=i,**{**DB['blocks'][str(i)],**GEOS[i]['properties']})
def split(p,b,world):
    """Separate major changes in roof plane. Cuts follow existing re-entrant corners.
    Heights on these cuts are interpreted from local 1 m profiles, in metres.
    """
    i=b['osm']
    cuts=[]
    def add(g,h,n,style=None):
        cuts.append((g,h,n,style or b['style']))
    if i==53368756:
        # 103 Camley. DSM at 1m resolves a 39–41 m crown, a 32 m spine
        # and lower returns. The short wing's break is oblique in plan.
        # Group cuts stop at the original building polygon.
        add(box(-5.50,24.96,14.,37.07),39.97,12)
        add(box(-39.,9.31,7.77,55.),32.37,10)
        add(box(8.55,-9.21,24.,19.),25.67,8)
        add(box(-23.,-6.75,24.,19.),30.79,9)
        add(box(-18.,-29.01,-.81,-6.74),21.49,6)
        add(Polygon([(18.39,-36.22),(39.,-38.),(39.,-8.),(8.23,-12.)]),16.73,5)
        add(p,12.52,4)
    elif i==-11606852:
        add(box(-22.1,9.52,-9.4,34),16.62,5)
        add(box(-21.,8.,39.,34.),14.54,4)
        add(box(-46.,-39.,-9.73,-6.28),8.32,2)
        add(box(14.405,-19.,36.,-6.77),3.67,1,'pavilion')
        add(p,6.41,2)
    elif i==-17498853:
        add(box(15.,-34.,36.,-7.4),29.63,9)
        add(box(-40.,-34.,36.,-7.07),24.23,7)
    elif i==136629911:
        add(box(-12.9,3.59,29.,18.),22.17,7)
    elif i==1107194844:
        # Host wing inside OSM's similarly named larger polygon. Do not
        # construct a second, coincident building or fill the whole court.
        add(world(40770436),25.34,5)
        add(box(-39.,-18.1,-26.,1.9),16.67,3)
        add(p,5.57,1,'pavilion')
    if not cuts:
        yield p,b
        return
    full=p.area;total=0;made=[]
    for q,h,n,t in [*cuts,(p,b['height'],b['levels'],b['style'])]:
        a=p.intersection(q)
        p=p.difference(q)
        for g in polygons(a):
            made.append([g,h,n,t])
    # Absorb tiny residual polygons from intersecting slightly skewed survey
    # edges into their longest common neighbour before generating exposures.
    merged=[]
    for g,h,n,t in sorted(made,key=lambda q:-q[0].area):
        if g.area<8. and merged:
            best=max(merged,key=lambda q:g.boundary.intersection(q[0].boundary).length)
            fused=best[0].union(g)
            if fused.geom_type=='Polygon':best[0]=fused;continue
        merged.append([g,h,n,t])
    for g,h,n,t in merged:
        total+=g.area
        yield g,{**b,'height':h,'levels':n,'style':t,'local_profile':True}
    assert abs(total-full)<.9,(i,full,total)
def bodies(entry):
    e=DB['entries'][entry];site=e['site']
    ids=e['blocks']
    P={i:polygon(i,site)for i in ids}
    roofparts=unary_union([P[i]for i in ids if info(i)['section']=='component'])
    for i in ids:
        b=info(i);p=P[i];base=b['base']
        if b['section']=='component':
            other=next(k for k in ids if info(k)['section']=='envelope')
            p=p.intersection(P[other]);base=info(other)['base']
        elif b['section']=='envelope':
            p=p.difference(roofparts)
        x,y=b['xy']
        theta=180+frame(site)['bearing_of_y']-b['front']
        def local(q):return rotate(translate(q,-x,-y),-theta,origin=(0,0))
        for part,j in split(local(p),b,lambda k:local(polygon(k,site))):
            for g in polygons(part):
                if g.area<.21:continue
                center=g.centroid
                yield g,j,(x,y,base),theta,translate(rotate(g,theta,origin=(0,0)),x,y)
def builder(b):
    return {'here':broadcast,'cubitt':terrace,'regency':terrace,'montague':terrace,'tav':terrace,'dome':observatory,'astro':observatory,'pearl':pearl,'pyramid':tower,'boathouse':boatshed}.get(b['style'],street)

def model(site):
    pieces=[x for k in DB['sites'][site]['entries']for x in bodies(k)]
    for j,(g,b,origin,theta,p) in enumerate(pieces):
        x0,y0,z0=origin
        # Do not hang windows through a common wall. Adjacent sites not in this
        # plate are unknown, so an unverified return stays illustrative.
        neighbours=unary_union([q for i,(_,other,o,_,q) in enumerate(pieces)
            if j!=i and p.distance(q)<.8 and o[2]+other['height']-z0>.67*b['height']])
        C,S=cos(radians(theta)),sin(radians(theta))
        def contact(f,t):
            if neighbours.is_empty:return False
            x,y,z=f.xyz(f.L*t,-.357,0.)
            return neighbours.covers(Point(x0+C*x-S*y,y0+S*x+C*y))
        m=Mesh()
        builder(b)(m,g,b,contact)
        assert m.count()>=8,(site,b)
        yield m,b,origin,theta,p
if __name__=='__main__':
    import sys,resource
    for site in sys.argv[1:]or DB['sites']:
        print(site,sum(m.count() for m,b,origin,theta,p in model(site)),int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576),'MiB',flush=True)

