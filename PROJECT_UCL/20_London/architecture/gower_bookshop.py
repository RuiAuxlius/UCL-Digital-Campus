"""Doll's 1907-08 shops. OSM 90261098 in site metres, two traversable ground floor entries.
Front follows the skew surveyed shop line rather than the camera axis.
"""
from gower_shared import *
from campus_api import camera,route,area
P=WAYS[90261098]['xy']
MAIN,MW=line(P[-2],P[-3])
GOWER,GW=line((257.36,-67.32),(273.82,-67.46))
MALET,LW=line((274.4,-14.47),(258.18,-14.035))
ENTIRE=[(MAIN,MW,8),(GOWER,GW,3),(MALET,LW,3)]
GLASS=['darkglass','glass','windowGrey','windowAmber','glowLibrary','glowCurtain']
R=Random(1908)

def high_details():
    """Libraries for pierced light mouldings, floral carving, water spouts and roof ornament."""
    with prototype('Gower • ivy'):
        f=Face(0,0)
        boss(f,0,.049,0,.059,.066,'stoneStreak',8)
        for i in range(5):
            a=i*tau/5
            f.poly([(cos(a)*.029,sin(a)*.029),(cos(a-.34)*.095,sin(a-.34)*.095),(cos(a)*.146,sin(a)*.146),(cos(a+.34)*.095,sin(a+.34)*.095)],.012,.058,'stoneDoll','Acanthus')
        boss(f,0,.076,0,.029,.038,'stoneLime',6)
    with prototype('Gower • medallion'):
        f=Face(0,0)
        f.b(0,.019,0,.895,.071,.79,'stoneDamp','Spandrel')
        for s in [-1,1]:
            for j in range(3):
                x=s*(.085+.123*j);z=-.077+j*.132
                f.rod((x,.106,z),(x+s*.074,.096,z+.142),.029,'stoneDoll',5)
                repeat(f,'ivy',x,.076,z,.77)
                repeat(f,'ivy',x,.078,-z-.08,.71)
        f.poly([(-.171,.183),(.171,.183),(.152,-.126),(0,-.263),(-.152,-.126)],.11,.155,'stoneStreak','Escutcheon')
        f.b(0,.158,.022,.232,.038,.048,'stoneLime','Heraldic bar')
        f.b(0,.16,.025,.051,.046,.292,'stoneLime','Heraldic pale')
        for s in (-1,1):
            f.b(0,.078,s*.39,.92,.169,.056,'stoneDoll','Spandrel frame')
            f.b(s*.435,.078,0,.045,.169,.748,'stoneDoll','Spandrel frame')
    with prototype('Gower • beast'):
        f=Face(0,0)
        for s in (-1,1):
            f.rod((s*.055,.263,.012),(s*.135,.184,.225),.053,'stoneDoll',5,.007)
            f.rod((s*.056,.108,-.02),(s*.266,.113,.158),.055,'stoneStreak',4,.023)
            f.rod((s*.266,.113,.158),(s*.138,.064,-.203),.047,'stoneDoll',4)
            boss(f,s*.058,.429,.044,.031,.04,'stoneDamp',5)
        sphere('Gargoyle',f.p(0,.212,-.055),(.14,.239,.136),'stoneStreak',8,5)
        sphere('Beaked spout',f.p(0,.388,-.034),(.102,.155,.087),'stoneDoll',7,5)
        f.rod((0,.285,-.11),(0,.069,-.38),.084,'stoneDoll',6,.132)
    with prototype('Gower • finial'):
        f=Face(0,0)
        for z,r,h,b in ((.056,.305,.112,.252),(.373,.223,.591,.197),(.688,.258,.093,.25),(.839,.219,.216,.074),(.971,.079,.052,.097),(1.062,.073,.15,.003)):
            cyl('Gothic finial',(0,0,z),r,h,'stoneDoll',8,b)
        for i in range(4):
            a=i*pi/2;g=Face(.224*sin(a),-.224*cos(a),a)
            g.b(0,0,.348,.149,.065,.442,'stoneDamp','Niche')
            arch(g,0,.052,.493,.069,.113,.029,.061,'stoneLime',6)
            g.rod((-.09,.023,.119),(-.09,.023,.615),.023,'stoneDoll',5)
    with prototype('Gower • cornice lace'):
        f=Face(0,0)
        arch(f,0,.11,.116,.205,.177,.034,.088,'stoneDoll',7)
        f.rod((-.217,.088,0),(-.217,.088,.307),.039,'stoneDoll',5)
        f.b(-.217,.099,.051,.153,.108,.05,'stoneStreak','Carved corbel')
        repeat(f,'ivy',0,.094,.247,.611)
    with prototype('Gower • gothic light'):
        f=Face(0,0)
        for s in (-1,1):
            f.b(s*.412,0,1.024,.079,.156,2.04,'stoneDoll','Reveal')
            f.b(s*.362,-.042,.804,.037,.084,1.524,'oakEspresso','Casement')
            f.rod((s*.467,.069,.02),(s*.467,.069,2.133),.034,'stoneStreak',7)
            for z in (.127,.881,1.676,2.008):f.b(s*.467,.066,z,.113,.116,.086,'stoneDoll','Column band')
        f.b(0,.046,.039,.925,.195,.075,'stoneLime','Weathered cill')
        f.b(0,.027,1.553,.823,.172,.083,'stoneDoll','Transom')
        f.b(0,-.023,1.49,.765,.067,.042,'oakEspresso','Transom')
        f.b(0,-.096,2.064,.927,.134,.209,'stoneDamp','Arched lintel')
        arch(f,0,.051,1.63,.374,.344,.073,.186,'stoneDoll',11)
        arch(f,0,.081,1.633,.446,.427,.036,.111,'stoneStreak',11)
        for s in (-1,1):repeat(f,'ivy',s*.32,.055,1.922,.49)
    with prototype('Gower • pair of allegories'):
        f=Face(0,0)
        for s in (-1,1):
            f.rod((s*.275,.068,.042),(s*.375,.165,.652),.212,'stoneStreak',8,.118)
            sphere('Carved head',f.p(s*.35,.16,.742),(.141,.143,.156),'stoneDoll',8,5)
            f.rod((s*.307,.134,.433),(s*.767,.142,.223),.082,'stoneDoll',6,.051)
            for j in range(4):
                x=.531+j*.164
                f.rod((s*x,.113,.045),(s*(x-.23),.081,.491-.078*j),.086,'stoneDoll',6,.063)
            for j in range(3):repeat(f,'ivy',s*(.4+.29*j),.164,.107,.938)
        f.poly([(-.141,.012),(0,.562),(.141,.012)],.068,.209,'stoneDoll','Central leaf')
