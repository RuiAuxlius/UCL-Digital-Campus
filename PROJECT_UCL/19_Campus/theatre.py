"""15 Gordon Street / Bloomsbury Theatre • see Theatre.md for assumptions.
Local coordinates in metres, stage downstage to -Y, entrance on +Y.
"""
from math import atan,atan2,cos,sin,tau,pi,hypot
from random import Random
import geo as g
from campus_api import area,route,camera,excavate
EXCLUDE={383553353}
O='10 Central Campus / Bloomsbury Theatre'
P='30 Bloomsbury Theatre / '
G=1.795
U=6.052
C=-2.
H=G+.803
E=10.98
PALETTE=dict(btRuby='a22a3a',btBerry='ba3548',btRusk='8d2338',btBlack='30333c',btDeck='42434b',btFolds='272731',btLed='dca65c',btRed='68142a',
             btChenille='72192c',btOak='7d5e49',btStone='a09994',btPeach='ce6559',btBlush='c94853',
             btGrape='442737',btBlue='347fc2',btTeal='398299',btWood='493939',btRose='de8684')
def prepare():
    # Preserve the upper club floors, façade arches, public street, adjoining 27–28.
    excavate(O,(-14.89,58.625,G-.34,13.925,85.021,16.65))
    excavate(O,(-7.187,56.741,G-.34,13.925,58.681,14.406))
    excavate(O,(-10.63,84.793,G-.34,16.71,91.942,6.106))
def omit(group,name,mat,center,size):
    if group!=O:return False
    x,y,z=center
    if name in ('Fly tower','Tower roof','Marquee') or mat=='TEXT':return True
    return False
def b(n,x,y,z,w,d,h,m,bev=0,r=0):
    g.box(n,(x,y,z),(w,d,h),m,r,bev)
def slab(n,a,d,u,v,z,t,m):
    b(n,(a+d)/2,(u+v)/2,z-t/2,d-a,v-u,t,m)
def rod(a,c,r=.022,m='steel'):g.beam('Tube',a,c,r,m,8)
def join(n,a,c,z,d,h,m):
    x,y=a;u,v=c
    b(n,(x+u)*.5,(y+v)*.5,z,hypot(x-u,y-v)+.004,d,h,m,0,atan2(v-y,u-x))
def sign(text,x,y,z,sz,m='inkwhite',a=pi):
    g.label('Theatre lettering',text,(x,y,z),sz,m,(pi/2,0,a),extrude=.002,bevel=.00042)
def drape(x,y,z,w,h,m,depth=.052,a=0):
    # Continuous flowing fabric with deeper shadows at the hem.
    n=max(18,round(w*30));vs=[];fs=[]
    for k in range(7):
        for i in range(n+1):
            f=i/n;t=k/6;u=(f-.5)*w*(1-.084*t)
            v=depth*(sin(tau*(f*round(w*4.73)+.047*t))+.4*sin(tau*(f*round(w*2.31)+.104*t)))
            vs.append((x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z+t*h+.016*sin(f*13*pi)))
            if i and k:
                j=len(vs)-1;fs.append((j-n-2,j-n-1,j,j-1))
    g.mesh('Pleated traveller',vs,fs,m,True)
