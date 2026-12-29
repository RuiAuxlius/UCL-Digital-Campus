"""Read-only Blender clearance audit. Usage: .venv/bin/python PROJECT_UCL/04_Scripts/checkroute.py UCL_004
Checks the evaluated static geometry and actual animated camera in the supplied .blend.
Does not save or modify the source file. JSON contains a record for each frame and
a list of merged hazard windows. Coordinates and radii are in metres.
"""
from pathlib import Path
from math import cos, sin, pi, hypot, dist
import argparse,sys,os,json,time,hashlib,collections
import numpy as np
from math import inf
ROOT=Path(__file__).resolve().parents[1]
if '--' in sys.argv:sys.argv=sys.argv[:1]+sys.argv[sys.argv.index('--')+1:]
p=argparse.ArgumentParser()
p.add_argument('scene');p.add_argument('--cam',type=int,default=11);p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=2064)
p.add_argument('--full-bevel',action='store_true')
p.add_argument('--out',type=Path,default=ROOT/'16_QA')
a=p.parse_args()
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
t0=time.time()
def log(*a):print('%.1fs'%(time.time()-t0),*a,flush=True)
src=Path(a.scene)
if not src.is_file():src=ROOT/'10_Master_Scenes'/(src.stem+'.blend')
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
s=bpy.context.scene
cam=next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith('CAM %02d '%a.cam))
skip=0
if not a.full_bevel:
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type=='BEVEL' and m.width<=.035 and m.show_viewport:m.show_viewport=False;skip+=1
s.frame_set(a.first)
dg=bpy.context.evaluated_depsgraph_get()
ad=cam.animation_data
if not ad or not ad.action:raise RuntimeError('CAM 11 missing animation')
try:curves=list(ad.action.fcurves)
except AttributeError:curves=[fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves]
xyz={int(q.array_index):q for q in curves if q.data_path=='location'}
if len(xyz)!=3 or cam.constraints or cam.parent:
    def position(f):
        s.frame_set(f);return tuple(cam.evaluated_get(dg).matrix_world.translation)
else:
    def position(f):return tuple(xyz[k].evaluate(f) for k in range(3))
samples=np.array([position(i) for i in range(a.first,a.last+1)],dtype='f8')
log('Sampled',len(samples),'frames. Building a static corridor BVH.')
# Integral-image AABB test discards distant triangles before the BVH is created.
# Large spanning faces (e.g. ground) are retained even when none of their vertices
# are inside the corridor. Bounds are expanded 1.1 m in plan and 3.5 m in depth.
unit=.5
lo=samples.min(0);hi=samples.max(0)
origin=lo[:2]-2.5
dims=np.ceil((hi[:2]-origin+2.5)/unit).astype(int)
pixels=np.floor((samples[:,:2]-origin)/unit).astype(int)
grid=np.zeros(dims+1,'i4')
grid[pixels[:,0]+1,pixels[:,1]+1]=1
grid=grid.cumsum(axis=0).cumsum(axis=1)
def select(bbmin,bbmax):
    ii=np.clip(np.floor((bbmin[:,:2]-1.1-origin)/unit).astype('i4'),0,dims)
    jj=np.clip(np.floor((bbmax[:,:2]+1.1-origin)/unit).astype('i4')+1,0,dims)
    x0,y0=ii.T;x1,y1=jj.T
    return (bbmax[:,2]>=lo[2]-3.5)&(bbmin[:,2]<=hi[2]+1.)&((grid[x1,y1]+grid[x0,y0]-grid[x1,y0]-grid[x0,y1])>0)
groups={}
nplace=0
for ii in dg.object_instances:
    ob=ii.object
    if ob.type not in ('MESH','CURVE','FONT','SURFACE') or not ii.show_self or ob.hide_render:continue
    if ii.is_instance and ii.parent and ii.parent.hide_render:continue
    nplace+=1;mat=ii.matrix_world
    box=np.array([tuple(mat@Vector(v)) for v in ob.bound_box])
    if not select(np.min(box,0).reshape(1,3),np.max(box,0).reshape(1,3))[0]:continue
    name='/'.join([c.name for c in ob.original.users_collection][:1]+[ob.name])
    if ii.is_instance and ii.parent:name+=' @ '+ii.parent.name
    groups.setdefault(ob.original.as_pointer(),(ob.original,[]))[1].append((name,np.asarray(mat,dtype='f4')))
