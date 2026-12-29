"""University Street to Maple Street. Two period landmarks at opposite ends of the crossing."""
from ramsay_parts import *
from gower_shared import lamp as lantern
from wings import hipped
E=PRE+'07 University Street and The Court / '
def pub_kits():
    f=Face(0,0)
    with kit('RH • topiary'):
        f.b(0,.102,.104,.913,.243,.213,'oakMid','Trough')
        for s in (-1,1):f.b(s*.389,.227,.092,.028,.028,.191,'ironInk','Hoop')
        f.b(0,.112,.339,.89,.251,.283,'leaf3','Privet',.048)
        r=Random(77)
        for j in range(73):
            sphere('Hedge',f.p(r.uniform(-.42,.42),r.choice((.219,.115)),r.uniform(.251,.488)),(.064,.061,.062),'leaf'+str(1+j%4),4,3)
    with kit('RH • pub bench'):
        for x in (-.573,.573):
            for s in (-1,1):
                f.rod((x,s*.209,.759),(x,-s*.404,.052),.026,'rhSteel',7)
                f.rod((x,s*.464,.051),(x,s*.401,.413),.033,'rhSteel',7)
                f.b(x,.005,.333,.043,.919,.069,'rhSteel','Tie')
        for j in range(4):f.b(0,(j-1.5)*.128,.761,1.487,.124,.054,'oakMid','Table slat',.003)
        for s in (-1,1):
            for j in range(2):f.b(0,s*(.337+.097*j),.434,1.487,.094,.049,'oakMid','Seat slat',.003)
        f.rod((-.575,0,.213),(.575,0,.213),.029,'rhSteel',7)
    with kit('RH • acanthus'):
        f.b(0,.069,0,.179,.117,.278,'stoneRim','Console')
        for s in (-1,0,1):
            f.rod((s*.034,.117,-.144),(s*.068,.167,.086),.013,'stoneMaple',6,.031)
            boss(f,s*.069,.201,.066,.043,.062,'stoneRim',8)
    with kit('RH • shell'):
        f.b(0,.099,0,.234,.202,.326,'ironInk','Console')
        for s in (-1,1):
            ring(f,s*.096,.231,.152,.052,.018,'rhDark',12)
            f.rod((.139*s,.204,.183),(.356*s,.192,.038),.019,'ironInk',7,.051)
            f.rod((.356*s,.192,.038),(.479*s,.183,.031),.048,'ironInk',7,.032)
        f.b(0,.228,.034,.109,.072,.248,'rhDark','Acanthus')
        boss(f,0,.284,.004,.045,.043,'rhCopper',9)
def pub_upper(f,w,n):
    for h,d,b in ((3.817,.118,.139),(6.311,.125,.186),(6.476,.108,.213),(6.946,.113,.142),(9.157,.157,.134),(9.447,.406,.146),(9.701,.161,.219),(9.798,.059,.281),(9.904,.097,.307),(11.923,.151,.183),(12.137,.229,.246),(12.284,.094,.251),(12.389,.15,.291)):
        f.b(0,b*.5,h,w+b, b+.041,d,'stoneMaple','Portland cornice')
    for i,(z,h) in enumerate(((5.142,1.949),(8.037,1.783),(10.974,1.547))):
        for j in range(n):
            x=(w-1.027)*((j+.5)/n-.5)
            if n==2:x*=.778
            a=f.offset(x);width=1.115 if i==0 else 1.091 if i==1 else 1.
            grid(a,width,h,z,.103,1,2,'sash',('windowGrey','windowDorm','windowBed','windowTeal','windowDorm')[int((i*j+1+j+3*i)%5)],.061,.042,.061)
            reveal(a,width,h,z,.108,'stoneRim',.089)
            relief(a,0,.183,z,width+.241,h+.158,'stoneMaple',.052,.089,'Inner moulding')
            a.b(0,.131,z+h*.5+.116,width+.348,.257,.082,'stoneMaple','Architrave')
            a.b(0,.139,z+h*.5+.181,width+.429,.285,.043,'stoneRim','Drip')
            if not i:
                a.b(0,.061,6.711,width+.071,.099,.334,'stoneMaple','Panel')
                relief(a,0,.123,6.711,width,.307,'stoneRim',.043,.053,'Plaster')
                for s in (-1,1):snap(a,'RH • acanthus',s*(width/2+.194),.081,6.716)
                snap(a,'RH • topiary',0,.196,3.923)
