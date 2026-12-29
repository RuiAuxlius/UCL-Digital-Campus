"""UCL East, Marshgate. Public exterior, assembled in true East campus world metres.
Local X follows the southern elevation. See East_Marshgate.md for evidence and assumptions.
"""
import random,json
from math import sin,cos,pi,atan2,hypot,tau,ceil
from pathlib import Path
import geo
from geo import group,box,prism,cyl,beam,mesh,label
from campus_api import area,camera,route
PALETTE={'mgLimestone':'d4c8b2','mgChalk':'ded3bf','mgFlint':'cebea4','mgOchre':'bdab8e',
         'mgSawn':'baa889','mgSawn2':'c2af90','mgSawn3':'b5a484','mgShadow':'746855',
         'mgPole':'38393b','mgSeal':'20232a','mgSun':'e2d3b5','mgWarm':'b99c7d',
         'mgBlind':'a49d91','mgBrown':'583629','mgOxide':'8f502e','mgRust':'854126',
         'mgEarth':'a86239','mgZinc':'726d66','mgBlue':'3f505a','mgPlant':'77756c',
         'mgBronze':'76513c','mgWhite':'e3ded3','mgLight':'f1d6a2','mgFlue':'514f4c'}
G='40 Marshgate / '
R=random.Random(1826)
O=next(f['xy']for f in json.loads((Path(__file__).parent/'ways.json').read_text())if f['id']==964277509)
X,Y=O[1];A=atan2(O[5][1]-Y,O[5][0]-X)
C,S=cos(A),sin(A)
outline=[((x-X)*C+(y-Y)*S,(y-Y)*C-(x-X)*S)for x,y in O]
SW,SE,NE,NW=outline[1],outline[5],outline[10],outline[0]
H2,H4,H7,HW,HE=9.47,17.76,30.04,45.86,52.18
E=SE[0];W=NW[0];N=NE[1]
def p(x,y,z=0):return X+x*C-y*S,Y+x*S+y*C,z
def b(n,x,y,z,w,d,h,m='mgChalk',a=0,bevel=0):box(n,p(x,y,z),(w,d,h),m,A+a,bevel)
def slab(n,pts,z0,z1,m):prism(n,[p(*t)[:2]for t in pts],z0,z1,m)
class Edge:
    def __init__(self,u,v):
        dx,dy=v[0]-u[0],v[1]-u[1]
        self.o=u;self.L=hypot(dx,dy);self.a=atan2(dy,dx)
        self.c,self.s=cos(self.a),sin(self.a)
    def pt(self,u,v=0):
        x,y=self.o
        return x+self.c*u+self.s*v,y+self.s*u-self.c*v
    def loc(self,u,v,z):return p(*self.pt(u,v),z)
    def part(self,a,t):return Edge(self.pt(a),self.pt(t))
    def bar(self,n,x,r,z,w,d,h,m='mgLimestone',bev=0):
        if min(w,d,h)>.0004:box(n,self.loc(x,r,z),(w,d,h),m,A+self.a,bev)
    def text(self,n,x,r,z,h,m='mgWhite'):
        label('Lettering • '+n,n,self.loc(x,r,z),h,m,(pi/2,0,A+self.a),extrude=.012,bevel=.001)
    def curtain(self,z,h,n=None,transparent=False,r=-.6,door=False):
        L=self.L; n=n or max(1,round(L/1.477));w=L/n
        levels=max(1,round(h/4.247))
        for i in range(n):
            x=(i+.5)*w
            for j in range(levels):
                base=z+h*j/levels;dh=h/levels
                m='clearPane' if transparent else R.choice(('darkglass','darkglass','glass'))
                self.bar('Glazed unit',x,r,base+dh*.5,w-.047,.052,dh-.069,m)
                if not transparent and R.random()<.193:
                    self.bar('Setback louvre',x,r+.029,base+dh-.514,w-.211,.03,.756,'mgBlue')
                self.bar('Transom',x,r+.036,base+dh-.131,w-.03,.112,.163,'mgPole')
            if i==0:self.bar('Stile',.029,r+.054,z+h/2,.066,.198,h,'mgPole')
            self.bar('Stile',x+w*.5-.026,r+.054,z+h/2,.066,.198,h,'mgPole')
        for k in range(levels+1):
            self.bar('Mullion cap',.5*L,r+.067,z+k*h/levels,L,.193,.099,'mgPole')
        if door:
            for s in (-1,1):
                x=L*.5+s*.846
                self.bar('Automatic door',x,r+.193,z+1.487,1.648,.038,2.851,'clearPane')
                self.bar('Pull',x-s*.713,r+.289,z+1.23,.047,.068,.784,'brushedMetal')
                for t in (-1,1):self.bar('Leaf',x+t*.792,r+.218,z+1.493,.065,.085,2.913,'mgSeal')
                for i in range(9):self.bar('Manifestation',x+(i-4)*.174,r+.222,z+1.445,.062,.037,.053,'mgSun')
            self.bar('Track',L*.5,r+.212,z+2.976,3.477,.332,.224,'mgPole')
    def cladding(self,z,h,r=0,metal=False):
        L=self.L;nx=max(1,round(L/(1.18 if metal else 3.43)));ww=L/nx
        nz=max(1,round(h/(3.367 if metal else 4.157)));hh=h/nz
        self.bar('Joint shadow',L/2,r-.273,z+h/2,L,.382,h,'mgBrown' if metal else 'mgShadow')
        for j in range(nz):
            for i in range(nx):
                mat=R.choice(('mgOxide','mgRust','mgEarth','mgOxide'))if metal else R.choice(('mgLimestone','mgChalk','mgLimestone','mgFlint'))
                self.bar('Weathering steel'if metal else 'Precast unit',ww*(i+.5),r-.063,z+(j+.5)*hh,ww-.018,.128,hh-.015,mat,.005)
    def formed(self,z=0,h=H2):
        # Vertical board imprint, tapered tie holes, horizontal pour joints.
        L=self.L;count=max(1,round(L/.184));w=L/count
        self.bar('In-situ base',L*.5,-.273,z+h*.5,L,.46,h,'mgShadow')
        for j in range(3):
            ht=h/3
            for i in range(count):
                x=w*(i+.5)
                self.bar('Board impression',x,-.043+R.uniform(-.005,.005),z+ht*(j+.5),w-.003,.087,ht-.013,
                         R.choice(('mgSawn','mgSawn','mgSawn2','mgSawn3')))
                if i%7==2:
                    for t in (.211,.794):
                        k=z+ht*(j+t)
                        beam('Form tie',self.loc(x,-.006,k),self.loc(x,.009,k),.026,'mgShadow',8,.022)
        self.bar('Recessed base',L*.5,.004,z+.086,L,.026,.172,'mgShadow')
    def screen(self,z,h,count,floors,depth=.87,open_air=False):
        # Concrete mullions have wider street faces and a bevelled arris.
        L=self.L;w=L/count
        bot,top=.524,.615 if z<29 else 1.238
        ht=h-bot-top;dz=ht/floors
        self.bar('Fascia',L/2,-.5*depth,z+bot*.5,L,depth,bot,'mgLimestone')
        self.bar('Head',L/2,-.5*depth,z+h-top*.5,L,depth,top,'mgLimestone')
        for i in range(count+1):
            u=i*w
            ww=.348 if i not in (0,count) else .481
            if i==0:u+=ww/2
            if i==count:u-=ww/2
            for j in range(floors):
                lo=z+bot+dz*j;hi=lo+dz-.013
                pts=[self.loc(u+x,r,k)for k in (lo,hi)for x,r in
                     ((-ww/2,-.021),(-ww/2+.021,0),(ww/2-.021,0),(ww/2,-.021),
                      (ww*.407,-depth),(-ww*.407,-depth))]
                mesh('Precast fin',pts,geo.ends(6),R.choice(('mgLimestone','mgChalk','mgLimestone')))
            if i==count:continue
            if i%2==0:
                for k in (z+bot*.5,z+h-top*.5):
                    self.bar('Movement joint',u,.004,k,.018,.01,bot if k<z+bot else top,'mgShadow')
            if open_air:continue
            x=w*(i+.5)
            for j in range(floors):
                lo=z+bot+dz*j
                self.bar('Recessed unit',x,-depth-.061,lo+dz*.5,w,.102,dz,'darkglass' if R.random()<.69 else 'glass')
                self.bar('Frame',u,-depth+.013,lo+dz/2,.158,.191,dz,'mgPole')
                self.bar('Mullion',x+w*.198,-depth+.008,lo+dz/2,.046,.102,dz,'mgPole')
                self.bar('Spandrel',x,-depth,lo+dz-.293,w,.117,.548,'mgPole')
                self.bar('Aluminium lip',x,-depth+.037,lo+.061,w,.177,.112,'mgSeal')
                self.bar('Ventilator',x,-depth+.014,lo+dz*.688,w,.114,.062,'mgPole')
                if R.random()<.135:
                    self.bar('Perforated blind',x,-depth+.012,lo+.66*dz,w-.258,.024,.484,'mgBlue')
                if R.random()<.074:
                    self.bar('Tilt light',x,-depth+.063,lo+dz*.681,w-.357,.245,.071,'mgPole')

