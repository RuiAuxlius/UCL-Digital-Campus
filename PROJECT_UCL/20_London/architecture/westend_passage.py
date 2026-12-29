"""15 Gordon Street to Wilkins Terrace, through the right-hand café landing.

The public link follows OSM 680050669/670 and the parallel 845163824/5/6.
The altered theatre and original assets use different datums. The precise
heights and joint between them are an architectural interpretation, as are
the intervening finishes. The doorway to the terrace itself is in dining.
"""
from westend_parts import *

# Theatre upper ground, lower passage level and party-line coordinates in metres.
L=.802;TOP=83.263;BOTTOM=69.883
JOIN=-22.200
Y0=63.195;Y1=66.331
COVER=3.961
WEST=-22.305;DIV=-20.117;EAST=-18.212
LINK=K+'40 Wilkins Terrace Link / '
IV='wePassIvory';STONE='wePassStone';INK='wePassBlack';ALL='wePassAlloy'
PINE='wePassPine';LINE='wePassLine';METAL='brushedMetal'
GATE='Gordon Street • café stair and Wilkins Terrace link'
STAIR='Bloomsbury Theatre • side stair to the Terrace link'
SIDE='Bloomsbury Café • from the bar to the Terrace passage'


def lattice(f,w,h,z):
    """Expanded-metal cheeks beside the platform. Sloping ribbons leave open diamonds."""
    f.b(0,-.043,z+h*.5,w,.039,h,'wePassGrey','Shadow behind grille')
    relief(f,0,.008,z+h*.5,w,h,IV,.044,.082,'Aluminium surround')
    b=w*.5-.044
    for k in (-1,1):
        d=.093
        for i in range(-12,round((h+w)/d)+3):
            start=i*d
            lo=max(-b,(.058-start)/.548)
            hi=min(b,(h-.058-start)/.548)
            if hi-lo<.012:continue
            pts=[(k*u,z+start+.548*u+j)for u,j in [(lo,-.009),(hi,-.009),(hi,.009),(lo,.009)]]
            f.poly(pts,.003*k,.016+.003*k,IV,'Pressed diamond grille')


