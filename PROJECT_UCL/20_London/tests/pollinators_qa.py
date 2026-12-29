"""Local CPU-only walk and projection test. Run from 20_London.
    ../../.venv/bin/python -B tests/pollinators_qa.py logs/Rain19.json --proof
    No Blender, park-wide rebuild, GPU or external assets required.
"""
import sys,os,json,argparse,ctypes as c,re,tempfile,subprocess
from pathlib import Path
from collections import Counter,defaultdict
os.environ['VECLIB_MAXIMUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts'),str(D/'exchange')]
import numpy as np
import shapely as sh
import types,west
sys.modules["mathutils"]=types.SimpleNamespace(Vector=west.Vector)
import geo as g,campus_api as a,ground,grove,pollinators as p
import terrace_lights as tl
from topology import topology
from PIL import Image
def build():
    # Confirm suppression is local, never suppressing a bench.
    tl.prepare()
    old=grove.cast;casts=[]
    def tap(u,v,*arg,**kw):
        casts.append((tuple(u),tuple(v)))
        if max(u[0],v[0])<0:return old(u,v,*arg,**kw)
    target={(p.BED[i],p.BED[i+1])for i in p.AREAS}
    grove.cast=tap
    grove.garden_beds(ground.GIS)
    base=Counter(casts);casts.clear();g.DATA.clear();g.REFS.clear()
    p.prepare();fn=grove.garden_beds;p.prepare();assert grove.garden_beds is fn
    beds=grove.garden_beds(ground.GIS)
    assert beds[2][1]==.413 and target<=base.keys()
    assert grove.cast is tap and Counter(casts)+Counter(target)==base
    grove.cast=old
    g.REFS.clear()
    g.group('07 Gardens / Original substrate')
    g.prism('Lawn 02',p.BED,-.08,.09,'grass')
    g.group('Paving')
    g.box('Mortar',(-20,-10,-.051),(60,70,.064),'mortar')
    oldground=ground.mesh
    def local(name,verts,*args,**kw):
        if -34<verts[0][0]<-8 and -22<verts[0][1]<3:return g.mesh(name,verts,*args,**kw)
    ground.mesh=local
    ground.paving();ground.mesh=oldground
    g.group('07 Gardens / Sampling position')
    # Just the stem under the original crown, for checking the mulch.
    g.cyl('Retained sapling',(-21.742,-8.731,1.482),.065,2.76,'phloem',14,.044)
    tl.bench(-18.904,-28.811,-1.414)
    start=set(g.DATA)
    mesh=g.mesh;units=[]
    def audit(label,V,F,mat,*args,**kw):
        if label=='Portland-toned precast unit':
            edges=Counter((a,b)for t in F for a,b in zip(t,t[1:]+t[:1]))
            assert all(n==edges[(b,a)]==1 for (a,b),n in edges.items())
            assert len(V)-len(edges)//2+len(F)==2
            units.append(len(F))
        return mesh(label,V,F,mat,*args,**kw)
    g.mesh=audit
    try:p.build()
    finally:g.mesh=mesh
    assert len(units)==7 and len(p.OPENINGS)==15
    depth=.151
    frameDepth=max(max(rec[0][1::3]) for (proto,*_),rec in g.DATA.items() if proto and proto.startswith('Quad •'))
    frameRadius=max(max((x*x+z*z)**.5 for x,z in zip(rec[0][::3],rec[0][2::3]))
                    for (proto,*_),rec in g.DATA.items() if proto and proto.startswith('Quad •'))
    inset=(p.R-.0011)*np.cos(np.pi/64)-frameRadius
    assert inset>.0001 and depth>p.RECESS+frameDepth
    far,bridge,near=p.structure()
    near0=p.dot(p.sub(p.OPENINGS[9]['xyz'],near.a),near.u)
    flank=near0-p.R-near.start*depth-.0028
    assert flank>.004
    gaps=dict(insetRadial=round(float(inset),7),rear=round(depth-p.RECESS-frameDepth,7),corner=round(flank,7))
    created=set(g.DATA)-start
    stats=Counter()
    faces=sum(len(g.DATA[key][2])for key in created)
    assert faces<=40000
    for key in created:
        assert key[2] in p.PALETTE,key
        topology(g.DATA[key],stats)
    assert not any(stats[k]for k in ('degenerateTrianglesRemoved','shortLoops','fallbackCaps'))
    return dict(minimumMetalClearancesMetres=gaps,batches=len(created),references=len(g.REFS),units=len(units),topology=stats,
                omittedEdgeCount=len(target),unchangedEdges=len(casts),**p.METRICS)