def pub_shop(f,w,n,side):
    k=w/n
    f.b(0,.096,.424,w,.193,.784,'ironInk','Pub joinery')
    for j in range(n):
        x=(j+.5)*k-w/2
        q=f.offset(x)
        if side and j==0:
            grid(q,k-.317,2.064,1.298,.268,2,1,'rhDark','clearPane')
            for s in (-1,1):barrel(q,.116*s,.31,1.219,.067,.672,'brass')
            lantern(q,0,.351,2.846)
        else:
            grid(q,k-.247,1.584,1.612,.241,2 if side else 1,1,'rhDark','clearPane')
            grid(q,k-.249,.372,2.569,.249,5,1,'ironInk','windowGrey',.028,.019)
            for z,d,h,m in ((.448,.283,.637,'oakEspresso'),(.791,.381,.115,'oakMid'),(.184,.329,.087,'rhDark'),(.907,.312,.052,'brass')):
                q.b(0,d*.5,z,k-.136,d,h,m,'Sill')
            relief(q,0,.194,.478,k-.586,.433,'oakMid',.046,.053,'Fielding')
        for u in (-k*.5,k*.5) if j==0 else (k*.5,):
            for z,d,h,b in ((1.389,.294,2.691,.194),(.324,.351,.409,.263),(2.711,.331,.331,.257),(2.916,.374,.14,.327)):
                q.b(u,d*.5,z,b,d,h,'rhDark','Pilaster')
            snap(q,'RH • shell',u,.21,3.912)
            for x in range(-2,3):q.b(u+.034*x,.339,2.711,.019,.029,.243,'ironInk','Flute')
    for h,d,b,m in ((2.859,.218,.286,'ironInk'),(3.386,.957,.273,'rhDark'),(2.971,.058,.352,'ironInk'),(3.782,.058,.351,'ironInk'),(3.837,.052,.391,'rhDark'),(3.903,.087,.449,'ironInk')):
        f.b(0,b*.5,h,w+.066,b,d,m,'Fascia')
    tone(f,'THE COURT',.197 if side else 0,.296,3.37,.523 if side else .439,'rhWhite')
    for i in range(3 if side else 2):
        x=(i-(1. if side else .5))*2.361
        f.rod((x,.219,3.853),(x,.661,3.696),.019,'rhSteel')
        cyl('Picture light',f.p(x,.661,3.662),.079,.152,'ironInk',8,.057)
        cyl('Lamp',f.p(x,.661,3.586),.063,.01,'opalFlax',8)
