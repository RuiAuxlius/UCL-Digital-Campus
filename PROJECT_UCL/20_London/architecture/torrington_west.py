"""Tottenham Court Road: office entrance, two showrooms, the 1961–62 corner and Brook House."""
from torrington_parts import *
def furnishing():
    with kit('Showroom set'):
        f=Face(0,0)
        for i in (-1,1):
            for j in (-1,1):f.rod((i*1.232,j*.316,.035),(i*1.203,j*.317,.258),.025,'tpBrass')
        f.b(0,0,.306,2.731,.908,.192,'tpFog','Sofa',.077)
        for s in (-1,1):
            f.b(.592*s,.068,.421,1.134,.747,.153,'tpIvory','Leather',.071)
            f.b(.584*s,-.348,.653,1.176,.251,.559,'tpIvory','Loose back',.084)
            f.b(1.261*s,0,.449,.222,.917,.413,'tpIvory','Arm',.078)
        box('Throw',(.942,.095,.715),(.384,.21,.412),'tpMartini',(.128,.292,-.245),.043)
        cyl('Side table',(1.784,.011,.53),.355,.034,'tpGold',18)
        f.rod((1.784,0,.025),(1.784,0,.539),.047,'tpBrass')
        cyl('Plinth',(1.784,.011,.033),.22,.041,'tpBrass',14)
        cyl('Glass',(1.784,.011,.652),.08,.227,'tpPetrol',12,.052)
        for i in range(5):
            x=cos(i*2.4);y=sin(i*2.4)
            f.rod((1.784,0,.746),(1.784+.216*x,.23*y,1.116+.057*i),.007,'tpForest',5)
            sphere('Stem',f.p(1.784+.216*x,.23*y,1.123+.057*i),(.083,.049,.03),'tpMartini',6,3)
        f.rod((-1.69,-.11,.039),(-1.69,-.11,1.409),.018,'tpBrass')
        cyl('Lamp shade',(-1.69,.11,1.431),.247,.324,'opalWarm',16,.18)
        cyl('Lamp base',(-1.69,.11,.034),.184,.032,'tpBrass',14)
    with kit('Lounger'):
        f=Face(0,0)
        f.b(0,0,.396,.876,.831,.167,'tpCedar','Seat',.071)
        f.b(0,-.356,.664,.899,.197,.583,'tpCedar','Back',.064)
        for i in (-1,1):
            f.b(i*.435,0,.597,.093,.833,.089,'tpBark','Oak arm',.028)
            for j in (-1,1):f.rod((i*.436,j*.346,.027),(i*.439,j*.316,.592),.031,'tpBark')
    with kit('Pendant'):
        f=Face(0,0)
        f.rod((0,0,.237),(0,0,1.877),.008,'tpCarbon',5)
        cyl('Ceiling rose',(0,0,1.864),.087,.057,'tpCarbon',10)
        cyl('Pendant',(0,0,.11),.229,.223,'tpBrass',15,.074)
        cyl('Glow',(0,0,-.007),.204,.022,'opalFlax',15)
def display(f,w,style='furn',frame='ironInk',depth=2.76,t=0,h=3.52):
    g=f.offset(0,t)
    g.b(0,-depth+.041,h*.5,w,.13,h,'tpBark' if style!='optical' else 'tpIvory','Rear wall')
    g.b(0,-depth*.5,.056,w,depth,.112,'oakBoardA' if style!='optical' else 'tpPearl','Showroom floor')
    g.b(0,-depth*.5,h-.051,w+.014,depth,.111,'tpIvoryStone','Showroom roof')
    for s in (-1,1):g.b(s*w*.498,-depth*.5,h*.5,.106,depth,h,frame,'Return')
    panes(g,0,0,h*.5,w-.074,h-.169,3 if w>4.7 else 2,'clearPane',frame,.052)
    g.b(0,.013,.166,w,.126,.237,frame,'Sill')
    for j in range(3):sinklamp(*g.p((j-1)*w*.273,-1.438,h-.116),.091)
    if style=='furn':
        if w>4.16:snap(g,'Showroom set',0,-1.677,.103)
        else:snap(g,'Lounger',.231,-1.689,.104)
        snap(g,'Pendant',-.264,-1.429,h-1.968)
        g.b(.923,-.347,.829,.575,.026,.331,'tpIvory','Price ticket')
        tone(g,'COLLECTION',.923,-.323,.84,.064,'tpCarbon')
        g.b(.923,-.351,.395,.026,.028,.587,'tpSilver','Stand')
    elif style=='optical':
        for j in range(6):
            z=.736+j*.313
            g.b(0,-1.365,z,w*.891,.332,.053,'tpIvoryStone','Shelf')
            for k in range(5):
                x=(k-2)*.827
                g.b(x,-1.369,z+.11,.283,.142,.166,'tpIndigo' if (j+k)%3 else 'tpWine','Display box')
        for k in range(3):g.b((k-1)*1.7,-1.489,2.986,1.36,.132,.233,'opalGlow','Sign light')
    else:
        for k in range(3):
            g.b(0,-depth+.213,.894+k*.507,w-.195,.243,.076,'tpGold','Shelf')
            for j in range(12):
                v=g.p((j-5.5)*.258,-depth+.234,1.042+k*.507)
                cyl('Bottle',v,.063,.244,('tpForest','tpWine','tpGold','copperDoll')[j%4],7,.034)
        snap(g,'Pendant',-.876,-1.376,h-1.978)
        snap(g,'Pendant',.966,-1.704,h-2.171)
    area('Display window',g.p(0,-.551,h-.236),51 if style!='bar' else 42,1.88,1.223,target=g.p(0,-1.818,.814),color=(1,.807,.621))