def clearance(scene):
    lawn=sh.Polygon(p.BED)
    margin=lawn.buffer(.25,join_style=2)
    rims=sh.LineString(p.BED[2:])
    assert lawn.is_valid
    near=[];people=[]
    if scene:
        s=json.loads(Path(scene).read_text())
        near=[(margin.distance(sh.LineString(np.array(v)[:,:2])),n)for n,v in s['routes'].items() if len(v)>1]
        eyes=[(margin.distance(sh.Point(shot['eye'][:2])),key)for key,shot in s['cameras'].items()
               if 0.<shot['eye'][2]<2.3 and int(key) not in a.CAMERAS]
        for actor in s.get('actors',[]):
            if 'circuit'in actor:motion=sh.LineString(np.array(actor['circuit'])[:,:2])
            elif 'stand'in actor:motion=sh.Point(actor['stand'][:2])
            else:continue
            people.append((motion.distance(margin),min(motion.distance(sh.LineString((cam['eye'],cam['target'])))for cam in a.CAMERAS.values())))
        for actor in s.get('seated',[]):
            motion=sh.Point(actor['anchor'][:2])
            people.append((motion.distance(margin),min(motion.distance(sh.LineString((cam['eye'],cam['target'])))for cam in a.CAMERAS.values())))
        if people:
            assert min(min(d)for d in people)>.35
        near.sort();eyes.sort()
        assert near[0][0]>.3 and eyes[0][0]>.3,(near[0],eyes[0])
    new={k:round(margin.distance(sh.Point(shot['eye'][:2])),4) for k,shot in a.CAMERAS.items()}
    assert min(new.values())>.3
    related=sh.union_all([sh.Polygon(row[0]).buffer(.25,join_style=2)for row in tl.PLOTS.values()])
    other={k:round(related.distance(sh.Point(shot['eye'][:2])),4)for k,shot in a.CAMERAS.items()}
    assert min(other.values())>.3
    return dict(otherGardens=other,dataset=Path(scene).stem if scene else '',metric='plan / m, full BED + 250 mm envelope',
                actorPathsTested=len(people),peopleMinGardenDistance=round(min(d[0]for d in people),4)if people else None,
                peopleMinSightlineDistance=round(min(d[1]for d in people),4)if people else None,
                nearestExistingCamera=eyes[0]if scene else None,routeCount=len(near),nearestRoute=near[0]if scene else None,newCameraClearance=new)
class Vec(c.Structure):_fields_=[(q,c.c_float)for q in 'xyz']
def view(shot,w,h):
    unit=lambda a:a/np.linalg.norm(a)
    eye=np.array(shot['eye'])
    direction=unit(np.array(shot['target'])-eye);right=unit(np.cross(direction,[0,0,1]))
    up=np.cross(right,direction)
    return [*eye,*right,*up,*direction,w*shot['lens']/36.,w*.5,h*.5+shot.get('shift',0)*w]
def previews():
    import platform
    with tempfile.TemporaryDirectory()as t:
        lib=Path(t)/'pollinators.dylib'
        flag=['-dynamiclib']if platform.system()=='Darwin'else ['-shared','-fPIC']
        subprocess.run(['cc','-std=c11','-Os',*flag,str(D/'tools/peacegarden_cpu.c'),'-o',str(lib)],check=True)
        cdraw=c.CDLL(str(lib))
    I,A=c.c_int,c.c_void_p
    cdraw.draw.restype=None;cdraw.draw.argtypes=[I,A,A,A,A,I,I,A,I,Vec]
    w,h=1664,936;nc=len(a.CAMERAS)
    lens=np.ascontiguousarray([view(shot,w,h)for shot in a.CAMERAS.values()],'f4')
    depth=np.zeros((nc,h,w),'f4');rgb=np.full((nc,h,w,3),0,'u1');rgb[:]=[171,191,202]
    defaults=dict(re.findall(r"(\w+)='([0-9a-fA-F]{6})'",(D.parent/'04_Scripts/finishes.py').read_text()))
    colours={**defaults,**grove.PALETTE,**p.PALETTE,**tl.PALETTE}
    refs=defaultdict(list)
    refs[None].append((np.eye(3),np.zeros(3)))
    for root,group,proto,loc,angle,scale in g.REFS:
        assert not root
        refs[proto].append((np.array(g.matrix(angle)).reshape(3,3)*scale,np.array(loc)))
    stats=Counter()
    for (proto,group,mat,smooth,bevel),record in g.DATA.items():
        v,q,n=topology(record,stats)
        q=np.ascontiguousarray(q,'i4')
        shade=Vec(*bytes.fromhex(colours.get(mat,'998977')))
        for rotation,loc in refs[proto]:
            V=np.ascontiguousarray(v@rotation.T+loc,'f4')
            if V[:,0].min()>-5:continue
            cdraw.draw(len(q),V.ctypes.data,q.ctypes.data,depth.ctypes.data,rgb.ctypes.data,w,h,lens.ctypes.data,nc,shade)
    for j,k in enumerate(a.CAMERAS):
        image=Image.fromarray(rgb[j]).resize((w//2,h//2),Image.Resampling.LANCZOS)
        image.save(D/f'tests/pollinators_{k}.png')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene',nargs='?')
    parser.add_argument('--proof',action='store_true');args=parser.parse_args()
    checks=build();checks['clearance']=clearance(args.scene)
    if args.proof:previews()
    print(json.dumps(checks,indent=2,ensure_ascii=False))

