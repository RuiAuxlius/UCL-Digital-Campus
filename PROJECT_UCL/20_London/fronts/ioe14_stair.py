"""Three-sided stairwell between A and B. Dimensions in local campus metres.
The U over the lower U is generated from a single section. See the plan study.
"""
from ioe14_parts import *

XL,XR=378.61,389.20
YBACK,YINNER,YFRONT=215.16,217.96,219.76
YMID=.5*(YBACK+YINNER)
M1,M2=385.705,382.105
WIDTH=2.80
XS,XN=XR-WIDTH/2,XL+WIDTH/2
TILES=('Clinker','Clay','Tile','Loam','Clay','Clay','Damp','Tile','Clinker','Clay','Rust')
def claypad(l,r,f,t,z,seed,detail=True):
    # 145 x 145 quarry tile; quadrilateral top faces only on the landing. Edges
    # and mechanical tread nosings remain full solid geometry at grazing angles.
    span(l,r,f,t,z-.219,z-.009,'Aggregate','Landing soffit',.007)
    span(l,r,f,t,z-.011,z-.002,'Grout','Pressed grout')
    nx,ny=round((r-l)/.15),round((t-f)/.15)
    dx,dy=(r-l)/nx,(t-f)/ny
    for j in range(ny):
        for i in range(nx):
            x=l+(i+.5)*dx;y=f+(j+.5)*dy
            m=TILES[(i*i+11*j*j+31*i*j+7*j+i+seed)%len(TILES)]
            if detail:b(x,y,z-.003,dx-.006,dy-.006,.006,m,'Quarry tile')
            else:
                g.mesh('Quarry tile', [xyz0(x+u*(dx-.006),y+v*(dy-.006),z)for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],[(0,1,2,3)],'io14'+m)

def grip(points,wall=False):
    for a,q in zip(points,points[1:]):
        rod(a,q,.024,'Lacquer','Folded handrail',12)
    for e in points:
        orb(*e,.024,'Lacquer','Radius joint',10,6)

def fix(x,y,z,towards):
    # wall socket, pin and hook under the grip
    X,Y=towards
    rod((x,y,z-.152),(x+.025*X,y+.025*Y,z-.152),.048,'Black','Wall rosette',12)
    rod((x,y,z-.152),(x+.094*X,y+.094*Y,z-.152),.0095,'Black','Bracket')
    rod((x+.094*X,y+.094*Y,z-.152),(x+.094*X,y+.094*Y,z),.010,'Black','Upstand')