def court():
    group(E+'The Court • Maple Street')
    pub_kits()
    a,b,c,d=WAYS[294886275]['xy']
    q,w=line(c,d);p,l=line(d,a)
    e=q.p(w/2-1.33,0,0)[:2];f=p.p(-l/2+1.33,0,0)[:2]
    bar_inner(q,p,(a,b,c,e,f))
    prism('Pub • upper rooms',(a,b,c,d),3.914,12.394,'stockMaple')
    pub_upper(q,w,8);pub_upper(p,l,2)
    pub_shop(q.offset(-.665),w-1.33,6,True)
    pub_shop(p.offset(.665),l-1.33,3,False)
    j,k=line(e,f)
    j.b(0,.061,3.176,k,.151,1.581,'ironInk','Corner door')
    grid(j,k-.457,2.143,1.208,.169,2,1,'oakEspresso','clearPane',.111,.088)
    for s in (-1,1):
        barrel(j,.137*s,.247,1.172,.073,.511,'brass')
        relief(j,s*.357,.231,.539,.508,.522,'oakMid',.051,.044,'Lower panels')
        j.b(s*(k/2-.049),.181,1.622,.209,.293,3.176,'rhDark','Pier')
    grid(j,k-.311,.483,2.566,.194,4,2,'rhDark','windowBed',.031,.027)
    for z,h,d in ((2.935,.128,.353),(3.399,.841,.311),(3.862,.112,.442)):j.b(0,d*.5,z,k+.413,d,h,'rhDark','Corner fascia')
    lantern(j,0,.411,2.683)
    streetname(q,'MAPLE STREET','W1',w/2-.537,4.738,.172,1.151)
    # Sign at right angles to Tottenham Court Road.
    k=p.offset(-l/2+.46)
    k.rod((0,.092,6.76),(0,1.277,6.76),.032,'ironInk',8)
    k.rod((0,.092,6.381),(0,.863,6.75),.025,'ironInk',8)
    for y in (.317,1.101):k.rod((0,y,6.763),(0,y,6.431),.017,'ironInk')
    for s in (-1,1):
        a=k.offset(0,.706,s*H)
        plaque(a,0,.041,5.778,.984,1.368,'THE COURT',.134,'rhInk','inkwhite','FITZROVIA')
        relief(a,0,.048,5.778,1.023,1.432,'iron',.046,.05)
    j=q.offset(0,-.913)
    j.poly([(-3.481,12.259),(3.481,12.259),(3.481,12.676),(0,13.276),(-3.481,12.676)],-.162,.057,'stoneRim','Pediment')
    for s in (-1,1):j.rod((0,.071,13.276),(3.516*s,.071,12.66),.066,'stoneMaple',6)
    hipped(q.offset(0,-.978),w-1.477,4.244,12.242,.986,1.438,'lead')
    hopper(q.offset(-w/2+.273),11.865,3.963,.104)
    for i in range(5):snap(q,'RH • pub bench',-3.718+i*2.019,.807,.061)
    for u in (-5.196,5.716):snap(q,'RH • barrel',u,.756,.059,(.882,.882,1.173))
    a=q.offset(5.764,.921,-.523)
    a.b(0,0,.697,.657,.076,1.157,'rhDark','A board')
    plaque(a,0,.048,.763,.582,.684,'HUNGRY?',.096,'rhAmber','ironInk','THE COURT')
    for x in (-.273,.273):
        for s in (-1,1):a.rod((x,0,1.268),(x,s*.248,.056),.025,'oakMid',6)
    front,d=line((25.374,-282.32),(20.047,-281.837))
    skydeck('Shop • adjoining pub',294886274,-.177,12.428,'stockHouse')
    grid(front,4.797,2.57,1.572,.164,4,1,'rhDark','clearPane')
    front.b(0,.091,3.412,d,.238,.947,'sash','Shop fascia')
    tone(front,'SUB',-.534,.24,3.439,.646,'rhAmber')
    tone(front,'WAY',.619,.24,3.439,.646,'rhMesh')
    for i in range(3):
        z=5.357+i*2.674
        for j in (-1,1):
            a=front.offset(j*1.116)
            grid(a,1.323,1.672,z,.089,2,1,'sash','windowGrey' if j==1 else 'windowDorm')
            reveal(a,1.323,1.672,z,.079,'stockTruffle',.066,True)
    hopper(front.offset(d*.5-.086),11.982,3.947)
    camera(766,'The Court • Maple Street',(42.597,-278.341,1.736),(30.388,-287.943,5.414),18.777)
    camera(767,'The Court • the corner tavern',(36.083,-279.296,1.694),(30.109,-285.42,3.424),20.692)

