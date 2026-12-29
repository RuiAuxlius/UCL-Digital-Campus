"""20 Bedford Way: three-level Newsam Library, concourse, cafe and student bar.
See Learn.md for the date of references and assumed internal separations.
"""
from learn_parts import *
import ioe_arch as io
from ioe_arch import L4
import learn_food as food
import learn_institute as bar

F=Frame();A=Frame(z=L4);B=Frame(z=.064);C=Frame(z=7.696)
WELLS=((317.353,205.833,3.557,3.764),(324.296,205.762,3.594,3.977),(331.802,205.617,3.671,3.919))
PALETTE=dict(bwClaret='86242B',bwViridian='164347',bwShutter='A8A49A',bwCopper='805443',bwSlab='AAA697',bwAluminium='ADB1AF',bwIron='27282A',
    bwGraphite='313035',bwWalnut='805940',bwColour='B94B3A',bwTweed='B05739',bwAvocado='48623C',bwWool='4C696D',
    bwOlive='3F922F',bwGreen='71C64D',bwFir='29783E',bwLight='EAF5D5',bwPavement='847368',
    bwCaramel='D39658',bwSeat='AE8354',bwBeech='D4AE7E',bwFloor='8C8376',bwLinoleum='545354',
    bwUmber='735E4B',bwOcean='204757',bwHoney='F1BB3F',bwMerlot='842B37',bwSoot='3A3436',bwArc='FFF6F2',
    bwPine='1B573F',bwDoor='2D5363',bwLilac='B39498',bwTangerine='C96938',bwPale='E5C394',bwRibbon='62798F',
    bwBlack='17191E',bwCanvas='D3C9AE',bwTrim='4D453B',bwSky='74AEC6',bwPewter='929187',bwBottle='15423C',
    bwGrape='601D25',bwLime='857E31',bwGlass='DCE7E1',bwLeaf='627643',bwDark='312925',bwTuft='3A605F')
def layer(title):io.edu(title)

def prepare():
    # Keep legacy structural elements except the former narrow ramp, placeholder
    # seating and the opaque centre of the bar's surveyed south wing.
    def adapted(fn):
        def emit(ways):
            affected={557159363,557159368,557159369,557159370}
            selected={k:dict(w,**{'building:levels':'0.5'}) if k in affected else w for k,w in ways.items()}
            bar.ways={k:ways[k]for k in affected}
            return fn(selected)
        return emit
    def shell(mod):
        class Builder:
            def __getattr__(self,key):return getattr(mod,key)
            def prism(self,n,p,*par,**kw):
                if any(p is w['xy'] for w in bar.ways.values()):return
                return mod.prism(n,p,*par,**kw)
        return Builder()
    replace_during(io,'ioe_build',ioe_spine=adapted)
    def concrete(fn):
        def piece(n,x,y,z,w,d,h,m,*a,**kw):
            if m=='concreteFine' and n not in ('Emergency tread',):m='bwShutter'
            return fn(n,x,y,z,w,d,h,m,*a,**kw)
        return piece
    replace_during(io,'ioe_spine',g=shell,b=concrete)
    def seats(mod):
        class Builder:
            def __getattr__(self,k):return getattr(mod,k)
            def instance(self,n,loc,*a,**kw):
                if loc[0]<370 and (n=='IOE • shell chair' or n=='Institute • trailing ivy'):return
                return mod.instance(n,loc,*a,**kw)
        return Builder()
    replace_during(io,'edu_foyer',flat=skip('Plaza steps','Inclined approach','Entrance terrace'),b=skip('Plaza plinth'),
        fitted_table=lambda f:lambda *a,**k:None,rail=lambda f:lambda *a,**k:None,g=seats)
    def shelf(fn):
        def one(x,y,z,*a,**kw):
            if z==L4 and x<309:return
            if z<1 and (x<310 or x>334):return
            return fn(x,y,z,*a,**kw)
        return one
    def roof(fn):
        def make(z,t,holes,m):
            if z>10:holes=[(x-w/2,y-d/2,x+w/2,y+d/2)for x,y,w,d in WELLS]
            return fn(z,t,holes,m)
        return make
    def light(fn):
        def one(x,y,z,*a):
            if x<307:
                for u,v,w,d in WELLS:fn(u,v,z,w,d,1.848)
        return one
    replace_during(io,'ioe_library',stack=shelf,library_floor=roof,pyramid=light)

