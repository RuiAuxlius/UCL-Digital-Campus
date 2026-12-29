"""Marshgate. Preserve the 001 precast elevations, replace the filled plates by
the real atrium and two full-height escalator runs. Local grid from Stanton
Williams' 1:600 published level drawings over the OSM footprint.
"""
from east_parts import *
import marshgate as old
F=Room(old.X,old.Y,old.A)
W,N,E=old.W,old.N,old.E
K=(.066,4.79,9.846,13.879,18.126,22.044,26.086,30.128,35.42)
Z='41 Marshgate / '
WEST=.38545
DEG=atan2(1,WEST)
def west(y):return y*WEST
BASE=[old.SW,(56.014,0),(56.014,3.081),(62.468,3.081),(62.468,2.78),(E,2.78),
    (E,37.252),(76.711,37.252),(76.711,45.261),(77.303,45.261),(77.303,N),
    (62.418,N),(62.418,66.951),(55.882,66.951),(55.882,72.882),
    old.outline[14],old.outline[15],old.NW,(west(37.94),37.94),(16.511,37.21),(13.697,29.91),(west(30.63),30.63)]
L2=[old.SW,old.SE,old.outline[6],(75.504,31.677),(75.504,45.773),(E,45.773),(E,N),(62.45,N),(62.45,72.736),old.NW]
L4=[old.SW,old.SE,(E,N),(62.502,N),(62.502,66.844),(49.836,66.844),(49.836,72.736),old.NW]
# Vertical circulation follows the west wing's skew grid. Coordinates at each end
# of the paired escalators are measured along the bisector, in campus grid metres.
S0=(51.852,49.617);D0=(45.335,32.711)
S2=(36.388,31.438);D2=(42.041,46.105)
NS=.0
class Run:
    def __init__(self,start,end,i,j):
        self.start=start;self.end=end;self.i=i;self.j=j
        dx=end[0]-start[0];dy=end[1]-start[1]
        self.a=atan2(-dx,dy);self.len=hypot(dx,dy);self.rise=K[j]-K[i]
        self.q=F.at(*start,self.a,K[i]);self.r=Room(*start,self.a,K[i])
    def pt(self,x,t,z=None):
        if z is None:z=K[self.i]+self.rise*min(1.,max(.0,t/self.len))
        return self.r.p(x,t,z-self.r.z)
    def hole(self,off=0,end=0,w=1.914):
        return Polygon([self.r.xy(x,y)for x,y in ((-w,off),(w,off),(w,self.len+end),(-w,self.len+end))])
    def walk(self,lane=.722):
        return [self.pt(lane,t) for t in (-1.131,-.168,.0,self.len,self.len+.172,self.len+1.256)]
LOWER=Run(S0,D0,0,2);UPPER=Run(S2,D2,2,4)
# Atrium stair from the public lower court into the ground-floor gallery ring.
STAIR_X=47.938;STAIR_Y=32.057;STAIR_L=10.366
# Library rises on its own west grid within the larger field of columns.
LIB=Room(26.899,29.322,DEG-T,K[2])
LIBSTAIR=LIB.at(-7.842,7.386)
LSTAIR=Polygon([LIBSTAIR.xy(x,y)for x,y in ((-.963,1.186),(.963,1.186),(.963,8.352),(-.963,8.352))])
# Level 3 enclosed library wall, east face x=35.50 + (y-30)*WEST.
def prepare():
    # Replace in memory only. Campus scripts are also useful for the original 001 export.
    old.plinth=street
    old.mesh=g.mesh  # legacy Northlight calls mesh directly rather than via geo
    bar=old.Edge.bar
    def transparent(self,name,x,r,z,w,d,h,m='mgLimestone',bev=0):
        u,v=self.pt(x,r)
        if name=='Recessed unit'and z<17.74:
            if v<1.7 and u>21 or u-west(v)<1.7 or (u>81.95 and 31.7<v<59):m=GL
        if name=='Recessed unit'and 17.74<z<29.96 and ((u-west(v)<1.81 and 25<v<48)or (u>81.6 and 25<v<52) or v<1.75 and u>21):m=GL
        if name=='Glazed unit' and z>30. and v<10.1:m=GL
        if m==GL and name in ('Recessed unit','Glazed unit'):m='uAtriumPane'
        return bar(self,name,x,r,z,w,d,h,m,bev)
    old.Edge.bar=transparent
    curtain=old.Edge.curtain
    def revised(self,z,h,*a,**kw):
        if abs(self.o[0]-75.504)<.005 and abs(self.o[1]-31.677)<.005:
            return
        if abs(self.o[0]-62.502)<.004 and abs(self.o[1]-66.844)<.004:
            return curtain(self,K[5]-.136,z+h-K[5]+.136,*a,**kw)
        return curtain(self,z,h,*a,**kw)
    old.Edge.curtain=revised