def rayne():
    group(E+'Rayne Building • 5 University Street')
    a,b,c,d,e,g,h,i=WAYS[248989218]['xy']
    f,w=line(g,h)
    A=f.offset(-w/2)
    # Deep-set door to the 1970s building. Red brick spans all four ribbon windows.
    recess=[A.p(u,t,0)[:2] for u,t in ((.393,0),(.393,-1.776),(8.491,-1.776),(8.491,0))]
    prism('Ground floor',[a,b,c,d,e,g]+recess+[h,i],-.241,3.738,'brickTubbs')
    skydeck('Rayne Institute',248989218,3.738,20.317,'brickTubbs')
    f.b(20.931,.314,11.562,5.433,.627,23.155,'brickTubbs','Projecting stair tower')
    f.b(20.931,.314,23.196,5.581,.704,.119,'lead','Stair coping')
    f.b(20.931,-8.422,21.787,6.354,16.859,3.401,'brickTubbs','Roof plant enclosure')
    for s in (-1,1):f.b(20.931,-8.422+s*8.201,22.132,3.714,.492,2.121,'rhGalv','Plant louvre')
    for i in range(5):
        cyl('Extraction',f.p(11.12-i*3.122,-5.121,21.676),.418,2.532,'rhGalv',14,.308)
        cyl('Skirt',f.p(11.12-i*3.122,-5.121,22.865),.451,.076,'lead',14)
    # The second from top strip is only half as high in the Survey of London elevation.
    for j,(z,v) in enumerate(((5.953,1.979),(9.799,1.948),(13.667,.817),(17.509,1.989))):
        for j2,(q,length,n) in enumerate(((A.offset(21.163),41.674,27),(line(c,d)[0],44.926,29))):
            for s in (-1,1):q.b(0,.103,z+s*(v/2+.061),length+.039,.217,.131,'rhDark','Lintel')
            for k in range(n):
                u=(k+.5)*length/n-length/2
                o=q.offset(u)
                material=('windowGrey','windowDorm','windowTeal','windowGrey','windowDorm','windowBed','glowRoom','windowGrey','windowDorm')[int((k+k*j*2+j*3)%9)]
                grid(o,length/n,v,z,.094,1,1,'ironInk',material,.045,wt=.061)
                if j!=2 and (k*2+j)%9 in (1,2,5):
                    h=.487+.271*((k+j*2)%4)
                    o.b(0,.091,z+v*.458-h/2,length/n-.127,.012,h,'rhSand'if k%3==2 else 'rhMist','Sun blind')
                    o.b(0,.114,z+v*.458-h,length/n-.119,.033,.047,'rhDark','Blind rail')
                if j!=2 and (k+7*j)%12==2:
                    o.b(0,.163,z+.349,length/n,.063,.074,'rhSteel','Opening light')
                    for s in (-1,1):o.rod((s*.704,.129,z+.963),(s*.704,.44,z+.315),.034,'rhSteel',6)
                    o.b(0,.416,z+.318,length/n,.061,.062,'rhSteel','Ventilator')
                    mesh('Tilt sash',[o.p(x,t,z+h)for x,t,h in ((-.69,.129,.963),(.69,.129,.963),(.69,.418,.318),(-.69,.418,.318))],[(0,1,2,3)],'windowTeal')
    A.b(21.135,.129,3.733,41.45,.317,.288,'rhDark','Transom')
    for j in range(20):
        q=A.offset(10.611+1.569*(j+.5))
        grid(q,1.573,3.438,1.859,.117,1,1,'rhSteel','windowDorm',.047)
        q.b(0,.193,.719,1.579,.072,.06,'rhDark','Meeting rail')
        q.b(0,.192,.379,1.478,.046,.599,'rhDusk','Spandrel')
        if j%4 in (2,3):q.b(0,.133,3.089,1.466,.026,.739,'rhMist','Blind')
    t=A.offset(4.436,-1.642)
    t.b(0,.112,.035,8.511,3.489,.113,'rhTablet','Porch')
    for x in (-2.427,2.427):
        grid(t.offset(x),3.031,3.357,1.843,.149,2,1,'ironInk','windowDorm')
    grid(t,1.804,2.427,1.317,.151,2,1,'ironInk','windowTeal')
    for s in (-1,1):barrel(t,.123*s,.167,1.117,.053,.652,'brass')
    grid(t,1.804,.96,3.034,.161,2,1,'ironInk','windowDorm')
    t.b(0,1.236,3.239,8.097,2.044,.443,'ironInk','Hood')
    t.b(0,2.287,3.243,8.123,.097,.489,'rhDark','Front fascia')
    tone(t,'T H E    R A Y N E    I N S T I T U T E',0,2.352,3.238,.278,'sash')
    for x in (-2.651,0,2.651):sinklamp(*t.p(x,1.649,3.012),.11)
    plaque(A,9.44,.076,1.913,1.097,.383,'Rayne Building',.113,'rhInk','inkwhite','5 University Street')
    A.b(9.44,.076,2.251,1.097,.041,.257,'rhBlue','UCL banner')
    tone(A,'UCL',9.734,.139,2.246,.221,'inkwhite')
    A.b(4.31,.982,.068,1.823,1.268,.011,'ironInk','Door mat')
    for x in (.826,7.771):
        walllight(A,x,.036,2.584)
        cyl('Post',A.p(x,.368,.594),.076,1.072,'rhSteel',9)
    for x in (4.664,6.307):patina(A,x,19.679,.046)
    for j in range(8):
        q=A.offset(16.631+j*.928,1.247,H)
        snap(q,'SQ • rack',0,0,.056)
        if j%3!=0:snap(q,'SQ • bicycle'+str(j%2),0,-.123,.067)
    camera(768,'Rayne Building • University Street',(33.721,-191.738,1.645),(48.136,-207.059,8.462),15.676)
    camera(769,'Rayne Institute • 1970s porch',(41.573,-196.931,1.704),(48.331,-201.367,2.317),20.876)
