"""Blue-hour setting for the public frontage of the Bloomsbury Theatre.
Uses original stroke paths and dark polished channel faces with lit returns.
Photographic references in research/GordonLight.md, with notes on date.
"""
from math import *
from random import Random
import geo
from geo import box,beam,cyl,mesh,group
from wings import Face
import campus_api as api
K='130 Bloomsbury Theatre / '
PALETTE=dict(btCase='133895',btSide='396de3',btLens='f0eee5',btBaffle='23232c',btTerne='695f57',
             btChase='515065',btDrip='32323c',btCanopyMain='7189ae',btCanopySide='6e88ac',
             btLEDstrip='70adff',btOpal='fff2cd',btBronze='6d5f56',btLight='fdf4e1',
             btVeneer='afb2a3',btSplit='d6d1bd',btBlack='17171b',btRubber='2e2b2b',btFrost='bcbbb5',
             btLouvre='4e403a',btBatten='f1e5c7',btAir='a8abb3',btFilter='2e354b')
MAIN=(5.926,17.578,91.178,93.742,3.598,6)
SIDE=(-21.523,-14.769,91.208,93.281,4.531,4)
def ease(p,t):
    # Retain the pen angle at the return, rounding the joints of long strokes.
    pts=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        L=dist(a,b);M=dist(b,c)
        r=min(.36,t/L,t/M)
        A=[q+r*(u-q)for u,q in zip(a,b)]
        C=[q+r*(u-q)for u,q in zip(c,b)]
        if (a[0]-b[0])*(c[0]-b[0])+(a[1]-b[1])*(c[1]-b[1])>L*M*.745:
            pts.append(b);continue
        for w in (0.,.25,.5,.75,1.):
            pts.append(tuple((1-w)**2*u+2*w*(1-w)*q+w*w*v for u,q,v in zip(A,b,C)))
    return [*pts,p[-1]]
def drawing(word,width):
    import shapely as sh
    ink=[]
    for j,path in enumerate(word):
        # Hand-drawn stroke profiles. The long downstrokes are heavier than
        # the joining lines. Keep the small counters in the lettering open.
        r=.039
        if j<2:r=(.061,.045)[j]
        elif j==2:r=.044
        elif path[0][0]>width-.541:r=.0365
        line=ease(path,.062 if j<3 else .051)
        s=(9.631/width)
        q=[((x-width/2)*s,4.446+z*s)for x,z in line]
        ink.append(sh.LineString(q).buffer(r,quad_segs=5,join_style='round',cap_style='round'))
    # Snap far below the light-trap width to remove sub-millimetre needle faces.
    sign=sh.union_all(ink)
    sign=sh.set_precision(sign.buffer(.0045,quad_segs=3).buffer(-.0045,quad_segs=3),.00008)
    sign=sh.simplify(sign,.00092,preserve_topology=True)
    sign=sh.orient_polygons(sign)
    assert sign.is_valid
    return sign
def layer(f,outline,back,front,paint,name):
    import shapely as sh
    # A welded extrusion with genuine holes for B, O, R, A. Keep triangulated
    # caps on both sides of every shell. The mesh is also exported to Metal.
    for part in sh.get_parts(outline):
        ring={};ids=[]
        for wire in (part.exterior,*part.interiors):
            ids.append([ring.setdefault(tuple(v),len(ring))for v in list(wire.coords)[:-1]])
        np=len(ring)
        xyz=[f.p(x,t,z) for t in (back,front) for x,z in ring]
        faces=[];area=0.
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            vv=[ring[tuple(p)] for p in list(tri.exterior.coords)[:-1]]
            if not sh.is_ccw(tri.exterior):vv.reverse()
            assert len(vv)==3
            area+=tri.area
            faces.append(tuple(reversed(vv)));faces.append(tuple(i+np for i in vv))
        assert abs(area-part.area)<.00002
        for chain in ids:
            for i,j in zip(chain,chain[1:]+chain[:1]):faces.append((i,j,j+np,i+np))
        mesh(name,xyz,faces,paint)