def shared_entry():
    group(LINK+'01 Lift and stair')
    # Individual punched riser panels visible from the Gordon Street approach.
    with kit('WE side riser'):
        f=Face(0,0,pi/2)
        f.b(0,.001,0,1.717,.009,.097,IV,'Folded riser')
        for j in range(3):
            for i in range(74):
                boss(f,(i-36.75)*.0228+.0114*(j%2),.008,.021*(j-1),.0075,.003,INK,7)
    for j in range(11):
        put('WE side riser',-13.927-.304*j,92.204,.082+(G-.082)*(j+.499)/11)
    # The platform enclosure is drawn at rest, with two opposite landings.
    x=-20.356
    for u in (-.713,.713):
        f=Face(x+u,92.031,pi/2 if u>0 else -pi/2)
        grid(f,1.644,4.348,2.277,0,1,3,ALL,'clearPane',.073,.048,.101)
        f.b(0,.046,.449,1.544,.021,.69,IV,'Lower skirt')
    for t in (-1,1):
        f=Face(x,92.031+t*.812,pi if t==1 else 0)
        u=.094 if t==1 else -.094
        z=.093 if t==1 else G
        f.l(-.662,0,.078,4.426,.083,.113,ALL,'Lift jamb')
        f.l(.662,0,.078,4.426,.083,.113,ALL,'Lift jamb')
        if z>1:f.l(0,0,.048,z,1.343,.114,ALL,'Lift back')
        grid(f,1.269,2.187,z+1.094,.003,1,1,ALL,'clearPane',.086,.04,.095)
        grid(f,1.307,4.433-(z+2.189),(4.433+z+2.189)/2,.008,1,1,ALL,'clearPane')
        f.b(0,.087,z+2.228,1.079,.174,.102,ALL,'Door drive')
        f.b(0,.025,z+1.027,.565,.008,.191,'weFog','Lift band')
        tone(f,'UCL',-.065,.035,z+1.029,.145,LINE)
        f.b(-.52,.067,z+1.236,.115,.016,.19,'wePassBlue','Access plate')
        f.b(.632,.081,z+1.1,.11,.097,.251,'wePassGrey','Call plate')
        boss(f,.631,.145,z+1.101,.043,.021,'weMint',14)
    box('Lift cap',(x,92.035,4.438),(1.556,1.714,.101),ALL)
    box('Car',(x,92.035,.115),(1.325,1.583,.063),ALL)
    box('Guide',(x+.587,92.037,2.12),(.081,.117,3.693),ALL)
    box('Car guard',(x+.565,92.037,.632),(.112,1.471,1.038),ALL)
    box('Hood edge',(-21.343,92.203,4.56),(.076,2.093,.108),'weWear')
    screen=Face(-21.527,92.855,pi)
    for j in range(2):lattice(screen,.826,1.218,.078+1.217*j)
    # Perforated panels across the slab face under the top landing.
    for i in range(3):lattice(Face(-19.271+i*.779,93.197,pi),.778,G-.126,.118)
    for i in range(6):
        q=Face(-14.364-i*.534,93.131,pi)
        y=.089+i*.261
        if i>0:lattice(q,.531,y,.089)
    block('Lift infill',-22.702,-21.097,91.032,91.336,-.094,6.082,'concreteFine')
    block('Lift overhead',-21.121,-19.111,91.051,91.279,4.446,6.077,'weBronze')
    # One street leaf, then two manual leaves at right angles inside the lobby.
    f=Face(-18.379,91.167,pi)
    for u in (-.842,.842):f.l(u,0,G,G+2.426,.084,.137,'weBronze','Door jamb')
    f.b(0,0,G+2.397,1.72,.136,.084,'weBronze','Overlight')
    q=Face(-17.586,90.398,pi*.5)
    grid(q,1.538,2.34,G+1.174,0,1,1,'weBronze','clearPane',.059,.04,.081)
    for s in (-1,1):barrel(q,-.558,s*.048,G+1.136,s*.083,.786)
    for j in range(7):
        q.b(-.59+j*.198,-.039,G+1.44,.132,.004,.027,IV,'Manifestation')
    q=Face(-19.241,90.036,-pi*.5)
    glazed(q,1.607,2.327,G,True,'weBronze')
    for s in (-1,1):
        q.b(s*.568,-.061,G+.007,.176,.247,.014,'weWear','Floor pivot')
    # Public threshold, deep entrance mat and serrated strips.
    block('Upper extension',-22.396,-19.269,84.825,91.194,G-.263,G,'wePassFloor')
    block('Threshold',-19.265,-17.573,89.194,91.149,G+.001,G+.008,'wePassGrey')
    for i in range(43):
        box('Aluminium scraper',(-18.429,89.221+.0449*i,G+.01),(1.624,.009,.005),METAL)
    block('Lobby return',-22.611,-22.292,84.812,91.222,G-.199,6.057,'stock')
    block('Internal canopy',-22.392,-19.312,84.842,91.152,4.874,5.097,IV)
    for u in (-21.542,-20.304):
        for j in range(2):
            y=86.686+2.957*j
            box('Linear surround',(u,y,4.854),(.104,2.598,.071),ALL)
            box('Linear lens',(u,y,4.817),(.077,2.508,.011),'weDay')
    area('Side canopy',(-18.432,92.177,4.455),38,2.171,.564,color=(.83,.89,.99))
    area('Shared landing',(-20.478,88.613,4.722),84,1.683,3.793,color=(1,.935,.883))


def brickwork(f,w,base,h,seed=0):
    """Shallow relief over a solid backing. Retain the pale, irregular stock bond."""
    rng=Random(seed);pitch=.224;row=.075
    palette=['wePassBuff','wePassOchre','wePassPearl','wePassBlush','wePassUmber']
    steps=max(1,round(h/row));unit=h/steps
    f.b(0,.003,base+h*.5,w,.013,h,'wePassLime','Mortar')
    for k in range(steps):
        j=-w*.5
        while j<w*.5-.01:
            size=min(w*.5-j,pitch*(.5 if k%2 and j==-w*.5 else 1))
            if size>.017:
                m=rng.choices(palette,[.32,.39,.032,.148,.11])[0]
                f.b(j+size*.5,.012+rng.uniform(-.0016,.0026),base+(k+.5)*unit,
                    size-.009,.013,unit-.009,m,'Stock stretcher')
            j+=size


def chromeline(a,b,r=.021,m=METAL):
    beam('Tubular handrail',a,b,r,m,10)
    for p in (a,b):sphere('Dressed joint',p,(r+.0005,)*3,m,9,5)


