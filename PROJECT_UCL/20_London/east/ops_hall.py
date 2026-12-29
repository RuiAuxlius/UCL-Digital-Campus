"""OPS atrium: separate sliding leaf and revolving door, dimpled circular
desk, radiused stair landings and an interpretation of Emma Hart's Hear Now.
"""
from ops import *
from mg_public import coffeebar,exhibit
HH='52 One Pool Street / '
def rotating(f,r=1.379):
    f.col('Recess mat',0,0,.012,r+.117,.021,'uCoal',44)
    f.col('Header',0,0,2.563,r+.044,.077,'uSteel',48)
    f.col('Cornice',0,0,2.619,r+.077,.061,J,48)
    f.col('Spindle',0,0,1.263,.086,2.519,J,14)
    for j in range(3):
        q=f.at(a=tau*j/3-.274)
        frame(q,r*.5,0,1.288,r-.083,.078,2.447,.053,'uSteel')
        q.b('Curved clear leaf',r*.5,.0,1.273,r-.142,.022,2.366,GL)
        q.b('Dot band',r*.5,.014,1.439,r-.096,.009,.036,'uPaper')
        q.b('Dot band',r*.5,.014,.562,r-.096,.009,.031,'uPaper')
        q.b('Panic bar',r*.5,-.094,1.074,r-.214,.054,.049,J)
    for k in range(2):
        for j in range(19):
            a=pi*k+(j-9.5)*.0994
            def pt(t):return (r*cos(t),r*sin(t))
            q,w=edge(f,pt(a),pt(a+.0994))
            q.b('Arc',0,.0,1.282,w+.003,.025,2.476,GL)
            for z in (.064,2.511):q.b('Track',0,.0,z,w+.004,.079,.068,J)
            if j==0 or j==18:q.col('Edge post',(9-j)*w/18,.0,1.282,.043,2.532,J,8)