def high_light(f,z,w=1,h=1,forced=None):
    repeat(f,'gothic light',z=z,scale=(w,1,h))
    m=forced or R.choices(GLASS,[34,20,21,9,9,7])[0]
    f.b(0,-.112,z+.802*h,.839*w,.051,1.605*h,m,'Inset glazing')
    roundtop(f,0,-.056,z+1.592*h,.363*w,.414*h,.037,m)
    if R.random()<.23:
        s=R.choice([-1,1])
        for j in range(4):
            x=s*(.231+j*.031)
            f.b(x*w,-.067,z+.803*h,.034*w,.019,1.43*h,'stoneStreak' if j%2 else 'stoneDoll','Curtain fold')
    if R.random()<.28:
        f.b(0,-.067,z+1.436*h,.709*w,.018,.171*h,R.choice(['gIvory','gEnamel','gDusk']),'Roller blind')
def upper(f,w,canted=False,corner=False,oriel=False):
    # Two arched tiers between the repaired shopfront entablature and attic eaves.
    # The structural back is recessed to leave room for the glazing.
    f.b(0,-.395,8.173,w,.368,7.166,'brickDoll','Backing')
    for z,h in ((4.604,.132),(7.353,1.011),(10.426,1.081),(11.309,.634)):
        f.b(0,-.111,z,w,.221,h,'brickDoll','Apron')
    for z in (4.636,6.859,7.87,10.052,10.782,11.497,11.701):
        f.b(0,.047,z,w+.008,.176,.106 if z<11.4 else .144,'stoneDoll','String')
        f.b(0,.054,z-.079,w,.153,.044,'stoneStreak','Undercut')
    f.b(0,.046,11.102,w,.117,.454,'stoneDamp','Cusped fascia')
    n=round(w/.434)
    for k in range(n):repeat(f,'cornice lace',(k+.5-n/2)*w/n,.104,10.889,(w/n/.434,1,1))
    # Distinct light rhythms for the end bays and triple centre bays on the returns.
    if canted:lights=[-w*.301,w*.301]
    elif oriel:lights=[-w*.285,w*.285]
    elif corner:lights=[0]
    else:lights=[-1.029,0,1.029]
    last=-w/2
    for u in lights+[w/2+.47]:
        width=u-.47-last
        if width>.013:
            for z in (4.673,7.895):f.b(last+width/2,-.102,z+1.091,width+.012,.204,2.182,'brickDoll','Window pier')
            for z in (5.817,9.047):f.b(last+width/2,.006,z,width,.048,.126,'stoneDoll','Stone band')
        last=u+.47
    for u in lights:
        g=f.offset(u)
        for z in (4.678,7.903):high_light(g,z)
        for s in (-1,1):g.rod((s*.502,.066,4.67),(s*.502,.066,10.782),.033,'stoneDoll',6)
    for s in (-1,1):
        for u in ([w*.5-.182] if not corner else [w*.5-.182,w*.263]):
            f.rod((s*u,.075,4.67),(s*u,.075,10.837),.051,'stoneDoll',6)
            for z in (5.16,6.262,7.356,8.405,9.639,10.351):
                f.b(s*u,.036,z,.167,.131,.242,'stoneDoll','Quoin')
    if canted:
        poly=[f.p(x,t,0)[:2] for x,t in ((-1.24,-.035),(-.551,.701),(.551,.701),(1.24,-.035))]
        prism('Canted bay',poly,4.109,10.749,'stoneDamp')
        for i,(a,b) in enumerate(zip(poly,poly[1:])):
            g,d=line(a,b)
            for z in (4.684,7.901):high_light(g.offset(0,.141),z,d/1.04)
            for z in (4.606,6.924,7.813,10.102,10.776):
                g.b(0,.104,z,d+.082,.249,.109,'stoneDoll','Oriel course')
            repeat(g,'medallion',0,.058,7.364,(d/1.015,1,1))
            repeat(g,'medallion',0,.026,10.423,(d/.981,.9,.698))
            g.rod((-d/2,.153,4.635),(-d/2,.153,10.695),.061,'stoneDoll',7)
            for z in (4.769,5.397,6.034,6.519,8.191,9.,9.553):
                repeat(g,'ivy',-d*.434,.195,z,.646)
            repeat(g,'beast',-d*.441,.191,10.583,.824)
            if i==1:
                g.b(0,.216,7.224,.584,.077,.165,'stoneLime','Carved ribbon')
                text(g,'S A R A',0,.259,7.228,.096,'stoneDamp')
