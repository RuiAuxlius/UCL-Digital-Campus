"""Regression for Flaxman Gallery and the copper roof above it, no bpy.

  cd PROJECT_UCL/20_London
  ../../.venv/bin/python -B tests/gallery_clearance.py
  ../../.venv/bin/python -B tests/gallery_clearance.py --proof

Only the dome, legacy portico entablature, drum, roof deck and its immediate
support are generated. Tests include sealed normal-thickness panels, a true
3D clearance envelope, a continuous 96-vertex junction inside, and the
animated camera range. No assumptions about the rest of the estate.
"""
from pathlib import Path
import os,sys,math
from collections import Counter
for n in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[n]='1'
D=Path(__file__).resolve().parents[1]
sys.path[:0]=list(map(str,(D/'architecture',D,D.parent/'19_Campus',D.parent/'04_Scripts')))
import geo as g,campus_api as cap,portico,raking,lantern,gallery as study
import gallery_lantern as light,gallery_audit as qa,gallery_cinema as film
import wilkins_inside as old,reel
from math import hypot,sqrt,cos,sin,pi,tau,dist

Y=light.Y
ROOF=raking.H+2.5+.076
SLOPE=raking.slope
NORMAL=hypot(1.,SLOPE)
R0,_,Z0=light.surface(0.,light.A4,.07)

def xyz(data):
    return [tuple(data[i:i+3])for i in range(0,len(data),3)]

def faces(item):
    v,j,b,n=item
    pts=xyz(v)
    for i,a in enumerate(b):
        yield [pts[k]for k in j[a:b[i+1]if i+1<len(b)else len(j)]]

def radius(poly):
    # Shortest distance in plan to the face, including its interior.
    inside=False;r=1.e6
    for (a,b,_),(c,d,_)in zip(poly,poly[1:]+poly[:1]):
        b-=Y;d-=Y
        x=c-a;y=d-b
        if (b>0)!=(d>0)and a-x*b/y>0:inside=not inside
        t=max(0.,min(1.,-(a*x+b*y)/max(1.e-15,x*x+y*y)))
        r=min(r,hypot(a+x*t,b+y*t))
    return 0. if inside else r

def panels():
    for s in (-1,1):
        raking.drum_lining(s)
        item,=g.DATA.values()
        v,j,b,n=item
        pts=xyz(v);edges=Counter()
        assert n=='Dark lining'
        assert abs(min(y for x,y,z in pts)+.683)<1.e-5
        assert abs(max(y for x,y,z in pts)-17.577)<1.e-5
        # Test signed distance from both original pitched planes.
        for i,(x,y,z)in enumerate(pts):
            off=(z-ROOF+SLOPE*s*x)/NORMAL
            assert abs(off-(-.065 if i%4<2 else .065))<2.e-6
        for i,u in enumerate(b):
            p=list(j[u:b[i+1]if i+1<len(b)else len(j)])
            edges.update(zip(p,p[1:]+p[:1]))
        assert all(n==1 and edges[(b,a)]==1 for (a,b),n in edges.items())
        d=min(map(radius,faces(item)))
        assert 6.055<d<6.078,d
        print('Lining',s,'closed, projected inside radius %.5f m'%d)
        g.DATA.clear()
    oldz=Z0+.533-.074/2
    oldwidth=2*(ROOF-.065*NORMAL-oldz)/SLOPE
    assert .97<oldwidth<.98
    print('Old exposed strip %.4f m at z %.4f m'%(oldwidth,oldz))

def outside():
    cap.begin([old,study,raking,lantern])
    portico.mesh=g.mesh
    portico.entablature(False)
    portico.cupola(True)
    cap.finish()
    raking.copper()
    lantern.structure()
    assert any(v[3]=='Dark lining'for v in g.DATA.values())
    # Include every pitched, triangular, annular and planar face. The
    # exterior between the occupied gallery and the apex must remain clear.
    best=(1.e5,'')
    count=0
    for key,item in g.DATA.items():
        if key[0]or max(item[0][2::3])<14.5 or min(item[0][2::3])>19.32:continue
        for face in faces(item):
            if max(p[2]for p in face)<14.5 or min(p[2]for p in face)>19.32:continue
            best=min(best,(radius(face),item[3]))
            count+=1
    print('Exterior faces checked',count,'nearest radius through crown height',best)
    assert best[0]>4.84,best
    return best[0]