def shell():
    g.group(P+'01 Gordon Street / Theatre entrance')
    # Double-height stage volume rises over the sports block. Fillet the projecting canopy.
    b('Fly tower',C,79.82,21.597,20.43,10.8,6.26,'lodgebrick')
    b('Lead cap',C,79.82,24.759,20.73,11.16,.207,'lead')
    for i in range(21):b('Parapet rib',C+(i-10)*1.003,85.257,21.6,.072,.096,6.224,'brick')
    slab('Entrance',-10.69,16.76,84.783,91.612,G,.264,'terrazzo')
    slab('Side bar',8.889,13.954,58.667,85.169,G,.264,'terrazzo')
    for i in range(11):
        y=94.992-(i+1)*.309
        slab('11 street treads',8.409,13.459,y,y+.312,.09+(G-.09)*(i+1)/11,.181+(G-.09)*(i+1)/11,'step')
        b('Nosing strip',10.934,y+.291,.093+(G-.09)*(i+1)/11,5.03,.028,.006,'brass')
    for u in (8.499,10.883,13.363):
        rod((u,95.091,1.031),(u,91.551,G+.947),.04,'brushedMetal')
        for i in (0,5,10):
            y=94.828-.309*i;z=.09+(G-.09)*(i+1)/11
            rod((u,y,z),(u,y,z+.918),.034,'brushedMetal')
    for x in (7.395,14.188):
        b('Side plinth',x,92.771,.891,1.296,2.844,1.811,'concreteFine')
    for x in (6.73,8.08):
        b('Platform enclosure',x,92.338,2.181,.052,2.193,3.617,'clearPane')
        for y in (91.256,93.398):b('Entrance post',x,y,2.173,.113,.135,4.324,'brushedMetal')
    b('Lift glass',7.402,93.394,2.071,1.34,.055,3.955,'clearPane')
    b('Lift sill',7.402,93.455,.193,1.504,.533,.278,'granite')
    b('Entrance fascia',10.129,92.862,5.227,8.972,.298,.805,'navy',.024)
    sign('Bloomsbury Theatre',10.129,93.027,5.242,.592,'screenBlue')
    b('Canopy',10.129,92.132,5.247,9.16,1.951,.117,'clearPane')
    for k in range(8):b('Canopy arm',6.036+k*1.17,92.046,5.212,.077,1.972,.161,'steel')
    for x0,x1,n in ((-10.688,9.35,12),(12.89,16.776,3)):
        for i in range(n):
            d=(x1-x0)/n;x=x0+(i+.5)*d
            b('Street glass',x,91.119,3.906,d,.03,4.202,'clearPane')
            b('Bronze mullion',x-d/2,91.124,3.92,.058,.182,4.184,'bronze')
    for x in (9.35,12.872):
        b('Opening jamb',x,91.123,3.91,.164,.279,4.234,'btBlack')
        b('Folded leaf',x,90.365,3.086,.031,1.583,2.564,'clearPane')
        b('Leaf stile',x,89.613,3.086,.072,.071,2.592,'bronze')
    b('Header',11.113,91.153,4.502,3.586,.182,.26,'btBlack')
    b('Transom',11.113,91.139,5.304,3.595,.036,1.356,'clearPane')
    area('Doorwash',(11.595,92.103,4.703),93,4.14,1.71)
