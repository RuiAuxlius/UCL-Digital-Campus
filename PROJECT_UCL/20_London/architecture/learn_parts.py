"""Metric components for public study spaces."""
from math import sin,cos,pi,tau,atan2,hypot,sqrt,ceil,dist,radians
from random import Random
from functools import wraps
from bartlett_parts import Frame
import geo as g
import campus_api as api

PALETTE=dict(stSteel='595957',stShadow='35332e',stDark='292829',stIvory='dedbd0',
    stWarm='cfbea8',stPutty='A89882',stGrout='938A79',stOak='ba9065',stBronze='524634',
    stTrim='4d5659',stMoss='698237',stPine='1f5452',stLime='868f52',stTeal='386a75',
    stBurgundy='782f38',stEarth='886449',stGrey='5c6061',stPaper='EEE8CE',
    stLeather='332722',stRim='ac9767',stCheviot='1C1A1B',stDrab='78634E',
    stReed='B89050',stWax='AE805D',stChalk='EBD3AC',stTawny='6c5442',
    stOcher='BF974F',stRust='9A4B38',stCobalt='11355B',stAqua='318090',stSnow='f5f4ef',
    stInk='222f36',stPewter='868d90',stFibre='a89a8a',stFan='423F38',stFlax='c8ad89',
    stLinen='d4c7b4',stFlint='676058',stCord='48484a',stSalt='e1ddd9',stGreen='396344')

def replace_during(mod,name,**fn):
    """Scope edits to one old generator. Avoid retaining hooks on common primitives."""
    old=getattr(mod,name)
    marker=tuple(sorted(fn))
    if marker in getattr(old,'_learning',()):return
    @wraps(old)
    def scope(*a,**kw):
        saved={n:getattr(mod,n)for n in fn}
        try:
            for n,f in fn.items():setattr(mod,n,f(saved[n]))
            return old(*a,**kw)
        finally:
            for n,v in saved.items():setattr(mod,n,v)
    scope._learning=(*getattr(old,'_learning',()),marker)
    setattr(mod,name,scope)

def skip(*names):
    def choose(fn):
        def emit(label,*a,**kw):
            if label not in names:return fn(label,*a,**kw)
        return emit
    return choose

