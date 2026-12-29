"""PROJECT UCL · Wilkins west front, returns and lantern.
Local origin = mid point of the ten front axes, at court level.
Evidence and limits are in 01_Research/portico.md. All geometry is in metres.
"""
from math import pi, sin, cos, atan2, sqrt, hypot, acos
import random
import geo
from geo import box,cyl,beam,sphere,torus,group,mesh,label

TAU=pi*2
RISER=0.165
BASE=33*RISER
R1=11*RISER
R2=17*RISER
PITCH=2.54
SIDE=4.5*PITCH
DOME_Y=15.50
ORDER=9.15
SOFFIT=BASE+ORDER
FRONT=8.40
COLS=[((i-4.5)*PITCH,0) for i in range(10)]+[(sg*SIDE,PITCH) for sg in (-1,1)]

def block(x1,x2,y1,y2,z1,z2,mat='stone',b=0,n='Ashlar'):
    box(n,((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(x2-x1,y2-y1,z2-z1),mat,bevel=b)

def rings_mesh(n,rings,mat,smooth=True,cap=True):
    """Rings in anticlockwise order as seen from above, progressing upwards."""
    k=len(rings[0])
    f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(rings)-1) for j in range(k)]
    if cap:
        f+=[tuple(range(k-1,-1,-1)),tuple(range((len(rings)-1)*k,len(rings)*k))]
    mesh(n,[p for row in rings for p in row],f,mat,smooth=smooth)

def revolve(n,x,y,profile,mat,segments=48,smooth=True):
    rings_mesh(n,[[(x+r*cos(TAU*i/segments),y+r*sin(TAU*i/segments),z) for i in range(segments)] for r,z in profile],mat,smooth)

def triangle(n,w,fy,by,z,h,mat):
    vs=[(x,y,d) for y in (fy,by) for x,d in ((-w/2,z),(w/2,z),(0,z+h))]
    mesh(n,vs,[(0,1,2),(3,5,4),(0,3,4,1),(0,2,5,3),(1,4,5,2)],mat)

def stairs(draft):
    group('02 Wilkins / 01 Return flights and cenotaph')
    # Lower plinth treads and recessed WWI panel. Antinous & Discophoros stand on the upper pair.
    for i in range(3):
        block(-7.5,7.5,-10.12+i*.305,-7.96,-.04,(i+1)*RISER,'step',.009)
    block(-5.96,5.96,-9.165,-7.925,.495,2.91,'stone')
    block(-5.93,5.93,-9.265,-7.925,.495,.856,'granite',.012)
    block(-6,6,-9.315,-7.91,.83,.91,'trim',.01)
    block(-5.95,5.95,-9.25,-7.915,2.715,2.80,'soot',.01)
    block(-6,6,-9.30,-7.87,2.8,2.99,'trim',.018)
    block(-5.93,5.93,-8.90,-7.82,2.99,3.25,'stone',.008)
    block(-5.93,5.93,-8.60,-7.82,3.25,3.50,'trim',.008)
    block(-5.93,5.93,-8.32,-7.82,3.50,3.665,'stone',.01)
    block(-5.85,5.85,-7.955,-5.24,-.02,R2,'step',.006)
    # Main flight. The risers traverse the entire central bay and the upper steps widen.
    for i in range(16):
        hw=5.79 if i<13 else 12.79-(i-13)*.29
        y=-5.24+i*.28
        z=R2+(i+1)*RISER
        block(-hw,hw,y,-.74,-.025,z-.055,'step')
        if draft:
            block(-hw,hw,y-.018,y+.283,z-.055,z,'step')
        else:
            chunks=7 if i<13 else 15
            for a in range(chunks):
                x0=-hw+2*hw*a/chunks
                block(x0+.002,x0+2*hw/chunks-.002,y-.017,y+.28,z-.055,z,'step',.007)
            block(-hw,hw,y-.004,y+.04,z-.078,z-.055,'soot')
            # Damp vertical risers and the lighter, worn, round-nosed leading edge.
            block(-hw+.003,hw-.003,y-.004,y+.021,z-RISER+.002,z-.076,'granite')
            block(-hw+.004,hw-.004,y-.021,y+.049,z-.024,z+.001,'trim',.005)
            for a in range(1,chunks):
                xx=-hw+2*hw*a/chunks
                block(xx-.002,xx+.002,y-.005,y+.009,z-RISER+.002,z-.078,'mortar')
    # From below the front-left and front-right flights turn horizontally towards centre.
    for s in (-1,1):
        for i in range(11):
            y=-10.05+i*3.2/11
            z=(i+1)*RISER
            box('Lower tread',(s*9.50,y+.146,z*.5),(4.26,.296,z),'step',bevel=.007)
            if not draft:
                box('Bullnose',(s*9.5,y+.011,z-.028),(4.26,.059,.054),'trim',bevel=.009)
                box('Rain shadow',(s*9.5,y-.001,z-.092),(4.25,.014,.095),'granite')
                for dx in (-.74,.74):
                    box('Harness joint',(s*9.5+dx,y+.135,z+.0005),(.006,.255,.0017),'mortar')
        box('Half landing',(s*9.84,-5.075,R1/2),(3.58,3.55,R1),'step',bevel=.01)
        box('Half landing inboard infill',(s*7.71,-7.407,R1/2),(.68,1.114,R1),'step',bevel=.006)
        for i in range(6):
            x=8.05-(i+.5)*2.20/6
            z=R1+(i+1)*RISER
            box('Quarter-turn return flight',(s*x,-6.59,z/2),(2.20/6+.001,2.70,z),'step',bevel=.007)
        # Blocks supporting the side platforms and their moulded arrises.
        box('Return podium',(s*9.83,-3.44,2.33),(8.08,3.60,4.66),'stone')
        box('Plinth offset',(s*9.83,-3.44,4.64),(8.20,3.71,.13),'soot',bevel=.011)
        box('Return capping',(s*9.83,-3.44,4.79),(8.34,3.81,.19),'trim',bevel=.012)
        box('Upper platform',(s*9.56,-2.83,4.912),(7.55,2.75,.084),'step',bevel=.007)
        box('West podium shoulder',(s*13.87,2.525,2.33),(3.90,7.95,4.66),'stone')
        box('West podium coping',(s*13.87,2.525,4.758),(4.05,8.10,.202),'trim',bevel=.018)
        box('South cheek return',(s*12.80,-6.89,1.44),(2.35,3.70,2.88),'stone')
        box('South cheek coping',(s*12.80,-6.89,2.867),(2.51,3.79,.154),'trim',bevel=.012)
        for x in (6.54,12.74):
            for w,d,z0,z1,m in ((2.03,2.3,0,.48,'granite'),(1.96,2.23,.48,.79,'stone'),(1.85,2.12,.79,.92,'trim'),(1.73,2,.92,1.05,'stone'),(1.65,1.92,1.05,3.20,'stone'),(1.8,2.02,3.20,3.34,'trim'),(1.92,2.12,3.34,3.49,'stone'),(2.1,2.24,3.49,3.63,'trim')):
                box('West buttress',(s*x,-8.95,(z0+z1)/2),(w,d,z1-z0),m,bevel=.009)
            if not draft:
                for k in range(3):
                    zz=1.582+k*.54
                    box('Bed joint',(s*x,-9.91,zz),(1.65,.004,.009),'soot')
                    for a in (-1,1):
                        box('Buttress return joint',(s*x+a*.826,-8.95,zz),(.004,1.918,.009),'soot')
                # Surviving low boot scraper on the stair cheeks.
                for a in (-1,1):
                    xx=s*x+a*.198
                    beam('Scraper upright',(xx,-10.084,.476),(xx,-10.084,.654),.019,'iron',10)
                    sphere('Scraper scroll',(xx,-10.084,.654),(.029,.024,.043),'iron',9,6)
                    beam('Scraper brace',(xx,-10.084,.633),(xx,-9.983,.635),.015,'iron',9)
                box('Scraper blade',(s*x,-10.083,.618),(.397,.035,.055),'iron',bevel=.005)
        if not draft:
            statue(s)
            lamps(s*6.54,-8.69,3.63)
            lamps(s*8.18,1.15,BASE)
    # Stylobate. Keep the tri-level landing free of obstacles.
    block(-12.05,12.05,-.76,8.46,-.053,BASE-.073,'stone')
    if draft: block(-12.05,12.05,-.76,8.46,BASE-.073,BASE,'step')
    else:
        for j in range(10):
            for k in range(16):
                x=-12.05+k*24.1/16
                y=-.76+j*.922
                block(x+.002,x+24.1/16-.002,y+.002,y+.920,BASE-.073,BASE,'step',.004)
        rail((-5.75,-8.12),(5.75,-8.12),3.665,10)
        for s in (-1,1):
            rail((s*5.95,-1.25),(s*11.35,-1.25),BASE-.16,5)
            rail((s*11.8,-.50),(s*11.8,5.05),BASE,5)
        for j,line in enumerate(['THIS INSCRIPTION IS PLACED HERE TO PERPETUATE THE','MEMORY OF THE MEMBERS OF THE COLLEGE AND OF','THE MEDICAL SCHOOL WHO DIED IN THE SERVICE','OF THEIR COUNTRY DURING THE YEARS 1914–1919']):
            label('War memorial / line %02d'%(j+1),line,(0,-9.183,2.555-.133*j),.137,'soot')
        for j in range(3):
            # The memorial stone spans two courses. No bed or head joint crosses its lettering.
            z=1.12+j*.59
            spans=[(-5.92,-2.073),(2.073,5.92)] if j==2 else [(-5.92,5.92)]
            for a,b in spans:block(a,b,-9.171,-9.165,z,z+.005,'soot')
            if j==2:
                block(-2.072,2.072,-9.178,-9.158,2.055,2.686,'stone',.003)
                for a in (-2.076,2.072):block(a,a+.004,-9.172,-9.156,2.052,2.694,'soot')
                block(-2.073,2.073,-9.172,-9.155,2.052,2.056,'soot')
            for k in range(-4,5):
                x=(k+.5*(j%2))*1.38
                if abs(x)<5.8 and not(j>=1 and abs(x)<2.13):
                    block(x,x+.005,-9.171,-9.165,1.128+j*.59,1.709+j*.59,'soot')