def foyer():
    g.group(P+'02 Foyer / Ticket office and bar')
    # Dark brick perimeter, broad circulation and warm strip-finished soffit.
    b('Ticket wall',15.872,87.995,3.917,.477,5.628,4.193,'lodgebrick')
    b('Ticket desk',14.117,87.272,G+.536,.843,3.814,1.072,'oakMid')
    b('Ticket top',14.117,87.272,G+1.094,.946,3.954,.075,'oakLight',.012)
    for i in range(46):b('Desk batten',13.693,85.427+i*.082,G+.541,.022,.027,1.01,'oakDark')
    for y in (86.367,88.143):
        b('Display',14.304,y,3.175,.083,.576,.366,'btBlack',.01)
        b('Display post',14.302,y,3.017,.114,.065,.23,'iron')
    sign('BOX OFFICE',15.613,87.201,4.088,.278,'inkwhite',-pi/2)
    # The back-of-stage wall is also the backing for the foyer prints.
    b('Gallery return',9.725,78.435,5.56,.202,12.728,7.93,'lodgebrick')
    b('Upstage wall',-2.525,84.879,8.73,24.66,.192,14.439,'lodgebrick')
    for j in range(4):
        b('Exhibition lining',-6.38+3.949*j,84.985,3.833,3.892,.084,4.182,'oakDark')
    b('Glow channel',-0.45,85.058,5.739,15.73,.086,.025,'opalWarm')
    b('Display dado',-.45,85.034,2.198,15.75,.069,.071,'brass')
    b('Side bar',13.054,77.676,2.315,1.056,9.31,1.037,'oakDark')
    b('Brass counter',13.054,77.676,2.854,1.162,9.502,.074,'brass',.014)
    for z in (3.191,3.72,4.242):
        b('Back bar',13.68,77.718,z,.41,8.528,.051,'oakMid')
        b('Underlit shelf',13.501,77.718,z-.028,.017,8.537,.017,'opalWarm')
        for i in range(51):
            h=.177+.03*(i%4);y=73.63+.161*i
            g.cyl('Bottle',(13.615,y,z+.027+h/2),.048,h,('btTeal','oakDark','btRed','btWood')[i%4],9)
            g.cyl('Neck',(13.615,y,z+.051+h),.021,.066,'brass',8)
    for i,x in enumerate((-6.377,-2.416,1.532,5.471)):
        b('Print frame',x,85.075,3.814,2.163,.104,2.781,'iron',.009)
        b('Season poster',x,85.143,3.807,2.091,.044,2.709,('btTeal','btGrape','btRuby','btBlack')[i])
        for k in range(9):
            b('Foil stamp',x-.764+k*.189,85.174,3.904+.29*sin(i+k*.623),.118,.018,.948+.349*cos(i+k*.781),('btRose','btPeach','brass','btBlush')[i],.005)
        sign(('MUSIC','DANCE','DRAMA','COMEDY')[i],x,85.194,2.981,.254)
        sign('B L O O M S B U R Y',x,85.192,4.913,.12)
    b('Coffee bar',-5.061,86.136,G+.521,7.43,.974,1.042,'oakMid')
    b('Coffee top',-5.061,86.136,G+1.074,7.561,1.097,.094,'oakDark',.017)
    for i in range(4):
        x=-7.031+i*2.103
        g.cyl('Cafe table',(x,88.843,G+.786),.511,.066,'oakLight',24)
        g.cyl('Pedestal',(x,88.843,G+.389),.065,.763,'iron',12)
        for j in range(3):
            a=j*tau/3;u=x+.74*cos(a);v=88.843+.74*sin(a)
            g.cyl('Stool pad',(u,v,G+.53),.243,.113,'fabricRed',20)
            g.cyl('Stool stem',(u,v,G+.27),.065,.532,'iron')
    for x in (-8.735,-.604,6.617):
        g.cyl('In-situ pier',(x,87.312,3.861),.276,4.234,'concreteFine',24)
    for i in range(187):
        x=-10.582+i*.146
        b('Oak ceiling slat',x,88.01,5.978,.132,6.184,.091,'oakMid' if i%3 else 'oakLight')
    slab('Bar ceiling',8.897,13.89,67.135,84.962,6.024,.202,'oakMid')
    for x in (-7.457,-2.631,2.378,7.214,12.152):
        for y in (86.056,89.411):
            area('Foyer',(x,y,5.481),177,3.82,2.853)
            for u in (-1.653,0,1.653):g.cyl('Downlight',(x+u,y,5.914),.107,.043,'opalWarm',12)
    for j in range(7):
        y=68.612+2.352*j
        b('Bar light',11.18,y,5.783,1.571,.057,.052,'opalWarm')
        area('Bar light',(11.174,y,5.411),176,3.015,1.594)
    for y,z,s in [(71.04,G,'Stalls   A – F'),(65.837,U,'Circle')]:
        for dy in (-1.328,1.328):drape(8.906,y+dy,z+.005,.691,2.862,'btRed',.082,pi/2)
        b('Portal sign',8.92,y,z+2.977,.14,3.253,.453,'btBlack')
        sign(s,9.006,y,z+2.972,.237,'inkwhite',pi/2)
def stairs():
    g.group(P+'03 Circle / Return stair')
    zmid=(G+U)*.5
    slab('Half landing',9.249,13.879,59.351,60.935,zmid,.216,'terrazzo')
    slab('Top landing',8.597,13.879,65.021,67.16,U,.176,'terrazzo')
    for k in range(2):
        x=10.35+2.338*k;a,u,s=(65.032,G,-1) if not k else (60.931,zmid,1)
        for i in range(13):
            v=a+s*(i+.5)*.3155;z=u+(i+1)*(U-G)/26
            slab('Circle step',x-1.041,x+1.041,v-.158,v+.158,z,.219,'terrazzo')
            b('Brass nosing',x,v-s*.135,z+.002,2.054,.027,.008,'brass')
            if i%3==0:
                for h in (-1,1):rod((x+h*.947,v,z),(x+h*.947,v,z+.934),.018)
        for h in (-1,1):rod((x+h*.947,a,u+1.018),(x+h*.947,a+s*4.1015,u+1.018+(U-G)/2),.037,'oakMid')
    for y in (60.512,65.843,71.227):
        area('Circle landing',(11.261,y,9.177 if y<66 else 5.525),475 if y<66 else 132,3.21,3.816)
    for y in (59.514,67.06):
        z=zmid if y<60 else U
        rod((9.177,y,z+.998),(13.701,y,z+.998),.042,'oakMid')
        for j in range(8):rod((9.187+j*.644,y,z),(9.187+j*.644,y,z+.998))
    slab('Stairwell ceiling',8.879,13.905,58.651,67.233,9.728,.223,'oakMid')
