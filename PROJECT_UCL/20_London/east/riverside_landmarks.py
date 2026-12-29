"""Legible distant silhouettes for the river. No rooms inside these two venues.
Aquatics profiles estimated from ZHA's published legacy sections. The Stadium's
upper ring follows the radial projection of its OSM outline.
"""
from east_parts import *
from riverside import ways
from math import atan
from bisect import bisect_right
TAG='02 Olympic Park / '
def smooth(a,keys):
    j=bisect_right([p[0]for p in keys],a)
    if j==0:return keys[0][1]
    if j==len(keys):return keys[-1][1]
    x,y=keys[j-1];X,Y=keys[j];t=(a-x)/(X-x)
    l,k=keys[max(0,j-2)];L,K=keys[min(len(keys)-1,j+1)]
    h=(Y-k)/(X-l);H=(K-y)/(L-x)
    return y+(Y-y)*t*t*(3-2*t)+(X-x)*(h*t*(1-t)**2-H*t*t*(1-t))
def quad(f,name,pts,m):
    g.mesh(name,[f.p(*p)for p in pts],[(0,1,2,3)],m)
def aquatic():
    g.group(TAG+'01 London Aquatics Centre')
    # x runs from northwest plaza to the southeast diving end.
    f=Room(29.516,194.68,radians(-50.01))
    plan=Polygon(ways[1169737833]['xy']).buffer(0)
    mass(O,plan,-.46,3.84,'uSawn','Curved concrete plinth')
    mass(O,plan.buffer(-.094),3.84,4.164,'uCast','Plinth lip')
    mass(O,plan.buffer(-.677),4.166,4.928,'uFloor','Access deck')
    # Thermal break and continuous ribbon to the lower rooms.
    pts=list(plan.buffer(.024).exterior.coords)
    for a,b in zip(pts,pts[1:]):
        p,L=edge(O,a,b)
        if L<1.2:continue
        p.b('Ribbon',0,.0,2.763,L,.114,1.411,'darkglass')
        for i in range(max(1,round(L/2.37))):
            p.b('Pier',(i+.5)*L/max(1,round(L/2.37))-L*.5,.0,2.758,.117,.256,1.528,'uPowder')
    rail=[(-80,16.51),(-65,16.86),(-54,18.33),(-30,26.22),(1,31.551),(22,31.07),(48,25.41),(64,18.78),(80,9.74)]
    crown=[(-80,16.06),(-58,17.134),(-30,21.672),(.0,26.309),(22,25.923),(48,21.398),(68,15.379),(80,9.26)]
    base=[(-80,14.718),(-60,13.232),(-45,14.474),(-21,17.571),(2,16.332),(27,12.79),(49,14.936),(65,13.921),(80,8.356)]
    width=[(-80,18.745),(-69,23.431),(-37,34.851),(0,40.37),(21,39.74),(43,35.667),(63,30.111),(80,21.382)]
    def surf(x,t,upper=True):
        w=smooth(x,width)
        z=smooth(x,rail)-(.0 if upper else 1.288)
        u=smooth(x,crown if upper else base)
        h=t*t*(2.-t*t) if upper else t*t
        return (x,t*w,u+h*(z-u))
    # Double-curved skin and warm underside, topologically separate.
    for side,mat in ((True,'rivTin'),(False,'uWarm')):
        pts=[];faces=[]
        for i in range(65):
            x=-80+i*2.5
            for j in range(33):
                pts.append(f.p(*surf(x,(j-16)/16,side)))
                k=i*33+j
                if j<32 and i<64:faces.append((k,k+33,k+34,k+1)if side else(k,k+1,k+34,k+33))
        g.mesh('Wave',pts,faces,mat,True)
    for i in range(64):
        x=-80+i*2.5
        for t in(-1.,1.):
            q=[surf(x,t),surf(x+2.5,t),surf(x+2.5,t,False),surf(x,t,False)]
            quad(f,'Fascia',q,'rivLight')
            f.rod('Edge',q[0],q[1],.096,P,6)
    for x in(-80,80):
        for i in range(32):
            t=(i-16)/16
            quad(f,'Liner',[surf(x,t),surf(x,t+.0625),surf(x,t+.0625,False),surf(x,t,False)],'uCast')
    for j in range(-13,14):
        t=j/14
        f.path('Seam',[(x,y,z+.047)for x,y,z in [surf(-80+i*5,t) for i in range(33)]],.042,'uPowder',5)
    for s in(-1,1):
        def edgept(x,frac):
            y=smooth(x,width)*.659
            u=surf(x,s*.703,False)[2]-.047
            return (x,s*y*(.956+.113*frac),4.846+(u-4.846)*frac)
        for i in range(56):
            x=-59.471+i*2.421
            for j in range(5):
                t=j/5
                pts=[edgept(x,t),edgept(x+2.421,t),edgept(x+2.421,t+.2),edgept(x,t+.2)]
                quad(f,'Gallery windows',pts,'glass'if j%3 else 'darkglass')
                f.rod('Transom',pts[0],pts[1],.056,'uPowder',5)
            f.rod('Frame',edgept(x,0),edgept(x,1),.08,J,6)
        for x in(-50.51,65.986):
            p=f.at(x,s*16.517)
            p.shape('Haunch',[(-7.773,4.386),(5.22,4.386),(1.891,14.572),(-2.266,15.614)],-2.449,2.449,'uCast')
            p.rod('Cheek',(0,.0,4.742),(4.716,s*12.726,17.831),1.062,C,9,2.031)
    for x in(-59.468,76.089):
        for i in range(22):
            y0=(i-11)/11;y1=(i-10)/11
            a=surf(x,y0*.668,False);b=surf(x,y1*.668,False)
            quad(f,'End lights',[(x,a[1],4.392),(x,b[1],4.392),b,a],'glass')
            f.rod('Mullion',(x,a[1],4.162),a,.084,'uPowder',5)
