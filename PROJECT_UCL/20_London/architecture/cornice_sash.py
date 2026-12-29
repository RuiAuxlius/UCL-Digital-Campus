"""The two orders of sash. Meeting rails sit on the middle of four lights.
Putty, shutters and weathering are separate from the Portland returns.
"""
from cornice import *
from cornice_stone import blade,eggs

def architrave(f,w,z0,z1,higher=True):
    # Head formed by mitring the two outer returns, rather than a strip
    # applied on top of the glazing. The deep edge is the day reveal.
    path=[(.0,-.287),(.0,-.009),(.014,.026),(.028,.044),(.134,.044),(.134,.058),
          (.154,.061),(.163,.068),(.166,.081),(.183,.089),(.198,.089),(.198,.097),
          (.206,.104),(.214,.103),(.219,.095),(.219,.084),(.229,.084),(.229,-.038)]
    n=len(path)
    rails=[]
    for k,(x,t)in enumerate(path):
        a=w*.5+x;b=z1+x
        rails.extend([f.p(-a,t,z0),f.p(-a,t,b),f.p(a,t,b),f.p(a,t,z0)])
    faces={}
    for j in range(n):
        m=TRIM if j in (2,8,10,11,13,15) else 'wcCove' if j in (1,5,7,14) else CARVE if j>7 else BODY
        for i in range(3):
            k=4*j+i;h=4*((j+1)%n)+i
            faces.setdefault(m,[]).append((k,k+1,h+1,h))
    # Keep face normals outward even on the underside of the head.
    for m,ff in faces.items():g.mesh('Mitred architrave',rails,ff,m)
    for s in (-1,1):
        # Short vertical seam at the top block, dark historic staining below.
        f.b(s*(w*.5+.068),.043,z1-.957,.129,.004,.005,GAP,'Jamb stop')
        f.b(s*(w*.5+.123),.052,(z0+z1)*.5,.009,.018,z1-z0,'wcAsh','Double quirk')
        f.b(s*(w*.5+.174),.081,(z0+z1)*.5,.009,.015,z1-z0,TRIM,'Inner bead')
        block(f,(w*.5+.139)*s,(w*.5+.205)*s,z0,z0+.065,.052,.104,CARVE,'Stool')
    if not higher:
        block(f,-.853,.853,z0-.207,z0+.021,-.231,.137,BODY,'Lower sill',.0031)
        block(f,-.859,.859,z0-.031,z0+.026,-.227,.164,TRIM,'Sill nose',.002)
        block(f,-.863,.863,z0+.024,z0+.042,-.143,.14,'wcAsh','Lead wash')

def scroll(f,x,h):
    # The double ogee with a small volute visible in the return of 031.
    # Low ends have a fan with an undercut centre rib.
    x0=x-.074;x1=x+.074
    outline=[(.015,h-.138),(.099,h-.138),(.151,h-.106),(.168,h-.071),
             (.151,h-.032),(.14,h+.028),(.159,h+.129),(.218,h+.231),
             (.305,h+.289),(.315,h+.345),(.015,h+.345)]
    mould(f,x0,x1,outline,CARVE,'Scrolled console')
    block(f,x-.088,x+.088,h+.32,h+.396,.013,.341,CARVE,'Springer')
    block(f,x-.098,x+.098,h+.377,h+.417,.013,.385,TRIM,'Shoulder')
    for s in (-1,1):
        c=x+s*.046
        tube(f,[(c,d,h+q) for d,q in ((.135,.005),(.139,.066),(.164,.141),
             (.201,.201),(.239,.257),(.298,.295),(.322,.342))],
             [.017,.018,.019,.022,.024,.022,.02],'wcLeaf',7,'S scroll')
        # Two scroll eyes on the exposed side cheeks.
        p=[]
        for i in range(23):
            a=1.457+1.777*pi*i/22.
            r=.057-(.046*i/22.)
            p.append((x+s*.075,.157+r*cos(a),h-.057+r*sin(a)))
        tube(f,p,.008,'wcLeaf',6,'Volute eye')
        f.rod((x+s*.013,.162,h-.067),(x+s*.079,.162,h-.067),.049,CARVE,12)
        for i in range(3):
            blade(f,x+s*.009,.121,h-.115,.034,.106-i*.007,.036,TRIM,pi+s*(.176+i*.328),'Leaf pendant')
    tube(f,[(x,.154,h-.084),(x,.171,h-.129),(x,.151,h-.179),(x,.117,h-.221)],
         [.013,.012,.008,.003],CARVE,7,'Drop')
    f.rod((x-.013,.176,h-.077),(x+.013,.176,h-.077),.033,'wcCarve',12)
    f.rod((x-.023,.157,h-.076),(x+.023,.157,h-.076),.042,CARVE,12)