def gable(f,w,corner=False,carved=True):
    # Twin coved springings, one steeper stone tympanum and a lead-backed crest.
    a=min(w*.485,2.983);b=min(1.81,a*.73)
    eave=11.707;peak=16.985
    pts=[(-w/2,eave-.12),(-w/2,eave+.298),(-a*.937,eave+.361),(-a*.816,eave+.759),(0,peak),(a*.816,eave+.759),(a*.937,eave+.361),(w/2,eave+.298),(w/2,eave-.12)]
    f.poly(pts,-.373,-.109,'brickDoll','Flemish attic')
    f.poly([(-b,13.857),(0,peak-.028),(b,13.857)],-.105,.068,'stoneDoll','Tympanum')
    for s in (-1,1):
        p=[(s*w*.5,.013,eave+.295),(s*a*.937,.013,eave+.369),(s*a*.816,.013,eave+.764),(0,.013,peak)]
        for p1,p2 in zip(p,p[1:]):
            f.rod(p1,p2,.128,'stoneDoll',7)
            f.rod((p1[0]*.97,.097,p1[2]-.099),(p2[0]*.97,.097,p2[2]-.099),.046,'stoneStreak',6)
        f.rod((s*b*.906,.107,13.966),(0,.107,peak-.041),.038,'stoneStreak',6)
        for i in range(6):
            y=14.196+i*.409
            f.b(s*.32,.079,y,.61,.031,.025,'stoneStreak','Ashlar joint')
    # Cross roofs and ridges are solids extending under the spine roof.
    path=[(-w/2,11.681),(0,peak-.104),(w/2,11.681)]
    f.poly(path,-7.85,-.343,'slate','Cross roof')
    f.rod((0,-7.854,peak-.1),(0,-.223,peak-.1),.088,'lead',8)
    for s in (-1,1):
        for i in range(1,20):
            t=i/20
            f.rod((s*w*.5*t,-7.812,peak-.087-t*5.201),(s*w*.5*t,-.382,peak-.087-t*5.201),.022,'lead',4)
    for x in (-1.027,0,1.027):high_light(f.offset(x,.069),11.809,1.041,.938)
    for z,w1,h in ((13.875,3.24,.147),(14.016,3.36,.113),(14.144,3.525,.116)):
        f.b(0,.074,z,w1,.353,h,'stoneDoll' if z!=14.016 else 'stoneStreak','Pediment')
    if carved:repeat(f,'pair of allegories',0,.165,14.171,1.134)
    f.rod((0,.126,14.181),(0,.126,peak),.072,'stoneStreak',6)
    repeat(f,'finial',0,0,peak-.064,(1.14,1.14,1.187))