def lettering(word,width):
    f=Face(11.412,93.627,pi)
    outline=drawing(word,width)
    group(K+'03 Entrance / Cobalt lettering')
    layer(f,outline,-.158,-.069,'btCase','Channel returns')
    layer(f,outline,-.06895,.005,'btSide','Luminous edge')
    layer(f,outline,.00505,.011,'btLens','Silver face')
    group(K+'03 Entrance / Letter supports')
    # Side rails, brackets and rear fixings, set behind the lit body of the strokes.
    for z in (4.511,4.797):
        f.rod((-4.853,-.251,z),(4.843,-.251,z),.0164,'btBaffle',10)
    for i,x in enumerate((-4.492,-3.327,-1.621,-.214,1.181,2.653,4.388)):
        f.b(x,-.244,4.309,.035,.053,1.057,'btChase','Angle bracket')
        f.b(x,-.266,3.869,.159,.161,.017,'btTerne','Anchor')
        for dx in (-.059,.059):cyl('Head',f.p(x+dx,-.264,3.889),.016,.021,'brushedMetal',6)
        for z in ((4.489,4.751) if i%2==0 else (4.592,)):
            f.rod((x,-.231,z),(x,-.129,z),.013,'btBaffle',9)
        f.rod((x,-.246,4.743),(x,-.995,3.825),.021,'btTerne',10)
        for a in (-1,1):
            f.b(x+a*.029,-.245,4.716,.005,.049,.105,'btTerne','Cleat')
        # A small loop of black cable between the channel and steel support.
        pp=[(x+.066*sin(u*.5),-.168-.151*u,4.574-.129*sin(pi*u)) for u in (j/7 for j in range(8))]
        for a,b in zip(pp,pp[1:]):f.rod(a,b,.0041,'btRubber',6)
    for x in (8.329,11.61,14.856):
        api.area('Gordon | Blue letters',(x,93.282,4.717),22.,2.532,.46,
                 (x,91.218,4.383),(.053,.136,1.))
    return outline

def canopy(main):
    """A thin, edge-lit suspended laminate. A pair of outriggers carries each joint."""
    a,b,c,d,z,n=MAIN if main else SIDE
    w=b-a;D=d-c;L=w/n;C=(a+b)/2;v=(c+d)/2
    mat='btCanopyMain'if main else 'btCanopySide'
    group(K+('02 Entrance / Glass and steel'if main else '33 Café / Canopy'))
    for y in (d-.052,c+.069):
        box('Edge fascia',(C,y,z+.192),(w+.061,.093,.143),'btDrip')
        for h in (.117,.256):box('Flange',(C,y,z+h),(w+.061,.166,.011),'btTerne')
        box('Neon track',(C,y-.004,z+.055),(w,.025,.021),'btChase')
    for i in range(n):
        x=a+(i+.5)*L
        box('Laminated panel',(x,v,z),(L-.034,D-.061,.021),mat)
        for y in (c+.038,d-.038):
            box('Green cut edge',(x,y,z-.004),(L-.069,.016,.021),'btLEDstrip')
        for s in (-1,1):
            xx=x+s*(.5*L-.028)
            box('Side light',(xx,v,z-.005),(.018,D-.073,.023),'btLEDstrip')
            # Exposed steel angle, bottom lips and block fasteners.
            xx=x+s*(.5*L-.132)
            box('Bearing bar',(xx,v,z+.147),(.051,D+.018,.271),'btDrip')
            for zz in (.025,.268):
                box('Flitch',(xx,v,z+zz),(.112,D+.001,.014),'btTerne')
            for u in (-1,1):
                y=v+u*(.5*D-.186)
                box('Retainer',(xx,y,z-.018),(.129,.053,.012),'btBronze')
                cyl('Panel pin',(xx,y,z-.028),.012,.011,'brushedMetal',7)
                for q in (-.044,.044):
                    cyl('Clamping bolt',(xx+q,y,z+.278),.013,.016,'brushedMetal',6)
        # Masked lamps, to illuminate the nearby real wall and stonework.
        api.area('Gordon | Edge light',(x,v,z-.074),18.91 if main else 16.8,L*.76,D*.49,
                 (x,c-.157,z-.862),(.072,.263,1.))
    for x in (a,b):
        box('End return',(x,v,z+.133),(.051,D+.017,.264),'btDrip')
    # Left-hand suspended return visible against the dark brick pier.
    x=b-.056 if main else a+.061
    box('Glazed end cheek',(x,v,z-.682),(.022,D-.075,1.327),mat)
    for zz in (z-.087,z-1.341):
        box('End frame',(x,v,zz),(.058,D-.047,.047),'btBronze')
    box('Exposed blue edge',(x,d-.045,z-.681),(.022,.018,1.303),'btLEDstrip')
    # Keep the four-level threshold bright but let the blue belong to the glass.
    if main:
        api.area('Under the glass',(10.611,91.778,3.443),56.,3.918,.281,
                 (10.484,93.784,.788),(1.,.835,.642))
        stair()
    else:
        api.area('Gordon | Steps south',(-17.423,92.261,4.368),51.,3.163,1.51,
                 (-16.394,92.209,1.338),(1.,.89,.722))
        for j in range(11):
            x=-13.927-.304*j;h=.082+(1.795-.082)*(j+1)/11
            box('Stair glow',(x+.003,92.204,h-.033),(.018,1.772,.016),'btLight')
