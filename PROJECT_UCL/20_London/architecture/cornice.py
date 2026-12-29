"""Courtyard face and roof of the two Wilkins ranges. Load after fenestration.
All dimensions are in metres. See ../research/cornice.md for the evidence.
Only the 03 Wilkins screen walls participate. The end passages and the back
elevations retain their existing cuts, stair geometry and random sequence.
"""
import geo as g
import campus_api as api
import wings as w
from math import pi,sin,cos,sqrt,tau,dist,hypot
from random import Random
from wings import Face

PALETTE=dict(
    wcPortland='CDC6B8',wcLight='D5D0C3',wcShell='C6BEAF',wcRepair='BFB4A1',wcAsh='BCAF9B',
    wcRecess='988C77',wcCove='A59B8F',wcBed='8D8578',wcDrip='928977',wcCast='C9BDA9',
    wcLeaf='D6CAB4',wcCarve='AF9F87',wcShale='625B52',wcBrow='ACA283',
    wcPutty='E2DED3',wcPaint='EFEBDF',wcWood='5B3E2E',wcPolish='392820',wcWorn='705844',
    wcIron='303232',wcFrame='1B2225',wcGold='967149',wcSteel='797772',wcZinc='696960',
    wcGlass='1A272B',wcGlass2='283637',wcSheet='2C3842',wcShade='5F605A',wcWarm='332923',
    wcOpen='151817',wcShadow='212426',wcBacking='242925',wcSlate='333634',
    wcLinen='97958A',wcBone='BEB9A9',wcBoard='342454',wcType='51CAD5',wcBlue='413765',
    wcMint='93BBA8',wcTab='ADD0BB',wcMalachite='74A49A',wcOxide='557C72',
    wcRoof='91B4A2',wcCopper='9FBDA7',wcRoofLight='ABB793',wcSeam='719386',wcApron='CECBC1',
    wcSage='A7B79A',wcOldSheet='A4B79D',wcWashedSheet='AEBB9E',
    wcRoofLead='79796F',wcHatch='726252',wcGutter='464740',wcRain='888374')
EXCLUDE=set()
Y=6.59
WALL={-1:'03 Wilkins / North Cloister',1:'03 Wilkins / South Cloister'}
STONE='wcPortland';TRIM='wcLight';CUT='wcRecess';GAP='wcBed';INK='wcFrame'
BODY='wcShell';CARVE='wcCast';WHITE='wcPaint';METAL='wcIron';COVE='wcCove'
ORIGIN=Face(0,0)
RUNS={}
ARC='Wilkins • '
WREATH=ARC+'Wreath with tied ribbons'
ANTA=ARC+'Four acanthus leaves'
SASH=ARC+'Upper architrave and consoles'
GROUND=ARC+'Lower architrave'
DENTIL=ARC+'Dentil course and undercut'
PORTAL=ARC+'Entrance cornice'
JAMB=ARC+'Entry jambs and transom'
SHUT=ARC+'Oak doors'
GRATING=ARC+'Iron mat'
FLASH=ARC+'Clerestory bridge'
LANTERN=ARC+'Clerestory lights'
class Run:
    def __init__(self,s,x0,x1,depth):
        self.s=s;self.lo=min(x0,x1);self.hi=max(x0,x1);self.w=self.hi-self.lo
        self.f=Face((x0+x1)*.5,Y);self.depth=depth
        self.door=s*max(abs(x0),abs(x1))-s*self.w/22.
        # Closest sash to the portico is partly obscured. The half-bay at
        # the outer end must meet its surveyed existing passable doorway.
        self.pitch=3.626
        inner=13.116
        near=[inner+i*self.pitch for i in range(5)]
        centre=31.335 if s<0 else 31.433
        self.bays=[s*x for x in near]+[s*centre+(self.door-s*centre)*i/5 for i in range(6)]
        self.edges=[s*12]+[(a+b)*.5 for a,b in zip(self.bays,self.bays[1:])]+[x1]
        self.root=WALL[s]
    def group(self,title):g.group(self.root+' / '+title)
    def front(self,x):return Face(x,Y)
    def widths(self,i):return sorted((self.edges[i]-self.bays[i],self.edges[i+1]-self.bays[i]))