def flight(start,end,z,Z,count,inside=-1,top=True):
    x0,y0=start;x1,y1=end
    L=math.dist(start,end);u,v=(x1-x0)/L,(y1-y0)/L
    pitch=L/count;rise=(Z-z)/count
    rot=atan2(v,u)
    def p(l,w=0):return x0+l*u-v*w,y0+l*v+u*w
    def cell(l,w0,h,a,w,H,m,n,r=0.):
        b(*p(l,w0),h,a,w,H,m,n,r,rot)
    w=WIDTH
    side_prism(start,end,z-.275,Z-.275,.247,w-.02,'PaleCast','Raking soffit',.006)
    for j in range(count):
        h=z+(j+(rise>0))*rise
        a=(j+.5)*pitch
        edge=a-math.copysign(pitch*.5,rise)
        riser=abs(rise)
        cell(a,0,h-.117,pitch,w,.208,'Grout' if top else 'Rubber','Riser base')
        if top:
            for i in range(19):
                q=(i-9)*(w/19)
                m=TILES[(i*31+j*j+i*j+int(x0))%len(TILES)]
                for row in (-1,1):
                    cell(a+pitch*row*.25,q,h-.007,pitch*.5-.005,w/19-.005,.014,m,'Two rows of laid clay')
                cell(edge-.002,q,h-riser*.5,.009,w/19-.005,riser-.007,TILES[(i*31+j*17+1)%len(TILES)],'Bonded tile riser')
        else:
            cell(a,0,h-.009,pitch-.002,w-.008,.018,'Rubber','Lower landing resilient tread')
        tip=math.copysign(1.,rise)
        cell(edge+.032*tip,0,h+.002,.069,w,.005,'Black','Inset abrasive strip')
        cell(edge+.005*tip,0,h-.011,.017,w+.002,.032,'Brass','Brass nosing',.002)
        cell(edge+.064*tip,0,h+.004,.005,w,.002,'Brass','Brass return')
    # Inner handrail is attached to a 135 mm cast terrazzo balustrade. The
    # centre rail has its own posts. Leave the left-hand lane of each run free.
    R=w*.5
    side_prism(p(0,inside*(R+.0675)),p(L,inside*(R+.0675)),z-.25,Z-.25,
               1.116,.135,'Aggregate','Cast balustrade',.006)
    side_prism(p(0,inside*(R+.0675)),p(L,inside*(R+.0675)),z+.866,Z+.866,
               .041,.142,'Lime','Ground coping',.004)
    for sign in (-1,0,1):
        f=sign*(R-.094)
        h=.989 if sign==inside else .944
        hh=h+abs(rise)*.3
        a=(*p(0,f),z+hh);q=(*p(L,f),Z+hh)
        grip([a,q])
        N=max(2,math.ceil(L/1.22))
        for k in range(N+1):
            t=(k+.17)/(N+.34);u1=t*L;h1=z+t*(Z-z)
            if sign:
                X,Y=p(u1,sign*R);fix(X,Y,h1+hh,(v*sign,-u*sign))
            else:
                X,Y=p(u1)
                c(X,Y,h1+.442,.021,1.002,'Lacquer','Central rail upright',12)
                c(X,Y,z+(min(count-1,int(t*count))+(rise>0))*rise+.009,.043,.013,'Lacquer','Flush floor flange',12)
        if count==6 and not sign:
            if v<0:
                grip([(*p(0),z+.014),(*p(0),z+hh-.055),a])
                grip([q,(*p(L+.43),Z+hh),(*p(L+.43),Z+.008)])
            else:
                grip([(*p(-.43),z+.008),(*p(-.43),z+hh),a])
                grip([q,(*p(L),Z+hh-.055),(*p(L),Z+.014)])

def guard(p,q,z,height=.976,r=.124,mat='Aggregate'):
    x,y=p;u,v=q;L=math.dist(p,q)
    side_prism(p,q,z-.156,z-.156,height+.067,r,mat,'Well upstand',.006)
    side_prism(p,q,z+height-.089,z+height-.089,.038,r+.009,'Lime','Exposed arris',.003)
    rod((x,y,z+height+.045),(u,v,z+height+.045),.024,'Lacquer','Return grip',12)
    N=math.ceil(L/1.14)
    for i in range(N+1):
        t=(i+.07)/(N+.14)
        c(x+(u-x)*t,y+(v-y)*t,z+height,.012,.107,'Black','Standoff',8)
def landing_grips(z,Z,level=0):
    R=WIDTH/2
    xo,xi=390.506,377.304
    yo,yi=215.254,217.866
    # Outer rail turns twice, also serving the extended intermediate landings.
    for a,bb,h,s in [(xo,M1,z,1),(xi,M2,Z,-1)]:
        grip([(a,217.96,h+.992),(a,yo+.06,h+.992),(a-s*.055,yo,h+.992),(bb,yo,h+.992)])
        for y in (215.67,216.82,217.66):fix(a+s*.094,y,h+.992,(-s,0))
        for i in range(5):fix(a-s*(i+.5)*abs(a-bb)/5,YBACK,h+.992,(0,1))
    for a,bb,h in [(XS,M1,z),(XN,M2,Z)]:
        side_prism((a,218.028),(bb,218.028),h-.23,h-.23,1.097,.136,'Aggregate','Hall cheek',.006)
        side_prism((a,218.028),(bb,218.028),h+.867,h+.867,.04,.143,'Lime','Cheek cap',.003)
        s=1 if a==XS else -1
        grip([(a+s*.094,YINNER,h+1.037),(a+s*.094,yi,h+1.037),(bb,yi,h+1.037)])
        for i in range(2):fix(a-s*(i+.5)*abs(a-bb)/2,YINNER,h+1.037,(0,-1))
        grip([(bb,YMID,h+.992),(bb+s*.46,YMID,h+.992),(bb+s*.46,YMID,h+.016)])