def entrance(e,name):
    e.curtain(.041,8.912,transparent=True,r=-.267,door=True)
    w=e.L
    e.bar('Soffit',w/2,-.311,9.158,w,.824,.574,'mgOxide')
    e.bar('Mat',w/2,-.245,.052,4.016,2.354,.076,'mgSeal')
    e.bar('Letter rail',w/2,-.057,3.615,w,.252,.835,'mgBrown')
    e.text(name,w/2,.094,3.642,.394)
    for s in (-1,1):
        x=w/2+s*2.158
        e.bar('Bollard',x,.702,.546,.177,.18,1.075,'mgPole')
        e.bar('Strip',x,.702,.934,.181,.184,.061,'opalWarm')
    e.bar('LED',w/2,.112,3.224,w-.158,.418,.043,'opalWarm')
    area('Marshgate | recessed entry',e.loc(w*.5,.934,4.217),319,w*.795,1.831,e.loc(w*.5,-.327,.774))
    e.bar('Lobby wall',w*.5,-6.135,4.512,w+3.511,.31,9.026,'mgSawn')
    for j in range(5):
        e.bar('Baffle',w*.5,-.993-j*.979,8.796,w,.147,.103,'opalWarm')
    area('Marshgate | foyer',e.loc(w*.5,-3.326,7.362),784,5.343,3.866)
    e.bar('Welcome counter',w*.242,-4.272,.571,w*.438,.827,1.142,'mgBronze')
    e.bar('Countertop',w*.242,-4.272,1.164,w*.459,.938,.056,'mgSun')