def plain_order():
    for x,y in COLS:
        box('Plinth',(x,y,BASE+.095),(1.35,1.35,.19),'trim')
        cyl('Attic base',(x,y,BASE+.32),.61,.26,'trim',32)
        cyl('Shaft',(x,y,BASE+4.29),.50,7.68,'stone',32,.418)
        cyl('Capital',(x,y,BASE+8.52),.45,.81,'pale',24,.71)
        box('Abacus',(x,y,SOFFIT-.12),(1.43,1.43,.24),'trim')

def building(draft):
    group('02 Wilkins / 03 Octagon and library portal')
    # Octagon footprint from OSM way 877709712, regularised along axis.
    plan=[(-12.1,FRONT),(12.1,FRONT),(12.1,23.49),(7.87,26.94),(-7.87,26.94),(-12.1,23.49)]
    rings_mesh('Octagon', [[(x,y,z) for x,y in plan] for z in (-.08,15.9)],'stone',False)
    for s in (-1,1):
        box('Anta',(s*11.74,6.52,(SOFFIT+BASE)*.5),(.72,3.84,SOFFIT-BASE),'stone')
        for z,w,h in [(BASE+.2,1.02,.4),(BASE+.45,.94,.11),(SOFFIT-.43,.98,.12),(SOFFIT-.17,1.17,.34)]:
            box('Anta cap',(s*11.66,4.89,z),(w,.98,h),'trim',bevel=.008)
    # Deep reveal and two timber leaves below the library transom.
    block(-1.84,1.84,8.20,8.425,BASE,BASE+5.77,'shadow')
    block(-1.67,1.67,8.17,8.24,BASE,BASE+5.54,'darkglass')
    for s in (-1,1):
        box('Library door',(s*.811,8.097,BASE+1.681),(1.611,.168,3.362),'door',bevel=.014)
        for j in range(3):
            box('Portland door case',(s*(1.76+j*.139),8.093+j*.071,BASE+2.885),(.172,.485,.01+5.77),'pale' if j!=1 else 'trim',bevel=.011)
        if not draft:
            for h in (.71,2.29):
                for dx in (-.337,.337):
                    box('Raised door stiles',(s*.811+dx,8.004,BASE+h),(.572,.038,1.065 if h<1 else 1.716),'wood',bevel=.02)
                    box('Coffered door face',(s*.811+dx,7.977,BASE+h),(.439,.029,.952 if h<1 else 1.57),'door',bevel=.01)
            beam('Handle',(s*.184,7.906,BASE+1.065),(s*.184,7.906,BASE+1.70),.027,'brass',12)
            for zz in (1.065,1.70): beam('Handle fastener',(s*.184,8.04,BASE+zz),(s*.184,7.889,BASE+zz),.027,'brass',10)
            for i in range(9):
                z=BASE+.51+.872*i
                box('Bed joint',(s*7.04,8.391,z),(9.655,.016,.012),'mortar')
            for zz,hh,dx in ((BASE+.12,.24,.26),(BASE+1.06,.082,.16),(BASE+1.155,.057,.13),(BASE+6.55,.13,.15),(BASE+6.70,.095,.24)):
                box('Running wall mould',(s*7.073,8.409-dx/2,zz),(9.79,dx,hh),'trim',bevel=.007)
    for i in range(-3,4): box('Transom grille',(i*.421,8.097,BASE+4.44),(.044,.106,2.196),'iron')
    for z in (3.34,4.41,5.5): box('Bronze transom',(0,8.07,BASE+z),(3.399,.195,.091),'iron')
    for z,w,d,h in ((5.79,4.27,.646,.2),(5.947,4.45,.714,.079),(6.161,4.59,.766,.335),(6.408,4.824,.812,.136),(6.547,5.024,.905,.14)):
        box('Portal lintel',(0,8.41-d/2,BASE+z),(w,d,h),'trim' if h<.2 else 'stone',bevel=.008)
    # Rear roof and weatherings behind the tympanum.
    for z,offset,h,mat in ((14.98,.046,.842,'stone'),(15.48,.119,.164,'trim'),(15.668,.254,.211,'pale'),(15.91,.3,.28,'lead')):
        rings_mesh('Octagon eaves',[[(x*(1+offset/12),(y-16)*(1+offset/12)+16,k) for x,y in plan] for k in (z-h/2,z+h/2)],mat,False)
    if not draft:
        for s in (-1,1):
            for dx in (4.3,8.54):
                x=s*dx
                for i in range(6): box('Bench slat',(x,7.12+.073*i,BASE+.449),(2.91,.062,.055),'wood',bevel=.008)
                for i in range(5): box('Seat back',(x,7.54+.021*i,BASE+.545+.085*i),(2.91,.057,.071),'wood',bevel=.008)
                for j in (-1,1):
                    for yy in (7.17,7.524): beam('Bench leg',(x+j*1.05,yy,BASE),(x+j*1.05,yy,BASE+.44),.035,'iron')
                    beam('Bench spine',(x+j*1.05,7.51,BASE+.38),(x+j*1.05,7.665,BASE+.949),.026,'iron')

