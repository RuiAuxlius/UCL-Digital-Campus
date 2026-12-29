"""Andrew Huxley Building (2004–05, HLM).
Public approach only. Survey of London Monograph 19, fig. 109, pp. 157–159.
Axes are the local campus axes. -Y is the west face on the South Quad,
-X the north front, where the wall steps back beside the visitor reception.
"""
from teaching_parts import *
D='59 Andrew Huxley / '
LEGACY='10 Central Campus / Andrew Huxley Building'
WEST=Room(73.35,5.124)
NORTH=Room(73.352,27.644,-T)
LOBBY=Room(77.387,31.281,-T,.386)
CORAL=('tFired','tFired','tLightClay','tLightClay','tClay','tFired')
def omit(group,name,mat,center,size):
    # Retain the OSM mass, including the notched north return. Replace the
    # placeholder fenestration, coping, and exposed rooftop plant.
    return group==LEGACY and name!='Andrew Huxley Building'
def tile(f,x,X,z,Z,n,k,seed=1,depth=.176):
    # The large dark module joints are deeper than the thin joints within
    # each vertically stacked terracotta panel.
    f.slab('Shadow joint',x,X,-depth+.053,.032,z,Z,'nIron')
    dx=(X-x)/n;dz=(Z-z)/k;R=Random(seed)
    for i in range(n):
        for j in range(k):
            q=f.at(x+(i+.5)*dx,-depth,z=z+(j+.5)*dz)
            q.b('Clay',0,.018,0,dx-.024,.077,dz-.021,R.choice(CORAL),.005)
            if dz>.803:q.b('Horizontal rebate',0,-.021,0,dx-.033,.009,.012,'tTerra')
    for h in(z,Z):f.b('Edge flashing',.5*(x+X),-.064,h,X-x,.302,.051,'nIron',.003)
def strip_window(f,x,X,z,Z,n,seed=0):
    dx=(X-x)/n
    f.slab('Dark reveal',x,X,-.073,.072,z,Z,'tDeep')
    for i in range(n):
        q=f.at(x+(i+.5)*dx,z=(z+Z)*.5)
        r=(i+seed)%7
        q.b('Solar glass',0,-.088,0,dx-.046,.014,Z-z-.047,('tPane','tCurtain','glass','tCurtain','tPane','glass','tTint')[r])
        q.b('Weather seal',dx*.5,-.116,0,.048,.103,Z-z,'nIron')
        if r in(1,3,6):
            for k in range(int((Z-z)/.053)-1):q.b('Blind slat',0,-.102,(Z-z)*.5-.048-k*.053,dx-.057,.014,.009,'tMist')
        q.b('Glass skin',0,-.117,0,dx-.064,.006,Z-z-.048,'clearPane')
    frame(f,(x+X)*.5,-.109,(z+Z)*.5,X-x,.126,Z-z,.049,'nIron',.005)
def prepare():
    # Retain footprint and 3 floors. Set roof back to follow the EA 1 m DSM,
    # and remove only the entrance alcoves, curtain-wall recess and visitor spaces.
    for q in ((72.6,4.014,11.787,76.342,28.61,15.62),
              (72.781,4.84,11.787,82.713,8.692,15.66),
              (76.752,27.79,11.787,80.358,38.676,15.66),
              (82.621,4.33,.021,87.918,8.421,14.484),
              (76.871,28.942,.254,83.752,34.639,3.39),
              (72.895,14.968,.021,76.068,17.096,2.914)):
        api.excavate(LEGACY,q)
