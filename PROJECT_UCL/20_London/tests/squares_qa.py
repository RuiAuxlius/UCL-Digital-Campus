"""Standalone low-memory inspection. Run PYTHONDONTWRITEBYTECODE=1 ../../.venv/bin/python tests/squares_qa.py north run --audit --views 641,646.
Local test only. The grey ground plane only simulates the existing street datum.
"""
import sys,time,json,math,argparse,re
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import geo as g, campus_api as api, squares, squares_core as sc
p=argparse.ArgumentParser();p.add_argument('which',choices=['north','south','church','hall','ucl','gallery','all']);p.add_argument('tag',default='draft');p.add_argument('--audit',action='store_true');p.add_argument('--views',default='');p.add_argument('--width',type=int,default=576);p.add_argument('--spp',type=int,default=4);p.add_argument('--weather',default='rain');p.add_argument('--dry',action='store_true')
p.add_argument('--park',action='store_true')
a=p.parse_args();assert re.fullmatch('[a-zA-Z0-9_]+',a.tag) and 32<=a.width<=952
base=D/'tests'/('squares_'+a.tag)
def log(*x):print(*x,flush=True)
squares.build(a.which)
info={'part':a.which,'faces':sum(len(row[2]) for row in g.DATA.values()),'vertices':sum(len(row[0])//3 for row in g.DATA.values()),'refs':len(g.REFS),'batches':len(g.DATA),'texts':len(g.TEXT),'illumination':len(api.AREAS),'fixed':api.CAMERAS,'routes':api.ROUTES}
log({k:v for k,v in info.items() if k not in ('fixed','routes')})
if a.dry:sys.exit()
import bpy,numpy as np,finishes,interiors,walk
if a.park:
    import parkland
    parkland.build();finishes.PALETTE.update(parkland.PALETTE)
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
g.group('Z / Provisional test plane');# Approximate the street plane. Reuse public outer tree positions for route checking only.
g.box('Provisional road',(360.,116.,-.167),(812.,721.,.24),'asphalt')
if a.which in ('north','hall','south','all','gallery','ucl','church'):
    from shapely.geometry import Point
    def inside(x,y):
        return 61<x<342 and 18<y<228 if a.which in ('north','ucl','church','hall') else 231<x<687 and -33<y<377
    rows=json.load(open(D/'logs'/'Rain13_city_trees.json'))
    pts=[(*it['placed'],max(.111,min(.526,.005*it['dbh'])))for it in rows if inside(*it['placed'])]
    ptG=sc.shape(4253288)
    for it in sc.N:
        x,y=it['xy']
        if inside(x,y)and it.get('natural')=='tree'and (ptG.contains(Point(x,y)) or not (-162<x<241 and -162<y<186)) and not any(math.dist((x,y),(i,j))<3.94 for i,j,k in pts):
            pts.append((x,y,.347))
    if a.which in ('north','all','church'):
        for x,y in [(91,117),(96,150),(110,164),(123,111),(137,113),(147,160),(172,111),(183,160),(195,142),(207,140),(207,118)]:
            if all(math.dist((x,y),(i,j))>6.6 for i,j,k in pts):pts.append((x,y,.351))
    for x,y,r in pts:g.cyl('Temporary bole',(x,y,3.61),r,7.43,'oakDark',8,.159)
finishes.PALETTE.update(interiors.PALETTE);finishes.PALETTE.update(squares.PALETTE)
assert {k[2] for k in g.DATA}<=finishes.PALETTE.keys(),{k[2] for k in g.DATA}-finishes.PALETTE.keys()
g.compile_scene(interiors.material);squares.apply_materials()
for ob in bpy.data.objects:
    for mod in ob.modifiers:mod.show_render=False;mod.show_viewport=False
def cam(i,title,eye,to,lens,coll):
    l=bpy.data.cameras.new(title);l.lens=lens;l.clip_start=.023;l.clip_end=900
    ob=bpy.data.objects.new('CAM %s • '%i+title,l);coll.objects.link(ob);ob.location=eye
    ob.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return ob
cams={}
for i,c in api.CAMERAS.items():cams[i]=cam(i,c['name'],c['eye'],c['target'],c['lens'],s.collection)
def audit():
    # Use the exact playback interpolation in the parent project.
    meta=walk.animate(cam,s.collection,api.ROUTES)
    routes={}
    for title,r in meta.items():
        ob=next(o for o in s.objects if o.name.startswith('CAM %s •'%r['id']))
        fcurves={c.array_index:c for l in ob.animation_data.action.layers for st in l.strips for bb in st.channelbags for c in bb.fcurves if c.data_path=='location'}
        routes[title]=np.asarray([[fcurves[j].evaluate(k+1) for j in range(3)] for k in range(r['frames'])],dtype='f4')
    q=np.concatenate([*routes.values(),np.array([v['eye'] for v in api.CAMERAS.values()])])
    lo,hi=q.min(0),q.max(0)
    scale=.67;org=lo[:2]-2;sz=np.ceil((hi[:2]+2-org)/scale).astype(int)
    mask=np.zeros(sz+1,dtype=np.int32);ids=np.floor((q[:,:2]-org)/scale).astype(int)
    mask[ids[:,0]+1,ids[:,1]+1]=1;mask=mask.cumsum(axis=0).cumsum(axis=1)
    def possible(p,m):
        i,j=np.clip(np.floor((p[:,:2]-.57-org)/scale).astype(int),0,sz).T
        u,v=np.clip(np.floor((m[:,:2]+.57-org)/scale).astype(int)+1,0,sz).T
        return ((mask[u,v]+mask[i,j]-mask[u,j]-mask[i,v])>0)&(m[:,2]>=lo[2]-3.01)&(p[:,2]<hi[2]+.67)
    s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
    groups={}
    for it in dg.object_instances:
        ob=it.object
        if ob.type not in ('MESH','FONT','CURVE') or ob.hide_render:continue
        T=np.asarray(it.matrix_world,dtype='f4');bb=np.asarray(ob.bound_box)@T[:3,:3].T+T[:3,3]
        if not possible(bb.min(0)[None],bb.max(0)[None])[0]:continue
        groups.setdefault(ob.original.as_pointer(),(ob.original,[]))[1].append(T.copy())
    vv=[];ff=[];used=0;labels=[];names=[]
    for d,transforms in groups.values():
        ob=d.evaluated_get(dg);me=ob.data if ob.type=='MESH' else ob.to_mesh()
        me.calc_loop_triangles()
        v=np.empty(len(me.vertices)*3,dtype='f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
        f=np.empty(len(me.loop_triangles)*3,dtype='i4');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
        for T in transforms:
            xy=v@T[:3,:3].T+T[:3,3];abc=xy[f];hits=possible(abc.min(1),abc.max(1))
            if not hits.any():continue
            chosen,inv=np.unique(f[hits].ravel(),return_inverse=True)
            vv.append(xy[chosen]);ff.append(inv.reshape(-1,3)+used);used+=len(chosen)
            labels.extend([len(names)]*int(hits.sum()));names.append(d.name)
        if ob.type!='MESH':ob.to_mesh_clear()
    vertices=np.concatenate(vv);tris=np.concatenate(ff);log('BVH candidate triangles',len(tris))
    tree=BVHTree.FromPolygons(vertices.tolist(),tris.tolist(),all_triangles=True)
    results={'shots':{},'walks':{},'problems':0,'plane':'Approximate boulevards, provisional tree cylinders','bevel':False}
    for i,c in api.CAMERAS.items():
        pt,n,k,dist=tree.find_nearest(Vector(c['eye']));results['shots'][str(i)]=round(dist,4),names[labels[k]]
        log('Shot',i,round(dist,4),names[labels[k]])
    for title,track in routes.items():
        issues={};floor=[];min_d=[.5]*3
        for num,eye in enumerate(track,1):
            v=Vector(eye)
            def bad(reason,k):
                key=reason+' '+(names[labels[k]] if k is not None else '')
                if key not in issues:issues[key]=[num,num,tuple(round(x,3) for x in eye.tolist())]
                else:issues[key][1]=num
            pt,n,k,d=tree.ray_cast(v,(0,0,-1),3.02)
            if pt is None:bad('missing surface',None)
            elif d<1.2 or d>2.05:bad('ground %.2f'%d,k)
            else:floor.append(round(d,4))
            if num>1:
                dt=v-Vector(track[num-2]);dtl=dt.length
                if dtl>.0005:
                    pt,n,k,d=tree.ray_cast(v-dt,dt.normalized(),dtl)
                    if pt is not None:bad('eye crosses',k)
            for idx,(dz,name,r) in enumerate(((0,'eye',.143),(-.59,'chest',.17),(-1.09,'knees',.145))):
                pt,n,k,d=tree.find_nearest(v+Vector((0,0,dz)),.5)
                if pt is not None:
                    min_d[idx]=min(min_d[idx],d)
                    if d<r:bad(name,k)
        rr=dict(frames=len(track),length=meta[title]['length'],min_clearance_eye_chest_knees_m=[round(x,4) for x in min_d],floor_bounds_m=(min(floor),max(floor)) if floor else (),issues=issues)
        results['walks'][title]=rr;results['problems']+=len(issues);log(title,len(issues),str(rr)[:730])
    return results
if a.audit:info['audit']=audit()
Path(str(base)+'.json').write_text(json.dumps(info,indent=1,ensure_ascii=False))
if not a.views:sys.exit()
import weather
weather.install(s)
for ob in list(bpy.data.objects):
    if ob.type=='LIGHT' and ob.data.type!='SUN':bpy.data.objects.remove(ob,do_unlink=True)
weather.apply(s,a.weather)
for name,xyz,W,sx,sy,to,c,group in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c
    ob=bpy.data.objects.new(name,l);s.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=a.spp;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=14
s.render.threads_mode='FIXED';s.render.threads=3
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.render.resolution_percentage=100;s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16)
s.render.use_persistent_data=True
for i in map(int,a.views.split(',')):
    s.camera=cams[i];s.render.filepath=str(base)+'_%d.jpg'%i
    bpy.ops.render.render(write_still=True);log('Saved',s.render.filepath)
