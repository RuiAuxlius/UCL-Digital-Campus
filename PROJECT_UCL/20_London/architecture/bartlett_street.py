"""Walkable pavements via Endsleigh Gardens and Taviton. The 2026 project
OSM snapshot fixes the sequence of plane trees, vehicle gates and cycle racks.
Pavement bonding, street kit and individual crowns are interpretations.
"""
from bartlett_parts import *
P='43 Endsleigh Gardens / '

def bike(f,m):
    for x in (-.543,.543):
        last=None
        for i in range(23):
            a=i*tau/22;v=(x+.332*cos(a),0,.36+.332*sin(a));u=(x+.304*cos(a),0,.36+.304*sin(a))
            if last:
                f.rod(last[0],v,.022,'btSmoke','Tyre',7)
                f.rod(last[1],u,.009,'brushedMetal','Rim',5)
            f.rod((x,-.024 if i%2 else .024,.36),u,.002,'brushedMetal','Spoke',4)
            last=v,u
        f.rod((x,-.049,.36),(x,.049,.36),.018,'btDull','Hub',8)
    for a,b in [((-.543,.36),(-.034,.312)),((-.543,.36),(-.179,.775)),((-.179,.775),(-.034,.312)),((-.034,.312),(.326,.701)),((-.179,.775),(.296,.816)),((.281,.89),(.543,.36))]:
        f.rod((a[0],0,a[1]),(b[0],0,b[1]),.018,m,'Bicycle frame')
    f.rod((-.179,0,.779),(-.225,0,.937),.014,'brushedMetal','Seat post')
    f.b(-.23,0,.941,.216,.109,.048,'btSmoke','Saddle',r=.009)
    f.rod((.28,0,.884),(.259,0,1.024),.016,'brushedMetal','Stem')
    f.rod((.26,-.303,1.028),(.26,.303,1.028),.012,'brushedMetal','Handlebar')
    for j in (-1,1):
        f.rod((.256,.304*j,1.026),(.178,.304*j,1.017),.018,'btSmoke','Grip')
        f.rod((-.034,j*.058,.312),(-.134*j,j*.072,.313+j*.126),.009,'btZinc','Crank')
        f.b(-.134*j,j*.118,.313+j*.126,.053,.118,.014,'btMill','Pedal')
def street_assets():
    f=Frame()
    for m in ('btRuby','btDull','btInd'):
        with g.prototype('GS • bike '+m):bike(f,m)
    with g.prototype('GS • Sheffield'):
        for d in (-1,1):
            f.c(.386*d,0,.369,.029,.738,'btDull','Stanchion',10)
            f.c(.386*d,0,.035,.049,.069,'btDull','Socket',10)
            f.c(.386*d,0,.628,.031,.082,'btCream','Reflector',10)
            for j in range(4):
                def knot(k):return (d*(.301+.085*cos(pi/8*k)),0,.737+.085*sin(pi/8*k))
                f.rod(knot(j),knot(j+1),.029,'btDull','Bend',9)
        f.rod((-.302,0,.822),(.302,0,.822),.029,'btDull','Rail',10)
    with g.prototype('GS • column lamp'):
        for z,r,h,r2 in ((.042,.19,.093,.19),(.706,.133,1.384,.121),(1.436,.129,.134,.085),(4.031,.081,5.121,.04)):
            f.c(0,0,z,r,h,'btSmoke','Street lantern',12,r2)
        f.b(0,-.137,.879,.106,.023,.396,'btMill','Access hatch')
        f.rod((0,0,6.521),(0,-1.42,6.547),.039,'btDull','Outreach')
        f.rod((0,-1.196,6.545),(0,-1.917,6.545),.104,'btSmoke','Lamp head',8,.065)
        f.b(0,-1.623,6.466,.165,.413,.034,'opalWarm','Lens')
    with g.prototype('GS • utility lid'):
        f.b(0,0,.005,.653,.587,.01,'btSmoke','Drain frame')
        f.b(0,0,.012,.598,.529,.011,'btDull','Drain')
        for i in range(13):f.b(0,-.236+.039*i,.02,.559,.013,.009,'btSmoke','Slot')
    with g.prototype('GS • speckled canopy'):
        # A single branch tip is reused across all pollarded trees.
        r=Random(7760)
        for i in range(16):
            a=i*2.399963;d=r.uniform(.371,.94);h=r.uniform(.36,1.51);e=(cos(a)*d,sin(a)*d,h)
            f.rod((0,0,.04),e,.014,'bark','Lateral',5,.004)
            for j in range(20):
                t=r.uniform(.39,1.09)
                x,y,z=[u*t+r.uniform(-.207,.207) for u in e];b=r.uniform(0,tau);v=r.uniform(.07,.161);u=.615*v
                p,q=v*cos(b),v*sin(b);ax,ay=u*sin(b),-u*cos(b);lift=r.uniform(-.073,.067)
                pts=[(x-p,y-q,z-lift),(x-ax,y-ay,z),(x+p,y+q,z+lift),(x+ax,y+ay,z),(x,y,z+.037)]
                g.mesh('Plane leaf',pts,[(k,(k+1)%4,4) for k in range(4)],r.choice(('leaf1','leaf2','leaf3','leaf4')))
    for i in range(2):
        r=Random(7717+i)
        with g.prototype('GS • London plane %d'%i):
            x=y=0.;b=0.;rad=.31
            for j in range(4):
                h=.732+r.uniform(-.125,.117);u=x+r.uniform(-.114,.113);v=y+r.uniform(-.125,.125)
                f.rod((x,y,b-.058),(u,v,b+h+.05),rad,'bark','Bole',11,rad*.933)
                f.bulb(u,v,b+h,rad*.961,'bark','Callus',9)
                x=u;y=v;b+=h;rad*=.931
            for j in range(8):
                a=j*2.399+i;wx=cos(a);wy=sin(a);L=r.uniform(1.175,2.427);H=r.uniform(2.911,4.934)
                mid=(x+.59*wx*L,y+.61*wy*L,b+H*.44)
                end=(x+wx*L,y+wy*L,b+H)
                f.rod((x,y,b-.639),mid,.156,'bark','Leader',9,.103);f.rod(mid,end,.113,'bark','Fork',8,.084)
                f.bulb(*end,.154,'bark','Pollard head',8)
                for k in range(4):
                    aa=a+r.uniform(-1.75,1.75);d=r.uniform(.69,1.814)
                    v=(end[0]+cos(aa)*d,end[1]+sin(aa)*d,end[2]+r.uniform(1.099,2.963))
                    f.rod(end,v,.046,'bark','Limb',6,.009)
                    f.place('GS • speckled canopy',v[0],v[1],v[2]-.395,r.uniform(0,tau),r.uniform(.761,1.203))
                    for h in range(3):
                        a1=aa+r.uniform(-1.315,1.284);t=.38+h*.176
                        p=tuple(u*t+b*(1-t) for b,u in zip(end,v))
                        f.rod(p,(p[0]+.589*cos(a1),p[1]+.589*sin(a1),p[2]+.885),.014,'bark','Twig',5,.003)
