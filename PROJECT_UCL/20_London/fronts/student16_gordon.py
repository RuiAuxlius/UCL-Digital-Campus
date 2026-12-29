"""East elevation, separate backing and brick-faced precast piers.
Each of the three street openings has four glazed sub-bays separated by
three faceted ventilation units. Source controls in student16_survey.py.
"""
from student16_parts import *

# The survey aligns the outer frame in the plane y=88.391. Junction with
# the adjacent terrace is stepped back 1.16 m, not coplanar with this grid.
HEAD=6.699
COPING=19.671
SIDE=87.205
SILLS=(7.362,11.211,15.076)
HEADS=(10.425,14.286,18.029)
CROWN=HEADS[-1]+.358

def slips(x0,x1,z0,z1,y,name,seed,side=0):
    """Bonded half-brick facings. A projecting chamfer-free edge survives
    in the Metal stream. side=-1/+1 returns the face around a reveal.
    """
    r=Random(seed)
    w=x1-x0;h=z1-z0
    n=max(1,round(h/.075))
    q=h/n;pitch=.224
    if side:
        # x0..x1 denote coordinates along Y. y denotes the plane at X.
        a,b=sorted((y-side*.148,y-side*.011))
        wall(a,b,x0,x1,z0,z1,'Mortar','Precast return')
    else:wall(x0,x1,y-.132,y-.011,z0,z1,'Mortar','Slip bed')
    for j in range(n):
        z=z0+q*(j+.5)
        x=x0
        while x<x1-.005:
            b=min(x1,x+pitch*(.5 if x==x0 and j%2 else 1.))
            if x1-b<.066:b=x1
            # Slight drift in colour across lifts. Soot stays local to
            # runoff below the parapet cap and eaves.
            chance=r.random()
            stain=(.35 if j>=n-2 else .098 if j<3 else .018)
            m=r.choice(('Shale','Putty','Stoneware')) if chance<stain else r.choice(
                ('Pearl','Pearl','Chalk','Rice','Chalk','Mist','Ash','Chalk','Pearl','Rice'))
            d=.022+r.uniform(-.0011,.0011)
            if side:
                box(y-side*.010,(x+b)/2,z,d,b-x-.008,q-.009,m,name)
            else:
                box((x+b)/2,y-.010,z,b-x-.008,d,q-.009,m,name)
            x=b

def head(x,w,z,b,upper=False,depth=VEIL):
    # Stepped concrete lintel, joint between precast units and a two-part
    # cill. The upper casing terminates in a full band of yellow-grey brick.
    mid=(z+b)/2
    box(x,depth-.311,mid,w,.601,b-z,'Fossil','Precast beam')
    if not upper:
        box(x,depth+.004,z+.169,w+.005,.042,.338,'Milk','Smooth lintel')
        box(x,depth+.019,z+.345,w+.002,.043,.022,'Joint','Drip')
        box(x,depth+.002,(z+.358+b)/2,w,.061,b-z-.358,'Cast','Sill face')
        box(x,depth-.168,b-.014,w+.008,.438,.063,'Milk','Weathering')
        box(x,depth-.119,b+.032,w-.018,.317,.025,'Manganese','Sill flashing')
    else:
        box(x,depth,z+.174,w,.054,.348,'Milk','Head moulding')
        box(x,depth+.019,z+.353,w,.064,.018,'Soot','Drip')
    # Slender black line under the projecting header catches grazing light.
    box(x,depth-.096,z-.005,w-.024,.017,.013,'Soot','Head groove')
    box(x,depth-.264,z-.016,w-.007,.075,.042,'Manganese','Frame head')

def glazed(u,v,lo,hi,y,tint='Neutral',n='Street light'):
    assert v-u>.106 and hi-lo>.168
    x=(u+v)/2;z=(hi+lo)/2
    # Single solid IGU envelope, two interface faces in the viewer.
    box(x,y,z,v-u-.048,.032,hi-lo-.057,tint,n)
    for edge in (u+.021,v-.021):
        box(edge,y-.031,z,.051,.149,hi-lo,'Chief','Inner glazing bar')
        box(edge,y+.041,z,.039,.021,hi-lo-.012,'Matte','Snap cap')
    for edge in (u+.049,v-.049):
        box(edge,y+.0175,z,.013,.007,hi-lo-.071,'Seal','EPDM')
    for edge in (lo+.027,hi-.027):
        box(x,y-.044,edge,v-u-.063,.182,.061,'Graphite','Glazing bead')
        box(x,y+.046,edge,v-u-.063,.016,.043,'Anodised','Bead cap')

