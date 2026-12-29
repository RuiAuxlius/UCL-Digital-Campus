"""The Students' Union Bloomsbury Café. Long upper-ground room facing Gordon Street."""
from westend_parts import *
def fixtures():
    with kit('WE shell chair'):
        # Bent plywood chair, continuous bowed rear skin and tapered black legs.
        cyl('Seat',(0,0,.456),.221,.041,'weNearBlack',18)
        for x in (-.154,.154):
            for y in (-.151,.146):beam('Leg',(x*1.19,y*1.168,.011),(x*.851,y*.87,.462),.013,'weWear',7)
        for i in range(14):
            a=pi*(.116+i*.055);b=a+pi*.055
            q,d=line((.251*cos(a),.231*sin(a)),(.251*cos(b),.231*sin(b)))
            q.b(0,0,.754,d+.002,.022,.194-.021*abs(i-7),'weNearBlack','Bent plywood')
            if i in (1,12):q.b(0,0,.561,.027,.023,.205,'weWear','Back')
    with kit('WE pendant'):
        # Two-skin powder-coated dome and recessed opal bulb.
        for i in range(12):
            a=i*pi/24;b=a+pi/24
            r=.367*cos(a);R=.367*cos(b);h=.429*(sin(b)-sin(a))
            z=.429*(sin(a)+sin(b))*.5
            cyl('Rose shade',(0,0,z),r,h,'weApricot',26,R)
        cyl('Lip',(0,0,.009),.367,.036,'weRed',26)
        cyl('Luminous bowl',(0,0,-.013),.336,.011,'weLetter',26)
        sphere('Pearl',(0,0,-.032),(.12,.12,.052),'weDay',16,6)
        cyl('Cap',(0,0,.464),.061,.115,'weBronze',12)
        cyl('Cable',(0,0,1.126),.009,1.225,'weNearBlack',7)
    with kit('WE cafe set'):
        box('Small table',(0,0,.721),(.763,.723,.051),'weAlder',bevel=.011)
        cyl('Pedestal',(0,0,.373),.041,.706,'weNearBlack',12)
        cyl('Base',(0,0,.021),.276,.041,'weNearBlack',18,.238)
        put('WE shell chair',0,.547,0,.052)
    with kit('WE booth'):
        f=Face(0,0)
        f.l(0,.134,0,2.064,2.445,.279,'weAlder','Oak booth')
        f.l(0,.327,.027,.433,2.381,.585,'weTeak','Plinth')
        for k in (-1,0,1):
            f.b(k*.785,.505,.451,.771,.563,.127,'weCherry','Bench pad',.025)
            f.b(k*.785,.314,1.011,.767,.164,.987,'weRuby','Velvet back',.024)
            for i in range(4):
                for j in range(5):
                    boss(f,k*.785+(i-1.5)*.167,.401,.639+j*.179,.021,.009,'weBurgundy',7)
        for s in (-1,1):
            f.b(s*1.207,.422,1.202,.074,.957,2.397,'weAlder','Screen',.006)
            f.b(s*.58,1.147,.727,.893,.639,.086,'weCharcoal','Table',.017)
            cyl('Stem',f.p(s*.58,1.147,.361),.047,.679,'weNearBlack',12)
            cyl('Base',f.p(s*.58,1.147,.021),.257,.036,'weNearBlack',18)
