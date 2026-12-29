"""East campus exterior plates and routes. Independent scene, north along Y."""
from pathlib import Path
import os,sys,hashlib,json,time,math,re
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(D),str(R/'04_Scripts'),str(D/'east')]
from campus_api import *
import riverside,marshgate,pool
tag=sys.argv[1]
assert re.fullmatch(r'[a-zA-Z0-9_-]+',tag)
base=D/'tests' if '--draft' in sys.argv else R/'10_Master_Scenes'
for p in [D/'logs',base,D/'tests']:p.mkdir(exist_ok=True,parents=True)
dest=base/(tag+'.blend')
if dest.exists() and '--draft' not in sys.argv:raise FileExistsError(str(dest))
ts=time.monotonic()
mods=(riverside,marshgate,pool)
for m in mods:
    print('Adding',m.__name__,flush=True);m.build()
meta=dict(name=tag,modules=[x.__name__ for x in mods],cameras=CAMERAS,routes=ROUTES,lighting=AREAS,source_faces=sum(len(row[2]) for row in geo.DATA.values()),source_vertices=sum(len(row[0])//3 for row in geo.DATA.values()),placements=len(geo.REFS))
print('Source',meta['source_faces'],len(geo.REFS),flush=True)
if '--dry' in sys.argv:sys.exit()
import bpy,finishes,interiors,weather,walk
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='UCL East  •  On two banks';s.unit_settings.system='METRIC'
s['Origin']=(-.011,51.5384);s['Grid']='X east, Y north, Z vertical. 1 m per unit. Independent East coordinates.'
s['Source']='© OpenStreetMap contributors • ODbL 1.0 • https://openstreetmap.org/copyright and UCL, Stanton Williams, Lifschutz Davidson Sandilands. See 19_Campus/east.'
s['Note']='Exterior study only. Interiors, levels, river works and context are provisional.'
finishes.PALETTE.update(interiors.PALETTE)
for m in mods:finishes.PALETTE.update(getattr(m,'PALETTE',{}))
geo.compile_scene(interiors.material)
for m in mods:
    if hasattr(m,'apply_materials'):m.apply_materials()
from mathutils import Matrix
sun=weather.solar
weather.solar=lambda day,h:Matrix.Rotation(math.radians(-55.7),3,'Z')@sun(day,h+(.1337-.011)/15.)
weather.install(s)
for o in list(bpy.data.objects):
    if o.type=='LIGHT' and o.data.type!='SUN':bpy.data.objects.remove(o,do_unlink=True)
weather.apply(s,'summer')
def coll(title):
    c=bpy.data.collections.new(title);s.collection.children.link(c);return c
lights=coll('10   /   Light');cams=coll('11   /   Camera');moves=coll('12   /   Walks')
for name,xyz,W,sx,sy,to,c,group in AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c
    ob=bpy.data.objects.new(name,l);lights.objects.link(ob);ob.location=xyz;ob.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
def new(i,name,eye,target,mm,c):
    data=bpy.data.cameras.new(name);data.display_size=.41;data.clip_start=.032;data.clip_end=2100;data.lens=mm
    ob=bpy.data.objects.new('CAM %02d · '%i+name,data);c.objects.link(ob);ob.location=eye;ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return ob
for k,v in CAMERAS.items():new(k,v['name'],v['eye'],v['target'],v['lens'],cams)
meta['tracks']=walk.animate(new,moves,ROUTES)
# Crane-free travelling shot. Track the elevation, then pan towards One Pool while still walking.
from east_camera import walking
walking(s,meta['tracks'])
s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=24;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
txt=bpy.data.texts.new('01 • Views.txt');txt.write('UCL EAST / London. Run 00 • View.py with the camera number.\n\n'+'\n'.join('%02d  %s'%(k,v['name']) for k,v in CAMERAS.items())+'\n'+'\n'.join('%02d  %s'%(v['id'],k) for k,v in meta['tracks'].items()))
control="""import bpy
CAMERA = 2
s=bpy.context.scene
s.camera=next(o for o in s.objects if o.name.startswith('CAM %02d ·'%CAMERA))
s.frame_end=int(s.camera.get('frames',240))
s.frame_set(1)
"""
bpy.data.texts.new('00 • View.py').write(control);exec(control,{'bpy':bpy})
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active;sp.clip_end=3000;sp.clip_start=.03;sp.region_3d.view_distance=8;sp.region_3d.view_location=s.camera.location;sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
with dest.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
meta.update(sha256=sha,seconds=time.monotonic()-ts,objects=len(bpy.data.objects),packed_images=sum(bool(i.packed_file) for i in bpy.data.images))
(D/'logs'/(tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1));print('SAVED',dest,sha,flush=True)
