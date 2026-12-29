"""Gower Street / front lodges. Local survey inherited from ../02_GIS/main_quad.json.
The fencing returns and crossings follow OSM ways 55445832, 847530490,
847530474, 770889250. Decorative elements are hand modelled from photographs.
"""
from math import radians,cos,sin,pi,atan2,sqrt,hypot
from random import Random
from pathlib import Path
import json
import geo
from geo import group,box,mesh,cyl,sphere,beam,torus,label
from wings import Face,circle
ROOT=Path(__file__).resolve().parents[1]
R=Random(1828)
LODGE='lodgebrick'

def lin(g,u,t,z,w,h,material,name,extrude=.003):
    label(name,w,g.p(u,t,z),h,material,rot=(pi/2,0,g.a),extrude=extrude,bevel=.0004)

def crest(g,u,t,z,scale):
    # Reduced relief of a ten-column portico, with an independently modelled dome.
    h=scale
    for j in range(10):
        g.b(u+(j-4.5)*.079*h,t,z-.06*h,.035*h,.006,.292*h,'sash','UCL • shafts')
    for j in range(3):
        g.b(u,t,z-(.222+j*.045)*h,(.812+.057*j)*h,.006,.033*h,'sash','UCL • base')
    g.b(u,t,z+.108*h,.813*h,.006,.038*h,'sash','UCL • entablature')
    g.poly([(u-.434*h,z+.128*h),(u+.434*h,z+.128*h),(u,z+.283*h)],t-.003,t+.004,'sash')
    g.b(u,t,z+.274*h,.253*h,.005,.139*h,'sash','UCL • drum')
    g.poly([(u+.127*h*cos(j*pi/10),z+.335*h+.116*h*sin(j*pi/10)) for j in range(11)],t-.003,t+.005,'sash')
    g.b(u,t,z+.476*h,.047*h,.005,.078*h,'sash','UCL • lantern')

def logo(g,small=False):
    g.b(0,.043,1.76,1.236,.086,.572,'black','University College London')
    g.b(0,.09,1.469,1.229,.023,.022,'brass','Lower edge')
    lin(g,.281,.095,1.626,'UCL',.246,'sash','College logotype')
    crest(g,-.068,.098,1.613,.206)
    if small:lin(g,-.134,.095,1.971,'University College London',.051,'sash','Name')
    for a in (-1,1):
        for b in (-1,1):g.rod((a*.582,.084,1.76+b*.246),(a*.582,.106,1.76+b*.246),.009,'brass',8)

def lodge_window(g,inside='darkglass',opening=False):
    """Four-light segment in brick soldier arch, radial header and deep north-facing reveal."""
    r=.754;base=.305 if not opening else .043;spring=2.219;trim=.087
    # Real brick voussoirs radiating around the head, keyed to the bond below.
    for i in range(23):
        a=pi*(i+.02)/23;b=pi*(i+.98)/23
        path=[(q*cos(ang),spring+q*sin(ang)) for q,ang in ((r,a),(r+.207,a),(r+.207,b),(r,b))]
        g.poly(path,-.2,.038,LODGE,'Radial header')
    ar=[(r*cos(j*pi/36),spring+r*sin(j*pi/36)) for j in range(37)]
    g.poly([(-r,base),(r,base)]+ar,-.192,-.148,inside,'Sash glass')
    for j in range(24):
        a=pi*j/24;b=pi*(j+1)/24
        path=[(q*cos(h),spring+q*sin(h)) for q,h in ((r-trim,a),(r,a),(r,b),(r-trim,b))]
        g.poly(path,-.174,-.042,'sash','Bent timber frame')
    for s in (-1,1):
        g.b(s*(r-.043),-.092,(base+spring)/2,.086,.117,spring-base,'sash','Stile')
    for j in (-1,0,1):
        u=j*(r-.05)/2;hi=spring+sqrt((r-.069)**2-u*u)
        g.l(u,-.105,base,hi,.041 if j else .077,.086,'sash','Glazing bar')
    for i in range(5):
        g.b(0,-.109,base+(spring-base)*i/4,2*r-.07,.077,.08 if i in (0,2,4) else .041,'sash','Glazing bar')
    g.b(0,-.006,base-.034,2*r+.17,.276,.118,'trim','Limestone drip')
    if opening:
        for side in (-1,1):
            g.b(side*.377,-.049,.368,.65,.079,.516,'door','Fielded panel')
            g.b(side*.377,.004,.368,.53,.035,.42,'wood','Fielded panel')
            g.b(side*.095,-.015,1.118,.031,.055,.282,'brass','Pull')

