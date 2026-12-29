"""The west ranges between Gower Street and the Main Quad.
Portal centres follow the old bay pitch mathematically. All openings are made at construction.
"""
from teaching_parts import *
from campus_api import excavate
from bartlett_ssees import extrude
from shapely.geometry import box
G=.634;Z=(G,5.344,9.716,13.037)
class West:
    def __init__(self,north):
        self.north=north;self.street_lights=()
        s=self.s=-1 if north else 1
        self.group='05 Gower / '+('North-West Wing' if north else 'Chadwick Building')
        self.title='Geography' if north else 'Civil, Environmental and Geomatic Engineering'
        self.name='North-West Wing' if north else 'Chadwick Building'
        wi,xi,xe,gy,sy,front=(11.70,19.35,80.63,-48.77,-65.37,50.84) if north else (10.79,18.39,76.06,-48.20,-65.26,51.88)
        self.pt=s*(wi+.585);self.gx=s*(xe-2.5*(xe-xi)/round((xe-xi)/3.3))
        self.cx=s*(xi+.15*(front-xi))
        self.gy=gy;self.sy=sy
        self.street=Room(self.gx,sy)
        self.quad=Room(self.cx,gy,pi)
        self.pav=Room(self.pt,-56.749,-s*T)
        self.x,self.X=sorted((s*(xi+.547),s*(xe-.556)))
        self.y=sy+.588;self.Y=gy-.68
    def ready(self):
        q=self.group
        excavate(q,(self.x,self.y,.527,self.X,self.Y,13.002))
        for x in self.street_lights:
            excavate(q,(x-.704,self.sy+.205,1.444,x+.704,self.sy+.788,3.861))
        for x,y,h in ((self.gx,self.sy,1),(self.cx,self.gy,-1)):
            a,b=sorted((y+h*.203,y+h*.878))
            excavate(q,(x-.859,a,.624,x+.859,b,3.24))
        # Link from the arched northern or southern pavilion into the entrance hall.
        a,b=sorted((self.pt+self.s*.191,self.x+.331 if not self.north else self.X-.331))
        excavate(q,(a,-58.325,.123,b,-55.145,3.612))
        # The portal already has stone jambs and a glazed transom.
        c,d=sorted((self.pt-self.s*.151,self.pt+self.s*.794))
        excavate(q,(c,-57.722,.137,d,-55.775,3.214))
    def remove(self,group,name,mat,center,size):
        if self.group!=group:return False
        x,y,z=center
        if abs(y-self.sy)<.376:
            if self.street_lights and name=='Fanlight' and abs(x-self.gx)<.05 and mat=='darkglass':return True
            if 1.41<z<3.92 and name in ('Back reveal','Glass','Interior blind','Blind weight') and any(abs(x-X)<.017 for X in self.street_lights):return True
        if not (.093<z<3.541):return False
        if not((abs(x-self.gx)<.871 and abs(y-self.sy)<.257)or (abs(x-self.cx)<.871 and abs(y-self.gy)<.257)or(abs(x-self.pt)<.339 and abs(y+56.749)<1.004)):return False
        return name in ('Entry reveal','Double door','Panel bolection','Fielded panel','Pull plate')or mat=='brass'
    def shell(self,group,hole,section):
        g.group(group+'01 Entrances')
        for f in (self.street,self.quad):
            f.slab('Threshold',-.867,.867,-.087,.749,.402,G,'nStone')
            for s in(-1,1):
                f.b('Lining',s*.853,.394,G+1.265,.022,.438,2.531,A)
                q=f.at(s*.787,.229,-s*1.546,z=G)
                q.b('Door',-s*.387,0,1.294,.767,.091,2.558,'teak',.004)
                for z in(.39,1.346,2.199):
                    for t in(-1,1):
                        q.b('Panel',-s*.387,t*.048,z,.561,.037,.598,'wood',.004)
                        frame(q,-s*.387,t*.069,z,.633,.021,.694,.032,'teak',.003)
                q.b('Push plate',-s*.683,-.061,1.007,.108,.037,.264,'brass',.007)
                q.rod('Pull',(-s*.68,-.153,.942),(-s*.68,-.153,1.134),.022,'brass')
            f.b('Plaque',1.621,-.115,2.174,1.081,.079,.399,'tInk',.006)
            f.txt(self.name,1.621,-.162,2.239,.092)
            f.txt('UCL',1.997,-.162,2.097,.087)
        f=self.pav
        # Level front apron, low threshold and three short internal steps.
        depth=abs(self.pt-(self.X if self.north else self.x))
        f.slab('Threshold',-1.022,1.022,-.315,.778,-.023,.153,'nStone')
        f.slab('Entry',-1.611,1.612,.281,2.787,.088,.152,'nThreshold')
        f.slab('Return',-1.611,1.612,3.688,depth+.32,.091,G,'nThreshold')
        for j in range(3):
            y=2.773+.311*j
            h=.154+(G-.154)*(j+1)/3
            f.slab('Step',-1.613,1.603,y,y+.327,.079,h,'nCast')
            f.b('Contrast',0,y+.027,h+.003,3.209,.053,.012,'tWire')
        f.slab('Ceiling',-1.575,1.572,.276,depth+.033,3.509,3.613,A)
        for s in(-1,1):
            f.b('Lining',1.535*s,(depth+.234)/2,1.868,.078,depth-.236,3.458,W)
            f.path('Brass rail',[(1.374*s,2.239,1.056),(1.374*s,2.772,1.056),(1.374*s,3.717,1.531),(1.374*s,4.21,1.531)],.033,'brass')
            f.b('Glazed sidelight',s*.892,.064,1.542,.129,.042,2.771,'clearPane')
            q=f.at(s*.863,.152,-s*1.549,z=.153)
            screen(q,-s*.433,0,1.373,.824,2.736,1,2,'nBone','clearPane',.059)
            q.rod('Pull',(-s*.735,-.117,.742),(-s*.735,-.117,1.423),.019,J)
        f.b('Entrance tablet',0,.129,3.16,1.847,.115,.271,I,.003)
        f.txt(self.name,0,.058,3.154,.138)
        notice(f.at(1.483,depth*.693,-T),'UCL   /   Events',1.711,self.s*27,'tTeal')
        for y in (1.871,depth-.968):strip(f,0,y,3.505,.266,1.396)
        f.light('UCL | pavilion',0,depth*.617,3.402,193.,2.721,4.49)
        for k in range(3):
            f=Room(z=Z[k]);z=Z[k+1]-Z[k]
            g.group(group+'02 Floor '+str(k))
            plane=box(self.x-.059,self.y-.056,self.X+.064,self.Y+.055)
            if k!=0:plane=plane.difference(hole)
            extrude(f,'Slab',plane,-.207,-.016,'concreteFine')
            extrude(f,'Floor',plane,-.036,.0,'terrazzo'if k<2 else'carpetGrey')
            plane=box(self.x-.059,self.y-.056,self.X+.064,self.Y+.055)
            if k!=2:plane=plane.difference(hole)
            extrude(f,'Ceiling',plane,z-.262,z-.223,'plasterWhite')
            for x in(self.x,self.X):
                openings=[]
                if (x==self.x and self.s>0 or x==self.X and self.s<0) and not k:
                    openings=[(-56.749,3.167,2.847)]
                f.at(x,0,T).wall(self.y,self.Y,0,0,z,W,openings)
            for y,x in ((self.y,self.gx),(self.Y,self.cx)):
                windows=list(self.street_lights)if not k and y==self.y else []
                holes=[(X,1.409,3.225) for X in windows]
                f.wall(self.x,self.X,y,0,z,W,[(x,1.708,2.584)]+holes if k==0 else [])
                for j,u in enumerate(windows):
                    r=Room(u,self.sy)
                    r.b('Lower panel',0,.596,1.017,1.406,.155,.851,W)
                    r.b('Through glazing',0,.185,2.652,1.401,.012,2.413,'clearPane')
                    frame(r,0,.427,2.652,1.478,.471,2.513,.063,'nBone',.004)
                    frame(r,0,.688,2.652,1.572,.073,2.595,.083,'nWash',.004)
                    r.b('Sill',0,.702,1.401,1.613,.442,.052,'nWash',.007)
                    r.b('Sash pull',0,.211,2.645,.159,.054,.035,J,.005)
                    r.b('Track',0,.563,3.829,1.348,.082,.051,'nCast')
                    for i in range((2,8,5,2)[j%4]):
                        r.b('Blind slat',0,.539,3.759-i*.054,1.347,.066,.046,'tMist')
                    for x0 in(-.607,.607):r.col('Cord',x0,.524,3.548,.003,.529,'nBone',5)
            section(f,k,z)
    def front_path(self):
        return [self.street.p(0,y,z)for y,z in ((-3.539,.014),(-2.284,.014),(-1.531,.014),(-1.223,.119),(-.287,G),(.629,G),(1.184,G))]
    def quad_path(self):
        return [self.quad.p(0,y,z)for y,z in ((-5.397,.016),(-3.137,.016),(-2.762,.119),(-1.729,G),(-.136,G),(.827,G),(1.496,G))]
    def arc_path(self):
        return [self.pav.p(0,y,z)for y,z in ((-2.782,.019),(-.433,.019),(-.109,.153),(2.609,.153),(2.896,.322),(3.564,G),(7.987,G))]