def tower(x,y,angle,minor=False):
    """Octagonal lantern above the curved shop cornice, then a copper flèche."""
    f=Face(x,y,angle)
    if minor:r=1.225;bot=5.861
    else:r=1.488;bot=4.46
    if not minor:
        cyl('Round stone pier',(x,y,2.201),1.176,4.429,'stoneLime',32)
        for i in range(8):
            cyl('Stone joint',(x,y,.123+i*.485),1.182,.011,'stoneStreak',32)
        for z,rad,h,b,m in [(3.681,1.186,.276,r-.113,'stoneDoll'),(3.852,r-.043,.121,r+.031,'stoneDoll'),(3.952,r+.068,.058,r+.07,'stoneDamp'),(4.282,r,.613,r,'stoneDoll'),(4.649,r+.123,.12,r+.124,'stoneDoll')]:
            cyl('Bowfront',(x,y,z),rad,h,m,32,b)
    else:
        cyl('Oriel bracket',(x,y,5.614),.329,1.274,'stoneDoll',10,1.328)
        cyl('Oriel support',(x,y,5.061),.415,.135,'stoneStreak',10)
    def octagon(z,h,ap,m):
        pts=[f.p(ap*sin((k+.5)*pi/4)/cos(pi/8),ap*cos((k+.5)*pi/4)/cos(pi/8),0)[:2] for k in range(8)]
        prism('Faceted lantern',pts,z-h/2,z+h/2,m)
    octagon((bot+14.306)/2,14.306-bot,r-.176,'stoneDamp')
    for z in (6.911,7.904,10.138,11.576,13.981,14.109):
        octagon(z,.141,r+.091,'stoneDoll')
        octagon(z-.098,.071,r+.019,'stoneStreak')
    for i in range(8):
        g=f.offset(0,0,i*pi/4).offset(0,r);d=2*r*tan(pi/8)
        if not minor:high_light(g,4.677,d/1.022,.998)
        else:high_light(g,5.966,d/1.028,.841)
        for z in (7.953,11.741):high_light(g,z,d/1.036,1.009)
        for z,h in [(7.385,1.035),(10.847,1.576)]:
            repeat(g,'medallion',0,-.055,z,(d/.933,1,h))
        g.rod((-d/2,.041,6.926),(-d/2,.041,14.048),.068,'stoneDoll',7)
        for j in range(9):repeat(g,'ivy',-d/2,.086,7.819+.709*j,.633)
        if i%2==0:repeat(g,'beast',d*.473,.144,10.186,.967)
        if not minor:
            arch(g,0,-.107,14.242,d/2-.041,.437,.097,.135,'stoneDoll',8)
            repeat(g,'finial',d*.49,-.145,14.24,.708)
    octagon(14.256,.22,r+.264,'lead')
    if minor:
        octagon(14.521,.481,r-.063,'stoneStreak')
        for i in range(8):
            a=pi*i/4;repeat(f,'finial',(r-.116)*sin(a),(r-.116)*cos(a),14.691,.878)
        cyl('Oriel cap',(x,y,14.969),r,.615,'slate',8,.084)
        return
    cyl('Patinated roof',(x,y,16.577),1.365,4.61,'copperDoll',8,.069)
    for j in range(8):
        a=tau*j/8
        beam('Copper seam',(x+1.37*cos(a),y+1.37*sin(a),14.266),(x+.07*cos(a),y+.07*sin(a),18.934),.021,'patina',5)
        for i in range(1,5):
            z=14.269+.921*i;rad=1.37-.259*i
            beam('Batton',(x+rad*cos(a),y+rad*sin(a),z),(x+rad*cos(a+pi/4),y+rad*sin(a+pi/4),z),.019,'patina',5)
    for z,r1,r2,h in ((18.945,.148,.108,.157),(19.154,.073,.05,.252),(20.099,.039,.012,1.837)):
        cyl('Weathervane',(x,y,z),r1,h,'patina',9,r2)
    for angle2 in (0,pi/2):
        g=f.offset(0,0,angle2)
        g.rod((-.628,0,19.851),(.629,0,19.851),.026,'patina')
        for s in (-1,1):
            ring(g,s*.361,0,19.962,.106,.022,'patina')
            ring(g,s*.27,0,19.692,.156,.022,'patina')
            g.poly([(s*.54,19.941),(s*.68,19.851),(s*.54,19.759)],-.02,.02,'patina','Finial leaf')
