"""Portable asset libraries, provenance and Blender-native render jobs. No source saves."""
from pathlib import Path
import json,sys,hashlib,re,subprocess
import bpy
from mathutils import Vector
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def assets(s,root):
    def dump(path,obj):(root/path).write_text(json.dumps(obj,indent=2,ensure_ascii=False))
    source=Path(bpy.data.filepath);assert source.exists()
    tiles={}; images={}
    for p in sorted((root/'08_Textures').glob('*.json')):
        if p.stem in ('skies','textures'):continue
        data=json.loads(p.read_text())
        for x in data if isinstance(data,list) else [data]:
            if not x.get('file'):continue
            f=root/'08_Textures'/x['file']
            assert x['sha256']==digest(f),f.name
            tiles[f.name]=x
    for img in bpy.data.images:
        if img.source!='FILE':continue
        assert img.packed_file and img.packed_file.size>0,img.name
        assert img.name in tiles,img.name
        images[img.name]=dict(bytes=img.packed_file.size,colorspace=img.colorspace_settings.name)
    assert len(images)==15 and not bpy.data.libraries and len(bpy.data.cameras)>=21
    print('All packed and verified',len(images),flush=True)
    groups={c.name:c for c in s.collection.children}
    print('Groups:',list(groups),flush=True)
    cache={}
    def write(subpath,items):
        assert items,subpath
        dst=root/(subpath+'.blend')
        bpy.data.libraries.write(str(dst),set(items),fake_user=True,compress=True)
        with bpy.data.libraries.load(str(dst),link=False) as (src,_):
            available=[n for n in (src.collections+src.materials+src.node_groups+src.worlds) if n]
        missing=set(a.name for a in items)-set(available)
        assert not missing,missing
        cache[str(dst.relative_to(root))]=dict(bytes=dst.stat().st_size,sha256=digest(dst),roots=sorted(a.name for a in items))
        print('Checked',dst.name,flush=True)
    buckets={'05_Buildings/Wilkins_Portico':['02 Wilkins'],'05_Buildings/Cloisters_and_Library':['03 Wilkins','06 Main Library'],'05_Buildings/Wings':['04 Quadrangle'],'05_Buildings/Gower_and_Lodges':['05 Gower','08 Gower Street'],'05_Buildings/Cruciform_and_West':['06 Cruciform','06 West street'],'05_Buildings/Central_Campus':['10 Central Campus'],'05_Buildings/Bloomsbury':['09 Bloomsbury'],'06_Environment/Main_Quad':['01 Site','07 Gardens','08 Court'],'09_Assets/People':['10 Life'],'05_Buildings/Malet_Street':['11 Malet Street'],'11_Lighting/London':['11 Rain','11 Snow','11 Lighting'],'12_Cameras/College_Walks':['12 ']}
    for p,tags in buckets.items():
        items=[c for k,c in groups.items() if any(k.startswith(t) for t in tags)]
        if p.startswith('11_'):items.extend([s.world,*bpy.data.node_groups])
        write(p,items)
    write('07_Materials/Bloomsbury_PBR',list(bpy.data.materials))
    write('09_Assets/Components',[c for c in bpy.data.collections if c.name.startswith('Asset · ')])
    ctrls=bpy.data.texts['00 • UCL Studio.py'].as_string()
    import weather
    states={}
    for i,w in enumerate(weather.PRESETS):
        cam=[1,2,3,4,8,13,9,12,21][i]
        code=ctrls.replace("SETTING = 'rain'","SETTING = '"+w+"'").replace('CAMERA = 2 ','CAMERA = '+str(cam)+' ').replace('PEOPLE = True','PEOPLE = False').replace('BANNERS = True','BANNERS = False')
        exec(compile(code,'00 • UCL Studio.py','exec'),{})
        assert s['Weather']==w and s.camera.name.startswith('CAM %02d '%cam)
        assert bpy.data.collections['10 Life'].hide_render
        assert bpy.data.collections['09 UCL200 hangings'].hide_render
        assert bpy.data.collections['11 Snow • Flurries'].hide_render==(w!='snow')
        assert bpy.data.collections['11 Rain • Droplets'].hide_render==(w!='drizzle')
        states[w]=dict(camera=s.camera.name,sky=s.world.node_tree.nodes['Radiance'].image.name,exposure=s.view_settings.exposure,solar_irradiance=bpy.data.lights['Solar key'].energy,wet=bpy.data.materials['paving2'].node_tree.nodes['Surface water'].outputs[0].default_value,frame_end=s.frame_end)
    exec(compile(ctrls,'00 • UCL Studio.py','exec'),{})
    assert s.camera.name.startswith('CAM 02') and not bpy.data.collections['10 Life'].hide_render
    if len(bpy.data.cameras)>27:
        code=ctrls.replace('CAMERA = 2 ','CAMERA = 28 ').replace('DAY_SEQUENCE = False','DAY_SEQUENCE = True')
        exec(compile(code,'Day sequence','exec'),{})
        def reading(f):
            s.frame_set(f)
            return [s.world.node_tree.nodes['Background'].inputs[1].default_value,bpy.data.lights['Entrance wash 1'].energy]
        day=reading(1258);night=reading(1440)
        assert day[0]>night[0] and day[1]<night[1]
        dump('11_Lighting/Day_Sequence_Test.json',dict(day=day,night=night,frame_end=s.frame_end))
        s.frame_set(1)
    cams=[]
    for c in sorted(bpy.data.objects,key=lambda x:x.name):
        if c.type!='CAMERA':continue
        cams.append(dict(name=c.name,lens_mm=c.data.lens,shift_y=c.data.shift_y,sensor_mm=c.data.sensor_width,projection=c.data.type,location_m=list(c.location),euler_xyz_rad=list(c.rotation_euler),keyframed=bool(c.animation_data),frames=[1,3840] if c.name.startswith('CAM 21') else [1,1440] if c.name.startswith('CAM 28') else [1,2688] if c.animation_data else None))
    dump('12_Cameras/Camera_Book.json',cams)
    dump('11_Lighting/Weather_Test.json',states)
    stats=dict(source=source.name,sha256=digest(source),blender=bpy.app.version_string,objects=len(bpy.data.objects),collections=len(bpy.data.collections),prototypes=sum(c.name.startswith('Asset · ') for c in bpy.data.collections),placements=sum(1 for x in bpy.data.objects if x.instance_collection),materials=len(bpy.data.materials),cameras=len(cams),node_groups=len(bpy.data.node_groups),lights=len(bpy.data.lights),packed_images=len(images),unpacked_file_images=0,external_libraries=0,vertices=sum(len(m.vertices) for m in bpy.data.meshes),mesh_polygons=sum(len(m.polygons) for m in bpy.data.meshes),weather_presets_checked=len(states),library_headers_checked=len(cache))
    dump('16_QA/Master_Audit.json',stats)
    dump('00_Project_Management/ASSET_REGISTRY.json',dict(stats=stats,geography='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright',artwork='Original geometry and procedural studies for this project. UCL identities and lettering retain their own rights. Reference photographs are not textures.',packed_images=images,source_maps=tiles,libraries=cache,materials={m.name:[n.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE'] for m in bpy.data.materials if m.node_tree},collections={c.name:dict(children=[ch.name for ch in c.children],objects=len(c.objects),direct_mesh_polygons=sum(len(x.data.polygons) for x in c.objects if x.type=='MESH')) for c in bpy.data.collections}))
    print(stats,flush=True)
def run(s,a,root):
    if a.export=='assets':return assets(s,root)
    if a.export=='glb':
        return subprocess.run([sys.executable,str(root/'04_Scripts/interchange.py'),a.load or a.build],check=True)
    if a.movie:
        import cameras
        k=int(a.movie);assert k in (11,21)
        s.camera=cameras.get(k);s.frame_end=3840 if k==21 else 2688
        s.render.filepath=str(root/'13_Animation'/('Cycles_CAM%02d'%k)/'Frame_')
        s.render.use_overwrite=False
        return bpy.ops.render.render(animation=True)
    raise ValueError('Set --export assets, --export glb or --movie 11/21')