def lodge_face(g,w,kind,right=False):
    near=kind=='passage';rear=kind=='quad';street=kind=='street'
    # The side faces have paired rectangular sashes. Front and reverse have a tall arched light.
    if near:
        for s in (-1,1):
            u=s*1.377
            g.b(u,-.119,1.554,1.404,.086,2.052,'darkglass' if s<0 else 'glass','Porter’s sash')
            for k in (-1,1):
                g.b(u+k*.687,-.06,1.55,.082,.119,2.13,'sash','Frame')
                g.b(u+k*.239,-.096,1.556,.033,.072,2.052,'sash','Muntin')
            for j in range(5):g.b(u,-.084,.543+j*.506,1.447,.095,.072 if j%2==0 else .041,'sash','Rail')
            g.b(u,.01,.494,1.562,.213,.103,'trim','Stone sill')
            g.b(u,-.08,2.705,1.685,.194,.19,LODGE,'Brick flat arch')
        for mid,b in ((0,1.322),(-w*.5+.5*(w*.5-2.075),w*.5-2.075),(w*.5-.5*(w*.5-2.075),w*.5-2.075)):
            g.b(mid,-.153,1.625,b,.307,3.33,LODGE,'Pier')
        g.b(0,-.177,.225,w,.345,.496,LODGE,'Apron')
        g.b(0,-.178,2.962,w,.347,.752,LODGE,'Soffit')
        g.b(0,.009,1.64,.368,.045,.332,'navy','Visitor plate')
        lin(g,0,.036,1.676,'UCL',.112,'sash','Porter’s plate')
        lin(g,0,.036,1.564,'Enquiries',.052,'sash','Porter’s plate')
    else:
        for s in (-1,1):
            a=w*.5-.754;g.b(s*(a*.5+.754),-.15,1.658,a,.3,3.376,LODGE,'Stock brick wall')
        # Close the spandrels at both sides with the actual semi-circular reveal.
        for j in range(14):
            a=pi*j/14;b=pi*(j+1)/14;r=.754
            aa=r*cos(a);bb=r*cos(b)
            g.poly([(bb,2.219+r*sin(b)),(aa,2.219+r*sin(a)),(aa,3.342),(bb,3.342)],-.295,-.002,LODGE,'Arch spandrel')
        if not rear:g.b(0,-.15,.13,1.509,.297,.261,LODGE,'Apron')
        lodge_window(g,'glass' if street or rear else 'darkglass',rear)
        if street or rear:
            # The original plates stand to the side towards the entrance.
            s=(-1 if right else 1)*(1 if street else -1)
            logo(g.offset(s*1.781),not street)
    g.b(0,-.021,3.229,w+.06,.225,.145,'soot','Timber cornice')
    g.b(0,.061,3.326,w+.27,.325,.111,'wood','Fascia')
    g.b(0,.173,3.396,w+.49,.319,.04,'lead','Lead drip')
    for i in range(13):g.b((i-6)*w/13,.116,3.251,.085,.29,.078,'wood','Rafter tail')
    g.rod((-w/2-.29,.303,3.358),(w/2+.29,.303,3.358),.053,'iron',10)