def rails(x,y,Y,z,Z):
    for h in (.478,.914):
        a=(x,y,z+h);b=(x,Y,Z+h)
        chromeline(a,b,.023)
        for p,s in ((a,1),(b,-1)):
            k=(x,p[1]+s*.194,p[2])
            chromeline(p,k,.023)
            chromeline(k,(x,k[1],k[2]-.156),.023)
    span=y-Y;n=max(1,round(span/1.344))
    for j in range(n+1):
        t=j/n;u=y-t*span;h=z+(Z-z)*t
        cyl('Upright',(x,u,h+.392),.018,1.033,METAL,10)
        cyl('Foot',(x,u,h+.012),.058,.022,'weWear',15)


def walk_surface():
    group(LINK+'02 Ramp and stair')
    # A short parallel stair is in OSM. The slope is an inferred way to connect
    # the different scene datums; it is not survey data or an access claim.
    block('Upper landing',WEST-.031,-18.162,TOP,84.825,G-.219,G,'wePassFloor')
    block('Lower turn',-22.19,-18.161,Y0,Y1,L-.214,L,STONE)
    # A stainless movement joint straddles the end of the Portland paving.
    # The two paving planes meet at x=-22.190. The route joint falls .01 m west.
    block('Movement joint',JOIN-.042,JOIN+.042,Y0,Y1,L-.013,L+.002,METAL)
    for x in (JOIN-.023,JOIN+.023):
        box('Seal',(x,(Y0+Y1)*.5,L+.002),(.006,Y1-Y0,.002),INK)
    block('Link passage',WEST-.061,-18.161,Y1,BOTTOM,L-.213,L,STONE)
    block('Stair top',DIV,EAST,74.861,TOP,G-.225,G,'wePassFloor')
    block('Stair foot',DIV,EAST,BOTTOM,72.509,L-.221,L,STONE)
    def incline(name,x,X,y,Y,z,Z,m,d=.154):
        mesh(name,[(a,b,c+h)for h in (-d,0)for a,b,c in
                   ((x,y,z),(X,y,z),(X,Y,Z),(x,Y,Z))],geo.CUBE,m)
    incline('Ramped aisle',WEST-.048,DIV,BOTTOM,TOP,L,G,'wePassFloor')
    # Stainless kerbs, shadow gaps, small traction strips and expansion joints.
    for x in (WEST+.058,DIV-.041):
        incline('Kerb',x-.054,x+.054,BOTTOM,TOP,L+.126,G+.126,ALL,.143)
    incline('Ramp nosing',DIV-.157,DIV-.093,BOTTOM,TOP,L+.003,G+.003,IV,.004)
    rise=(G-L)/(TOP-BOTTOM)
    for i in range(1,26):
        y=BOTTOM+(TOP-BOTTOM)*i/26
        z=L+(y-BOTTOM)*rise
        incline('Slip strip',WEST+.138,DIV-.175,y-.011,y+.011,z+.002,z+.003,
                'wePassGrey' if i%6 else IV,.004)
    for i in range(3):
        box('Surface warning',(-21.171,TOP+.094+i*.074,G+.004),(1.799,.019,.008),'wePassPearl')
    for x in (WEST+.119,DIV-.055):
        rails(x,TOP-.042,BOTTOM+.032,G,L)
    # A solid divider below the inner guard prevents an opening between the two runs.
    f=Face(DIV-.017,0,pi*.5)
    f.poly([(BOTTOM,L-.167),(TOP,L-.167),(TOP,G),(74.869,G),(72.497,L),(BOTTOM,L)],
           -.026,.026,'wePassPearl','Stair cheek')
    # Triangular infill under the sloping deck where it stands above the stair.
    incline('Curb infill',DIV-.027,DIV+.006,BOTTOM,TOP,L+.002,G+.002,'wePassPearl',.268)
    staircase(-19.1645,74.861,0,G,L,EAST-DIV,.336,7,(-.836,.836),'weStone','weAsh',
              'Link stair',METAL,.537)
    # Uphill guard beside the deep end, with the same metal at the handrail returns.
    rails(DIV+.117,TOP-.168,75.124,G,G)
    for y in (BOTTOM+.084,72.478,74.915,TOP-.081):
        z=L if y<74 else G
        box('Threshold',(-19.169,y,z+.002),(1.628,.064,.004),'wePassOchre')
    for y in (63.482,64.671,65.836,67.011,68.19,69.36):
        box('Paving joint',(-20.218,y,L+.00075),(3.926,.004,.0015),'wePassBuff')
    for x in (-21.449,-20.123,-18.807):
        box('Paving joint',(x,66.544,L+.00067),(.004,6.643,.0013),'wePassBuff')