vp=[];ip=[];fp=[];names=[];base=0
for raw,placements in groups.values():
    ob=raw.evaluated_get(dg)
    me=ob.data if ob.type=='MESH' else ob.to_mesh()
    if me is None:continue
    me.calc_loop_triangles()
    if not len(me.loop_triangles):continue
    v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    f=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
    for name,M in placements:
        pts=v@M[:3,:3].T+M[:3,3]
        t=pts[f]
        mask=select(t.min(1),t.max(1))
        if not mask.any():continue
        inds,inv=np.unique(f[mask].ravel(),return_inverse=True)
        vp.append(pts[inds]);ip.append(inv.reshape(-1,3)+base);base+=len(inds)
        fp.extend([len(names)]*int(mask.sum()));names.append(name)
    if ob.type!='MESH':ob.to_mesh_clear()
vv=np.concatenate(vp);ff=np.concatenate(ip)
tree=BVHTree.FromPolygons(vv.tolist(),ff.tolist(),all_triangles=True)
log('Triangle count in corridor',len(ff),'of',nplace,'placements,',len(names),'sources.')
def label(face):return names[fp[face]] if face is not None else 'none'
def round3(x):return None if x is None or x==inf else round(float(x),4)
def leg(f):
    if a.cam==21:return '05 South Gate to Malet Place'
    if f<163:return '01 Gower Street'
    if f<1093:return '02 Main court'
    if f<1753:return '03 Portico'
    return '04 Slade route'
events=collections.defaultdict(list)
sections={}
frames=[]
last=None
for i,(x,y,z) in enumerate(samples):
    f=i+a.first;zone=leg(f)
    sc=sections.setdefault(zone,dict(first=f,last=f,count=0,distance=0.,min_eye=inf,max_eye=0.,min_clear=inf,clear_frame=-1,clear_source='',max_step=0.,max_move=0.,max_move_frame=-1,hard=set(),warning=set()))
    sc['last']=f;sc['count']+=1
    flags=[]
    def issue(level,reason,source,meas):
        events[(level,reason,source,zone)].append((f,round3(meas)))
        flags.append(reason);sc[level].add(f)
    start=Vector((x,y,z))
    hit,normal,face,d=tree.ray_cast(start,(0,0,-1),3.1)
    floor=label(face)
    if hit is None:
        issue('hard','unsupported',floor,None);gz=None
    else:
        gz=hit.z
        if d<1.42 or d>1.93:issue('hard','eye-to-support outside 1.42–1.93 m',floor,d)
        elif d<1.485 or d>1.835:issue('warning','unusual eye height',floor,d)
        if 'planter' in floor.lower() or 'mulch' in floor.lower() or 'coppic' in floor.lower() or 'grass' in floor.lower():
            issue('hard','planted surface',floor,d)
        sc['min_eye']=min(sc['min_eye'],d);sc['max_eye']=max(sc['max_eye'],d)
    if last is not None and f!=1753:
        old,og=last
        mv=dist(old,(x,y,z))
        sc['distance']+=mv
        if mv>sc['max_move']:sc['max_move']=mv;sc['max_move_frame']=f
        if mv>.16:issue('hard','within-shot position jump',zone,mv)
        if og is not None and gz is not None:
            delta=abs(gz-og);sc['max_step']=max(sc['max_step'],delta)
            if delta>.214:issue('hard','support step greater than 214 mm',floor,delta)
        diff=start-Vector(old)
        if diff.length>.000001:
            ray=tree.ray_cast(Vector(old),diff.normalized(),diff.length)
            if ray[2] is not None:issue('hard','camera centre intersects surface',label(ray[2]),ray[3])
    last=(tuple(start),gz)
    # Conservative near-body sweep. Adjacent sample centres are at most 150 mm apart.
    # Head radius 0.19 m, shoulders 0.28 m, abdomen 0.23 m, shins 0.14 m.
    nearest=inf;object_name='';coll=[];margin=inf;obj2=''
    for offset,r in ((.08,.19),(-.07,.19),(-.22,.28),(-.37,.28),(-.52,.232),(-.67,.232),(-.82,.212),(-.97,.19),(-1.12,.166),(-1.24,.14)):
        point=Vector((x,y,z+offset))
        # The search radius is generous but bounded to avoid scanning distant objects.
        loc,norm,ix,dd=tree.find_nearest(point,.83)
        if ix is None:continue
        if offset<=-1.12 and loc.z<z-1.35 and abs(norm.z)>.68:continue
        if dd<nearest:nearest=dd;object_name=label(ix)
        if dd-r<margin:margin=dd-r;obj2=label(ix)
        if dd<r:coll.append((dd-r,label(ix)))
    if coll:issue('hard','body envelope overlap',min(coll)[1],min(coll)[0])
    elif margin<.09:issue('warning','body margin under 90 mm',obj2,margin)
    # Vertical body rays catch broad surfaces crossing between the sphere samples.
    for j in range(8):
        a0=j*pi/4
        ray=tree.ray_cast((x+.173*cos(a0),y+.173*sin(a0),z+.15),(0,0,-1),1.35)
        if ray[2] is not None:
            issue('hard','torso probe intersects surface',label(ray[2]),ray[3]);break
    if margin<sc['min_clear']:sc['min_clear']=margin;sc['clear_frame']=f;sc['clear_source']=obj2
    frames.append(dict(f=f,xyz=[round3(k) for k in (x,y,z)],floor_z=round3(gz),eye=round3(d),floor=floor,body_margin=round3(margin),nearest=obj2,flags=flags))