def lodge_roof(x,y,w,d,s):
    # Low pitched slate hip with real overlapped courses and a broad lead roll at each hip.
    z0=3.42;z1=4.858;hx=w*.5+.35;hy=d*.5+.35;head=.60
    for i in range(4):
        g=Face(x,y,i*pi/2)
        a,b=(hx,hy) if i%2==0 else (hy,hx)
        def p(k,j,offset=0):
            return g.p(k*(a+(head-a)*j),b+(head-b)*j,z0+(z1-z0)*j+offset)
        mesh('Slate sarking',[p(-1,0),p(1,0),p(1,1),p(-1,1)],[(0,1,2,3)],'slate')
        for j in range(14):
            t=j/14;t2=(j+1)/14
            # Each course laps the next one, while a half-slate offset breaks the joints.
            n=max(3,round((a+(head-a)*(t+t2)*.5)*2/.319))
            edge=[-1]+[-1+2*(k+.42*(j%2))/n for k in range(1,n)]+[1]
            for q in range(len(edge)-1):
                left,right=edge[q]+.0013,edge[q+1]-.0013
                h=R.uniform(.011,.020)
                mesh('Welsh slate',[p(left,t,h),p(right,t,h),p(right,t2,.002),p(left,t2,.002)],[(0,1,2,3)],'slate')
        beam('Lead hip',p(1,0,.012),p(1,1,.019),.060,'lead',8)
        mesh('Hip flashing',[p(.942,0,.026),p(1,0,.026),p(1,1,.027),p(.719,1,.024)],[(0,1,2,3)],'lead')
        mesh('Hip flashing',[p(-1,0,.026),p(-.942,0,.026),p(-.719,1,.024),p(-1,1,.027)],[(0,1,2,3)],'lead')
    box('Lantern apron',(x,y,z1-.031),(1.36,1.36,.117),'lead')
    box('Clock turret',(x,y,z1+.559),(1.205,1.205,1.135),'sash')
    for dz,diam,m in ((.037,1.286,'trim'),(1.048,1.335,'sash'),(1.12,1.49,'lead'),(1.20,1.266,'slate')):
        box('Weather cap',(x,y,z1+dz),(diam,diam,.097),m)
    for i in range(4):
        g=Face(x,y,i*pi/2).offset(0,.608)
        if i%2==1:
            g.b(0,.008,5.464,.869,.038,.722,'shadow','Louvre')
            for k in range(5):g.b(0,.029,5.118+k*.166,.908,.092,.072,'sash','Vent louvre')
        else:
            z=5.408
            g.rod((0,0,z),(0,.053,z),.421,'trim',48)
            circle(g,0,.053,z,.407,.014,'lead',40)
            for j in range(60):
                a=j*pi/30
                if j%5==0:
                    # Hour batons and inset Roman numerals around the white dial.
                    lin(g,.284*sin(a),.060,z+.284*cos(a),('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')[j//5],.078,'black','Roman dial')
                g.rod((.376*sin(a),.064,z+.376*cos(a)),((.344 if j%5==0 else .361)*sin(a),.064,z+(.344 if j%5==0 else .361)*cos(a)),.007 if j%5==0 else .004,'black',4)
            for a,r,b in ((2.0106,.181,.021),(5.016,.319,.013)):
                g.rod((-.062*sin(a),.073,z-.062*cos(a)),(r*sin(a),.073,z+r*cos(a)),b,'black',6,.009)
            g.rod((0,.054,z),(0,.096,z),.021,'brass',10)

def lodges():
    regs=json.loads((ROOT/'02_GIS'/'main_quad.json').read_text())['buildings']
    for rec in regs:
        if 'Front Lodge' not in rec['name']:continue
        xs,ys=zip(*rec['xy']);x,y=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        w,d=max(xs)-min(xs),max(ys)-min(ys)
        s=1 if x>0 else -1
        group('08 Gower Street / '+rec['name'])
        box('Lodge core',(x,y,1.625),(w-.472,d-.472,3.35),LODGE)
        lodge_face(Face(x,y-d*.5),w,'street',s>0)
        lodge_face(Face(x,y+d*.5,pi),w,'quad',s>0)
        lodge_face(Face(x-s*w*.5,y,-s*pi/2),d-.027,'passage',s>0)
        lodge_face(Face(x+s*w*.5,y,s*pi/2),d-.027,'outer',s>0)
        lodge_roof(x,y,w,d,s)
        for sign in (-1,1):
            g=Face(x,y+sign*(d*.5+.067),0 if sign<0 else pi)
            u=-sign*s*(w/2-.183)
            g.rod((u,0,.144),(u,0,3.133),.049,'iron',10)
            g.rod((u,0,3.133),(u,.234,3.332),.049,'iron',10)
            for z in (.264,1.499,2.878):g.b(u,0,z,.152,.123,.059,'iron','Clamp')

def fence(a,b,height=1.62,gate=False,finials=True):
    dx,dy=b[0]-a[0],b[1]-a[1];length=hypot(dx,dy)
    f=Face(*a,atan2(dy,dx));n=max(2,round(length/.139))
    base=.089
    for z in (base+.093,height-.293,height-.157):f.b(length*.5,0,z,length,.041,.037,'iron','Railing')
    if not gate:f.b(length*.5,0,.06,length,.218,.148,'granite','Low coping')
    for i in range(n):
        u=(i+.5)*length/n
        f.b(u,0,(height+base-.09)/2,.025,.026,height-base-.09,'iron','Bar')
        if finials:
            f.rod((u,0,height-.103),(u,0,height-.064),.039,'iron',4,.029)
            f.rod((u,0,height-.079),(u,0,height+.013),.035,'iron',4,.004)
    n2=max(1,round(length/1.95))
    for j in range(n2+1):
        u=length*j/n2
        f.b(u,0,height*.491,.064,.064,height*.983,'iron','Post')
        f.b(u,0,height-.022,.094,.094,.058,'iron','Base')
        f.rod((u,0,height+.001),(u,0,height+.124),.067,'iron',6,.008)
        if gate:
            for zz in (.264,1.043,1.87):f.b(u,0,zz,.107,.107,.042,'lead','Hinge')
    if gate:
        for j in range(n2*4):
            x=(j+.5)*length/n2*.25
            circle(f,x,0,height-.21,min(.111,length/n2*.108),.017,'iron',12)
        for s in (1,-1):
            f.rod((.113,0,.364 if s>0 else height-.537),(length-.113,0,height-.537 if s>0 else .365),.017,'iron',5)

def gates():
    group('08 Gower Street / Cast iron • principal gates')
    outlines=[[(-8.61,-65.40),(-9.10,-66.00),(-9.60,-66.60),(-10.60,-67.10),(-11.70,-67.40),(-83.2,-66.4)],
              [(7.9,-66.0),(8.10,-66.80),(8.6,-67.1),(9.2,-67.2),(9.7,-67.3),(10.7,-67.3),(76.5,-67.5)]]
    for pts in outlines:
        for a,b in zip(pts,pts[1:]):fence(a,b,1.587,finials=True)
    for x,s in ((-2.586,-1),(1.69,1)):
        y=-64.489
        box('Gate hanger',(x,y,1.073),(.116,.152,2.146),'iron',bevel=.009)
        for z,dim in ((.113,.194),(.242,.168),(1.895,.173),(2.086,.159)):
            box('Post moulding',(x,y,z),(dim,dim,.081),'iron',bevel=.006)
        sphere('Ball',(x,y,2.215),(.092,.092,.112),'iron')
        fence((x,y),(x+.056*s,y+2.157),2.10,True)
        for z in (.218,1.79):box('Pintle',(x-.018*s,y+.082,z),(.17,.136,.144),'iron',bevel=.012)
    # Two pedestrian leaves shown open, as seen on a teaching day.
    for x,y in ((-10.879,-67.113),(9.954,-67.206)):
        lamp(x,y,3.627)
    for x in (-1.926,1.128):
        cyl('Removable bollard',(x,-59.075,.424),.072,.846,'iron',16)
        cyl('Reflector',(x,-59.075,.678),.073,.115,'sash',16)
        sphere('Round cap',(x,-59.075,.838),(.072,.072,.048),'iron')
    for xx in (-1.23,.38):
        cyl('Chain socket',(xx,-64.48,.013),.099,.027,'lead',16)
        cyl('Receiver',(xx,-64.48,.028),.054,.012,'iron',16)

def lamp(x,y,h):
    cyl('Victorian standard',(x,y,h*.419),.071,h*.838,'iron',12,.045)
    cyl('Flared pedestal',(x,y,.39),.149,.78,'iron',12,.104)
    for z,r,d in ((.08,.179,.148),(.704,.138,.067),(.808,.113,.078),(.847,.092,.049),(h-.782,.105,.082),(h-.684,.127,.067),(h-.588,.15,.048)):
        cyl('Cast ring',(x,y,z),r,d,'iron',12)
    cyl('Opal diffuser',(x,y,h-.332),.137,.49,'glow',8,.228)
    for j in range(8):
        a=2*pi*j/8;beam('Gore',(x+.14*cos(a),y+.14*sin(a),h-.579),(x+.232*cos(a),y+.232*sin(a),h-.087),.012,'iron',5)
    cyl('Lamp crown',(x,y,h-.057),.276,.074,'iron',8,.281)
    cyl('Bonnet',(x,y,h+.052),.273,.151,'iron',8,.06)
    sphere('Finial',(x,y,h+.172),(.048,.048,.068),'iron',8,5)

def signal(x,y,sign):
    g=Face(x,y,pi/2*sign)
    cyl('Signal pole',(x,y,1.73),.055,3.46,'iron',12)
    cyl('Signal foot',(x,y,.218),.091,.435,'iron',12,.081)
    cyl('Pole cap',(x,y,3.465),.067,.039,'iron',12)
    g.b(0,.163,2.831,.444,.219,1.04,'black','Signal head')
    g.b(0,.278,2.831,.429,.028,1.015,'sash','Border')
    g.b(0,.303,2.831,.397,.04,.985,'black','Signal face')
    for j,m in enumerate(('signalRed','shadow','darkglass')):
        z=3.142-j*.305
        g.rod((0,.321,z),(0,.349,z),.103,m,18)
        circle(g,0,.358,z,.113,.016,'iron',16)
        for h in range(8):
            a=pi*h/8;b=pi*(h+1)/8
            mesh('Signal hood',[g.p(.128*cos(k),t,z+.128*sin(k)) for k,t in ((a,.346),(a,.536),(b,.536),(b,.346))],[(0,1,2,3)],'iron')
    # Push button and pedestrian-facing unit across the carriageway.
    g=Face(x,y,0 if y>-74 else pi)
    g.b(.096,.099,1.146,.165,.182,.295,'ochre','Button box')
    g.b(.096,.198,1.143,.136,.033,.251,'black','Button panel')
    g.rod((.096,.214,1.06),(.096,.246,1.06),.032,'brass',12)
    g.b(.129,.091,2.119,.282,.175,.374,'black','Pedestrian head')
    g.b(.129,.182,2.119,.231,.018,.329,'shadow','Lens')
    g.rod((.129,.194,2.208),(.129,.218,2.208),.023,'signalGreen',8)
    for a,b in (((.129,2.17),(.123,2.089)),((.124,2.096),(.067,2.013)),((.124,2.096),(.185,2.014)),((.129,2.163),(.076,2.128)),((.129,2.164),(.187,2.124))):
        g.rod((a[0],.214,a[1]),(b[0],.214,b[1]),.012,'signalGreen',5)

def streetlight(x,y,sgn=1):
    cyl('Highway column',(x,y,3.95),.092,7.9,'iron',12,.055)
    cyl('Socket',(x,y,.476),.12,.953,'iron',12,.113)
    for i in range(5):
        a=pi*i/10;b=pi*(i+1)/10
        beam('Swan neck',(x,y+sgn*.343*(1-cos(a)),7.885+.343*sin(a)),(x,y+sgn*.343*(1-cos(b)),7.885+.343*sin(b)),.054,'iron',8)
    beam('Light bracket',(x,y+.343*sgn,8.228),(x,y+sgn*1.344,8.228),.048,'iron',8)
    sphere('Lantern shell',(x,y+sgn*1.51,8.218),(.207,.418,.091),'iron')
    sphere('Highway lamp',(x,y+sgn*1.56,8.164),(.176,.339,.05),'glow')
    cyl('Asset number',(x,y,2.21),.106,.192,'ochre',12)

def road_line(a,b,w=.10,m='sash',z=-.116):
    x,y=a;u,v=b
    box('Thermoplastic marking',((x+u)/2,(y+v)/2,z),(hypot(u-x,v-y),w,.005),m,rot=atan2(v-y,u-x))

def cycle_icon(x,y,s):
    for xx in (-.542,.542):
        torus('Painted wheel',(x+xx,y,-.113),.26,.023,'sash',20,4)
    for a,b in (((-.56,0),(-.128,0)),((-.56,0),(-.204,.41)),((-.125,0),(-.27,.49)),((-.309,.493),(-.096,.493)),((-.132,0),(.31,.359)),((.309,.362),(-.214,.378)),((.55,0),(.234,.573)),((.234,.573),(.465,.573))):
        road_line((x+a[0]*s,y+a[1]*s),(x+b[0]*s,y+b[1]*s),.051,z=-.108)

def streets():
    group('08 Gower Street / Kerbs • crossings • cycle lanes')
    for side in (-1,1):
        y=-69 if side==1 else -79.33
        for j in range(-106,107):
            x=j*.927
            dropped=any(abs(x-q)<2.15 for q in (-9.9,36.44)) or (abs(x+.4)<2.6 and side==1)
            zh=-.088 if dropped else -.009
            box('Granite kerb',(x,y,zh-.086),(.922,.227,.184),'granite',bevel=.009)
        # Three staggered rows of dressed slabs at the main frontage.
        for j in range(6):
            y0=y+side*(.368+j*.491)
            for i in range(-91,92):
                x=i*.851+.425*(j%2)
                box('Yorkstone flag',(x,y0,-.029 if side==1 else -.033),(.844,.484,.065),'paving')
        for j in range(-8,8):
            x=12.018*j+2.286
            y0=y-.324*side
            box('Gully rim',(x,y0,-.112),(.63,.354,.024),'lead')
            box('Gully',(x,y0,-.098),(.55,.312,.022),'shadow')
            for i in range(10):box('Grate',(x-.237+i*.053,y0,-.083),(.019,.329,.023),'iron')
        for j in range(-11,12):
            x=j*8.349+4.687
            if any(abs(x-c)<5.68 for c in (-9.9,36.44)):continue
            for k in range(2):road_line((x-4.12,y-side*(.577+.121*k)),(x+4.12,y-side*(.577+.121*k)),.069,'ochre')
        for i in range(-21,22):
            x=i*4.42
            if any(abs(x-q)<9.22 for q in (-9.9,36.44)):continue
            road_line((x-1.05,y-1.818*side),(x+1.05,y-1.818*side),.088)
        for xx in (-46,-28,9.4,24.55,53.68):cycle_icon(xx,y-1.21*side,side)
        for i in range(-4,5):
            x=i*24.98+(-6.45 if side==1 else 4.4)
            if min(abs(x-c) for c in (-9.90,36.44))<2.3:continue
            streetlight(x,y+.493*side,-side)
    for i in range(-15,16):
        x=i*6.14
        if any(abs(x-c)<9.6 for c in (-9.9,36.44)):continue
        road_line((x-1.31,-74.064),(x+1.31,-74.064),.112)
    for x in (-9.9,36.44):
        for s in (-1,1):
            # Pelican crossing, central dots and approach zigzags, not a zebra crossing.
            for i in range(20):
                box('Crossing stud',(x+1.84*s,-69.54-.483*i,-.108),(.127,.121,.011),'sash')
            for y in (-69.95,-74.05,-78.28):
                for j in range(4):
                    u=x+(2.224+j*2.04)*s
                    road_line((u,y+.207),(u+1.934*s,y-.207),.104)
                    road_line((u+1.934*s,y-.207),(u+1.86*s,y+.164),.104)
            y=-68.55 if s>0 else -79.755
            signal(x+1.979*s,y,s)
            for col in range(11):
                for row in range(3):
                    box('Tactile slab',(x-1.658+col*.332,y+(row-1)*.31,.011),(.328,.307,.019),'brick')
                    for j in range(4):
                        for i in range(4):
                            cyl('Raised stud',(x-1.658+col*.332+(j-1.5)*.077,y+(row-1)*.31+(i-1.5)*.069,.026),.016,.013,'brick',6)
            for f1,f2 in ((-69.475,-73.831),) if s<0 else ((-74.251,-78.721),):road_line((x+s*6.178,f1),(x+s*6.178,f2),.22)
    # Low ironwork service covers run longitudinally with the street.
    for i in range(-6,7):
        x=11.87*i+1.028;y=-72.03 if i%2 else -76.009
        for radius,z,m in ((.352,-.115,'iron'),(.315,-.109,'lead'),(.289,-.098,'iron')):
            cyl('Inspection cover',(x,y,z),radius,.012,m,24)
        for k in range(-4,5):box('Cover rib',(x,y+k*.052,-.089),(.48-abs(k)*.036,.018,.009),'lead',rot=0)

def bicycle(frame='navy',low=False):
    g=Face(0,0)
    for x in (-.535,.535):
        circle(g,x,0,.342,.322,.021,'black',32,7)
        circle(g,x,0,.342,.293,.011,'lead',28,4)
        g.rod((x,-.072,.342),(x,.072,.342),.029,'lead',10)
        for i in range(22):
            a=pi*i/11
            g.rod((x,(1 if i%2 else -1)*.048,.342),(x+.29*cos(a),0,.342+.29*sin(a)),.0032,'lead',4)
    for s in (-1,1):
        for xyz in ((-.13,0,.306),(-.24,0,.765)):g.rod((-.535,s*.048,.342),xyz,.012,frame,7)
        g.rod((.535,s*.05,.342),(.393,0,.648),.014,frame,8)
        g.rod((.33,s*.159,.994),(.255,s*.263,.994),.019,'black',8)
        g.rod((.33,s*.159,.994),(.354,0,.991),.015,'lead',7)
        g.rod((-.13,s*.061,.306),(-.13+s*.152,s*.092,.306+s*.044),.012,'lead',7)
        g.b(-.13+s*.152,s*.104,.306+s*.044,.068,.109,.03,'black','Pedal')
    for p,q,r,m in [((-.131,.306),(-.25,.803),.022,frame),((-.248,.775),(-.286,.896),.014,'lead'),
                    ((-.13,.306),(.373,.695),.025,frame),((-.24,.495 if low else .75),(.33,.803),.019,frame),
                    ((.388,.637),(.305,.885),.027,frame),((.304,.878),(.269,.96),.014,'lead'),((.269,.96),(.355,.99),.016,'lead')]:
        g.rod((p[0],0,p[1]),(q[0],0,q[1]),r,m,8)
    circle(g,-.13,.062,.306,.088,.009,'lead',16)
    for z in (-1,1):g.rod((-.53,.062,.342+.038*z),(-.13,.062,.306+.082*z),.005,'iron',4)
    sphere('Saddle',(-.261,0,.913),(.128,.081,.032),'wood' if low else 'black',n=10,rings=6)
    g.b(-.402,0,.833,.035,.083,.042,'signalRed','Reflector')
    if low:
        for s in (-1,1):
            g.rod((-.535,s*.064,.342),(-.671,s*.076,.719),.008,'lead')
            g.rod((-.717,s*.074,.721),(-.31,s*.074,.721),.011,'lead')
        for i in range(4):g.rod((-.684+i*.094,.075,.721),(-.684+i*.094,-.075,.721),.008,'lead')

def racks():
    group('08 Court / Cycle stores')
    for i,k in enumerate(('navy','rust','lead','iron')):
        with geo.prototype('Bicycle %02d'%i):bicycle(k,i%2)
    for s in (-1,1):
        for y in (-5.65,-1.57):
            for j in range(9):
                x=s*(31.56+j*1.267)
                for k in (-1,1):
                    cyl('Bollard', (x,y+.405*k,.395),.024,.79,'lead',8)
                    cyl('Bolt flange',(x,y+.405*k,.027),.083,.045,'iron',10)
                    for q in range(4):
                        a=pi*q/8;b=pi*(q+1)/8
                        beam('Bent shoulder',(x,y+(.284+.121*cos(a))*k,.79+.121*sin(a)),(x,y+(.284+.121*cos(b))*k,.79+.121*sin(b)),.024,'lead',8)
                beam('Sheffield stand',(x,y-.284,.911),(x,y+.284,.911),.024,'lead',8)
                if R.random()<.72:
                    geo.instance('Bicycle %02d'%R.randrange(4),(x+R.choice((-.145,.145)),y+R.uniform(-.16,.16),.002),R.choice((-pi/2,pi/2))+R.uniform(-.075,.075),R.uniform(.895,1.045))

def build(draft=False):
    if draft:return
    R.seed(1828)
    lodges();gates();streets();racks()