def reception():
    g.group(HH+'01 Entrance')
    f=ENTRY.at(z=G)
    f.b('Threshold',0,-.672,-.034,6.513,1.894,.062,'uSawn')
    f.b('Mat',-1.26,-.638,.001,1.485,1.512,.017,'uSmoke')
    f.b('Weather tray',-1.26,1.382,.003,1.613,2.188,.016,'uSmoke')
    shopfront(f.at(0,.117),12.148,3.471,[(-1.414,1.234,2.553),(.751,2.873,2.614)],'psAlum',1.143,.077,.104)
    q=f.at(-1.413,.116)
    frame(q,0,.0,1.268,1.268,.214,2.574,.067,J,.004,bottom=False)
    q.b('Slide rail',-.533,.0,2.554,2.621,.286,.211,'psAlum')
    q=q.at(-1.267,.132)
    frame(q,.0,.0,1.219,1.25,.061,2.433,.062,'psAlum',.005)
    q.b('Sliding pane',.0,0,1.231,1.19,.025,2.361,GL)
    for i in range(6):q.b('Mark',-.495+i*.193,-.018,1.427,.069,.011,.049,'uPaper')
    rotating(f.at(.741,.113),1.367)
    f.b('Threshold sign',0,-.32,3.033,4.098,.152,.481,'uBurnt',.011)
    f.txt('One Pool Street',-.783,-.403,3.012,.226,P,.003)
    f.txt('UCL',1.431,-.403,3.013,.361,P,.006)
    for s in (-1,1):
        f.col('Removable post',s*2.553,-1.286,.533,.064,1.071,'uCoal',14)
        f.col('Post cap',s*2.553,-1.286,1.071,.066,.044,J,14)
        f.col('Post base',s*2.553,-1.286,.046,.127,.091,'uSteel',14)
        f.col('Porch downlight',s*1.22,-.576,3.311,.093,.067,'uLED',14)
    f.b('Porch lining',.0,-.447,3.37,6.424,1.572,.106,'uSmoke')
    f.light('One Pool Street | Entrance',-.309,-.32,3.233,61.,4.137,1.481)
    g.group(HH+'02 Welcome drum')
    p=G0.at(-16.804,5.261)
    r=2.133
    p.col('Core',0,0,.395,r,.739,'uPowder',64)
    p.col('Plinth',0,0,.067,r-.076,.14,B,64)
    p.col('Desktop',0,0,.767,r+.096,.064,'uMatt',64)
    p.col('Flap',0,0,.806,r-.299,.018,'uSawn',64)
    with g.prototype('OPS | Dimples'):
        for j in range(4):
            z=.153+.151*j
            O.rod('Stud recess',(0,.018,z),(0,-.027,z),.061,'uSawn',12,.052)
            O.rod('Stud face',(0,-.027,z),(0,-.039,z),.052,'uPowder',12,.04)
    for j in range(70):
        a=tau*j/70;p.ins('OPS | Dimples',r*sin(a),-r*cos(a),0,a)
    for j,a in enumerate((-.921,-.356,.252,1.229,2.161,3.174)):
        q=p.at(a=a).at(0,-1.827,z=.796)
        if j in (1,2,3,5):
            q.b('Screen',0,0,.381,.531,.082,.303,B,.009)
            q.b('Monitor stand',0,.0,.139,.048,.042,.253,J)
            q.b('Foot',0,0,.045,.292,.209,.078,B,.009)
            q.b('Logo',0,-.042,.391,.121,.013,.032,'uPowder')
            q.b('Keyboard',0,.272,.021,.448,.147,.038,B)
            q.path('Signal lead',[(.121,-.046,.307),(.183,-.096,.171),(.166,-.046,.014),(.06,.04,.012)],.0082,B,6)
        elif j==0:q.ins('East | laptop',-.078,0,.011,.137)
        else:q.ins('East | book',0,-.051,.017,.503)
        if j%2==0:
            q.col('Cup',.391,.055,.079,.063,.142,'uWater',12)
            for i in range(4):q.col('Pens',.354+i*.019,.049,.141,.008,.19,('uSangria',B,'uGreen',J)[i],6)
    p.ins('East | cafe cup',-.424,-1.784,.805)
    p.light('OPS | circular desk',0,0,6.974,672.,4.916,4.361)
    p.light('OPS | north glass',-1.373,-6.552,3.244,261.,4.991,2.491,(.317,-.525,.539),(.811,.922,1.))
    # The brightly coloured plywood-screen rhythm behind the desk.
    q=G0.at(-16.489,12.279)
    q.b('Robotics partition',0,.0,2.036,12.923,.171,4.081,'uMilk')
    for j,m in enumerate(('opHoney','opPeach','opScarlet','opHoney','opSea','opRose','opPeach','opScarlet','opSea')):
        a=q.at((j-4)*1.278,-.131)
        a.b('Pinboard panel',0,0,1.547,1.228,.119,2.811,m,.006)
        a.b('Rail',0,-.062,2.211,1.216,.032,.049,'uChrome')
        a.b('Kick plate',0,-.062,.161,1.219,.033,.075,'uSteel')
        if not j%4:a.b('Pull',-.519,-.084,1.128,.029,.061,.342,J)
    plate(q.at(-.101,-.057),'Robotics and Autonomous Systems',4.819,.159,B,h=.482,z=3.527)
    G0.slab('Specialist studios',-27.02,-10.132,17.23,34.633,.007,4.041,'uSteel')
    G0.slab('Specialist studios',-23.073,-10.132,12.376,17.23,.007,4.041,'uSteel')
    G0.slab('Services',-31.614,-27.05,31.287,35.361,.007,4.064,'uDry')
    G0.slab('Retail',-12.236,-1.31,35.677,41.688,.007,4.023,'uMilk')
def directories(q,k):
    q.b('Directory',0,0,1.581,1.162,.102,.931,'uCoal',.009)
    q.b('Lower band',0,-.051,1.157,1.159,.011,.083,'uPowder')
    q.txt('One Pool Street',-.115,-.057,1.946,.107)
    q.txt(('G','1','2','3')[k],.425,-.068,1.901,.239,'uSaffron')
    q.txt('UCL',.428,-.066,1.263,.102,P)
    labels=(('Urban Room  G01','Café','Main atrium lift and stairs','Slade Studio  G20'),
            ('Learning Hub','UCL East Cinema','Teaching Room 1','Group study'),
            ('UCL East Cinema','Teaching Room 2','Teaching Room 3','Informal study'),
            ('Roof terrace','Student accommodation','Study spaces','Music rooms'))
    for i,t in enumerate(labels[k]):
        q.txt(t,0,-.061,1.774-i*.099,.061)
        q.b('Rule',0,-.058,1.723-i*.099,1.083,.014,.009,'uPowder')