def features():
    layer('07 • Cast frame / wet joints, soffits and panels')
    f=F
    # Bronze closure strips, exposed slab offsets and repeated shutter ties.
    for l,r,y in ((247.29,258.82,232.05),(295.05,306.72,231.51),(343.19,354.7,231.463),(390.85,402.137,231.17)):
        x=(l+r)/2
        for s in (-1,1):
            for j in range(9):
                z=2.127+j*3.262
                f.b(x+s*.314,y+.216,z,.053,.039,3.222,'bwTrim','Spine of vertical slot')
                for q in(1.468,4.669):
                    for dy in(-.966,.966):
                        f.rod((x+s*q,y+.211,z+dy),(x+s*q,y+.226,z+dy),.028,'stFlint','Tie hole',7)
            f.b(x+s*5.348,y+.253,16.583,.061,.084,32.849,'bwSlab','Reveal')
        f.b(x,y+.249,33.612,r-l,.231,.091,'bwPewter','Coping')
        for s in(-1,1):
            f.b(x+s*2.755,236.506,6.814,1.164,.104,6.743,'bwSlab','Shuttered flank')
    for x,X in ((258.82,295.05),(306.72,343.19),(354.7,390.85)):
        y=235.939 if x>350 else 236.229
        n=round((X-x)/1.365);pitch=(X-x)/n
        for j in range(5):
            z=7.749+3.633*j
            v=y if j<3 else y-2.509
            for i in range(n):
                u=x+(i+.5)*pitch
                f.b(u,v+.163,z+.571,pitch-.024,.027,.046,'bwPewter','Drained sill')
                f.b(u,v+.164,z+2.189,pitch-.046,.032,.033,'bwBlack','Transom cap')
                if (i*7+j)%5==1:
                    f.b(u,v+.091,z+2.743,pitch-.127,.018,.131,'bwRibbon','Roller shadow')
            f.b((x+X)*.5,v+.247,z+3.403,X-x,.042,.036,'bwIron','Dark line')
            f.b((x+X)*.5,v+.215,z+3.372,X-x,.1,.028,'bwAluminium','Panel drip')
    a=F.sub(372.374,233.51,.081,pi)
    for j in(-1,1):
        x=1.689*j
        for z in (.875,1.369):
            for k in range(8):a.b(x+j*.158*k,-.066,z,.074,.021,.041,'stSnow','Glass markings')
        a.b(3.171*j,-.111,1.517,.204,.079,2.952,'bwIron','Door portal')
        a.b(3.377*j,-.163,1.526,.166,.129,.471,'bwTrim','Bronze return')
    for i in range(6):
        x=(i-2.5)*1.286
        a.b(x,-1.436,3.271,.107,2.401,.057,'bwPewter','Soffit rib')
        a.b(x,-1.436,3.237,.077,2.328,.019,'opalWarm','Strip')
    layer('07 • Public hall / bench, signal, wall')
    a=A
    for p in (357.126,361.211,368.938,376.018,385.452):
        a.b(p,211.524,3.393,.279,4.792,.169,'bwSlab','Spine beam')
    # Slim beam and laminated handrail caps follow every actual rise.
    for x1,y1,x2,y2,z,Z,w,d in ((372.374,228.333,372.374,219.317,.062,L4,4.048,1.642),
             (319.292,204.164,330.184,204.164,.064,L4,2.565,1.922),
             (330.184,208.267,319.292,208.267,L4,7.696,2.565,1.922)):
        u=F.sub(x1,y1,z,atan2(y2-y1,x2-x1))
        r=(hypot(x1-x2,y1-y2)-d)*.5;h=(Z-z)*.5
        for a1,a2,z1,z2 in ((0,r,0,h),(r,r+d,h,h),(r+d,r*2+d,h,2*h)):
            u.bar((a1,0,z1-.151),(a2,0,z2-.151),w-.056,.217,'bwSlab','Flight soffit')
            for s in(-1,1):
                y=w*.503*s
                u.bar((a1,y,z1+.756),(a2,y,z2+.756),.031,.031,'stSnow','Lower rail')
                u.bar((a1,y,z1+.254),(a2,y,z2+.254),.037,.037,'stSnow','Kick rail')
                u.bar((a1,y+s*.069,z1+.19),(a2,y+s*.069,z2+.19),.041,.061,'bwBeech','Timber bead')
                for k in range(5):
                    v=k*.2
                    u.c(a1+v*(a2-a1),y,z1+v*(z2-z1)+.227,.037,.061,'stSteel','Boss',8)
    for x in (370.257,374.488):
        for k in range(5):
            a.b(x,219.813+k*1.861,.748,.028,.198,.218,'bwDoor','Stair plate')
    for x in (357.153,363.409,368.612,376.345,382.558,388.583):
        for y in(218.715,226.579):
            for z in (.162,3.539,4.018,7.538):
                f.c(x,y,z,.326,.046,'bwSlab','Cast ring',16)
    # Original abstracts on the open seating wall. No artwork has been scanned.
    for k in range(3):
        a=A.sub(377.606+3.801*k,214.267,1.737,pi)
        a.b(0,0,0,3.361,.143,3.398,'stSalt','Recessed wall')
        a.b(0,-.101,.226,2.31,.062,1.228,'bwWalnut','Frame')
        a.b(0,-.14,.22,2.265,.025,1.167,'stIvory','Mount')
        a.b(0,-.162,.234,2.016,.024,.954,('bwOcean','bwMerlot','bwTweed')[k],'Paper')
        for j in range(11):
            x=(j-5)*.171
            a.bar((x,-.186,-.117),(x+.093,-.186,.591),.009,.037+sin(k+j)*.018,'bwPale','Line print')
            a.rod((x,-.191,.233+.259*sin(j*.561+k)),(x,-.201,.233+.259*sin(j*.561+k)),.061,'stSnow','Spot',9)