def roof():
    g.group(D+'04 Oversailing roof and third floor')
    # The lower deck is the setback terrace at the laboratory / curtain-wall junction.
    for a,b,c,d in ((73.359,76.351,5.144,27.651),(76.349,82.731,5.138,8.672),(77.393,80.384,27.783,38.532)):
        O.slab('Terrace',a,b,c,d,11.777,11.832,'lead')
    roofline=[(76.327,8.621),(82.692,8.621),(82.692,5.071),(90.127,5.071),(90.127,9.363),(91.22,9.363),(91.22,33.763),(89.832,33.763),(89.832,38.528),(80.322,38.528),(80.322,27.438),(76.327,27.438)]
    O.poly('Parapet under oversail',roofline,14.13,14.915,'tDeep')
    eaves=[(75.467,7.414),(81.369,7.414),(81.369,3.247),(90.732,3.247),(90.732,8.787),(91.512,8.787),(91.512,34.669),(90.254,34.669),(90.254,38.943),(79.871,38.943),(79.871,27.898),(75.467,27.898)]
    O.poly('Soffit',eaves,14.862,15.031,'nWash')
    O.poly('Seam cap',eaves,15.032,15.223,'lead')
    for a,b in zip(eaves,eaves[1:]+eaves[:1]):
        q,w=edge(O,a,b)
        q.b('Fascia',0,0,15.087,w+.027,.073,.268,'nCast',.009)
        q.b('Drip',0,-.046,15.231,w+.047,.051,.046,J)
    for x in(77.184,80.161,83.988,87.997):O.b('Soffit batten',x,5.968,14.839,.047,4.793 if x>81 else 3.046,.052,'nCast')
    for x in(83.234,86.879,90.11):O.b('Soffit strip',x,4.025,14.78,.106,1.142,.097,'opalWarm')
    for x in(76.372,80.332):
        y,Y=(8.628,27.635) if x<80 else (27.853,38.459)
        q=Room(x,Y,-T)
        strip_window(q,0,Y-y,11.797,14.842,round((Y-y)/1.416),2)
    strip_window(Room(76.337,8.68),0,6.362,11.807,14.861,4,1)
    tile(Room(87.889,5.152),0,2.238,11.82,14.841,2,2,29)
    # A thin flue is the only prominent piece of plant on this roof.
    for z,r,h in((15.31,.249,.26),(16.122,.127,1.844),(16.756,.178,.049),(17.044,.158,.093)):
        O.col('Stainless flue',87.626,19.216,z,r,h,J,18)
    for j in range(2):O.rod('Aerial',(87.626+.482*j,19.937,15.177),(87.626+.482*j,19.937,16.104+.417*j),.019,J)
    for a,b in (((75.805,7.786),(82.727,7.786)),((75.805,27.363),(75.805,7.786)),((79.284,38.219),(79.284,27.798))):
        q,w=edge(O,a,b)
        for v in(12.222,12.792):q.b('Tubular guard',0,0,v,w,.037,.046,J,.005)
        n=round(w/1.315)
        for j in range(n+1):q.col('Guard',w*(j/n-.5),0,12.282,.021,1.034,J,8)