def canopy_soffit(x,y,w,d):
    n=max(1,round(w/2.23));m=max(1,round(d/2.051))
    for i in range(n):
        for j in range(m):
            a=x+(i+.5)*w/n;r=y+(j+.5)*d/m
            b('Soffit panel',a,r,H2-.035,w/n-.012,d/m-.012,.079,'mgSun')
            if i%2==1 and j%2==0:
                cyl('Recess',p(a,r,H2-.077),.093,.019,'mgPole',10)
                cyl('Downlight',p(a,r,H2-.092),.073,.018,'opalWarm',10)

def plinth():
    group(G+'01 Street level / Public thresholds')
    base=[SW,(56.014,0),(56.014,3.081),(62.468,3.081),(62.468,2.78),(E,2.78),
          (E,37.252),(76.711,37.252),(76.711,45.261),(77.303,45.261),(77.303,N),
          (62.418,N),(62.418,66.951),(55.882,66.951),(55.882,72.882),
          outline[14],outline[15],NW,(17.245,44.739),(15.039,45.571),(12.553,39.018),(14.765,38.301)]
    slab('Threshold',base,-.11,.054,'concreteFine')
    slab('Lobby mezzanine',base,4.431,4.79,'mgSun')
    walls=[Edge(a,d)for a,d in zip(base,base[1:]+base[:1])]
    for i,e in enumerate(walls):
        L=e.L
        if i in (2,7,12,18):entrance(e,'UCL East  /  Marshgate')
        elif i in (1,3,6,8,11,13,17,19):e.cladding(.04,H2-.04,metal=True)
        elif i==14:
            e.curtain(.053,4.447,r=-.124)
            e.cladding(4.502,H2-4.502,r=.167,metal=True)
            for j in range(77):
                e.bar('Fins',.931+j*.241,.265,6.974,.047,.241,3.767,'mgBrown')
        elif i in (4,5,9,10,16,20,0):
            n=max(1,round(L/9.46))
            for j in range(n):
                seg=e.part(j*L/n,(j+1)*L/n);a=seg.L
                if i==9 and j==2:
                    seg.formed()
                    seg.text('UCL',a*.495,.036,4.476,1.538,'mgSun')
                    for k in range(2):
                        xx=a*(.236+.477*k)
                        seg.bar('Concrete bench',xx,.897,.494,a*.438,.612,.169,'mgSun')
                        for t in (-1,1):seg.bar('Stand',xx+a*.179*t,.897,.234,.147,.591,.46,'mgSun')
                    continue
                t=R.uniform(.213,.45)*a
                seg.part(0,t).formed()
                seg.part(t,a-.368).curtain(.134,8.88,r=-.215)
                seg.part(a-.368,a).formed()
                seg.bar('Fascia',(a+t-.368)/2,-.135,9.163,a-t-.368,.271,.614,'mgSawn')
                seg.bar('Sill',(a+t-.368)/2,-.135,.108,a-t-.368,.286,.196,'mgShadow')
        else:e.formed()
    for x,y in ((54.301,28.13),(54.301,47.176),(32.21,13.53),(45.684,13.53),
                (72.918,29.188),(46.912,53.218),(37.985,72.23),(48.937,72.266)):
        cyl('Atrium column',p(x,y,H2*.5),.636,H2,'concreteFine',18)
    canopy_soffit(77.28,45.264,6.051,28.931)
    canopy_soffit(62.486,0,20.891,2.75)
    canopy_soffit(55.953,0,6.511,3.023)

