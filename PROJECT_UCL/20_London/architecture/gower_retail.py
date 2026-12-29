"""Retail interior study: an open route from Torrington Place through the café and shelves.
Display designs are original. The layouts, books and furniture are inferred.
"""
from gower_shared import *
from gower_bookshop import MAIN,MW,GOWER,GW,MALET,LW,P,ashlar
from campus_api import camera,route,area
R=Random(1959)
stock=['gApple','gIndigo','gRose','gSky','gDelft','gSun','gWine','gScarlet','gBottle','gBlack','gBiscuit','gApricot','gPeacock','gEnamel','gDusk','gCanvas','gIvory','gSpine']
# Original dust jackets, with pre-1920 literary titles and invented subject lines.
JACKETS=[
 ('gIndigo','gSun','THE DEEP','NORTH SEA'),('gScarlet','gIvory','THE CITY','URBAN ATLAS'),
 ('gDelft','gRose','FLORA','OF THE ISLES'),('gIvory','gBottle','GREECE','HOMER'),
 ('gSky','gBlack','LONDON','THE STREETS'),('gSun','gIndigo','PLATO','REPUBLIC'),
 ('gWine','gSky','DUBLINERS','JAMES JOYCE'),('gPeacock','gIvory','BLOOMSBURY','A HISTORY'),
 ('gIvory','gScarlet','THEATRE','EURIPIDES'),('gBottle','gSun','WILD WOOD','FIELD NOTES'),
 ('gBlack','gRose','NOCTURNE','A SONGBOOK'),('gRose','gWine','ROOMS','OF ONE CITY'),
 ('gApricot','gBlack','ODYSSEY','HOMER'),('gDusk','gSun','FIELDWORK','ARCHAEOLOGY'),
 ('gScarlet','gBlack','GOTHIC','ARCHITECTURE'),('gBlack','gSky','MOTION','PHYSICS'),
 ('gBottle','gIvory','THE GREEKS','ESSAYS'),('gScarlet','gIvory','VIRGIL','LATIN VERSE')]