def west():
    g.group(D+'01 South Quadrangle / west elevation')
    f=WEST
    f.slab('Stock',-.023,9.292,-.086,.082,-.09,3.253,'stock')
    # Fig. 109 shows a six-module wall and four-module recessed bands.
    for k,(a,b,c,m) in enumerate(((3.241,4.707,6.111,7.618),(7.614,8.892,10.31,11.808))):
        tile(f,-.025,9.343,a,b,6,1,27+k)
        tile(f,-.025,1.556,b,c,1,1,k)
        tile(f,7.779,9.343,b,c,1,1,k+4)
        strip_window(f,1.55,7.781,b,c,4,3+k)
        tile(f,-.025,9.343,c,m,6,1,k)
    f.b('Fascia',4.642,-.049,3.063,9.322,.216,.291,'nCast')
    strip_window(f,.341,7.778,.062,2.649,5,4)
    for x in(.232,7.879):
        f.b('Return',x,-.148,1.401,.097,.123,2.714,J)
    f.b('Meeting rail',4.068,-.166,1.069,7.427,.079,.039,'nIron')
    tile(f,14.533,16.811,.011,11.827,2,9,5)
    # The glazed bay is a volume, with opaque spandrels and visible slab ends.
    h=f.at(9.311)
    h.slab('Inner shadow',-.052,5.275,3.153,3.337,.025,14.837,'tDeep')
    for a,b,mat in ((-.104,.032,'stock'),(5.138,5.31,'nWash')):
        h.slab('Jamb',a,b,-.038,3.432,.068,14.895,mat)
    for k,z in enumerate((.062,3.259,7.505,11.688,14.86)):
        h.b('Cantilevered slab',2.61,1.54,z-.114,5.265,3.365,.256,'nWash')
        if k in (0,4):continue
        h.b('White spandrel',2.609,-.146,z-.065,5.214,.097,.382,'nWash')
        h.b('Flush shadow line',2.604,-.191,z+.112,5.198,.049,.051,'lead')
    for k,(a,b) in enumerate(((3.39,7.25),(7.705,11.442),(11.877,14.756))):
        for j in range(4):
            x=1.296*(j+.5)
            centre=(a+b)/2
            h.b('Curtain backing',x,.248,centre,1.296,.062,b-a,'tTint' if k!=1 else 'tPane')
            h.b('Panel',x,-.111,centre,1.292,.012,b-a,'clearPane')
            if j<3:h.b('Pressure bar',x+.648,-.123,centre,.044,.115,b-a,'nIron')
            h.b('Solar blind',x,-.071,b-.361,1.267,.033,.718,'tCurtain' if k else 'tTint')
        for v in(a,b,b-.736):h.b('Transom',2.589,-.127,v,5.187,.131,.037,'lead')
        for x in(.041,5.103):
            h.b('Vertical seal',x,-.138,centre,.049,.115,b-a,'nIron')
            for r in range(5):h.rod('Bolt',(x,-.196,a+.345+r*.582),(x,-.226,a+.345+r*.582),.018,J,7)
    for i in range(8):
        h.b('Stair return',1.53,2.363-.259*i,.193+i*.172,1.371,.284,.128,'oakMid')
    h.b('Entrance mat',2.62,.768,.081,2.634,1.271,.036,'tFelt')
    h.b('Backing',2.604,2.73,1.536,5.134,.123,2.974,'tCurtain')
    h.b('Name band',1.24,2.632,1.747,2.359,.071,.483,'tDeep')
    h.txt('Andrew Huxley Building',1.237,2.583,1.742,.149)
    h.light('AHB | entrance',2.687,1.968,2.827,41.,3.419,1.829)
    for x,w in ((.993,2.014),(4.308,1.748)):
        screen(h,x,-.083,1.536,w,2.961,2,1,'nIron','clearPane',.027)
        for j in range(11):
            h.b('Manifestation',x+(j-5)*w*.081,-.116,1.149,.031,.009,.036,A)
    for k in range(23):h.b('Veneer',2.704,-.105,.132+k*.124,1.39,.138,.122,'oakLight',.004)
    for z in(.511,1.04,1.587,2.138,2.692):
        h.b('Vision panel',2.686,-.181,z,1.028,.036,.188,'nIron')
        h.b('Glass',2.686,-.212,z,.982,.031,.162,'glass')
        h.b('Trim',2.686,-.237,z-.089,1.018,.059,.026,J,.003)
    h.rod('Pull',(2.088,-.27,.93),(2.088,-.27,1.552),.025,J)
    for v in(.938,1.54):h.rod('Bracket',(2.088,-.269,v),(2.088,-.153,v),.021,J)
    h.b('Head',2.623,-.112,2.988,5.283,.249,.139,J)
    h.b('Canopy',2.593,-.837,3.218,5.385,1.887,.167,'nWash',.008)
    for y in(-1.736,-.522):h.b('Fascia',2.599,y,3.193,5.399,.069,.162,'lead',.004)
    for x in(.198,4.978):
        h.rod('Canopy tie',(x,-1.591,3.318),(x,-.205,4.541),.028,J)
        h.b('Fin',x,-.906,3.289,.086,1.653,.127,'lead')
    # Short slatted bench beside the portal. Do not encroach on the cycle shelter.
    for j in range(5):h.b('Seat',-.292,-.589+j*.097,.441,2.22,.088,.068,'oakMid',.008)
    for v in(-1.186,.581):h.b('Bracket',v,-.367,.222,.111,.487,.419,I,.01)
    h.b('Back',-.721,-.111,.781,1.266,.093,.288,'oakMid',.014)
    h.b('Soffit light',2.661,-.98,3.123,1.963,.076,.044,'opalWarm')
    h.b('Threshold',2.598,-.493,.021,5.191,1.045,.063,'nCast')