def ashlar(f,w,z0,z1,t=0,depth=.358):
    # Open-joint Portland shop pilasters, with occasional replacement blocks.
    f.b(0,t-depth/2-.024,(z0+z1)/2,w+.014,depth,z1-z0,'stoneStreak','Joint bed')
    n=max(round((z1-z0)/.476),1)
    for k in range(n):
        h=(z1-z0)/n;z=z0+h*(k+.5)
        m=R.choice(['stoneLime','stoneLime','trim','stoneDoll']) if z>.61 else 'stoneDoll'
        f.b(0,t-.069,z,w-.005,.139,h-.008,m,'Ashlar block',.004)
def entablature(f,w):
    for z,h,d,t,m in [(3.667,.225,.631,-.191,'stoneLime'),(3.801,.094,.516,-.026,'stoneDoll'),(3.925,.111,.612,.02,'trim'),(4.018,.093,.677,.03,'stoneDoll'),(4.293,.551,.632,-.071,'stoneDoll'),(4.584,.095,.577,.023,'stoneStreak')]:
        f.b(0,t,z,w+.089,d,h,m,'Post-war entablature')
    n=round(w/.183)
    for k in range(n):f.b((k+.5-n/2)*w/n,.249,3.854,.122,.124,.109,'stoneDoll','Dentil')
    for k in range(1,round(w/.947)):
        x=-w/2+k*w/round(w/.947)
        f.b(x,.246,4.298,.008,.012,.464,'stoneStreak','Open joint')
def shop_window(f,w,cafe=False,display=True):
    oak='oakCoffee'
    ashlar(f,w,.015,.526)
    f.b(0,-.144,1.775,w,.019,2.413,'clearPane','Plate glazing')
    f.b(0,-.158,3.264,w,.02,.526,'clearPane','Transom glazing')
    for z,h in ((.532,.073),(.592,.057),(2.924,.095),(3.022,.071),(3.516,.093)):
        f.b(0,-.119,z,w,.164,h,oak,'French polish',.005)
        f.b(0,-.043,z-.058,w,.031,.031,'bronze','Weather strip')
    f.b(0,.019,.497,w+.074,.309,.078,'stoneDoll','Shop sill',.004)
    n=2 if w<3.7 else 3
    for i in range(n+1):
        u=(i/n-.5)*w
        f.b(u,-.127,3.246,.064,.167,.513,oak,'Transom')
        f.b(u,-.065,3.245,.026,.071,.508,'bronze','Fillet')
        if i in (0,n) or (w>4.45 and i==2):
            f.b(u,-.127,1.767,.085,.175,2.396,oak,'Mullion',.006)
            f.b(u,-.061,1.775,.026,.064,2.365,'bronze','Fillet')
    if cafe:
        f.b(0,-.334,.981,w,.394,.092,'oakMid','Counter seat',.008)
        for x in (-w*.221,w*.221):
            text(f,'DILLONS',x,-.187,1.749,.174,'inkwhite')
            text(f,'C O F F E E',x,-.187,1.584,.076,'inkwhite')
    elif display:
        f.b(0,-.514,.611,w,.706,.162,'oakCoffee','Display deck')
        f.b(0,-.524,.713,w-.064,.694,.044,'oakMid','Deck top')
        f.b(0,-.793,1.047,w-.011,.109,.807,'oakCoffee','Display back')
        for x in (-.33,.0,.33):
            cyl('Spot housing',f.p(x*w,-.527,2.89),.065,.154,'iron',10)
            cyl('Spot lens',f.p(x*w,-.527,2.808),.057,.015,'opalWarm',10)
        f.b(0,-.527,3.004,w-.075,.048,.045,'iron','Track')