def band(e,z,t,segments,floors):
    lo=0
    for end,n in segments:
        if end<0:end=e.L
        f=e.part(lo,end)
        if n==0:f.cladding(z,t-z)
        else:f.screen(z,t-z,abs(n),floors,depth=1.617 if n<0 else .825,open_air=n<0)
        lo=end

def podium():
    group(G+'02 Neighbourhoods / Double height loggia')
    # The projecting box marks the east door. The set-back continues into the
    # elevation and is roofed by the fourth floor. All dimensions in site metres.
    lip=[SW,SE,outline[6],(75.504,31.677),(75.504,45.773),(E,45.773),(E,N),(62.45,N),(62.45,72.736),NW]
    slab('Second floor soffit',lip,H2,H2+.361,'mgLimestone')
    slab('East balcony',[outline[6],outline[7],outline[8],outline[9],(75.491,40.22),(75.491,31.677)],H2-.436,H2+.531,'mgSawn2')
    b('Loggia deck',81.516,35.889,H2+.558,11.645,8.34,.057,'mgShadow')
    # Corten lintel and soffit, frameless guarding to the outdoor classroom.
    for x in (86.463,85.672,84.862):
        b('Folded weathering steel',x,35.831,H2+3.818,.795,8.537,.174,'mgOxide')
        b('Liner',x,35.831,H2+3.712,.792,8.461,.068,'mgBrown')
    b('Balcony brow',87.337,35.854,H2+3.545,.217,8.583,.748,'mgRust')
    b('Balcony lip',87.337,35.854,H2+.327,.214,8.573,.687,'mgRust')
    for y in (31.688,40.073):
        b('Return',86.157,y,H2+2.063,2.46,.191,3.727,'mgOxide')
        for j in range(6):
            x=76.243+j*1.591
            b('Balustrade',x,y,H2+1.169,1.566,.037,1.119,'clearPane')
            b('Channel',x,y,H2+1.751,1.578,.046,.039,'brushedMetal')
    for j in range(6):
        b('Balustrade',87.239,32.484+j*1.371,H2+1.153,.026,1.345,1.109,'clearPane')
    for x,y in ((80.43,32.816),(81.649,38.097)):
        cyl('Balcony column',p(x,y,4.544),.427,9.11,'concreteFine',20)
    front=Edge(SE,(E,N))
    band(front.part(0,31.677),H2,H4,[(2.128,0),(29.949,18),(-1,0)],2)
    band(front.part(45.773,N),H2,H4,[(25.614,17),(-1,0)],2)
    Edge((75.504,31.677),(75.504,45.773)).curtain(H2+.236,H4-H2-.45,9,r=-.07)
    for y in (31.677,45.773):Edge((75.504,y),(E,y)).cladding(H2+.267,H4-H2-.322,metal=True)
    # The overhang has a continuous grain on the street-facing soffit.
    b('Covered recess',79.413,38.721,H4-.077,7.995,14.072,.193,'mgSawn2')
    for x in (77.585,80.881):
        for y in (33.021,36.233,39.466,42.691):
            cyl('Light',p(x,y,H4-.181),.105,.047,'opalWarm',9)
    south=Edge(SW,SE)
    west=Edge(NW,SW)
    band(south,H2,H4,[(9.6,0),(81.781,46),(-1,0)],2)
    band(west,H2,H4,[(3.981,0),(75.548,46),(-1,0)],2)
    band(Edge((E,N),(62.45,N)),H2,H4,[(1.863,0),(-1,12)],2)
    band(Edge((62.45,72.736),NW),H2,H4,[(23.564,15),(-1,0)],2)
    # North-eastern corner return; plan jog immediately above the community room.
    Edge((62.45,N),(62.45,72.736)).cladding(H2,H4-H2)
    group(G+'03 Neighbourhoods / Studio elevation')
    ring=[SW,SE,(E,N),(62.502,N),(62.502,66.844),(49.836,66.844),(49.836,72.736),NW]
    slab('Transfer plate',ring,H4-.029,H4+.367,'mgShadow')
    band(front,H4,H7,[(2.044,0),(71.42,45),(-1,0)],3)
    band(west,H4,H7,[(3.981,0),(75.548,46),(-1,0)],3)
    band(south,H4,H7,[(9.639,0),(42.801,21),(81.137,-14),(-1,0)],3)
    Edge((42.777,2.138),(81.165,2.138)).cladding(H4+.388,H7-H4-.541,metal=True)
    for x in (42.811,81.093):b('Return',x,1.183,(H4+H7)/2,.127,2.374,H7-H4,'mgOxide')
    band(Edge((E,N),(62.502,N)),H4,H7,[(6.18,0),(7.334,1),(10.791,0),(19.788,6),(-1,0)],3)
    band(Edge((49.836,72.736),NW),H4,H7,[(.641,0),(20.16,12),(-1,0)],3)
    Edge((62.502,N),(62.502,66.844)).cladding(H4,H7-H4)
    Edge((49.836,66.844),(49.836,72.736)).cladding(H4,H7-H4)
    Edge((62.502,66.844),(49.836,66.844)).curtain(H4,16.619,7,r=-.021)
    # North entrance soffit is behind the lower colonnade.
    b('Soffit over lobby',56.184,69.768,H4-.147,13.341,6.016,.302,'mgSun')
    for y in (72.711,71.324,69.853,68.373):b('Reveal bead',56.184,y,H4-.306,12.602,.036,.029,'mgShadow')
    slab('Seventh floor terrace',[SW,SE,(E,N),(62.502,N),(62.502,66.844),(49.836,66.844),(49.836,72.736),NW],
         H7-.11,H7+.056,'mgZinc')