def office():
    g.group(D+'02 Huxley Court / north elevation')
    f=NORTH
    # A low band of stock brick with a separate glazed lobby.
    for x,X in ((0,10.68),(12.566,22.521)):
        f.slab('Stock',x,X,-.092,.064,-.121,3.248,'stock')
        f.slab('Plinth',x,X,-.119,.014,-.126,.148,'nGrout')
    f.slab('Lintel',10.627,12.638,-.082,.07,2.561,3.266,'stock')
    f.b('Drip',11.26,-.139,3.148,22.635,.179,.111,'lead')
    for x,X in ((.574,5.281),(5.679,10.708),(12.568,17.582),(18.017,22.165)):
        strip_window(f,x,X,.146,2.577,3,1)
        f.b('Privacy film',(x+X)*.5,-.159,.561,X-x-.069,.013,.804,'tCurtain')
        f.b('Transom',(x+X)*.5,-.186,.997,X-x,.066,.082,'nIron')
        for j in range(1,3):
            f.b('Jamb',x+(X-x)*j/3,-.168,.577,.047,.119,.946,'nIron')
    for k,(a,b,c,m) in enumerate(((3.239,4.709,6.116,7.607),(7.607,8.884,10.30,11.802))):
        tile(f,-.046,22.575,a,b,15,1,k+65)
        for x,X in ((-.046,1.471),(10.488,11.996),(21.091,22.575)):
            tile(f,x,X,b,c,1,1,16)
        for x,X in ((1.471,10.488),(11.996,21.091)):strip_window(f,x,X,b,c,6,k+1)
        tile(f,-.046,22.575,c,m,15,1,k+7)
    r=Room(73.361,16.017,-T,.049)
    r.slab('Threshold',-1.029,1.035,-.262,2.703,-.116,.0,'nThreshold')
    r.slab('Canopy reveal',-1.029,1.035,.144,2.713,2.495,2.956,W)
    for s in(-1,1):
        r.b('Return',.974*s,1.304,1.259,.143,2.793,2.562,W)
        r.b('Skirt',.893*s,1.258,.063,.051,2.782,.118,I)
        screen(r,.683*s,-.144,1.224,.514,2.483,1,1,'nIron','clearPane')
        r.b('Light',.67*s,-.176,.983,.559,.091,.092,'nIron')
        r.b('Sill',.673*s,-.164,.041,.559,.078,.072,'lead')
        r.b('Jamb',.421*s,-.174,1.211,.057,.121,2.487,'nIron')
        r.b('Upper rail',.411*s,-.131,2.158,.039,.154,.713,'nIron')
    screen(r,0,-.145,2.321,.819,.299,1,1,'nIron','clearPane')
    for x,y,w,o in ((-.41,-.144,.814,1.56),(-.422,2.553,.848,0.)):
        p=r.at(x,y,o)
        screen(p,w*.5,0,1.093,w,2.171,1,2,'nIron','clearPane' if o else 'tCurtain',.082)
        p.b('Pull',w-.107,-.109,.993,.042,.043,.409,J,.006)
        p.b('Kick',w*.5,-.055,.077,w,.021,.144,J)
        p.b('Card',w*.5,-.061,1.537,.473,.021,.211,A)
        p.txt('UCL',w*.5,-.077,1.534,.109,'tDeep')
    for s in(-1,1):
        screen(r,s*.683,2.602,1.242,.507,2.433,1,2,'nIron','tPane',.061)
    screen(r,0,2.569,2.331,.833,.356,1,1,'nIron','tPane')
    r.b('Mat',0,.561,.012,1.67,1.413,.024,'tFelt')
    notice(r.at(.882,1.397,-T),'Arts and Humanities',1.644,511,'tTeal')
    strip(r,0,1.534,2.49,.394,.669)
    r.light('AHB | office vestibule',0,1.447,2.313,38.,1.223,1.796)
    r.b('Plaque',1.816,-.211,1.653,1.213,.073,.464,'tDeep',.003)
    r.txt('UCL',2.17,-.261,1.74,.139)
    r.txt('Arts and Humanities',1.813,-.266,1.557,.087)
    for x in (-1.146,1.141):
        r.col('Bollard',x,-.628,.341,.054,.811,J,12)
        r.col('Foot',x,-.628,-.019,.118,.052,J,10)
        r.col('Reflector',x,-.628,.655,.057,.043,'nWash',12)
    for x in(-1.769,1.842):
        r.b('Wall light',x,-.236,2.736,.212,.213,.177,'nIron',.018)
        r.b('Lens',x,-.241,2.658,.189,.163,.023,'opalWarm',.007)
        r.light('AHB | entry wall',x,-.361,2.578,21.,.448,.431,(x,-.093,1.367))
    r.light('AHB | portico bounce',0,-2.311,3.097,77.,2.038,3.829,(0,-.257,1.223),(.831,.903,.971))
    for i in range(30):
        v=6.362+.677*i
        for j in range(6):
            x=69.02+.747*j
            O.b('Forecourt slab',x,v,.005,.741,.671,.054,'nGrout' if j==0 else 'sidewalk' if j==5 else 'paving',.004)
        O.b('Threshold drain',73.092,v,.017,.073,.663,.042,'nIron')
    O.walk('Andrew Huxley • Huxley Court office lobby',[(70.962,13.363,.021),(71.462,15.452,.021),(71.876,15.919,.031),(72.347,16.008,.033),(73.309,16.009,.048),(74.574,15.943,.049),(75.143,15.997,.049)])