def entablature(draft):
    group('02 Wilkins / 04 Pediment and entablature')
    # Frieze, architrave, drip and crown. Front fascia runs right through the end returns.
    profile=[(0,.126,12.016,'trim'),(.126,.356,11.99,'stone'),(.356,.40,12.041,'pale'),(.40,.647,12.058,'stone'),(.647,.721,12.109,'pale'),(.721,.789,12.171,'trim'),(.789,1.277,12.061,'stone'),(1.277,1.328,12.153,'trim'),(1.328,1.411,12.259,'pale'),(1.411,1.631,12.173,'soot'),(1.631,1.709,12.402,'trim'),(1.709,1.825,12.492,'pale'),(1.825,1.881,12.523,'soot'),(1.881,2.03,12.549,'trim')]
    for z0,z1,w,m in profile:
        y0=-w+SIDE
        block(-w,w,y0,17.74,SOFFIT+z0,SOFFIT+z1,m)
    crest=SOFFIT+2.03
    triangle('Tympanum',24.96,-.675,17.63,crest-.018,2.50,'pale')
    for s in (-1,1):
        tilt=atan2(2.50,12.52)
        run=hypot(12.52,2.5)+.065
        for off,y,h,d,m in ((-.146,-.749,.2,.313,'soot'),(-.087,-.899,.097,.21,'trim'),(.043,-.98,.114,.34,'pale'),(.146,-1.035,.099,.397,'trim'),(.235,-1.111,.10,.37,'pale'),(.314,-.989,.074,.68,'lead')):
            box('Raking cornice',(s*6.26,y,crest+1.250+off),(run,d,h),m,rot=(0,s*tilt,0))
        box('Lead roof',(s*6.26,8.371,crest+1.25+.221),(run,18.22,.11),'lead',rot=(0,s*tilt,0))
        if not draft:
            for i in range(29):
                x=s*(i+.63)*12.51/29
                z=crest+.298+2.5*(1-abs(x)/12.52)
                box('Rolled lead seam',(x,8.432,z),(.037,18.34,.053),'slate')
            for i in range(74):
                x=s*(i+.5)*12.31/74
                box('Raking dentil',(x,-.9,crest+2.5*(1-abs(x)/12.52)-.163),(.095,.239,.119),'trim',rot=(0,s*tilt,0))
    if draft: return
    for i in range(108):
        x=(i-53.5)*24.49/108
        box('Dentil',(x,-.842,SOFFIT+1.525),(.134,.27,.248),'pale',bevel=.003)
    for s in (-1,1):
        for i in range(77): box('Return dentil',(s*12.298,-.615+.231*i,SOFFIT+1.525),(.267,.137,.248),'pale')
    for i in range(28):
        x=(i-13.5)*PITCH/3
        beam('Rosette',(x,-.69,SOFFIT+.464),(x,-.813,SOFFIT+.464),.103,'trim',14)
        for j in range(7):
            a=TAU*j/7
            sphere('Petal',(x+.071*cos(a),-.813,SOFFIT+.464+.071*sin(a)),(.037,.031,.035),'pale',7,4)
        sphere('Boss',(x,-.824,SOFFIT+.464),(.057,.041,.057),'stone',10,6)
    # Recessed coffer system following the original 9 x 3 scheme.
    for j in range(3):
        for i in range(9):
            x=(i-4)*PITCH
            y=(j+.5)*2.61+.102
            for width,depth,h,m in [(2.53,.283,.185,'stone'),(1.97,.116,.143,'trim'),(1.746,.172,.087,'pale'),(1.431,.066,.051,'stone')]:
                for s in (-1,1):
                    box('Coffer border',(x+s*(width-depth)/2,y,SOFFIT-h/2),(depth,width,h),m)
                    box('Coffer border',(x,y+s*(width-depth)/2,SOFFIT-h/2),(width-2*depth,depth,h),m)
            cyl('Centre rose',(x,y,SOFFIT-.025),.143,.05,'pale',16)
            for k in range(8):
                a=TAU*k/8
                sphere('Plaster flower',(x+.186*cos(a),y+.186*sin(a),SOFFIT-.051),(.080,.080,.061),'trim',8,4)