def portal(f,w,span,deep=True):
    # An open door pair hinged inwards. Both passages keep a real clear opening.
    t=-.908 if deep else -.435
    for s in (-1,1):
        g=f.offset(s*(w+span)*.25,t+.072)
        g.b(0,0,1.444,(w-span)/2,.032,2.856,'clearPane','Side light')
        for z,h in ((.116,.162),(2.261,.083),(2.909,.095)):g.b(0,.02,z,(w-span)/2,.155,h,'oakCoffee','Door casing')
        for x in (-1,1):
            g.b(x*(w-span)/4,.001,1.491,.104,.16,2.938,'oakEspresso','Jamb')
        f.b(s*(w*.5-.105),t/2,1.766,.189,-t,3.522,'stoneLime','Door reveal')
        g=f.offset(s*(span/2+.042),t,-s*pi/2)
        # A pair of frame lights folded back into the recess.
        width=min(span*.406,1.1)
        g=g.offset(-s*width*.5)
        g.b(0,0,1.16,width,.029,2.175,'clearPane','Open glass door')
        for a in (-1,1):g.b(a*width*.5,0,1.147,.078,.083,2.197,'oakCoffee','Door stile',.006)
        for z,h in ((.119,.141),(2.174,.097)):g.b(0,0,z,width,.086,h,'oakCoffee','Rail')
        for n in (-1,1):
            g.rod((-s*(width*.5-.12),n*.083,.657),(-s*(width*.5-.12),n*.083,1.476),.018,'brass',9)
            for z in (.752,1.353):g.rod((-s*(width*.5-.12),0,z),(-s*(width*.5-.12),n*.088,z),.02,'brass')
    f.b(0,t+.073,2.269,span,.174,.127,'oakEspresso','Door lintel')
    f.b(0,t+.081,2.586,span,.042,.55,'clearPane','Borrowed light')
    f.b(0,t+.069,2.924,w,.176,.122,'oakCoffee','Head')
    f.b(0,t+.078,3.237,w,.044,.514,'clearPane','Top light')
    for u in (-.289,0,.289):f.b(u*w,t+.062,3.266,.059,.118,.585,'oakCoffee','Top rail')
    f.b(0,t*.5-.307,3.563,w,-t+1,.115,'stoneLime','Head reveal')
    f.b(0,t-.255,.039,span+.15,2.026,.022,'gCoir','Walk-off mat')
    for k in range(14):f.b(0,t+.595-.133*k,.051,span+.06,.011,.003,'bronze','Mat rail')
    if not deep:
        f.b(0,.016,3.257,3.914,.126,.548,'gFascia','Fascia')
        sign_letters(f,0,.081,3.135,.244)
        return
    f.b(0,t+.169,2.619,4.321 if deep else 3.529,.141,.548,'gFascia','Fascia')
    sign_letters(f,0,t+.244,2.479,.279 if deep else .237)
    if not deep:return
    f.b(0,.384,2.977,w+.704,2.784,.045,'clearPane','Canopy')
    f.b(0,1.756,2.993,w+.782,.125,.097,'ironInk','Canopy edge')
    for u in (-.49,-.25,0,.25,.49):
        f.b(w*u,.37,2.987,.061,2.747,.078,'iron','Rafter')
        f.rod((w*u,.049,3.571),(w*u,1.66,3.039),.017,'iron',8)
        f.b(w*u,.03,3.568,.144,.101,.211,'iron','Cleat')
    for s in (-1,1):
        g=f.offset(s*(w*.5+.317),.908,s*pi/2)
        g.b(0,0,3.018,1.063,.107,1.462,'gFascia','Hanging sign')
        for n in (-1,1):
            g.rod((-s*.881,.003,3.017+n*.625),(0,.003,3.017+n*.625),.036,'ironInk')
            v=g.offset(0,0,0 if n==1 else pi)
            text(v,'W',0,.06,3.188,.861)
            text(v,'WATERSTONES',0,.06,2.712,.091)
            text(v,'G O W E R   S T R E E T',0,.06,2.566,.044)