def fan(x,z,t,opening,y=VEIL):
    # x is the centre of a deep modular ventilation shutter.
    mid=z+t/2
    box(x,y-.274,mid,.348,.422,t,'Matte','Vent chamber')
    box(x,y-.475,mid,.288,.051,t-.072,'Vent','Inner vent lining')
    for s in (-1,1):
        u=x+s*.166
        box(u,y-.182,mid,.025,.536,t-.013,'Patinated','Cheek')
        box(u+s*.016,y-.153,mid,.012,.344,t-.027,'Shoe','Shadow return')
        box(u,y+.083,mid,.015,.012,t-.018,'Pewter','Leading arris')
        box(u+s*.013,y-.384,mid,.025,.022,t-.115,'Deep','EPDM airseal')
    # The visible bronze blade kicks out by different amounts. A physical
    # trapezoid preserves the dark triangular reveal above and below.
    a=x-.153;b=x+.153
    y0=y+.069;y1=y+.041-opening
    p=[(a,y0),(b,y1),(b,y1-.038),(a,y0-.038)]
    prism(p,z+.044,t-.084,'Manganese','Folded air intake')
    angle=atan2(y1-y0,b-a)
    win=Plane(x,(y0+y1)/2,mid,angle)
    win.b(0,.006,0,.256,.021,t-.184,'Vent','Louvre recess')
    for j in range(36):
        v=-t/2+.166+(t-.332)*j/35
        win.b(0,.023,v,.225,.009,.018,'Deep','Intake slot')
        if j%3==0:win.b(0,.028,v+.012,.224,.014,.006,'Frame','Baffle edge')
    # Expanded mesh on the slanted panel, clipped to the inner rebate.
    # Real skewed strands read against the recessed dark cassette at 2610.
    a0,b0=-.109,.109
    l,h=-t/2+.144,t/2-.144
    pitch=.041
    slope=1.52
    n=ceil((h-l+(b0-a0)*slope)/pitch)
    for s in (-1,1):
        for j in range(n):
            zc=l-(b0-a0)*slope+(j+.335)*pitch
            u=max(0.,(l-zc)/slope)
            v=min(b0-a0,(h-zc)/slope)
            if v-u<.005:continue
            yy=.036+s*.0017
            win.bar((s*(a0+u),yy,zc+slope*u),(s*(a0+v),yy,zc+slope*v),
                    .0038,.0034,'Rib' if s>0 else 'Chief','Expanded bronze mesh')
    for u in (-.148,.148):win.b(u,.018,0,.017,.04,t-.098,'Anodised','Vent edge')
    for q in (z+.019,z+t-.02):
        box(x,y-.176,q,.349,.533,.038,'Anodised','Closed end')
        box(x,y+.074,q,.342,.025,.023,'Hot','End fold')
    for q in (z+.35,z+t-.35):
        rod((a-.004,y+.041,q),(a+.016,y+.041,q),.011,'Brass','Vent pivot',8)

def opener(a,b,z,t,y=88.239):
    # Splayed opening sash, carried visibly proud of the first three lights.
    x=(a+b)/2
    for u in (a+.056,b-.056):
        box(u,y-.102,z+t/2,.114,.348,t-.025,'Chief','Opener reveal')
        box(u,y+.069,z+t/2,.064,.046,t-.059,'Pewter','Outer light stile')
    for q in (z+.065,z+t-.065):
        box(x,y-.108,q,b-a-.084,.341,.128,'Matte','Opening sash')
        box(x,y+.069,q,b-a-.028,.042,.057,'Pewter','Outer light transom')
    glazed(a+.088,b-.088,z+.085,z+t-.085,y+.018,'BlueGreyG','Opening pane')
    box(x,y+.045,z+.119,b-a-.217,.074,.076,'Frame','Bottom rail')
    for q in (z+.381,z+t-.381):box(a+.034,y+.086,q,.029,.048,.135,'Buck','Butt hinge')

def upper_frame(x,j,index):
    a=x-W/2;b=x+W/2
    lo=SILLS[j]+.049;hi=HEADS[j]-.03
    width=(b-a)/4
    # Shadow-backed frame supports the thermal breaks. The glazing is
    # transparent. The study furniture and blinds behind it remain visible.
    for side in (-1,1):
        u=x+side*(W/2-.036)
        box(u,88.031,(lo+hi)/2,.073,.459,hi-lo,'Chief','Reveal trim')
        box(u-side*.029,88.254,(lo+hi)/2,.027,.038,hi-lo,'Hot','Arris')
    for n in range(4):
        u=a+n*width;v=u+width
        if n==0:opener(u+.057,v-.105,lo,hi-lo)
        else:
            glazed(u+.149,v-(.149 if n<3 else .069),lo,hi,87.951,
                   'Neutral' if (n+j+index)%2 else 'BlueGreyG')
        if n>0:fan(u,lo,hi-lo,(.026,.041,.078,.054,.104)[(index*9+j*2+n)%5])
    # Blind heads and a small number of lowered, folded textile screens.
    for n in range(4):
        u=a+(n+.5)*width
        box(u,87.689,hi-.061,width-.137,.116,.149,'PearlGrey','Roller head')
        k=j*12+4*index+n
        if k in (1,5,10,15,19,21,24,29,30,34):
            drop={1:.46,5:1.996,10:.866,15:1.25,19:.59,21:2.443,24:.64,29:.39,30:.87,34:1.548}[k]
            box(u,87.634,hi-.066-drop/2,width-.18,.013,drop,
                'Muslin' if k%2 else 'Linen','Solar screen')
            box(u,87.629,hi-.071-drop,width-.154,.037,.046,'Inox','Hem weight')
    for u in (a+.111,b-.111):
        rod((u,87.616,hi-.121),(u,87.616,lo+.93),.006,'Muslin','Operating cord',5)