def south_and_east():
    g.group(D+'05 Stock brick and Pharmacology link')
    # Recesses to the rear indicate separate occupancies. Internal connections
    # are not implied. Third-floor link only, bounded by the adjacent block.
    for j,(q,w,h) in enumerate(((Room(90.126,5.153,T),4.205,14.922),
              (Room(90.082,9.335),1.203,14.932),
              (Room(91.244,9.339,T),24.427,14.932),
              (Room(91.263,33.709,pi),1.484,14.823),
              (Room(89.81,33.723,T),4.864,14.928),
              (Room(89.822,38.544,pi),12.445,11.789),
              (Room(77.39,27.651,pi),4.057,11.804))):
        q.slab('Stock',0,w,-.072,.134,-.073,h,'stock')
        q.b('Coping',w*.5,-.063,h,w,.157,.159,'lead')
        for z in(3.091,7.56,11.735):q.b('Shadow',w*.5,-.091,z,w,.067,.081,'nGrout')
        if j==5:
            q.slab('Stock',0,9.459,-.072,.134,11.79,14.849,'stock')
            strip_window(q,.981,8.144,12.263,14.257,5)
        if w<2.01:continue
        for k in range(3):
            z=(1.753,5.478,9.663)[k]
            n=round(w/3.18)
            for i in range(n):
                x=w*(i+.5)/n
                if j==2 and (not k and i in(1,2,6)or k==2 and i==2):continue
                strip_window(q,x-1.006,x+1.006,z-.723,z+.723,2,i+k)
                q.b('Cill',x,-.186,z-.767,2.151,.231,.069,'nGrout')
        if j==2:
            for x,X in ((.216,5.474),(9.774,23.767)):
                strip_window(q,x,X,11.986,14.216,round((X-x)/1.871),2)
            r=q.at(4.711)
            tile(q,.081,2.324,.041,3.189,2,3,4)
            for x in(0.,14.397):
                a=r.at(x)
                screen(a,0,-.134,1.143,.986,2.266,1,2,'nIron','tCurtain',.071)
                a.b('Pull',.34,-.234,1.204,.043,.044,.393,J)
                a.b('Recess',0,-.36,2.813,2.164,.734,.116,'nSlate')
                a.b('Light',0,-.171,2.496,.294,.137,.157,'nWash')
            r.b('Tablet',1.033,-.114,1.54,.922,.062,.272,I)
            r.txt('Student Mediator',1.033,-.154,1.54,.077)
        if j in(0,2,4,5):
            q.col('Drain',.161,-.19,6.98,.055,14.043,'lead',8)
            for k in range(6):q.col('Band',.161,-.195,.937+k*2.441,.067,.059,'nIron',8)
    # OSM nodes bracket the bridge where the lidar line rises above the service court.
    O.slab('Bridge deck',91.174,93.22,15.802,17.933,10.428,10.792,'lead')
    O.slab('Bridge soffit',91.174,93.22,15.787,17.943,13.061,13.228,'nCast')
    for s in(-1,1):
        r=Room(92.178,16.875+s*1.019,pi if s>0 else 0)
        screen(r,0,0,11.939,2.09,2.293,3,1,'lead','clearPane',.044)
        r.b('Rail',0,.151,11.764,2.142,.047,.061,J)
        for j in range(6):r.col('Guard',(j-2.5)*.369,.151,11.312,.014,.975,J,6)
        for x in(-.973,.974):r.b('Column',x,0,11.877,.097,.125,2.519,'nIron')