def seats():
    # A saddle-backed red seat. Front faces +Y. Four subtle batches of velvet.
    for i,col in enumerate(('btRuby','btBerry','btRusk','fabricRed')):
        with g.prototype('BT • seat %d'%i):
            b('Tip seat',0,.069,.442,.452,.447,.121,col,.039)
            b('Seat shell',0,.052,.367,.437,.421,.048,'btBlack',.017)
            b('Back shell',0,-.191,.669,.464,.089,.706,'btBlack',.025,(.103,0,0))
            b('Velour',0,-.129,.704,.457,.131,.647,col,.044,(.113,0,0))
            b('Shoulder roll',0,-.172,.957,.452,.152,.148,col,.046,(.112,0,0))
            b('Brass seat tag',0,-.032,.936,.063,.012,.03,'brass',.004)
            for s in (-1,1):
                x=.252*s
                b('Foot',x,-.038,.029,.049,.332,.055,'iron')
                b('Arm',x,-.019,.308,.037,.277,.591,'btBlack',.012)
                b('Armrest',x,.006,.639,.054,.428,.068,'btWood',.017)
                rod((x,.004,.353),(x+s*.031,.004,.353),.082,'brass')
    rng=Random(1968)
    for k in (0,1):
        g.group(P+('05 Circle / Horseshoe tier' if k else '04 Stalls / Red velvet'))
        rows=[31]*6 if k else [21,23,25,27,27]+[29]*8
        first=63.566 if k else 70.221
        pitch=.853 if k else .826
        rise=.319 if k else .148
        base=U if k else G
        curve=.016
        def line(x,y):return C+x,y+curve*x*x
        for i,n in enumerate(rows):
            y=first-i*pitch;z=base+i*rise
            for j in range(n):
                u=(j-(n-1)*.5)*.549
                g.instance('BT • seat %d'%rng.choices(range(4),weights=[6,3,2,1])[0],(*line(u,y),z),atan(2*curve*u))
            for j in range(32):
                x0=-10.804+j*.67525;x1=x0+.67525
                q=[line(x0,y-pitch*.5),line(x1,y-pitch*.5),line(x1,y+pitch*.5),line(x0,y+pitch*.5)]
                g.prism('Raked tier',q,base-.289,z,'carpetGrey')
                if k and i==0:
                    a,c=line(x0,y+1.409),line(x1,y+1.409)
                    g.prism('Front aisle',[q[3],q[2],c,a],U-.291,U,'carpetGrey')
                    if x0<9.35:
                        join('Circle front',a,c,U+.237,.148,1.052,'btWood')
                        join('Sapele cap',a,c,U+.784,.203,.051,'oakMid')
                        for h in (.124,.657):join('Gilt bead',a,c,U+h,.169,.021,'brass')
                        for h in range(4):
                            t=h*.24+.11
                            b('Fluted front',a[0]+t*(c[0]-a[0]),a[1]+t*(c[1]-a[1])+.079,U+.398,.058,.054,.511,'btBlack')
                if j in (2,29):
                    join('Aisle light',q[2],q[3],z-.062,.021,.019,'opalWarm')
                    if k and i:
                        a,c=q[3],q[2]
                        g.prism('Aisle half step',[a,c,(c[0],c[1]+.312),(a[0],a[1]+.312)],z-.305,z-rise/2,'carpetGrey')
    slab('Stalls floor',-13.188,8.979,58.662,72.691,G-.002,.171,'carpetGrey')
    slab('Balcony soffit',-12.914,8.668,58.649,64.702,U-.247,.128,'btWood')
    for i in range(3):
        for j in range(9):g.cyl('Underbalcony light',(C+(j-4)*2.196,59.67+2.18*i,U-.39),.073,.039,'opalWarm',10)
    for x in (-8.861,-2.,4.861):area('Stalls rear',(x,62.011,U-.542),97,4.02,2.1)