def stair():
    group(K+'04 Street / Four treads')
    for j in range(4):
        z=.091+(.707-.091)*(j+1)/4;y=95.026-j*.322
        for s in (-1,1):
            x=10.929+s*2.554
            box('Pale return',(x,y-.161,z-.025),(.019,.322,.042),'btSplit')
            box('Side shadow',(x,y-.161,z-.049),(.014,.321,.008),'btTerne')
        box('Under nosing',(10.929,y+.001,z-.036),(5.11,.006,.018),'btLight')
        box('Cast nib',(10.929,y+.003,z-.057),(5.107,.011,.018),'btVeneer')
        for i in range(15):box('Division',(8.445+i*.351,y+.001,z-.101),(.004,.003,.077),'btSplit')
    # Small warm light below the outward section of each rail.
    for x in (8.473,10.506,13.395):
        beam('Handrail strip',(x,94.85,1.134),(x,93.902,1.59),.0071,'btLight',8)
        beam('Handrail end',(x,93.895,1.59),(x,93.226,1.59),.023,'brushedMetal',14)
        if x==13.395:continue
        api.area('Gordon | Landing',(x,94.181,1.403),6.51,.089,.906,
                 (x,94.366,.461),(1.,.844,.691))
def clerestory():
    # Warm light on all ten concrete soffits, spaced behind the drip.
    group(K+'01 Gordon Street / Clerestory washers')
    for j in range(10):
        x=10.544-3.319*(j+.5)
        y=91.867
        box('Washer',(x,y,12.776),(.382,.155,.095),'btBaffle')
        box('Frosted lens',(x,y,12.828),(.332,.086,.012),'btOpal')
        api.area('Gordon | Arch',(x,y,12.866),31.,.341,.091,(x,92.183,14.496),(1.,.717,.419))
        if j%2==0:
            x=10.544-3.319*j
            for dx in (-.071,.071):
                box('Upright',(x+dx,92.584,7.718),(.041,.062,3.183),'btBaffle')
                box('Linear light',(x+dx,92.62,7.74),(.023,.024,3.099),'btBatten')
            box('Receiver',(x,92.626,6.041),(.23,.107,.141),'btTerne')
            api.area('Gordon | Reveal',(x,92.776,7.695),24.7,.219,3.076,
                     (x,92.47,7.614),(1.,.778,.541))

def poster_band():
    # Individual programme panels on the brick knee wall facing Gordon Street.
    # Keep the adjacent café and passage sightlines unobstructed.
    from westend_parts import flyer
    group(K+'33 Café / Programme')
    for j in range(2,9):
        x=10.544-3.319*(j+.5)
        f=Face(x,91.322,pi)
        if x<-17.324:continue
        for i in range(3):
            q=f.offset((i-1)*.851)
            flyer(q,1.611,i+4*j,.561,.724,.027)
            q.b(0,.058,1.216,.243,.032,.04,'btBronze','Cartouche')
        f.b(0,.031,2.04,3.044,.044,.022,'btTerne','Display head')
def views():
    for k,title,p,q,l in [
        (2059,'Gordon Street • reading the lettering',(17.793,95.832,2.723),(14.811,93.511,4.621),32.981),
        (2060,'Gordon Street • blue return',(18.936,96.186,1.689),(11.418,93.241,3.565),21.94),
        (2061,'Gordon Street • two canopies',(-2.03,119.777,3.551),(-2.14,92.13,5.143),23.88),
        (2062,'Gordon Street • wet flagstones',(15.793,98.419,1.433),(10.864,92.121,2.721),22.57),
        (2063,'Gordon Street • the changing light',(-9.04,97.463,1.39),(-17.363,92.308,2.291),27.62),
        (2064,'Gordon Street • arch lights',(4.274,99.635,2.130),(3.024,92.207,11.274),19.13)]:
        api.camera(k,title,p,q,l)