def lift(f,z):
    # Closed, static lift car at lower landing. Reference corridors show warm
    # stock, white reveals, brushed steel doors and a black floor indicator.
    f.l(0,.029,z,z+2.642,1.589,.104,IV,'Flush core')
    f.l(0,.089,z,z+2.227,1.292,.034,INK,'Rebate')
    for s in (-1,1):
        f.l(s*.289,.13,z+.014,z+2.153,.569,.035,METAL,'Lift door')
        f.l(s*.59,.147,z,z+2.17,.064,.083,ALL,'Steel reveal')
        f.l(s*.742,.159,z,z+2.485,.213,.087,METAL,'Steel surround')
        f.b(s*.682,.207,z+1.026,.053,.047,.151,INK,'Call plate')
        boss(f,s*.683,.24,z+1.042,.022,.01,ALL)
    f.b(0,.155,z+2.335,1.7,.097,.333,METAL,'Lift head')
    f.b(0,.213,z+2.317,.333,.018,.113,INK,'Indicator')
    tone(f,'UG',0,.226,z+2.321,.071,'weRose')
    for i in range(6):f.b(0,.075+i*.025,z+.005,1.293,.012,.009,ALL,'Threshold comb')


def oak(f,z):
    # Service-side corridor with a quiet orange wayfinding panel.
    for side in (-1,1):
        u=side*.409
        f.l(u,.029,z,z+2.166,.816,.068,'wePassPine','Oak leaf')
        for h,b in ((.52,.591),(1.532,.721)):
            f.b(u,.069,z+h,.561,.011,b,'wePassDusk','Vision panel')
            relief(f,u,.081,z+h,.59,b+.042,'weUmber',.023,.019)
        barrel(f,side*.064,.081,z+1.055,.059,.663)
        f.b(u,.088,z+.088,.785,.023,.139,METAL,'Kick plate')
        f.b(u,.098,z+1.524,.392,.012,.409,'weApricot','Panel')
        for k in range(5):f.b(u-.063+k*.031,.109,z+1.517,.023,.007,.086+.025*k,LINE,'Pattern')
    grid(f,1.733,.444,z+2.383,.053,1,1,'wePassGrey','wePassDusk')
    relief(f,0,.035,z+1.306,1.789,2.618,'wePassGrey',.063,.144)
    f.b(0,.071,z+1.123,.008,.01,2.113,'weUmber','Leaf joint')


def directory(f,z,turn=False):
    f.b(0,.051,z,1.341,.073,.581,INK,'Directory',.011)
    tone(f,'Wilkins Terrace',-.088,.091,z+.105,.108,LINE)
    tone(f,'Refectory',-.213,.091,z-.093,.094,IV)
    f.b(0,.093,z-.007,1.201,.009,.008,ALL,'Divider')
    for y in (-.094,.098):
        if turn:
            f.rod((.411,.108,z+y),(.541,.108,z+y),.007,'weDay')
            for s in (-1,1):f.rod((.484,.108,z+y+.056*s),(.542,.108,z+y),.007,'weDay')
        else:
            f.rod((.487,.108,z+y-.061),(.487,.108,z+y+.058),.007,'weDay')
            for s in (-1,1):f.rod((.487+s*.052,.108,z+y),(.487,.108,z+y+.058),.007,'weDay')


