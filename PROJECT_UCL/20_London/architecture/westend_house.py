"""Bloomsbury auditorium • 341 stalls (389 with the lift up) + 156 circle.
Each bucket has a double-curved pressed shell, tipped cushion, pivot and piping.
"""
from westend_parts import *
STALLS=(22,26,28,29,30,31,31,31,31,31,31,30,19,19)
CIRCLE=(14,14,13,12,13)
HEIGHTS=(A,A,2.477,2.627,S,2.932,3.089,B,3.398,3.548,3.697,3.847,3.997,M)
CENTRE=70.665;PITCH=.828;ELLIPSE=.0212
YB=63.777;PB=.937;CB=.026
LEFT=X-10.711;RIGHT=X+10.711
def bucket():
    for i,velvet in enumerate(('weCherry','weRose','wePoppy','weRuby')):
        with kit('WE folding '+str(i)):
            def layer(name,layers,mat):
                rings=[];n=10
                for z,w,d,c in layers:
                    rings.extend([(w*u,d-c*u*u,z)for u in [-1+2*j/n for j in range(n+1)]])
                faces=[]
                for k in range(len(layers)):
                    for j in range(n):
                        a=k*(n+1)+j;b=(k+1)%len(layers)*(n+1)+j;faces.append((a,a+1,b+1,b))
                faces.extend([tuple(j+q*(n+1)for q in range(len(layers)))[::sign] for j,sign in ((0,-1),(n,1))])
                mesh(name,rings,faces,mat,True)
            layer('Black shell',[(.268,.182,.132,.026),(.348,.196,.145,.031),(.837,.223,.225,.041),
                                 (.87,.219,.23,.042),(.867,.216,.257,.042),(.384,.201,.181,.031),(.269,.18,.164,.026)],'weCharcoal')
            layer('Velvet back',[(.356,.186,.099,.032),(.596,.217,.105,.027),(.84,.224,.162,.043),
                                 (.862,.224,.177,.042),(.867,.216,.221,.04),(.844,.223,.233,.041),(.357,.187,.148,.038)],velvet)
            for j in range(10):
                a=j/5-1;b=a+.2
                beam('Piping',(a*.216,.178-.042*a*a,.858),(b*.216,.178-.042*b*b,.858),.004,'weBurgundy',4)
            if i==3:
                box('Perch', (0,-.063,.393),(.414,.385,.048),'weCharcoal',(-.041,0,0),.008)
                box('Open cushion',(0,-.053,.453),(.429,.406,.087),velvet,(-.055,0,0),.02)
            else:
                box('Tip up', (0,-.064,.37),(.421,.047,.413),'weCharcoal',(.17,0,0),.012)
                box('Cushion',(0,-.002,.374),(.427,.096,.407),velvet,(.17,0,0),.025)
            for s in (-1,1):
                x=s*.242
                box('Support',(x,.029,.305),(.018,.212,.594),'weNearBlack',(0,0,0),.004)
                box('Armrest pad',(x,-.011,.609),(.057,.324,.054),velvet,(-.061,0,0),.011)
                box('Floor bolt plate',(x,.035,.015),(.031,.342,.03),'weCharcoal')
                beam('Pivot',(x-s*.031,.027,.386),(x+s*.008,.027,.386),.028,'weBrass',8)
                for d in (-.116,.187):cyl('Stud',(x,d,.033),.009,.011,'weWear',6)
def place(u,y,z,angle,j,k,facing=pi):
    style=(0,2,0,1,0,1,3,0,2,1,3,1,0)[(k+5*j)%13]
    put('WE folding '+str(style),X+u,y,z,angle+facing)
def endplate(u,y,z,a,j,s):
    # Manufactured number caps and printed row letter on each aisle end.
    f=Face(X+u,y,pi+a).offset(-.254*s,.004,-s*pi/2)
    f.b(0,.011,z+.312,.281,.031,.554,'weCharcoal','End cheek',.003)
    ring(f,0,.029,z+.436,.049,.0035,'weCream',12)
    tone(f,chr(65+j),0,.031,z+.436,.065,'weCream')
def curved(k,y,a,b,n=36):return [(X+(u:=a+(b-a)*i/n),y+k*u*u)for i in range(n+1)]
def raked(y,k,z,dy,m,a=-10.711,b=10.711,th=.194):
    path=curved(k,y,a,b);prism('Raked seating',path+[(x,v-dy)for x,v in path[::-1]],z-th,z,m)
    return path