def tall(x,idx):
    # Full-height glass with flush bonded joints and two edge transoms.
    a=x-W/2;b=x+W/2
    box(x,88.087,.321,W,.593,.582,'Cast','Portland plinth')
    box(x,88.109,.119,W,.617,.143,'Fossil','Kicker')
    box(x,88.099,.604,W,.617,.031,'Joint','Sill chase')
    box(x,88.044,.643,W,.426,.081,'Anodised','Shoe')
    for i in range(4):
        u=a+W*i/4;v=u+W/4
        for l,h in ((.672,3.917),(3.926,HEAD-.022)):
            # Structurally glazed glass wall. A narrow external joint and
            # deep internal box sections replace the flush grey grid.
            box((u+v)/2,88.096,(l+h)/2,v-u-.017,.034,h-l-.003,
                'LowIron' if idx==0 else 'Neutral','Full-height street glass')
        box((u+v)/2,88.026,3.9215,v-u,.201,.039,'Chief','Splice')
        box((u+v)/2,88.119,3.9215,v-u,.011,.022,'Deep','Silicone seal')
    for i in range(5):
        u=a+W*i/4
        box(u,87.997,3.645,.078,.172,6.012,'Anodised','Curtain rib')
        box(u,88.102,3.645,.021,.041,6.012,'Seal','Vertical silicone')
        box(u,87.902,3.645,.053,.021,6.012,'Patinated','Rib cap')
        for z in (.844,3.88,3.962,6.433):
            box(u,87.882,z,.114,.041,.042,'Matte','Deadload clip')
    for s in (-1,1):
        box(x+s*(W/2-.021),88.212,3.65,.043,.244,6.05,'Manganese','Deep return')
        box(x+s*(W/2-.076),87.844,3.65,.072,.103,6.05,'Pewter','Mullion back')
    box(x,87.795,.579,W-.062,.127,.094,'Oak','Inner sill')