def massing():
    group(G+'04 East tower / Laboratories')
    # Paired bars wrap a glazed roof. Their heights differ by a full plant storey.
    e=62.499
    band(Edge((e,0),SE),H7,HE,[(.943,0),(19.143,11),(-1,0)],5)
    band(Edge(SE,(E,N)),H7,HE,[(1.763,0),(72.03,45),(-1,0)],5)
    band(Edge((E,N),(e,N)),H7,HE,[(2.466,0),(19.718,10),(-1,0)],5)
    Edge((e,N),(e,0)).cladding(H7,HE-H7)
    slab('Parapet deck',[(e,0),SE,(E,N),(e,N)],HE-.96,HE-.629,'mgZinc')
    group(G+'05 West tower / Workshops')
    a,b0=21.807,49.836
    band(Edge(SW,(a,0)),H7,HW,[(5.819,0),(20.651,9),(-1,0)],4)
    Edge((a,0),(b0,72.736)).cladding(H7,HW-H7)
    band(Edge((b0,72.736),NW),H7,HW,[(.942,0),(14.924,9),(-1,0)],4)
    band(Edge(NW,SW),H7,HW,[(2.947,0),(75.823,47),(-1,0)],4)
    slab('Parapet deck',[SW,(a,0),(b0,72.736),NW],HW-.96,HW-.638,'mgZinc')
    group(G+'06 Central roof / Terrace and skylight')
    for x in range(22,63,2):
        for y in range(1,10,2):
            if x-1<a+(y+1)*.386 or x>61:continue
            b('Terrace flag',x,y,H7+.083,1.977,1.981,.069,'mgChalk')
    for z in (H7+.219,H7+1.268):b('Roof rail',42.138,.277,z,40.364,.068,.052,'mgPole')
    for i in range(26):
        x=22.781+1.555*i
        b('Structural glass',x,.277,H7+.719,1.541,.023,1.102,'clearPane')
        b('Stanchion',x-.719,.28,H7+.691,.046,.062,1.173,'mgPole')
    crossing=[(25.477,9.523),(e,9.523),(e,66.844),(47.532,66.844)]
    Edge(crossing[0],crossing[1]).curtain(H7+.131,5.382,24,r=-.12)
    Edge(crossing[1],crossing[2]).cladding(H7,5.648,metal=True)
    Edge(crossing[2],crossing[3]).curtain(H7+.207,5.214,9,r=-.12)
    slab('Atrium cap',crossing,H7+5.47,H7+5.693,'mgZinc')
    b('Ridge support',51.005,34.601,35.75,21.927,24.87,.241,'mgFlue')
    for i in range(9):
        x=40.288+i*2.406
        for s in (-1,1):
            pts=[p(x+1.193+u*s,v,z)for u,z,v in ((0,36.472,22.281),(1.191,35.921,22.281),(1.191,35.921,46.946),(0,36.472,46.946))]
            mesh('Northlight',pts,[(0,1,2,3) if s==1 else(3,2,1,0)],'glass')
            for k in range(12):
                y=22.282+2.239*k
                beam('Rooflight bar',p(x+1.193,y,36.483),p(x+1.193+1.191*s,y,35.948),.047,'mgPole',6)
        b('Ridge',x+1.193,34.614,36.495,.127,24.71,.109,'mgZinc')
    group(G+'07 Roof / Screened plant')
    for side in range(2):
        x=72.98 if side else 11.034;z=(HE if side else HW)-.616
        for y in (10.633,29.232,47.832,64.862):
            xx=x if side else x+y*.385
            b('Plant curb',xx,y,z+.256,11.014,11.673,.511,'mgPlant')
            for j in (-1,1):
                u=xx+j*2.566
                b('Exhaust box',u,y,z+.943,4.721,10.904,1.284,'mgZinc')
                for t in range(3):
                    yy=y+(t-1)*3.466
                    cyl('Duct collar',p(u,yy,z+1.675),1.438,.289,'mgWhite',20)
                    cyl('Fan',p(u,yy,z+1.828),1.225,.047,'mgPole',20)
                    for a0 in range(7):
                        a=a0*tau/7
                        b('Fan blade',u+cos(a)*.653,yy+sin(a)*.653,z+1.871,1.002,.31,.051,'mgZinc',a+.263)
                    cyl('Motor',p(u,yy,z+1.912),.283,.128,'mgPlant',10)
            for k in range(7):
                for s in (-1,1):
                    b('Louvre',xx+s*5.461,y,z+.531+k*.219,.119,11.761,.134,'mgFlue')
                    b('Louvre',xx,y+s*5.806,z+.531+k*.219,11.008,.119,.134,'mgFlue')
            for i in range(7):
                for s in (-1,1):
                    b('Fin',xx+s*5.457,y+(i-3)*1.934,z+1.185,.146,.087,1.761,'mgPlant')