def main(split=False):
    L3,UNIT,Z1,Z2=section(split)
    layer('05 • A to B / terrazzo well')
    # The back wall continues down to the lecture floor. Stop the cut at the
    # lower public landing, behind a pair of lecture foyer doors.
    base=L3-24*UNIT
    span(377.02,390.72,215.04,215.16,base-.26,5.178,'Chalk','Wayfinding wall',.004)
    span(377.02,377.21,215.16,220.91,base-.26,4.967,'Chalk','Left return',.004)
    span(390.60,390.72,215.16,220.10,base-.26,5.106,'Chalk','Right return',.004)
    for x in (390.587,377.223):
        b(x,218.06,L3+.065,.027,4.473,.135,'Linen','Scribed skirting')
    # The principal stair is oriented as on the published L3/L4 axonometrics.
    # Between levels the two landings flank a 12-riser straight middle run.
    for sub in (True,False):
        z=L3 if sub else base
        z1,z2=z+6*UNIT,z+18*UNIT
        flight((XR,YFRONT),(XR,YINNER),z,z1,6,-1,sub)
        flight((M1,YMID),(M2,YMID),z1,z2,12,-1,sub)
        flight((XL,YINNER),(XL,YFRONT),z2,z+24*UNIT,6,-1,sub)
        for a,d,H in [(M1,390.60,z1),(377.21,M2,z2)]:
            if sub:claypad(a,d,YBACK,YINNER,H,int(a),False)
            else:span(a,d,YBACK,YINNER,H-.219,H,'Rubber','Lower landing')
            b((a+d)*.5,YBACK+.011,H+.047,d-a,.022,.092,'Linen','Painted skirting')
        landing_grips(z1,z2)
    span(377.02,390.72,215.04,222.62,base-.46,base-.24,'Recess','Lightwell foundation')
    span(377.21,390.60,YFRONT,222.62,base-.24,base,'Rubber','Half-landing to lecture theatres')
    span(XN,XS,218.096,YFRONT,base-.24,base,'Rubber','Lower vestibule')
    span(377.02,390.72,222.49,222.62,base-.26,L3-.18,'Chalk','Lower return wall')
    for x in (377.105,390.65):
        b(x,220.645,(base+L3)/2,.113,3.73,3.826,'Chalk','Lower enclosure')
    for side in (-1,1):
        x=383.91+side*.564
        b(x,222.455,base+1.135,1.108,.098,2.266,'Oak','Foyer leaf',.007)
        b(x,222.397,base+1.41,.257,.028,.94,'Tint','Vision slot')
        rod((x-side*.44,222.32,base+.799),(x-side*.44,222.32,base+1.237),.018,'Steel')
    letter(383.91,222.405,base+2.47,'Lecture theatres',.13,'Ink',(0,-1))
    # Partial-width inner plinth at reception level. A shallow recessed strip
    # remains between the new cast rails and the rough structural columns.
    span(XN,XS,218.095,YFRONT,L3-.23,L3,'Terrazzo','Inner well floor')
    guard((XN+.0675,YFRONT-.0675),(XS-.0675,YFRONT-.0675),L3,.92,.135)
    b(383.91,219.706,L3-.113,7.74,.086,.232,'Linen','Landing return fascia')
    for x in (381.626,386.238):
        b(x,219.193,(7.573+base-.169)*.5,.622,.654,7.573-base+.169,'Cast','Full-depth stair pier',.01)
        for z in (L3+.486,L3+3.022,L4+1.32):
            b(x,219.193,z,.625,.658,.014,'Tie','Board line')
        for z in (L3+.626,L3+2.567,L3+3.16,L4+.918,L4+2.97):
            for q in (-.208,.208):
                rod((x+q,219.511,z),(x+q,219.526,z),.016,'Recess','Form tie',8)
    # Upper floor guard. No rail across the north landing or south first run.
    guard((380.075,219.76),(380.075,222.539),L4,1.01)
    guard((380.075,222.539),(390.605,222.539),L4,1.01)
    guard((390.663,219.904),(390.663,222.539),L4,1.01)
    b(383.91,222.657,L4-.137,13.72,.086,.274,'Chalk','Level four fascia')
    # Three-dimensional returns from the face-mounted grip to the centred
    # cap rail. The flight axis sits 161.5 mm inside the line of the coping.
    for x,side in ((XS,1),(XN,-1)):
        start=(x+side*.094,YFRONT,L3+.989+UNIT*.30)
        q=(x-side*.0675,YFRONT-.0675,L3+.965)
        grip([start,(start[0],YFRONT+.024,start[2]-.013),
              (start[0]-side*.033,YFRONT+.042,start[2]-.029),
              (q[0]+side*.031,YFRONT+.025,q[2]+.014),
              (q[0],YFRONT-.008,q[2]),q])
    start=(XN-.094,YFRONT,L4+.989+UNIT*.30)
    grip([start,(start[0],YFRONT+.048,start[2]),
          (XN-.057,YFRONT+.091,L4+1.055),
          (XN+.022,YFRONT+.091,L4+1.055),
          (380.075,YFRONT+.056,L4+1.055),
          (380.075,YFRONT,L4+1.055)])
    for x,H in ((390.506,L3),(377.304,L4)):
        y=YFRONT;z=H+.944+UNIT*.30
        grip([(x,y,z),(x,y+.204,z),(x,y+.227,z-.018),
              (x+(1 if x>380 else -1)*.09,y+.227,z-.027)])
    # Extend both structural spandrels and white walls over the well edge.
    b(383.9,215.101,5.197,13.70,.134,.047,'LightSteel','Wall cap')
    b(377.115,218.032,4.986,.198,5.756,.039,'LightSteel','Cap')
    layer('06 • Welcome / directional lettering')
    ucl(386.498,215.166,3.56,1.105)
    letter(385.768,215.166,3.044,'Welcome to IOE',.322,'Indigo')
    letter(385.659,215.166,2.739,'UCL Faculty of Education and Society',.133,'Indigo')
    letter(386.341,215.166,2.317,'#WeAreIOE',.18,'Indigo')
    for txt,z in [('Level 4',4.514),('Access to Wing',4.335),('Social Learning Space & IOE Library',4.156),('Exit to Woburn Square & Thornhaugh Street',3.977)]:
        size=.122
        wid=sum(glyph(False,k)[0]+.018 for k in txt)*size
        letter(387.964+wid*.5,215.165,z,txt,size,'Ink')
        arrow(387.855,215.173,z+.045,1,1,.099)
    for i,txt in enumerate(('Logan Hall','Punnett Hall','Jeffery Hall')):
        h=1.346-.291*i
        letter(380.444,215.167,h,txt,.179,'Ink')
        arrow(381.073,215.18,h+.065,-1,-1,.157)
    for h in (.295,.627):
        wallface(390.592,216.086,Z1+h,.313,.134,.013,'LightSteel','Return grille',(-1,0))
        for k in range(5):
            wallface(390.577,216.086,Z1+h+(k-2)*.019,.284,.009,.007,'Shadow','Vent',(-1,0))
    wallface(390.594,219.418,1.553,.662,.438,.016,'Ink','Tactile map',(-1,0))
    letter(390.569,219.418,1.619,'Level 3',.082,'Paper',(-1,0))
    letter(390.569,219.418,1.473,'20 Bedford Way',.052,'Paper',(-1,0))