def cupola(draft):
    group('02 Wilkins / 05 Drum and glazed cupola')
    yc=DOME_Y
    drum=[(7.095,15.66),(7.095,16.43),(6.935,16.45),(6.935,17.41),(6.65,17.52),(6.63,18.27),(6.404,18.75),(6.395,20.056),(6.585,20.072),(6.61,20.17),(6.758,20.24),(6.762,20.39),(6.38,20.415),(6.38,20.607),(6.18,20.62),(6.18,20.8),(5.975,20.81),(5.975,21.01),(5.715,21.02),(5.715,21.207),(5.417,21.213),(5.417,21.41)]
    revolve('Drum',0,yc,drum,'stone',96,False)
    theta=acos(1.308/5.192)
    def pt(t,a,dr=0):
        r=(5.192+dr)*cos(theta*t)
        return (r*cos(a),yc+r*sin(a),21.39+(5.93+dr)*sin(theta*t))
    if draft:
        rings_mesh('Cupola',[[pt(t/15,TAU*i/48) for i in range(48)] for t in range(16)],'lead',True)
    else:
        for z,r in [(17.48,6.807),(18.66,6.438),(20.125,6.628),(20.352,6.764),(21.03,5.957),(21.36,5.48)]:
            torus('Drip',(0,yc,z),r,.043,'lead' if z>20.2 else 'trim',96,6)
        for k in range(24):
            a=k*TAU/24
            for da,db,m,d in [(-.131,-.073,'lead',.009),(-.073,.073,'glass',.0),(.073,.131,'lead',.009)]:
                faces=[]; verts=[]
                for j in range(25):
                    verts.extend(pt(j/24,a+da+(db-da)*h/4,d) for h in range(5))
                    if j: faces.extend(((j-1)*5+h,(j-1)*5+h+1,j*5+h+1,j*5+h) for h in range(4))
                mesh('Clerestory lights',verts,faces,m,True)
            for offset,radius,material,dr in [(-.076,.041,'slate',.043),(.076,.041,'slate',.043),(.131,.091,'lead',.068),(.103,.027,'trim',.05),(.159,.027,'trim',.05),(0,.013,'lead',.018)]:
                for j in range(24):
                    beam('Meridian rib',pt(j/24,a+offset,dr),pt((j+1)/24,a+offset,dr),radius,material,7)
            for j in range(20):
                for da,db in ((-.076,0),(0,.076)):
                    beam('Glazing bars',pt(j/20,a+da,.033),pt(j/20,a+db,.033),.021,'lead',6)
            for j in range(5):
                t=.018+.014*j
                sphere('Palm finial on dome foot',pt(t,a+.131,.142),(.10-.012*j,.10-.012*j,.079),'lead',8,5)
    group('02 Wilkins / 06 Lantern and flag')
    revolve('Lantern',0,yc,[(1.352,27.025),(1.388,27.247),(1.49,27.31),(1.49,27.48),(1.258,27.55),(1.112,27.696),(1.109,29.47),(1.199,29.513),(1.197,29.653),(1.25,29.692),(1.25,29.796),(1.084,29.836),(.86,30.03),(.63,30.19),(.443,30.224),(.437,30.439),(.228,30.485),(.189,30.669),(.123,30.772)],'lead',64)
    if not draft:
        for j in range(16):
            a=TAU*j/16
            x=1.131*cos(a);y=yc+1.131*sin(a)
            cyl('Lantern reeded pier',(x,y,28.57),.066,1.903,'trim',12)
            for z in (27.649,29.406): cyl('Necking',(x,y,z),.105,.131,'stone',14)
            for k in range(3):
                da=a+TAU*k/48
                beam('Lantern fret',(1.321*cos(da),yc+1.321*sin(da),27.077),(1.461*cos(da),yc+1.461*sin(da),27.388),.043,'slate',7)
        for radius,z in ((1.51,27.44),(1.224,29.49),(1.262,29.781),(.881,30.021),(.442,30.398)):
            torus('Lantern band',(0,yc,z),radius,.037,'trim',64,6)
    sphere('Pine cone',(0,yc,30.84),(.177,.177,.284),'brass',12,8)
    # The flagstaff is rooted in the ridge of the pediment, in front of the dome.
    cyl('Guyed mast',(0,.04,22.964),.039,7.44,'sash',12,.031)
    sphere('Mast ball',(0,.04,26.731),(.061,.061,.078),'brass',10,6)
    if not draft:
        for s in (-1,1):
            beam('Stay',(0,.04,22.573),(s*2.683,.09,18.972),.006,'iron',5)
        # A curved cloth surface. Inset letters follow the same folds as the field.
        def fabric(u,t,dy=0):
            xx=-.032-1.952*u+.054*sin(t*5.63+u*4.14)*u
            yy=.021+.326*u+.224*sin(10.28*u+t*.936)*(.69*u+.28)+.07*sin(u*19+t*2.25)*u+dy
            zz=25.217+1.301*t-.413*u+.088*sin(5.52*u+t*1.76)*u-.07*u*u
            return xx,yy,zz
        vs=[];fs=[]
        for j in range(19):
            for i in range(52):
                vs.append(fabric(i/51,j/18))
                if i*j:fs.append((j*52+i-1,j*52+i,(j-1)*52+i,(j-1)*52+i-1))
        mesh('University flag',vs,fs,'ucl',True)
        for j in (0,1):
            for i in range(51):beam('Selvedge',fabric(i/51,j),fabric((i+1)/51,j),.006,'lilac',5)
        for t in (.019,.50,.98):
            p=fabric(0,t)
            beam('Halyard',(0,.04,p[2]),p,.018,'sash',7)
        def ink(poly):
            for a,b in zip(poly,poly[1:]):
                x,z=a;xx,zz=b
                n=max(1,int(hypot(xx-x,zz-z)*50))
                ps=[fabric(.802-.611*(x+(xx-x)*k/n),.367+.319*(z+(zz-z)*k/n),-.011) for k in range(n+1)]
                for u,v in zip(ps,ps[1:]):beam('Flag embroidery',u,v,.032,'inkwhite',6)
        ink([(0,1),(0,.33)]+[(.136+.136*cos(pi+pi*j/12),.33+.291*sin(pi+pi*j/12)) for j in range(1,13)]+[(.272,1)])
        ink([(.494+.148*cos(.57+(TAU-1.14)*j/24),.51+.458*sin(.57+(TAU-1.14)*j/24)) for j in range(25)])
        ink([(.72,1),(.72,.069),(.972,.069)])