def cafe():
    group(K+'31 Café / gallery')
    fixtures()
    block('Café floor',-19.269,5.501,84.889,91.196,G-.179,G,'weStone')
    block('Café rear',-19.284,5.611,84.831,85.018,G-.15,6.082,'lodgebrick')
    block('Café ceiling',-22.656,5.668,84.819,91.214,5.975,6.186,'weSill')
    # The final street bay is the Wilkins Terrace link. The two doors share
    # an upper landing with the external platform lift beside the Café.
    block('Café end',-19.318,-19.164,84.838,89.151,G-.233,6.022,'weCream')
    block('Link head',-19.318,-19.164,89.151,91.188,G+2.401,6.024,'weCream')
    block('Link jamb',-19.318,-19.164,90.913,91.188,G-.187,G+2.417,'weBronze')
    for i in range(39):
        x=5.515-.728*i
        box('Exposed rib',(x,88.054,5.832),(.132,6.061,.353),'concreteFine')
        for y in (86.43,88.457):overhead(x,y,5.631,.06)
    for y in (86.885,89.317,90.632):
        box('Conduit',(-8.266,y,5.601),(27.936,.032,.041),'weWear')
    for j in range(9):box('Pendant track',(3.839-j*2.852,90.622,5.509),(.054,.04,.198),'weNearBlack')
    for x in (5.496,-1.407,-8.459,-15.437):
        cyl('Round column',(x,85.382,3.954),.254,4.332,'concreteFine',24)
        cyl('Bronze foot',(x,85.382,G+.074),.268,.148,'weBronze',21)
    for i in range(5):
        x=4.028-2.552*i
        put('WE booth',x,85.472,G,pi)
        if i%2==0:
            cup(Face(x,86.721),.344,-.057,G+.772)
            box('Programme',(x-.431,86.667,G+.785),(.204,.287,.027),'weIndigo',rot=.311)
        flyer(Face(x,85.064,pi),G+2.799,2*i+3,.781,1.155)
    tag=Face(5.345,85.92,pi/2)
    tag.b(0,.01,G+1.21,1.04,.171,2.42,'weAlder','Oak sign')
    cove(tag,.423,G+.074,G+2.358,.153)
    vertical(tag,'BLOOMSBURY CAFÉ',G+1.24,1.987,.181)
    for i in range(2):
        put('WE booth',-15.345-i*2.52,85.47,G,pi)
        flyer(Face(-15.351-i*2.517,85.051,pi),G+2.814,7-i,.801,1.151)
    for j in range(12):
        x=4.623-j*1.793
        put('WE pendant',x,90.013,G+2.224)
        if j<5 or j>9:
            put('WE cafe set',x,89.752,G,.027*sin(j))
            put('WE shell chair',x,89.163,G,pi+.209*sin(j))
        if j%3==0:cup(Face(x,89.647),.206,-.064,G+.749)
    block('Window bar',-12.432,-3.561,90.051,90.799,G+.989,G+1.057,'weAlder',.008)
    for j in range(11):
        x=-11.846+.777*j
        barstool(x,89.727+.053*sin(j),G)
        if not j%4:
            box('Table support',(x,90.438,G+.494),(.087,.619,.989),'weTeak')
            cup(Face(x,90.426),-.131,.024,G+1.057)
    for x in (-17.431,-13.626,-8.917,-4.627,.199,4.36):
        area('Café gallery',(x,87.887,5.432),126,4.081,3.778,color=(1,.862,.735))
        area('Shade pool',(x,89.92,G+2.178),33,1.518,.545,color=(1,.731,.497))
    for j in range(2):flyer(Face(-19.16,87.644+j*.912,pi/2),G+1.714,j,.68,.982)