def block(f,l,r,a,b,d,t,m,n='Casing',bevel=0):
    if r<l:l,r=r,l
    f.b((r+l)*.5,(d+t)*.5,(a+b)*.5,r-l,t-d,b-a,m,n,bevel)
def mould(f,l,r,path,m,n='Section',bevel=0):
    """Extrude a section in (projection,height), with explicit front return."""
    if r<l:l,r=r,l
    path=list(path)
    if sum(path[i-1][0]*b-a*path[i-1][1]for i,(a,b)in enumerate(path))>0:path.reverse()
    g.mesh(n,[f.p(x,t,z)for x in(l,r)for t,z in path],g.ends(len(path)),m,False,bevel)
def bead(f,x0,x1,t,z,r,m=TRIM,segments=8):
    f.rod((x0,t,z),(x1,t,z),r,m,segments)
def tube(f,path,r,m,n=6,label='Roll'):
    """Continuous mitred tube. Choose an approximate pole for each section."""
    pts=[f.p(*p)for p in path];verts=[];faces=[]
    last=None
    def unit(d):
        h=max(1.e-12,hypot(*d));return tuple(k/h for k in d)
    def cross(a,b):
        x,y,z=a;u,v,w=b
        return y*w-z*v,z*u-x*w,x*v-y*u
    for j,p in enumerate(pts):
        a=pts[max(j-1,0)];b=pts[min(j+1,len(pts)-1)]
        dz=unit([y-x for x,y in zip(a,b)])
        if last is None:last=(0,1,0)if abs(dz[1])<.87 else (1,0,0)
        v=unit(cross(dz,last));u=cross(v,dz);last=u
        radius=r[j] if isinstance(r,(tuple,list))else r
        for i in range(n):
            ang=i*tau/n
            verts.append(tuple(q+radius*(cos(ang)*t+sin(ang)*h)for q,t,h in zip(p,u,v)))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
    g.mesh(label,verts,faces,m,True)
def panel(f,label,rails,m,smooth=False,rev=False):
    h=len(rails);w=len(rails[0]);faces=[]
    for j in range(h-1):
        for i in range(w-1):
            k=j*w+i;q=(k,k+1,k+w+1,k+w)
            faces.append(tuple(reversed(q)) if rev else q)
    g.mesh(label,[f.p(*p)for row in rails for p in row],faces,m,smooth)

def omit(group,name,mat,center,size):
    # Prior slate roof vents have no counterpart on the paired raised roofs.
    if group in ('03 Wilkins / North Junction','03 Wilkins / South Junction') and name=='Plant room':
        return bool(RUNS)
    return (group in WALL.values() and center[2]>14.1 and name in
            ('Extract housing','Vent hood','Grille'))
