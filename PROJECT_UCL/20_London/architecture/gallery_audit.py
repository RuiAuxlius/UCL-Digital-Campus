"""Read-only geometric check for the two film inserts in a fresh process.

Run in 20_London with
  ../../.venv/bin/python -B architecture/gallery_audit.py --log logs/Rain19.json
No bpy, file output, scene loading or GPU. AABB distances below are
conservative lower bounds, not a certification of walking safety. The main
audit in studio covers the assembled estate including people and foliage.
"""
import os,sys
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
import argparse,json,math
from pathlib import Path
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
D=HERE.parent
sys.path[:0]=list(map(str,(HERE,D,D.parent/'19_Campus',D.parent/'04_Scripts')))
import geo as g,campus_api as cap
import gallery as study,gallery_flaxman as dome,gallery_law as law
import gallery_cinema as cin,gallery_lantern as lantern
import gallery_joinery as furniture,gallery_eastwall as east
import wilkins_inside as old

def check_frame(k,i,t):
    import reel
    p,q,mm,sy,f,stop,roll=reel.lens(i,t)
    c=cap.CAMERAS[k]
    a=(*p,*q,mm,sy,f,stop,roll)
    b=(*c['eye'],*c['target'],c['lens'],c.get('shift',0),c['focus'],c['aperture'],c.get('roll',0))
    assert math.dist(a,b)<1e-6,(i,k,a,b)
    assert abs(c['ratio']-40/17)<1e-6

def project(c,p):
    e=c['eye'];a,b,d=(x-y for x,y in zip(c['target'],e));h=math.hypot(a,b);r=math.hypot(h,d)
    x,y,z=(x-y for x,y in zip(p,e))
    u=(b*x-a*y)/h
    v=(z*h-d*(a*x+b*y)/h)/r
    k=(a*x+b*y+d*z)/r
    if k<.001:return None
    roll=c.get('roll',0)
    co=math.cos(roll);si=math.sin(roll)
    F=c['lens']/36/k
    return (.5+F*(u*co+v*si),.5-F*(v*co-u*si)*40/17)
def frame_check():
    import reel
    eyes=[]
    for i,k in ((10,2020),(11,2030)):
        shot=reel.EDL[i-1]
        assert shot['id']==i
        for j in range(3):check_frame(k+j,i,j*.5)
        nf=shot['last']-shot['first']+1
        for j in range(nf):
            p,q,mm,sy,f,stop,roll=reel.lens(i,j/(nf-1))
            eyes.append(('reel '+str(i),tuple(map(float,p)),.239))
            c=dict(eye=p,target=q,lens=mm,roll=roll)
            if i==10:
                target=(0,lantern.Y,19.04)
                pts=[p for root,group,n,p,r,s in g.REFS if n==lantern.BUD]
                assert len(pts)==32
            else:
                target=east.END.p(0,-.5,east.ZC)
                pts=[east.END.p(*v)for v in (
                    (0,-.51,east.ZC+.676),(0,-.51,east.ZC-.675),
                    (0,-.4,3.437),(-2.68,-.55,4.944),(2.68,-.55,4.944))]
            x,y=project(c,target)
            assert .14<x<.86 and .12<y<.87,(i,j,x,y)
            xy=[project(c,t)for t in pts]
            assert all(t and 0<t[0]<1 and 0<t[1]<1 for t in xy),(i,j,xy)
            if j in (0,nf-1):
                print('Shot',i,'frame',shot['first']+j,'target at',
                      round(1920*x),round(816*y),'px, landmarks in frame',len(xy))
    return eyes

def source_qa():
    # This test invokes only the revised parts and their existing dependencies.
    # The west door, original presses, desks and chairs are not new geometry.
    prior={'Donaldson • desk for twelve','Donaldson • oak chair'}
    prior.update('Donaldson • law press '+str(i)for i in range(5))
    direct=('Drum • ','Inner dome • ','Reading places • ','Terminal bay • ','Nave • ','Vault • ')
    sources=defaultdict(list)
    count=0
    for key,item in g.DATA.items():
        proto,group,mat,smooth,bevel=key
        if (proto and proto in prior)or(not proto and not group.split(' / ')[-1].startswith(direct)):continue
        if mat.startswith('gc'):assert mat in cin.PALETTE
        V,F,I,H=item
        assert all(map(math.isfinite,V)) and not len(V)%3
        assert I and I[0]==0 and 0<=min(F)<=max(F)<len(V)//3
        coords=set()
        for k,start in enumerate(I):
            idx=F[start:I[k+1] if k+1<len(I)else len(F)]
            assert len(idx)>=3
            points=[tuple(V[3*j:3*j+3]) for j in idx]
            face=tuple(sorted(points))
            assert face not in coords,('Duplicate',key,H,k)
            coords.add(face)
            nx=ny=nz=0.
            for (x,y,z),(a,b,c)in zip(points,points[1:]+points[:1]):
                nx+=y*c-z*b;ny+=z*a-x*c;nz+=x*b-y*a
            assert math.hypot(nx,ny,nz)>1e-10,('Collapsed',key,H,k)
        count+=len(I)
        sources[proto].append((group,item))
    assert not {r[2]for r in g.REFS}-{k[0]for k in g.DATA}
    assert sum(k[2]=='gcWriting'for k in g.DATA)==1
    assert {k[2]for k in g.DATA if k[2].startswith('gc')}<=cin.PALETTE.keys()
    seats=[n for p,h,n,loc,rot,s in g.REFS if h==law.ZONE+'Readers and furniture']
    assert seats.count('Donaldson • oak chair')==72
    assert seats.count('Donaldson • desk for twelve')==6
    nums=Counter(r[2]for r in g.REFS)
    assert nums[lantern.FIELD]==8 and nums[lantern.BIG]==16 and nums[lantern.BUD]==32
    assert nums[furniture.TABLE]==6 and nums[furniture.PIER]==16
    refs=sum(1 for p,h,n,v,r,s in g.REFS if n in sources)
    print('Source faces',count,'linked instances',refs,'press tables',6,'seats',72)
    return sources

