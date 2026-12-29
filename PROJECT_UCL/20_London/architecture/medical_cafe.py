"""Print Room Café. Fragment of the refurbished South Wing facing the South Quadrangle."""
from medical_lib import *
K=ZONE+'04 Print Room / '
M=.032
P=Face(67.32,-7.413,pi/2)
def furniture():
    f=Face(0,0)
    with kit('PR • chair'):
        for x in (-1,1):
            for s in (-1,1):
                f.rod((x*.23,s*.244,.019),(x*.18,s*.161,.438),.017,'ironInk',7)
            f.rod((x*.178,-.191,.296),(x*.209,-.26,.816),.016,'ironInk',7)
        f.b(0,0,.443,.434,.395,.056,'msBrown','Leather',.024)
        box('Stitched pad',(0,.231,.671),(.431,.056,.335),'msBrown',(-.139,0,0),.023)
        for j in range(12):
            x=(j-5.5)*.034
            f.b(x,0,.471,.029,.379,.011,'oakEspresso','Pleat',.003)
            f.rod((x,-.177,.509),(x,-.222,.836),.008,'oakEspresso',5)
    with kit('PR • bench'):
        f.b(0,0,.214,1.359,.782,.403,'oakEspresso','Plinth')
        f.b(0,.119,.446,1.346,.541,.179,'oakCoffee','Sofa seat',.032)
        f.b(0,-.264,.732,1.35,.192,.581,'oakCoffee','Upholstery',.039)
        for j in range(7):
            for k in range(3):
                x=(j-3)*.187;h=.614+.141*k
                if k%2:x+=.075
                boss(f,x,-.151,h,.018,.018,'oakEspresso',8)
                for s in (-1,1):f.rod((x,-.163,h),(x+s*.081,-.163,h+.064),.003,'oakEspresso',4)
    with kit('PR • cafe'):
        cyl('Coffee',f.p(0,0,.051),.038,.1,'wallIvory',16,.046)
        cyl('Crema',f.p(0,0,.102),.045,.004,'oakMid',16)
        for j in range(3):
            for side in (-1,1):
                a=.354*j
                sphere('Foam',(side*(.008+.002*j),-.012+j*.011,.105),(.009,.006,.001),'inkwhite',8,4)
        beam('Handle',(.042,0,.031),(.062,0,.052),.004,'sash')
        beam('Handle',(.062,0,.052),(.042,0,.085),.004,'sash')
        cyl('Saucer',(0,0,.011),.084,.012,'sash',16,.091)
    with kit('PR • table'):
        f.b(0,0,.744,.752,.759,.048,'oakLight','Timber table',.009)
        for i in range(6):f.b((i-2.5)*.125,0,.77,.123,.756,.008,('oakBoardA','oakLight','oakBoardC','oakBoardB','oakLight','oakBoardD')[i],'End grain')
        cyl('Base',(0,0,.023),.24,.044,'ironInk',19)
        cyl('Stanchion',(0,0,.384),.044,.717,'ironInk',11)
        cyl('Table support',(0,0,.682),.054,.081,'ironInk',11,.126)
    with kit('PR • baffle'):
        f.b(0,0,.053,1.228,1.011,.074,'ironInk','Dark raft')
        for j in range(14):f.b((j-6.5)*.091,0,-.017,.036,1.004,.085,'msBrown','Acoustic baffle')
        f.b(0,0,-.063,1.238,.027,.039,'ironInk','Join')
    with kit('PR • coffee art'):
        f.b(0,0,0,.788,.058,1.035,'ironInk','Frame',.007)
        f.b(0,.031,0,.719,.016,.969,'oakEspresso','Mount')
        boss(f,0,.048,.042,.272,.01,'oakMid',30)
        boss(f,0,.064,.042,.215,.012,'sash',26)
        boss(f,0,.076,.042,.197,.012,'oakCoffee',26)
        for j in range(5):
            for side in (-1,1):
                a=j*.052+.042
                f.rod((0,.087,.151-j*.046),(side*a*.625,.087,.125-j*.046),.013,'gCanvas',8)
                f.rod((side*a*.625,.087,.125-j*.046),(0,.087,.047-j*.046),.011,'gCanvas',8)
        tone(f,'P R I N T   R O O M',0,.057,-.358,.053,'gIvory')