def views():
    camera(40,'Marshgate | across the Waterworks River',p(144.694,56.662,4.447),p(81.595,42.791,25.104),18.5)
    camera(41,'Marshgate | two towers',p(55.813,137.244,24.747),p(55.792,72.1,25.997),20.5)
    camera(42,'Marshgate | south colonnade',p(17.624,-66.954,5.123),p(38.911,9.136,24.51),21.2)
    camera(43,'Marshgate | loggia',p(96.527,25.166,1.751),p(81.172,42.113,8.555),21)
    camera(44,'Marshgate | roofscape',p(184.047,129.746,131.764),p(45.923,36.138,17.799),31)
    camera(45,'Marshgate | weathering steel',p(26.399,91.551,1.833),p(46.414,72.676,10.117),21)
    camera(46,'Marshgate | river terrace',p(89.08,61.36,1.658),p(81.177,44.561,5.373),24)
    camera(47,'Marshgate | west elevation',p(-58.962,63.84,9.391),p(15.447,37.292,23.648),22)
    route('Marshgate | river entrance',[p(x,y,1.638)for x,y in ((89.183,58.829),(87.198,48.161),
         (86.416,41.331),(83.312,41.227),(80.323,41.216),(78.524,41.202))])

def build():
    R.seed(1826)
    plinth();podium();massing();views()