def hear():
    # Colour and taper of an open saucepan, handles folded alternately.
    g.group(HH+'03 Hear Now • sculptural study')
    mats=('opSea','opScarlet','opIndigo','opHoney','opRose','opViolet','opPeach','uWater')
    for j,m in enumerate(mats):
        with g.prototype('OPS | open pan '+str(j)):
            base=mats[(j+3)%8]
            O.rod('Enamel',(0,.294,0),(0,.013,0),.223,base,22,.362)
            O.rod('Opening',(0,.011,0),(0,-.018,0),.358,B,22,.361)
            O.rod('Face',(0,-.019,0),(0,-.031,0),.323,m,22)
            O.rod('Outside lip',(0,-.027,0),(0,-.036,0),.305,m,22)
            O.rod('Rivet',(.237,.09,.106),(.414,.09,.29),.042,base)
            O.rod('Grip',(.414,.09,.29),(.681,.09,.471),.033,'uSteel')
            O.rod('Hook',(.681,.09,.471),(.755,.09,.506),.042,B)
    for k in (1,2):
        q=Q.at(z=LEVEL[k]-.261)
        for s in (-1,1):
            for i in range(11):
                x=-17.043+.754*(i-5);y=5.017+s*4.771
                q.ins('OPS | open pan '+str((i*3+k+s+1)%8),x,y,0,.0 if s>0 else pi,.832)
            for i in range(13):
                x=-17.043+s*4.174;y=5.017+.751*(i-6)
                q.ins('OPS | open pan '+str((i*5+k+s+2)%8),x,y,0,-T if s>0 else T,.831)
    for y,s in ((-.027,-1),(10.059,1)):
        x=-21.447;a=.239*pi if s>0 else .761*pi
        for i in range(17):
            u=.671+.646*i
            if abs(u-H)<.446 or abs(u-A)<.283:continue
            Q.ins('OPS | open pan '+str((i*3+(s+1)*2)%8),x+.605*sin(a),y-.605*cos(a),u,a+.125*sin(i*3.14/3),.929)