def finish(k,v):
    if isinstance(v,set):return len(v)
    if isinstance(v,(np.floating,float)):return round3(v)
    return v
sections={k:{q:finish(q,a) for q,a in v.items()} for k,v in sections.items()}
windows=[]
for key,values in events.items():
    start=None
    for f,measure in values:
        if start is None or f>win['last']+1:
            start=f
            win=dict(status=key[0],reason=key[1],source=key[2],segment=key[3],first=f,last=f,min=measure,max=measure)
            windows.append(win)
        win['last']=f
        if measure is not None:
            win['min']=min(win['min'],measure);win['max']=max(win['max'],measure)
windows.sort(key=lambda q:(q['first'],q['status'],q['reason']))
hard=sum(sec['hard'] for sec in sections.values())
report=dict(source=src.name,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),blender=bpy.app.version_string,camera=cam.name,fps=s.render.fps,frames_tested=len(samples),skipped_bevels=skip,corridor_triangles=len(ff),hard_frames=hard,sections=sections,hazards=windows,frames=frames)
a.out.mkdir(exist_ok=True,parents=True);out=a.out/('route_'+src.stem+('_South' if a.cam==21 else ''))
out.with_suffix('.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
lines=['# Walk clearance · '+src.stem,'',f'{cam.name}, frames {a.first}–{a.last}, {s.render.fps} fps. {len(samples)} sampled animation positions. **{hard} frames with hard flags.**', '',
'Blender '+bpy.app.version_string+' evaluated the saved scene and its collection instances. The analyser used the stored F-curves and a BVH built from '+str(len(ff))+' nearby triangles. It disabled '+str(skip)+' small bevels in memory only. Ground support comes from a 3.1 m ray below the camera. The body test uses ten overlapping probes with radii from 0.14 to 0.28 m and eight vertical rays. Margins subtract the corresponding body radius. The 1752 → 1753 editorial cut is excluded from displacement tests.', '',
'| Segment | Frames | Distance m | Eye above surface m | Max support change m | Min body margin m | Hard / advisory frames |','|---|---|---:|---:|---:|---:|---:|']
for name,sec in sections.items():
    d=sec['min_clear'] if sec['min_clear'] is not None else '≥ 0.55 in search range'
    lines.append(f"| {name} | {sec['first']}–{sec['last']} | {sec['distance']} | {sec['min_eye']}–{sec['max_eye']} | {sec['max_step']} | {d} | {sec['hard']} / {sec['warning']} |")
lines.extend(['','## Findings',''])
for q in windows:
    lines.append(f"- **{q['status']} {q['first']}–{q['last']}** · {q['reason']} · {q['source']} · {q['min']} to {q['max']} m")
if not windows:lines.append('No threshold excursions were detected along the tested tracks.')
lines.extend(['','This test covers the static geometry and the two specified walking shots. It does not certify physical accessibility, installation safety, sight lines, material quality or the aerial path. Sampled apparent steps can include shallow paving gaps. A missing margin in JSON means no qualifying surface was found within the 0.83 m search radius.','', 'Source SHA-256 `'+report['source_sha256']+'`'])
out.with_suffix('.md').write_text('\n'.join(lines)+'\n')
log('Saved',out,sections);log('Findings',windows[:16])