def build(draft=False):
    stairs(draft)
    group('02 Wilkins / 02 Corinthian order')
    if draft: plain_order()
    else: order()
    building(draft)
    entablature(draft)
    cupola(draft)
    if not draft: campaign()

def path_tube(n,ps,rs,mat,sides=7):
    """Parallel-transported swept section for an acanthus rib, scroll, or draped cast."""
    def minus(a,b):return tuple(u-v for u,v in zip(a,b))
    def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def unit(a):
        l=max(1e-8,sqrt(sum(i*i for i in a)))
        return tuple(t/l for t in a)
    rings=[];u=(0,0,1)
    for i,p in enumerate(ps):
        tangent=unit(minus(ps[min(i+1,len(ps)-1)],ps[max(i-1,0)]))
        v=cross(tangent,u)
        if sum(t*t for t in v)<.00001: v=cross(tangent,(0,1,0))
        v=unit(v);u=unit(cross(v,tangent))
        rings.append([tuple(p[k]+rs[i]*(cos(TAU*j/sides)*u[k]+sin(TAU*j/sides)*v[k]) for k in range(3)) for j in range(sides)])
    rings_mesh(n,rings,mat)

def acanthus(a,z,r0,h,spread,tip,mat='trim'):
    """Ribbed three-dimensional lamina with five deeply cut lobes, turned-over lip, veins and midrib."""
    # station in height, relative outward displacement, half-width
    rows=[(0,0,.43),(.14,.033,.50),(.29,.061,.74),(.303,.071,.39),(.448,.122,.94),(.467,.139,.61),(.60,.234,1),(.618,.249,.66),(.739,.414,.877),(.749,.432,.53),(.854,.556,.689),(.925,.713,.55),(.967,.888,.481),(.923,1.018,.35),(.832,1.084,.132),(.784,1.051,.009)]
    def leaf(j,u,back=False):
        v,r,w=rows[j]
        tang=u*w*spread
        radial=(r0+tip*r+.021*cos(u*3*pi)*(.48+.54*w)+.023*(1-u*u)+.024*abs(u)**2-.014*back)
        zz=z+h*v-.045*abs(u)**1.86*w+.013*cos(2.5*pi*u)*w
        return (radial*cos(a)-tang*sin(a),radial*sin(a)+tang*cos(a),zz)
    verts=[];fs=[];n=12;ns=len(rows);stride=n+1
    for back in (False,True):
        base=len(verts)
        for j in range(ns):
            for i in range(n+1):
                verts.append(leaf(j,i*2/n-1,back))
                i0=base+j*stride+i
                if j*i:
                    f=(i0-stride-1,i0-stride,i0,i0-1)
                    fs.append(f[::-1] if back else f)
    count=ns*stride
    for i in range(ns-1):
        idx=i*stride
        fs.extend([(idx,idx+stride,idx+stride+count,idx+count),(idx+n,idx+n+count,idx+n+stride+count,idx+n+stride)])
    for i in range(n):
        t=(ns-1)*stride+i
        fs.extend([(i,i+count,i+1+count,i+1),(t,t+1,t+1+count,t+count)])
    mesh('Acanthus leaf',verts,fs,mat,True)
    jj=[0,1,2,4,6,8,10,11,12,13,14]
    path_tube('Midrib',[leaf(j,0) for j in jj],[.011,.013,.015,.016,.016,.014,.013,.011,.009,.007,.003],mat,6)
    for k in (4,6,8,10):
        for s in (-1,1):
            ps=[leaf(k-2,0),leaf(k-1,s*.34),leaf(k,s*.98)]
            path_tube('Leaf vein',ps,[.009,.006,.002],mat,5)

