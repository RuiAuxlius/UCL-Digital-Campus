"""Torrington Place Training Centre B17 • 92 places with a low continuous rake."""
from torrington_parts import *
def balustrade(x,v,V,z,Z):
    h=.916
    for u in (0,.52,1):
        t=v+(V-v)*u;b=z+(Z-z)*u
        rod((x,t,b-.073),(x,t,b+h),.019,'tpCarbon',7)
    for d in (.139,.892):rod((x,v,z+d),(x,V,Z+d),.018,'tpCarbon',7)
    rod((x,v-.11,z+h-.048),(x,V+.11,Z+h+.048),.033,'tpWheat',9)
    # Narrow vertical loops, painted black, following the landing and tread rake.
    for j in range(14):
        def p(f,k):
            a=(j+f)/14
            return (x,v+(V-v)*a,z+(Z-z)*a+k)
        stroke=[p(.038,.154),p(.038,.777),p(.178,.862),p(.322,.878),p(.606,.878),p(.844,.812),p(.882,.774),p(.882,.214),p(.752,.169),p(.654,.146)]
        for a,b in zip(stroke,stroke[1:]):rod(a,b,.011,'tpCarbon',5)
def stairs():
    group(Z+'08 / Westward corridor and basement stair')
    # 24 risers at 165.5 mm. The half landing is broad enough for a smooth turn.
    slab(-23.592,-23.477,11.733,17.267,B-.219,4.235,'wallIvory','Stair wall')
    slab(-19.971,-19.759,11.78,17.266,B-.198,4.227,'wallIvory','Stair wall')
    slab(-23.551,-19.862,17.122,17.359,B-.203,4.223,'wallIvory','Window headwall')
    slab(-23.499,-19.921,11.746,17.184,3.927,4.247,'plasterWhite','Ceiling')
    slab(-23.488,-19.95,15.431,17.174,B+1.764,B+1.986,'tpGranite','Half landing')
    slab(-23.49,-19.904,11.784,17.164,B-.178,B,'tpGranite','Lower slab')
    slab(-21.833,-21.599,11.833,15.441,B,3.471,'wallIvory','Spine wall')
    for i in range(12):
        y=11.825+i*.301
        for x,z in ((-20.792,H-(i+1)*.1655),(-22.65,B+(i+1)*.1655)):
            item('Tread',x,y+.151,z-.171,1.661,.302,.342,'tpGranite')
            item('Metal strip',x,y+(.266 if x>-21 else .035),z+.002,1.659,.051,.009,'brushedMetal')
    for x in (-21.52,-20.064):balustrade(x,11.831,15.427,H-.095,B+1.997)
    for x in (-23.402,-21.921):balustrade(x,11.831,15.427,B+.08,B+1.975)
    for x,z in ((-22.662,H),(-20.763,B)):
        slab(x-.852,x+.852,11.692,11.827,z,z+2.81,'wallIvory','Closed return')
        slab(x-.857,x+.857,11.642,11.694,z,z+.164,'tpGrille','Base')
    # Doors held in a fully open position against the returns.
    for x,z in ((-20.784,H),(-22.647,B)):
        glazed(q(x,11.706),1.477,2.23,z,True,'tpGold')
        slab(x-.855,x+.855,11.688,11.801,z+2.318,z+3.291,'wallIvory','Lintel')
    for i in range(5):
        x=-23.071+i*.681
        for j in range(3):
            h=.753;z=B+2.712+h*.5+j*h
            panes(F,x,-17.082,z,.679,h,1,'tpIce','sash',.024)
            item('Opal glass',x,17.045,z,.632,.025,.691,'opalFlax')
    for x,v,z,c,w in ((-21.693,16.229,3.717,(1,.95,.87),62),(-21.794,15.154,1.548,(.95,.964,1.),124),(-22.674,12.851,.813,(.94,.98,1.),41),(-20.72,13.581,3.741,(1,.964,.894),67)):
        light('Well',x,v,z,w,1.189,1.223,c)
    rod((-23.271,16.924,B+2.922),(-20.151,16.924,B+2.922),.033,'tpWheat')
    # A narrow double vestibule leading to a panelled bench and six-sided stools.
    tiled(-24.719,-19.908,5.634,11.833,B,'tpGranite',.707)
    slab(-24.731,-19.856,5.529,5.781,B-.151,.661,'wallIvory','Corridor')
    slab(-19.956,-19.744,5.619,11.808,B-.134,.663,'wallIvory','Corridor')
    slab(-24.718,-23.448,10.723,11.724,B-.208,.621,'wallIvory','Corridor')
    slab(-24.722,-19.926,5.613,11.705,.041,.269,'tpCarbon','Suspended ceiling')
    wainscot(q(-19.985,8.256,-pi/2),4.847,B+.091,2.929)
    for i in range(3):
        x=-20.576;v=6.692+i*.992
        cyl('Faceted stool',pt(x,v,B+.216),.359,.433,'tpIvoryStone' if i%2 else 'tpGold',6,.284)
    item('Bench',-20.366,8.709,B+.502,.611,2.759,.137,'tpGold')
    for i in (-1,1):item('Bench leg',-20.522,8.712+i*1.277,B+.231,.083,.061,.462,'tpGrille')
    for s in (-1,1):
        x=-22.293+s*.994
        for y in (7.243,9.912):
            item('Ceiling light',x,y,-.162,.203,1.311,.034,'opalGlow')
            light('Basement lobby',x,y,-.23,39,1.01,1.375)
    view(469,'Torrington Place • the main stairs',(-20.748,12.188,H+1.361),(-21.927,15.897,B+3.227),17)