def staircase(f,h,width=1.622,n=14,run=3.846,landing=1.593,wall='tDeep',wood=False):
    """A two-flight stair. The base and top are at y=0, on either side of a handrail."""
    d=run/n;r=h/(2*n);mat='oakMid' if wood else 'nStone'
    f.slab('Landing',-width,width,run-.015,run+landing,h*.5-.189,h*.5,mat)
    for lane in range(2):
        x=(lane-.5)*width
        for j in range(n):
            y=(j+.5 if not lane else n-j-.5)*d
            z=(lane*n+j+1)*r
            f.b('Tread',x,y,z-.131,width-.033,d+.013,.262,mat)
            f.b('Contrast',x,y+(-1 if not lane else 1)*(d*.5-.026),z+.005,width-.039,.058,.012,'nIron')
            for s in(-1,1):
                fx=x+(width/2-.085)*s
                f.col('Spindle',fx,y,z+.459,.017,.918,'tWire',6)
                f.col('Shoulder',fx,y,z+.854,.028,.069,'tGilt',7)
        for s in(-1,1):
            fx=x+(width/2-.085)*s
            f.rod('Handrail',(fx,0,.957+h*lane),(fx,run,.957+h*.5),.041,'teak'if wood else 'tWire',9)
            for v in(0,run):
                z=h*.5 if v else h*lane
                f.col('Newel',fx,v,z+.471,.049,.994,'tWire',9)
                f.ball('Knob',fx,v,z+.958,.068,'tGilt',9,5)
    f.b('Floor indicator',0,run+landing-.053,h*.5+1.414,2.681,.077,2.604,wall)
    strip(f,0,run+.328,h+.813,.257,1.362)
    f.light('UCL | stair',0,run+.49,h+.739,168.,2.853,2.09)