def order():
    with geo.prototype('W01 · Corinthian order / 1825 elevation'):
        box('Scamillus',(0,0,.071), (1.335,1.335,.142),'trim',bevel=.008)
        box('Plinth',(0,0,.164), (1.286,1.286,.053),'stone',bevel=.006)
        revolve('Double torus & scotia',0,0,[(.622,.184),(.62,.216),(.647,.233),(.659,.256),(.658,.28),(.646,.306),(.607,.321),(.598,.329),(.595,.35),(.57,.357),(.552,.374),(.543,.401),(.55,.416),(.57,.431),(.579,.438),(.579,.454),(.608,.467),(.61,.493),(.595,.508),(.563,.526),(.547,.531),(.547,.547),(.518,.553),(.505,.585),(.498,.638)],'trim',88)
        for z,r in ((.206,.622),(.349,.595),(.449,.583),(.527,.55)):
            torus('Astragal',(0,0,z),r,.008,'pale',72,5)
        # Canonical 24 channels. The flute cutter stops in a round head and foot and
        # the true radius decreases non-linearly within each drum, never by object scaling.
        rings=[]
        H=7.437
        intervals=[(0,0,0),(.009,.156,0),(.020,.61,0),(.038,.891,0),(.075,1,0)]
        for i in range(1,9):
            z=H*i/9
            intervals.extend([(z-.01,1,0),(z-.003,1,.002),(z,1,.005),(z+.003,1,.002),(z+.01,1,0)])
        intervals.extend([(H-.077,1,0),(H-.041,.921,0),(H-.019,.54,0),(H-.007,.29,0),(H,0,0)])
        for z,f,joint in intervals:
            ring=[]
            for k in range(24):
                for u in (-.50,-.44,-.428,-.37,-.296,-.169,0,.169,.296,.37,.428,.44):
                    a=(k+u)*TAU/24
                    t=z/H
                    groove=.0315*sqrt(max(0,1-(u/.435)**2))*f
                    r=(.497-.087*t+.0185*sin(pi*t)-groove*(1-.122*t)-joint)
                    ring.append((r*cos(a),r*sin(a),.577+z))
            rings.append(ring)
        rings_mesh('Fluted shaft · nine beds',rings,'stone')
        revolve('Collarino',0,0,[(.409,8.012),(.428,8.058),(.447,8.078),(.454,8.093),(.455,8.114),(.447,8.129),(.417,8.141),(.417,8.225),(.445,8.365),(.461,8.589),(.511,8.745),(.536,8.896),(.579,8.974),(.593,9.021)],'stone',72)
        for z,r,w in ((8.064,.42,.015),(8.128,.431,.015),(8.158,.42,.01),(8.961,.568,.017)):
            torus('Beaded neck',(0,0,z),r,w,'trim',72,6)
        for i in range(48):
            a=TAU*i/48
            sphere('Pearl and reel',(.43*cos(a),.43*sin(a),8.154),(.019,.019,.017),'pale',7,4)
        for i in range(8):
            a=i*TAU/8
            acanthus(a,8.135,.399,.393,.150,.183,'pale')
            acanthus(a+pi/8,8.241,.411,.554,.167,.216,'trim')
            # Vase stems bending into the two volutes at each corner.
            aa=a+pi/8
            path_tube('Cauliculus',[(r*cos(aa),r*sin(aa),z) for r,z in ((.442,8.54),(.485,8.678),(.504,8.765),(.569,8.84))],[.042,.051,.063,.041],'pale',9)
            sphere('Calyx',(.538*cos(aa),.538*sin(aa),8.788),(.076,.076,.039),'trim',10,6)
        for i in range(4):
            a=i*pi/2
            acanthus(a,8.486,.441,.393,.103,.114,'stone')
            ca,sa=cos(a),sin(a)
            def p(x,y,z):return (x*ca-y*sa,x*sa+y*ca,z)
            for s in (-1,1):
                pts=[p(.46,s*.208,8.642),p(.51,s*.244,8.731),p(.54,s*.305,8.836),p(.586,s*.387,8.923)]
                rr=[.051,.047,.045,.039]
                for k in range(30):
                    t=k/29
                    theta=2.11-TAU*1.46*t
                    r=.125*(1-.942*t)
                    y=.538+cos(theta)*r
                    pts.append(p(.624+.028*cos(theta)+.038*t,s*y,8.851+sin(theta)*r))
                    rr.append(.033-.016*t)
                path_tube('Angular volute',pts,rr,'trim',10)
                # Broad carved scroll with projecting twin lips over a darker channel.
                for edge in (-1,1):
                    vv=[]
                    for k,point in enumerate(pts):
                        prev=pts[max(k-1,0)]
                        nex=pts[min(k+1,len(pts)-1)]
                        l=(nex[0]-prev[0])*(-sa)+(nex[1]-prev[1])*ca
                        h=nex[2]-prev[2]
                        length=max(.0001,hypot(l,h))
                        ww=rr[k]*.81*edge
                        vv.append((point[0]+ca*rr[k]*.89-sa*h/length*ww,point[1]+sa*rr[k]*.89+ca*h/length*ww,point[2]-l/length*ww))
                    path_tube('Volute arris',vv,[r*.255 for r in rr],'pale',6)
                sphere('Volute eye',pts[-1],(.024,.024,.024),'pale',9,5)
                under=[p(.419,s*.217,8.591),p(.495,s*.281,8.74),p(.518,s*.278,8.851)]
                for k in range(23):
                    t=k/22;theta=1.142+TAU*t*1.14
                    r=.087*(1-.899*t)
                    under.append(p(.56+.015*t,s*(.158+r*cos(theta)),8.846+r*sin(theta)))
                path_tube('Helix',under,[.032-.019*i/(len(under)-1) for i in range(len(under))],'pale')
            # Chamfered, concave-sided abacus and central flower.
            for k in range(12):
                th=TAU*k/12
                sphere('Abacus flower',p(.609,.067*cos(th),9.013+.067*sin(th)),(.039,.038,.037),'pale',9,6)
            sphere('Abacus rosette',p(.653,0,9.014),(.058,.058,.058),'trim',10,6)
        rr=[]
        for z,extent in [(8.963,.626),(8.989,.656),(9.011,.662),(9.034,.638),(9.053,.667),(9.121,.681),(9.149,.697)]:
            row=[]
            for j in range(4):
                aa=j*pi/2
                for i in range(17):
                    t=(i-8)/8
                    x=extent-.119*(1-t*t)
                    y=t*(extent-.051)
                    row.append((x*cos(aa)-y*sin(aa),x*sin(aa)+y*cos(aa),z))
            rr.append(row)
        rings_mesh('Cavetto abacus',rr,'trim',False)
        # Cast-iron ring and low uplights attached above the plinth.
        for j in range(8):
            a=TAU*j/8
            x=.675*cos(a);y=.675*sin(a)
            box('Column washer',(x,y,.58),(.19,.09,.119),'iron',rot=a+pi/2,bevel=.005)
            box('Washer diffuser',(x,y,.644),(.159,.079,.011),'glow',rot=a+pi/2)
            beam('Lamp shoe',(x,y,.527),(.579*cos(a),.579*sin(a),.305),.017,'iron')
        torus('Uplight band',(0,0,.508),.631,.019,'iron',64,6)
    for x,y in COLS:geo.instance('W01 · Corinthian order / 1825 elevation',(x,y,BASE))

def rail(a,b,z,count):
    for i in range(count+1):
        t=i/count
        x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
        revolve('Cast stanchion',x,y,[(.079,z),(.079,z+.061),(.055,z+.083),(.052,z+.147),(.038,z+.201),(.031,z+.732),(.042,z+.775),(.049,z+.804),(.051,z+.837),(.088,z+.866),(.106,z+.912),(.134,z+.931),(.134,z+.963),(.119,z+.976)],'iron',14)
        torus('Finial rim',(x,y,z+.957),.119,.012,'brass',16,5)
    beam('Top rail',(*a,z+.799),(*b,z+.799),.021,'iron',10)
    beam('Middle rail',(*a,z+.524),(*b,z+.524),.016,'iron',8)