def plant(x,y,var,size=1):
    f=Frame(x,y,.073)
    f.b(0,0,-.007,1.611,1.569,.033,'btSmoke','Pit')
    for j in range(18):
        x=(j-8.5)*.084
        f.b(x,0,.018,.061,1.469,.019,'btDull','Root grating')
    f.c(0,0,.027,.383,.027,'btVein','Mulch',14)
    f.place('GS • London plane %d'%(var%2),0,0,0,var*2.313,size)
def flags(f,length,depth,seed,rev=False):
    r=Random(seed);n=max(1,round(depth/.686));d=depth/n
    f.b(length/2,depth/2,-.045,length,depth,.188,'btVein','Sub-base')
    for i in range(n):
        x=0
        while x<length-.011:
            w=(r.choice((.72,.901,.988,1.121,1.227)) if x>.001 or i%2 else .504)
            if x+w>length-.314:w=length-x
            z=.065+r.uniform(-.00064,.00068)
            f.b(x+.5*w,d*(i+.5),z-.012,w-.009,d-.008,.024,'paving'+str(r.choice((0,1,1,2,3,4,4,5))),'Yorkstone slab',r=.003)
            x+=w
    s=1 if rev else -1;y=depth if rev else 0
    for i in range(ceil(length/.982)):
        m=ceil(length/.982);u=length/m
        f.b((i+.5)*u,y+.095*s,-.004,u-.006,.19,.139,'granite','Set kerb',r=.004)
    for k in (0,1):
        f.b(length/2,y+s*(.347+.127*k),-.016,length,.062,.01,'btSun','Kerb restriction')
    f.b(length/2,y+s*.451,-.044,length,1.106,.036,'asphalt','Gutter')
def racks(x,y,n,a=pi):
    f=Frame(x,y,.068,a)
    for i in range(n):
        f.place('GS • Sheffield',.931*i,0,0,pi/2)
        if i%3!=1:f.place('GS • bike '+['btDull','btRuby','btInd'][i%3],.931*i+.139,-.036,0,pi/2+.088*(i%2-.5))