def counter():
    group(K+'32 Café / espresso and bakes')
    f=Face(-10.796,85.054,pi)
    f.b(0,.027,G+1.412,5.933,.089,2.823,'weAlder','Panelling')
    slats(f,5.889,G+1.529,G+3.02,.081,.065,'weTeak','weAlder',.042)
    for j,(title,words) in enumerate([('HOT DRINKS',['Espresso','Flat white','Mocha','English tea']),('BREAKFAST',['Bakes','Yoghurt','Granola','Fresh fruit']),('LUNCH',['Sandwich','Toastie','Soup','Salad']),('COLD DRINKS',['Smoothie','Cold brew','Juice','Water'])]):
        q=f.offset((j-1.5)*1.221,.163)
        q.b(0,0,G+2.311,1.097,.033,1.038,'weGreen','Chalkboard')
        tone(q,title,0,.019,G+2.653,.096,'weLetter')
        for i,w in enumerate(words):
            tone(q,w,-.041,.019,G+2.436-.149*i,.071,'weCream')
            q.b(.319,.019,G+2.445-.149*i,.147,.006,.009,'weCream','Rule')
    for j in range(9):
        u=(j-4)*.62
        cabinet(f,u,.441,G,.614,.91,.648,'weCream','weStone')
    f.l(0,1.711,G+.042,G+.893,5.027,.611,'weAlder','Counter')
    slats(f.offset(0,1.996),4.981,G+.021,G+.91,0,.063,'weTeak','weWalnut',.037)
    f.b(0,1.766,G+.936,5.117,.829,.075,'weStone','Counter edge',.006)
    # True glass food display with two levels of trays.
    q=f.offset(-1.275,1.867)
    q.b(0,.217,G+1.297,1.934,.013,.654,'clearPane','Case front')
    for s in (-1,1):
        q.b(.967*s,-.046,G+1.297,.015,.526,.641,'clearPane','Case side')
        for t in (-.246,.207):q.b(.956*s,t,G+1.282,.032,.033,.624,'brushedMetal','Frame')
    for k in range(3):
        z=G+.993+.311*k
        q.b(0,-.018,z,1.949,.532,.032,'weWear' if k==2 else 'weCharcoal','Shelf')
        q.b(0,.218,z-.017,1.877,.016,.023,'weLetter','Case light')
        if k==2:continue
        for i in range(8):
            u=(i-3.5)*.224
            for t in (-.145,.041):
                if k==0:
                    for l in range(4):
                        q.b(u,t,z+.046+l*.032,.159,.134,.034,('weTile','weLime','weRed','weAlder')[l],'Sandwich',.004)
                else:
                    sphere('Bun',q.p(u,t,z+.072),(.087,.072,.061),'weGolden',10,5)
                    for a in (-.039,0,.039):q.b(u+a,t,z+.124,.021,.059,.007,'weCream','Icing')
            if i%2==0:q.b(u,.193,z+.044,.13,.021,.059,'weCream','Shelf label')
    # Stainless coffee machine, group heads, cups, steam wands and grinders.
    q=f.offset(.491,1.881)
    q.b(0,.041,G+1.203,1.159,.162,.419,'weMint','Coffee machine',.028)
    q.b(0,-.097,G+1.432,1.213,.467,.174,'brushedMetal','Boiler',.025)
    q.b(0,-.113,G+1.011,1.167,.481,.057,'brushedMetal','Tray')
    for i in (-1,0,1):
        u=i*.322
        cyl('Basket',q.p(u,-.218,G+1.32),.076,.077,'brushedMetal',10)
        q.rod((u,-.217,G+1.305),(u+.096,-.397,G+1.309),.018,'weNearBlack')
        for j in range(4):cup(q,u-.075+.119*(j%2),-.164+.147*(j//2),G+1.519,.084)
    for i in range(2):
        cyl('Grinder',q.p(.775+.239*i,-.074,G+1.194),.092,.427,'weWear',12)
        cyl('Hopper',q.p(.775+.239*i,-.074,G+1.495),.068,.207,'weUmber',12,.118)
    tone(q,'C A F É',0,.134,G+1.197,.105,'weLetter')
    monitor(f,1.967,1.691,G+.978,.431)
    for j in range(9):cup(f,(j-4)*.127,.556,G+.932,.114)
    area('Menu',( -10.596,86.613,5.068),77,3.68,.667,target=(-10.617,85.32,3.667))
def frontwall():
    group(K+'33 Café / bronze glazing')
    # True windows with deep brick apron, mullions and radially dotted privacy bands.
    for x,d in [(-5.927,23.352)]:
        n=round(d/1.043)
        f=Face(x,91.134,pi)
        f.l(0,-.042,-.049,G+.288,d,.292,'lodgebrick','Café brick apron')
        f.b(0,.079,G+.282,d+.024,.411,.078,'weBronze','Sill')
        for i in range(n):
            q=f.offset(((i+.5)/n-.5)*d)
            grid(q,d/n,3.708,G+2.171,.041,1,1,'weBronze','clearPane',.041)
            q.b(0,.057,G+.557,d/n-.048,.006,.434,'btFrost','Privacy screen')
            q.b(0,.057,G+1.064,d/n-.046,.005,.031,'btFrost','Fine rule')
            if i%7==2:tone(q,'B L O O M S B U R Y    T H E A T R E',0,.068,G+.561,.055,'btLouvre')
            q.b(d/(2*n),.169,G+2.127,.047,.297,3.969,'weWear','Fins')
    # Passenger platform enclosure is represented at the entrance, not operable.
    for x in (7.288,):
        f=Face(x,91.647,pi)
        grid(f,1.683,4.341,2.23,.528,1,4,'weSill','clearPane',.082)
        f.b(0,.596,.482,1.438,.052,.831,'weSill','Lift back')
        for s in (-1,1):
            q=f.offset(s*.806,.02,s*pi*.5)
            grid(q,1.103,4.293,2.207,.019,1,4,'weSill','clearPane')
            q.b(0,.071,.414,.996,.076,.703,'weStone','Lift')
        f.b(0,.023,4.41,1.766,1.238,.122,'weSill','Lift cap')
        plaque(f,.423,.604,1.298,.434,.146,'LIFT',.078,'weCharcoal','weDay')
    block('Gap apron',5.659,8.381,91.072,91.245,-.088,G+.234,'lodgebrick')
    grid(Face(7.046,91.189,pi),2.698,3.783,G+2.121,.028,3,1,'weBronze','clearPane')
    block('Side entrance',-19.65,-17.257,91.189,93.141,-.084,G,'weSill')
    # The single café leaf and manual pair are made with the link, shared landing clear.
    grid(Face(-18.393,91.193,pi),1.62,1.616,G+3.234,0,1,1,'weBronze','clearPane')
    staircase(-13.927,92.204,-pi/2,.082,G,1.784,.304,11,(-.777,.777),'weStone','weAsh',r='brushedMetal',base=-.068)
    for y in (91.42,92.994):
        f=Face(0,y)
        f.poly([(-13.921,.232),(-17.288,G+.113),(-17.288,G+1.046),(-13.921,1.186)],-.013,.013,'clearPane','Laminated glass')
    balustrade((-17.286,93.052),(-19.694,93.052),G,G,1.01,'brushedMetal',.026,.014,1.01)
    box('Guard',(-18.477,93.053,G+.486),(2.389,.017,.873),'clearPane')
    import gordon_light
    gordon_light.canopy(False)
    gordon_light.poster_band()
def views():
    route('Bloomsbury Café • the window seats and side entrance',points(front+[
        (11.113,87.321,G),(10.625,86.991,G),(9.554,87.066,G),(8.204,87.18,G),(7.23,87.447,G),(6.484,87.771,G),
        (5.648,87.902,G),(3.226,87.934,G),(.724,87.957,G),(-2.103,88.017,G),(-5.353,88.101,G),(-8.296,88.172,G),
        (-10.519,88.233,G),(-12.958,88.294,G),(-14.014,88.257,G),(-16.781,88.311,G),(-17.723,88.647,G),
        (-18.135,89.062,G),(-18.387,89.591,G),(-18.398,90.241,G),(-18.379,91.324,G),(-18.334,92.026,G),
        (-18.093,92.222,G),(-17.863,92.312,G),(-17.349,92.331,G),(-14.068,92.211,.224),(-13.732,92.217,.082),
        (-13.251,92.391,.082),(-13.013,92.828,.082),(-12.972,93.478,.082)]))
    camera(1330,'Bloomsbury Café • long gallery',(8.045,87.332,G+1.402),(-4.998,87.79,G+1.278),18.9)
    camera(1331,'Bloomsbury Café • in the window',(-3.299,88.169,G+1.582),(1.778,87.979,G+1.116),19.5)
    camera(1332,'Bloomsbury Café • breakfast',(-12.131,88.622,G+1.657),(-10.368,86.085,G+1.532),20.5)
    camera(1333,'Bloomsbury Café • espresso',(-9.144,87.773,G+1.437),(-11.316,86.764,G+1.212),31.1)
    camera(1335,'Bloomsbury Café • the oak alcoves',(4.628,87.65,G+1.368),(1.273,86.286,G+1.065),23.7)
    camera(1334,'Bloomsbury Café • street stair',(-10.791,94.397,1.663),(-17.731,91.717,2.669),20.4)
def build():
    cafe();counter();frontwall();views()