def lamps(x,y,z):
    revolve('Globe luminaire',x,y,[(.115,z),(.118,z+.084),(.079,z+.098),(.067,z+.242),(.058,z+.261),(.041,z+.325),(.034,z+1.194),(.065,z+1.247),(.066,z+1.301),(.112,z+1.341),(.14,z+1.362),(.148,z+1.406),(.108,z+1.418)],'iron',20)
    sphere('Opal sphere',(x,y,z+1.555),(.158,.158,.161),'glow',20,12)
    for r,h in ((.123,1.423),(.078,1.292),(.082,.143)):
        torus('Brass bead',(x,y,z+h),r,.01,'brass',20,5)

def statue(s):
    # Two intentionally distinct studies of the sculptural silhouettes. The bodies
    # use horizontal sections and tapered sections through the anatomical landmarks.
    x0=s*6.425;y0=-4.343;z0=5.061
    box('Bronze socle',(x0,y0,4.974),(1.067,1.027,.167),'trim',bevel=.019)
    cyl('Cast foot',(x0,y0,5.062),.424,.052,'lead',24)
    def pt(x,y,z):return x0+s*x,y0+y,z0+z
    def cast(n,rings,mat='lead',nseg=16):
        rows=[]
        for x,y,z,w,d in rings:
            rows.append([(x0+s*x+w*cos(i*TAU/nseg),y0+y+d*sin(i*TAU/nseg),z0+z) for i in range(nseg)])
        rings_mesh(n,rows,mat)
    def limb(n,ls,mm='lead',k=10):
        path_tube(n,[pt(*p[:3]) for p in ls],[p[3] for p in ls],mm,k)
    def oval(n,p,sc,m='lead',nsg=12,rs=8): sphere(n,pt(*p),sc,m,nsg,rs)
    dy=-.055 if s<0 else .018
    cast('Torso',[(.015,.021,.803,.107,.091),(.011,.031,.852,.158,.127),(.016,.012,.938,.168,.135),(.020,.010,1.041,.148,.103),(.026,.018,1.142,.132,.099),(.029,.009,1.193,.153,.104),(.031,-.004,1.314,.193,.116),(.048,.001,1.378,.218,.114),(.052,.001,1.426,.228,.099),(.056,.014,1.465,.147,.075),(.06,.012,1.511,.071,.067)])
    for r in (-1,1):
        x=r*.102
        knee=x*1.47+(-.051 if r<0 else .003)
        ankle=x*1.67+(.024 if s>0 and r>0 else 0)
        ty=-.072 if r<0 else .025
        limb('Leg',[(ankle,.041,.086,.041),(ankle,.041,.166,.039),(ankle*.991,ty*.06,.306,.067),(ankle,.042,.378,.072),(knee,ty,.493,.059),(knee,ty,.533,.064),(.89*knee,.99*ty,.62,.078),(.79*knee,ty*.62,.766,.099),(x,.016,.891,.101),(x,.026,.935,.083)],k=15)
        oval('Knee',(knee,ty-.039,.498),(.048,.039,.054))
        oval('Instep',(ankle,.006,.079),(.053,.089,.063))
        oval('Foot',(ankle,-.071,.061),(.064,.120,.036))
        for n in range(5):
            oval('Toe',(ankle+.02*n-.044,-.17+.012*n,.056),(.014,.026,.016),nsg=7,rs=5)
        oval('Shoulder',(.054+r*.189,.002,1.386),(.093,.082,.094))
        if r==-1 and s==1:
            arm=[(-.136,-.003,1.39,.073),(-.175,-.062,1.24,.058),(-.21,-.073,1.123,.047),(-.299,-.152,1.086,.051),(-.438,-.204,1.202,.027)]
            oval('Hand',(-.46,-.217,1.216),(.043,.031,.064))
            beam('Discus',pt(-.46,-.241,1.24),pt(-.46,-.202,1.24),.138,'lead',28)
        elif r==1 and s<0:
            arm=[(.242,.004,1.389,.081),(.297,.003,1.326,.07),(.362,-.002,1.184,.051),(.33,-.054,1.12,.051),(.196,-.089,1.006,.033)]
            oval('Hand',(.176,-.106,.984),(.044,.034,.067))
        else:
            arm=[(.05+r*.195,.004,1.402,.077),(.044+r*.238,.006,1.263,.066),(.04+r*.252,.036,1.119,.046),(.046+r*.252,.013,1.042,.048),(.041+r*.249,-.049,.914,.028)]
            oval('Hand',(.035+r*.245,-.051,.859),(.034,.038,.071))
        limb('Arm',arm,k=13)
    limb('Neck',[(.051,.001,1.456,.079),(.051,-.015,1.555,.062),(.044,-.027,1.613,.07)])
    xh=.022 if s>0 else -.036
    oval('Head',(xh,-.041+dy,1.652),(.103,.113,.145),'lead',18,12)
    oval('Mandible',(xh-.012,-.087+dy,1.598),(.074,.076,.077))
    oval('Nose',(xh-.024,-.151+dy,1.621),(.018,.036,.027))
    for r in (-1,1):
        oval('Brow',(xh+r*.039-.022,-.135+dy,1.664),(.045,.024,.017))
        oval('Ear',(xh+r*.098,-.025+dy,1.638),(.014,.021,.034))
    rng=random.Random(173+s)
    for k in range(4):
        for j in range(14):
            a=TAU*(j+k*.4)/14
            oval('Curls',(xh+(.091-k*.012)*cos(a),-.022+dy+(.101-k*.011)*sin(a),1.701+k*.027+.013*rng.uniform(-1,1)),(.024,.026,.029),'lead',7,4)
    # Integral trunk cast beside the standing leg.
    limb('Tree trunk',[(.288,.132,.035,.072),(.298,.132,.271,.064),(.262,.119,.463,.059),(.295,.115,.81,.042),(.238,.068,1.019,.03)],'lead',8)