def house():
    g.group(P+'06 Auditorium / Acoustic lining')
    for x in (-13.014,8.814):
        side=1 if x>0 else -1
        intervals=[(58.743,75.373,G,14.141)] if side<0 else [(58.743,64.542,G,14.141),(64.542,67.057,G,U),(64.542,67.057,U+2.809,14.141),(67.057,69.674,G,14.141),(69.674,72.36,G+2.81,14.141),(72.36,75.373,G,14.141)]
        for a,v,z,Z in intervals:
            b('House shell',x,(a+v)*.5,(z+Z)*.5,.152,v-a,Z-z,'btWood')
            for j in range(round((v-a)/.107)):
                b('Tulipwood',x-side*.116,a+(j+.5)*.107,(z+Z)*.5,.086,.071,Z-z,'btBlack' if j%3 else 'iron')
        for y in (60.12,63.421,66.872,70.311,73.598):
            b('Acoustic splay',x-.281*side,y,10.618,.261,2.998,3.621,'btWood',.023,.151*side)
            b('Reveal light',x-.428*side,y+1.286,10.227,.065,.06,2.017,'opalWarm')
        for y in (61.22,68.435,72.567):
            area('Side wash',(x-side*1.296,y,8.047),166,2.34,2.88,target=(x,y-.563,10.225),color=(1,.589,.349))
    b('Auditorium back',C,58.755,8.143,21.967,.162,12.9,'btBlack')
    b('Booth window',C,58.861,9.582,7.599,.086,1.523,'darkglass')
    for j in range(7):b('Booth post',C+(j-3)*1.27,58.933,9.602,.077,.063,1.572,'iron')
    # Suspended reflectors. Eight facets span each shallow cylindrical panel.
    slab('House ceiling',-13.116,8.922,58.69,75.45,14.913,.138,'btBlack')
    for i in range(5):
        y=60.225+3.132*i
        for j in range(8):
            a=j*pi/24-pi/6
            for k in range(3):
                b('Curved sound reflector',C+(k-1)*6.673,y+2.504*sin(a),13.021+2.504*(1-cos(a))+.206*(k-1)**2,6.596,.332,.089,'btStone' if k==1 else 'btWood',.007,(a,0,0))
        for k in range(8):
            x=C+(k-3.5)*2.494
            g.cyl('Ceiling can',(x,y+1.29,12.846),.143,.237,'black',16)
            g.cyl('Lens',(x,y+1.29,12.72),.119,.018,'opalWarm',16)
        for x in (-8.,-2.,4.):
            area('House lights',(x,y,12.334),164 if i<2 else 226,4.972,2.756,color=(1,.791,.615))