def omit(group,name,mat,centre,size):
    if not group.startswith('40 Marshgate'):return False
    return name in ('Lobby mezzanine','Second floor soffit','Transfer plate','Seventh floor terrace',
                    'Atrium cap','Ridge support','Northlight','Rooflight bar','Ridge')
def threshold(q,w,which):
    # Double sliding sets, deep bronze jambs, an open pedestrian centre.
    h=4.427
    for i,z in enumerate((.26,2.768)):
        p=q.at(0,z)
        shopfront(p,w-.071,h,[(0,2.671,2.854)],B,1.231,.078,.103)
        door(p,2.671,2.854,True,True,'mgPole')
        p.b('Header',0,-.112,3.192,w-.026,.215,.35,'mgSeal')
        p.b('Light',0,-.136,3.033,w-.238,.239,.061,'uLED')
        for s in(-1,1):
            p.b('Reveal',s*(w/2-.114),0,h/2,.229,.37,h,'mgOxide')
    for s in(-1,1):
        p=q.at(s*(w/2-.094),1.565,-s*T)
        shopfront(p,2.646,h,(),B,1.325)
        q.b('Mat recess',s*1.618,1.47,.014,.072,3.064,.025,J)
        p=q.at(s*2.224,-.481)
        p.b('Bollard',0,0,.477,.181,.17,.963,'mgPole',.012)
        p.b('Strip',0,0,.827,.186,.176,.062,'uLED')
    q.b('Mat',0,1.457,.019,3.192,3.344,.039,'uSmoke')
    for j in range(41):q.b('Reed',0,.04+.069*j,.041,3.178,.035,.008,'uSteel')
    q.b('Canopy',0,1.414,h-.061,w,.0+3.043,.192,'mgBrown')
    if which==2:
        q.b('Letter rail',0,-.037,3.672,5.912,.291,.576,'mgRust')
        q.txt('UCL East   Marshgate',0,-.193,3.677,.317,P)
    else:
        for side in(-1,1):
            f=q.at(side*(w*.5-.627),.057)
            f.b('Sign',0,0,1.69,.758,.104,1.154,'mgSeal')
            f.txt('UCL',.101,-.058,2.113,.157)
            f.txt('Marshgate',-.016,-.058,1.891,.087)
            for j in range(6):f.b('Directory',-.039,-.063,1.662-j*.073,.499-.122*(j%2),.017,.014,P)
    for j in range(3):q.b('Recessed strip',0,.511+j*.868,4.223,w-.676,.064,.038,'uOpal')
    q.light('Marshgate | approach',0,-.575,4.328,181.,3.861,1.661,(0,0,.771))
    q.light('Marshgate | entrance',0,1.581,4.011,82.,3.866,1.633)
    if which==7:
        shopfront(q.at(0,.244,z=h),w,4.514,(),B,1.367,.181,.112,False)
        q.b('Head',0,.174,9.119,w,.623,.541,'mgRust')
    else:
        shopfront(q.at(0,.213,z=h),w,4.424,(),B,1.347,.173,.174,False)
        q.b('Head',0,.173,9.059,w,.627,.682,'mgOxide')