def doorway(u,a,v=6.897):
    f=q(u,v,pi/2)
    for lo,hi in ((5.623,v-.659),(v+.648,17.661)):
        slab(u-.063,u+.062,lo,hi,B-.468,.67,'wallIvory','Auditorium wall')
    slab(u-.063,u+.062,v-.686,v+.698,B+2.237,.672,'wallIvory','Door head')
    # Asymmetric timber doors with vertical vision slits. Measured main leaf width .86 m.
    for s in (-1,1):
        f.l(s*.607,.068,B,B+2.242,.106,.106,'tpGold','Frame')
    f.b(0,.063,B+2.213,1.242,.127,.076,'tpGold','Frame')
    f.b(-.391,.002,B+1.087,.329,.082,2.164,'tpWheat','Narrow leaf')
    for s in (0,1):
        x=-.531+s*.06
        f.b(x,.073,B+1.142,.023,.044,.328,'steel','Handle')
    g=f.offset(.553,0,pi/2 if a else -pi/2)
    for x,w in ((-.124,.248),(-.607,.482)):g.b(x,0,B+1.096,w,.068,2.182,'tpWheat','Oak leaf')
    for z,h in ((.184,.365),(2.079,.198)):g.b(-.299,0,B+z,.171,.068,h,'tpWheat','Blocking')
    g.b(-.307,.007,B+1.173,.131,.021,1.623,'clearPane','Vision slit')
    g.b(-.779,.054,B+1.103,.016,.034,.381,'brushedMetal','Handle')
    if not a:
        f.b(.994,.081,B+1.601,.549,.03,.416,'tpGrille','Room plate')
        tone(f,'B17',.994,.101,B+1.653,.161,'inkwhite')
        tone(f,'Lecture theatre',.994,.101,B+1.528,.051,'inkwhite')
        f.b(.966,.083,B+2.236,.404,.027,.546,'tpCoral','Poster')
        tone(f,'UCL',.947,.102,B+2.22,.106,'inkwhite')