def stage():
    g.group(P+'07 Stage / Portal and black deck')
    # 24.24 m stage, 9.13 x 7.235 m opening, 9.35 + 2.56 m depth.
    rear=84.743;portal=rear-9.35;apron=rear-11.91
    slab('Black stage',-14.646,9.594,portal,rear,H,.962,'btDeck')
    slab('Apron',C-6.421,C+6.421,apron,portal,H,.962,'btDeck')
    b('Deck edge',C,apron-.017,H-.024,12.86,.064,.051,'oakDark')
    for j in range(17):
        y=apron+j*.697
        b('Deck joint',C,y,H+.004,12.759,.007,.005,'btFolds')
    b('Proscenium head',C,portal,H+9.672,23.24,.335,4.874,'btBlack')
    b('Proscenium bead',C,portal-.239,H+7.313,9.445,.163,.156,'brass')
    for s in (-1,1):
        b('Proscenium cheek',C+s*7.768,portal,H+3.418,6.406,.451,7.634,'btWood')
        b('Border',C+s*4.643,portal-.263,H+3.606,.154,.164,7.215,'brass')
        for i in range(35):
            b('Acoustic ribs',C+s*(4.91+.166*i),portal-.317,H+3.49,.112,.157,7.789,'btBlack')
        drape(C+s*4.16,portal+.45,H+.017,1.39,7.709,'btRuby',.153)
        for i in range(3):
            drape(C+s*(5.3-.43*i),77.312+i*2.56,H+.031,3.726,8.104,'btFolds',.121)
        for i in range(4):
            b('Line array',C+s*5.312,portal-.719,9.843-.36*i,.763,.516,.349,'black',.017,(.021*i,0,0))
            b('Grille',C+s*5.312,portal-.982,9.843-.36*i,.675,.041,.251,'iron',.012)
    for s in (-1,1):
        b('Inner gilt reveal',C+4.493*s,portal-.067,H+3.64,.052,.043,7.195,'btLed')
        b('Outer portal bead',C+5.073*s,portal-.414,H+3.59,.068,.096,7.381,'brass')
        b('Low stage lip',C+6.407*s,portal-1.275,H-.058,.069,2.55,.119,'brass')
        b('Edge of apron',C+3.05*s,apron-.035,H-.119,6.091,.05,.043,'brass')
    for y in (portal-.235,portal-.14):
        b('Portal fillet',C,y,H+7.641,10.255,.102,.071,'brass')
    drape(C,portal+.309,H+6.469,9.252,1.121,'btRed',.114)
    drape(C,83.985,H+.013,16.139,9.85,'btTeal',.042)
    for i in range(3):
        y=73.282+3.131*i
        rod((C-6.396,y,11.422),(C+6.396,y,11.422),.061,'iron')
        for j in range(10):
            x=C+(j-4.5)*1.226
            rod((x,y,11.437),(x,y,10.973),.026,'iron')
            g.cyl('Stage lantern',(x,y,10.852),.171,.437,'btBlack',14)
            g.cyl('Optics',(x,y,10.623),.123,.032,'opalWarm',12)
    for s in (-1,1):
        area('Warm sidelight',(C+s*4.161,72.403,8.221),1012,2.5,2.5,target=(C+s*3.912,76.101,5.326),color=(1,.552,.282))
        area('Backdrop',(C+s*2.171,81.375,3.092),842,3.51,.838,target=(C+s*2.1,83.953,5.832),color=(.356,.682,1))
        area('Apron wash',(C+s*3.17,70.923,9.666),1174,2.783,2.983,target=(C,75.142,H),color=(1,.792,.601))
    # A bare performance stage with a vintage microphone and a stool.
    x=C+.354;y=74.691
    g.cyl('Weighted base',(x,y,H+.027),.172,.051,'iron',24)
    rod((x,y,H),(x,y,H+1.519),.014,'brushedMetal')
    b('Microphone capsule',x,y,H+1.623,.093,.102,.168,'brushedMetal',.032)
    for s in range(6):b('Mic slots',x,y-.052,H+1.574+s*.017,.074,.007,.008,'black')
    g.cyl('Stage stool',(C-1.502,75.271,H+.768),.231,.085,'oakDark',28)
    for i in range(4):
        a=i*pi/2
        rod((C-1.502+.229*cos(a),75.271+.229*sin(a),H),(C-1.502+.164*cos(a),75.271+.164*sin(a),H+.747),.026,'oakMid')
    g.torus('Foot rail',(C-1.502,75.271,H+.284),.199,.021,'brass')
def views():
    camera(78,'Bloomsbury Theatre · the foyer',(10.894,88.943,3.502),(8.312,84.933,3.655),18)
    camera(79,'Bloomsbury Theatre · from the circle',(C-.214,60.719,8.635),(C,72.941,5.438),24)
    camera(88,'Bloomsbury Theatre · curtain call',(C-1.96,74.62,4.263),(C+.75,63.217,5.385),19)
    camera(89,'Bloomsbury Theatre · stalls',(5.862,64.955,4.945),(-1.229,73.358,5.357),20)
    street=[(11.952,96.708,.091),(11.952,94.991,.15),(11.952,91.604,G),(11.877,90.39,G),(11.025,87.749,G),(10.952,84.916,G),
            (10.949,76.046,G),(10.829,72.653,G),(10.429,71.481,G),(9.874,71.102,G)]
    front=[(8.665,71.102,G),(7.879,71.256,G),(6.162,71.992,G),(2.458,71.965,G),(-1.973,71.965,G)]
    stairs=[(10.299,70.639,G),(10.35,67.371,G),(10.35,65.037,G+.073),(10.35,60.927,(U+G)/2),(10.383,60.314,(U+G)/2),
            (10.835,60.113,(U+G)/2),(12.289,60.113,(U+G)/2),(12.68,60.388,(U+G)/2),(12.688,60.933,(U+G)/2+.076),
            (12.688,65.051,U),(12.639,65.461,U),(12.221,65.786,U),(9.02,65.786,U),(7.584,65.521,U),(5.67,65.411,U),
            (3.806,65.117,U),(1.691,64.83,U),(-.814,64.583,U),(-2.094,64.569,U)]
    for title,pts in [('Gordon Street to stalls',street+front),('Foyer to circle',street[5:8]+[(10.82,71.732,G)]+stairs)]:
        route('Bloomsbury Theatre · '+title,[(x,y,z+1.62) for x,y,z in pts])
def build():
    shell();foyer();stairs();seats();house();stage();views()