def stadium():
    g.group(TAG+'02 London Stadium')
    pts=ways[486297861]['xy'];centre=Polygon(pts).centroid
    f=Room(centre.x,centre.y)
    pp=[f.un(*p)for p in pts]
    radial=sorted((atan2(y,x),hypot(x,y))for x,y in pp)
    radial=[(a-tau,r)for a,r in radial]+radial+[(a+tau,r)for a,r in radial]
    f.poly('Concourse',pp,-.168,4.518,'eSlate')
    f.poly('Podium',[(x*.969,y*.969)for x,y in pp],4.52,9.442,'uPowder')
    f.poly('Turf',[(x*.472,y*.472)for x,y in pp],9.449,9.481,'meadow')
    # The membrane, facade wrap and cable network are represented at river-view scale.
    def ring(i,offset,h):
        a=(tau*i/112+pi)%tau-pi;r=smooth(a,radial)+offset
        return (r*cos(a),r*sin(a),h)
    for j in range(112):
        def p(u,d,z):return ring(j+u,d,z)
        def span(name,u,v,z,m,c):
            quad(f,name,[p(u,z[0],z[1]),p(v,z[0],z[1]),p(v,z[2],z[3]),p(u,z[2],z[3])],m)
        span('Concourse lip',0,1,(-6.,8.914,-.21,15.497),'uPowder',0)
        span('Concourse glass',0,1,(-.253,15.37,1.137,19.47),'darkglass',0)
        span('Fabric wrap',.012,.987,(.537,19.386,4.54,33.296),'uPaper' if j%5 else 'uCast',0)
        span('Colour band',.021,.978,(.729,19.644,1.691,24.497),'rivClaret' if j%4 else 'rivLight',0)
        span('Tensile roof',0,1,(6.91,46.147,-55.79,38.747),'uDry',0)
        span('Translucent strip',0,1,(-55.79,38.747,-71.699,37.774),'rivLight',0)
        span('Raked seating',0,1,(-6.67,33.112,-61.606,9.649),'rivClaret',0)
        for offset,z,m,w in ((-.411,19.611,C,.68),(1.817,36.728,P,.772),(7.425,46.886,P,.442),(-.646,46.854,'uDry',.402),(-71.816,37.741,'uPowder',.431)):
            f.rod('Hoop',p(0,offset,z),p(1,offset,z),w,m,8)
        f.rod('Outer strut',p(0,-4.351,8.341),p(.5,2.527,36.914),.521,'uSteelBlue',7)
        if not j%2:
            for u in(0,2):
                f.rod('Triangular truss',p(1,1.841,36.681),p(u,7.426,46.879),.41,P,7)
                f.rod('Triangular truss',p(1,1.841,36.681),p(u,-.646,46.854),.349,P,7)
            f.rod('Compression member',p(0,7.392,46.851),p(0,-.671,46.851),.38,P,7)
        f.rod('Rafter',p(0,7.054,46.73),p(0,-71.742,37.916),.216,P,7)
        if j%8==0:
            f.rod('Pendant',p(-1,-69.629,37.673),p(0,-71.688,30.873),.29,C,6)
            f.rod('Pendant',p(1,-69.629,37.673),p(0,-71.688,30.873),.29,C,6)
        # Reference area 6,500 m²; fields on the exterior south-facing membrane.
        if 62<=j<104:
            for k in range(4):
                x=-9.4-k*6.481
                span('Photovoltaic field',.052,.949,(x,45.461+x*.116,x-5.427,45.461+(x-5.427)*.116),'rivPV',0)
    p=f.at(144.027,.741,T)
    p.txt('LONDON STADIUM',.0,0,29.184,5.212,'uSmoke',.177)
def build():
    aquatic();stadium()