def hood(f,h,l=1.101,w=1.204,ornament=True,entry=False):
    edge=w*.5+.231
    # Underside with a projecting hood, two hollow profiles and a folded
    # lead top extending slightly beyond the dressed stone.
    mould(f,-edge,edge,[(.0,h+.117),(.092,h+.136),(.136,h+.157),
          (.147,h+.167),(.148,h+.184),(.178,h+.199),(.193,h+.22),
          (.193,h+.246),(.0,h+.246)],COVE,'Enriched hood')
    block(f,-edge,edge,h+.222,h+.249,.051,.202,TRIM,'Listel')
    if ornament:
        block(f,-edge-.044,edge+.044,h+.246,h+.365,-.061,.172,'wcCarve','Frieze bed')
        eggs(f,-edge+.034,edge-.034,.179,h+.25,.091,18,CARVE)
        bead(f,-edge,edge,.177,h+.249,.011,TRIM)
        block(f,-edge-.053,edge+.053,h+.336,h+.369,.024,.244,CARVE,'Upper lip')
    else:
        block(f,-edge-.052,edge+.052,h+.246,h+.371,-.021,.171,BODY,'Plain frieze')
    for s in (-1,1):scroll(f,s*(w*.5+.279),h+.058)
    mould(f,-l+.032,l-.032,[(-.048,h+.364),(.308,h+.364),(.353,h+.387),(.372,h+.398),
          (.391,h+.401),(.424,h+.428),(.43,h+.451),(-.048,h+.451)],CARVE,'Corona')
    block(f,-l,l,h+.446,h+.501,-.036,.457,'wcAsh','Drip mould')
    block(f,-l-.004,l+.004,h+.498,h+.529,-.027,.464,'wcZinc','Turned lead',.002)
    block(f,-l+.041,l-.041,h+.489,h+.505,.447,.459,'wcShale','Fold')
    f.b(0,.195,h+.531,.017,.462,.009,'wcZinc','Lap joint')

def lintel(f,h):
    a=.908
    mould(f,-a,a,[(.016,h+.201),(.101,h+.182),(.134,h+.217),(.142,h+.241),
          (.189,h+.263),(.189,h+.281),(.225,h+.29),(.225,h+.308),(.016,h+.308)],CARVE,'Sash cap')
    block(f,-a-.026,a+.026,h+.305,h+.359,-.028,.245,TRIM,'Flat lintel')
    block(f,-a-.029,a+.029,h+.355,h+.379,-.018,.252,'wcDrip','Lead lip',.002)