def loft(f,name,mat,rows,n=16,drape=None):
    """Closed elliptical sections (height,x,y,rx,ry). Optional local carving."""
    v=[];faces=[]
    for i,(z,x,y,rx,ry) in enumerate(rows):
        for j in range(n):
            t=tau*j/n
            a=x+rx*sin(t);b=y-ry*cos(t);h=z
            if drape:a,b,h=drape(i,t,a,b,h)
            v.append(f.p(a,b,h))
            if i:
                k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                faces.append((k,l,l+n,k+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
    g.mesh(name,v,faces,mat,True)

def filament(f,pts,r,m,n='Moulding',s=7):
    """Smoothly joined varying-radius tubing around an arbitrary spatial path."""
    from math import sqrt
    def unit(a):
        d=max(1e-9,sqrt(sum(i*i for i in a)));return tuple(i/d for i in a)
    def cross(a,b):return tuple(a[i]*b[j]-a[j]*b[i]for i,j in ((1,2),(2,0),(0,1)))
    v=[];faces=[];u=None
    for i,p in enumerate(pts):
        d=unit(tuple(a-b for a,b in zip(pts[min(i+1,len(pts)-1)],pts[max(i-1,0)])))
        if u is None:u=(1,0,0) if abs(d[0])<.92 else (0,1,0)
        w=unit(cross(d,u));u=unit(cross(w,d));rad=r[i] if isinstance(r,(tuple,list))else r
        for j in range(s):
            t=j*tau/s
            v.append(f.p(*(a+rad*(b*cos(t)+c*sin(t))for a,b,c in zip(p,u,w))))
            if i:
                k=(i-1)*s+j;l=(i-1)*s+(j+1)%s
                faces.append((k,l,l+s,k+s))
    faces.extend((tuple(reversed(range(s))),tuple(range(len(v)-s,len(v)))))
    g.mesh(n,v,faces,m,True)

def apply_materials():
    import bpy,finishes
    for k,c in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        N=m.node_tree.nodes;L=m.node_tree.links;bs=N.get('Principled BSDF')
        if not bs or N.get('Learning · grain'):continue
        metal=k in ('stBronze','stTrim','stPewter','stRim','stSteel','stFan')
        fabric=k in ('stCheviot','stMoss','stTeal','stDrab','stBurgundy','stFlax','stPine','stFibre','stLinen','stCord')
        wood=k in ('stOak','stEarth','stPutty')
        if k=='stWax':
            bs.inputs['Roughness'].default_value=.46;bs.inputs['Coat Weight'].default_value=.089
        if not (fabric or metal or wood or k in ('stReed','stLeather','stWarm','stIvory','stSalt')):continue
        def node(n,t,x,y):
            ob=N.new('ShaderNode'+n);ob.name=t;ob.label=t;ob.location=x,y;return ob
        src=node('NewGeometry','Learning · grain',-1100,70)
        v=node('VectorMath','Direction',-896,70);v.operation='MULTIPLY';v.inputs[1].default_value=(29,25,2)if wood else (14,108,91) if metal else (1,1,1)
        L.new(src.outputs['Position'],v.inputs[0])
        a=node('TexNoise','Tonal variation',-660,110);L.new(v.outputs[0],a.inputs['Vector'])
        a.inputs['Scale'].default_value=3 if metal or wood else 296 if fabric else 165 if k=='stReed' else 24
        a.inputs['Detail'].default_value=3.;a.inputs['Roughness'].default_value=.65
        r=node('ValToRGB','Tonality',-430,270);L.new(a.outputs['Fac'],r.inputs[0])
        dif=.28 if wood or fabric else .19 if metal else .095
        for e,x,b in zip(r.color_ramp.elements,(.24,.76),(1-dif,1+dif)):
            e.position=x;e.color=tuple(min(1.,v*b)for v in finishes.rgb(c)[:3])+(1.,)
        L.new(r.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump','Surface relief',-354,-73)
        bump.inputs['Distance'].default_value=.00033 if metal else .0011
        bump.inputs['Strength'].default_value=.29
        L.new(a.outputs[0],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.31 if metal else .89 if fabric else .39 if wood else .44
        if metal:bs.inputs['Metallic'].default_value=.84
        if wood:bs.inputs['Coat Weight'].default_value=.26
        if fabric:bs.inputs['Sheen Weight'].default_value=.31


def study_details():
    """Extra geometry written once into the shared library furniture prototypes."""
    ref='Institute • library catalogue terminal'
    if any(p==ref and m=='stInk' for p,_,m,*_ in g.DATA):return
    f=Frame()
    with g.prototype(ref):
        # Existing keyboard is 362 mm across. The individual rows are offset.
        for j in range(4):
            for i in range(15):
                if j==0 and 5<=i<=10:continue
                f.b((i-7)*.0215+.0027*j,-.259+.029*j,.044,.018,.021,.007,'stInk','Keycap')
        f.b(.012,-.259,.044,.122,.02,.007,'stInk','Space bar')
        f.b(0,-.032,.446,.473,.003,.042,'stCobalt','Catalogue masthead')
        f.text('Library     /     Search',-.074,-.035,.446,.021,'stSalt',depth=.0007)
        f.b(-.102,-.033,.359,.096,.003,.006,'stSteel','Search prompt')
        f.b(.202,-.035,.202,.028,.012,.004,'stSnow','Status')
        for j in range(3):
            x=(j-1)*.136
            f.b(x,-.031,.276,.111,.003,.069,'stSalt','Card')
            f.b(x-.033,-.035,.276,.031,.003,.052,('stRust','stCobalt','stTeal')[j],'Book')
            for k in range(3):f.b(x+.017,-.036,.287-k*.011,.055-.006*k,.003,.004,'stFlint','Item description')
        f.b(.245,-.221,.045,.011,.04,.012,'stSteel','Wheel')
        filament(f,[(.246,-.142,.014),(.242,-.103,.014),(.189,-.071,.013),(.193,.079,.01),(.133,.096,.01)],.0026,'stInk','Mouse cable',5)
        for k in range(7):f.b((k-3)*.036,.024,.451,.021,.008,.039,'stShadow','Vent')
    with g.prototype('Institute • desk still life'):
        a=f.sub(.07,0,.138,.08)
        a.b(0,.088,0,.132,.0025,.001,'stOcher','Embossed rule')
        a.b(0,-.099,0,.12,.0025,.001,'stOcher','Embossed rule')
        a.text('FIELD NOTES',0,.056,.001,.018,'stOcher',angle=0,depth=.0004)
        for j in range(4):
            a.c(0,-.021,.001+j*.0005,.043-j*.009,.0007,('stOcher','stCobalt')[j%2],'Bookplate',12)
        for j in range(3):
            for k in(-1,1):
                f.b(-.044,k*.083,.024+.045*j,.008,.008,.034,'stRim','Headband')
    with g.prototype('IOE • suspended trough'):
        for y in (-.068,.068):f.b(0,y,-.425,1.937,.013,.016,'stSnow','Lip')
        for j in range(14):f.b((j-6.5)*.134,0,-.441,.009,.121,.021,'stPewter','Louvre')
    with g.prototype('IoA • dome fitting'):
        f.c(0,0,-.086,.183,.022,'stRim','Lampholder',16)
        for j in range(6):
            t=tau*j/6
            f.c(.183*cos(t),.183*sin(t),-.085,.007,.023,'stSteel','Screw',6)