def removable():
    import pit_shell as well
    for j,n in enumerate(STALLS[:2]):
        pitch=.531 if j==0 else .49
        k=21.79 if j==0 else 22.61
        for i in range(n):
            s=pitch*(i-.5*(n-1));a=s/k
            u=k*sin(a);y=(71.031 if j==0 else 70.181)+k*(1-cos(a))
            group(well.ROW+(' / End pairs • 4'if i in(0,n-1)else' / Middle places • 44'))
            style=(i+5*j)%4
            put('WE folding '+str(style),X+u,y,A,pi+a,(pitch/.542,1,1))
            if i in (0,n-1):endplate(u,y,A,a,j,1 if u>0 else -1)
def pit(raised=False):
    import pit_shell as well
    bucket()
    well.scenery(raised)
    if raised:removable()
    group(K+'21 Stalls / raked floor')
    for j,(n,z) in enumerate(zip(STALLS,HEIGHTS)):
        y=CENTRE-j*PITCH
        if j<2:continue
        path=raked(y+.533,ELLIPSE,z,PITCH+.001,'weCarpet' if j>1 else 'weWear')
        if j>1:
            for a,b in zip(path,path[1:]):
                f,w=line(a,b)
                f.b(0,.024,z+.003,w+.009,.046,.006,'weAsh','Riser edge')
                f.b(0,.001,z-.027,w+.007,.009,.043,'weBrass','Kick strip')
        for i in range(n):
            u=.54*(i-(n-1)/2) if j<12 else .54*(i-14 if i<9 else i-4)
            v=y+ELLIPSE*u*u;a=atan(2*ELLIPSE*u)
            group(K+'22 Stalls / 341 places • C–N')
            place(u,v,z,a,j,i)
            if i in (0,n-1):endplate(u,v,z,a,j,1 if u>0 else -1)
        group(K+'21 Stalls / raked floor')
    rear=curved(ELLIPSE,CENTRE+.534-PITCH*14,-10.711,10.711)
    prism('Cross aisle',rear+[(RIGHT,56.563),(LEFT,56.563)],M-.214,M,'weCarpet')
    group(K+'24 Stalls / control')
    # Recessed live sound position in the two split rear rows.
    block('Sound position',X-2.788,X+2.603,58.25,61.268,M-.404,M+.006,'weSlate')
    f=Face(X,60.413,pi)
    f.b(0,0,M+.791,4.647,.842,.086,'weWalnut','Console')
    for j in (-2.113,-.693,.713,2.107):f.b(j,0,M+.391,.078,.726,.77,'weCharcoal','Leg')
    for j in (-1,0,1):
        monitor(f,1.38*j,-.157,M+.843,.615)
        barstool(X+j*1.337,59.414,M,.532)
        for i in range(8):
            u=j*1.38+(i-3.5)*.102
            f.b(u,.243,M+.841,.012,.177,.009,'weNearBlack','Fader lane')
            f.b(u,.211+.055*sin(i+j),M+.854,.041,.023,.022,'weCream','Fader')
            f.b(u,.125,M+.851,.017,.017,.012,('wePink','weBlue','weGlow')[i%3],'VU')
def arc_rail(points,z,h=.831,w=.108,panel=True):
    for j,(a,b) in enumerate(zip(points,points[1:])):
        f,d=line(a,b)
        f.b(0,0,z+h-.213,d+.008,w+.034,.054,'weAlder','Cap')
        f.rod((-d/2,0,z+h),(d/2,0,z+h),.027,'weBrass',10)
        if panel:
            f.l(0,0,z-.289,z+h-.231,d+.01,w,'weWalnut','Curved apron')
            f.b(0,0,z-.247,d+.019,w+.043,.038,'weBrass','Trim')
            for i in range(6):
                m=('weTeak','weBronze','weCedar','weWalnut')[(i+j)%4]
                f.b((i-2.5)*d/6,-.5*w,z+.116,d/7,.029,.663,m,'Beading')
                if not (i+j)%5:f.b((i-2.5)*d/6,-.5*w-.02,z+.216,.026,.037,.027,'weGlow','Aisle pearl')
        if not j%2 or d>.676:
            f.rod((-d/2,0,z+h-.24),(-d/2,0,z+h),.016,'weBrass',8)