def study_kit():
    layer('10 • Newsam / group pods A–G')
    f=Frame()
    # Width, capacity, bay type. A has a wider threshold and a movable seat.
    for tag,w,d in (('quiet',1.357,1.708),('group',2.512,2.278),('wide',2.773,2.364)):
        with g.prototype('Newsam | pod '+tag):
            m='bwWool'if tag!='quiet'else'bwTweed'
            f.b(0,d*.5,.027,w,d,.054,'bwLinoleum','Floor')
            f.b(0,d*.5,2.481,w+.023,d+.023,.132,m,'Canopy',r=.024)
            f.b(0,d-.048,1.253,w,.093,2.457,m,'Upholstered shell')
            for s in (-1,1):
                f.b(s*(w*.5-.056),d*.5,1.246,.104,d,2.464,m,'Side')
                f.b(s*(w*.5-.132),d*.5,1.39,.048,d-.119,1.891,'stLinen','Felt lining',r=.018)
                f.b(s*(w*.5-.068),-.031,1.174,.142,.081,2.331,'bwBeech','Edge',r=.012)
            f.b(0,d-.11,1.434,w-.227,.044,1.952,'stSalt','Panel')
            f.b(0,0,2.278,w,.089,.313,'bwBlack','Transom')
            f.b(0,d*.5,2.397,w*.591,.138,.035,'bwArc','Luminaire')
            if tag=='quiet':
                f.b(0,d-.517,.787,w-.212,.731,.055,'bwBeech','Desk')
                f.b(0,d-.274,.901,.317,.067,.152,'bwIron','Power')
                f.b(-.107,d-.41,1.075,.284,.136,.156,'bwPewter','Stand')
                f.b(-.107,d-.36,1.232,.509,.076,.299,'bwBlack','Monitor')
                f.b(-.107,d-.403,1.232,.459,.012,.268,'bwOcean','Screen')
                f.b(-.107,d-.423,1.218,.307,.007,.019,'stSalt','Prompt')
                f.place('IOE • shell chair',.0,.545,.059,pi)
            else:
                f.b(0,1.297,.761,.762,1.241,.051,'bwBeech','Table',r=.021)
                f.c(0,1.286,.374,.062,.734,'stSteel','Pedestal')
                f.c(0,1.286,.074,.298,.042,'bwIron','Base',12)
                for s in(-1,1):
                    for j in range(2):f.place('IOE • shell chair',s*.72,.923+j*.622,.056,-s*pi/2)
                f.b(0,d-.186,1.529,1.063,.087,.621,'bwBlack','Monitor')
                f.b(0,d-.236,1.529,.987,.014,.532,'bwDoor','Screen')
                for j in range(5):
                    t=tau*j/5;u=.306*sin(t);v=1.529+.123*cos(t)
                    f.rod((u,d-.261,v),(u,d-.274,v),.071,'bwHoney' if j%2 else 'bwSky','Graphic',9)
                gap=1.262 if tag=='wide' else 1.131
                for s in(-1,1):
                    f.curtain(s*(gap+w)*.25,.018,(w-gap)*.5,.069,2.144,1,'bwIron')
                    for z in(1.038,1.459):f.b(s*(gap+w)*.25,-.013,z,(w-gap)*.446,.014,.022,'stIvory','Frit')
    for i,(x,y,t) in enumerate(((298.935,202.374,'wide'),(301.178,202.379,'quiet'),(302.685,202.376,'quiet'),(304.189,202.378,'quiet'),
                     (306.293,202.374,'group'),(314.761,202.054,'group'),(317.571,202.046,'group'))):
        a=A.sub(x,y,.006)
        a.place('Newsam | pod '+t,0,0,0)
        a.text('Study pod   '+chr(65+i),0,-.066,2.291,.119,'stSalt')
        a.light('Newsam • pod',(0,.999,2.277),25 if t!='quiet' else 12,1.136,.792,None,(1,.922,.841))
    for i in range(5):
        with g.prototype('Newsam | book '+str(i)):
            m=('bwTangerine','bwHoney','bwWool','bwMerlot','bwOcean')[i]
            f.b(0,0,.116,.192,.023,.231,m,'Binding',r=.004)
            f.b(0,-.014,.186,.151,.005,.032,'stIvory','Title')
            f.rod((-.029,-.022,.116),(-.029,-.025,.116),.03,'bwPale','Sun',12)
            f.section([(-.084,.019),(-.049,.093),(.001,.066),(.044,.105),(.086,.051),(.086,.019)],-.028,-.016,('stPine','bwTweed','bwOcean')[i%3],'Hills')
            f.b(0,-.033,.016,.092,.004,.005,'stSnow','Author')