def inside(clear):
    light.dome()
    film.views(('law','flaxman'))
    for k,shot in ((2020,10),(2030,11)):
        for i in range(3):qa.check_frame(k+i,shot,.5*i)
    print('All six static cameras agree with reel.lens')
    item,=[v for k,v in g.DATA.items()if k[2]=='gcSoffit']
    vertices=xyz(item[0]);apex=vertices[-1][2]
    assert abs(apex-Z0-light.CENTRE_EDGE-light.SAG)<.00001
    assert apex<19.32
    for face in faces(item):
        # From the gallery, the underside is always the front face.
        area=sum(x*(v-Y)-u*(y-Y)for (x,y,_),(u,v,_)in zip(face,face[1:]+face[:1]))
        assert area<-.0000001
    unit=[]
    for key,source in g.DATA.items():
        if key[0]!=light.FIELD:continue
        unit.extend(p for p in xyz(source[0]) if abs(p[2]-Z0-light.CENTRE_EDGE)<.00001)
    assert len(unit)==13,len(unit)
    seam=[]
    for owner,group,name,p,r,scale in g.REFS:
        if name==light.FIELD:seam.extend(g.rotate(unit,p,r))
    join=max(min(dist(a,b)for b in seam)for a in vertices[:96])
    print('96 contacts, maximum model seam error %.3g m, apex %.5f m'%(join,apex))
    assert join<2.e-6
    flowers=[p for owner,group,name,p,r,scale in g.REFS if name==light.BUD]
    assert len(flowers)==32
    assert sum(n==light.BIG for _,_,n,_,_,_ in g.REFS)==16
    shot=reel.EDL[9];margin=clear
    for j in range(shot['first'],shot['last']+1):
        t=(j-shot['first'])/(shot['last']-shot['first'])
        p,q,lens,shift,focus,stop,roll=reel.lens(10,t)
        # A disc is convex. If both endpoints are inside this cylinder,
        # no segment in this frame can meet the exterior roof.
        c=dict(eye=p,target=q,lens=lens,roll=roll)
        for v in flowers+vertices[:96]+[vertices[-1]]:
            margin=min(margin,clear-max(hypot(v[0],v[1]-Y),hypot(p[0],p[1]-Y)))
            u,w=qa.project(c,v)
            assert 0<u<1 and 0<w<1,(j,u,w)
    assert margin>1.
    print(shot['first'],shot['last'],'inclusive, minimum radial clearance %.3f m'%margin)
    print('PASS • Flaxman crown and copper deck')