def shopfront():
    group(DOLL+'04 • Shopfronts and glazing')
    entablature(MAIN,MW+.6)
    d=MW/8
    for i in range(9):
        if i==4:continue
        ashlar(MAIN.offset((i-4)*d),.712,.008,3.591)
    for i in (0,1,2,5,6,7):
        g=MAIN.offset((i-3.5)*d)
        shop_window(g,d-.71,i in (6,7))
    portal(MAIN,2*d-.712,3.132)
    for f,w,rev in ((MALET,LW,-1),(GOWER,GW,1)):
        entablature(f,w+.36)
        def aligned(x):return f.offset(rev*(x-w*.5))
        for p,q in [(0,.45),(4.825,5.379),(9.257,9.97),(12.511,13.208),(14.565,14.92),(15.977,w+.19)]:
            ashlar(aligned((p+q)/2),q-p,.004,3.606)
        cafe=rev==1
        shop_window(aligned(2.638),4.375,cafe)
        portal(aligned(7.318),3.878,1.778,False)
        for x,wid in ((11.24,2.544),(15.446,1.062)):
            g=aligned(x)
            ashlar(g,wid,0,1.115)
            ashlar(g,wid,3.165,3.621)
            g.b(0,-.129,2.103,wid,.031,2.048,'darkglass','Service light')
            for u in (-.5,-.177,.177,.5):g.b(wid*u,-.103,2.076,.072,.155,2.104,'oakCoffee','Casement')
            for z in (1.115,2.611,3.133):g.b(0,-.085,z,wid,.128,.078,'oakCoffee','Meeting rail')
        g=aligned(13.886)
        g.b(0,-.333,1.482,1.39,.074,2.914,'oakEspresso','Private door')
        for i in (-1,1):
            for z,h in ((.579,.797),(1.657,1.101)):
                g.b(i*.281,-.277,z,.491,.081,h,'darkglass' if z>1 else 'oakCoffee','Door panel')
        g.b(.388,-.224,1.062,.161,.086,.064,'brass','Latch')
        arch(g,0,.08,2.442,.645,.638,.194,.421,'stoneLime',11,True)
        roundtop(g,0,-.241,2.443,.639,.636,.049,'darkglass')
        g.b(0,-.115,2.436,1.334,.302,.143,'oakCoffee','Transom')
        ashlar(g,1.394,3.136,3.688)
        g.b(0,.091,3.107,.221,.187,.286,'trim','Keystone')
        streetname(f,('GOWER ST.' if cafe else 'MALET ST.'),'WC1E',rev*(.988-w/2),4.315,.272)
        if cafe:
            aligned(2.638).b(0,.017,3.24,4.361,.12,.539,'gFascia','Dillons sign')
            text(aligned(2.638),'D I L L O N S    C O F F E E',0,.081,3.244,.181)
    streetname(MAIN,'TORRINGTON PLACE','WC1E',MW/2-1.664,4.308,.269,2.019)
