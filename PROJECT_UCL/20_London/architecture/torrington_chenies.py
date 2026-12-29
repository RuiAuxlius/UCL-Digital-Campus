"""Public facades from Torrington Place to University Street along Chenies Mews and Huntley Street.
Visitors can walk to the Paul O'Gorman foyer. Clinical and laboratory interiors are not included.
"""
from torrington_parts import *
from torrington_huntley import body,window,railing
from shapely.geometry import Polygon,box as rectangle
from campus_api import _prism
P=Face(70.438,-153.89,atan2(-1.36,42.143))
K='54 Chenies Mews / '
D=.561
def pg_shell():
    group(K+'01 / Huntley Street • cable-suspended terracotta')
    # Eight individually angled fin types, split at tile joints. Viewed obliquely, the
    # ribs veil the glass and reveal work lights in the wider gaps.
    for i in range(8):
        a=(i-3.5)*.192
        with kit('Veil '+str(i)):
            f=Face(0,0,a)
            for j in range(6):
                m=('clayC','brickHall','brickBaked','brickHall','brickHall','brickDoll','brickBaked')[(j//3+i)%7]
                f.b(0,0,.305+j*.634,.123,.311,.621,m,'Hollow terracotta',.003)
                f.b(0,.149,.306+j*.634,.088,.022,.618,'brickHall' if i>3 else m,'Glazed edge')
            f.rod((0,-.089,-.186),(0,-.089,4.048),.013,'steel',6)
            f.b(0,0,-.021,.151,.336,.052,'tpSilver','Shoe')
    poly=Polygon(WAYS[48161697]['xy'])
    # The covered street at the south end remains open underneath the projecting upper floors.
    lower=poly.difference(rectangle(114.045,-155.716,119.651,-129.411))
    front=Polygon([P.p(u,t,0)[:2]for u,t in [(-.76,.761),(43.381,.761),(43.381,-5.431),(14.143,-5.431),(14.143,-19.427),(-.751,-19.427)]])
    _prism('Inner block',lower.difference(front),-.223,4.783,'stockSoot',0)
    _prism('Grimshaw • six storeys',poly,4.76,21.049,'tpFilter',0)
    _prism('Upper office',poly.intersection(rectangle(71.631,-153.517,114.188,-128.49)),21.024,24.951,'tpGlass',0)
    _prism('Coping',poly,21.047,21.169,'steel',0)
    block('Screen',79.073,112.363,-145.478,-129.775,24.836,28.922,'tpPearl')
    block('Clerestory',106.108,114.141,-138.581,-123.981,24.047,29.471,'tpGlass')
    for i in range(6):
        x=81.97+i*5.196
        plant(x,-137.643,28.882,4.851,5.919,1.062)
        for h in range(13):box('Vent',(x,-145.48,25.053+h*.297),(5.176,.156,.071),'tpSilver')
    for x in (76.417,93.113,109.826):plant(x,-149.127,24.91,3.946,3.488,.932)
    f=P
    for i in range(5):
        z=4.773+i*4.049
        for j in range(8):
            x=3.447+(j+.5)*4.838
            t=.121 if i<4 else -.83
            panes(f,x,t,z+2.093,4.799,3.884,3,('tpHaze','tpFilter','tpGlass','windowGrey','tpFilter','glowLibrary')[(i*3+j*5)%6],'steel',.052)
            f.b(x,t+.062,z+1.185,4.844,.126,.069,'tpSilver','Transom')
            for s in (-1,1):f.b(x+s*2.403,t+.095,z+2.046,.096,.201,4.021,'steel','Back mullion')
            if i<4:
                f.b(x,.377,z+.033,4.839,.607,.164,'tpGrille','Support')
                f.b(x,.748,z+.146,4.829,.109,.088,'aluminiumPewter','Frame')
                for m in range(14):
                    choice=round(3.5+2.521*sin((j*14+m)*.291)+.802*sin(j+m*2.9))
                    snap(f,'Veil '+str(choice),x+(m-6.5)*.344,.653,z+.203)
            else:f.b(x,-.866,z+4.012,4.882,.458,.169,'steel','Capping')
        if i<4:
            g=P.offset(45.449,-.429)
            panes(g,0,.045,z+1.963,5.938,3.727,4,'tpGlass' if i%2 else 'tpFilter','steel')
            g.b(0,.112,z,6.123,.327,.287,'steel','Ribbon')
            g.b(0,.135,z+1.407,5.981,.127,.076,'tpSilver','Trickle')
            for j in (-1,1):g.b(j*2.937,.161,z+1.993,.144,.316,4.043,'tpSilver','Pier')
        panes(P,1.688,.147,z+2.003,3.239,3.971,3,'tpFilter','tpSilver')
    for i in range(9):
        x=3.429+i*4.841
        P.b(x,.491,12.843,.071,.499,16.295,'tpGrille','Vertical hanger')
        P.rod((x,.829,4.821),(x,.829,21.083),.017,'tpSilver')
    for z in (4.647,20.965):
        P.b(22.807,.482,z,38.844,.711,.194,'steel','Metal capping')
    for i in range(9):
        x=74.576+i*4.141
        z=24.959
        beam('Roof rail',(x,-153.174,z),(x,-153.174,z+1.124),.022,'steel')
        if i<8:
            for h in (z+.546,z+1.129):beam('Rail',(x,-153.174,h),(x+4.141,-153.174,h),.022,'steel')
    # Chequered clay return on the road bridge.
    g=Face(118.64,-147.859,pi/2-.02)
    for j in range(8):
        for k in range(24):g.b((j-3.5)*1.604,.105,4.898+(k+.5)*.667,1.592,.198,.659,('clayC','clayA','clayB','clayA')[(k//2+j)%4],'Curtain tiles')
    g.b(0,.033,4.791,13.092,.546,.177,'tpGrille','Return')
    for x in (114.97,117.152):
        box('Underpass soffit',(x,-147.93,4.751),(2.31,12.57,.066),'tpPearl')
        for y in (-143.684,-148.189,-152.424):
            box('Underpass light',(x,y,4.671),(.234,1.176,.063),'opalGlow')
    for y in (-143.782,-149.925):area('Underpass',(116.586,y,4.533),56,2.615,3.679)
    # South-east glass stair and strips of the rear yard.
    g=Face(114.659,-135.411,pi/2-.031)
    for j in range(8):
        panes(g,0,.219,2.011+3.435*j,10.816,3.291,7,'tpFilter' if j%2 else 'tpGlass','tpSilver')
        g.b(-.021,.284,1.006+3.439*j,10.948,.222,.079,'tpSilver','Half-landing')
        if j<7:
            for s in (-1,1):g.rod((-3.925*s,.361,.677+j*3.43),(3.916*s,.361,4.103+j*3.431),.071,'tpSilver')
    g=Face(114.029,-126.184,pi/2-.031)
    for j in range(7):
        panes(g,0,.211,2.057+3.579*j,7.462,3.458,4,'tpFilter','tpSilver')
    streetname(Face(113.964,-143.613,pi/2),'CHENIES MEWS','WC1',0,2.422,.163,1.68)
def pg_hall():
    group(K+'02 / 72 Huntley Street • approach and foyer')
    f=P
    # Public entry and visible foyer only, set out in the local Huntley Street frame.
    for u,U,v in ((.013,14.178,19.445),(14.175,43.275,5.627)):
        f.b((u+U)/2,-v/2,D-.412,U-u,v,.824,'tpPearl','Foundation')
        f.b((u+U)/2,-v/2,4.688,U-u,v,.177,'tpSilver','Soffit')
        for j in range(round((U-u)/.798)):
            w=(U-u)/round((U-u)/.798)
            f.b(u+(j+.5)*w,-v/2,D+.002,w-.004,v,.017,'tpStone','Floor')
    f.b(14.061,-12.358,2.412,.414,14.031,4.914,'stoneStreak','Return')
    f.b(.183,-9.637,2.383,.339,19.714,4.769,'stoneDoll','Wall')
    f.b(7.356,-19.135,2.343,13.935,.619,4.769,'tpIvory','Rear screen')
    f.b(29.011,-5.535,2.521,29.726,.22,4.769,'tpIvoryStone','Rear screen')
    for u,U in ((.298,4.652),(6.035,42.917)):
        n=max(2,round((U-u)/1.635))
        for j in range(n):
            x=u+(j+.5)*(U-u)/n;w=(U-u)/n
            panes(f,x,.004,2.528,w,4.188,1,'clearPane','steel',.066)
            f.b(x,.079,1.736,w,.149,.066,'steel','Rail')
            if x>9.45:f.b(x,-.013,1.072,w-.042,.049,.842,'tpGlass','Frit')
    for x in (2.419,10.917,19.013,26.849,34.656,42.638):
        f.b(x,.278,2.293,.381,.497,4.662,'tpPearl','Structural post')
        f.b(x,.267,.113,.538,.529,.189,'tpGrille','Shoe')
    for x in (4.561,6.129):
        f.b(x,.096,2.526,.198,.231,4.177,'tpSilver','Entrance post')
    panes(f,5.348,.019,3.862,1.413,1.418,1,'tpFilter')
    glazed(f.offset(5.341,.047,pi),1.18,2.411,D+.012,True,'brushedMetal',False)
    f.b(5.341,.112,3.021,1.547,.171,.252,'tpSilver','Header')
    f.b(4.328,.126,3.347,3.426,.061,.394,'tpFilter','Entry sign')
    tone(f,'Paul O’Gorman Building',3.986,.178,3.344,.156,'inkwhite')
    tone(f,'UCL',5.584,.181,3.336,.277,'inkwhite')
    f.b(5.393,.897,D-.133,2.127,1.784,.272,'tpSilver','Level landing')
    for u in (4.468,6.267):
        for t in (.284,1.516):
            f.b(u,t,.212,.113,.094,.419,'steel','Landing post')
            f.b(u,t,.021,.178,.17,.034,'brushedMetal','Baseplate')
    for t in (.309,1.461):f.b(5.304,t,.381,2.121,.084,.149,'steel','Landing edge')
    f.b(5.398,.841,D+.014,2.137,1.668,.021,'tpGrille','Landing mat')
    for j in range(4):
        x=2.962+(j+.5)*.344
        f.b(x,.964,.009+(j+1)*.069,.347,1.279,(j+1)*.138,'tpPearl','Open step')
        f.b(x-.169,.962,.014+(j+1)*.138,.059,1.281,.018,'tpGrille','Step cap')
    # Slight cross-street ramp to the right of the landing.
    f.poly([(6.418,.004),(16.577,.004),(16.577,.043),(6.418,D+.014)],.377,1.592,'tpSilver','Ramp')
    for t in (.341,1.633):
        f.rod((6.371,t,D+.942),(16.571,t,.981),.024,'brushedMetal')
        for j in range(8):
            x=6.381+(j+.5)*1.272;z=D+.01-(x-6.382)*.051
            f.poly([(x-.636,z+.023),(x+.636,z-.041),(x+.636,z+.889),(x-.636,z+.953)],t-.011,t+.011,'clearPane','Glass balustrade')
            post(f,x-.626,t,z,.932,.017)
        f.rod((2.931,t,1.066),(4.355,t,D+.944),.023,'brushedMetal')
        for x,z in ((2.956,.074),(4.358,D),(6.374,D)):post(f,x,t,z,.94,.019)
    f.b(5.345,1.699,D+.452,2.161,.025,.905,'clearPane','Balustrade')
    f.rod((4.261,1.699,D+.957),(6.447,1.699,D+.957),.025,'brushedMetal')
    tone(f,'72 Huntley Street',5.333,1.727,D+.609,.179,'inkwhite')
    for j in range(16):
        x=17.439+j*1.534
        f.b(x,1.217,.518,1.522,.041,.961,'clearPane','Guard')
        for h in (.094,.981):f.b(x,1.219,h,1.546,.057,.052,'steel','Handrail')
        post(f,x-.751,1.203,.007,1.001,.026,'tpSilver')
    for x in (1.821,17.161,39.747):snap(f,'Pub planter',x,1.077,.014)
    # Inner screen, the light stone desk to the right, and a dark steel stair seen behind.
    for u,U in ((.305,4.764),(5.885,13.971)):
        panes(f,(u+U)/2,-12.125,2.58,U-u,3.964,max(2,round((U-u)/1.31)),'clearPane','tpSilver')
        for j in range(round((U-u)/.217)):f.b(u+j*.217,-12.05,1.941,.083,.011,.048,'sash','Frit')
    glazed(f.offset(5.351,-12.024),.86,2.258,D+.013,False,'tpGrille',False)
    f.b(8.21,-13.29,D+.511,3.076,1.383,1.022,'tpIvoryStone','Stone reception')
    relief(f,8.21,-12.581,D+.532,3.051,1.035,'steel',.059,.061)
    f.b(8.21,-13.281,D+1.055,3.199,1.474,.054,'tpGrille','Counter')
    monitor(f.offset(8.81,-13.047,pi),0,0,D+1.078,.489)
    for i in range(6):
        x=7.127+i*.516
        f.b(x,-15.377,D+1.848,.509,.383,3.669,'tpGold' if i%2 else 'tpCedar','Timber panel')
    for x in (2.232,4.058,5.844):snap(f,'Lounger',x,-17.686,D+.009)
    f.b(11.644,-17.877,D+1.294,1.376,.185,2.654,'tpCoral','Door')
    for i in range(17):
        x=2.411+i*.343;z=D+(i+1)*.224
        f.b(x,-14.187,z, .348,1.135,.106,'tpSilver','Stair tread')
        if not i%2:post(f,x,-13.66,z,.854,.013,'tpGrille')
    # Two steel stringers, a square lower shoe, a handrail and the closed high landing.
    for t in (-13.673,-14.711):
        f.rod((2.159,t,D+.039),(7.989,t,D+3.842),.073,'steel',8)
        f.b(2.269,t,D+.081,.437,.163,.169,'tpGrille','Stair bearing')
        f.rod((2.363,t,D+1.08),(7.758,t,D+4.406),.029,'steel')
    f.b(8.514,-14.199,D+3.792,1.67,1.192,.149,'steel','Upper landing')
    f.b(8.657,-14.762,4.084,1.54,.151,1.071,'tpIvory','Landing return')
    for j in range(6):
        f.b(1.088+j*.465,-18.77,2.497,.411,.066,3.929,'tpGold','Lining')
    # Timber seat wall, visitor notices, planters and a glazed lobby.
    for k,m in enumerate(('tpRed','tpIndigo','tpAzure')):
        f.b(1.127+k*.461,-18.713,2.441,.323,.024,.428,m,'Exhibition print')
    for j in range(2):
        f.b(2.414,-4.619-j*2.185,D+.458,.747,1.977,.193,'tpTextile','Bench',.046)
        for s in (-1,1):
            f.b(2.414,-4.619-j*2.185+s*.718,D+.215,.637,.052,.391,'steel','Sled leg')
        f.b(2.178,-4.619-j*2.185,D+.749,.178,1.965,.388,'tpSky','Back pad',.043)
    for s in (-1,1):
        x=4.562 if s<0 else 6.192
        for j in range(6):f.b(x,-.011,.768+j*.215,.038,.149,.023,'tpSilver','Latch')
    f.b(8.368,-11.883,3.392,2.801,.069,.425,'tpIndigo','Signboard')
    tone(f,'Reception',8.391,-11.835,3.398,.172,'inkwhite')
    for x in (7.438,9.177):
        f.rod((x,-11.888,3.597),(x,-11.888,4.677),.008,'tpGrille',5)
    for x in (2.114,8.317,11.371):
        f.b(x,-7.531,2.569,.283,.277,4.069,'tpPearl','Post')
    # Reception windows and study tables behind the glass. No technical equipment.
    for i in range(7):
        x=15.822+i*3.876
        f.b(x,-2.977,D+.73,2.776,.861,.065,'tpIvoryStone','Table')
        for s in (-1,1):
            f.b(x+1.176*s,-2.973,D+.366,.063,.683,.739,'tpPearl','Leg')
            snap(f,'Office chair',x+s*.747,-3.697,D+.012)
        monitor(f,x,-2.815,D+.768)
        f.b(x,-5.243,D+1.688,2.622,.221,1.317,('tpSky','tpCedar','tpPetrol')[i%3],'Print')
    for v,len_ in ((2.141,11),(7.851,4),(12.835,4),(16.411,4)):
        for j in range(len_):
            x=1.912+3.764*j
            f.b(x,-v,4.267,2.324,.151,.132,'opalFlax','Striplight')
            for i in (-1,1):f.rod((x+i*.963,-v,4.287),(x+i*.963,-v,4.617),.007,'tpGrille')
            area('Foyer',f.p(x,-v,4.172),48,2.596,1.562)
    route('Paul O’Gorman Building • steps into the foyer',[f.p(*a) for a in [(-1.561,2.744,1.638),(1.541,2.496,1.641),(2.043,2.109,1.641),(2.344,1.371,1.641),(2.781,.977,1.641),(4.454,.977,D+1.631),(5.016,.953,D+1.641),(5.336,.604,D+1.641),(5.355,-1.369,D+1.642),(5.368,-4.932,D+1.645),(5.291,-7.412,D+1.641),(5.236,-10.311,D+1.641)]])
    camera(520,'Huntley Street • the terracotta veil',P.p(54.17,13.47,1.871),P.p(31.237,-.124,9.166),20)
    camera(521,'Paul O’Gorman Building • 72 Huntley Street',P.p(2.497,8.546,1.736),P.p(6.916,-.672,3.196),24)
    camera(522,'Paul O’Gorman Building • towards reception',P.p(4.639,-2.963,2.224),P.p(7.306,-10.522,2.067),21)
def front69():
    group(K+'03 / Roger Williams Building and the Hatter Institute')
    for i,h,m in ((748992327,12.787,'stockFitz'),(748992328,12.784,'stockFitz'),(1392117018,12.698,'stockFitz')):
        body(i,h,m)
    # A yellow stock brick shell. Three original storeys, later rooftop additions.
    f=Face(142.92,-130.048,pi+.0011)
    for k in range(8):
        x=1.367+3.063*k
        for i in (1,2):
            z=2.172+3.436*i
            panes(f,x,.028,z,1.665,1.833,2,'windowGrey' if k%3 else 'tpGlass','tpPearl')
            relief(f,x,.096,z,1.754,1.966,'tpGranite',.072,.147)
        f.b(x,.086,12.483,3.061,.339,.193,'tpGrille','Cap')
        if k>=2:
            panes(f,x,.063,2.171,2.435,3.621,2,'tpFilter','steel')
        if k in (2,3):glazed(f.offset(x,.18),1.624,2.603,.036,False,'tpPearl')
    f.b(3.085,.125,6.454,5.802,.218,12.66,'tpGlass','Stair glazing')
    for i in range(6):panes(f,3.131,.241,i*2.082+1.126,5.869,2.044,3,'tpFilter','tpPearl')
    item69=f.offset(10.489,.308);item69.b(0,0,3.347,4.965,.082,.6,'tpIndigo','Sign')
    tone(item69,'Chenies Mews Imaging Centre',0,.057,3.337,.196,'inkwhite')
    block('Attic',120.907,142.714,-139.344,-133.651,12.784,15.463,'tpGrille')
    plant(130.046,-136.211,15.409,5.236,3.716,.921)
    f=Face(192.874,-130.877,atan2(.829,-49.943))
    # Seven principal bays across the width of the former stables. Alternating glazed screens.
    w=49.958/7
    for j in range(7):
        x=w*(j+.5)
        for i in range(3):
            z=2.296+3.542*i
            d=5.851 if j in (0,2,4,5,6) else 4.831
            if j in (1,3):
                for s in (-1,1):
                    panes(f,x+s*1.281,.318,z,2.001,2.514,2,'tpGlass' if (i+j)%3 else 'windowGrey','tpGrille')
                    f.b(x+s*1.281,.423,z-1.324,2.166,.391,.076,'tpSilver','Sill')
            else:
                panes(f,x,.343,z,d,3.511,4,'tpGlass' if j%2 else 'tpFilter','tpGrille')
                f.b(x,.419,z-1.659,d,.227,.19,'tpSilver','Frame')
                if i==1:f.b(x,.46,z-.839,d,.129,.091,'tpGrille','Meeting rail')
        f.b(x,.334,12.462,w,.534,.101,'steel','Parapet')
        if j<6:
            f.b(x+w/2,.105,6.13,1.073,.428,12.537,'stockFitz','Bond')
        panes(f,x,-.805,13.677,w-.112,2.266,5,'tpGlass' if j%2 else 'tpFilter','tpGrille')
    block('Upper',144.468,191.091,-137.234,-130.981,12.79,14.811,'tpGrille')
    for i in range(8):
        x=146.011+i*6.254;box('Rail',(x,-130.694,14.814),(6.295,.513,.105),'steel',-.015)
    for x in (147.214,161.012):plant(x,-137.122,14.473,4.974,5.219,1.435)
    for j in range(7):
        x=(j+.5)*w
        f.b(x,-.177,12.57,w-.034,.721,.181,'tpPearl','Roof edge')
        if j not in (0,3,6):
            f.b(x,.541,1.663,.519,.121,.581,'tpBrass','Nameplate')
            tone(f,'UCL',x,.617,1.761,.136,'inkwhite')
            for k in range(4):f.b(x,.621,1.658-k*.042,.361-.127*(k%2),.008,.009,'tpGrille','Lettering')
        if j in (1,4,6):hopper(f.offset(x-w*.469),12.213,.08,.511,'steel',.261)
        for i in range(3):
            if (i+j)%2:continue
            f.b(x,.428,1.191+i*3.537,5.818,.097,.041,'aluminiumPewter','Window bar')
    for x,n,title in ((3.38,'51','Wolfson'),(46.315,'67','Hatter Institute')):
        h=f.offset(x,.414)
        h.b(0,0,1.918,3.514,.141,3.913,'tpCarbon','Recess')
        glazed(h.offset(0,.087),1.902,2.864,.016,False,'steel')
        h.b(0,.115,3.489,3.43,.055,.43,'tpIndigo','Sign')
        tone(h,title,0,.162,3.487,.207,'inkwhite')
        h.b(-1.498,.197,1.563,.39,.034,.381,'tpBrass','Number')
        tone(h,n,-1.494,.224,1.558,.171,'inkwhite')
    camera(523,'Chenies Mews • Hatter Institute',(173.318,-123.357,1.617),(147.316,-130.276,5.313),26)
    camera(524,'Roger Williams Building • Chenies Mews',(133.348,-124.008,1.781),(126.527,-130.11,3.834),22)
def front98():
    group(K+'04 / Chenies Mews • former factory frontages')
    for i,h in [(748992329,7.378),(748992330,6.751),(748992331,5.152),(748992332,5.296),(748992333,5.364),(748992334,6.484)]:
        body(i,h,'stockHearth')
    f=Face(120.831,-121.365,atan2(-.243,49.348))
    for a,b,h,z in [(0,7.403,6.912,6.742),(7.403,24.161,12.28,7.383),(24.161,42.172,13.498,7.383),(42.172,63.976,11.996,5.077),(63.976,71.117,9.039,6.462)]:
        f.b((a+b)/2,-3.873,(z+h)/2,b-a,7.755,h-z,'stockHearth','Upper floor')
        f.b((a+b)/2,-3.877,h+.066,b-a+.045,7.891,.156,'lead','Flashing')
        n=round((b-a)/3.346);w=(b-a)/n
        for j in range(n):
            x=a+w*(.5+j)
            for i in range(3 if h>11.5 else 2 if h>7.5 else 1):
                v=5.166+2.772*i
                if a>41.9 and j%2==0:
                    f.b(x,.123,v,w-.051,.482,2.819,'stockSoot','Projecting bay')
                d=.391 if a>41.9 and j%2==0 else .105
                panes(f,x,d,v,w*.778,1.634,3,'windowGrey' if bool(i%2) else 'tpFilter','tpGrille')
                f.b(x,d+.087,v-.869,w*.843,.248,.127,'stockCoal','Sill')
                if x>7:f.b(x,d+.086,v+.843,w*.832,.133,.117,'stockSoot','Lintel')
    f.b(35.622,.071,1.602,71.254,.242,3.234,'plasterWhite','Painted brick base')
    for j in range(18):
        x=1.971+j*3.931
        g=f.offset(x,.207)
        if j in (1,3,10,12,16):
            c='gApricot' if j in (1,10) else 'tpCedar' if j==16 else 'tpForest'
            g.b(0,0,1.344,1.298,.063,2.557,c,'Door')
            g.b(0,.068,.471,1.28,.023,.773,'brushedMetal','Kick plate')
            panes(g,0,.043,2.509,1.232,.336,2,'windowGrey','tpGrille')
            barrel(g,.473,.094,1.389,.063,.338)
            g.b(-1.019,.042,1.724,.575,.041,.517,'tpGrille','Plaque')
            tone(g,'UCL' if j!=16 else '82',-1.019,.073,1.864,.116,'inkwhite')
            if j!=16:tone(g,'Chenies Mews',-1.021,.078,1.659,.067,'inkwhite')
            for i in range(2):g.b(0,.215+i*.194,.179-i*.081,1.521,.278,.195,'step','Threshold')
        else:
            panes(g,0,.043,1.752,3.3,1.874,8,'tpFilter','sash',.036)
            for h in (1.238,1.693,2.084):g.b(0,.082,h,3.314,.078,.048,'sash','Steel casement')
            g.b(0,.086,.744,3.481,.231,.148,'stockCoal','Sill')
        if j%3==0:hopper(g.offset(-1.804),6.497 if j<2 else 11.994,.093,.132,'tpGrille',.211)
    for j in (3,7,10):
        x=1.971+j*3.931
        for s in (-1,1):
            cyl('Cone base',f.p(x+s*1.067,.618,.041),.156,.066,'tpCarbon',4)
            cyl('Cone',f.p(x+s*1.067,.618,.254),.128,.441,'tpCoral',9,.027)
            cyl('Band',f.p(x+s*1.067,.618,.314),.084,.077,'sash',9,.059)
    for i in range(748992335,748992341):
        body(i,8.781,'stockFitz')
        p=Polygon(WAYS[i]['xy']);x,y,X,Y=p.bounds
        d=X-x;f=Face((x+X)/2,y,-.003)
        f.b(0,.143,.266,d,.36,.507,'brickBaked','Plinth')
        for j in range(2):
            for k in (-1,1):panes(f,k*d*.227,.07,4.323+2.976*j,d*.285,1.813,2,'windowGrey','sash')
            f.b(0,.09,6.018+j*2.749,d,.27,.156,'trim','Band')
        f.b(-.832,.16,1.419,2.654,.271,2.756,'tpGrille','Stable door')
        for j in range(16):f.b(-2.009+j*.161,.298,1.374,.133,.041,2.564,'tpForest','Vertical boarding')
        f.b(1.382,.132,1.437,1.199,.266,2.691,'tpBark','Entry')
        for j in (0,1):relief(f,1.397,.281,.801+j*1.172,.909,.924,'tpBrass',.034,.025)
        tone(f,str(WAYS[i].get('addr:housenumber','')),1.38,.322,1.385,.163,'tpGold')
        hopper(f.offset(d/2-.127),8.516,.092,.132,'ironInk',.216)
    camera(525,'Chenies Mews • former factories',(147.331,-128.564,1.635),(157.817,-121.445,4.271),23)
def terraces():
    group(K+'05 / 46–70 Huntley Street')
    body(40916730,12.158,'stockHearth')
    f,w=line((118.527,-154.447),(191.214,-155.683));f=f.offset(-w/2)
    r=Random(771)
    for j in range(13):
        stride=w/13;x=(j+.5)*stride;g=f.offset(x,.064)
        col='trim' if j==0 else ('stockAsh','stockFitz','stockHearth','stockUmber')[j%4]
        g.b(0,0,6.122,stride-.013,.162,12.336,col,'Stock infill')
        g.b(0,.119,.542,stride,.164,1.095,'stockCoal' if j else 'stoneDoll','Dado')
        for h,w_,z in ((.126,.164,4.741),(.132,.238,11.785),(.151,.217,12.089)):g.b(0,w_,z,stride,w_+.116,h,'trim' if j==0 else 'stoneDoll','Band')
        for i in range(3):
            for k in (-1,1):
                if i==0 and k==-1:continue
                y=k*1.146;z=1.048+i*3.518
                window(g,y,.172,z,r,-1,1.151,.997)
                g.b(y,.263,z+2.285,1.544,.181,.192,'stoneDoll','Lintel')
                g.poly([(y-.096,z+2.149),(y+.096,z+2.149),(y+.143,z+2.518),(y-.143,z+2.518)],.218,.392,'trim','Keystone')
        g.b(-1.181,.132,1.679,1.494,.213,2.911,'tpGrille','Door')
        for k in range(2):
            for s in (-1,1):relief(g,-1.171+.31*s,.252,1.016+1.117*k,.47,.944,'tpBark',.039,.034)
        roundtop(g,-1.176,.226,3.076,.739,.597,.135,'windowGrey')
        arch(g,-1.174,.314,3.083,.739,.603,.153,.241,'stoneDoll' if j else 'trim',12)
        for s in (-1,1):g.b(-1.187+s*.814,.233,1.67,.142,.171,2.818,'stoneDoll','Jamb')
        g.b(-1.169,.436,.141,1.638,.571,.282,'step','Sill')
        tone(g,str(70-2*j),-1.165,.293,1.619,.153,'tpGold')
        railing(g.offset(1.137),3.04,.837)
        if j%2==0:hopper(g.offset(stride/2-.171),11.614,.184,.245,'ironInk',.177)
        h=g.offset(-stride*.5,0,pi/2)
        h.poly([(.078,12.188),(1.52,14.451),(4.213,15.048),(8.726,12.185)],0,stride,'slate','Slated mansard')
        g.b(0,-.834,13.334,1.662,1.683,1.887,'lead','Dormer')
        snap(g,'Sash 0',0,.082,12.568,(1.079,1,.627))
        if j%2==0:snap(g,'Red chimney',-stride/2,-3.643,13.017,(.797,.918,.854))
    camera(526,'Huntley Street • London stock',(178.719,-166.184,1.721),(157.935,-154.922,5.743),27)
    camera(527,'Chenies Mews • the covered return',(116.806,-126.146,1.669),(116.397,-142.21,4.766),21)
def streetside():
    group(K+'06 / Ridgmount Gardens • eastern corner')
    r=Random(820)
    for i in [42112133,42112132,42112131]:
        body(i,20.161,'brickHall')
        p=Polygon(WAYS[i]['xy']);x,y,X,Y=p.bounds
        block('Attic',x+1.457,X-1.519,y+1.587,Y-1.793,20.142,22.748,'slate')
        pairs=[((x,y),(X,y)),((X,Y),(x,Y))]
        if i==42112133:pairs.append(((x,Y),(x,y)))
        for a,b in pairs:
            f,w=line(a,b);n=round(w/3.153);d=w/n
            for z in (.976,4.173,4.526,15.783,19.823,20.137):f.b(0,.154,z,w,.38,.166,'trim','String')
            for j in range(n):
                u=(j+.5)*d-w/2;e=.569 if j%3==1 else .091
                if e>.43:
                    f.b(u,.311,9.991,d-.196,.57,19.673,'brickBaked','Bow')
                    for k in (0,1):f.b(u+(k-.5)*(d-.328),.612,9.996,.142,.167,19.572,'trim','Quoin')
                for k in range(5):
                    z=1.268+k*3.763
                    if j==n//2 and not k and i!=42112133:continue
                    for s in (-1,1):window(f,u+s*.681,e+.074,z,r,0 if k!=3 else -1,.799,1.057 if k<4 else .93)
                    if j%3==2 and k in (1,3):
                        f.b(u,.5,z-.301,d,.842,.219,'stoneDoll','Balcony')
                        for a1 in (-1,1):snap(f,'Iron guard',u+a1*d*.25,.938,z-.227,(d*.41,1,1))
                if j%3==1:snap(f,'Red chimney',u,-1.731,21.623)
                f.b(u,-.961,21.364,1.572,1.589,2.193,'slate','Roof light')
                snap(f,'Sash 0',u,-.147,20.493,(.841,1,.771))
            railing(f,w,1.016)
            if i==42112133 and n>6:streetname(f,'TORRINGTON PLACE','WC1',-8.211,3.958,.732)
    camera(528,'Huntley Street • Ridgmount Gardens',(238.522,-162.576,1.689),(255.676,-151.037,8.875),22)
    camera(529,'Chenies Mews • towards Torrington Place',(207.76,-126.191,1.686),(226.135,-129.128,4.891),26)
def paths():
    import campus_api as api
    p=[(235.617,-120.175),(235.549,-123.783),(234.488,-125.461),(231.813,-126.143),(222.686,-126.113),(212.146,-126.04),(201.951,-126.169),(182.349,-126.074),(162.145,-126.238),(151.768,-126.481),(126.552,-126.479),(120.612,-126.582),(118.357,-126.939),(117.141,-127.866),(116.389,-129.451),(116.511,-138.165),(116.538,-147.406),(116.562,-153.201),(116.471,-156.974),(115.548,-158.115),(113.279,-158.413),(108.366,-156.951),(103.148,-156.792),(89.796,-156.581),(81.168,-156.511),(72.571,-156.364)]
    route('Chenies Mews • Torrington Place to Huntley Street',[(x,y,1.64)for x,y in p])
    p=[(230.896,-158.13),(216.759,-158.02),(203.477,-157.941),(193.816,-157.912),(173.792,-157.452),(151.119,-157.291),(134.491,-157.041),(119.24,-156.961),(114.086,-156.908),(109.039,-156.88),(99.414,-156.772),(84.341,-156.581),(71.236,-156.344),(59.061,-156.19),(51.59,-156.007),(48.486,-155.979),(46.548,-154.65),(45.742,-151.261),(45.932,-145.641),(46.156,-134.392),(46.411,-124.247),(46.994,-114.461),(47.04,-106.516),(47.114,-101.74),(47.113,-100.071)]
    old=api.ROUTES.get('Grant Museum | University Street to the gallery')
    pts=[(x,y,1.643) for x,y in p]
    if old:pts+=old
    route('Huntley Street • Gordon Mansions to the Grant Museum',pts)
def build():
    pg_shell();pg_hall();front69();front98();terraces();streetside();paths()