def street():
    g.group('40 Marshgate / 01 Street level / Street and thresholds')
    old.slab('Threshold',BASE,-.104,.041,'concreteFine')
    old.slab('Floor finish',BASE,.038,K[0],'uFloor')
    for i,(a,d) in enumerate(zip(BASE,BASE[1:]+BASE[:1])):
        e=old.Edge(a,d);L=e.L
        if i in (2,7,19):
            q,w=edge(F.at(z=K[0]),a,d)
            threshold(q,w,i)
        elif i in (1,3,6,8,11,13,18,20):e.cladding(.043,old.H2-.043,metal=True)
        elif i==12:
            e.curtain(.041,8.945,transparent=True,r=-.264)
            e.bar('Cap',.5*L,-.129,9.226,L,.388,.51,'mgRust')
        elif i==14:
            e.curtain(.053,4.447,transparent=True,r=-.124)
            e.cladding(4.502,old.H2-4.502,r=.167,metal=True)
            for j in range(77):e.bar('Fins',.931+j*.241,.265,6.974,.047,.241,3.767,'mgBrown')
        elif i in (0,4,5,9,10,16,17,21):
            n=max(1,round(L/9.46))
            for j in range(n):
                seg=e.part(j*L/n,(j+1)*L/n);a=seg.L
                if i==9 and j==2:
                    seg.formed();seg.text('UCL',a*.495,.036,4.476,1.538,'mgSun')
                    for k in range(2):
                        xx=a*(.236+.477*k)
                        seg.bar('Concrete bench',xx,.897,.494,a*.438,.612,.169,'mgSun')
                        for t in (-1,1):seg.bar('Stand',xx+a*.179*t,.897,.234,.147,.591,.46,'mgSun')
                    continue
                t=old.R.uniform(.213,.45)*a
                seg.part(0,t).formed()
                seg.part(t,a-.368).curtain(.134,8.88,r=-.215,transparent=i in(5,9,10,17,21,0))
                seg.part(a-.368,a).formed()
                seg.bar('Fascia',(a+t-.368)/2,-.135,9.163,a-t-.368,.271,.614,'mgSawn')
                seg.bar('Sill',(a+t-.368)/2,-.135,.108,a-t-.368,.286,.196,'mgShadow')
        else:e.formed()
    old.canopy_soffit(77.28,45.264,6.051,28.931)
    old.canopy_soffit(62.486,0,20.891,2.75)
    old.canopy_soffit(55.953,0,6.511,3.023)
def floor(i):return F.at(z=K[i])
def pour(i,outline,holes):
    f=floor(i)
    slab(f,outline,holes,-.371,-.037,C,'Structural floor')
    slab(f,outline,holes,-.038,.0,'uFloor','Floor finish')
def plates():
    # At levels 1 and 3 the bridge turns along the edge of a double-height room.
    g.group(Z+'01 Public atrium / Mezzanine')
    cut=[(37.387,30.857),(61.977,30.857),(61.977,54.087),(46.028,54.087)]
    pour(1,BASE,[cut,rect(62.531,23.775,82.496,36.877),rect(31.114,2.179,54.214,12.872)])
    g.group(Z+'02 Public atrium / Library and refectory')
    cut2=[(46.868,31.969),(47.414,30.225),(61.941,30.225),(61.941,45.492),(51.972,45.492)]
    pour(2,L2,[cut2,LOWER.hole(2.656,-.039)])
    g.group(Z+'03 Double height gallery / Media and teaching')
    cut3=[(34.598,30.539),(75.573,30.539),(75.573,46.129),(40.613,46.129)]
    well=Polygon([LIB.xy(x,y) for x,y in ((-14.334,.819),(-8.742,.819),(-8.742,19.911),(-14.334,19.911))])
    pour(3,L2,[cut3,LSTAIR,well,UPPER.hole(1.557,-.013),rect(35.702,.464,62.201,10.348)])
    g.group(Z+'04 Project Space / Bridges')
    cut4=[(37.649,30.268),(58.964,30.268),(58.964,45.842),(43.668,45.842)]
    # Project Space stair, ascending east from Level 3 into the north gallery.
    pour(4,L4,[cut4,UPPER.hole(1.377,-.035),rect(45.335,49.474,52.387,51.989)])
    # Slab of the fourth-floor north terrace is on top of the entrance soffit.
    F.slab('North terrace',49.873,62.481,66.836,72.732,17.722,K[4],C)
    for i in(5,6):
        g.group(Z+('%02d High atrium / Bridge'%i))
        cut5=[(36.93,24.512),(62.149,24.512),(62.149,46.482),(45.387,46.482)]
        pour(i,L4,[cut5]+([rect(38.882,53.937,59.671,65.991)] if i==5 else []))
    g.group(Z+'07 Terrace / South bridge')
    pour(7,L4,[[(33.73,24.608),(61.83,24.608),(61.83,46.397),(42.129,46.397)]])
    # Ground-grid columns, grouped into the pair of tall slender piers in the void
    # and the narrower pillars on the public edge of the teaching blocks.
    g.group(Z+'01 Public atrium / Structural grid')
    for x,y in ((54.29,28.617),(54.29,47.064),(45.16,13.71),(36.07,13.71),(72.92,28.677),(45.211,4.567),
                (63.21,28.609),(36.074,4.534),(26.958,4.538),(27.02,13.719),(54.29,55.987),(37.965,72.251),(48.311,72.265)):
        q=F.at(x,y);q.col('Column',0,0,4.718,.478 if x<50 else .542,9.577,C,28)
        q.col('Base',0,0,.117,.497 if x<50 else .56,.143,'uSawn',28)
    for x,y in ((54.288,27.981),(54.288,47.128),(64.027,37.741),(72.901,37.813),(45.208,13.724),
                (36.132,13.673),(54.334,13.763),(45.209,55.987),(54.307,55.987),(54.226,64.718),(36.124,4.739),
                (26.664,13.849),(26.712,4.582),(45.398,4.692),(54.222,4.717)):
        q=floor(2).at(x,y);q.col('Column',0,0,4.059,.429,8.214,C,24)
    for x,y in ((63.627,28.639),(63.675,47.171),(54.239,27.611),(54.311,47.228),(45.006,55.733),(54.321,55.914)):
        F.col('Column',x,y,26.438,.386,17.814,C,24)