def sash_window(f,hi,index,s):
    rng=Random(index*37+s*11+402)
    w=1.204 if hi else 1.198
    z=6.609 if hi else 1.497
    h=9.387-z if hi else 3.859-z
    H=z+h
    # Study 031, photograph 002 and the Brown view show a handful of
    # raised lower sashes, drawn blinds and several rolled fabric edges.
    lifts={(-1,0):.156,(-1,1):.015,(-1,5):.42,(-1,6):.602,(-1,7):.524,
           (1,1):.084,(1,2):.079,(1,4):.622,(1,8):.721}
    lifted=lifts.get((s,index),0.) if hi else (.12 if (s,index)==(-1,6) else 0.)
    blindcode={(-1,1):.29,(-1,2):0.,(-1,3):.304,(-1,4):.196,
               (1,1):.28,(1,2):.166,(1,3):.082,(1,4):.046,(1,5):.161,(1,6):.154}
    blind=blindcode.get((s,index),rng.choice((.0,.0,.139,.267,.363,.44)))if hi else rng.choice((.0,.0,.26,.481))
    if not hi and (s,index)==(-1,3):blind=.344
    dropped=({(-1,1):.298,(1,5):.313,(1,6):.287}.get((s,index),0.) if hi else 0.)
    # A dark inset stop behind the glass. Use an opaque casing on its back,
    # retaining the independently modelled internal gallery linings.
    backing='wcWarm' if index in (4,7,9) or index==0 and not hi else 'wcBacking' if index%3 else 'wcShadow'
    import sys
    reg=getattr(sys.modules.get('fenestration'),'REG',None)
    if reg is not None and backing=='wcWarm':
        backing='farWarm' if index==7 else 'farInterior'
    block(f,-w/2-.008,w/2+.008,z-.046,H+.009,-.335,-.315,backing,'Room behind the sash')
    # Very shallow perspective hints behind these windows face the courtyard.
    if index%3==2 or not hi:
        for j in (0,1):
            v=z+h*(.31+.47*j)
            f.rod((-.483,-.294,v+.117),(.483,-.297,v-.124),.008,'wcShade',5)
    for s in (-1,1):
        c=(w*.5-.018)*s
        f.b(c,-.161,(z+H)*.5,.043,.194,h+.038,COVE,'Lining')
        f.b(c-.016*s,-.068,(z+H)*.5,.065,.068,h+.038,WHITE,'Painted box',.0019)
        f.b(c-.038*s,-.095,(z+H)*.5,.016,.044,h+.013,'wcPutty','Staff bead')
        f.b(c-.029*s,-.132,(z+H)*.5,.013,.018,h,'wcPaint','Parting bead')
        f.rod((c-.061*s,-.199,z+.13),(c-.061*s,-.199,H-.072),.003,'wcLinen',5)
    f.b(0,-.061,H-.027,w,.055,.065,'wcPutty','Lintel rail',.002)
    f.b(0,-.118,z+.009,w,.095,.054,WHITE,'Window board',.002)
    h0=h*.5;a=w*.5-.062;ww=2*a/3
    # Each light stands a little out of true. The upper sash is outboard.
    for leaf in (0,1):
        upper=leaf==1
        d=-.115 if upper else -.17
        v=z+leaf*h0+(-dropped if upper else lifted)
        u=v+h0
        for edge in (-1,1):
            f.b((a-.009)*edge,d+.014,(v+u)*.5,.036,.038,h0,WHITE,'Outer stile')
            f.b((a-.033)*edge,d+.014,(v+u)*.5,.009,.021,h0,'wcPutty','Glazing fillet')
            f.b(ww*edge/2,d+.008,(v+u)*.5,.021,.022,h0,WHITE,'Vertical muntin')
            f.b(ww*edge/2,d+.023,(v+u)*.5,.011,.011,h0,'wcPutty','Beaded bar')
        f.b(0,d+.01,(v+u)*.5,2*a,.025,.022,WHITE,'Horizontal muntin')
        f.b(0,d+.022,(v+u)*.5,2*a,.009,.01,'wcPutty','Ovolo')
        f.b(0,d+.014,v+(.007 if upper else .052),2*a,.049,.049 if upper else .084,WHITE,'Bottom rail',.0015)
        f.b(0,d+.011,u-(.038 if upper else .011),2*a,.042,.081 if upper else .057,WHITE,'Meeting rail',.0015)
        for j in range(2):
            v0=v+h0*j*.5+(.011 if j or upper else .067)
            v1=v+h0*(j+1)*.5-(.012 if not j or not upper else .043)
            for i in range(3):
                l=ww*i-a+.004;r=l+ww-.008
                tilt,turn=rng.uniform(-.003,.003),rng.uniform(-.002,.002)
                vs=[f.p(x,d+q-.003,z0)for x,q,z0 in
                    ((l,tilt,v0),(r,-tilt,v0),(r,-tilt+turn,v1),(l,tilt+turn,v1))]
                m='wcGlass2'if rng.random()<.24 else 'wcGlass'
                g.mesh('Wavy glass',vs,[(0,1,2,3)],m)
        if not upper:
            for j in (-1,1):
                c=.313*j
                f.b(c,d+.045,v+.057,.082,.011,.027,'wcGold','Sash pull')
                f.rod((c-.031,d+.053,v+.069),(c+.031,d+.053,v+.069),.005,'wcGold',7)
            f.b(0,d+.023,u+.008,.081,.027,.022,'wcGold','Meeting hook')
    if blind>.01:
        bot=H-h*blind
        f.rod((-.563,-.252,bot),(.563,-.252,bot),.014,'wcZinc',8)
        colour='wcLinen' if (index%3 or hi) else 'wcBone'
        rows=[]
        for j in range(5):
            v=j*.25
            rows.append([f.p((i-6)*.093,-.241+.006*sin(i*1.56)*sin(pi*v),
                          H*(1-v)+bot*v-.012*sin(pi*i/12)*v)for i in range(13)])
        ind=[(i+13,i+14,i+1,i) for i in range(52)if i%13!=12]
        g.mesh('Blind',sum(rows,[]),ind,colour,True)
        f.rod((-.526,-.226,H-.051),(-.526,-.226,bot-.097),.0026,'wcLinen',4)
    if reg is not None:reg.append((f.x,f.y,z,h,backing))

def prepare():
    with g.prototype(SASH):
        architrave(ORIGIN,1.204,6.573,9.388)
        hood(ORIGIN,9.388)
    with g.prototype(GROUND):
        architrave(ORIGIN,1.198,1.452,3.859,False)
        lintel(ORIGIN,3.859)
def build(q):
    q.group('19 · Box sashes')
    for i,x in enumerate(q.bays):
        f=q.front(x)
        g.instance(SASH,f.p(0,0,0),0,(1,.552,1))
        sash_window(f,True,i,q.s)
        if i not in (5,10):
            g.instance(GROUND,f.p(0,0,0),0,(1,.703,1))
            sash_window(f,False,i,q.s)