def xzrelief(name,poly,y,d,mat,bevel=0):
    # Vector relief on a vertical plane. A CCW x,z polygon faces the court.
    if sum(x*v-z*u for (x,z),(u,v) in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
    n=len(poly)
    vs=[(x,yy,z) for yy in [y,y+d] for x,z in poly]
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    fs.extend([(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    mesh(name,vs,fs,mat,False,bevel)

def arc(cx,cz,r,a,b,N):
    return [(cx+r*cos(a+(b-a)*j/N),cz+r*sin(a+(b-a)*j/N)) for j in range(N+1)]

def sign():
    group('02 Wilkins / 08 Bicentenary freestanding sign')
    h=1.228
    base=.064
    y=-10.62
    box('Purple plinth',(0,y+.197,.036),(7.635,.462,.072),'lead',bevel=.012)
    def put(poly,m='ucl',d=.341,yy=y):
        xzrelief('Freestanding letter',[(x*h,z*h+base) for x,z in poly],yy,d,m,.004)
    for u in range(11):
        x=-3.695+.739*u
        for yy in (-10.632,-10.228):cyl('Sign fixing',(x,yy,.075),.016,.009,'steel',6)
    # Bespoke block-letter outlines are genuine solids, including the open zeroes.
    put([(-3.06,1),(-2.768,1)]+arc(-2.61,.434,.158,pi,TAU,21)+[(-2.452,1),(-2.16,1)]+arc(-2.61,.439,.45,TAU,pi,31))
    put(arc(-1.717,.50,.502,.483,TAU-.483,39)+arc(-1.717,.50,.211,TAU-.4,.4,31))
    put([(-1.28,0),(-1.28,1),(-.989,1),(-.989,.275),(-.698,.275),(-.698,0)])
    put([(-.727,0),(-.727,1),(.273,1),(.273,0)],'lilac')
    # White portico emblem with a crown and six piers.
    top=[(-.713,.489),(-.394,.611),(-.394,.678)]+arc(-.227,.676,.155,pi,.0,26)+[(-.061,.678),(-.061,.611),(.259,.489),(.259,.373),(-.713,.373)]
    put(top,'inkwhite',.011,y-.012)
    put([(-.254,.807),(-.25,.914),(-.227,.945),(-.204,.914),(-.2,.807)],'inkwhite',.015,y-.015)
    for j in range(6):
        x=-.713+j*.1799
        put([(x,0),(x,.394),(x+.072,.394),(x+.072,0)],'inkwhite',.015,y-.015)
    put([(.285,.768)]+arc(.586,.707,.288,2.93,-.671,25)[1:]+[(.437,.089),(.889,.089),(.889,.0),(.284,.0),(.284,.073)]+arc(.586,.707,.201,-.7,2.84,25)+[(.379,.768)],'lilac')
    for cx in (1.43,2.433):
        n=60;vs=[];fs=[]
        for yy in (y,y+.308):
            for r in (.50,.418):
                vs.extend([(h*(cx+r*cos(i*TAU/n)),yy,h*(.5+r*sin(i*TAU/n))+base) for i in range(n)])
        for j in range(n):
            k=(j+1)%n
            fs.extend([(j,k,k+n,j+n),(j+3*n,k+3*n,k+2*n,j+2*n),(j,j+2*n,k+2*n,k),(j+n,k+n,k+3*n,j+3*n)])
        mesh('Numeral 0',vs,fs,'lilac')

def campaign():
    sign()
    group('02 Wilkins / 09 UCL200 hangings')
    msgs=[('buildings','sustainable'),('art','accessible'),('education','inspirational'),('diseases','detectable'),('AI','predictable')]
    for j in range(9):
        x=(j-4)*PITCH
        y=.155
        z=8.862
        w=1.451
        h=4.091
        special=(j%2==0)
        m='lilac' if special else 'ucl'
        box('Printed textile',(x,y,z+h/2),(w,.022,h),m,bevel=.005)
        for zz in (z,z+h):
            beam('Banner rail',(x-w/2-.04,y,zz),(x+w/2+.04,y,zz),.026,'iron',9)
            for s in (-1,1):
                beam('Wire restraint',(x+s*(w*.5),y,zz),(x+s*(PITCH*.5-.312),.156,zz+.048),.008,'iron',6)
        if not special:
            # Rotate about local face normal, maintaining outward-facing lettering.
            label('UCL brand','UCL',(x,.134,z+3.064),.852,'inkwhite',rot=(pi/2,pi/2,0),extrude=.002)
            label('Bicentenary year','200',(x,.134,z+1.117),.848,'lilac',rot=(pi/2,pi/2,0),extrude=.002)
            box('Campaign tab',(x,.138,z+2.128),(.538,.007,.42),'lilac')
            for k in range(6):
                box('Portico key',(x-.18+.073*k,.131,z+2.087),(.033,.009,.163),'ucl')
            xzrelief('Crest',[(x-.205,z+2.155),(x,z+2.252),(x+.205,z+2.155)],.128,.004,'ucl')
        else:
            col=['teal','teal','pale','darkglass','slate'][j//2]
            box('Pattern field',(x,.139,z+3.377),(w-.004,.006,1.421),col)
            for k in range(2):
                box('Campaign horizon',(x,.139,z+1.713+.56*k),(w-.006,.006,.199),col)
            # Miniature vector interpretations of the five motifs in the 2026 court elevation.
            cy=z+3.379
            rng=random.Random(91+j)
            if j in (0,4):
                for k in range(240):
                    xx=x+rng.uniform(-.686,.686);zz=cy+rng.uniform(-.675,.675)
                    size=rng.uniform(.009,.047)
                    xzrelief('Mosaic',[(xx,zz+size),(xx+size,zz),(xx,zz-size),(xx-size,zz)],.133-k*.000008,.001,rng.choice(['pale','teal','trim','lead','lilac']))
            elif j==2:
                for k in range(4):
                    for sg in (-1,1):
                        box('Exhibition pattern',(x+sg*.35,.132,cy+.495-.317*k),(.824,.003,.136),'ucl' if k%2 else 'brass',rot=(0,sg*.407,0))
            else:
                for k in range(8):
                    ps=[]
                    for i in range(28):
                        r=.033+.595*i/27
                        a=i*.165+TAU*k/8
                        ps.append((x+r*cos(a),.132-k*.00038,cy+r*sin(a)*(1 if j==8 else .699)))
                    for p,q in zip(ps,ps[1:]):beam('Swirl',p,q,.011+.002*(k%3),('pale' if k%3==1 else 'teal') if j==8 else ('teal' if k%3==1 else 'lilac'),5)
            word,adj=msgs[j//2]
            for k,txt in enumerate(('Here,','we make',word,'more',adj)):
                label('UCL200 caption',txt,(x,.129,z+1.346-.224*k),min(.222,2.107/len(txt)),'inkwhite',extrude=.001)
            label('UCL 200','1826   UNIVERSITY COLLEGE LONDON   2026',(x,.129,z+.152),.05,'inkwhite',extrude=.0008)