def circle():
    group(K+'25 Circle / split rows A–E')
    # Front parapet is set forward to leave a continuous inspection aisle.
    start=65.228;full=curved(CB,start,-8.345,8.345)
    prism('Circle deck',full+[(X+8.345,56.544),(X-8.345,56.544)],U-.321,U-.134,'weUmber')
    arc_rail(full,U)
    raked(start,CB,U,start-(YB+.571),'weCarpet',-8.345,8.345)
    for j,n in enumerate(CIRCLE):
        y=YB-PB*j;z=U+.312*j
        raked(y+.572,CB,z,PB+.001,'weCarpet',-8.345,8.345,.351)
        for s in (-1,1):
            for i in range(n):
                u=s*(.878+.538*i);a=atan(2*CB*u);v=y+CB*u*u
                place(u,v,z,a,2*j,i)
                if i==0:endplate(u,v,z,a,j,-s)
        if j:
            block('Intermediate riser',X-.529,X+.529,y+.57,y+.926,z-.316,z-.156,'weCarpet')
            for dt,h in ((.555,z),(.904,z-.156)):
                box('Edge',(X,y+dt,h+.003),(1.064,.039,.006),'weAsh')
    rear=curved(CB,YB+.573-PB*5,-8.345,8.345)
    prism('Circle rear aisle',rear+[(X+8.345,56.542),(X-8.345,56.542)],U-.146,U+1.248,'weCarpet')
    for s in (-1,1):
        for j in (0,2,4):
            y=YB-j*PB;z=U+.312*j
            balustrade((X+s*.524,y+.427),(X+s*.524,y-.428),z,z,.846,'weBrass',.023,.009,.842)
        group(K+'26 Circle / slips and galleries')
        x=X+s*9.786
        # Paired high and low side slips. One stepped wall faces the stage.
        xa,xb=sorted((X+s*8.335,X+s*10.711))
        block('Return',xa,xb,56.569,64.248,U-.277,U+1.248,'weCarpet')
        for i in range(8):
            u=s*9.823;y=63.662-i*.566
            place(u,y,U+1.248,s*.992,0,i)
        arc_rail([(X+s*8.668,59.366+.564*i) for i in range(9)],U+1.248,.888,.149)
        for i in range(8):
            y=64.248+i*.289
            block('Return step',xa,xb,y,y+.289,U-.321,U+1.248-.156*(i+1),'weCarpet')
            box('Nosings',((xa+xb)/2,y+.252,U+1.251-.156*(i+1)),(xb-xa,.046,.005),'weBronze')
        # Four slips on each lower flanking gallery, two pairs.
        block('Gallery',xa,xb,66.552,73.684,U-.326,U,'weCarpet')
        for i in range(4):
            y=70.716+.582*i+.169*(i//2)
            place(s*9.363,y,U,s*1.281,0,i)
        arc_rail([(X+s*8.337,67.038+.602*i)for i in range(12)],U,.849)
        arc_rail([(X+s*(8.335+.594*i),73.679)for i in range(5)],U)
        group(K+'25 Circle / split rows A–E')
    for j in range(16):
        x=X+(j-7.5)*1.06;y=64.83+CB*(x-X)**2
        overhead(x,y,U-.328,.064)
    for s in (-1,1):
        for j in range(5):overhead(X+s*9.266,68.543+1.019*j,U-.332,.065)
def walls():
    group(K+'27 Acoustic walls / fluted black fins')
    for s in (-1,1):
        f=Face(X+s*10.756,65.927,-s*pi/2)
        gaps=[(69.521,S,1.483),(66.965,B,1.347),(62.162,M,1.356)]
        if s<0:gaps=[(69.521,S,1.483),(62.162,M,1.354)]
        panel(f,18.932,1.507,U-.14,[(s*(65.927-y),w,z-.225,z+2.316)for y,z,w in gaps],.099,0,'weMask')
        high=[(68.854,U,1.438),(59.121,U+1.248,1.438)]
        panel(f,18.932,U-.14,14.866,[(s*(65.927-y),w,z-.009,z+2.316)for y,z,w in high],.099,0,'weMask')
        for y,z,w in gaps+high:
            q=f.offset(s*(65.927-y))
            for a in (-1,1):
                q.b(a*(.5*w+.045),.069,z+1.16,.105,.21,2.334,'weTeak','Jamb')
                q.b(a*(.5*w+.051),.174,z+1.156,.039,.028,2.33,'weCedar','Jamb line')
            q.b(0,.067,z+2.372,w+.194,.191,.113,'weTeak','Jamb')
            egress(q,z+2.557,.115)
            if s<0 or y==59.121:
                q.b(0,.036,z+1.046,w,.063,2.533,'weWalnut','Closed fire door')
                q.b(0,.073,z+1.036,.005,.026,2.533,'weNearBlack','Door shadow')
                for r in (-1,1):barrel(q,r*.097,.076,z+1.091,.075,.514,'weBrass')
            else:
                for r in (-1,1):
                    p=q.offset(r*(w*.5-.038),-.06,pi/2)
                    p.b(-.353,0,z+1.164,.693,.049,2.309,'weWalnut','Folded leaf')
                    p.b(-.344,0,z+.087,.641,.058,.154,'weBrass','Kick')
                    barrel(p,-.568,-r*.023,z+1.08,-r*.061,.412,'weBrass')
        for i in range(190):
            u=(i-94.5)*.0992
            for a,b,g in ((2.134,U-.276,gaps),(U-.28,14.391,high)):
                h=max([z+2.728 for y,z,w in g if abs(u-s*(65.927-y))<.5*w+.135]+[a])
                f.l(u,.086,h,b,.054,.079,'weNearBlack' if i%4 else 'weCharcoal','Fin')
    wall=Face(X,56.527,pi)
    wall.l(0,0,1.516,14.926,21.642,.15,'weMask','Rear wall')
    slats(wall,21.451,U+1.224,14.697,.075,.11,'weNearBlack','weCharcoal',.067)
    slats(wall,21.451,M,U-.331,.076,.11,'weNearBlack','weCharcoal',.067)
    for s in (-1,1):
        q=wall.offset(5.153*s)
        q.b(0,.141,U+2.285,1.497,.074,2.13,'weNearBlack','Door')
        egress(q,U+3.72,.147)
    for j in range(6):
        q=wall.offset((j-2.5)*1.193)
        grid(q,1.198,1.257,10.067,.219,1,1,'weNearBlack','weGlass')
        q.b(0,.287,9.418,1.197,.228,.076,'weAsh','Sill')
    # Dark ceiling, lighting bridges and three curving reflectors.
    block('Acoustic ceiling',LEFT,RIGHT,56.51,75.433,14.569,14.909,'weMask')
    for j in range(4):
        y=59.811+4.148*j
        for d in (-.333,.333):
            for z in (12.087,12.831):beam('Rig',(X-10.561,y+d,z),(X+10.561,y+d,z),.046,'weWear',9)
            for v in range(30):
                x=X-10.533+.701*v;z=12.087+.744*(v%2)
                beam('Truss',(x,y+d,z),(x+.701,y+d,24.918-z),.029,'weWear',6)
        for i in range(18):
            x=X+(i-8.5)*1.105
            beam('Tie',(x,y-.334,12.108),(x,y+.334,12.108),.032,'weWear',6)
            beam('Upright',(x,y,12.088),(x,y,14.6),.027,'weCharcoal',6)
            if i%3!=1:recital.lantern(x,y,12.037,(X+(i-8.5)*.51,75.891,H+.236),'rigGel',i)
    for j in range(3):
        y=61.878+4.148*j
        def h(t):return 11.275+.058*t*t+.159*j
        for k in range(32):
            a=(k-16)*.606;b=a+.606
            z=h(a*.36);Z=h(b*.36)
            f=Face(X,y)
            f.poly([(a,z),(b,Z),(b,Z+.136),(a,z+.136)],-1.137,1.137,'wePlaster','Acoustic raft')
            if k%3==1:
                for d in (-.777,.777):overhead(X+a+.303,y+d,(z+Z)/2-.017,.077)
                for d in (-.869,.869):beam('Suspension',(X+a,y+d,z+.114),(X+a,y+d,14.624),.009,'weWear',5)
            if k in (0,31):
                x=X+(-9.697 if k==0 else 9.697)
                beam('Edge',(x,y-1.137,z+.067),(x,y+1.137,z+.067),.069,'wePlaster',10)
    for i,j,z in [(2,60.326,5.962),(2,63.368,6.123),(3,67.721,10.736),(3,70.457,10.282),(3,60.761,11.026)]:
        for k in range(i):
            x=X+(k-.5*(i-1))*16/i
            area('House lights',(x,j,z),95 if i==2 else 162,15.3/i,2.631,color=(1,.794,.678))
    for s in (-1,1):
        area('Balcony trim',(X+s*8.738,70.996,6.246),71,1.02,4.231)
        area('Uplight to cloud',(X+s*5.617,67.16,8.434),83,4.018,9.253,target=(X+s*5.617,66.975,13.59),color=(1,.684,.548))
import recital
def stage(split=False,with_apron=True):
    import pit_shell as well
    if with_apron:well.structure()
    group(K+'28 Stage / 9.13 metre proscenium')
    block('Stage floor',-14.669,9.571,75.392,84.743,H-.131,H,'weDance')
    block('Stage core',-14.669,9.571,75.841,84.743,2.079,H-.131,'weDance')
    for k in range(60):
        u=(k-29.5)*.179
        box('Floor board',(X+u,80.068,H+.001),(.002,9.345,.002),'weWear')
    well.house_steps()
    back=Face(X,75.452)
    panel(back,21.778,2.044,14.669,[(0,9.13,H-.006,H+7.235)],.209,-.061,'weMask')
    for s in (-1,1):
        f=Face(X+s*5.531,75.29,-s*.129)
        f.l(0,0,A,H+7.739,1.951,.276,'weWalnut','Timber proscenium')
        for i in range(18):
            u=(i-8.5)*.107
            f.l(u,.139,A,H+7.739,.105,.013,('weTeak','weCedar','weWalnut','weCedar','weTeak')[i%5],'Veneer')
        for u in (-.954,.957):f.l(u,.148,A,H+7.739,.027,.028,'weBrass','Inlay')
        for j in range(5):
            x=X+s*7.29
            box('Line array',(x,75.034,9.825-j*.346),(.767,.569,.333),'weCharcoal',(.092*j,0,0))
            box('Grille',(x,74.748,9.796-j*.348),(.613,.012,.251),'weWear')
    back.b(0,.214,H+7.472,9.171,.288,.474,'weWalnut','Portal head')
    back.b(0,.364,H+7.252,9.156,.023,.033,'weBrass','Inlay')
    recital.soft_goods(X,H)
    recital.surround(X,H)
    block('Fly rear wall',-14.556,9.591,84.741,84.903,H,21.276,'weNearBlack')
    block('Fly grid',-14.562,8.497,75.402,84.748,H+18,H+18.124,'weBlackBox')
    for r in range(27):
        y=75.664+r*.337
        beam('Flying bar',(X-7.813,y,15.792),(X+7.813,y,15.792),.033,'weWear',8)
        for s in (-1,0,1):beam('Lift line',(X+s*7.434,y,15.788),(X+s*7.434,y,21.262),.013,'weAsh',5)
    recital.lamps(X,H)
    f=Face(*recital.ANCHOR)
    recital.piano(f,H+.002,split)
    recital.views(f,H+.002)
    # Three stage marks and two wedges on the circular platform.
    for j in (-1,0,1):
        box('Mark',(X+j*3.6,74.33,H+.005),(.213,.024,.007),'weAsh')
        box('Mark',(X+j*3.6,74.28,H+.005),(.024,.116,.007),'weAsh')
    for s in (-1,1):
        f=Face(X+s*3.852,73.761,s*.332)
        f.b(0,0,H+.167,.716,.479,.299,'weCharcoal','Wedge')
        f.b(0,0,H+.31,.679,.426,.027,'weWear','Grille')
        for i in range(9):f.b(0,(i-4)*.041,H+.326,.672,.019,.006,'weNearBlack','Port')
def views():
    reframe(79,(X+.015,64.576,8.594),(X,75.618,5.883),19.8)
    reframe(88,(X-1.203,74.94,5.185),(X+.246,62.433,6.017),17.6)
    reframe(89,(7.337,64.671,5.233),(X,74.683,5.579),18.8)
    camera(1320,'Bloomsbury • from row E',(7.407,69.154,4.421),(X-.505,75.257,5.998),19.5)
    camera(1321,'Bloomsbury • orchestral stalls',(X-6.953,72.373,A+1.63),(X+1.632,63.604,6.51),18.4)
    camera(1322,'Bloomsbury • side slips',(X+9.548,69.47,U+1.663),(X-.29,73.763,5.322),19.7)
    camera(1323,'Bloomsbury • the circle',(X-8.283,60.347,U+2.824),(X+1.594,68.186,6.665),18.5)
    camera(1324,'Bloomsbury • before the recital',(X+2.596,73.677,H+1.49),(X-.119,76.56,H+.937),30)
    camera(1326,'Bloomsbury • house lights low',(X-.016,64.619,5.074),(X+.018,75.91,5.484),23.4)
    camera(1327,'Bloomsbury • the piano waits',(X+.014,69.115,4.615),(X+.014,76.111,5.29),23.4)
    camera(1328,'Bloomsbury • from the first box',(X+8.877,68.473,U+1.612),(X+.019,74.945,5.498),24.6)
    camera(1329,'Bloomsbury • brass and velvet',(X-5.107,72.127,3.373),(X+2.413,63.277,5.563),24.9)
    camera(1325,'Bloomsbury • green room side',(-11.997,72.626,A+1.635),(X+3.511,66.764,6.221),19.5)
def build():
    pit();circle();walls();stage(with_apron=False);views()
    import pit_play
    pit_play.standby()