def parquet():
    # Clipped in plan, each board is individual geometry.
    from shapely.geometry import Polygon,box as rect
    clip=rect(57.258,-17.978,67.271,-2.849)
    a=.146;b=a*6;r=Random(1974)
    for j in range(-91,92):
        for k in range(-10,11):
            x=62.28+j*sqrt(2)*a;y=-10.39+2*sqrt(2)*b*k
            # A herringbone pair repeats on lattice vectors (a,-a), (b,b).
            for row in (0,1):
                for s in (-1,1):
                    v=y+row*sqrt(2)*b
                    tmp=[]
                    for U,V in ((0,0),(b,0),(b,a),(0,a)):
                        xx=U if s>0 else b+V
                        yy=V if s>0 else U
                        tmp.append((x+(xx-yy)/sqrt(2),v+(xx+yy)/sqrt(2)))
                    if min(p[0]for p in tmp)>67.27 or max(p[0]for p in tmp)<57.26 or min(p[1]for p in tmp)>-2.85 or max(p[1]for p in tmp)<-17.98:continue
                    poly=Polygon(tmp).buffer(-.00079,join_style=2).intersection(clip)
                    if poly.is_empty or poly.area<.00005:continue
                    pts=list(poly.exterior.coords)[:-1]
                    if not poly.exterior.is_ccw:pts.reverse()
                    m=r.choice(('oakBoardA','oakBoardB','oakBoardC','oakBoardD','oakMid'))
                    mesh('Parquet',[(xx,yy,M+.002) for xx,yy in pts],[tuple(range(len(pts)))],m)
def entrance():
    group(K+'Glass lobby and threshold')
    block('Floor',57.212,67.374,-18.044,-2.799,-.112,M,'oakEspresso')
    block('Soffit',57.234,67.42,-18.044,-2.799,3.278,3.478,'ironInk')
    block('Party wall',57.146,57.284,-18.044,-2.742,.006,3.377,'plasterWhite')
    block('End wall',57.174,67.265,-18.086,-17.948,.006,3.339,'plasterWhite')
    block('End wall',57.214,67.305,-2.863,-2.724,.002,3.328,'plasterWhite')
    parquet()
    for s in (-1,1):
        x=57.35 if s<0 else 66.916
        f=Face(x,-10.361,-s*pi/2)
        if s<0: f.b(0,0,.458,15.121,.103,.831,'msBottle','Panelling')
        f.b(0,.083,.092,15.121,.106,.127,'ironInk','Skirting')
    p=Face(67.293,-10.406,pi/2)
    holes=[(u+.017,1.647,M,2.566) for u in (-1.121,2.956,4.628,6.295)]
    holes.extend([(a,1.429,.629,2.61)for a in (-6.081,-3.117,.688)])
    panel(p,15.202,M,3.438,holes,.383,-.18,'stockArlesey')
    for a in (-6.081,-3.117,.688):
        q=p.offset(a)
        grid(q,1.425,1.969,1.619,-.074,3,3,'wallIvory','clearPane')
        reveal(q,1.407,1.973,1.613,.03,'stoneChalk')
    # Re-open only the southern and northern lanes. Centre pane remains opaque at knee height.
    for u in (-1.104,4.645):
        f=p.offset(u);glazed(f,1.517,2.406,M,u>0,'ironInk')
        f.b(0,0,2.509,1.627,.126,.11,'ironInk','Transom')
    for u in (2.973,6.312):
        grid(p.offset(u),1.67,2.479,1.283,-.067,2,2,'sash','clearPane')
    # The public entrance at the north end, and a glazed return to the courtyard.
    for s in (-1,1):
        x=1.671*s+.006;f=P.offset(x,1.577)
        if s>0:
            glazed(f,1.453,2.313,M,True,'brushedMetal')
            f.b(0,.02,2.491,1.601,.022,.331,'clearPane','Transom')
        else:
            f.b(0,0,1.324,1.61,.018,2.608,'clearPane','Glass')
            f.b(0,.013,.506,1.609,.009,.915,'msLinen','Milky film')
        for z in (.338,2.271):
            for v in (-1,1):f.b(.716*v,.021,z,.135,.071,.072,'brushedMetal','Clamp')
    for x,w in ((-2.664,.447),(2.657,.439),(.006,1.737)):
        P.b(x,1.571,1.324,w,.02,2.608,'clearPane','Glazed screen')
        P.b(x,1.583,.487,w,.007,.914,'msLinen','Glazing film')
    for u in (-2.874,2.874):
        P.b(u,.791,1.336,.017,1.563,2.618,'clearPane','Side glass')
        P.b(u,.791,.501,.021,1.564,.939,'msLinen','Glazing film')
    for j in range(18):
        u=(j-8.5)*.308
        if abs(u-1.674)>.816:P.b(u,1.591,1.506,.043,.007,.045,'sash','Dots')
    P.b(0,.794,2.747,5.926,1.741,.207,'ironInk','Black header',.009)
    P.b(0,.768,.018,5.846,1.898,.065,'granite','Threshold')
    P.b(1.62,.729,.055,1.602,1.271,.019,'gCoir','Coir inset')
    for u in (-1.718,0,1.718):
        for a in (-1,1):
            P.b(u+a*.581,.801,2.629,.069,1.174,.064,'opalWarm','Square light')
            P.b(u,.801+a*.558,2.629,1.167,.063,.068,'opalWarm','Square light')
    P.b(0,1.681,2.728,2.177,.071,.267,'ironInk','Fascia')
    tone(P,'P R I N T   R O O M    /    C a f é',0,1.724,2.748,.103,'inkwhite')