def flight():
    g.group(HH+'04 Atrium stairs')
    for k in range(3):
        z=LEVEL[k];Z=LEVEL[k+1]
        p=Q.at(-26.066,10.911,z=z)
        rh=(Z-z)/2;rr=rh/13
        for s in(-1,1):
            q=p.at(s*1.181,0)
            for i in range(13):
                t=(i+.5)*.316
                u=rr*(i+1) if s==1 else rh*2-i*rr
                q.b('Ash tread',0,t,u-.129,2.014,.327,.258,'uMilk')
                q.b('Nosing',0,t-s*.117,u-.003,2.013,.059,.014,'uSawn')
                q.b('Step shadow',0,t-s*.161,u-.048,1.942,.009,.021,'uBurnt')
            q1=q.at(a=T)
            l=13*.316
            lo=0 if s==1 else rh*2
            q1.shape('Landing soffit',[(0,lo-.273),(l,rh-.273),(l,rh-.212),(0,lo-.212)],-1.028,1.028,'uSteel')
            for b in(-1,1):
                x=b*.974
                for i in range(4):
                    d=l/4;a=i*d;c=a+d-.011
                    zz=lo+(rh-lo)*a/l;ZZ=lo+(rh-lo)*c/l
                    q1.shape('Stair glass',[(a,zz-.116),(c,ZZ-.116),(c,ZZ+1.057),(a,zz+1.057)],-x-.015,-x+.015,GL)
                    q1.shape('String',[(a,zz-.316),(c,ZZ-.316),(c,ZZ+.118),(a,zz+.118)],-x-.067,-x+.067,'uSteel')
                    if b<0 and i==2:q.col('Stud',x,a,zz+.029,.023,.067,J,8)
                q.rod('Handrail',(x,0,lo+1.067),(x,l,rh+1.067),.029,J,10)
        loop=[(-2.231,4.102),(-2.231,4.713)]+[(-.961-1.27*cos(i*T/12),4.714+1.27*sin(i*T/12))for i in range(1,13)]+[(.962+1.27*sin(i*T/12),4.714+1.27*cos(i*T/12))for i in range(13)]+[(2.232,4.102)]
        p.poly('Rounded half landing',loop,rh-.257,rh,'uMilk')
        for a,b in zip(loop,loop[1:]):
            q,d=edge(p,a,b)
            q.b('Rim',0,0,rh-.129,d+.031,.103,.297,'uSteel')
            q.b('Balustrade',0,0,rh+.537,d+.002,.031,1.076,GL)
            q.b('Cap',0,0,rh+1.068,d+.012,.059,.057,J)
        q=Q.at(z=Z)
        for x in(-28.849,-23.218):slot(q,(x,10.931),(x,17.126))
        slot(q,(-28.849,17.124),(-23.218,17.124))
        if k==2:slot(q,(-25.781,10.929),(-23.231,10.929))
        x=-29.667
        q=Q.at(x,13.627,T,z=z)
        screenwall(q,7.592,Z-z,.0,C,2.148)
        for j in range(4):
            a=q.at((j-1.5)*1.682,-.069,z=2.282)
            exhibit(a,1.611,2.199,j+k)
        q=p.at(-2.876,-.041)
        directories(q,k)
        q.b('Wayfinding',0,.092,1.558,1.261,.167,1.157,'uMilk')
        p.light('OPS | staircase',-.089,3.761,rh+2.393,151.,4.231,2.947)
        p.light('OPS | stair hall',1.227,-2.284,Z-z-.541,227.,5.728,3.326)
    for x,y,w,d in ((-18.934,-2.028,7.291,2.789),(-17.387,11.212,8.672,2.199),(-23.049,4.832,2.677,9.643),(-11.28,5.394,2.173,9.366)):
        n=max(1,round(w/1.291));a=max(1,round(d/1.276))
        for i in range(n):
            for j in range(a):
                p=G0.at(x+(i-(n-1)/2)*w/n,y+(j-(a-1)/2)*d/a)
                h=3.629+.241*sin(2*i+j)
                p.col('Suspended absorber',0,0,h,.486,.074,'uCoal',18)
                p.col('Hanger',0,0,h+.386,.008,.748,J,6)
                if (i+j)%3==1:p.col('Spot',0,0,h-.066,.093,.074,'uLED',12)
def climb(k):
    z=LEVEL[k];Z=LEVEL[k+1];h=(z+Z)*.5
    return [(-24.874,9.548,z),(-24.883,10.911,z),(-24.883,15.019,h),(-25.129,15.711,h),(-25.872,15.944,h),(-26.716,15.828,h),(-27.234,15.299,h),(-27.254,15.019,h),(-27.254,10.911,Z),(-27.252,9.477,Z)]