def planting_kit():
    # Low ground-cover specimens. Each leaf is folded along a narrow midrib,
    # with a far tip that turns below the broadest part of the foil.
    for k in range(3):
        with g.prototype('Huxley • shrub '+str(k)):
            rng=Random(k+4384)
            for j in range(13):
                a=j*2.39996+rng.uniform(-.241,.272)
                r=rng.uniform(.077,.232)
                z=rng.uniform(.089,.234)
                end=(cos(a)*r,sin(a)*r,z)
                O.rod('Branch',(0,0,.006),end,.004,'nRock',4,.0015)
                for i in range(9):
                    d=i*2.399+a+rng.uniform(-.3,.3)
                    p=O.at(end[0],end[1],d,end[2]-.03+.009*i)
                    length=rng.uniform(.074,.135)
                    w=length*rng.uniform(.227,.417);lift=length*rng.uniform(-.23,.8)
                    v=[p.p(0,0,0),p.p(.277*length,.712*w,lift*.397),p.p(.538*length,w,lift*.82),p.p(.861*length,.521*w,lift*.829),p.p(length,0,lift-.025),p.p(.857*length,-w*.482,lift*.818),p.p(.493*length,-w,lift*.844),p.p(.268*length,-w*.747,lift*.443),p.p(length*.53,0,lift*.773+.015)]
                    g.mesh('Leaf',v,[(8,(u+1)%8,u)for u in range(8)],rng.choice(('leaf1','leaf2','leaf2','leaf3','leaf4','nGrass')),True)