def proof():
    """Small depth-buffer diagnostic at the actual frame 832 projection.
    The two panels compare the old roof intersection and the repaired
    lining against a common moulding reference. No photometric simulation.
    """
    from array import array
    from PIL import Image,ImageDraw
    from gallery_common import COLOURS
    palette={**COLOURS,**film.PALETTE,**raking.PALETTE}
    f=reel.EDL[9]
    p,q,lens,shift,focus,stop,roll=reel.lens(10,(832-f['first'])/(f['last']-f['first']))
    cam=dict(eye=tuple(p),target=tuple(q),lens=lens,roll=roll)
    cx,cy=qa.project(cam,(0.,Y,Z0+.496))
    size=368;bg=(232,226,217)
    canvas=Image.new('RGB',(2*size+18,size+61),(34,36,40))
    pens=ImageDraw.Draw(canvas)
    forward=tuple((b-a)/dist(p,q)for a,b in zip(p,q))
    def project(pt):
        px,py=qa.project(cam,pt)
        k=sum((a-b)*d for a,b,d in zip(pt,cam['eye'],forward))
        return (px-cx)*1428+size/2,(py-cy)*606.9+size/2,1./k
    def render(old_):
        im=Image.new('RGB',(size,size),bg);pix=im.load()
        depth=array('f',[0.])*(size*size)
        def tri(a,b,c,col):
            x,y,z=a;u,v,w=b;h,j,k=c
            left=max(0,math.ceil(min(x,u,h)));right=min(size-1,math.floor(max(x,u,h)))
            low=max(0,math.ceil(min(y,v,j)));hi=min(size-1,math.floor(max(y,v,j)))
            if right<left or hi<low:return
            u-=x;v-=y;h-=x;j-=y;w-=z;k-=z
            d=u*j-v*h
            if abs(d)<1.e-8:return
            for b in range(low,hi+1):
                index=b*size+left
                for a in range(left,right+1):
                    m=((a-x)*j-(b-y)*h)/d
                    n=((b-y)*u-(a-x)*v)/d
                    if m>=-.00001 and n>=-.00001 and m+n<=1.00001:
                        r=z+w*m+k*n
                        if r>depth[index]:depth[index]=r;pix[a,b]=col
                    index+=1
        def show(key,item,o=(0.,0.,0.),rot=0,sc=(1.,1.,1.)):
            v,j,b,n=item
            pts=xyz(v)
            if isinstance(sc,(float,int)):sc=(sc,)*3
            if key[0]:pts=g.rotate([(x*sc[0],y*sc[1],z*sc[2])for x,y,z in pts],o,rot)
            h=palette[key[2]]
            color=tuple(int(h[j:j+2],16)for j in (0,2,4))
            points=[project(x)for x in pts]
            for i,u in enumerate(b):
                ids=j[u:b[i+1]if i+1<len(b)else len(j)]
                if all(pts[j][2]<17.81 for j in ids):continue
                for a,e in zip(ids[1:],ids[2:]):
                    tri(points[ids[0]],points[a],points[e],color)
        for owner,group,name,xyz0,r,s in g.REFS:
            if owner or name not in (light.FIELD,light.BIG,light.BUD):continue
            if name==light.BIG and xyz0[2]<17.:continue
            for key,item in g.DATA.items():
                if key[0]==name:show(key,item,xyz0,r,s)
        if not old_:
            for key,item in g.DATA.items():
                if key[2]=='gcSoffit' or item[3]=='Dark lining':show(key,item)
        else:
            cen=project((0.,Y,Z0+.496))
            rim=[project(((R0-.537)*cos(k*tau/96),Y+(R0-.537)*sin(k*tau/96),Z0+.496))
                 for k in range(97)]
            for a,b in zip(rim,rim[1:]):tri(cen,a,b,(191,177,163))
            for s in (-1,1):
                def lower(x,y):return project((s*x,y,ROOF-.065*NORMAL-SLOPE*x))
                a=lower(.0,11.);b=lower(4.,11.);c=lower(4.,17.577);d=lower(.0,17.577)
                tri(a,b,c,(118,99,84));tri(c,d,a,(118,99,84))
        return im
    for i,label in enumerate(('Before    /    continuous pitched lining','After    /    deck cut back to drum')):
        x=6+i*(size+6)
        canvas.paste(render(i==0),(x,28))
        pens.text((x+4,6),label,fill=(245,240,232))
    pens.text((10,size+36),'Flaxman  /  0832    |    geometric depth check, unlit projection    |    common ornament reference',fill=(209,206,197))
    canvas.save(Path(__file__).with_suffix('.png'))

if __name__=='__main__':
    assert not g.DATA and 'bpy'not in sys.modules
    panels()
    inside(outside())
    if '--proof'in sys.argv:proof()
    assert 'bpy'not in sys.modules
    if sys.platform=='darwin':
        import resource
        print('Peak RSS %.1f MiB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576))