def build():
    court();rayne()
def bar_inner(f,k,p):
    """Three-dimensional set glimpsed from both street elevations. The public walk stays outdoors."""
    a,b,c,e,h=p
    prism('Bar • oak floor',p,-.187,.147,'oakMid')
    prism('Bar • ceiling',p,2.885,3.921,'rhInk')
    for p,q in ((a,b),(b,c)):
        j,w=line(p,q)
        j.b(0,0,1.554,w,.238,3.073,'oakEspresso','Party wall')
    # Back bar shelving and brass rails.
    f.b(-.081,-5.846,1.598,12.464,.344,2.674,'rhBottle','Bar back')
    f.b(.316,-4.32,.639,9.538,.697,1.037,'oakMid','Counter')
    f.b(.316,-4.32,1.194,9.729,.827,.082,'oakCoffee','Bar top',.021)
    f.rod((-4.368,-3.759,.352),(5.106,-3.759,.352),.032,'brass')
    for x in range(-4,6):
        relief(f,x,-3.96,.701,.914,.708,'oakCoffee',.041,.044)
        f.rod((x,-3.763,.352),(x,-3.993,.341),.019,'brass',7)
    for x in range(-5,5,2):
        for z in (1.364,1.847,2.298):
            f.b(x,-5.518,z,1.863,.379,.064,'oakMid','Display shelf')
            f.b(x,-5.467,z+.061,1.758,.085,.038,'opalWarm','Strip light')
            for y in range(8):
                u=x+(y-3.5)*.199;m=('rhBottle','rhAmber','rhBlue','rhCopper','rhMesh')[int((x*7+y*3+z*5)%5)]
                cyl('Bottle',f.p(u,-5.404,z+.157),.064,.251,m,6,.061)
                cyl('Neck',f.p(u,-5.404,z+.309),.027,.119,m,6)
                cyl('Printed label',f.p(u,-5.404,z+.138),.066,.081,'rhCurd',6)
        f.rod((x+.975,-5.356,.291),(x+.975,-5.356,2.798),.038,'brass',7)
        # Pendants, pumps, round stools.
        for d in (-4.452,-1.337):
            f.rod((x,d,2.876),(x,d,2.189),.013,'ironInk',5)
            cyl('Shade',f.p(x,d,2.192),.243,.263,'rhCopper',13,.072)
            sphere('Pendant',f.p(x,d,2.04),.078,'opalWarm',9,5)
        for i in range(3):
            u=x+.242*i
            f.rod((u,-4.384,1.248),(u,-4.386,1.789),.047,'brass',7)
            boss(f,u,-4.261,1.71,.09,.082,('rhWhite','rhCoral','rhTeal')[i],10)
        for i in (-1,1):
            u=x+i*.339
            cyl('Pedestal',f.p(u,-3.462,.547),.055,.792,'rhSteel',7)
            cyl('Upholstery',f.p(u,-3.462,.943),.23,.124,'rhBottle',12)
        cyl('Table column',f.p(x,-1.216,.519),.056,.761,'brass',9)
        cyl('Table',f.p(x,-1.216,.88),.422,.046,'oakMid',12)
        for s in (-1,1):snap(f.offset(x+s*.587,-1.216,-s*H),'RH • chair rhBottle',0,0,.148)
    for x in (-3.611,.263,4.439):
        area('The Court • bar',f.p(x,-2.879,2.643),183,3.271,3.862,color=(1,.612,.334))
    for i in range(3):
        q=k.offset(.665+(i-1)*1.597)
        q.b(0,-.876,.73,1.457,.68,.193,'rhBottle','Upholstery')
        q.b(0,-.627,.956,1.457,.097,.663,'rhBottle','Back')
        q.b(0,-1.429,.927,1.296,.692,.068,'oakMid','Table')
        for s in (-1,1):q.rod((s*.453,-1.429,.141),(s*.453,-1.429,.933),.031,'brass',6)