def access():
    g.group(D+'06 Huxley Court / approach')
    q=Room(77.387,31.281,-T)
    # Long approach and short return flight, independently modelled.
    q.slab('Landing',-2.958,1.146,-1.729,.184,-.123,.386,'nThreshold')
    q.slab('Landing',-2.992,-.776,-2.237,-1.62,-.107,.386,'nThreshold')
    a=-4.953;b=-1.728
    ramp=q.at(-.914,a,T)
    ramp.shape('Ramp',[(0,-.16),(b-a,-.16),(b-a,.386),(0,.024)],-1.829,0,'nThreshold')
    for j in range(5):
        v=j*.249
        q.b('Paving joint',0,-1.56+v,.387,1.878,.007,.003,'nGrout')
    for j in range(3):
        y=-3.223+j*.331;h=.025+(j+1)*.1203
        q.slab('Step',-2.939,-1.181,y,y+.337,-.041,h,'nCast')
        q.b('Stone nosing',-2.055,y+.029,h+.006,1.763,.063,.009,'nStone')
        for i in(-1,1):q.b('Joint',-2.051+i*.341,y+.191,h+.002,.006,.261,.006,'nGrout')
    for x in(-2.877,-1.225):
        q.path('Handrail',[(x,-3.442,.978),(x,-3.224,1.026),(x,-2.316,1.35),(x,-1.891,1.351)],.031,'nIron',8)
        for y,h in((-3.215,.99),(-2.306,1.35),(-1.899,1.35)):
            q.col('Post',x,y,h-.453,.028,.918,'nIron',8)
    q.slab('Cheek',-1.181,-.927,-3.447,-1.842,-.139,.422,'stock')
    q.slab('Coping',-1.203,-.906,-3.477,-1.832,.406,.484,'lead')
    planting_kit()
    for i,(x,X,y,Y) in enumerate(((-6.205,-3.006,-4.796,-.36),(.993,3.418,-4.913,-.364))):
        q.slab('Planter',x,X,y,Y,-.122,.614,'stock')
        q.slab('Rim',x-.043,X+.049,y-.041,Y+.046,.577,.678,'lead')
        q.slab('Compost',x+.089,X-.086,y+.113,Y-.106,.666,.691,'nRock')
        R=Random(28+i)
        for k in range(38):
            u=R.uniform(x+.177,X-.153);v=R.uniform(y+.166,Y-.18)
            if not i and abs(v+2.49)<.655 and abs(u+4.61)<.588:continue
            q.ins('Huxley • shrub '+str(k%3),u,v,.68,R.random()*tau,s=R.uniform(.691,1.209))
    q.b('Surface drain',0,-4.925,.025,1.846,.085,.023,'nIron')
    for i in range(48):q.b('Screen',(i-23.5)*.038,-4.923,.039,.014,.076,.007,J)
    q.walk('Andrew Huxley • approach from Huxley Court',[(.521,-7.149,.021),(.048,-5.364,.024),(.013,-4.943,.027),(0,-1.76,.385),(0,-.516,.386),(.004,.116,.387),(.014,1.194,.388),(-.176,1.784,.388),(-.632,2.171,.388)])
