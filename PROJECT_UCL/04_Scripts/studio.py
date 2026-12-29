"""PROJECT UCL / Blender headless entry point. Example: python studio.py --build v001 --draft --shots 2,5,10"""
from pathlib import Path
import sys,os,json,datetime,time,argparse,importlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'04_Scripts'))
if '--' in sys.argv:sys.argv=[sys.argv[0]]+sys.argv[sys.argv.index('--')+1:]
par=argparse.ArgumentParser()
for n in ['build','load','shots','weather','suffix','movie','export']:par.add_argument('--'+n,default='')
for n in ['width','samples']:par.add_argument('--'+n,type=int,default=0)
for n in ['draft','cpu','final','clay','wire']:par.add_argument('--'+n,action='store_true')
a=par.parse_args()
import bpy,geo,cameras
start=time.time()
from mathutils import Vector
def cycles(s):
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    if not a.cpu:
        p=bpy.context.preferences.addons['cycles'].preferences
        if hasattr(p,'compute_device_type'):
            try:
                p.compute_device_type='METAL';p.get_devices()
                for d in p.devices:d.use=d.type=='METAL'
                if any(d.use for d in p.devices):s.cycles.device='GPU'
            except Exception as e:print('GPU unavailable',e)
    print('Device',s.cycles.device,flush=True)
    s.cycles.use_denoising=not (a.draft and a.samples<=2);s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.sample_clamp_indirect=3
    s.cycles.samples=a.samples or (24 if a.final else 5)
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045
    s.render.resolution_x=a.width or (3840 if a.final else 896);s.render.resolution_y=round(s.render.resolution_x*9/16)
    s.render.resolution_percentage=100;s.render.fps=24;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=22
    s.render.use_persistent_data=True
def clay(mat):
    m=bpy.data.materials.get('Model · '+mat)
    if not m:
        m=bpy.data.materials.new('Model · '+mat)
        f={'lead':.30,'glass':.24,'darkglass':.23,'slate':.37,'paving':.48,'grass':.37,'leaf':.34,'bark':.2,'brick':.45,'asphalt':.21,'iron':.12,'shadow':.18,'copper':.31}.get(mat,.71)
        m.diffuse_color=(f,f*.98,f*.94,1);m.roughness=.86;m.use_nodes=True
        b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.86
    return m
def sun(s):
    w=bpy.data.worlds.new('White card');s.world=w;w.use_nodes=True;w.node_tree.nodes.get('Background').inputs[0].default_value=(.63,.73,.87,1)
    l=bpy.data.lights.new('London WSW','SUN');l.energy=2.1;l.angle=.17;l.color=(1,.9,.77)
    ob=bpy.data.objects.new('London WSW',l);s.collection.objects.link(ob);ob.rotation_euler=Vector((-.55,.65,-.85)).to_track_quat('-Z','Y').to_euler()
def setup():
    if a.load:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'10_Master_Scenes'/(a.load+'.blend')))
        s=bpy.context.scene;cycles(s);return s
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='UCL • Main Quadrangle'
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s['Source']='© OpenStreetMap contributors | ODbL 1.0 | https://www.openstreetmap.org/copyright'
    s['WGS84 lon,lat']=(-.13369609291339069,51.52466016234983);s['Local Y, true bearing']=55.7
    for name in (['ground','wings','portico','cruciform'] if a.draft else ['ground','wings','portico','cruciform']):
        print('Building',name,flush=True);importlib.import_module(name).build(draft=a.draft)
    if not a.draft:
        import lodges,life,central,district
        lodges.build();life.build();central.build();district.build()
        import malet_vista
        malet_vista.build()
    if a.draft or a.clay:geo.compile_scene(clay);sun(s)
    else:
        import finishes,weather
        geo.compile_scene(finishes.material);weather.install(s)
    cameras.make();cycles(s)
    if not a.draft and not a.clay:
        import travel
        travel.animate(s)
        import flag_motion
        flag_motion.install(s)
        import film
        film.install(s)
        import controls
        controls.install(s,ROOT)
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    for sc in bpy.data.screens:
        for ar in sc.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active;sp.clip_end=1500;sp.clip_start=.035;sp.region_3d.view_distance=56;sp.region_3d.view_location=(0,-19,7)
                sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
    if a.build:
        path=ROOT/'10_Master_Scenes'/(a.build+'.blend')
        if path.exists():raise FileExistsError('Increment version: '+str(path))
        bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        print('SAVED',path,time.time()-start,flush=True)
    return s
def render(s):
    if a.movie or a.export:
        import publish
        return publish.run(s,a,ROOT)
    if not a.shots:return
    if a.wire or (a.clay and a.load):
        import studies
        studies.override(s,a.wire)
    for i in map(int,a.shots.split(',')):
        s.camera=cameras.get(i)
        s.frame_set(327 if i==11 else 1)
        if not a.draft and not a.clay:
            import weather
            weather.apply(s,a.weather or {8:'autumn',9:'blue',12:'night'}.get(i,'rain'))
        fn=(a.build or a.load)+'_CAM%02d'%i+a.suffix
        path=ROOT/('15_Final_Renders' if a.final else '14_Preview_Renders')/(fn+'.png')
        s.render.filepath=str(path);t=time.time()
        bpy.ops.render.render(write_still=True)
        msg=f'| {fn} | {s.render.engine} · {s.cycles.device} | {s.render.resolution_x}×{s.render.resolution_y} | {s.cycles.samples} | {time.time()-t:.1f} s | {path.parent.name} |'
        print(msg,flush=True)
        with open(ROOT/'00_Project_Management/RENDER_LOG.md','a') as f:f.write(msg+'\n')
if __name__=='__main__':render(setup())