def consoles():
    # Coloured recycling bins and a programme rack stop short of the rails.
    for j,col in enumerate((INK,'wePassLeaf','wePassBlue','weApricot')):
        q=Face(-22.198,86.011+j*.493,pi/2)
        q.b(0,.165,G+.397,.464,.467,.794,'wePassGrey','Recycling bin',.039)
        q.b(0,.164,G+.834,.468,.471,.098,col,'Colour key',.024)
        q.b(0,.171,G+.886,.267,.174,.016,INK,'Slot')
        q.b(0,.409,G+.558,.221,.017,.207,col,'Label')
        tone(q,('General','Mixed','Paper','Food')[j],0,.419,G+.568,.048,LINE)
        q.b(0,-.068,G+1.194,.431,.027,.293,col,'Wall header')
        for i in range(4):q.b(0,-.044,G+1.172-.019*i,.214,.009,.008,LINE,'Legend')
    f=Face(-22.282,88.803,pi/2)
    f.l(0,.094,G+.044,G+1.916,.792,.168,INK,'Programme rack')
    for j in range(4):
        z=G+.249+j*.408
        for i in range(3):
            x=(i-1)*.231
            m=('wePassBlue','weApricot','wePassLeaf','weRed','weIndigo')[(j*3+i)%5]
            f.b(x,.206,z+.156,.202,.06,.297,m,'Leaflet')
            tone(f,('UCL','ART','LIVE')[(i+j)%3],x,.242,z+.264,.041,IV)
            for k in range(3):
                f.b(x,.24,z+.07+k*.027,.147,.009,.012,IV,'Rule')
        f.b(0,.233,z,.778,.132,.033,ALL,'Shelf')
        f.rod((-.384,.279,z+.118),(.384,.279,z+.118),.008,ALL)
    # Slender timber posts and upholstered waiting bench in the turning bay.
    f=Face(-18.225,65.547,-pi/2)
    for i in (-1,0,1):
        u=i*.564
        f.b(u,.352,L+.429,.556,.562,.138,'wePassFloor','Upholstered seat',.042)
        f.b(u,.112,L+.787,.554,.187,.553,'wePassGrey','Back',.025)
        for s in (-1,1):
            f.b(u+s*.232,.302,L+.206,.038,.448,.408,INK,'Trestle')
            f.b(u+s*.232,.302,L+.215,.043,.344,.309,'wePassTeal','Insert')
    f.b(0,.073,L+1.723,1.624,.094,.842,IV,'Frame')
    q=f.offset(0,.119)
    q.b(0,.009,L+1.723,1.554,.013,.786,'wePassDusk','Mat')
    for j in range(22):
        u=(j-10.5)*.061
        q.b(u,.03,L+1.657+.128*sin(j*.478),.039,.019,.304+.101*sin(j*.813),
            ('wePassPearl','weMint','weApricot','wePassStone')[j%4],'Illustration')
    tone(q,'B L O O M S B U R Y',-.273,.043,L+1.997,.057,LINE)