def floor(u):return B+min(0,max(-10,u+26.451))*.026
def theatre():
    group(Z+'09 / Lecture theatre B17 • 92 places')
    doorway(-24.693,False);doorway(-26.43,True)
    slab(-26.477,-24.599,5.608,5.784,B-.125,.661,'wallIvory','Vestibule return')
    slab(-26.496,-24.647,5.606,17.461,B-.172,B,'tpGranite','Vestibule')
    slab(-26.471,-24.697,5.597,17.51,.012,.488,'plasterWhite','Ceiling')
    item('Downlight',-25.786,6.871,-.043,.093,.629,.052,'opalGlow')
    light('Vestibule',-25.771,6.891,-.104,17,1.213,.765)
    # Continuous shallow fall under fixed seating.
    slab(-39.567,-36.453,5.62,17.65,B-.444,B-.26,'tpGranite','Speaker area')
    g=q(0,5.624)
    g.poly([(-36.459,B-.26),(-26.427,B),(-26.427,B-.158),(-36.459,B-.431)],-12.018,0,'tpGranite','Raked auditorium floor')
    slab(-39.546,-39.373,5.619,17.589,B-.403,.728,'wallIvory','Screen wall')
    # Directional woven floor tiles underfoot, including the continuous fall.
    rng=Random(224)
    for j in range(25):
        for i in range(22):
            x=-39.388+j*.51;v=5.743+i*.535
            if rng.random()>.63:continue
            y=x+.507;h=floor(x)+.007;k=floor(y)+.007
            mesh('Carpet tile',[pt(x,v,h),pt(y,v,k),pt(y,v+.534,k),pt(x,v+.534,h)],[(0,1,2,3)],rng.choice(('tpGranite','tpSmoke','tpGrit')))
    for v in (5.609,17.649):slab(-39.547,-24.695,v-.078,v+.093,B-.388,.677,'wallIvory','Wall')
    slab(-39.451,-26.322,5.596,17.708,.046,.563,'plasterWhite','Ceiling')
    c=11.629
    for side in (-1,1):
        g=q(-32.986,c+side*5.91,0 if side==1 else pi)
        wainscot(g,12.649,B-.284,3.326)
        g.b(0,.197,-.027,12.871,.527,.184,'wallIvory','Cove')
        g.b(0,.217,-.131,12.684,.089,.045,'opalFlax','Light band')
    wainscot(q(-26.514,12.411,-pi/2),9.506,B+.017,3.071)
    f=q(-39.307,c,pi/2)
    for s in (-1,1):wainscot(f.offset(s*4.464),2.813,B-.262,3.281)
    f.b(0,.039,-1.472,4.143,.167,2.317,'tpCarbon','Projection frame')
    f.b(0,.131,-1.479,3.992,.061,2.238,'tpIvory','Projection screen')
    for s in (-1,1):
        for j in range(3):f.b(s*(2.254+.069*j),.125,-1.519,.042,.105,3.058,'tpSilver','Sliding track')
        f.b(s*2.718,.167,-1.076,.188,.195,.967,'tpIvoryStone','Speaker')
        for i in range(14):f.b(s*2.718,.273,-.711-i*.054,.169,.028,.014,'tpSilver','Baffle')
    for z in (-2.722,-3.267):f.b(0,.177,z,4.733,.11,.059,'brushedMetal','Board rail')
    # A geometric slide from the local setting-out, made of editable solids.
    f.b(-1.641,.168,-1.201,.034,.017,.849,'tpAzure','Slide accent')
    tone(f,'UCL',-1.218,.179,-1.012,.193,'tpIndigo')
    tone(f,'The city in section',-.675,.179,-1.376,.162,'tpPetrol')
    tone(f,'BLOOMSBURY     /     LONDON',-.921,.179,-1.584,.067,'tpPetrol')
    for j,h in enumerate((.41,.51,.49,.38,.51,.57,.29,.21,.71,1.07,1.19,1.12,.23,.58,.77,.34,.23,.428,.561,.477)):
        f.b(-1.659+.172*j,.182,-2.404+h*.5,.161,.013,h,('tpAzure','tpGreen','tpGold','tpCedar','tpPetrol')[j%5],'Skyline')
    # The dark, wood-backed upholstered seat and permanent continuous writing rail.
    for k,m in enumerate(('tpTextile','tpIce','tpCoal','tpSky')):
        with kit('Fixed seat '+str(k)):
            f=Face(0,0)
            f.b(0,-.031,.49,.523,.433,.075,m,'Seat',.018)
            f.b(0,-.243,.744,.535,.075,.548,'tpBark','Oak seat back',.014)
            f.b(0,-.201,.758,.514,.024,.533,m,'Upholstery',.012)
            f.b(0,-.255,.992,.456,.018,.068,m,'Pad',.006)
            f.b(0,-.124,.234,.074,.135,.448,'ironInk','Steel support')
            f.b(0,-.123,.036,.212,.231,.055,'tpGrille','Anchor')
            for x in (-.086,.086):cyl('Fixing',(x,.157,.079),.011,.027,'brushedMetal',6)
    rng=Random(816)
    for j in range(8):
        x=-35.532+j*1.068;z=floor(x)
        n=8 if j==0 else 12
        for i in range(n):
            y=c+(i-(n-1)*.5)*.611
            k=rng.choices((0,1,2,3),(7,2,3,2))[0]
            pin('Fixed seat '+str(k),x,y,z-.011,-pi/2)
        w=n*.611
        item('Writing surface',x-.448,c,z+.751,.353,w+.049,.037,'tpIvory',.008)
        item('Modesty panel',x-.566,c,z+.501,.047,w,.472,'tpGrille')
        for s in (-1,1):
            y=c+s*w/2
            item('Desk end',x-.47,y,z+.384,.304,.063,.762,'tpBark',.004)
        for k in range(n//2):
            y=c+(k-(n//2-1)/2)*1.223
            cyl('Table grommet',pt(x-.518,y,z+.774),.042,.009,'brushedMetal',10)
            cyl('Inset',pt(x-.518,y,z+.781),.037,.006,'tpGrille',10)
            item('Floor standard',x-.478,y,z+.387,.093,.082,.779,'ironInk')
    # Lecturer's desk. Standing and seated viewpoints get complete detail.
    f=q(-37.908,14.169,pi/2)
    z=floor(-37.908)
    f.b(0,0,z+.447,1.566,.643,.796,'tpPearl','Lectern',.017)
    f.b(0,-.051,z+.862,1.771,.823,.062,'tpWheat','Lectern top',.012)
    f.b(0,.337,z+.493,1.432,.054,.512,'tpCarbon','Media panel',.006)
    tone(f,'UCL',.014,.377,z+.489,.231,'inkwhite')
    monitor(f.offset(.307,.085,pi),0,0,z+.896,.493)
    f.rod((-.561,.149,z+.885),(-.504,-.064,z+1.421),.013,'ironInk')
    f.rod((-.504,-.064,z+1.421),(-.51,-.135,z+1.421),.027,'tpCarbon')
    pin('Office chair',-38.704,13.942,z,pi/2)
    for i in range(5):
        x=-37.681+i*2.344
        item('Baffle',x,c,-.017,.203,11.776,.142,'plasterWhite')
        for s in (-1,1):
            y=c+2.703*s
            item('Linear lamp',x,y,-.114,.091,4.474,.043,'opalGlow')
            light('Study light',x,y,-.156,76,2.706,3.278,(1,.934,.831))
    item('Projector',-33.547,11.617,-.224,.437,.539,.192,'tpIvory')
    rod((-33.669,11.644,-.23),(-33.806,11.644,-.23),.056,'tpCarbon',10)
    for j in range(6):item('Vent',-33.49,11.382,-.146-.021*j,.191,.082,.01,'steel')
    view(470,'B17 • the double oak doors',(-21.685,7.319,B+1.553),(-24.965,7.088,B+1.23),25)
    view(471,'B17 • lecture theatre',(-26.927,11.743,B+1.802),(-39.177,11.741,B+1.257),22)
    view(472,'B17 • from the lectern',(-38.54,9.017,B+1.467),(-30.387,12.116,B+1.083),20)
    view(473,'B17 • front row',(-35.431,7.682,B+1.247),(-38.721,12.177,B+1.197),21)
def travel():
    from torrington_lobby import routes
    e=H+1.63;z=B+1.63
    turn=[(-20.628,10.139,e),(-20.763,10.904,e),(-20.788,11.688,e),(-20.791,15.516,e-1.986),(-20.989,16.083,e-1.986),(-21.538,16.279,e-1.986),(-22.156,16.197,e-1.986),(-22.541,15.963,e-1.986),(-22.649,15.475,e-1.986),(-22.649,11.711,z),(-22.648,9.613,z),(-22.652,8.023,z),(-22.977,7.374,z),(-23.562,7.097,z),(-24.677,7.044,z),(-25.552,7.061,z),(-26.546,7.062,z)]
    a=[(-27.705,7.109,z-.034),(-30.318,7.198,z-.1),(-33.868,7.193,z-.192),(-35.801,7.227,z-.241),(-36.628,7.483,z-.26),(-37.162,8.121,z-.26),(-37.267,9.771,z-.26),(-37.25,11.379,z-.26)]
    walk('Mullard House • street to lecture theatre B17',routes(True)+turn+a)
    b=[(-37.186,12.468,z-.26),(-37.072,14.328,z-.26),(-37.032,15.623,z-.26),(-36.728,16.024,z-.26),(-36.033,16.221,z-.25),(-32.163,16.284,z-.15),(-28.287,16.332,z-.05),(-27.541,16.21,z-.031),(-27.166,15.453,z-.019),(-27.17,12.619,z-.019),(-27.176,8.626,z-.019),(-27.141,7.513,z-.018),(-26.737,7.087,z-.007)]
    walk('Lecture theatre B17 • along both aisles',a+b)
def build():
    stairs();theatre();travel()
