"""Public teaching floors of 25 Gordon Street. Coordinate system shared with
unionlife and teaching_math, with 0.081 m between the pavement and lobby datum.
"""
from maps_parts import *
import teaching_math as tm
from teaching_math import M,L,D,su,ascent,officewall,floor
from bartlett_ssees import extrude
from shapely.geometry import box,Polygon
import maps_envelope
F4=(-11.836,-4.113,5.839)
C6=-8.104
F7=(-10.494,2.536)
F8=-.318
SHAFT=su.SA
def qfloor(n):return M.at(z=L[n])
def register():
    # Public numbers 4–8 are known. Attic offsets interpolate between the sixth
    # floor and the measured ridge, with 3.10 m and 3.28 m storeys.
    L.update({8:28.487,9:31.709})
class Landing(Room):
    def __init__(self,x,y,a,z,n):
        super().__init__(x,y,a,z)
        self.i=n
    def at(self,x=0,y=0,a=0,z=0):return Landing(*self.xy(x,y),self.a+a,self.z+z,self.i)
    def wall(self,x,X,y,z,Z,m,openings=(),d=.139):
        if abs(y-9.306)<.001:
            if self.i==4:openings=[(u,1.526,2.238) for u in F4]
            if self.i==6:openings=list(openings)+[(C6,1.523,2.242)]
        super().wall(x,X,y,z,Z,m,openings,d)
    def col(self,n,x,y,z,r,h,m,k=16,R=None):
        if self.i==6 and n=='Bar':return
        if self.i>=4 and n=='Spindle':m='mpIvory'
        super().col(n,x,y,z,r,h,m,k,R)
    def rod(self,n,start,end,r,m,k=8,R=None):
        if self.i==6 and n=='Rail':return
        if self.i>=4 and n=='Top rail':m='mpHazel'
        super().rod(n,start,end,r,m,k,R)
    def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
        if self.i>=4 and n=='Contrast edge':m='mpIvory'
        if self.i>=4 and n=='Vinyl tread':m='mpFelt'
        if self.i>=4 and n=='Accent':m=('mpDuck','mpOxford','mpSlate','mpHague','mpHague')[self.i-4]
        if self.i==4 and n=='Blue wall':m='mpIvory'
        super().b(n,x,y,z,w,d,h,m,b,r)
    def txt(self,t,x,y,z,size,m='inkwhite',depth=.001):
        if self.i==6 and t=='6' and y>19:t='7'
        if self.i==4:
            u,v=M.un(self.x,self.y)
            if abs(u-.237)<.001 and abs(v-9.425)<.001:return
        super().txt(t,x,y,z,size,m,depth)
def landing(i):return Landing(M.x,M.y,M.a,L[i],i)
def prepare():
    if getattr(tm,'maps_enabled',False):return
    register();maps_envelope.prepare()
    tm.maps_enabled=True
    original=tm.shells
    def shells():
        old_floor,old_door,old_extrude,old_notice=tm.floor,tm.officewall,tm.extrude,tm.notice
        def door(q,num):
            x,y=M.un(q.x,q.y)
            if y<10.:
                if q.i==4 or q.i==6 and x>11.:return
                if q.i==6 and abs(x-C6)<2.:return
            if q.i>=4 and -9.5<x<-6.6 and y>11.:return
            old_door(q,num)
        def note(q,title,*a,**k):
            x,y=M.un(q.x,q.y)
            if q.i>=4 and x<-8.5 and y>11.:return
            old_notice(q,title,*a,**k)
        def layer(f,n,poly,z,Z,m,*a,**k):
            if n=='Inside face':return
            if f.i==6 and n=='Plaster ceiling':poly=poly.difference(SHAFT)
            old_extrude(f,n,poly,z,Z,m,*a,**k)
        tm.floor=landing;tm.officewall=door;tm.extrude=layer;tm.notice=note
        try:original()
        finally:tm.floor=old_floor;tm.officewall=old_door;tm.extrude=old_extrude;tm.notice=old_notice
    tm.shells=shells
    import maps_math5
    maps_math5.prepare()
