"""Geometry-only assembly following studio.py through the call to after_geometry().
The separate city shell pass uses its native Batch and Openings classes for planning.
"""
import importlib,sys,types,math,time,json,resource,hashlib
from pathlib import Path
from exchange_glb import R,D,C,geo
from build import HERE,trace,material_context,save_json
import campus_api as api

CORE='cruciform_hub wilkins_inside student_science ioe_arch bloomsbury petrie grant theatre links'.split()
LEGACY='ground wings portico cruciform lodges life central district malet_vista'.split()
from sets import LONDON
LAYERS=LONDON.split(',')
DEMO='masonry civic acanthus ashlar stonework lantern casts'.split()

class Vector(tuple):
    """Minimal vector arithmetic for the authored botanical sketches only."""
    __slots__=()
    def __new__(cls,v):
        return tuple.__new__(cls,v)
    @property
    def x(self):return self[0]
    @property
    def y(self):return self[1]
    @property
    def z(self):return self[2]
    def __add__(a,b):return Vector((a[0]+b[0],a[1]+b[1],a[2]+b[2]))
    def __sub__(a,b):return Vector((a[0]-b[0],a[1]-b[1],a[2]-b[2]))
    def __mul__(a,b):return Vector((a[0]*b,a[1]*b,a[2]*b))
    __rmul__=__mul__
    def __truediv__(a,b):return a*(1./b)
    def __neg__(a):return a*(-1.)
    def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
    def cross(a,b):return Vector((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
    def normalized(a):
        r=math.sqrt(a.dot(a));return a/r if r>1e-20 else Vector((0.,0.,0.))
    def lerp(a,b,t):return a+(b-a)*t

def read_builders(sample):
    with material_context():
        mathutils=types.ModuleType('mathutils');mathutils.Vector=Vector;mathutils.Euler=None
        sys.modules['mathutils']=mathutils
        try:
            if not sample:import travel
            base=[] if sample else [importlib.import_module(n) for n in CORE]
            layers=[importlib.import_module(n) for n in (DEMO if sample else LAYERS)]
        finally:del sys.modules['mathutils']
    trace('Builders loaded')
    return base,layers

class Redirect:
    def __truediv__(self,n):
        # The stock builder writes a coverage report. Intercept this one side
        # effect to preserve the distributed campus's published footprint list.
        if n=='geo/index.json':return NullIndex()
        return C/n
class NullIndex:
    def write_text(self,data):return len(data)

def count():return sum(len(row[2]) for row in geo.DATA.values())

def west(sample=False):
    base,layers=read_builders(sample)
    modules=base+layers
    if not sample:
        import bloomsbury,city,gc
        from spool import Bounded
        old=geo.DATA;geo.DATA=Bounded();geo.DATA.update(old);del old
        # The campus pass only needs a small lookup from the outer survey.
        city.index={uid:{k:q[k] for k in ('h','basis','levels','kind','street','xy')} for uid,q in city.index.items()}
        city.Q.clear();gc.collect()
        bloomsbury.D=Redirect()
        bloomsbury.EXTRA=set().union(*(getattr(m,'EXCLUDE',set()) for m in modules))
    api.begin(modules)
    if not sample:
        import ashlar
        ashlar.travel_changes()
    for legacy in LEGACY:
        mod=sys.modules.get(legacy)
        if mod is None:continue
        for key,old in (('mesh',api._orig),('instance',api._inst),('label',api._text)):
            if getattr(mod,key,None) is old:setattr(mod,key,getattr(geo,key))
    for n in (['portico'] if sample else LEGACY):
        importlib.import_module(n).build()
        trace('Base',n,count())
    api.finish()
    costs={}
    for m in modules:
        before=count();m.build();costs[m.__name__]=count()-before
        if not sample:geo.DATA.retire()
        trace('Layer',m.__name__,costs[m.__name__],len(geo.REFS))
    for m in layers:
        if hasattr(m,'after_geometry'):
            m.after_geometry();trace('Resolved',m.__name__,count())
    trace('Source',count(),'faces',sum(len(r[0])//3 for r in geo.DATA.values()),'vertices',len(geo.REFS),'instances')
    if not sample:
        import city
        geo.DATA.retire(True)
        save_json(HERE/'district_plan.json',dict(used=city.used,covered=sorted(city.coveredRoads),
           exclude=sorted(bloomsbury.EXTRA),modules=[m.__name__ for m in modules],
           faces=count(),vertices=sum(len(r[0])//3 for r in geo.DATA.values()),placements=len(geo.REFS),
           layer_delta=costs))
    return modules

def west_parts():
    # Numbers in the source collection labels are not unique. Resolve those
    # collisions by full root name, then fall back to the numeric label.
    result={}
    def assign(name,title,*groups):
        for group in groups:
            assert group not in result,group
            result[group]=(name,title)
    assign('B01_Wilkins','Wilkins · portico, acanthus, ashlar, exhibition hangings and lantern','02')
    assign('B02_Quadrangle','Main Quad · ground, wings, cloister envelope and Slade','01','03','04','08 Court','45 Slade')
    assign('B03_Court_Gardens','Main Quad · court gardens, Catalpa, Ginkgo and planting','07','42 London life')
    assign('B04_Gates_Teaching','Gower gates · Chadwick, North-West Wing and Andrew Huxley','05','08 Gower Street','57','58 North-West Wing','59')
    assign('B05_Main_Library','Main Library · Donaldson, Cloisters, Flaxman, Bentham, Garden Room and Graduate Hub','06 Main Library','20','62 Wilkins')
    assign('B06_Refectory','Lower Refectory · Wilkins Terrace and Japanese Garden','80','81','86','10 Central Campus / Japanese Garden • ACBE roof','10 Central Campus / Wilkins Terrace')
    assign('B07_Student_Centre','Student Centre · forum, study rooms and Auto-icon','23')
    assign('B08_Science_Museums','Science Library · Petrie, Grant and Malet Place','24','28','30','11','06 West street')
    assign('B09_IOE_Archaeology','Institute of Education · Newsam, refectory and Institute of Archaeology','26','25 Gordon Square • Institute of Archaeology')
    assign('B10_Cruciform','Cruciform · Waterhouse and teaching hub','06 Cruciform','25 Cruciform Hub','85')
    assign('B11_Union_Maths','Students’ Union · Lewis’s, Huntley, Phineas, Advice Service, Social Impact and Mathematics at 25 Gordon','44 No 25 Gordon Street','54 Students’ Union UCL','55','56 Mathematics')
    assign('B12_Physics','Kathleen Lonsdale Building · Housman Room, Earth Sciences, Physics and Massey','42 Kathleen Lonsdale','43 Physics')
    assign('B13_Theatre','Bloomsbury Theatre · 497 seats, open orchestra pit, concert grand, Studio, café, fly tower and TeamUCL Gym','130','56 TeamUCL Gym','10 Central Campus / Bloomsbury Theatre')
    assign('B14_Bartlett_SSEES','Bartlett · Central House, 22 Gordon Street, SSEES and public approaches','41','42 SSEES','43 Endsleigh Gardens','44 Central House','50')
    assign('B15_Endsleigh','Bentham, Drayton, Gordon House and Christopher Ingold','46 Bentham House','47 Drayton House','48 Gordon House','49')
    assign('B16_Engineering_Medical','Engineering · Medical Sciences, Foster Court, central campus and south gate','48 UCL Engineering','58 Medical Sciences','10')
    assign('B17_Gower_Euston','Gower Street · Euston Square and academic frontages','43 Gower Street','56 • Euston Square')
    assign('B18_Torrington','Torrington Place · Chenies Mews and Tottenham Court Road','53 Torrington Place','54 Chenies Mews')
    assign('B19_Fitzrovia','Fitzrovia · Ramsay, Sainsbury Wellcome, Astor and Charlotte Street','45 Howland Street','46 Charlotte Street','47 Fitzrovia','74')
    assign('B20_Queen_Square','Queen Square · Guilford Street, Child Health and Pharmacy','60','61','62 School of Pharmacy')
    assign('B21_Squares','Gordon, Woburn and Russell Squares · gardens, churches and libraries','64','65','66','67','68','69')
    assign('B22_British_Museum','British Museum · Great Court and Round Reading Room','51','52','53 Round Reading Room')
    assign('B23_Public_Realm','Bloomsbury · streets, footways, neighbourhood and skyline','09','29','31','32','33')
    assign('B24_Trees','Camden · public trees and leaf litter','34','54 City')
    assign('B25_Traffic','London traffic · static arrangement','43 Moving traffic')
    return result