def lobby():
    g.group(D+'03 Visitor reception')
    f=LOBBY
    # Brick facing to the north notch, broken only at the public door and window.
    f.slab('Stock',-7.278,-3.001,-.093,.121,-.467,2.929,'stock')
    f.slab('Stock',.477,3.638,-.093,.118,-.462,2.924,'stock')
    f.slab('Stock',-3.075,-.482,-.093,.118,-.462,.972,'stock')
    f.slab('Stock',-1.092,-.474,-.093,.114,.928,2.238,'stock')
    f.slab('Lintel',-3.099,.512,-.095,.106,2.186,2.926,'stock')
    screen(f,-2.067,.025,1.584,2.002,1.257,2,1,'nIron','clearPane',.044)
    f.b('Sill',-2.059,-.043,.969,2.218,.267,.071,'nSlate',.008)
    f.b('Masthead',1.338,-.146,1.609,1.458,.084,.453,'nIron',.007)
    f.txt('ID cards',1.109,-.197,1.679,.151)
    f.txt('UCL',1.868,-.196,1.514,.12,'nOrange')
    f.panel(-.804,-.122,1.623,.474,.682,'nWash','tInk',.04)
    f.txt('UCL',-.801,-.154,1.778,.091,'tInk')
    f.txt('Reception',-.801,-.157,1.591,.078,'tInk')
    f.b('Inset',-.802,-.156,1.392,.311,.006,.019,'tTeal')
    f.b('Light',0,-.165,2.511,.421,.139,.093,'opalWarm',.009)
    frame(f,0,.012,1.143,.976,.201,2.291,.093,'nIron',.004,bottom=False)
    a=f.at(.438,.119,-1.551)
    screen(a,-.399,0,1.093,.793,2.177,1,2,'nIron','clearPane',.074)
    a.rod('Pull',(-.64,-.081,.942),(-.64,-.081,1.233),.021,J)
    a.b('Plate',-.391,-.069,.078,.762,.018,.139,J)
    f.slab('Threshold',-.416,.419,-.151,.173,-.046,.009,J)
    f.slab('Carpet',-3.441,2.367,-.033,6.422,-.146,.003,'tFelt')
    f.slab('Ceiling',-3.36,2.369,.0,6.416,2.713,3.019,W)
    for x in(-3.214,2.173):
        f.b('Wall',x,3.159,1.374,.141,6.373,2.798,W)
        f.b('Skirting',x+(.077 if x<0 else -.077),3.093,.078,.044,6.143,.139,'nWash')
    f.b('Wall',-.553,5.61,1.411,5.355,.166,2.962,W)
    f.b('Mat',0,.749,.015,1.079,1.512,.022,'nIron')
    for i in range(21):f.b('Coir',0,.044+i*.064,.029,1.036,.008,.007,'tFelt')
    # The shallow timber counter has both seated and standing heights.
    for x,w,h in ((-2.464,1.356,.802),(-1.081,1.372,1.119),(.866,2.332,1.119)):
        f.b('Counter',x,3.373,h*.5,w,.767,h,'oakMid',.009)
        f.b('Return',x,3.344,h,w+.033,.888,.062,'oakLight',.011)
        f.b('Toe',x,2.984,.05,w-.01,.037,.089,'nRock',.003)
        for z in (h-.032,.116):f.b('Trim',x,2.984,z,w-.009,.019,.014,'eChestnut')
        if h>1.:
            f.b('Shelf',x,3.981,.769,w,.646,.058,'oakLight',.008)
            f.ins('Tutorial • desktop PC',x,3.978,.799,r=pi)
        else:f.ins('Tutorial • desktop PC',x,3.367,.835,r=pi,s=.834)
        taskchair(f,x+.074,4.568,.028,'tInk',.874)
    f.b('Pilaster',-.351,2.967,1.379,.114,.349,2.767,W)
    f.b('Nameplate',-.631,5.488,1.684,3.012,.054,.837,'tTeal',.009)
    f.txt('UCL',.589,5.45,1.848,.217)
    f.txt('Andrew Huxley Building',-.647,5.448,1.544,.196)
    f.b('Badge',-1.078,2.968,.837,.634,.041,.271,'tCivic')
    f.txt('Enquiries',-1.073,2.939,.834,.122)
    notice(f.at(2.096,1.361,-T),'Student services',1.914,31,'tPlum')
    notice(f.at(-3.123,1.762,T),'Campus news',2.119,65,'tTeal')
    for i in range(9):
        u=(i-4.5)*.599
        f.b('Grid',u-.277,2.819,2.701,.012,5.231,.018,'nWash')
        f.b('Grid',-.471,(i+.621)*.601,2.694,5.146,.012,.02,'nWash')
    for x in(-1.609,.187):
        for y in(1.173,2.973,4.773):strip(f,x,y,2.756,.551,.548)
    f.light('AHB | front desk',-.311,1.69,2.544,72.,3.158,2.341)
    f.light('AHB | clerestory',-.668,4.13,2.531,88.,4.279,2.143)
    f.light('AHB | window',-2.046,.491,1.654,26.,1.671,.967,(-1.042,3.231,.73),(.731,.834,.968))
    g.group(D+'02 Huxley Court / north elevation')
    # Side return and north-west setback using the AHB foyer coordinate origin.
    q=Room(77.383,38.539,-T)
    for k,(a,b,c,m) in enumerate(((3.239,4.709,6.116,7.607),(7.607,8.884,10.30,11.802))):
        tile(q,-.019,10.882,a,b,7,1,k+1)
        tile(q,-.019,1.516,b,c,1,1,k+7)
        strip_window(q,1.516,9.343,b,c,5,k+2)
        tile(q,9.343,10.882,b,c,1,1,k+15)
        tile(q,-.019,10.882,c,m,7,1,k+4)
    strip_window(q,1.143,3.347,1.184,2.494,2)
def build():
    west();office();lobby();access();south_and_east();roof()
    O.cam(556,'Andrew Huxley · South Quadrangle',(82.119,-16.281,4.883),(82.061,5.327,7.147),22.881)
    O.cam(557,'Andrew Huxley · Huxley Court',(68.971,8.496,1.886),(73.317,15.816,3.062),16.568)
    O.cam(558,'Andrew Huxley · north return',(72.038,28.657,1.891),(77.617,31.596,1.83),20.433)
    LOBBY.cam(559,'Andrew Huxley · student service counter',(-1.557,.613,1.585),(-.383,3.152,1.336),17.794)