def apply_materials():
    """Optional procedural concrete aggregate, board imprint and steel for Blender."""
    import bpy
    for key in PALETTE:
        mat=bpy.data.materials.get(key)
        if not mat or not mat.use_nodes:continue
        nd=mat.node_tree.nodes;link=mat.node_tree.links.new
        bs=nd.get('Principled BSDF')
        if not bs or nd.get('Marshgate texture'):continue
        val=PALETTE[key];rgb=tuple((int(val[i:i+2],16)/255)**2.2 for i in (0,2,4))
        weather=key in ('mgOxide','mgRust','mgEarth','mgBrown')
        formed=key.startswith('mgSawn')
        precast=key in ('mgLimestone','mgFlint','mgChalk','mgSun','mgSawn','mgSawn2','mgSawn3')
        if not(weather or precast):
            bs.inputs['Roughness'].default_value=.32
            bs.inputs['Metallic'].default_value=.461
            continue
        def node(k,n,x,y):
            ob=nd.new('ShaderNode'+k);ob.name=ob.label=n;ob.location=x,y;return ob
        g=node('NewGeometry','Marshgate texture',-1096,410)
        m=node('VectorMath','Vertical casting grain',-901,390);m.operation='MULTIPLY'
        m.inputs[1].default_value=(22,22,.345) if formed else (1.45,1.45,.27) if weather else(1,1,1)
        link(g.outputs['Position'],m.inputs[0])
        q=node('TexNoise','Mineral wash',-657,451);link(m.outputs[0],q.inputs['Vector'])
        q.inputs['Scale'].default_value=2.8 if weather else 1.164
        q.inputs['Detail'].default_value=5.;q.inputs['Roughness'].default_value=.647
        grain=node('TexNoise','Pitted aggregate',-654,132);link(g.outputs['Position'],grain.inputs['Vector'])
        grain.inputs['Scale'].default_value=121.4 if not formed else 76.2
        grain.inputs['Detail'].default_value=3.6;grain.inputs['Roughness'].default_value=.714
        mix=node('MixRGB','Mottling',-394,472);mix.inputs[0].default_value=.349 if weather or formed else .721
        link(q.outputs['Fac'],mix.inputs[1]);link(grain.outputs['Fac'],mix.inputs[2])
        ramp=node('ValToRGB','Sand and chalk',-152,481)
        for e,pos,w in zip(ramp.color_ramp.elements,(.272,.692),(.33 if weather else .596,1.64 if weather else 1.236)):
            e.position=pos;e.color=tuple(w*v for v in rgb)+(1.,)
        link(mix.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump','Bush hammer',-116,112)
        bump.inputs['Strength'].default_value=.267 if weather else .424
        bump.inputs['Distance'].default_value=.00165 if weather else .0042
        link(mix.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Metallic'].default_value=.275 if weather else 0
        bs.inputs['Roughness'].default_value=.582 if weather else .817
