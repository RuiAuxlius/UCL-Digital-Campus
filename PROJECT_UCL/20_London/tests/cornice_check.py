"""Pure-geometry checks on the two closure walls. No Blender, photos or GPU
required for the build checks. Optional CPU projection compiles one helper
for visual QA only. Run with the same venv Python as ../studio.py.
"""
from pathlib import Path
import json,sys,math,argparse,importlib,gc,time,hashlib,ast
sys.dont_write_bytecode=True
T=Path(__file__).resolve().parent
D=T.parent;R=D.parent
sys.path[:0]=[str(D/'architecture'),str(D),str(R/'19_Campus'),str(R/'04_Scripts')]
import numpy as np
import campus_api as api
import geo,wings
def palette(path):
    # The actual swatch dictionaries are literal. Loading them this way
    # keeps the diagnostic usable outside Blender as well as on the Mac.
    stmt=next(node for node in ast.parse(path.read_text()).body if isinstance(node,ast.Assign)
              and any(isinstance(k,ast.Name) and k.id=='PALETTE' for k in node.targets))
    return {v.arg:ast.literal_eval(v.value) for v in stmt.value.keywords}

p=argparse.ArgumentParser()
p.add_argument('--levels',action='store_true')
p.add_argument('--extra-hooks',action='store_true')
p.add_argument('--legacy',default='')
p.add_argument('--views',default='')
p.add_argument('--size',type=int,default=742)
p.add_argument('--tag',default='cornice')
p.add_argument('--ground',action='store_true')
p.add_argument('--walk',action='store_true')
p.add_argument('--dry',action='store_true')
p.add_argument('--solar',action='store_true')
p.add_argument('--sample',type=int,default=1)
p.add_argument('--exterior',action='store_true')
args=p.parse_args()
BASE='streets masonry acanthus ashlar stonework fenestration' if args.exterior else 'wilkins_inside streets north gallery medical graduate masonry acanthus ashlar stonework fenestration'
if args.extra_hooks:
    BASE=BASE.replace('north gallery medical','north medical teaching gallery')+' raking'
mods=[importlib.import_module(k)for k in BASE.split()]
import cornice as c,fenestration as fen
start=time.monotonic()
api.begin(mods)
for k,v in [('mesh',api._orig),('label',api._text),('instance',api._inst)]:
    if getattr(wings,k,None)is v:setattr(wings,k,getattr(geo,k))