def prepare():
    if getattr(w.classical,'_courtyard_screen',False):return
    import sys
    import cornice_octagon as side
    side.install()
    gallery=getattr(sys.modules.get('gallery'),'ACTIVE',())
    if 'ground' in gallery:
        from cornice_passage import install as prepare_halls
        prepare_halls()
    if 'library' in gallery:
        from cornice_junction import install
        install()
    classic,roof,rail=w.classical,w.hipped,w.rail
    # Rear dressing and side ranges are left entirely to the original code.
    for s,end in ((-1,-50.85),(1,51.85)):
        # Behind the drip there is a sheeted apron, below the original 008
        # lead deck. This cut is limited to the very top of the outer skin.
        a,b=sorted((12*s,end))
        x=Run(s,12*s,end,0.).bays[5]
        api.excavate(WALL[s],(x-1.115,6.721,.002,x+1.115,14.237,4.179))
        api.excavate(WALL[s],(a-.043,6.17,13.216,b+.043,8.556,13.976))
    # Expose the last southern sash. Below this volume the earlier through
    # door has its own 19_Campus cut. Keep the adjacent print room intact.
    api.excavate('03 Wilkins / South Junction',(47.752,4.111,5.127,51.886,6.955,15.047))
    api.excavate('03 Wilkins / South Junction',(47.752,6.933,13.216,51.896,8.556,15.047))
    api.excavate('03 Wilkins / North Junction',(-50.859,6.272,13.216,-48.956,8.556,15.047))
    def clerestory(f,width,d,z,*args,**kwargs):
        if g.GROUP in WALL.values() and abs(z-13.72)<.01 and abs(f.y-7.74)<.013:return
        return roof(f,width,d,z,*args,**kwargs)
    def screen(f,width,n,kind,doors=(),text=None,drains=(),pilasters=True):
        if kind!='cloister' or g.GROUP not in WALL.values() or abs(f.y-Y)>.002 or n!=11:
            return classic(f,width,n,kind,doors,text,drains,pilasters)
        s=-1 if f.x<0 else 1
        run=Run(s,f.x-s*width*.5,f.x+s*width*.5,16.55 if s<0 else 17.22)
        RUNS[s]=run
        # Consume the normal 008 random calls for THIS patch only. Preserve
        # the two original stairs and the old closing leaves for a standalone
        # exterior. In a campus build the gallery's doorway cuts still run.
        base,alias=g.mesh,w.mesh
        def select(name,verts,faces,mat,*args,**kw):
            if name in ('Porch treads','Double door','Entry reveal','Panel bolection',
                        'Fielded panel','Pull plate') or mat=='brass':
                return base(name,verts,faces,mat,*args,**kw)
        import sys
        log=getattr(sys.modules.get('fenestration'),'REG',None)
        count=len(log)if log is not None else 0
        try:
            g.mesh=w.mesh=select
            classic(f,width,n,kind,doors,text,drains,pilasters)
        finally:
            g.mesh=base;w.mesh=alias
            if log is not None:del log[count:]
    def grate(f,x0,x1,t=1.93,h=1.06):
        if g.GROUP in WALL.values() and abs(f.y-Y)<.002 and abs(t-2.05)<.01:return
        return rail(f,x0,x1,t,h)
    screen._courtyard_screen=True
    w.classical=screen;w.hipped=clerestory;w.rail=grate

def build():
    if not RUNS:return
    import cornice_stone as stone,cornice_sash as sash,cornice_roof as roof,cornice_door as door
    import cornice_octagon as side
    previous=g.GROUP
    from cornice_junction import complete
    complete()
    stone.prepare();sash.prepare();roof.prepare();door.prepare()
    for s,q in RUNS.items():
        stone.build(q);sash.build(q);door.build(q);roof.build(q);side.build(q)
    side.views()
    g.group(previous)
    for n,title,pos,point,lens,shift in (
        (1860,'Upper order · north',(-20.446,-11.782,8.316),(-20.446,6.506,8.314),45,.103),
        (1861,'Copper and apron · high lights',(-23.436,-1.441,15.854),(-18.807,8.851,13.646),57,-.016),
        (1862,'Acanthus · south',(20.834,2.027,10.977),(18.604,6.434,11.369),73,.006),
        (1863,'Wreaths and channels',(-26.792,2.593,4.349),(-24.611,6.523,4.982),71,-.026),
        (1864,'Exhibition · west face',(-31.317,-4.456,1.741),(-31.324,6.561,1.744),31,.074),
        (1865,'Gauged sash · south',(23.733,.669,7.854),(20.394,6.578,8.14),38,.022),
        (1866,'Twin roofs · north',(-40.018,-11.232,29.179),(-30.812,14.541,14.084),35,.011),
        (1867,'Light over the reading rooms',(34.998,12.221,18.927),(26.332,14.226,14.034),35,.032),
        (1868,'The late sun · south', (26.689,-16.719,2.067),(20.941,6.573,2.071),32,.219)):
        api.camera(n,title,pos,point,lens)
        api.CAMERAS[n].update(shift=shift)
        if n in (1861,1862,1863,1865):api.CAMERAS[n].update(focus=dist(pos,point),aperture=9.5)
def after_geometry():
    # Append at the end of the old track list. Do not alter any old path.
    if RUNS:
        from cornice_passage import guides
        guides()
def apply_materials():
    if RUNS:
        from cornice_materials import install
        install()
def finalise(scene,report):
    if RUNS:
        report['wilkins_screen']={'ranges':len(RUNS),'principal_sashes':11*len(RUNS),
            'raised_roofs':2*len(RUNS),'reference':'research/cornice.md'}