def enclosure():
    group(LINK+'03 Backstage circulation')
    # Floor and soffit seam to the other half of the passage. No end wall at JOIN.
    block('Turn facing',JOIN,-18.134,62.982,Y0,L-.118,4.718,'stock')
    block('Western return',WEST-.105,WEST,Y1,69.42,L-.151,4.725,'stock')
    block('West side',-22.422,WEST,69.417,84.862,.349,5.132,'stock')
    block('Eastern return',EAST,-18.106,Y0,84.831,.422,5.137,IV)
    block('Corner jamb',-19.181,-18.116,84.696,84.842,G-.198,5.145,IV)
    # Close the physical volume above and beside the L-turn in OSM way 845163822.
    # The roof stages follow the measured Last Return cells to within the accuracy
    # of a lifted service block, with the adjoining screen roof over its southern end.
    block('Return',-22.191,-15.974,61.493,63.023,-.094,5.276,'stock')
    block('Service spine',-18.151,-15.974,63.021,69.387,.013,5.263,'stock')
    block('West jamb',-23.298,WEST-.028,66.373,69.382,.418,5.134,'stock')
    block('Gordon link',-24.075,-15.921,61.469,68.766,5.243,13.287,'stock')
    block('Open corner',-23.181,-15.929,68.675,69.454,5.227,13.259,'stock')
    block('Soffit over plant',-24.088,-15.912,61.458,68.774,13.274,13.438,'lead')
    for y in (61.676,68.716):box('Roof kerb',(-20.004,y,13.511),(8.107,.116,.22),ALL)
    for j in range(13):
        box('Roof seam',(-23.867+.611*j,65.06,13.443),(.027,6.867,.034),ALL)
    block('Upper lift shaft',-19.357,-16.318,61.531,68.576,13.219,15.434,'lodgebrick')
    block('Shaft cover',-19.404,-16.23,61.469,68.644,15.421,15.617,'lead')
    for j in range(18):
        box('Vent blade',(-19.423,63.753,13.91+j*.068),(.169,2.664,.033),'weWear')
    block('Shaft cap',-21.725,-19.39,61.487,63.537,13.097,15.234,'weWear')
    for x in (-21.127,-19.981):
        cyl('Cylinder',(x,62.473,15.382),.447,.326,ALL,18)
        cyl('Roof cowling',(x,62.473,15.575),.492,.076,INK,18)
    block('Passage soffit',JOIN+.044,-18.14,63.073,69.331,COVER,5.291,IV)
    block('West fascia',WEST-.031,JOIN+.052,Y1,69.331,COVER,5.287,IV)
    block('Suspension trim',JOIN-.037,JOIN+.049,Y0,Y1,COVER-.035,COVER+.049,ALL)
    block('Ceiling',WEST-.019,EAST+.053,69.284,84.826,4.843,5.143,IV)
    block('Soffit step',WEST,EAST,69.242,69.401,COVER,4.847,IV)
    brickwork(Face(-20.202,Y0,pi),3.972,L+.092,3.068,66)
    brickwork(Face(WEST,70.215,pi/2),7.723,L+.135,2.961,67)
    brickwork(Face(WEST,79.468,pi/2),10.583,G-.142,3.151,68)
    # Wall base and a single raised soldier band near the junction.
    for i in range(57):
        box('Stock header',(-22.141+i*.069,Y0+.026,L+1.185),(.06,.035,.214),
            ('wePassOchre','wePassUmber','wePassBuff')[i%3])
    block('Back wall base',JOIN,EAST,Y0,Y0+.042,L,L+.134,INK)
    block('Wall base',WEST,WEST+.043,Y1,BOTTOM,L,L+.127,INK)
    block('Wall base',EAST-.044,EAST,Y0,72.49,L,L+.123,INK)
    block('Wall base',EAST-.044,EAST,74.879,84.758,G,G+.13,INK)
    directory(Face(-21.099,Y0+.034,pi),L+1.833,True)
    lift(Face(EAST,70.582,-pi/2),L)
    oak(Face(EAST,78.388,-pi/2),G)
    f=Face(EAST,81.21,-pi/2)
    flyer(f,G+1.681,5,.659,.944)
    flyer(f.offset(-.902),G+1.681,6,.659,.944)
    egress(Face(EAST-.013,78.388,-pi/2),G+2.774,.123,'')
    # Metal brackets and oak wall rails continuing past the side-lift vestibule.
    for x,a,b,z in [(WEST+.091,Y1+.19,BOTTOM-.61,L),(EAST-.091,66.651,69.398,L),
                     (EAST-.091,79.515,83.867,G)]:
        chromeline((x,a,z+.933),(x,b,z+.933),.027,'weTeak')
        n=max(2,round((b-a)/.637))
        for j in range(n+1):
            y=a+.04+(b-a-.08)*j/n
            beam('Bracket',(x,y,z+.924),(x+(.085 if x>EAST-.2 else -.085),y,z+.86),.012,METAL,7)
    consoles()


def lighting():
    group(LINK+'04 Suspended ceiling')
    for y,Y,h,count in [(Y0,69.29,COVER,3),(69.398,84.844,4.843,4)]:
        x,X=WEST+.03,EAST
        n=max(1,round((Y-y)/.617));m=7
        d=(Y-y)/n;w=(X-x)/m
        for j in range(n):
            for i in range(m):
                a=x+(i+.5)*w;b=y+(j+.5)*d
                box('Ceiling tile',(a,b,h-.013),(w-.006,d-.006,.021),
                     IV if (i+3*j)%9 else 'wePassPearl')
        for j in range(n+1):
            box('Grid',(x+(X-x)*.5,y+j*d,h-.022),(X-x,.011,.02),'wePassLine')
        for i in range(m+1):
            box('Grid',(x+i*w,y+(Y-y)*.5,h-.022),(.011,Y-y,.02),'wePassLine')
        for j in range(count):
            i=round(n*(j+.5)/count-.5)
            u=3 if count==3 else (2 if j%2==0 else 4)
            a=x+(u+.5)*w;b=y+(i+.5)*d
            box('Lighting tray',(a,b,h-.027),(w-.017,d-.02,.029),ALL)
            box('Opal lens',(a,b,h-.044),(w-.041,d-.054,.014),'weDay')
            for v in range(7):
                box('Louvre',(a,b+(v-3)*.071,h-.059),(w-.058,.009,.026),IV)
            area('Link ceiling',(a,b,h-.093),76 if count==3 else 119,w*.91,d*.91,color=(1,.968,.917))
    # Pendant wayfinding above the two lanes, read only after entering.
    f=Face(-20.547,84.449,pi)
    directory(f,G+2.451,False)
    for s in (-1,1):f.rod((s*.544,.05,G+2.723),(s*.544,.05,4.842),.007,ALL,6)
    q=Face(-20.433,69.483,0)
    plaque(q,0,.026,L+2.694,1.694,.292,'Gordon Street',.129,INK,'weDay')
    for s in (-1,1):q.rod((s*.693,.028,L+2.828),(s*.693,.028,COVER),.007,ALL,6)