def flight(f,h,width=1.622,n=14,run=3.846,landing=1.593):
    x=.5*width;r=h/(2*n);y=run+.5*landing
    return [f.p(*a)for a in ((-x,-.428,0),(-x,.146,r),(-x,run-.156,.5*h),(-x,y-.188,.5*h),(-x+.241,y,.5*h),(x-.217,y,.5*h),(x,y-.187,.5*h),(x,run-.081,.5*h+r),(x,.147,h),(x,-.43,h))]
def basic_corridor(f,x,X,y,Y,h):
    width=Y-y;d=X-x;n=round(d/3.213)
    for j in range(n):
        u=x+d*(j+.5)/n
        strip(f,u,(y+Y)/2,h-.261,.448,width-.689)
        if not j%2:f.light('UCL | corridor',u+d*.333/n,(y+Y)/2,h-.444,112.,5.411,width-.218)
    for k in (y+.189,Y-.189):f.b('Inset border',(x+X)*.5,k,.002,d,.051,.004,'nSand')
def closed(f,number,m='oakMid'):
    f.b('Door',0,-.057,1.132,1.086,.049,2.266,m)
    frame(f,0,-.084,1.151,1.161,.12,2.329,.082,'nWash',.004,bottom=False)
    f.b('Plate',.174,-.101,1.573,.454,.035,.184,I,.003)
    f.txt(str(number),.173,-.124,1.571,.082)
    f.b('Lever',.331,-.135,.993,.226,.054,.041,J,.006)
    f.b('Light',-.243,-.101,1.559,.259,.022,.696,'glass')

def entrances_without_streets(positions):
    """Use the compact five-riser stair even when this module runs without the London street layer."""
    import wings,lodges
    olddoor=wings.door;oldrail=lodges.fence
    def entry(f,u,width=1.72,base=.71,top=4.05,text=None,stairs=True):
        p=f.offset(u)
        if not stairs or all(max(abs(p.x-a),abs(p.y-b))>.022 for a,b in positions):
            return olddoor(f,u,width,base,top,text,stairs)
        olddoor(f,u,width,base,top,text,False)
        for j in range(5):
            d=.339+j*.279
            p.l(0,d/2,-.05,base*(5-j)/5,width+.51,d,'step','Entrance stair')
            p.b(0,d-.009,base*(5-j)/5-.02,width+.556,.059,.047,'pale','Rounded nosing',.006)
    def opening(a,b,*args,**kw):
        if abs(a[0]-b[0])>53 and -68<a[1]<-65 and -68<b[1]<-65:
            for x,y in positions:
                u=(x-a[0])/(b[0]-a[0]);v=1.242/abs(b[0]-a[0])
                if v<u<1-v:
                    def p(t):return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
                    oldrail(a,p(u-v),*args,**kw)
                    return oldrail(p(u+v),b,*args,**kw)
        return oldrail(a,b,*args,**kw)
    wings.door=entry;lodges.fence=opening