def envelope():
    high_details()
    group(DOLL+'01 • Shop envelope')
    prism('Ground slab',P,-.181,.026,'oakMid')
    prism('Structural deck',P,3.792,4.178,'concreteFine')
    prism('Suspended ceiling',P,3.679,3.784,'wallIvory')
    # First and upper shells stop behind the window reveals.
    from shapely.geometry import Polygon
    part=Polygon(P).buffer(-.361,join_style=2)
    prism('Office block',list(part.exterior.coords)[:-1],4.123,11.827,'brickBaked')
    prism('Valley gutter',list(part.exterior.coords)[:-1],11.828,11.902,'lead')
    for a,b in zip(P[17:34],P[18:35]):
        g,d=line(b,a)
        g.b(0,-.133,1.925,d+.193,.273,3.89,'brickBaked','Rear wall')
        g.b(0,-.293,1.832,d+.062,.069,3.646,'wallIvory','Retail lining')
        g.b(0,-.149,7.932,d+.114,.47,8.179,'brickDoll','Service court')
        g.b(0,-.086,12.063,d+.125,.369,.108,'stoneStreak','Drip')
        if d<2.8:continue
        n=max(round(d/2.863),1)
        for j in range(n):
            x=((j+.5)/n-.5)*d
            for z in (5.71,8.993):
                g.b(x,.103,z,1.021,.071,1.887,'glass','Yard window')
                g.b(x,.173,z-.96,1.182,.242,.142,'stoneDoll','Sill')
                for s in (-1,1):g.b(x+s*.513,.168,z,.061,.061,1.884,'sash','Light')
                g.b(x,.167,z,1.03,.053,.061,'sash','Meeting rail')
    for v,(f,w,n) in enumerate(ENTIRE):
        group(DOLL+'02 • '+['Torrington Place','Gower Street','Malet Street'][v])
        for j in range(n):
            g=f.offset((j+.5-n/2)*w/n)
            end=j in (0,n-1)
            upper(g,w/n,v==0 and not end,end,(v==1 and j==2) or (v==2 and j==0))
            gable(g,w/n,end,not end)
        for i in range(1,n):
            g=f.offset(w*(i/n-.5))
            hopper(g,11.151,4.903,.169)
            g.b(0,.111,11.599,.303,.284,.746,'stoneStreak','Leader head')
            repeat(g,'beast',0,.214,11.358,.878)
            repeat(g,'finial',0,.032,11.836,.961)
            text(g,'1908',0,.387,11.143,.077,'stoneLime')
    group(DOLL+'03 • Turrets and skyline')
    tower(256.154,-66.581,-pi*.251)
    tower(256.959,-14.629,-pi*.751)
    tower(271.307,-66.752,0,True)
    tower(271.298,-14.481,pi,True)
    for i in range(7):
        g=MAIN.offset(MW*((i+1)/8-.5))
        for t in (4.616,8.285):
            if t>8 and i%2:continue
            g.b(0,-t,15.305,.77,1.637,5.014,'brickDoll','Slab chimney')
            for z,m in ((15.713,'stoneDoll'),(17.457,'stoneStreak'),(17.824,'stoneDoll'),(17.937,'lead')):
                g.b(0,-t,z,.951,1.78,.117,m,'Stack coping')
            for s in (-1,1):
                for r in (-1,1):g.b(s*.365,-t+r*.639,16.487,.204,.203,2.486,'stoneDoll','Stack rib')
        for t in (6.486,):
            g.b(0,-t,14.11,MW/8+.253,4.716,4.41,'slate','Ridge spine')
    shopfront()
def cameras():
    camera(171,'Waterstones • Gower Street and Torrington Place',(232.7,-81.82,1.662),(259.25,-54.36,9.11),22.4)
    camera(172,'Doll • the north elevation',(232.108,-33.26,3.2),(256.229,-40.876,8.944),19)
    camera(173,'Malet Street • shop entrance',(248.324,-3.024,1.651),(266.034,-16.697,7.017),24)
    camera(174,'Stonework • SARA and the canted lights',(248.096,-50.221,7.941),(255.857,-49.391,8.726),34)
    camera(175,'Gower Street • the oriel',(273.172,-81.802,1.702),(263.351,-67.346,8.28),18.5)
    camera(176,'Torrington Place • under the canopy',(250.63,-44.832,1.682),(256.966,-40.575,1.654),25)
def build():
    R.seed(1908)
    envelope()
    cameras()
    import gower_retail
    gower_retail.build()