def urban():
    g.group(HH+'05 Urban Room and Memory Workshop')
    q=G0.at(-10.172,4.634,-T)
    shopfront(q,16.411,4.117,[(-.017,2.545,2.676)],'uBirch',1.472,.071,.288,True)
    door(q.at(-.017),2.545,2.676,True,False,'uWarm')
    plate(q.at(2.726,-.116),'Urban Room   G01',2.231,.184,B,h=.417)
    q.txt('UCL Urban Room',.0,-.134,3.833,.48,B,.006)
    for i in range(4):
        p=G0.at(-4.972,.736+3.067*i)
        utilities(p,8.785,3.021,4.011)
        p.light('Urban Room',.0,-.069,2.932,193.,7.261,1.894)
    f=G0.at(-5.192,12.312)
    screenwall(f,10.163,4.211,.0,'uMilk',1.2,False)
    f.txt('Memory Workshop',-.0,-.077,3.272,.439,B,.004)
    for j in range(-2,3):
        p=f.at(j*1.732,-.619)
        p.b('Stack back',0,.251,1.375,1.701,.051,2.62,'uWarm')
        for s in(-1,1):p.b('Stack end',s*.819,-.02,1.361,.042,.548,2.68,'uWarm')
        for i in range(6):
            p.b('Shelf',0,.0,.124+i*.508,1.621,.52,.041,'uBirch')
            for k in range(4):
                t=p.at((k-1.5)*.394,.0,z=i*.508+.342)
                if (i+j+k)%6:
                    t.b('Archive box',.0,.0,.0,.352,.418,.372,('uPowder','uPaper','uOyster')[(i+k+j*2)%3],.004)
                    t.b('Lid',.0,.0,.171,.366,.441,.038,'uPaper')
                    t.b('Code',.0,-.214,.0,.131,.011,.061,'uCast')
                    t.b('Slot',.0,-.216,.091,.09,.011,.025,B)
                else:
                    for a in range(8):
                        x=(a-3.5)*.041
                        t.b('Journal',x,0,-.035,.036,.32,.317,('uBaltic','uSangria','uPaper','uGreen','uOlive')[(a+k+i)%5])
    # Exhibition tables with miniature built-form and canal traces.
    for i,(x,y) in enumerate(((-6.421,1.316),(-4.274,7.509))):
        p=G0.at(x,y)
        desk(p,4.962,1.386,'uBirch')
        p.b('Baseboard',0,0,.797,4.583,1.181,.08,'uSawn')
        a=Random(882+i)
        for j in range(23):
            xx=(j-11)*.193;yy=.152*cos(.691*j)
            p.b('Canal',xx,yy,.842,.201,.147,.018,'uWater')
            for s in(-1,1):
                for k in range(2):
                    d=a.uniform(.091,.161);h=a.uniform(.081,.226)
                    p.b('Mass',xx,yy+s*(.151+.162*k),.841+h/2,a.uniform(.109,.174),d,h,'uDry' if i else M)
        for j in(-1,1):p.b('Cover',0,.594*j,1.017,4.597,.012,.361,GL)
        p.b('Top',0,0,1.207,4.604,1.203,.018,GL)
    for j in range(3):
        p=G0.at(-2.371,2.616+1.439*j,-T)
        for s in(-1,1):p.col('Foot',s*.403,0,1.145,.025,2.272,'uSteel')
        exhibit(p.at(z=1.491),1.379,1.783,j)
    for p in(G0.at(-7.192,7.414,T),G0.at(-4.935,10.028)):
        desk(p,2.174,.847,'uDry')
        for s in (-1,1):p.ins('East | chair '+('uOlive' if s<0 else B),s*.611,.773,0,.13*s)
        p.ins('East | laptop',.531,-.001,.769,pi)
        p.ins('East | book',-.527,.006,.764,.272)
    # Front of lift bank, backed by oak slats.
    for k in range(3):
        q=Q.at(-10.087,16.687,z=LEVEL[k])
        if k: q.slab('Core',-.123,8.629,.0,8.722,0,3.992,'uMilk')
        a=q.at(4.751,-.189,0)
        a.b('Lifts surround',.0,.0,2.034,9.208,.318,4.071,'uWarm')
        for j in range(77):
            a.b('Slat',(j-38)*.116,-.174,2.031,.071,.081,4.062,M)
        for j in(-1,1):
            elevator(a.at(j*1.495,-.329),('A' if j<0 else 'B'),('G','1','2')[k])
        directories(a.at(-3.617,-.289),k)
        q.light('OPS | lift lobby',4.919,-1.761,3.529,221.,7.616,2.844)
    # South of the urban room, the outer wall and divider end just short of
    # the first lift bank. A simple enclosed sample, lifts are not animated.
    G0.slab('Storage',-9.929,-1.541,16.913,34.629,0,4.113,'uSawn')
    G0.slab('Lobby corner',-11.528,-10.119,12.271,17.931,0,4.114,'uBirch')