def service():
    # Recess beside the Theatre. A deep-service return, not a fourth window.
    grp('02 Gordon Square / Bronze return and undercroft')
    y=88.135
    wall(21.567,24.445,87.847,y-.026,.018,4.768,'Matte','Service backing')
    for i in range(3):
        x=21.577+(i+.5)*.937
        for lo,hi in ((.089,2.443),(2.496,4.634)):
            box(x,y,(lo+hi)/2,.929,.051,hi-lo,'Anodised' if i==0 else 'Patinated','Bronze leaf')
            for s in (-1,1):box(x+s*.456,y+.029,(lo+hi)/2,.016,.019,hi-lo,'Frame','Rolled edge')
    x=22.974
    for z in (.086,2.468,4.67):
        box(x,y-.002,z,2.835,.094,.051,'Chief','Service rail')
    for x in (21.905,24.138):
        box(x,y+.034,1.061,.032,.037,.296,'Matte','Recessed pull')
    box(22.191,y+.035,1.198,.158,.042,.228,'Chief','Push plate')
    slips(21.567,24.433,4.712,COPING-.08,88.165,'South slips',29)
    box(22.971,88.035,4.731,2.839,.32,.06,'Fossil','Soffit')
    wall(21.567,24.453,87.786,88.09,4.715,COPING-.074,'Fossil','Infill')
    # Narrow street bay above the undercroft. Extra blank masonry towards
    # no. 26 accommodates the georeferenced party wall of the model.
    a,b=48.244,51.253
    for i,(s,e) in enumerate(((46.797,a),(b,55.738))):
        wall(s,e,86.841,SIDE-.047,6.639,COPING-.089,'Clay','Side backing')
        slips(s,e,6.639,COPING-.089,SIDE,'East slips',355+i)
    for j in range(3):
        lo,hi=SILLS[j],HEADS[j]
        head((a+b)/2,b-a,HEAD if j==0 else HEADS[j-1],lo,depth=SIDE)
        opener(a+.039,b-.453,lo+.045,hi-lo-.092,87.053)
        fan(b-.275,lo+.034,hi-lo-.07,.056,SIDE-.037)
        box(b-.043,SIDE-.161,(lo+hi)*.5,.101,.317,hi-lo,'Chief','Vent jamb')
    head((a+b)/2,b-a,HEADS[2],HEADS[2]+.369,True,SIDE)
    slips(a,b,HEADS[2]+.368,COPING-.089,SIDE,'Brick head',72)
    wall(46.801,55.737,86.793,SIDE-.029,HEAD,6.911,'Fossil','Undercroft lintel')
    # The ground route remains open. The structure is re-used at its
    # original coordinates so that the two exterior footpath meshes meet.
    for x in (48.31,53.898):
        for v in (74.881,80.678,85.532):
            cyl(x,v,3.49,.241,6.99,'Clay','Circular undercroft column',24)
            for z,r,h,m in ((.069,.261,.092,'Soot'),(.118,.245,.032,'Joint'),
                            (6.788,.254,.079,'Joint'),(6.852,.266,.078,'Plane')):
                cyl(x,v,z,r,h,m,'Column collar',24)
    # Dark metal grille forms the upper third of the passage. No depiction
    # of an authorised route or a lock state is implied.
    wall(46.823,55.68,86.965,87.133,4.812,6.649,'Vent','Screen back')
    for j in range(48):
        x=46.94+j*.183
        box(x,87.116,5.721,.026,.156,1.814,'Matte','Undercroft grille')
        box(x,87.191,5.721,.019,.013,1.791,'Frame','Grille edge')
    for z in (4.756,4.853,6.482,6.611):
        box(51.26,87.086,z,8.872,.294,.086,'Chief','Steel lintel')
    for y in (73.252,77.193,81.155,85.138):
        box(51.374,y,6.878,6.761,.118,.098,'Graphite','Linear fitting')
        box(51.374,y,6.821,6.681,.062,.022,'Fresh','Undercroft lamp')
    for i in range(8):
        box(51.239,73.064+1.87*i,6.932,8.747,.028,.022,'Joint','Casting lines')

def elevation():
    grp('01 Gordon Square / Precast frame')
    for i,x in enumerate(PILLARS):
        # Broad ground piers and slightly narrower brick-faced upper risers.
        x0=x-.355;x1=x+.355
        if i==0:x0-=.062
        if i==3:x1+=.111
        wall(x0,x1,87.78,VEIL,G-.031,6.942,'Milk','Honed reveal',.006)
        wall(x0+.015,x1-.015,87.742,VEIL-.039,6.936,COPING-.091,'Fossil','Concrete core')
        slips(x0,x1,6.949,CROWN,VEIL,'Bonded stretcher',170+i)
        box((x0+x1)/2,VEIL-.177,6.951,x1-x0,.376,.018,'Joint','Construction joint')
        for sign in (-1,1):
            u=x0 if sign<0 else x1
            slips(87.848,VEIL-.039,6.949,CROWN,u,'Returned slips',180+i,sign)
        for z in (.303,3.99,6.695):
            box((x0+x1)/2,VEIL+.002,z,x1-x0-.006,.004,.006,'Joint','Bed joint')
    grp('01 Gordon Square / Recessed upper lights')
    for i,x in enumerate(BAYS):
        for j,z in enumerate(SILLS):
            head(x,W,HEAD if j==0 else HEADS[j-1],z)
            upper_frame(x,j,i)
        head(x,W,HEADS[-1],HEADS[-1]+.366,True)
        if i!=1:tall(x,i)
    grp('01 Gordon Square / Folded parapet')
    l=PILLARS[0]-.414;u=PILLARS[-1]+.463
    slips(l,u,CROWN,COPING-.093,VEIL,'Crown bond',615)
    wall(l,u,87.788,VEIL-.062,CROWN-.016,COPING-.08,'Fossil','Crown')
    for a,b,y in ((21.573,l,88.167),(l,u,VEIL),(u,46.815,88.312),(46.815,55.744,SIDE)):
        box((a+b)/2,y-.299,COPING-.041,b-a,.689,.092,'Cast','Coping',b=.004)
        box((a+b)/2,y-.264,COPING-.091,b-a,.586,.014,'Joint','Mortar joint')
        box((a+b)/2,y-.128,COPING+.004,b-a,.299,.013,'Zinc','Flashing')
    wall(u,46.817,87.715,88.228,.028,COPING-.077,'Clay','Return core')
    slips(u,46.813,.041,COPING-.09,88.312,'Passage pier',119)
    slips(87.19,88.272,.043,COPING-.089,46.814,'Passage return',136,1)
    box(46.716,87.55,3.471,.224,.77,6.897,'Fossil','Stair return')
    service()