def laminate(f,m,main):
    a,b,c,d,z,n=MAIN if main else SIDE
    pitch=(b-a)/n
    x,y,h=f.xyz(f.p,-2271,558)
    start=f.calc('SUBTRACT',x,a,-2017,818,'West edge')
    u=f.calc('DIVIDE',start,pitch,-1810,782,'Panel period')
    u=f.calc('FRACT',u,0.,-1591,768,'Cut glass')
    u=f.calc('SUBTRACT',u,.5,-1384,816)
    u=f.calc('ABSOLUTE',u,0.,-1179,784)
    dist=f.calc('SUBTRACT',.5,u,-962,774)
    du=f.calc('MULTIPLY',dist,pitch,-734,754)
    dy=f.calc('SUBTRACT',y,.5*(c+d),-1773,256)
    dy=f.calc('ABSOLUTE',dy,0.,-1518,208)
    dv=f.calc('SUBTRACT',.5*(d-c),dy,-1242,198)
    dw=f.calc('MINIMUM',du,dv,-503,681,'Distance to edge')
    fall=f.calc('MULTIPLY',dw,-8.779,-271,647)
    gain=f.calc('EXPONENT',fall,.0,-67,643,'Internal falloff')
    n=f.noise(f.p,43.71,3.337,-667,-219,'Dried droplets',.624)
    s=f.map(n,.369,.725,.856,1.31,-409,-134,'Weathering')
    glow=f.calc('MULTIPLY',gain,s,186,535,'Diffusion')
    g=f.calc('MULTIPLY_ADD',glow,3.69,403,429,'Blue wash')
    f.N['Blue wash'].inputs[2].default_value=.119
    power=f.knob('Gordon Street • dusk',1.,334,251)
    light=f.calc('MULTIPLY',g,power,624,388,'Edge radiance')
    rough=f.map(n,.311,.72,.053,.168,456,-117,'Blotting')
    f.set(Roughness=rough,Metallic=.741,Base_Color=(.37,.49,.59,1.),
          Normal=f.bump(n,.149,.00046,801,-133,'Mineral deposit'))
    fres=f.n('Fresnel',925,764,'Soda lime');fres.inputs[0].default_value=1.484
    mix=f.calc('MULTIPLY',fres.outputs[0],.797,1180,804,'Reflection')
    t=f.n('BsdfTransparent',1801,914,'Clear interior')
    t.inputs[0].default_value=(.951,.963,.983,1.)
    a=f.n('MixShader',2110,749,'Coating')
    body=f.inputs(a,mix,t.outputs[0],f.bsdf.outputs[0])
    e=f.n('Emission',1750,1321,'Blue edge light')
    luminous=f.inputs(e,(.0115,.096,1.,1.),light)
    add=f.n('AddShader',2324,896,'Escape through laminate')
    f.out.location=(2535,910)
    f.connect(f.out.inputs['Surface'],f.inputs(add,body,luminous))
    m.diffuse_color=(.094,.283,.613,.22)
    m['Gordon Street']=1.
def materials():
    import bpy,finishes
    from masonry import Surface
    for name,h in PALETTE.items():
        m=bpy.data.materials.get(name)
        if not m or not m.node_tree:continue
        f=Surface(m);c=finishes.rgb(h)
        f.set(Base_Color=c,Roughness=.368)
        if name in ('btCanopyMain','btCanopySide'):laminate(f,m,name=='btCanopyMain')
        elif name in ('btCase','btSide','btLens'):
            if name=='btLens':
                f.set(Metallic=.869,Coat_Weight=.652,Coat_Roughness=.103,Roughness=.207)
                # A polished front reflects the sky by day and catches warm
                # lobby light. The luminous layer is behind it, at its edges.
            else:
                f.set(Roughness=.199,Coat_Weight=.497,Coat_Roughness=.153)
                if name=='btSide':
                    g=f.knob('Gordon Street • dusk',3.917,1329,-426)
                    f.set(Emission_Color=(.031,.121,1.,1.),Emission_Strength=g)
                    m['Gordon Street']=3.917
        elif name in ('btLEDstrip','btOpal','btLight','btBatten'):
            w={'btLEDstrip':7.131,'btLight':2.17,'btBatten':2.26,'btOpal':3.71}[name]
            g=f.knob('Gordon Street • dusk',w,1201,-561)
            f.set(Emission_Color=c if name!='btLEDstrip'else(.026,.258,.982,1.),Emission_Strength=g)
            m['Gordon Street']=w
        elif name in ('btDrip','btChase','btBronze','btLouvre','btTerne','btBaffle'):
            n=f.noise(f.p,16.317,4.521,-1153,211,'Rain streaks')
            rough=f.map(n,.249,.686,.226,.484,-827,329,'Powder coat')
            f.set(Metallic=.773,Roughness=rough,Normal=f.bump(n,.176,.00083,201,53,'Coating'))
        elif name=='btFrost':
            f.set(Roughness=.641)
            t=f.n('BsdfTransparent',1787,931,'Privacy')
            t.inputs[0].default_value=(.897,.911,.926,1.)
            a=f.n('MixShader',2058,772,'Screen print')
            body=f.inputs(a,.36,t.outputs[0],f.bsdf.outputs[0])
            f.out.location=(2321,741);f.connect(f.out.inputs['Surface'],body)
            m.diffuse_color=(.46,.47,.48,.35)
        if m.get('Gordon Street') and hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):
            m.cycles.emission_sampling='NONE'