def route_points(log):
    lines=dict(cap.ROUTES)
    cameras=dict(cap.CAMERAS)
    if log:
        data=json.loads(Path(log).read_text())
        for title,points in data['routes'].items():
            if title in lines and any(v in title for v in ('Donaldson','Flaxman')):
                assert points==lines[title],('Route drift',title)
            lines[title]=points
        for k,c in data['cameras'].items():
            cameras.setdefault(int(k),c)
    points=[];routes=0
    for title,poly in lines.items():
        if not any(-13<x<13 and 7<y<56 and z>=6 for x,y,z in poly):continue
        routes+=1
        for p,q in zip(poly[:-1],poly[1:]):
            n=max(1,math.ceil(math.dist(p,q)/.091))
            for j in range(n+1):
                x,y,z=(a+(b-a)*j/n for a,b in zip(p,q))
                if not(-13<x<13 and 7<y<56 and z>=6):continue
                for dz in(0,.584,1.107):
                    points.append(('routes',(x,y,z-dz),.152))
    print('Walks tested',routes,'eye/chest/knee probes',len(points))
    for k,c in cameras.items():
        x,y,z=c['eye']
        if -13<x<13 and 7<y<56 and z>=6:
            points.append(('CAM',tuple(c['eye']),.156))
    return points

def distances(sources,points):
    # Restrict the face-level tests to the spatial cells containing a probe.
    # Each threshold fits inside one padding cell.
    cell=.661
    bins=defaultdict(list)
    for label,p,r in points:
        bins[tuple(math.floor(x/cell)for x in p)].append((label,p,r))
    lower=defaultdict(lambda:.65)
    failures=[]
    def test(label,pts,probes):
        x,y,z=zip(*pts)
        x,X=min(x),max(x);y,Y=min(y),max(y);z,Z=min(z),max(z)
        for group,(a,b,c),r in probes:
            d=math.hypot(max(0,a-X,x-a),max(0,b-Y,y-b),max(0,c-Z,z-c))
            lower[group]=min(d,lower[group])
            if d<r:failures.append((group,round(d,4),label,(a,b,c)))
    def visit(proto,loc,rot,scale):
        m=g.matrix(rot);a,b,c=loc
        A,B,C=(scale,)*3 if isinstance(scale,(int,float)) else scale
        for label,(V,F,I,H) in sources.get(proto,()):
            p=[]
            for j in range(0,len(V),3):
                x,y,z=V[j]*A,V[j+1]*B,V[j+2]*C
                p.append((a+x*m[0]+y*m[1]+z*m[2],b+x*m[3]+y*m[4]+z*m[5],
                          c+x*m[6]+y*m[7]+z*m[8]))
            limits=[(math.floor(min(t)/cell)-1,math.floor(max(t)/cell)+1)for t in zip(*p)]
            def adj(k):return all(u<=v<=w for (u,w),v in zip(limits,k))
            nearby=[p for k,x in bins.items()if adj(k)for p in x]
            if not nearby:continue
            for k,start in enumerate(I):
                pts=[p[j] for j in F[start:I[k+1] if k+1<len(I)else len(F)]]
                if len(nearby)>72:
                    cells=[range(math.floor(min(t)/cell)-1,math.floor(max(t)/cell)+2)for t in zip(*pts)]
                    probes=[q for i in cells[0]for j in cells[1]for k in cells[2]for q in bins.get((i,j,k),())]
                else:probes=nearby
                if probes:test(label,pts,probes)
    visit(None,(0,0,0),0,1)
    for owner,group,n,p,r,s in g.REFS:
        if not owner and n in sources:visit(n,p,r,s)
    print('Conservative lower bounds, m (capped at .65)',{k:round(lower[k],4)for k in ('reel 10','reel 11','CAM','routes')})
    assert not failures,sorted(failures,key=lambda x:x[1])[:4]
def run(log=None):
    assert 'bpy' not in sys.modules and not g.DATA and not cap.CAMERAS
    study.ACTIVE=('law','flaxman')
    study.prepare()
    dome.high();dome.dome();law.room()
    old.cameras_and_routes()
    study.build()
    src=source_qa()
    pts=frame_check()
    pts+=route_points(log)
    distances(src,pts)
    assert 'bpy' not in sys.modules
    if sys.platform=='darwin':
        import resource
        print('Peak RSS %.1f MB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
    print('PASS • Wilkins interior geometry only')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log')
    run(parser.parse_args().log)
