"""Optional headless Blender plate importer and re-open checks.
No plugins, network, keyframes, videos, GL contexts or calls into prior projects.
Run from 22_Estates, on an unmodified Blender startup or in a fresh bpy process:
   python tools/import_blender.py --out Estates.blend
   python tools/import_blender.py --verify Estates.blend
   blender -b --factory-startup --python tools/import_blender.py -- --plate here --out Here.blend
Blender / bpy must supply numpy. Never edits an incoming .blend.
"""
from pathlib import Path
import os,sys,json,hashlib,argparse,math,time,resource
import bpy
from mathutils import Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from glb import Plate
from cameras import projection
from catalogue import G,ROOT,M,hash_of,write_json

DB=json.loads((G/'register.json').read_text())
IDX=json.loads((G/'model_index.json').read_text())
VIEWS={k:v['pose']for k,v in json.loads((G/'cameras.json').read_text()).items()}
CAPTION='© OpenStreetMap contributors · ODbL 1.0 / EA LiDAR Composite 2022 · OGL v3 / OS data © Crown copyright and database right'
MATS={}
def rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024)
def appearance(desc):
    name=desc['name']
    if name in MATS:return MATS[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    data=desc['pbrMetallicRoughness']
    m.diffuse_color=tuple(data['baseColorFactor'])
    m.metallic=data['metallicFactor'];m.roughness=data['roughnessFactor']
    bs=next(a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=m.roughness
    bs.inputs['Metallic'].default_value=m.metallic
    m.use_backface_culling=False
    MATS[name]=m
    return m

def geometry(plate,desc):
    geo=bpy.data.meshes.new(desc['name'])
    verts,idx,materials=[],[],[]
    nv=nf=0
    for i,(v,ix,mat,_) in enumerate(plate.surfaces(desc)):
        a=np.empty(v.shape,dtype='<f4')
        a[:,0]=v[:,0];a[:,1]=-v[:,2];a[:,2]=v[:,1]
        verts.append(a.ravel());idx.append(ix.astype(np.int32)+nv)
        geo.materials.append(appearance(mat))
        materials.append(np.full(ix.size//3,i,dtype=np.int32))
        nv+=len(a);nf+=ix.size//3
    geo.vertices.add(nv);geo.vertices.foreach_set('co',np.concatenate(verts))
    geo.loops.add(nf*3);geo.loops.foreach_set('vertex_index',np.concatenate(idx))
    geo.polygons.add(nf)
    geo.polygons.foreach_set('loop_start',np.arange(0,nf*3,3,dtype=np.int32))
    geo.polygons.foreach_set('material_index',np.concatenate(materials))
    geo.update(calc_edges=True)
    changed=geo.validate(verbose=False,clean_customdata=False)
    assert not changed and len(geo.vertices)==nv and len(geo.polygons)==nf,(desc['name'],nf,len(geo.polygons))
    return geo

def place_camera(coll,name,low,high,a,e,which):
    _,_,v,c,width,depth=projection(low,high,a,e)
    center=Vector(c);view=Vector(v);dist=width*2.2+depth+6.
    data=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,data)
    data.type='ORTHO';data.ortho_scale=width
    data.clip_end=dist+depth;data.clip_start=dist-depth;data.lens=55.
    ob.location=center+view*dist
    ob.rotation_euler=(-view).to_track_quat('-Z','Y').to_euler()
    ob['entry']=which
    coll.objects.link(ob)
    return ob
def day(scene,coll,heading):
    world=bpy.data.worlds.new('E22 · Overcast')
    world.use_nodes=True
    n=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
    n.inputs[0].default_value=(.662,.707,.782,1);n.inputs[1].default_value=.697
    scene.world=world
    key=bpy.data.lights.new('E22 · Daylight','SUN')
    key.energy=2.51;key.angle=.144;key.color=(1,.932,.825)
    ob=bpy.data.objects.new('Daylight',key)
    az=math.radians(heading+48)
    ob.rotation_euler=Vector((-.72*math.sin(az),-.72*math.cos(az),-.983)).to_track_quat('-Z','Y').to_euler()
    ob.location=(0,0,91)
    coll.objects.link(ob)

def new_collection(owner,label):
    c=bpy.data.collections.new(label)
    owner.children.link(c);return c
def construct(k):
    spec=DB['sites'][k];frame=spec['frame'];meta=IDX[k]
    assert hash_of(M/meta['file'])==meta['sha256']
    p=Plate(M/meta['file'])
    title='E22 · '+spec['en']
    scene=bpy.data.scenes.new(title)
    scene['estate_plate']=k
    scene['group']=spec['zh'];scene['datum']=spec['grid']
    scene['wgs84_lon_lat']=frame['origin_lon_lat'];scene['metres_per_degree']=frame['m_per_degree']
    scene['y_from_north']=float(frame['bearing_of_y'])
    scene['credits']=CAPTION
    scene['scope']='Exterior studies · inferred openings, no surveyed entrances or room assignments. See 22_Estates.'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene.render.resolution_x=2400;scene.render.resolution_y=1800;scene.render.resolution_percentage=100
    scene.render.engine='CYCLES'
    scene.cycles.samples=28;scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=2
    display=scene.display.shading
    display.color_type='MATERIAL';display.light='STUDIO'
    display.show_cavity=True;display.cavity_type='WORLD'
    main=new_collection(scene.collection,title)
    rig=new_collection(scene.collection,'E22 · Plates / '+k)
    cases={}
    for entry,body,part,mesh in p.parts():
        slug=entry['extras']['entry'];e=DB['entries'][slug]
        if slug not in cases:
            c=new_collection(main,entry['name']);cases[slug]=c
            c['entry']=slug;c['address_ids']=' '.join(e['ids']);c['grade']=e['grade'];c['era']=e['era'];c['evidence']=e['note']
            c['sources']=' '.join(e['refs'])
            d=meta['cards'][slug]
            cam=place_camera(rig,'View · '+slug,d['low'],d['high'],*VIEWS[slug],slug)
            if not scene.camera:scene.camera=cam
            marker=scene.timeline_markers.new(slug,frame=(len(cases)-1)*24+1);marker.camera=cam
        x,z,ny=body['translation']
        obj=bpy.data.objects.new(part['name'],geometry(p,mesh))
        obj.location=x,-ny,z
        obj['entry']=slug;obj['source_osm']=int(body['extras']['osm'])
        obj['style_reference_m']=float(body['extras']['reference_m'])
        obj['facade_rhythm']=int(body['extras']['rhythm'])
        cases[slug].objects.link(obj)
    scene.frame_end=max(1,len(cases)*24)
    day(scene,rig,VIEWS[spec['entries'][0]][0])
    return scene

def guide(selected):
    doc=bpy.data.texts.new('READ ME · 校址与机位')
    doc.use_fake_user=True
    rows=['UCL 22 / 校址建筑图集','',
        '右上角 Scene 选择场址组。每张卡有独立 Collection，关闭眼睛可隐藏。',
        '相机标记每隔 24 帧切换。按小键盘 0 查看活动相机，Home 回到全部楼体。',
        '机位按楼体调整裁剪范围。若移动相机，请重新设置 Clip Start 与 End。',
        '单位为米。仅同坐标系可以对齐，独立组各自有原点。完整说明见随卷 README.md。',
        '等级说明位置证据。A 轮廓核对，B 合用或近似，C 仅示街廓。地面、门窗和屋饰包含推定。',
        '外墙模型不表示可进入建筑。记录行不是独立楼栋数。',CAPTION,
        'https://www.openstreetmap.org/copyright','https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/']
    for k in selected:
        s=DB['sites'][k]
        rows.extend(['',s['en']+' · '+s['zh']+' · '+s['grid']])
        for j,key in enumerate(s['entries']):
            item=DB['entries'][key]
            rows.append('  %3d · %s · %s · %s · %s'%(1+j*24,item['grade'],'/'.join(item['ids']),item['en'],item['zh']))
    doc.write('\n'.join(rows)+'\n')

def decorate(scene):
    if bpy.context.window:bpy.context.window.scene=scene
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.overlay.show_overlays=False
            sp.clip_start=.01;sp.clip_end=12000.
            if sp.region_3d:sp.region_3d.view_perspective='CAMERA'
def inspect(scenes):
    rows={}
    for scene in scenes:
        k=scene.get('estate_plate')
        assert k in IDX and k not in rows
        expected=IDX[k]
        assert scene.camera and scene.camera.type=='CAMERA'
        assert len(scene.timeline_markers)==len(expected['cards'])
        slots={m.camera['entry']:m for m in scene.timeline_markers}
        assert set(slots)==set(expected['cards'])
        for slug,marker in slots.items():
            ob=marker.camera;data=ob.data;meta=expected['cards'][slug]
            u,v,w,c,width,depth=projection(meta['low'],meta['high'],*VIEWS[slug])
            dist=width*2.2+depth+6.
            assert data.type=='ORTHO' and abs(data.ortho_scale-width)<.001
            assert abs(data.clip_start-(dist-depth))<.001 and abs(data.clip_end-(dist+depth))<.001
            assert (ob.location-(Vector(c)+Vector(w)*dist)).length<.0012
            R=ob.rotation_euler.to_matrix()
            assert all((R.col[i]-Vector(axis)).length<.00002 for i,axis in enumerate((u,v,w)))
        assert len([o for o in scene.objects if o.type=='MESH'])==expected['parts']
        counts={};limits={}
        for ob in scene.objects:
            if ob.type!='MESH':continue
            slug=ob['entry'];geo=ob.data
            assert slug in expected['cards']
            assert int(ob['source_osm']) in DB['entries'][slug]['blocks']
            assert len(geo.materials)>0 and all(m is not None for m in geo.materials)
            assert all(m.use_nodes and m.node_tree for m in geo.materials)
            assert len(ob.users_collection)==1 and ob.users_collection[0].get('entry')==slug
            counts[slug]=counts.get(slug,0)+len(geo.polygons)
            xyz=np.empty(len(geo.vertices)*3,np.float32)
            geo.vertices.foreach_get('co',xyz)
            verts=xyz.reshape(-1,3).astype('d')+tuple(ob.location)
            a,b=limits.get(slug,(np.full(3,np.inf),np.full(3,-np.inf)))
            limits[slug]=np.minimum(a,verts.min(axis=0)),np.maximum(b,verts.max(axis=0))
        assert counts=={i:v['triangles']for i,v in expected['cards'].items()},k
        residual=0.
        for slug,(a,b) in limits.items():
            card=expected['cards'][slug]
            residual=max(residual,float(abs(a-card['low']).max()),float(abs(b-card['high']).max()))
        assert residual<.00028,(k,residual)
        rows[k]=dict(meshes=expected['parts'],triangles=sum(counts.values()),bounds_residual_m=round(residual,7),cameras=len(counts))
    return rows

def run():
    argv=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else sys.argv[1:]
    arg=argparse.ArgumentParser(description=__doc__)
    a=arg.add_mutually_exclusive_group(required=True)
    a.add_argument('--out',type=Path)
    a.add_argument('--verify',type=Path)
    arg.add_argument('--plate',choices=tuple(IDX),action='append',default=[])
    arg.add_argument('--report',type=Path)
    arg.add_argument('--max-building-rss',type=float,default=0.,help='MiB, optional guard at each completed scene before save')
    args=arg.parse_args(argv)
    if not bpy.app.background:raise RuntimeError('Use Blender in background mode, in a fresh process')
    if bpy.data.filepath or bpy.data.is_dirty:raise RuntimeError('Refusing to replace an open project')
    start=time.monotonic()
    selected=list(dict.fromkeys(args.plate or ['here',*DB['sites']]))
    if args.out:
        dst=args.out.resolve()
        if dst.exists()or dst.suffix.lower()!='.blend':raise SystemExit('Use a new .blend filename')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        empty=list(bpy.data.scenes)
        cases=[]
        for k in selected:
            cases.append(construct(k))
            print(k,round(rss(),1),'MiB',flush=True)
            if args.max_building_rss and rss()>args.max_building_rss:
                raise SystemExit('Reached assembly memory guard before saving')
        guide(selected)
        decorate(cases[0])
        for old in empty:bpy.data.scenes.remove(old)
        rows=inspect(cases)
        result=bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,check_existing=False)
        if 'FINISHED'not in result:raise SystemExit(result)
    else:
        dst=args.verify.resolve()
        bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
        rows=inspect(list(bpy.data.scenes))
    assert set(rows)==set(selected)
    record=dict(index_SHA=hash_of(G/'model_index.json'),camera_SHA=hash_of(G/'cameras.json'),file=dst.name,sha256=hash_of(dst),bytes=dst.stat().st_size,blender=bpy.app.version_string,stage='reopened'if args.verify else 'built',scenes=rows,triangles=sum(v['triangles']for v in rows.values()),peak_mib=round(rss(),1),seconds=round(time.monotonic()-start,2))
    print(record['stage'],len(rows),'scenes',record['triangles'],'faces',record['peak_mib'],'MiB',flush=True)
    if args.report:write_json(args.report,record)
if __name__=='__main__':run()