def tcr():
    group(Z+'10 / 183–190 Tottenham Court Road')
    f=Face(170.87,-268.557,atan2(-4.375,58.092));L=hypot(4.375,58.092)
    # The OSM way for 188 is inside the larger parcel. It marks its ground-floor entrance.
    pts=WAYS[40860364]['xy'];prism('TCR • upper parts',pts,4.312,11.682,'stockHearth')
    # The red-brown university elevations start after the lower public house.
    for h,H,w,m in ((11.664,21.173,12.341,'brickHall'),(21.169,21.411,12.503,'lead')):
        f.b(32.661,-6.185,(h+H)/2,51.218,w,H-h,m,'University upper parts')
    f.b(33.242,-7.368,22.819,49.94,9.727,2.899,'stockFitz','Set back')
    f.b(33.237,-7.273,24.353,50.122,9.859,.267,'lead','Coping')
    f.b(32.669,-8.017,2.18,51.162,8.745,4.366,'stockHearth','Ground floor • back')
    f.b(3.556,-13.107,2.129,7.179,20.909,4.301,'stockFitz','Public house service')
    plant(*f.p(46.441,-7.426,24.455),4.846,6.714,1.165)
    for j in range(8):
        u=7.081+(j+.5)*6.397
        for i in range(5):
            z=5.912+3.157*i
            panes(f,u,.049,z,5.874,1.821,5,('tpFilter','tpGlass','windowGrey','glowLibrary')[(j*3+i*2+i//3)%4])
            f.b(u,.123,z-.948,6.029,.234,.078,'tpSilver','Drip')
        f.b(u-3.17,.129,12.651,.466,.321,16.663,'stoneDoll','Pier')
        f.b(u-3.17,.318,12.649,.361,.071,16.688,'trim','Edge')
        panes(f,u,-2.446,22.869,5.49,1.696,5,'tpFilter')
    g=f.offset(L,-6.219,pi/2)
    for i in range(5):
        for k in (-1,1):panes(g,k*2.878,.141,5.914+3.157*i,5.216,1.819,4,'tpFilter')
    for j in range(3):g.b((j-1)*5.744,.152,12.719,.483,.421,16.815,'trim','Pier')
    g.b(5.964,.048,2.181,.472,.481,4.326,'trim','Corner')
    # TCR Lounge.
    for j in range(2):
        for k in range(3):
            x=1.414+k*2.129;z=6.039+j*3.551
            panes(f,x,.049,z,1.332,2.351,2,'windowGrey','sash')
            relief(f,x,.118,z,1.436,2.443,'trim')
            f.b(x,.159,z+1.259,1.66,.287,.137,'stoneDoll','Cornice')
    for z in (4.444,7.776,11.327,11.626):f.b(3.453,.194,z,7.212,.594,.186,'trim','String')
    for i in range(2):display(f.offset(1.773+3.529*i),3.557,'bar')
    f.b(3.524,.204,3.769,7.101,.617,1.162,'ironInk','Fascia')
    tone(f,'T   C   R',3.531,.527,3.791,.693,'tpGold')
    for i in (-1,1):
        x=3.536+i*2.551
        ring(f,x,.522,3.754,.319,.024,'tpGold',13)
        tone(f,'183',x,.551,3.762,.173,'tpGold')
    for i in range(18):
        x=.201+i*.388
        f.poly([(x-.192,3.172),(x+.191,3.172),(x+.191,2.909),(x-.192,2.909)],.612,.686,'ironInk' if i%2 else 'tpIvory','Valance')
    # 184–187 furniture and 189–190 optical showroom.
    for a,b,count,brand,kind,m in [(7.084,32.952,4,'CAMERICH','furn','ironInk'),(39.215,L,3,'OPTICAL CENTRE','optical','tpIndigo')]:
        d=(b-a)/count
        for i in range(count):
            x=a+(i+.5)*d
            display(f.offset(x),d,kind,'ironInk',3.579,-.154,3.612)
            f.b(x,.011,3.939,d+.021,.446,.824,m,'Retail sign')
            tone(f,brand,x,.252,3.917,.456 if kind=='furn' else .336,'inkwhite')
            for t in (a+i*d,b):
                f.b(t,-.006,2.165,.274,.382,4.337,'ironInk','Cast iron')
    f.b(57.934,-2.106,2.181,.464,4.13,4.391,'tpGrille','Corner return')
    # Face onto Torrington Place: repeat the window, stop before the mews.
    gg=f.offset(L,-2.996,pi/2)
    for j in range(2):
        u=5.88*j
        g=gg.offset(u)
        if j:
            g.b(0,.068,2.133,5.862,.269,4.379,'stoneStreak','Return')
            g.b(0,.19,1.438,2.844,.107,2.799,'tpGrille','Loading')
            for i in range(14):g.b(0,.251,.177+i*.185,2.795,.062,.035,'steel','Slat')
        else:panes(g,0,.115,1.928,5.629,3.236,3,'windowGrey','ironInk')
        g.b(0,.111,3.971,5.917,.249,.762,'tpIndigo','Fascia')
    tone(gg,'OPTICAL CENTRE',0,.262,3.966,.298,'inkwhite')
    f.b(36.064,.096,3.926,6.294,.443,.856,'tpUmber','188 canopy')
    f.b(33.538,.364,3.941,1.127,.213,.917,'tpCarbon','188')
    tone(f,'188',33.543,.483,3.941,.408,'inkwhite')
    tone(f,'Tottenham Court Road',36.411,.338,3.941,.256,'inkwhite')
    group(Z+'11 / No. 188 • University College London')
    g=f.offset(36.07)
    g.b(0,-3.806,.017,6.312,7.698,.06,'tpIvoryStone','Floor')
    g.b(0,-3.893,3.553,6.323,7.816,.186,'tpIvoryStone','Soffit')
    for s in (-1,1):
        g.b(s*3.066,-1.882,1.734,.148,3.893,3.455,'wallIvory','Reveal')
        panes(g,s*1.888,-.127,1.778,2.254,3.327,2,'clearPane','tpGrille')
        g.b(s*3.071,.028,1.748,.254,.178,3.531,'tpPearl','Jamb')
    glazed(g,1.515,2.549,.043,True,'ironInk')
    panes(g,0,-.028,3.033,1.552,.755,2,'clearPane','ironInk')
    g.b(0,-3.492,1.759,6.163,.262,3.454,'tpGrille','Lobby')
    for i in range(54):
        g.b(-2.991+i*.113,-3.313,1.767,.076,.124,3.418,'tpCedar','Upright')
    g.b(.84,-3.221,1.884,2.898,.094,1.011,'tpCarbon','Address')
    tone(g,'UCL',1.713,-3.146,1.984,.411,'inkwhite')
    tone(g,'188   TOTTENHAM COURT ROAD',.874,-3.149,1.561,.117,'inkwhite')
    g.b(-1.806,-3.131,1.197,1.638,.17,2.317,'tpSilver','Door')
    for s in (-1,1):g.b(-1.806+.334*s,-3.008,1.129,.659,.083,2.089,'tpPearl','Lift')
    g.b(.939,-2.581,.596,2.717,.671,1.143,'tpBark','Desk',.016)
    g.b(.939,-2.559,1.187,2.867,.811,.083,'tpStone','Counter',.009)
    monitor(g.offset(1.302,-2.617,pi),0,0,1.248,.568)
    for i in (-1,0,1):
        sinklamp(*g.p(i*1.958,-1.674,3.446))
        area('188 • threshold',g.p(i*1.876,-1.658,3.338),38,.959,1.028)
    g.b(-2.718,-1.467,.352,.444,1.664,.625,'tpCedar','Planter')
    for i in range(16):
        a=2.39*i;l=-2.149+i*.097
        g.rod((-2.719,l,.676),(-2.731+.18*cos(a),l+.111*sin(a),.989+.257*sin(a*1.334)),.012,'tpForest')
        sphere('Foliage',g.p(-2.73+.18*cos(a),l+.111*sin(a),.991+.262*sin(a*1.334)),(.122,.124,.217),'tpMartini' if i%3 else 'tpForest',6,4)
    camera(474,'Tottenham Court Road • upper university offices',f.p(14.464,13.641,1.821),f.p(38.926,-.019,8.893),23)
    camera(479,'188 Tottenham Court Road • entrance',g.p(-.357,.246,1.591),g.p(.01,-2.961,1.391),18)
    route('Tottenham Court Road • No. 188', [f.p(u,t,z) for u,t,z in ((54.887,2.192,1.64),(51.32,2.471,1.64),(44.47,2.539,1.64),(39.71,2.615,1.64),(37.519,2.541,1.64),(36.522,2.037,1.641),(36.116,1.299,1.647),(36.07,.165,1.667),(36.076,-1.396,1.674))])
def heals():
    group(Z+'12 / Heal’s • northern extension')
    L=hypot(29.388,2.329);f=Face(245.464,-274.486,atan2(-2.329,29.388))
    prism('Heal’s • structural frame',WAYS[40770457]['xy'],4.307,18.462,'stoneDoll')
    f.b(16.579,-8.216,2.177,25.893,7.957,4.374,'tpIvoryStone','Rear display')
    f.b(15.422,-8.859,20.077,27.117,7.511,3.269,'stoneStreak','Recessed attic')
    f.b(15.369,-8.736,21.788,27.241,7.721,.191,'lead','Attic cap')
    # Alternating narrow and broad lights in seven bays. 1960s extension.
    rhythm=(.811,1.189,.811,1.189,.811,1.189,.811);d=L/sum(rhythm)
    widths=[w*d for w in rhythm]
    def ceramic(g,W,k):
        g.b(0,.117,8.711,W,.117,1.263,'tpPetrol','Ceramic frieze')
        relief(g,0,.196,8.711,W,1.269,'gEnamel',.049,.081)
        if k%2==0:
            # A raised ceramic H, integral to the spandrel.
            for x in (-.472,.472):g.b(x,.216,8.71,.163,.086,.98,'gEnamel','Tile letter')
            g.b(0,.228,8.726,.941,.067,.152,'gEnamel','Tile letter')
        else:
            for x in (-1,1):
                g.poly([(x-.335,8.279),(x+.335,8.279),(x+.499,8.597),(x+.449,8.795),(x+.198,8.941),(x+.245,9.113),(x-.245,9.113),(x-.198,8.941),(x-.449,8.795),(x-.499,8.597)],.161,.237,'gEnamel','Ceramic urn')
                g.b(x,.248,8.738,.847,.038,.124,'gDelft','Banded glaze')
            ring(g,0,.214,8.717,.292,.031,'gEnamel',12)
    x=0
    for k,w in enumerate(widths):
        g=f.offset(x+w/2);x+=w
        g.b(-w/2,.104,11.189,.518,.526,13.779,'trim','Portland stone pier')
        for v in (6.713,10.794,14.583):panes(g,0,.066,v,w-.481,2.974 if v<11 else 2.438,2 if k%2==0 else 4,'tpFilter','tpGrille')
        ceramic(g,w-.564,k)
        g.b(0,.143,4.725,w,.361,.832,'trim','Entablature')
        g.b(0,.131,16.366,w,.36,.361,'trim','Band')
        g.b(0,.254,17.886,w,.457,.129,'trim','Cap')
        g.b(-w/2,.114,2.133,.542,.61,4.345,'trim','Column')
        if k<6:display(g,w-.18,'furn','tpGrille',3.115,-.876,4.334)
        else:
            panes(g,0,-1.619,2.076,w-.216,4.046,3,'windowGrey','tpGrille')
            glazed(g.offset(0,-1.433),2.103,2.931,.021,False,'tpGrille')
            g.b(0,.077,3.716,w+.486,2.266,.368,'tpGrille','Entrance hood')
            tone(g,'HEAL’S',0,1.237,3.719,.263,'inkwhite')
        g.b(0,-.893,18.437,w,1.703,.128,'lead','Roof frame')
        if k in (1,3,5):
            g.rod((0,.033,4.936),(0,2.063,6.817),.037,'tpGrille')
            h=g.offset(0,1.818,pi/2)
            h.poly([(-.254,5.809),(.913,4.82),(.916,5.873),(-.254,6.811)],-.021,.021,'tpIndigo','Banner')
            for s in (-1,1):tone(h.offset(0,0,pi if s<0 else 0),'H',.295*s,.036,5.798,.48,'gEnamel')
    # The projecting open frame is expressed at roof level, without a continuous infill.
    for j in range(23):f.b(j*L/22,.569,18.532,.149,2.298,.147,'tpGrille','Cleaning cradle frame')
    f.b(L/2,1.703,18.537,L+.112,.172,.216,'tpGrille','Frame')
    for j in range(7):panes(f,3.417+j*3.946,-4.979,20.168,3.477,1.94,3,'tpGlass')
    g=Face(246.007,-263.582,atan2(-10.904,-.543))
    for i in range(3):
        a=g.offset(1.842+i*3.605)
        for z in (6.713,10.794,14.583):panes(a,0,.187,z,2.876,2.626,2,'tpFilter','tpGrille')
        a.b(1.798,.205,11.459,.603,.437,14.109,'trim','Portland pier')
        if i<2:display(a,3.563,'furn','tpGrille',2.533,-.571,4.278)
        else:
            panes(a,0,-.598,2.189,3.172,4.127,2,'windowGrey','ironInk')
        a.b(-1.735,.086,2.178,.518,.524,4.344,'trim','Pier')
    tone(f,'HEAL’S',4.129,.407,4.724,.536,'tpCarbon')
    camera(475,'The Heal’s corner',f.p(-4.835,14.477,1.887),f.p(8.283,-.44,7.821),19)
def brook():
    group(Z+'13 / Brook House • 2–16')
    pts=WAYS[40770463]['xy'];prism('Brook House',pts,3.987,18.417,'stoneDoll')
    f,L=line(pts[0],(246.007,-263.582))
    f=f.offset(-L/2)
    f.b(L/2,-8.436,2.009,L,10.853,4.051,'stoneStreak','Rear')
    f.b(L/2,-8.157,21.259,L-.671,11.947,5.745,'tpPearl','Hotel addition')
    f.b(L/2,-8.079,24.242,L-.626,12.134,.235,'lead','Cap')
    for j in range(15):
        x=(j+.5)*L/15
        for z in (19.949,22.796):panes(f,x,-2.147,z,2.206,1.811,2,'tpFilter','tpSilver')
        for z in (5.844,9.426,12.999,16.498):panes(f,x,.084,z,2.261,2.718,2,'tpHaze','tpPearl')
        f.b(x-L/30,.227,11.209,.425,.645,14.384,'trim','Pier')
        f.b(x,.336,4.108,L/15,.53,.249,'trim','Fascia')
        for k in range(4):
            u=x-.898+.605*k
            f.b(u,.236,11.316,.084,.304,13.943,'tpPearl','Vertical fins')
        for k in range(12):f.b(x,.233,4.622+k*1.129,L/15-.472,.157,.057,'tpSilver','Transverse louvre')
    for j in range(7):
        w=L/7;x=(j+.5)*w
        g=f.offset(x)
        if j==5:
            panes(g,0,-1.154,1.958,w,3.794,4,'windowGrey','tpGrille')
            glazed(g.offset(0,-.99),2.268,2.677,.028,False,'tpGrille')
            g.b(0,.231,3.573,w,1.237,.758,'tpPurple','Canopy')
            tone(g,'hub     by Premier Inn',0,.873,3.547,.354,'inkwhite')
            h=g.offset(-2.213,.955,pi/2)
            h.b(0,0,3.091,1.118,.161,1.063,'tpPurple','Blade sign')
            for a in (0,pi):tone(h.offset(0,0,a),'hub',0,.092,3.067,.371,'inkwhite')
        elif j<2:display(g,w,'furn','tpPearl',2.707,-.206,3.922)
        else:display(g,w,'bar','tpPearl',2.716,-.199,3.923)
        g.b(-w/2,.109,1.981,.314,.378,3.962,'trim','Pier')
    for t in (9.51,33.11):plant(*f.p(t,-8.83,24.332),4.329,6.128,1.715)
    camera(476,'Torrington Place • Brook House',f.p(9.146,12.117,1.624),f.p(28.671,-.268,6.774),21)
def build():
    furnishing();tcr();heals();brook()