def books():
    for i,(m,c,title,author) in enumerate(JACKETS):
        with prototype('Gower • cover %d'%i):
            g=Face(0,0)
            g.b(0,0,.129,.186,.038,.258,'gIvory','Page edges')
            for s in (-1,1):g.b(0,s*.021,.129,.191,.005,.261,m,'Bookcloth')
            g.b(-.093,0,.129,.011,.046,.261,m,'Spine')
            for u in (-.082,.082):g.b(u,.024,.129,.0016,.0013,.235,c,'Rule')
            for z in (.013,.243):g.b(0,.024,z,.163,.0013,.0017,c,'Rule')
            text(g,title,0,.025,.205,min(.024,.244/len(title)),c,'Printed title',.00035)
            text(g,author,0,.025,.042,.0126,c,'Author',.00028)
            if i%4==0:
                boss(g,.019,.026,.143,.032,.003,c,16)
                for j in range(4):
                    x=.069-j*.007
                    g.b(0,.026,.112-j*.009,x*2,.003,.004,c,'Tide')
            elif i%4==1:
                for j,h in enumerate([.05,.068,.109,.059,.087,.079,.051]):
                    g.b((j-3)*.018,.025,.071+h/2,.011,.002,h,c,'City')
            elif i%4==2:
                for j in range(7):
                    a=j*tau/7
                    g.poly([(0,.119),(.037*cos(a-.357),.119+.037*sin(a-.357)),(.051*cos(a),.119+.051*sin(a)),(.037*cos(a+.357),.119+.037*sin(a+.357))],.0245,.026,c,'Flower')
            else:
                for j in range(5):
                    g.poly([(-.064+j*.006,.07+j*.014),(0,.11+j*.014),(.064-j*.006,.07+j*.014),(0,.12+j*.014)],.025,.027,c,'Chevron')
    for i in range(11):
        library(i)
    for i in range(5):
        with prototype('Gower • table %d'%i):
            f=Face(0,0)
            for u in (-.9,.9):
                for t in (-.494,.494):
                    f.b(u,t,.428,.088,.088,.831,'oakEspresso','Leg')
                    f.b(u,t,.062,.098,.098,.1,'brass','Shoe')
            f.b(0,0,.179,1.85,1.032,.059,'oakCoffee','Stretchers')
            f.b(0,0,.721,1.912,1.033,.159,'oakEspresso','Apron')
            f.b(0,0,.82,2.028,1.197,.058,'oakCoffee','Parade table',.008)
            for t in (-.55,.55):
                f.b(0,t,.785,1.929,.019,.011,'brass','Inlay')
            for k in (-1,1):
                g=f.offset(0,0,0 if k==1 else pi)
                for j in range(7):
                    x=(j-3)*.267+R.uniform(-.016,.016)
                    key=R.randrange(16);m,c=JACKETS[key][:2];n=R.randint(3,8)
                    t=.369+R.uniform(-.041,.043)
                    stack(g.offset(x,t),.849,key,n)
                    if (j+i)%3:repeat(g,'cover %d'%key,x,.079,.85,.784)
                if i%2==0:
                    g.b(0,.043,1.238,.762,.067,.191,'gFascia','Book table sign')
                    g.b(0,.077,1.182,.656,.003,.004,'brass','Gilt rule')
                    text(g,('New fiction','The classics','In focus')[i//2],0,.084,1.252,.081,'gCanvas')
            if i%2==0:
                for s in (-1,1):f.rod((s*.279,0,.835),(s*.279,0,1.191),.017,'brass')
def stack(g,z,k,n):
    m=JACKETS[k][0]
    for j in range(n):
        f=g.offset(R.uniform(-.009,.009),R.uniform(-.006,.006),R.uniform(-.054,.054))
        if j==n-1:
            # A jacket lies flat with the printed face above the page block.
            instance('Gower • cover %d'%k,f.p(0,.13,z+.022+j*.039),(-pi/2,0,f.a),(1,.855,1))
        else:
            f.b(0,0,z+.018+j*.039,.186,.246,.034,'gCanvas','Closed page block')
            f.b(0,0,z+.036+j*.039,.191,.255,.006,m,'Book jacket')
            f.b(-.09,0,z+.019+j*.039,.016,.253,.038,m,'Spine')
def library(i):
    """Three shelf heights and paired classics runs. Front of unit t=0, depth 0.322 m."""
    rows=7 if i in (9,10) else 4 if i>=6 else 6
    pitch=.266 if i in (9,10) else .311
    oak='oakEspresso';h=rows*pitch+.181
    with prototype('Gower • case %d'%i):
        f=Face(0,0)
        f.b(0,-.295,h/2,.979,.034,h,oak,'Hardwood back')
        f.b(0,-.135,.058,.983,.26,.116,oak,'Skirting')
        for s in (-1,1):
            f.b(s*.496,-.154,h*.5,.042,.312,h,oak,'Stile')
            f.b(s*.496,.006,h*.5,.034,.013,h,'oakCoffee','Nosing')
        for z,w in ((.129,.039),(h-.05,.052),(h,.039)):
            f.b(0,-.129,z,1.047,.351,w,oak,'Cornice')
        for j in range(rows):
            z=.141+j*pitch
            f.b(0,-.119,z,.979,.285,.025,oak,'Shelf')
            f.b(0,.032,z,.969,.018,.017,'oakCoffee','Shelf bead')
            if j in (1,3):
                x=R.uniform(-.403,.403)
                f.b(x,.046,z-.02,.121,.006,.054,'gCanvas','Staff pick')
                f.b(x,.052,z-.021,.096,.002,.007,'gBlack','Rule')
            a=-.478
            show=R.randrange(17) if j%2==i%2 else -1
            pos=R.randint(0,13);n=0
            while a<.45:
                if show!=-1 and n==pos:
                    key=16+i-9 if i>=9 else show
                    repeat(f,'cover %d'%key,a+.091,-.038,z+.012,.823)
                    a+=.181;n+=1;continue
                w=R.uniform(.019,.047) if i<9 else .023
                m=R.choice(stock) if i<9 else ('gBottle' if i==9 else 'gScarlet')
                h0=R.uniform(.167,.271) if i<9 else .194
                d=R.uniform(.155,.212) if i<9 else .139
                t=R.uniform(-.056,-.015)
                if a+w>.478:break
                f.b(a+w/2,t-d/2,z+.013+h0/2,w-.0012,d,h0,m,'Book')
                if R.random()<.63 or i>=9:
                    f.b(a+w*.5,t+.0012,z+.013+h0*.76,w*.75,.0025,.01,'gIvory' if m not in ('gIvory','gSpine') else 'gBlack','Spine foil')
                if R.random()<.32 or i>=9:
                    f.b(a+w*.5,t+.0013,z+.05,w*.771,.0025,.022,'gCanvas','Spine ticket')
                a+=w;n+=1
        f.b(0,-.07,h+.107,1.021,.153,.185,'oakEspresso','Header')
        for s in (-1,1):
            f.b(0,.011,h+.11+s*.073,.96,.009,.005,'brass','Framing')
            f.b(s*.477,.011,h+.11,.005,.009,.143,'brass','Framing')
def bay(f,n,words,lo=False,classics=False):
    for j in range(n):
        g=f.offset((j-(n-1)/2)*1.049)
        i=(9+j%2) if classics else (R.randint(6,8) if lo else R.randrange(6))
        h=.181+(.266*7 if classics else .311*(4 if lo else 6))
        repeat(g,'case %d'%i,z=.03)
        text(g,words[j%len(words)],0,.022,.14+h,.063 if len(words[j%len(words)])<16 else .054,'gCanvas','Shelf category')
def window_books(f,width,key):
    n=int((width-.223)/.257)
    for i in range(n):
        x=(i-(n-1)*.5)*.257
        g=f.offset(x)
        for k in range(2):
            idx=(i*3+key+k*4)%16
            if k==0:
                repeat(g,'cover %d'%idx,0,-.313,.736,R.uniform(.85,1.148))
            else:
                h=.272+.07*sin(i*1.414)
                g.b(0,-.622,.735+h/2,.247,.28,h,'oakCoffee' if i%4 else 'gDelft','Window plinth')
                repeat(g,'cover %d'%idx,0,-.575,.736+h,1.164)
    for q in (-1,0,1):
        g=f.offset(q*width*.298,-.702)
        g.rod((0,0,2.163),(0,0,3.423),.005,'iron')
        index=(key+q+16)%16
        repeat(g,'cover %d'%index,z=1.515,scale=3.401)
        g.b(0,-.111,1.954,.716,.031,.941,'brass','Poster mount')
        repeat(g.offset(0,-.19,pi),'cover %d'%((index+5)%16),z=1.515,scale=3.401)
def board(f,word='Books'):
    for s in (-1,1):
        for x in (-.269,.269):
            f.rod((x,s*.287,.036),(x,0,1.118),.029,'oakEspresso')
        z=.612
        box('Pavement board',f.p(0,s*.136,z),(.568,.037,1.022),'oakCoffee',(-s*.254,0,f.a))
        box('Poster',f.p(0,s*.157,z),(.488,.014,.915),'gFascia',(-s*.254,0,f.a))
        g=f.offset(0,s*.178,0 if s==1 else pi)
        for h,t,size in [(1.,'W',.184),(.752,word,.124),(.579,'OF THE',.053),(.452,'MONTH',.083),(.267,'GOWER STREET',.036)]:
            v=-(h-z)*.26+.011
            text(g,t,0,v,h,size,'gCanvas','Board lettering')
        for h in (.343,.843):g.b(0,-(h-z)*.26+.013,h,.341,.009,.009,'brass','Board detail')
    f.rod((-.314,0,1.118),(.314,0,1.118),.021,'brass')
def vending(f):
    """Original rendering of the paperback dispenser seen in the 2025 shop photographs."""
    f.b(0,0,1.041,1.045,.667,2.019,'gEnamel','Penguin dispenser',.032)
    f.b(0,.344,.388,1.021,.042,.691,'gScarlet','Lower casing')
    f.b(0,.368,.439,.521,.033,.179,'iron','Collection slot')
    f.b(0,.341,1.352,.946,.043,1.221,'gBlack','Shelf cavity')
    for j in range(4):
        z=.773+j*.298
        f.b(0,.39,z,.921,.122,.027,'screenBlue','Illuminated shelf')
        for i in range(5):repeat(f,'cover %d'%((i+j*4)%16),(i-2)*.175,.399,z+.023,.82)
    f.b(0,.452,1.361,.959,.017,1.223,'clearPane','Vending glass')
    f.b(.437,.478,1.504,.339,.185,.763,'gCanvas','Terminal',.024)
    f.b(.437,.579,1.593,.261,.015,.453,'screenBlue','Display')
    f.b(.438,.583,1.231,.174,.041,.088,'iron','Terminal slot')
    text(f,'90',.437,.594,1.683,.098,'gDelft')
    text(f,'PAPERBACKS',.438,.595,1.528,.032,'gDelft')
    text(f,'Since 1935',0,.379,.192,.067,'gBlack')
def shopfit():
    group(DOLL+'06 • Publishing tables')
    topics=[['Fiction','New writing','Short stories','Modern classics'],['Science','Natural history','Mathematics','Physics'],['London','Architecture','Design','Photography'],['Biography','Essays','Poetry','Drama']]
    for x,y,a,k in [(262.488,-36.782,pi/2,0),(262.446,-44.387,pi/2,1),(262.431,-49.697,pi/2,2),(262.487,-30.39,pi/2,3),(262.758,-23.183,0,4),(268.752,-26.361,pi/2,2),(269.846,-36.585,pi/2,4),(269.73,-46.943,pi/2,1)]:
        instance('Gower • table %d'%k,(x,y,.026),a)
    f=Face(264.982,-40.802,-pi/2)
    f.b(0,-.351,.554,3.112,.726,1.012,'oakEspresso','Cash wrap')
    f.b(0,-.341,1.092,3.273,.937,.103,'oakMid','Counter',.01)
    f.b(0,.041,.847,3.029,.098,.021,'brass','Counter inlay')
    f.b(0,.09,.63,1.473,.047,.317,'gFascia','Customer service')
    text(f,'INFORMATION',0,.117,.633,.113)
    for s in (-1,1):
        f.b(s*.948,-.211,1.291,.047,.072,.266,'iron','Monitor stand')
        f.b(s*.948,-.217,1.479,.489,.057,.306,'iron','Monitor')
        f.b(s*.955,.018,1.212,.136,.115,.132,'brushedMetal','Terminal')
        stack(f.offset(s*.557,-.201),1.144,3 if s==1 else 10,4)
    group(DOLL+'07 • Browsing aisles')
    for i,y in enumerate([-19.382,-23.866,-28.852,-33.215,-36.878,-44.876,-48.715,-52.140]):
        for s in (-1,1):
            f=Face(262.511+s*.341,y,s*pi/2)
            if i in (0,1,3) or i==7:bay(f,2,topics[i%4],lo=i in (0,1,7))
    for i,(y,n) in enumerate([(-18.985,5),(-25.177,5),(-31.351,5),(-36.547,3),(-44.71,3),(-49.966,5)]):
        u=-(y+40.647)
        f=MAIN.offset(u,-1.343,pi)
        bay(f,n,topics[i%4],True)
    for x,y,a,n,j in [(266.125,-40.977,-pi/2,3,3),(266.115,-54.085,-pi/2,2,2),(273.356,-47.553,-pi/2,7,1),(273.453,-34.275,-pi/2,7,2),(270.978,-27.838,-pi/2,2,3),(273.316,-20.633,-pi/2,8,0),(266.479,-16.163,0,1,0),(270.214,-15.373,0,4,2),(270.054,-43.621,0,5,3),(270.144,-51.582,pi,5,3),(269.876,-38.61,pi,5,0)]:
        # Preserve the clear walk through the Malet Street door.
        if (x,y)==(266.479,-16.163):continue
        bay(Face(x,y,a),n,topics[j])
    for j,y in enumerate([-19.7,-23.83,-31.52,-34.712,-46.55,-49.688]):
        for s in [-1,1]:
            bay(Face(266.157+s*.339,y,s*pi/2),3,topics[j%4] if j!=3 else ['Classical libraries'],False,j==3)
    vending(Face(258.246,-37.048,pi/2))
    group(DOLL+'08 • Display windows')
    for i in (0,1,2,5):window_books(MAIN.offset((i-3.5)*MW/8),MW/8-.71,i*3)
    window_books(MALET.offset(LW/2-2.638),4.375,7)
    for i in (-1,1):
        board(MAIN.offset(i*5.132,.957,i*.128),'Books' if i==1 else 'Fiction')
        # Outdoor bargain trolleys occupy the flanking windows, leaving the entrance open.
        g=MAIN.offset(i*3.59,.431)
        for s in (-1,1):
            for y in (-.139,.139):boss(g,s*.774,y+.038,.094,.075,.042,'iron',8)
            g.b(s*.819,0,.642,.046,.435,1.041,'oakEspresso','Trolley end')
        g.b(0,-.182,.619,1.664,.078,1.022,'oakCoffee','Trolley back')
        for z in (.189,.501,.82):
            g.b(0,0,z,1.631,.391,.054,'oakCoffee','Trolley shelf')
            for j in range(30):
                h=R.uniform(.171,.281)
                g.b((j-14.5)*.051,.009,z+.023+h/2,.046,.211,h,R.choice(stock),'Paperback')
            g.b(0,.192,z+.072,1.651,.044,.087,'oakEspresso','Guardrail')
        g.b(0,-.107,1.156,1.613,.051,.149,'gBlack','Header')
        text(g,'SECONDHAND     BOOKS',0,-.075,1.151,.078)
def china():
    with prototype('Gower • cup'):
        f=Face(0,0)
        for z,r,h,b,m in ((.008,.082,.014,.088,'sash'),(.059,.031,.081,.047,'inkwhite'),(.101,.042,.003,.042,'oakCoffee')):
            cyl('Flat white',(0,0,z),r,h,m,12,b)
        ring(f,.049,0,.065,.027,.006,'sash',8)
        ring(f,.004,.004,.114,.004,.002,'gIvory',6)
    with prototype('Gower • chair'):
        f=Face(0,0)
        for s in (-1,1):
            for t in (-1,1):
                f.rod((s*.194,t*.179,0),(s*.159,t*.143,.437),.026,'oakCoffee',6)
            f.rod((s*.164,-.151,.422),(s*.18,-.216,.821),.023,'oakCoffee',6)
        f.b(0,0,.446,.433,.394,.063,'gCanvasGreen','Seat',.017)
        f.b(0,-.202,.746,.413,.048,.128,'oakMid','Chair back',.012)
        for z in (.511,.62):f.b(0,-.172,z,.329,.028,.028,'oakMid','Rail')
    with prototype('Gower • cafe table'):
        f=Face(0,0)
        for z,r,h,m in ((.035,.238,.042,'iron'),(.374,.039,.683,'iron'),(.737,.43,.063,'oakMid')):
            cyl('Café table',(0,0,z),r,h,m,20)
        repeat(f,'cup',.142,.134,.771)
        repeat(f,'cup',-.23,-.112,.771,.84)
        stack(f.offset(.067,-.19,.119),.768,7,1)
        for s in (-1,1):repeat(f,'chair',s*.648,0,0,1,-s*pi/2)
    with prototype('Gower • pendant'):
        f=Face(0,0)
        cyl('Cord',(0,0,.565),.009,.852,'iron',6)
        cyl('Canopy',(0,0,.974),.066,.045,'brass',8)
        cyl('Shade',(0,0,.137),.184,.181,'gBottle',20,.071)
        cyl('Gilt edge',(0,0,.059),.187,.024,'brass',20)
        cyl('Diffuser',(0,0,.043),.163,.016,'opalWarm',20)
        sphere('Bulb',(0,0,.026),(.049,.049,.073),'opalWarm',10,6)
def coffee():
    group(DOLL+'09 • Dillons coffee')
    china()
    for x,y,a in [(257.331,-57.493,.09),(257.734,-60.843,.127),(257.421,-63.61,.167),(261.3,-63.959,-.117),(266.711,-64.204,pi*.47)]:
        f=Face(x,y,a)
        repeat(f,'cafe table',z=.028)
        repeat(f,'pendant',z=2.489,scale=(1,1,1.18))
    for f,at in ((GOWER.offset(2.638-GW/2),(-1.336,-.409,.534,1.515)),(GOWER.offset(7.318-GW/2),())):
        for j,u in enumerate(at):
            g=f.offset(u,-.985,pi)
            cyl('Counter stool',g.p(0,0,.733),.18,.056,'oakMid',13)
            cyl('Leg',g.p(0,0,.374),.044,.714,'brass',9)
            cyl('Foot',g.p(0,0,.051),.176,.056,'iron',11)
            geo.torus('Foot rail',g.p(0,0,.246),.142,.011,'brass',13,5)
            if j!=1:repeat(g,'cup',0,.658,1.027)
    f=Face(265.823,-59.114,-pi/2)
    f.b(0,-.493,.565,6.349,.93,1.07,'gCanvasGreen','Coffee bar')
    f.b(0,.034,.081,6.432,.148,.119,'brass','Plinth')
    f.b(0,-.442,1.106,6.539,1.126,.092,'oakMid','Counter',.016)
    for i in range(59):f.b((i-29)*.107,.009,.594,.091,.105,.916,'gBottle','Fluting',.007)
    f.b(0,.072,.856,6.352,.046,.023,'brass','Rail')
    f.b(0,.061,.579,2.219,.079,.417,'gFascia','Signboard')
    text(f,'D I L L O N S',0,.111,.638,.165)
    text(f,'C O F F E E',0,.111,.491,.074)
    f.b(0,-3.121,1.845,7.318,.174,3.685,'gEnamel','Servery wall')
    f.b(0,-2.71,.57,7.318,.682,1.121,'oakMid','Service cabinet')
    f.b(0,-2.712,1.132,7.422,.783,.057,'stoneLime','Worktop')
    for m,word in enumerate(['COFFEE','TEA','CAKES']):
        x=(m-1)*1.456
        f.b(x,-2.95,2.387,1.359,.076,1.091,'gFascia','Menu')
        text(f,word,x,-2.908,2.739,.104,'gCanvas')
        for j,item in enumerate([['Espresso','Cappuccino','Flat white','Americano','Mocha'],['Earl Grey','Breakfast','Mint','Chamomile','Green tea'],['Carrot cake','Shortbread','Flapjack','Brownie','Croissant']][m]):
            text(f,item,x-.215,-2.903,2.552-j*.127,.058,'gCanvas')
            f.b(x+.235,-2.916,2.548-j*.127,.359,.012,.004,'gIvory','Rule')
        repeat(f,'pendant',x,-.322,2.327,scale=(1,1,1.359))
    for k in range(9):
        x=(k-4)*.473
        cyl('Coffee tin',f.p(x,-2.603,1.312),.095,.289,stock[k],12)
        cyl('Tin lid',f.p(x,-2.603,1.469),.099,.031,'brass',12)
    f.b(1.148,-.378,1.441,1.187,.691,.431,'brushedMetal','Espresso machine',.064)
    f.b(1.148,-.004,1.441,1.093,.089,.324,'gScarlet','Machine back',.018)
    f.b(1.148,-.377,1.681,1.257,.718,.066,'iron','Warming plate')
    for i in range(6):cyl('Cup',f.p(.706+i*.168,-.29,1.762),.043,.089,'sash',11,.052)
    for x in (1.943,2.289):
        cyl('Grinder',f.p(x,-.356,1.367),.131,.427,'iron',12)
        cyl('Coffee beans',f.p(x,-.356,1.691),.091,.229,'oakEspresso',12,.154)
        cyl('Grinder cap',f.p(x,-.356,1.813),.157,.038,'brass',12)
    for z in (1.173,1.378,1.613):
        f.b(-1.679,-.38,z,1.959,.741,.034,'brass' if z!=1.378 else 'clearPane','Pastry shelf')
        if z<1.61:
            for j in range(7):
                cyl('Cake',f.p(-2.445+j*.259,-.382,z+.091),.104,.134,R.choice(['gBiscuit','gApricot','oakDark']),12)
                cyl('Icing',f.p(-2.445+j*.259,-.382,z+.158),.102,.017,'gIvory',12)
    f.b(-1.679,-.014,1.391,1.934,.019,.426,'clearPane','Cabinet glass')
    for x in (-2.639,-1.679,-.719):f.b(x,-.016,1.387,.023,.031,.424,'brass','Cabinet stile')
    for j in range(5):repeat(f,'cup',-2.481+.274*j,-.313,1.638)
    for j in range(4):
        g=f.offset(-3.023+j*.758,-2.428)
        for z in (1.691,):
            g.b(0,0,z,.667,.327,.057,'oakMid','Café shelf')
            cyl('Pot',g.p(0,0,z+.115),.102,.177,'terracotta',9,.127)
            for k in range(7):
                a=k*2.399
                g.rod((0,0,z+.183),(.173*cos(a),.159*sin(a),z+.325+.079*sin(k)),.047,'leaf2' if k%2 else 'leaf3',5,.005)
    # Low drift of reading tables beneath the ceiling pendants.
    for x,y in ((262.993,-56.82),(262.74,-61.692)):
        g=Face(x,y,.063)
        repeat(g,'cafe table',z=.028)
        repeat(g,'pendant',z=2.489,scale=(1,1,1.18))
    for x,y,a in [(256.358,-64.729,.125),(258.278,-55.683,.317),(262.775,-55.715,.43),(268.434,-65.807,-.21)]:
        g=Face(x,y,a)
        cyl('Herb planter',g.p(0,0,.283),.228,.518,'terracotta',10,.307)
        cyl('Soil',g.p(0,0,.545),.284,.02,'mortar',10)
        for i in range(26):
            k=i*2.395
            v=R.uniform(.192,.48);h=R.uniform(.938,1.548)
            f1=g.offset(0,0,k)
            f1.rod((0,0,.526),(v,0,h),.009,'leaf1',4)
            vs=[f1.p(v*.39,0,.714),f1.p(v*.764,.075,h*.681+.188),f1.p(v,0,h),f1.p(v*.764,-.075,h*.681+.188),f1.p(v*.79,0,h*.718+.232)]
            mesh('Leaf',vs,[(j,(j+1)%4,4) for j in range(4)],R.choice(['leaf1','leaf2','leaf3']),True)
def lining():
    group(DOLL+'05 • Reading room floor and soffit')
    # Short, alternating oak boards on the public floor. Extrapolate only to the rear wall.
    for i in range(286):
        y=-66.796+i*.183
        x0=256.227+.0282*(y+40.646)+.19
        x1=266.14 if -55.97<y<-52.15 or -43.17<y<-39.12 else 269.31 if -62.26<y<-58.865 else 271.31 if -29.96<y<-25.6 else 273.322
        if y> -14.915 or y< -66.367:x1=269.193
        x=x0
        while x<x1-.016:
            d=min(R.uniform(1.687,3.489),x1-x)
            box('Oak floorboard',(x+d/2,y,.025),(d-.003,.181,.009),R.choice(['oakBoardA','oakBoardB','oakBoardC','oakBoardD','oakBoardA','oakBoardD']));x+=d
    # Structural posts and ceiling T-bars frame the longer views.
    for y in (-18.332,-27.765,-33.078,-38.599,-42.754,-47.505,-54.447,-61.785,-65.431):
        x1=266.236 if -56<y<-52 or -43<y<-39 else 269.314 if -62.26<y<-58.88 else 271.271 if -29.93<y<-25.664 else 273.518
        x0=256.227+.0282*(y+40.646)+.435
        box('Beam',((x1+x0)/2,y,3.557),(x1-x0,.29,.251),'wallIvory')
        for x in (259.188,263.672,268.551,271.617):
            if x>x1-.25:continue
            cyl('Recessed light',(x,y,3.425),.119,.021,'brushedMetal',10)
            cyl('Diffuser',(x,y,3.408),.103,.016,'opalWarm',10)
    for x in (257.994,260.337,262.621,264.973):
        box('Light rail',(x,-40.976,3.627),(.063,51.51,.081),'ironInk')
        for i in range(25):
            y=-64.934+2.024*i
            cyl('Track light',(x,y,3.483),.071,.19,'iron',9)
            cyl('Track LED',(x,y,3.382),.066,.022,'opalWarm',11)
    for x,y in [(262.512,-18.171),(262.52,-26.506),(262.52,-33.756),(262.52,-38.562),(262.52,-42.742),(262.52,-47.487),(262.52,-54.342),(269.738,-26.942),(269.738,-34.967),(269.738,-49.351)]:
        box('Pillar',(x,y,1.845),(.329,.352,3.652),'gWine')
        for z,s,m in ((.114,.378,'oakEspresso'),(2.639,.39,'brass'),(3.287,.435,'wallIvory'),(3.407,.517,'wallIvory')):
            box('Capital',(x,y,z),(s,s,.082),m)
        for a in (0,pi):
            g=Face(x,y,a)
            cyl('Uplighter',g.p(.257,0,2.744),.072,.137,'gIvory',8,.155)
            cyl('Uplighter',g.p(.257,0,2.814),.151,.009,'opalWarm',8)
    for y in (-63.773,-58.507,-53.106,-47.245,-40.941,-35.235,-29.739,-23.897,-17.953):
        area('Shop • ambient',(260.348,y,3.282),165,5.424,4.883,color=(1,.822,.634))
        if y not in (-53.106,-40.941):
            area('Shop • counter',(266.023 if y<-56 else 269.33,y,3.287),151,4.774,4.835,color=(1,.875,.685))
    for j in (0,1,2,5):
        g=MAIN.offset((j-3.5)*MW/8)
        area('Window • books',g.p(0,-.532,2.714),57,1.076,4.301,color=(1,.781,.576))
    for x,y,word,a in [(260.217,-53.998,'DILLONS   COFFEE',0),(260.167,-32.088,'F I C T I O N',pi),(260.485,-23.233,'M A L E T   S T.',pi),(264.017,-40.665,'B O O K S',-pi/2)]:
        g=Face(x,y,a)
        for u in (-.77,.77):g.rod((u,0,2.89),(u,0,3.655),.009,'iron')
        g.b(0,0,2.727,1.95,.082,.36,'gFascia','Hanging board')
        for s in (0,pi):
            h=g.offset(0,0,s)
            text(h,word,0,.048,2.728,.127,'gCanvas')
            for n in (-1,1):h.b(0,.043,2.728+n*.141,1.866,.011,.007,'brass','Sign edge')
def frontage():
    group(DOLL+'10 • Pavement and railings')
    # Convert the former Dillons railing design to bowed panels with diamonds.
    for f,w,s in [(GOWER,GW,1),(MALET,LW,-1)]:
        base=f.offset(s*(11.93-w*.5),.83)
        base.b(0,0,.129,4.601,.144,.221,'stoneDoll','Area kerb')
        for j in range(4):
            x=(j-1.5)*1.45
            base.rod((x,0,.177),(x,0,1.508),.027,'iron')
            for k in (-1,1):
                base.rod((x,0,1.301),(x+k*.102,.012,1.56),.017,'iron')
            base.rod((x,0,1.46),(x,0,1.676),.061,'iron',5,.006)
        for j in (-1,0,1):
            g=base.offset(j*1.45)
            for z in (.296,.44,1.112):g.b(0,0,z,1.444,.041,.042,'iron','Rail')
            for d in (.128,.233,.331,.43,.531,.648):
                for t in (-1,1):
                    g.rod((t*d,0,.313),(-t*d,.012,1.126),.012,'iron')
            for t in (-1,1):
                ring(g,t*.427,0,.917,.179,.014,'iron',11)
                ring(g,t*.428,0,.562,.174,.013,'iron',11)
        for j in range(4):
            g=f.offset(s*(w*.5-.002),.88-(j*.224));g.b(0,0,.694,.039,.041,1.34,'iron','Return')
    for f,x,w in ((GOWER,-GW/2-.491,1.276),(MALET,LW/2+.47,1.31),(MAIN,MW/2+.437,1.124),(MAIN,-MW/2-.393,1.116)):
        ashlar(f.offset(x),w,.02,3.631)
    # OSM node 6786606590. Schematic wayfinding diagrams drawn as geometry.
    g=Face(250.828,-60.997,-pi/2)
    g.b(0,0,1.017,.646,.143,2.054,'gFascia','Legible London')
    g.b(0,0,2.096,.646,.147,.109,'gSun','Yellow cap')
    for a in (0,pi):
        f=g.offset(0,0,a)
        text(f,'Bloomsbury',0,.076,1.86,.078)
        text(f,'Torrington Place',0,.077,1.729,.049)
        f.b(0,.077,1.133,.559,.014,.909,'gDusk','Map')
        for j in range(5):
            f.b((j-2)*.107,.086,1.126,.019,.012,.834,'gIvory','Street')
        for j in range(6):f.b(0,.086,1.126+(j-2.5)*.143,.534,.012,.011,'gIvory','Street')
        f.b(.05,.088,1.23,.152,.011,.118,'gApple','Square')
        boss(f,0,.119,1.076,.035,.031,'gSun',10)
        text(f,'Gower Street',0,.077,.55,.062)
def views():
    camera(177,'Waterstones • arrival',(258.617,-40.628,1.648),(264.04,-45.221,1.546),22)
    camera(178,'Aisle • London and Architecture',(260.592,-27.742,1.644),(261.64,-20.377,1.446),23)
    camera(179,'Fiction • new writing',(261.232,-45.688,1.603),(262.554,-44.206,1.053),34)
    camera(180,'Dillons • coffee at the bookshop',(259.137,-64.996,1.649),(265.855,-58.941,1.606),24)
    camera(181,'Street light • looking out',(262.086,-42.194,1.671),(256.664,-40.557,1.424),24)
    camera(182,'Jackets • window browsing',(253.908,-48.119,1.52),(256.773,-49.884,1.371),30)
    camera(183,'Malet Street • classics',(264.076,-34.053,1.663),(265.573,-34.702,1.476),26)
    def path(title,xy):
        route(title,[(x,y,1.655) for x,y in xy])
    path('Waterstones • Gower Street to Dillons coffee',[(269.763,-69.622),(260.313,-69.604),(256.753,-69.373),(254.784,-68.55),(253.135,-66.338),(252.979,-63.226),(253.207,-54.719),(253.609,-45.423),(253.91,-42.257),(254.532,-41.12),(255.592,-40.648),(257.57,-40.701),(258.97,-40.787),(259.78,-41.191),(260.049,-42.222),(260.075,-52.908),(260.19,-55.445),(260.709,-57.781),(261.617,-58.749),(262.916,-59.336),(264.79,-59.208)])
    path('Dillons • through the Gower Street shop door',[(270.161,-69.925),(266.098,-69.754),(264.991,-69.065),(264.701,-67.965),(264.678,-65.47),(264.643,-63.005),(264.611,-61.374),(264.249,-60.343),(263.303,-59.935),(261.552,-59.723),(260.393,-58.529),(260.173,-56.124),(260.23,-53.57)])
    path('Waterstones • new writing to Malet Street',[(260.256,-53.567),(260.348,-46.213),(260.294,-40.631),(260.583,-35.185),(260.543,-30.196),(260.531,-24.616),(260.743,-22.164),(261.148,-21.442),(261.959,-21.223),(264.006,-21.225),(264.483,-20.84),(264.648,-18.54),(265.148,-17.496),(265.456,-16.753),(265.475,-16.011),(265.475,-13.639),(265.474,-11.717)])
def build():
    R.seed(1959)
    books();lining();shopfit();coffee();frontage();forecourt();views()

def forecourt():
    """Fill the three metres between the street contractor's flags and the building line."""
    group(DOLL+'11 • Private pavement')
    f=MAIN.offset(0,.0)
    # Street module flag edge is x=252.08 + 0.028 (y+76.098).
    # A stone threshold sits above the bedding but below the oak interior floor.
    f.b(0,1.465,-.017,52.372,3.401,.041,'mortar','Bedding')
    for i in range(5):
        a=-26.142
        while a<26.178:
            k=min(R.uniform(.748,1.083),26.183-a)
            if k<.025:break
            f.b(a+k/2,2.844-.651*i,-.017,k-.005,.646,.054,R.choice(['paving1','paving2','paving3','paving4','paving5']),'York stone',.003)
            a+=k
    f.b(0,.042,.011,50.24,.194,.015,'granite','Threshold channel')
    for a in (-1,1):
        f.b(a*24.32,.321,.012,1.321,.25,.023,'iron','Drain')
        for j in range(31):f.b(a*24.32+(j-15)*.042,.321,.024,.014,.213,.006,'lead','Drain bar')
    f=MALET.offset(1.986,-.061)
    f.b(0,1.767,-.019,21.542,4.096,.043,'mortar','Malet bedding')
    for i in range(5):
        for j in range(26):
            f.b((j-12.5)*.825,.15+i*.771,-.016,.819,.765,.055,R.choice(['paving1','paving2','paving4','paving5']),'Return paving',.003)