def upper_stairs():
    g.group(D+'11 Extension to the seventh and eighth floors')
    old=tm.floor;tm.floor=landing
    try:tm.stairs(6);tm.stairs(7)
    finally:tm.floor=old
    for i in(7,8):
        a=floor(i)
        rise=L[i+1]-L[i]
        offset=.116 if i==7 else .809
        shape=su.PLAN.buffer(-offset,join_style='mitre')
        A=shape.difference(SHAFT)
        extrude(a,'Floor plate',A,-.211,-.023,'concreteFine')
        extrude(a,'Carpet',A,-.023,-.0,'mpFelt' if i==7 else 'carpetGrey')
        if i==7:
            extrude(a,'Plaster',su.PLAN.buffer(-.926,join_style='mitre').difference(SHAFT),rise-.244,rise-.201,'mpWhite')
        else:
            extrude(a,'Plaster',su.PLAN.buffer(-1.62,join_style='mitre'),2.698,2.801,'mpWhite')
        h=2.856 if i==7 else 2.729
        y=14.102 if i==7 else 14.008
        for x in(.911,5.487):
            a.slab('Stair cheek',x-.129,x+.129,y,19.567,-.101,rise-.105,'mpIvory')
        a.b('Return',3.205,19.509,rise/2,4.813,.292,rise,'mpIvory')
        a.b('Colour panel',3.187,19.328,1.441,3.814,.081,2.921,'mpHague')
        a.txt('8',3.191,19.276,2.381,.841)
        if i==8:
            a.b('Top guard',2.16,14.299,.992,2.146,.072,.064,'mpHazel')
            for j in range(16):a.col('Spindle',1.131+.137*j,14.308,.476,.02,.978,METAL,7)
            a.b('Stair soffit',3.195,16.829,2.693,4.462,5.011,.149,'mpWhite')
            a.light('Maths | upper stair',3.908,16.86,2.473,137.,2.549,2.619)
            cove(a,3.673,16.587,2.523,1.781,.177)
        for side in(-1,1):
            x=.689 if side<0 else 5.711
            a.slab('Landing side',x-.089,x+.089,11.31,14.533,-.01,h,'mpIvory')
        a.slab('Corridor wall',-12.82,.742,11.184,11.371,-.037,h,'mpIvory')
        a.slab('Corridor wall',5.607,12.187,11.204,11.381,-.038,h,'mpIvory')
        a.dado(-11.514,.627,11.179)
        a.dado(5.691,11.117,11.195)
        for x in(-12.014,11.553):a.b('End of gallery',x,9.988,h*.5,.181,2.493,h,'mpIvory')
        a.wall(-12.441,11.811,8.891,0,h+.013,'mpIvory',[(x,1.523,2.241)for x in(F7 if i==7 else(F8,))],.174)
        a.b('Landing colour',.788,12.622,1.352,.059,1.619,2.677,'mpSlate' if i==7 else 'mpHague')
        p=a.at(.832,12.647,T)
        p.txt(str(i),0,-.023,1.938,.753)
        p.txt('MATHEMATICS',0,-.021,1.338,.147)
        p.txt('25   GORDON  STREET',0,-.021,1.075,.082)
        for x in (-9.731,-6.197,-2.561,.719,4.311,7.817,10.337):
            cove(a,x,10.039,h-.106,1.278,.143)
            a.light('Maths | gallery '+str(i),x,10.042,h-.259,56.1,2.769,1.474)
        a.light('Maths | top landing',3.223,12.538,h-.257,125,3.821,2.618)
        cove(a,3.183,12.459,h-.107,2.513,.266)
        for j,x in enumerate((-10.88,-3.698,6.877,10.114)):officewall(a.at(x,11.174),i*100+1+j*3)
        if i==7:
            notice(a.at(-5.829,8.993,pi),'GEOMETRY AND TOPOLOGY',2.647,32,'mpHague')
            notice(a.at(8.111,8.991,pi),'FLUID MECHANICS',2.356,64,'mpOxford')
            notice(a.at(8.416,11.179),'SEMINARS',1.599,92,'mpSlate')
        if i==8:
            for j,x in enumerate((-10.811,-7.784,-5.417,4.292,6.714,10.037)):
                officewall(a.at(x,8.993,pi),802+j)
            notice(a.at(-2.491,8.998,pi),'WORKING PAPERS',1.91,23,'mpSlate')
        # The walk rises via the original staircase. Upper thresholds are level.
        M.walk('Mathematics | floor '+str(i-1)+' to floor '+str(i),[(4.245,13.814,L[i-1])]+ascent(i-1)+[(4.17,12.407,L[i]),(3.504,10.69,L[i]),(2.364,10.084,L[i])])
def build():
    maps_envelope.build();upper_stairs()
    import importlib
    for n in ROOMS:importlib.import_module(n).build()
    # Lighting balance across the three rooms retained from teaching_math.
    for i,row in enumerate(cap.AREAS):
        if row[0] in ('Maths 502 | light','Maths | reading','Maths | office'):
            cap.AREAS[i]=(*row[:2],row[2]*.743,*row[3:])
ROOMS=('maps_life','maps_graphics','maps_tutorial','maps_math5','maps_staff','maps_loft','maps_street','maps_academic')