def children():
    layer('11 • Children’s Book Corner / groups')
    f=A
    for j,x in enumerate((299.979,305.239)):
        # Glazed rooms opening towards the book corner. Pillars retained.
        a=f.sub(x,209.061)
        door=1.265 if not j else -1.272
        for s in (-1,1):
            a.b(s*2.581,2.913,1.601,.096,5.824,3.202,'stIvory','Division')
            lo,hi=(-2.589,door-.711) if s<0 else (door+.711,2.589)
            a.curtain((lo+hi)/2,0,hi-lo,.035,3.117,2,'bwPewter')
            a.b((lo+hi)*.5,-.016,1.183,hi-lo,.023,.134,'bwDoor','Frit')
        a.sub(door,0).glazeddoor(1.291,2.213,'bwPewter')
        a.b(door,0,2.721,1.426,.131,.937,'bwBeech','Lining')
        a.text('Group study   '+str(j+1),door,-.085,2.727,.127,'stInk')
        a.b(0,3.686,.743,3.358,1.314,.051,'bwBeech','Group table')
        for x1 in(-1.214,1.214):
            for y1 in(3.27,4.05):a.b(x1,y1,.349,.071,.073,.709,'bwIron','Leg')
        for s in(-1,1):
            for k in range(4):a.place('IOE • shell chair',(k-1.5)*.769,3.686+s*1.089,.019,pi if s<0 else 0)
        a.b(0,5.887,1.697,3.379,.081,1.529,'stSnow','Board')
        a.b(0,5.806,1.734,1.731,.093,.976,'stInk','Monitor')
        a.b(0,5.743,1.734,1.632,.021,.893,'bwDoor','Display')
        a.text('IOE   /   Library',-.248,5.719,1.918,.117,'stIvory')
        a.text('Group study   '+str(j+1),-.342,5.713,1.744,.081,'stSnow')
        a.b(-.214,5.714,1.836,.868,.006,.009,'bwHoney','Rule')
        for k in range(3):a.b(-.393+.017*k,5.711,1.614-k*.044,.521+.034*k,.009,.013,'stSalt','Legend')
        for k in range(5):
            x=.333+k*.077
            a.b(x,5.713,1.735,.069,.018,.469-.05*(k%2),('bwHoney','bwPale','bwTweed','stSalt','bwWool')[k],'Books')
            for h in(1.844,1.89):a.b(x,5.695,h,.043,.008,.012,'bwOcean','Spine')
        a.light('Newsam • room',(0,3.282,2.957),83,3.323,2.94)
    a=f.sub(311.814,214.464)
    a.b(0,.419,1.762,7.386,.119,2.936,'bwOcean','Story wall')
    a.text('Children’s Book Corner',0,.348,2.287,.278,'stIvory')
    for u in(-1.961,1.789):
        q=a.sub(u,0)
        q.b(0,.211,.644,3.433,.131,1.284,'stOak','Back')
        for s in(-1,1):q.b(s*1.697,0,.636,.051,.536,1.254,'bwBeech','End')
        for j in range(4):
            q.b(0,.063,.327*j+.133,3.416,.426,.046,'bwBeech','Shelf')
            q.b(0,-.136,.327*j+.187,3.421,.033,.072,'bwCaramel','Rail')
            for k in range(13):q.place('Newsam | book '+str((k+3*j)%5),(k-6)*.247,-.042,.327*j+.159)
    a.c(.106,-1.573,.017,1.588,.029,'bwTangerine','Story rug',26)
    for k in range(4):
        t=pi*(.089+.275*k)
        a.c(1.343*cos(t),-1.107-1.227*sin(t),.226,.346,.411,('bwWool','bwMerlot','bwHoney','bwTuft')[k],'Seat',13,.368)
    a.b(.11,-1.117,.462,1.398,.764,.048,'bwBeech','Story table',r=.019)
    for s in(-1,1):a.c(.509*s,-1.127,.239,.043,.434,'bwIron','Support',8)
    a.light('Newsam • corner',(0,-2.023,3.236),154,4.811,1.926,None,(1,.941,.869))
    # Book and periodical cabinets with movable carriage controls on L3.
    layer('12 • Level 3 / mobile journals')
    f=B
    for i in range(7):
        x=298.565+i*.944+(1.528 if i>=4 else 0)
        for j in range(4):f.place('IoA • binding run '+str((i+j)%4),x,204.191+.964*j,.102,pi/2)
        f.b(x,205.589,.082,.727,3.935,.139,'bwPewter','Mobile plinth')
        f.b(x,203.647,1.264,.662,.081,2.373,'bwPewter','Sheet steel')
        f.b(x,203.598,1.958,.45,.038,.427,'stPaper','Index')
        f.text('J   '+str(i+1),x,203.568,1.984,.092,'bwBlack')
        f.rod((x,203.581,1.146),(x,203.427,1.146),.053,'bwIron','Hub',10)
        for j in range(3):
            u=x+.167*cos(tau*j/3);h=1.146+.167*sin(tau*j/3)
            f.rod((x,203.48,1.146),(u,203.46,h),.017,'bwIron','Crank',8)
            f.rod((u,203.478,h),(u,203.369,h),.023,'bwBlack','Handle',8)
    for y in (203.843,206.994):f.b(302.613,y,.012,9.736,.103,.023,'stSteel','Rail')
    for z in(.091,.255):
        f.b(306.137,208.139,z,.477,.154,.061,'stSteel','Brake')