def skylight():
    g.group(Z+'08 Rooflight / Diffusers and framing')
    # Five deep, transverse strips. The glazing of each bay is in the real
    # opening in the roof deck. The external trapezoids follow the raking wall.
    roof=[(25.477,9.523),(62.499,9.523),(62.499,66.844),(47.532,66.844)]
    opening=[(32.008,22.262),(62.023,22.262),(62.023,46.957),(41.519,46.957)]
    slab(F,roof,[opening],35.501,35.733,'mgZinc','Roof slab')
    slab(F,roof,[opening],35.339,35.509,C,'Soffit')
    y0=22.282; pitch=4.931
    for i in range(5):
        y=y0+i*pitch;lo=32.049+1.899*i
        for s in(-1,1):
            y1=y+pitch*.5;y2=y1+s*pitch*.5
            pts=[(lo+.949,y1,36.557),(62.054,y1,36.557),(62.054,y2,35.879),(lo+.949*(1+s),y2,35.879)]
            g.mesh('Diffusing rooflight',[F.p(*p)for p in pts],[(0,1,2,3)if s==1 else(3,2,1,0)],'uVeil')
            for k in range(13):
                x=41.853+k*1.628
                F.rod('Glazing bar',(x,y1,36.579),(x,y2,35.921),.032,B,6)
        x=lo+.949
        F.b('Ridge',(x+62.04)/2,y+pitch*.5,36.594,62.044-x,.142,.102,'mgZinc')
        F.b('Downstand',(lo+62.04)/2,y,34.982,62.051-lo,.612,1.987,C)
        F.b('Tee flange',(lo+62.04)/2,y,33.981,62.051-lo,.619,.112,'uSawn')
        for j in range(max(1,round((62-lo)/1.711))):
            u=61.284-1.71*j
            F.b('Fine mullion',u,y+.314,35.019,.031,.054,1.963,'uJoint')
        F.light('Marshgate | overhead daylight',(lo+62.061)/2,y+pitch*.5,34.817,858.,62.071-lo,3.972,c=(.861,.92,1.))
    F.b('Edge beam',51.781,46.907,34.923,20.787,.691,1.986,C)
    for x1,y1,x2,y2 in ((32.061,22.262,41.522,46.931),(62.059,46.931,62.059,22.271)):
        p,w=edge(F,(x1,y1),(x2,y2));p.b('Edge beam',0,0,35.127,w,.41,1.673,C)
def build():
    import mg_atrium,mg_public,mg_library,mg_studios,mg_art,mg_extended
    plates();skylight()
    for mod in(mg_atrium,mg_public,mg_library,mg_studios,mg_art,mg_extended):mod.build()
from mg_art import PALETTE,apply_materials