def armchairs():
    for m in ('opSea','uVivid','uSaffron','opSage','opPew','opWine'):
        with g.prototype('OPS | chair '+m):
            for s in(-1,1):
                for t in(-1,1):
                    O.rod('Leg',(s*.282,t*.26,.002),(s*.198,t*.161,.441),.016,'uSteel',8,.023)
                O.b('Arm',s*.286,0,.526,.084,.511,.226,m,.035)
                O.b('Seam',s*.286,0,.628,.074,.512,.01,'uSmoke')
            O.poly('Seat',old.roundrect(.616,.579,.111),.343,.477,m,.026)
            O.poly('Back',[(-.307,.213),(-.238,.265),(.238,.265),(.307,.213),(.318,.303),(.231,.359),(-.233,.359),(-.321,.302)],.427,.93,m,.017)
            O.b('Cushion',0,.221,.686,.513,.116,.446,m,.034)
def cafeteria():
    g.group(HH+'06 One Pool Street Café')
    f=E.at(z=G)
    # Café tucked into the glazed elbow of the two wings.
    coffeebar(f.at(-16.799,1.794,-T),7.411)
    f.b('Coffee header',-16.204,1.966,3.081,.481,7.331,.621,'uBurnt')
    f.at(-16.462,1.944,-T).txt('One Pool Street Café',0,0,3.068,.336,P,.009)
    for i in range(3):
        p=f.at(-22.474+i*3.837,.833,T)
        utilities(p,9.705,3.526,3.982)
        p.light('Pool Street | breakfast',.0,.0,2.987,184.,7.914,2.847)
    for x,y in ((-22.252,4.644),(-19.671,4.381),(-22.928,1.079),(-22.48,-2.683)):
        p=f.at(x,y)
        p.ins('East | cafe round',0,0,0,.0,.782)
        for j,r in enumerate((.229,2.193,4.128)):
            p.ins('OPS | chair '+('uVivid','opWine','uVivid')[j],.869*cos(r),.869*sin(r),.0,r-T)
        p.ins('East | cafe cup',.226,.039,.617)
    f.slab('East store',-14.44,-.663,-5.887,5.854,0,4.111,'uMilk')
    p=f.at(-9.622,-6.012,pi)
    plate(p,'Global Disability Innovation Hub',4.664,.219,B)
    door(p.at(-.844),1.624,2.356,False,False,'uMilk',True)
    p=f.at(-10.764,-9.144)
    p.wall(-11.267,11.446,0,.0,4.113,'uBirch',[(4.415,2.181,2.513)])
    door(p.at(4.415),2.181,2.513,False,False,'uBirch',True)
    p.at(a=pi).txt('Fabrication Workshop  G18',-1.219,-.085,2.879,.212,B)
    for i in range(5):
        x=-21.131+i*5.117
        q=f.at(x,-7.522)
        pendant(q,4.471,3.715,.451)
        q.light('OPS | workshop corridor',.0,.0,3.118,98.,4.313,1.994)
    for j in range(3):
        q=f.at(4.662+6.783*j,1.683)
        utilities(q,6.614,9.441,4.017)
        for y in (-2.233,2.217):
            desk(q.at(0,y),4.385,1.341,M,.92)
            for i in range(-3,4):q.ins('East | chair uMaple',i*.615,y+.987)
        q.light('OPS | art studio',0,0,2.896,186.,5.853,8.361)
    q=f.at(10.799,-4.611)
    shopfront(q,20.437,4.011,[(-3.892,2.573,2.744)],'uWarm',1.378)
    door(q.at(-3.892),2.573,2.744,True,False,'uWarm')
    plate(q.at(-6.615,-.03),'Slade Studio    G20',1.894,.153,B)
    for j in range(5):
        p=q.at(-2.152+2.681*j,1.077)
        exhibit(p.at(z=1.767),1.821,1.428,j)
        for s in(-1,1):p.rod('Hanger',(s*.536,.011,2.461),(s*.536,.011,4.051),.014,'uSteel')
    for x in (2.331,8.791,16.372):
        f.light('OPS | studio approach',x,-7.538,3.429,135.,5.311,4.717)