def count():
    return {'mesh_batches':len(geo.DATA),'faces':sum(len(j[2])for j in geo.DATA.values()),
        'vertices':sum(len(j[0])//3 for j in geo.DATA.values()),'instances':len(geo.REFS),
        'sashes':len(fen.REG),'labels':len(geo.TEXT)}
def clear():
    geo.DATA.clear();geo.TEXT.clear();geo.REFS.clear();fen.REG.clear()
    api.STATS.clear();wings.R.seed(1826);gc.collect()
def assembly():
    for s in (-1,1):
        geo.group(c.WALL[s])
        w=39.35+s*.5;d=16.55 if s<0 else 17.22
        f=wings.Face(s*(12+w*.5),6.59)
        wings.wall(f,w,d,13.73)
        wings.hipped(f.offset(0,-1.15),w-1.7,d-2.3,13.72,1.22)
        wings.cloister(f,w,d,s<0)
        # Neighbouring blank core, no scenery beyond it.
        if s<0:
            geo.group('03 Wilkins / North Junction')
            fg=wings.Face(-(49.2+67.65)/2,6.6)
            wings.wall(fg,67.65-49.2,23.65-6.6,13.54)
            fg.b(0,-(23.65-6.6)/2,13.95,67.65-49.2-3,23.65-6.6-3,.84,'lead','Plant room')
        if s>0:
            geo.group('03 Wilkins / South Junction')
            fg=wings.Face((47.82+67.7)/2,4.18)
            wings.wall(fg,67.7-47.82,23.65-4.18,13.54)
            fg.b(0,-(23.65-4.18)/2,13.95,67.7-47.82-3,23.65-4.18-3,.84,'lead','Plant room')
    geo.group('02 Wilkins / 01 Return flights and cenotaph')
    for s in (-1,1):
        geo.box('West podium shoulder',(s*13.87,2.525,2.33),(3.9,7.95,4.66),'stone')
        geo.box('West podium coping',(s*13.87,2.525,4.758),(4.05,8.10,.202),'trim',bevel=.018)
    # A separate piece behind a side range is used as a negative control.
    geo.group('04 Quadrangle / North Wing')
    wings.classical(wings.Face(-51.1,-3.61,math.pi/2),6.71,2,'side')
    digest=hashlib.sha256()
    for k,v in geo.DATA.items():
        if k[1]=='04 Quadrangle / North Wing':
            for a in v[:3]:digest.update(a)
    checks=(digest.hexdigest(),hashlib.sha256(str(wings.R.getstate()).encode()).hexdigest(),
            tuple(b for b in fen.REG if b[1]>7.315))
    return checks
def triangulated():
    from collections import Counter
    expanded=Counter(a[2]for a in geo.REFS)
    n=0;effective=0;fault=0;M={}
    for (p,title,m,s,b),(pos,fc,st,name)in geo.DATA.items():
        assert m in pal,m
        assert 0<len(fc) and 0<=min(fc) and 3*max(fc)<len(pos)
        xyz=np.frombuffer(pos,'f4').reshape(-1,3)
        assert np.isfinite(xyz).all()
        if p and p.startswith('Wilkins • ') or title.startswith('03 Wilkins / ') and (' / 1' in title or ' / 2'in title):
            n+=len(st)
            effective+=len(st)*(1 if not p else expanded[p])
            M[m]=M.get(m,0)+len(st)
            if p:assert p in expanded,(p,m)
            ids=np.frombuffer(fc,'i4')
            starts=np.frombuffer(st,'i4')
            ends=np.r_[starts[1:],len(ids)]
            assert (ends-starts).min()>=3
            q=xyz[ids].astype('f8')
            a=np.arange(len(ids))+1;a[ends-1]=starts
            h=np.add.reduceat(np.cross(q,q[a]),starts,axis=0)
            bad=(np.linalg.norm(h,axis=1)<1.e-9).sum()
            if bad:
                print('Zero area',p,title,m,name,bad)
                fault+=int(bad)
    assert fault==0,'Collapsed faces'
    assert not set(expanded)-{p for p,*_ in geo.DATA if p},set(expanded)-{p for p,*_ in geo.DATA if p}
    return {'source_faces':n,'effective_faces':effective,'materials':len(M),'instances':dict(expanded)}
def batches():
    from collections import defaultdict
    transforms=defaultdict(list)
    transforms[None].append((None,None,None))
    for parent,group,proto,pos,r,s in geo.REFS:
        assert parent is None
        Q=np.asarray(geo.matrix(r),np.float32).reshape(3,3)*np.asarray(s,np.float32)
        transforms[proto].append((Q,np.asarray(pos,np.float32),group))
    for (proto,base,m,smooth,bev),(pos,fc,st,label)in geo.DATA.items():
        if base=='04 Quadrangle / North Wing':continue
        V=np.frombuffer(pos,'f4').reshape(-1,3)
        for r,t,title in transforms[proto]:
            vv=V if r is None else (V@r.T+t).astype('f4')
            yield title or base,proto,label,m,vv,fc,st
def envelope():
    box=[np.array([999.]*3),np.array([-999.]*3)]
    clearance={s:999. for s in (-1,1)}
    # Bounding check plus conservative rectangle / polygon tests through
    # varied heights and every lateral crossing of both old approaches.
    intervals={};bed={-1:[],1:[]};xport=999.
    for title,p,label,m,vv,fc,st in batches():
        if not (p and p.startswith('Wilkins • ') or title.startswith('03 Wilkins / ') and (' / 1'in title or ' / 2'in title)):continue
        a,b=vv.min(axis=0),vv.max(axis=0)
        box[0]=np.minimum(a,box[0]);box[1]=np.maximum(b,box[1])
        xport=min(xport,float(np.abs(vv[:,0]).min()))
        if a[2]>3.183 or a[1]>7.37 or b[1]<2.385 or b[2]<.636:continue
        for s,q in c.RUNS.items():
            x=q.door
            if a[0]>x+1.717 or b[0]<x-1.717:continue
            pol=np.frombuffer(fc,'i4')
            L=np.r_[np.frombuffer(st,'i4'),len(pol)]
            for k in range(3,1+int(np.diff(L).max())):
                hits=L[:-1][np.diff(L)==k]
                if len(hits)==0:continue
                v=vv[pol[hits[:,None]+np.arange(k)[None,:]]]
                lo=v.min(axis=1);hi=v.max(axis=1)
                good=(lo[:,2]<3.183)&(hi[:,2]>.715)&(lo[:,1]<7.35)&(hi[:,1]>3.446)
                if good.any():
                    d=np.maximum(lo[:,0]-x,x-hi[:,0])[good].min()
                    if d<clearance[s]:
                        clearance[s]=float(d);intervals[s]=(title,p,label,m)
    assert xport>=11.998,xport
    assert min(clearance.values())>.599,(clearance,intervals)
    return {'bbox':[v.tolist()for v in box],'min_abs_x':xport,'terminal_lateral_clearance':clearance,
        'nearest':intervals}
pal={**palette(R/'04_Scripts/finishes.py'),**palette(R/'19_Campus/interiors.py'),**fen.PALETTE,**c.PALETTE}
control=assembly()
before=count()
if args.levels:
    import cornice_level as roof_check
    if not args.exterior:
        # In the complete gallery build the old lanterns occupy the open
        # upper shells of both chambers before the new construction.
        import gallery_scandinavian as sc
        geo.group('03 Wilkins / North Junction')
        sc.shell(sc.SCAN_ROOM,7.643,6.303,6.897,10.611,6.229)
        geo.group('03 Wilkins / South Junction')
        sc.shell(sc.TUCK,6.218,7.637,7.223,9.971,7.588)
    samples=roof_check.survey(batches)
clear()
api.OMIT.append(c.omit);c.prepare()
after_control=assembly();api.finish()
assert control==after_control
old=count()
if not args.exterior:
    import gallery_scandinavian as sc, gallery_tuck as gt
    assert sc.shell is gt.shell and getattr(gt.shell,'_is_copper',False)
    sc.shell(sc.SCAN_ROOM,7.643,6.303,6.897,10.611,6.229)
    gt.shell(sc.TUCK,6.218,7.637,7.223,9.971,7.588)
    import gallery, gallery_exhibition as ex, wilkins_inside as wi
    pal.update(gallery.PALETTE);pal.update(wi.PALETTE)
    if args.ground:
        # Exercise the real in-process floor and exhibition hooks with all
        # four suites, seats and old room pieces, but no upper galleries.
        wi.furniture()
        wi.floors()
        wi.cloisters()
        assert not api.ROUTES
    else:
        ex.ROOMS=()
        ex.colourfield=lambda q:None
        ex.placard=lambda *args:None
        for s,title in ((-1,'North'),(1,'South')):
            geo.group('20 Wilkins / 02 Cloisters / Marble paving')
            x,X=sorted((s*11.997,s*47.389))
            wi.slab(title+' Cloisters floor',x,X,6.959,22.773,.609,.704,'wStone')
            ex.suite(s)
c.build()
c.after_geometry()
added=triangulated()
new=count()
report={'controls':{'adjacent_face_digest_matches':True,'random_state_matches':True,'unchanged_rear_sash_register':len(control[-1])},
        'before':before,'retained':old,'after':new,'added':added,'occupied':envelope(),
        'cameras':api.CAMERAS,'routes':api.ROUTES,'seconds':round(time.monotonic()-start,2)}
print(json.dumps({k:v for k,v in report.items()if k not in ('cameras','routes')},indent=2))
assert len(c.RUNS)==2 and len(api.ROUTES)==(0 if args.exterior else 2)
assert before['sashes']==new['sashes']+2
assert len(api.CAMERAS)==(18 if args.exterior else 20)
if args.levels:
    report['levels']=roof_check.report(batches,samples)
if args.walk:
    from cornice_walk import report as walk
    report['walk']=walk(api.ROUTES,batches)
if args.legacy:
    from cornice_walk import legacy
    report['legacy']=legacy(D/'logs'/(args.legacy+'.json'),batches,api.CAMERAS)
if not args.dry:
    (T/(args.tag+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False))
if args.views:
    from cornice_draw import draw
    draw(T,D,args,api.CAMERAS,batches,pal)