def decor():
    group(K+'Banquettes and tables')
    p=Face(62.212,-2.90)
    p.b(0,.044,.48,9.757,.123,.939,'msBottle','Green timber dado')
    for j in range(98):p.b((j-48.5)*.098,.107,.501,.007,.016,.812,'gFern','Join')
    for i in range(6):snap(p,'PR • bench',(i-2.5)*1.381,.52,.039)
    for i in range(6):
        if i%2==1:snap(p,'PR • coffee art',(i-2.5)*1.461,.091,1.877)
        else:
            g=p.offset((i-2.5)*1.461)
            g.b(0,.091,1.877,.803,.067,1.049,'msBrown','Frame')
            g.b(0,.127,1.881,.72,.018,.963,('gScarlet','msMarine','oakMid')[i//2],'Poster')
            for k in range(5):g.rod((-.31,.148,1.448+k*.1),(.29,.148,1.856+k*.1),.013,'gSpine',6)
            tone(g,['CAFE','','MOKA','','BREW'][i],0,.168,1.818,.139,'sash')
    r=Random(2016)
    for x in (58.594,60.207,62.111,63.713,65.73):
        put('PR • table',x,-4.318,.034)
        put('PR • chair',x,-4.995,.035,pi+r.uniform(-.36,.41))
        if r.random()<.7:put('PR • cafe',x-.123,-4.376,.815)
    for x in (58.756,60.464,63.733,65.563):
        for j,y in enumerate((-7.579,-9.764)):
            put('PR • table',x,y,.034)
            a=.116*(j%2)
            for s in (-1,1):
                put('PR • chair',x+r.uniform(-.06,.06),y+s*.708,.036,(pi if s<0 else 0)+r.uniform(-.223,.252))
            if r.random()<.7:put('PR • cafe',x+.118,y+.133,.816)
            if j==0:
                box('Notebook',(x-.139,y-.117,.824),(.217,.292,.016),'wallIvory',r.uniform(-.202,.231))
                box('Ballpoint',(x-.074,y+.053,.839),(.174,.012,.013),'msMarine',.222)
    p=Face(57.438,-7.531,pi/2)
    p.b(0,.006,1.163,3.22,.21,2.289,'wallIvory','Sign recess')
    roundtop(p,0,.128,2.239,1.613,.749,.17,'wallIvory',27)
    arch(p,0,.214,2.243,1.591,.736,.061,.164,'concreteFine',25)
    for s,h,t in (('Welcome to',2.491,.118),('STUDENTS’ UNION UCL',2.298,.068),('PRINT ROOM',1.982,.272),('Café',1.683,.152)):
        tone(p,s,0,.148,h,t,'ironInk')
    p.b(0,.298,2.85,1.673,.111,.076,'msBrown','Picture light')
    p.b(0,.291,2.798,1.633,.067,.027,'opalWarm','Diffuser')
    area('Café • wall wash',p.p(0,.45,2.773),43,1.277,.126,p.p(0,.17,1.382))
    tone(p,'Book Swap',2.508,.063,2.33,.147,'ironInk')
    tone(p,'Take a book, leave a book',2.511,.064,2.135,.056,'ironInk')
    p.b(-2.363,.044,1.838,1.001,.064,1.629,'ironInk','Poster frame')
    p.b(-2.363,.083,1.838,.909,.018,1.554,'engMustard','Programme')
    tone(p,'ART',-2.361,.103,2.344,.298,'ucl')
    tone(p,'SOCIETY',-2.361,.106,2.092,.151,'ucl')
    for i in range(6):
        p.b(-2.344,.111,1.294+.103*i,.833,.011,.055,['ucl','msRose','gFern','msLagoon','engPeach','msMarine'][i],'Poster')
    for x in (2.13,2.88):p.b(x,.197,.823,.033,.333,1.607,'ironInk','Book rack')
    for i in range(4):
        p.b(2.503,.205,.174+.385*i,.77,.316,.031,'ironInk','Shelf')
        for j in range(12):p.l(2.219+j*.038,.224,.19+i*.385,.19+i*.385+r.uniform(.219,.294),.034,.192,r.choice(('oakDark','msRose','msLagoon','engMustard','sash')),'Book')
    for j in range(15):
        for i in range(8):put('PR • baffle',57.934+1.228*i,-17.452+j*1.006,3.197)
    for i,x in enumerate((58.842,60.705,63.859,65.788)):
        for j,y in enumerate((-4.15,-7.502,-9.854)):
            cyl('Wire',(x,y,2.858),.008,.564,'ironInk',6)
            cyl('Shade',(x,y,2.564),.176,.177,'ironInk',15,.067)
            cyl('Gold liner',(x,y,2.467),.157,.018,'opalWarm',15)
        area('Café • table pendants',(x,-7.553,2.407),94,1.037,5.998,color=(1,.728,.504))
    for j in (0,1):
        area('Café • glazing',(66.711,-5.551-j*5.341,1.908),102,1.953,1.612,(63.062,-5.891-j*5.288,.912),(.806,.881,1))
    area('Café • front sofa',(61.985,-4.213,2.597),82,6.571,.627,color=(1,.708,.449))
    for x in (59.12,63.886):
        box('Cassette',(x,-10.991,3.056),(.917,.849,.152),'ironInk')
        for j in range(12):box('Vent',(x-.373+j*.068,-10.989,2.978),(.027,.732,.026),'engSlate')
def counter():
    group(K+'Espresso counter')
    p=Face(61.379,-12.661,pi)
    p.b(0,0,.544,7.128,.928,1.018,'msBottle','Counter')
    for j in range(66):p.b((j-32.5)*.106,.479,.57,.076,.041,.893,'gFern','Reed')
    p.b(0,.021,1.082,7.172,1.03,.076,'wallIvory','Countertop',.008)
    for pos,s in ((-2.424,'Order'),(2.334,'Collect')):
        plaque(p,pos,.523,.755,.944,.292,s,.143,'oakEspresso','inkwhite')
        p.b(pos,.006,1.311,.487,.133,.376,'ironInk','Sales display')
        p.b(pos,.077,1.309,.449,.016,.337,'msCard','Screen')
        tone(p,'Welcome',pos,.089,1.349,.057,'inkwhite')
        for j in (-1,0,1):p.b(pos+j*.095,.091,1.246,.08,.005,.043,('msJade','msGarden','msRose')[j+1],'Touchscreen')
    # Warming case, pastries and service tongs.
    p.b(.68,.041,1.423,1.644,.542,.591,'clearPane','Pastry case')
    p.b(.68,.041,1.732,1.697,.573,.039,'brushedMetal','Lid')
    for s in (-1,1):p.b(.68+.801*s,.292,1.426,.044,.041,.598,'ironInk','Support')
    for j in range(2):
        z=1.137+j*.288
        p.b(.68,.046,z,1.627,.519,.027,'oakLight','Tray')
        for a in range(8):
            x=-.038+a*.207
            for b in (-1,1):
                for k in (-1,0,1):sphere('Pastry',p.p(x+.043*k,.128*b,z+.051),(.047,.037+.02*(k==0),.032),'gBiscuit',9,4)
    p.b(-.943,-.028,1.32,1.278,.599,.398,'brushedMetal','Coffee machine',.024)
    p.b(-.943,.281,1.379,1.167,.064,.149,'ironInk','Panel')
    for j in range(8):cyl('Espresso cup',p.p(-1.472+j*.155,0,1.564),.041,.097,'wallIvory',11,.046)
    for j in range(3):
        x=-1.344+j*.392
        boss(p,x,.346,1.391,.047,.047,'sash',10)
        cyl('Group head',p.p(x,.289,1.286),.033,.099,'ironInk',9)
        p.rod((x,.311,1.277),(x+.132,.423,1.277),.022,'ironInk')
    for j in range(3):
        x=-1.859+j*.105
        for k in range(8):cyl('Recycled cup',p.p(x,.269,1.176+.032*k),.039,.113,'gCanvas',9,.045)
    q=Face(62.059,-15.711,pi)
    q.b(0,0,1.639,9.463,.184,3.297,'msBottle','Tiled wall')
    for j in range(6):
        q.b((j-2.5)*1.48,.387,.576,1.471,.792,1.114,'oakDark','Back bar')
        q.b((j-2.5)*1.48,.387,1.151,1.481,.842,.044,'sash','Countertop')
    for i,title in enumerate(('COFFEE','TEA','BAKERY','LUNCH')):
        x=(i-1.5)*1.754
        q.b(x,.143,2.171,1.612,.128,1.293,'gCanvas','Menu')
        tone(q,title,x,.214,2.596,.144,'ironInk')
        menu=(('Espresso','Americano','Flat white','Latte','Cappuccino'),('English breakfast','Earl Grey','Peppermint','Chai latte','Green tea'),('Butter croissant','Pain au chocolat','Cinnamon bun','Banana bread','Chocolate brownie'),('Toasties','Soup of the day','Sandwiches','Wraps','Salad bowls'))
        q.b(x,.213,2.473,1.168,.011,.012,'msBrown','Menu rule')
        for j,dish in enumerate(menu[i]):
            tone(q,dish,x,.216,2.337-j*.149,.095,'msBrown')
        area('Print Room • menu',q.p(x,.693,2.831),16,1.294,.146,q.p(x,.189,2.096),(1,.836,.702))
    for j in range(2):
        x=59.57+3.671*j
        box('Lighting track',(x,-13.441,2.905),(3.478,.118,.105),'ironInk')
        box('Diffuser',(x,-13.452,2.837),(3.421,.073,.046),'opalWarm')
        area('Print Room • counter',(x,-13.36,2.779),148,2.743,1.676,(x,-13.361,1.226),color=(1,.802,.575))
    camera(598,'Print Room • coffee bar',(61.77,-9.116,1.673),(61.12,-12.948,1.479),17.35)
    camera(581,'Print Room • glass lobby and ivy',(76.954,-4.342,1.657),(67.53,-8.124,3.086),19)
    camera(582,'Print Room • after the 2025 refit',(62.897,-11.111,1.462),(60.224,-5.699,1.342),18)
    route('Print Room Café • South Quad to the counter',[at(79.395,-6.348),at(73.918,-6.192),at(70.113,-5.791),at(68.839,-5.742,M),at(67.373,-5.755,M),at(65.849,-5.796,M),at(63.119,-5.846,M),at(62.478,-5.941,M),at(62.195,-6.29,M),at(62.133,-6.921,M),at(62.119,-9.65,M),at(62.376,-10.726,M),at(63.286,-11.408,M),at(63.627,-11.547,M)])
def build():furniture();entrance();decor();counter()