def entrance():
    layer('13 • Newsam / foyer and collections')
    q=A.sub(351.747,212.178,0,pi/2)
    for s in(-1,1):
        q.b(.934*s,-.549,.571,.187,1.187,1.142,'stSalt','Borrowing gate',r=.027)
        q.b(.934*s,-.547,1.151,.206,1.213,.081,'bwDoor','Cap')
        q.b(.934*s,-.91,1.203,.167,.271,.026,'bwIron','Panel')
        q.b(.934*s,-.912,1.219,.153,.23,.011,'bwGreen','Status')
        q.b(1.547*s,.063,.126,.361,.366,.254,'stPewter','Frame foot')
        q.b(.757*s,.071,.764,.034,.619,.587,'clearPane','Glass return')
    q.b(0,-.168,2.626,2.621,.081,.349,'bwOcean','Welcome desk')
    q.text('Welcome to IOE Library',0,-.217,2.625,.151,'stSnow')
    for k in range(4):
        x=334.664+1.721*k
        a=A.sub(x,214.034)
        a.b(0,-.173,1.066,.584,.354,.048,'bwDoor','Borrowing tray',r=.013)
        a.b(0,.45,1.821,1.013,.083,.593,'bwOcean','ID')
        a.text('Borrow  /  Return',0,.396,1.832,.089,'stSalt')
    for i,x in enumerate((344.146,345.192,346.268,347.327)):
        a=A.sub(x,214.791,0)
        a.b(0,-.099,.567,.986,.693,1.115,'stIvory','Printer body',r=.017)
        a.b(0,-.121,1.143,1.026,.741,.065,'bwBlack','Scan bed')
        a.b(0,-.082,1.244,.939,.656,.123,'stPewter','Lid')
        for j in range(3):a.b(0,-.46,.171+j*.241,.922,.064,.211,'bwPewter','Tray')
        a.b(0,-.474,.873,.832,.031,.152,'bwBlack','Output')
        a.b(-.217,-.454,1.094,.345,.092,.219,'bwGraphite','Console')
        a.b(-.217,-.509,1.093,.297,.024,.178,'bwDoor','LCD')
    A.b(345.902,214.94,1.917,4.214,.087,.411,'bwDoor','Service')
    A.text('Print   /   Copy   /   Scan',345.894,214.887,1.911,.172,'stSalt')
    A.b(349.325,214.631,1.061,1.776,.715,2.017,'bwGraphite','Loans')
    for j in range(9):
        for k in(-1,1):
            x=349.325+.411*k
            A.b(x,214.238,.229+j*.181,.757,.086,.144,'stPewter','Device locker')
            A.b(x,214.187,.229+j*.181,.173,.016,.019,'bwIron','Recess')
    A.text('Laptop loans',349.329,214.231,1.955,.126,'stIvory')
    # Repeated skylights resolve at the measured roof apertures rather than
    # projecting onto an uninterrupted plane.
    for u,v,w,d in WELLS:
        for s in(-1,1):
            F.b(u+s*w*.5,v,11.463,.118,d+.167,.423,'bwTrim','Lining')
            F.b(u,v+s*d*.5,11.463,w-.05,.137,.423,'bwTrim','Lining')
    for j,f in enumerate((B,A,C)):
        for x in (319.92,329.484):
            a=f.sub(x,214.944)
            a.b(0,0,1.612,2.612,.104,.826,'bwDoor','Level number')
            a.text(str(j+3),-.911,-.066,1.602,.581,'stIvory')
            a.text(('Journals','Curriculum','Education')[j],.268,-.067,1.602,.189,'stIvory')
        for y in(200.136,211.004):
            f.b(324.744,y,3.339,11.922,.164,.191,'stSalt','Suspended strip')
            f.b(324.744,y,3.233,11.852,.103,.021,'opalGlow','Diffuser')
        for x in(318.528,330.878):
            for y in(200.391,210.707):
                f.c(x,y,.092,.236,.179,'bwPewter','Column collar',12)
                f.c(x,y,3.296,.24,.051,'bwPewter','Ring',12)
        # Exposed edge with beech cap and grey metal reveal.
        if j:
            for y in(201.235,210.789):
                f.b(324.758,y,-.119,10.914,.113,.246,'bwSlab','Landing rim')
                f.b(324.758,y,.104,10.797,.075,.161,'bwBeech','Toe rail')
                f.b(324.758,y,.749,10.781,.037,.04,'stSalt','Mid rail')
    for k in range(5):C.place('IoA • binding run '+str(k%4),350.728,204.874+.961*k,.011,pi/2)
    C.b(350.619,204.347,1.687,.652,.093,.461,'bwDoor','Dissertation sign')
    C.text('Theses',350.618,204.284,1.697,.137,'stSalt')
    for j,(x,y,title) in enumerate(((312.01,208.944,'Curriculum Resources'),(340.433,208.563,'Literature'),(311.711,208.373,'Main Education'),(338.354,208.371,'Education'),(305.612,208.476,'Journals'),(312.45,208.456,'Non-Education'))):
        f=(A,A,C,C,B,B)[j]
        f.b(x,y,2.652,2.429,.086,.467,'bwOcean','Subject')
        f.text(title,x,y+.061,2.651,.156,'stSalt',pi)
        for s in(-1,1):f.c(x+s*.998,y,3.244,.009,.719,'bwPewter','Suspension',6)