def views():
    # The last sample on the café tour doubles as the start of this approach.
    landing=[(-12.972,93.478,.082),(-13.013,92.828,.082),(-13.251,92.391,.082),
             (-13.732,92.217,.082),(-14.068,92.211,.224),(-17.349,92.331,G),
             (-17.863,92.312,G),(-18.093,92.222,G),(-18.334,92.026,G),
             (-18.379,91.324,G),(-18.398,90.659,G),(-18.512,90.333,G),(-18.774,90.094,G)]
    door=[(-19.231,90.031,G),(-20.079,90.023,G),(-20.436,89.968,G),
          (-20.671,89.828,G),(-20.831,89.603,G),(-20.873,89.174,G),(-20.857,87.702,G)]
    turn=[(-20.912,66.321,L),(-20.944,65.631,L),(-21.077,65.232,L),
          (-21.331,64.961,L),(-21.69,64.805,L),(JOIN,64.757,.794)]
    ramp=[(-21.045,85.182,G),(-21.131,TOP,G),(-21.164,BOTTOM,L),(-21.039,67.842,L)]+turn
    route(GATE,points(landing+door+ramp))
    branch=[door[-1],(-20.411,85.451,G),(-20.244,84.677,G),(-20.014,84.326,G),
            (-19.669,84.113,G),(-19.375,83.942,G),(-19.221,83.629,G),(-19.158,83.108,G),
            (-19.159,80.237,G),(-19.156,75.321,G),(-19.156,74.952,G),
            (-19.164,72.642,L),(-19.173,72.039,L),(-19.229,70.612,L),
            (-19.603,69.248,L),(-20.459,67.752,L)]+turn
    route(STAIR,points(branch))
    route(SIDE,points([(-10.519,88.233,G),(-12.958,88.294,G),(-14.014,88.257,G),
              (-16.781,88.311,G),(-17.723,88.647,G),(-18.135,89.062,G),
              (-18.302,89.577,G),(-18.547,89.894,G),(-18.853,90.009,G)]+door+branch[1:]))
    tag='Wilkins Terrace Link • '
    for k,desc,eye,target,lens in [
        (1385,'side stair from Gordon Street',(-11.843,92.487,1.676),(-18.298,92.344,2.257),24),
        (1386,'lift and grille',(-20.757,95.497,1.702),(-19.616,91.862,1.97),18),
        (1387,'on the café landing',(-18.479,92.549,G+1.61),(-19.183,90.149,G+1.282),17),
        (1388,'double doors',(-21.438,89.745,G+1.625),(-18.506,90.17,G+1.359),19),
        (1389,'programmes',(-19.961,85.877,G+1.562),(-22.162,88.257,G+1.217),22),
        (1390,'the two lanes',(-21.037,84.792,G+1.51),(-20.493,76.326,2.529),22),
        (1391,'side stair',(-19.191,75.924,G+1.602),(-19.444,70.051,L+.989),18),
        (1392,'looking back to the landing',(-19.154,71.493,L+1.579),(-19.876,77.13,G+1.113),19),
        (1393,'lift lobby',(-21.504,68.821,L+1.626),(-18.282,70.309,L+1.335),19),
        (1394,'the last bay',(-21.067,67.164,L+1.54),(-18.469,65.762,L+1.13),21),
        (1395,'stock brick turn',(-19.721,65.424,L+1.611),(-21.667,63.245,L+1.508),23),
        (1396,'from the terrace passage',(-21.812,64.751,L+1.62),(-19.847,70.007,L+1.429),18)]:
        camera(k,tag+desc,eye,target,lens)


def build():
    shared_entry();walk_surface();enclosure();lighting();views()