def gordon():
    from bartlett_school import A
    f=Frame(A.x,A.y,0,A.a)
    g.group(P+'01 Gordon Street / At the gallery')
    flags(f.sub(-4.629,-4.031),31.651,5.678,148)
    # Local street surface sits just above the prior model carriageway and below the flags.
    f.b(10.85,-7.924,-.071,37.202,6.787,.073,'asphalt','Resurfaced lane')
    for j in range(6):f.b(-4.27+j*5.752,-7.993,-.031,2.772,.093,.006,'btCream','Centre marking')
    f.place('GS • column lamp',1.639,-3.481,.067)
    for x in (4.789,18.035):f.place('GS • utility lid',x,-1.722,.065)
    for x in (5.392,12.592,18.072):f.place('GS • Sheffield',x,-3.627,.07,0)
    f.place('GS • bike btDull',5.39,-3.634,.064,.053)
    f.place('GS • bike btRuby',18.141,-3.65,.065,.116)
    g.group(P+'02 Endsleigh Gardens / Plane walk')
    flags(f.sub(-4.201,55.582,0,-pi/2),53.925,5.253,676)
    f.b(-7.566,27.17,-.069,5.622,57.981,.098,'asphalt','Endsleigh lane')
    for j,(x,y) in enumerate([(-87.686,118.808),(-85.248,127.891),(-84.7,137.993),(-83.988,149.48),(-83.768,158.529),(-82.61,168.736)]):
        plant(x,y,j,.86+.041*j)
    for y in (6.759,23.651,41.441):f.place('GS • utility lid',-2.739,y,.067,.04)
    for y in (12.086,33.161,51.513):f.place('GS • column lamp',-3.695,y,.073,-pi/2)
    f.b(-2.166,.386,-.01,4.104,2.921,.099,'paving2','Corner approach')
    # Under the gallery, existing paving steps up to the polished interior floor.
    f.b(10.672,1.089,.091,18.739,.263,.047,'btDull','Threshold')
    f.b(.966,9.111,.084,.329,2.348,.033,'btDull','Threshold')
def taviton():
    g.group(P+'03 Taviton Street / Campbell House')
    f=Frame(-83.57,171.286,0,-.0061)
    # Frontage to the inside of the curve. All measured tree locations use world XY.
    flags(f.sub(0,-5.08),24.301,5.08,381,True)
    flags(f.sub(24.31,-6.08),59.332,6.08,399,True)
    flags(f.sub(83.652,-6.161),40.376,6.161,998,True)
    f.b(60.012,5.163,-.068,123.924,9.164,.09,'asphalt','Taviton carriageway')
    for j in range(21):f.b(j*6.118+1.115,5.771,-.015,2.713,.084,.009,'btCream','Broken line')
    for j,(x,y) in enumerate([(-14.398,169.58),(-.906,169.517),(37.234,169.082)]):plant(x,y,j+13,1.22 if j==2 else 1.068)
    for x,y in [(-74.166,170.598),(-54.085,170.393),(-26.617,170.224),(1.51,170.026),(34.174,169.86)]:
        Frame().place('GS • column lamp',x,y,.068,pi)
    racks(-30.643,170.099,5)
    racks(-8.003,169.869,5)
    racks(38.172,170.028,3)
    for x in (-71.183,-49.445,-38.297,-7.139,4.991,26.261,32.681):Frame().place('GS • utility lid',x,167.563,.067,.117)
    # UCL gate on the rear lane of 22 Gordon Street.
    for x in (-59.068,-56.37):
        Frame().b(x,164.993,1.371,.201,.205,2.724,'btDull','Gatepost')
    for i in range(20):Frame().b(-59.03+.139*i,165.03,1.338,.038,.071,2.392,'btMill','Gate bar')
    for z in (.356,2.181):Frame().b(-57.724,165.03,z,2.66,.065,.046,'btMill','Gate stiffener')
def connect():
    from bartlett_school import A,E
    line=[A.p(x,y,1.575) for x,y in [(E,2.569),(E,.183),(22.677,-1.117),(21.637,-1.641),(18.819,-2.381),(15.894,-2.403),(7.827,-2.337),(-.238,-2.253),(-1.407,-1.836),(-1.789,-1.054),(-1.828,3.684),(-1.429,16.099),(-1.332,46.737),(-1.329,54.161)]]
    line.extend([(x,y,1.68) for x,y in [(-79.92,167.497),(-79.291,168.095),(-77.856,168.7),(-60.772,168.735),(-51.205,168.527),(-26.329,168.172),(-15.201,167.475),(-1.856,167.173),(2.227,167.926),(8.369,169.469),(17.119,169.522),(18.196,169.423)]])
    route('Endsleigh Gardens | From the Bartlett to Taviton Street',line)
def build(only='all'):
    if only=='C':return
    street_assets()
    if only in ('A','all'):gordon()
    if only in ('S','all'):taviton()
    if only=='all':connect()