def tours():
    for f,i,n,e,a,l in (
        (A,972,'Newsam entrance',(355.185,212.171,1.645),(351.772,212.224,1.754),20),
        (A,973,'Open stair',(332.391,210.507,1.692),(324.836,206.187,1.329),19),
        (A,974,'Study pods',(308.034,200.988,1.519),(303.716,203.208,1.361),19),
        (A,975,'Children’s Book Corner',(314.445,210.599,1.603),(311.942,213.942,1.105),22),
        (A,976,'Group study',(303.897,210.586,1.57),(305.593,213.554,1.341),21),
        (B,977,'Mobile periodical stacks',(305.612,201.719,1.556),(301.341,204.681,1.392),21),
        (C,978,'Upper gallery rooflights',(317.724,207.845,1.648),(324.713,205.873,2.648),18)):
        f.shot(i,'IOE | '+n,e,a,l)
    line=api.ROUTES['20 Bedford Way • reception, Level 4 and Newsam Library']
    def route(t,f,p):f.walk('Newsam | '+t,[(x,y,.009)for x,y in p])
    approach=[(343.228,212.173),(333.425,212.173),(331.775,211.626),(331.678,209.786),(331.685,204.237)]
    route('Help Point and the teaching collections',A,approach+[(331.715,202.229),
        (331.391,201.561),(330.146,200.938),(327.982,200.859),(321.267,200.894),(318.698,200.978),
        (315.98,201.13),(310.639,201.341),(309.207,201.796),(308.94,203.526),(308.886,207.594),
        (309.466,209.056),(310.532,210.412),(311.325,211.276)])
    route('Learning pods A to G',A,[(298.927,202.044),(298.936,201.738),(299.447,201.316),(301.312,201.279),
        (304.167,201.423),(306.528,201.421),(310.103,201.293),(314.671,201.181),(317.582,201.112),(317.711,200.889)])
    route('Children’s Book Corner to group study',A,[(311.325,211.276),(310.421,210.463),(309.166,209.114),
        (307.146,208.164),(304.819,207.932),(303.99,208.239),(303.958,209.769),(303.958,210.562),(304.346,211.118)])
    route('Main Education and dissertations',C,[(323.752,211.74),(332.526,211.754),(335.126,211.766),
        (342.192,211.716),(347.419,211.708),(348.398,211.452),(348.714,210.804),(349.114,209.522),(349.515,205.172),(349.734,203.984)])
    route('Open PC desks to journal stacks',B,[(337.318,206.719),(336.998,207.011),(333.559,206.867),(332.812,205.929),(332.739,202.748),(331.494,202.021),(330.059,201.993),(322.787,202.006),(318.616,202.077),(315.804,202.558),(313.923,202.352),(310.622,202.222),
        (306.763,201.924),(302.591,201.968),(301.946,202.288),(301.876,204.424),(301.873,206.706)])
    # The existing stair route remains independently selectable.
    main=api.ROUTES['Newsam • three-level study stair']
    api.route('IOE | Bedford Way to the upper library balcony',[*line[:-1],*[A.p(x,y,1.626) for x,y in approach[2:4]],*main[7:]])