def routes():
    src=[cv(ENTRY,Q,x,y,z) for x,y,z in ((-.0,-2.802,.03),(-.816,-2.039,.061),(-1.354,-1.483,G),(-1.418,.133,G),(-1.416,1.811,G))]
    p=(-18.967,.849,G)
    path(Q,'One Pool Street | inside the atrium',src+[(-19.489,-2.277,G),(-19.588,-1.081,G),p,(-17.709,1.806,G),(-16.837,2.429,G)])
    path(Q,'One Pool Street | Urban Room and Memory Workshop',[p,(-16.718,1.642,G),(-14.881,1.894,G),(-13.493,2.873,G),(-12.639,4.081,G),(-11.606,4.641,G),(-10.123,4.668,G),(-8.126,4.669,G),(-5.258,4.268,G),(-4.611,3.791,G)])
    path(Q,'One Pool Street | atrium to Café',[p,(-20.037,-.933,G),(-21.442,-1.733,G),(-23.296,-2.551,G)]+[cv(E,Q,x,y,G)for x,y in ((-25.92,-.931),(-24.995,1.167),(-24.437,2.392),(-22.65,2.934),(-19.805,2.598),(-18.522,1.484),(-18.264,1.066))])
    path(Q,'One Pool Street | past the workshops to Slade Studio',[p,(-20.945,1.037,G),(-22.286,1.784,G),(-24.784,2.753,G)]+[cv(E,Q,x,y,G)for x,y in ((-26.167,-7.576),(-19.793,-7.672),(-10.537,-7.68),(.144,-7.359),(5.247,-7.378),(6.534,-6.895),(6.912,-5.779),(6.915,-4.533),(6.933,-2.924),(7.337,.476))])
    start=[p,(-20.043,1.279,G),(-21.522,2.127,G),(-23.397,4.371,G),(-24.577,6.989,G)]
    path(Q,'One Pool Street | atrium stair to Learning Hub',start+climb(0))
    path(Q,'One Pool Street | ground to lower lobby',start+[(-26.267,8.172,G),(-28.791,8.545,G),(-30.351,9.735,G),(-30.71,12.384,G),(-30.737,16.145,G),(-30.613,17.474,G),(-30.156,17.936,G),(-29.483,18.338,G),(-29.353,18.685,G),(-29.353,19.187,G),(-29.353,20.392,G-.648),(-29.353,24.812,G-.648)])
    for k,t in ((1,'upper'),(2,'terrace')):
        path(Q,'One Pool Street | '+t+' stair',[climb(k-1)[-1],(-26.743,8.941,LEVEL[k]),(-25.622,8.921,LEVEL[k])]+climb(k))
def views():
    for f,i,title,eye,tgt,l,sh in (
        (ENTRY,60,'UCL East signage',(-3.575,-7.321,1.839),(-.154,.0,1.941),21.4,.011),
        (Q,61,'Hear Now',(-19.977,-1.714,1.866),(-16.473,5.118,3.016),15.8,.051),
        (Q,62,'One Pool Street reception',(-12.424,2.41,1.662),(-17.061,5.247,1.721),18.7,.018),
        (Q,63,'Round half landing',(-24.122,7.429,1.697),(-26.274,14.581,2.713),18.2,.003),
        (Q,64,'Hear Now • upper landing',(-13.922,-.787,6.017),(-21.333,9.927,6.054),42.1,.0),
        (Q,65,'Atrium from the ground',(-15.429,4.014,2.138),(-17.883,5.921,11.877),15.2,.0),
        (Q,66,'Urban Room',(-8.723,4.541,1.757),(-5.862,9.873,1.826),17.8,.04),
        (Q,67,'Memory Workshop',(-2.161,9.343,1.643),(-6.644,11.571,1.574),24.3,.0),
        (E,68,'One Pool Street Café',(-24.818,2.061,1.736),(-17.211,1.488,1.773),20.7,.073),
        (E,69,'Slade Studio • East', (7.247,-3.117,1.743),(10.296,1.735,1.769),17.8,.079)):
        cam(f,i,title,eye,tgt,l,sh)
def build():
    armchairs();reception();hear();flight();urban();cafeteria();routes();views()