def build():
    study_details();features();food.build();bar.build();study_kit();children();entrance();tours()
    for k,(name,xyz,watts,w,d,target,tint,collection) in enumerate(api.AREAS):
        if not collection.startswith(io.IE):continue
        if name.startswith('Newsam • ') and name[-1].isdigit():
            api.AREAS[k]=(name,xyz,watts*.691,w*.851,d*.844,target,tint,collection)
        elif name in ('IOE • entrance','IOE • concourse'):
            api.AREAS[k]=(name,xyz,watts*.674,w*.793,d*.888,target,tint,collection)

def apply_materials():
    import bpy,finishes
    for k,col in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        N=m.node_tree.nodes;L=m.node_tree.links
        bs=N.get('Principled BSDF')
        if not bs or N.get('IOE | Surface'):continue
        if k=='bwShutter':
            def node(kind,name,x,y):
                n=N.new('ShaderNode'+kind);n.name=n.label='IOE | '+name;n.location=x,y;return n
            def fbm(src,title,sc,rgh,d,x,y):
                n=node('TexNoise',title,x,y);L.new(src,n.inputs['Vector'])
                n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=rgh
                return n.outputs['Fac']
            def fade(src,title,levels,x,y):
                n=node('ValToRGB',title,x,y);L.new(src,n.inputs[0])
                for p,(t,c) in zip(n.color_ramp.elements,levels):
                    p.position=t;p.color=finishes.rgb(c)
                return n.outputs[0]
            src=node('NewGeometry','Surface',-1494,392)
            xyz=src.outputs['Position']
            dr=node('VectorMath','Rain trails',-1307,395);dr.operation='MULTIPLY'
            dr.inputs[1].default_value=(13.7,14.1,.46);L.new(xyz,dr.inputs[0])
            wash=fbm(dr.outputs[0],'Vertical wash',.693,.66,4.,-1088,394)
            dry=fade(wash,'Board marks',((.198,'766F64'),(.717,'D3D0C3')),-868,404)
            ore=fbm(xyz,'Runoff and binder',.87,.741,5.4,-1129,87)
            grit=fbm(xyz,'Aggregate',129,.573,3.,-899,-356)
            stains=fade(ore,'Discolouration',((.289,'645D56'),(.582,'FEFEFD')),-867,58)
            v=node('MixRGB','Leaching',-495,238);v.blend_type='MULTIPLY';v.inputs[0].default_value=.47
            L.new(dry,v.inputs[1]);L.new(stains,v.inputs[2])
            L.new(v.outputs[0],bs.inputs['Base Color'])
            bump=node('Bump','Pores',-581,-317)
            bump.inputs['Distance'].default_value=.00133;bump.inputs['Strength'].default_value=.364
            L.new(grit,bump.inputs['Height'])
            form=node('Bump','Formwork',-311,-232)
            form.inputs['Distance'].default_value=.002;form.inputs['Strength'].default_value=.193
            L.new(wash,form.inputs['Height']);L.new(bump.outputs[0],form.inputs['Normal'])
            L.new(form.outputs[0],bs.inputs['Normal'])
            bs.inputs['Roughness'].default_value=.596
            continue
        wood=k in ('bwWalnut','bwSeat','bwBeech')
        fabric=k in ('bwTweed','bwWool','bwTuft','bwLilac','bwCanvas','bwMerlot')
        metal=k in ('bwPewter','bwAluminium','bwIron','bwTrim','bwGraphite','bwBlack')
        grit=k in ('bwFloor','bwSlab','bwPavement','bwLinoleum','bwUmber')
        if k=='bwArc':
            bs.inputs['Emission Color'].default_value=finishes.rgb(col)
            bs.inputs['Emission Strength'].default_value=1.18
        if k=='bwGlass':
            bs.inputs['Metallic'].default_value=.954
            bs.inputs['Roughness'].default_value=.167
        if k in ('bwBottle','bwGrape','bwPine','bwGreen','bwHoney','bwOlive','bwFir'):
            bs.inputs['Coat Weight'].default_value=.426
            bs.inputs['Roughness'].default_value=.306
        leather=k in ('bwClaret','bwViridian')
        if not(wood or fabric or metal or grit or leather):continue
        def add(kind,name,x,y):
            n=N.new('ShaderNode'+kind);n.name=n.label='IOE | '+name;n.location=x,y;return n
        src=add('NewGeometry','Surface',-1121,261)
        s=add('VectorMath','Grain',-919,235);s.operation='MULTIPLY'
        s.inputs[1].default_value=(26,31,1)if wood else(1,1,.256 if metal else 1)
        L.new(src.outputs['Position'],s.inputs[0])
        n=add('TexNoise','Fine structure',-706,237);L.new(s.outputs[0],n.inputs[0])
        n.inputs['Scale'].default_value=2.826 if wood else 128 if leather else 227 if fabric else 27 if metal else 216 if k=='bwFloor' else 22
        n.inputs['Detail'].default_value=4.54
        n.inputs['Roughness'].default_value=.724
        r=add('ValToRGB','Stain',-467,247);L.new(n.outputs['Fac'],r.inputs[0])
        spread=.47 if k=='bwFloor' else .297 if wood else .217
        for a,p,sc in zip(r.color_ramp.elements,(.248,.727),(1-spread,1+.76*spread)):
            a.position=p;a.color=tuple(min(1.,v*sc)for v in finishes.rgb(col)[:3])+(1.,)
        L.new(r.outputs[0],bs.inputs['Base Color'])
        b=add('Bump','Relief',-319,-31);L.new(n.outputs['Fac'],b.inputs['Height'])
        b.inputs['Distance'].default_value=.00044 if wood else .00073 if grit else .0002
        b.inputs['Strength'].default_value=.229 if grit else .179
        L.new(b.outputs[0],bs.inputs['Normal'])
        if metal:bs.inputs['Metallic'].default_value=.39 if k in ('bwBlack','bwIron')else .73
        if leather:
            bs.inputs['Coat Weight'].default_value=.386
            bs.inputs['Coat Roughness'].default_value=.259
            bs.inputs['Specular IOR Level'].default_value=.393
        if fabric:bs.inputs['Sheen Weight'].default_value=.333
        if wood or k in ('bwFloor','bwLinoleum'):bs.inputs['Coat Weight'].default_value=.323
        bs.inputs['Roughness'].default_value=.773 if fabric else .451 if grit else .327

