"""Standalone East project for Blender's Python. Run 'python build_east.py --help'.
Only builds created here are written. The exterior modules and 001 remain unmodified.
"""
import sys,os,argparse,hashlib,time,json,re,math
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;LONDON=HERE.parent;ROOT=LONDON.parent
CAMPUS=ROOT/'19_Campus'
sys.path[:0]=list(map(str,(HERE,LONDON/'architecture',CAMPUS/'east',CAMPUS,ROOT/'04_Scripts')))
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('tag',default='EastStudy',nargs='?')
p.add_argument('--part',choices=('all','marshgate','pool'),default='all')
p.add_argument('--dry',action='store_true',help='Geometry check with no Blender import')
p.add_argument('--draft',action='store_true',help='Save in tests/ (default)')
p.add_argument('--publish',action='store_true',help='Save a new master in 10_Master_Scenes')
p.add_argument('--review',action='store_true',help='Read a built .blend instead of rebuilding')
p.add_argument('--temporary',action='store_true',help='Keep scene in memory only')
p.add_argument('--audit',action='store_true',help='Check every animation frame against mesh BVH')
p.add_argument('--views',help='Comma separated camera numbers, suffix :frame optional')
p.add_argument('--bevel',action='store_true',help='Keep bevels in quick renders and audit')
p.add_argument('--width',type=int,default=520)
p.add_argument('--samples',type=int,default=3)
p.add_argument('--prefix',default='view')
p.add_argument('--sky',default='summer')
p.add_argument('--threads',type=int,default=3)
p.add_argument('--quick',action='store_true',help='Only build the interior kit on its own local slab')
a=p.parse_args()
for k in(a.tag,a.prefix):
    if not re.fullmatch('[a-zA-Z0-9_-]+',k):p.error('Use a simple filename')
if a.publish and (a.temporary or a.draft or a.part!='all' or a.quick):p.error('Publish only a complete, permanent project')
if a.quick and a.part=='all':p.error('Use --quick on a single part')
TEST=HERE/'tests';TEST.mkdir(exist_ok=True)
BASE=ROOT/'10_Master_Scenes' if a.publish else TEST
LOG=HERE/'logs' if a.publish else TEST;LOG.mkdir(exist_ok=True)
FILE=BASE/(a.tag+'.blend');META=LOG/(a.tag+'.json')
start=time.monotonic()
def note(*q):print('%6.2f'%(time.monotonic()-start),*q,flush=True)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if not a.review:
    import geo,campus_api as cap,east_parts as kit
    if FILE.exists()and a.publish and not a.dry:raise FileExistsError(str(FILE))
    originals=[];additions=[]
    if a.part=='all':
        import riverside
        originals.append(riverside)
    if a.part in ('all','marshgate'):
        import marshgate,mg
        originals.append(marshgate);additions.append(mg)
    if a.part in ('all','pool'):
        import pool,ops
        originals.append(pool);additions.append(ops)
    if a.part=='all':
        import river_detail
        additions.append(river_detail)
    cap.begin(additions)
    if not a.quick:
        for m in originals:
            note('Envelope',m.__name__);m.build()
    cap.finish()
    if a.quick and a.part=='pool':pool.patterns()
    if a.part!='all' or a.quick:
        geo.group('Check ground')
        quickground=kit.rect(-590,-610,590,570)
        if a.part!='marshgate':
            quickground=quickground.difference(kit.Polygon([ops.Q.xy(x,y)for x,y in ops.LG.exterior.coords]))
        kit.mass(kit.O,quickground,-.27,.008,'ePaving','Temporary slab')
    kit.kit()
    for m in additions:
        note('Detail',m.__name__);m.build()
    missing={r[2] for r in geo.REFS}-{k[0]for k in geo.DATA}
    if missing:raise RuntimeError('Missing prototypes '+str(missing))
    for k,pts in cap.ROUTES.items():
        if min(math.dist(p,q) for p,q in zip(pts,pts[1:]))<.002:raise ValueError('Repeated point in '+k)
    mods=[kit,*originals,*additions]
    meta=dict(name=a.tag,sky=a.sky,modules=[m.__name__ for m in mods],part=a.part,cameras=cap.CAMERAS,routes=cap.ROUTES,
        lighting=cap.AREAS,source_faces=sum(len(row[2]) for row in geo.DATA.values()),
        source_vertices=sum(len(row[0])//3 for row in geo.DATA.values()),placements=len(geo.REFS),
        added_faces_by_area={q:sum(len(v[2]) for k,v in geo.DATA.items()if k[1].startswith(q+' '))for q in ('01','02','40','41','42','43','44','45','46','47','50','51','52','53','54','55')})
    inputs=set(HERE.glob('*.py'))|set((HERE/'assets').glob('*'))
    inputs.update((CAMPUS/'east'/name)for name in ('marshgate.py','pool.py','riverside.py','east_camera.py','points.json','ways.json'))
    for d,names in ((LONDON/'architecture',('north_parts','teaching_parts','teaching')), (CAMPUS,('campus_api','interiors','walk')), (ROOT/'04_Scripts',('weather','finishes','geo','landscape'))):
        inputs.update(d/(n+'.py') for n in names)
    meta['inputs']={str(p.relative_to(ROOT)):digest(p) for p in sorted(inputs) if p.is_file()}
    note('Source',meta['source_faces'],'faces,',len(geo.REFS),'instances,',len(cap.AREAS),'area lights,',len(cap.ROUTES),'walks,',len(cap.CAMERAS),'cameras')
    if a.dry:
        (TEST/(a.tag+'_source.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1));sys.exit()
import bpy
from mathutils import Vector,Matrix
def camera(i):
    return next(o for o in s.objects if o.name.startswith('CAM %02d ·'%i))
def environment():
    import weather
    # The Bloomsbury model uses an oblique grid. Restore east and north at Stratford.
    sun=weather.solar
    weather.solar=lambda day,h:Matrix.Rotation(math.radians(-55.7),3,'Z')@sun(day,h+(.1337-.011)/15.)
    # More diffuse daylight on the heavy shading between both residential towers.
    # Keep this adjustment local to East, the Bloomsbury profiles are read-only.
    row=list(weather.PRESETS['summer']);row[3]=.921;row[4]=3.479
    weather.PRESETS['summer']=tuple(row)
    return weather
if a.review:
    meta=json.loads(META.read_text())
    if digest(FILE)!=meta['sha256']:raise RuntimeError('Hash mismatch')
    bpy.ops.wm.open_mainfile(filepath=str(FILE));s=bpy.context.scene
    weather=environment()
else:
    import interiors,finishes,walk
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.unit_settings.system='METRIC';s.name='UCL East   /   Marshgate and One Pool Street'
    s['Projection']='Local East coordinates. +X east, +Y north, +Z up. 1 unit = 1 m.'
    s['Origin']=(-.011,51.5384)
    meta['grid']={'origin':[-.011,51.5384],'units':'metres','x':'east','y':'north','z':'up'}
    s['Source']='OpenStreetMap contributors • ODbL 1.0 • https://openstreetmap.org/copyright. References and credits in 20_London/east and 19_Campus/east.'
    s['Scope']='Independent interpretive model of public rooms and selected academic spaces. Room boundaries, fixtures and heights are estimates. No claim of access to the physical campus.'
    finishes.PALETTE.update(interiors.PALETTE)
    for m in mods:finishes.PALETTE.update(getattr(m,'PALETTE',{}))
    unknown=set(k[2]for k in geo.DATA)-set(finishes.PALETTE)
    if unknown:note('External finishes',unknown)
    geo.compile_scene(interiors.material)
    for m in mods:
        if hasattr(m,'apply_materials'):m.apply_materials()
    if a.part!='pool':
        globe=next(ob for ob in bpy.data.objects if ob.get('finish')=='uBlueMarble')
        colour=globe.data.color_attributes['gaia_rgb']
        assert len(colour.data)==len(globe.data.vertices)
        meta['gaia']={'object':globe.name,'uv':globe.data.uv_layers.active.name,'vertex_attribute':colour.name,'domain':colour.domain,'type':colour.data_type,'samples':len(colour.data)}
    weather=environment()
    weather.install(s)
    for ob in list(bpy.data.objects):
        if ob.type=='LIGHT'and ob.data.type!='SUN':bpy.data.objects.remove(ob,do_unlink=True)
    weather.apply(s,a.sky)
    def coll(name):
        q=bpy.data.collections.new(name);s.collection.children.link(q);return q
    lights=coll('10   /   Light');cams=coll('11   /   Camera');moves=coll('12   /   Walks')
    for name,xyz,W,sx,sy,to,c,group in cap.AREAS:
        l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c
        ob=bpy.data.objects.new(name,l);lights.objects.link(ob);ob.location=xyz
        ob.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        ob['Area']=group
    def new(i,name,eye,target,mm,c):
        data=bpy.data.cameras.new(name);data.display_size=.41;data.clip_start=.032;data.clip_end=2500;data.lens=mm
        ob=bpy.data.objects.new('CAM %02d · '%i+name,data);c.objects.link(ob);ob.location=eye
        ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        return ob
    for k,v in cap.CAMERAS.items():
        ob=new(k,v['name'],v['eye'],v['target'],v['lens'],cams)
        ob.data.shift_y=v.get('shift',0.);ob['ratio']=v.get('ratio',16/9);ob['ev']=v.get('ev',0.)
    meta['tracks']=walk.animate(new,moves,cap.ROUTES)
    if a.part=='all'and not a.quick:
        from east_camera import walking
        walking(s,meta['tracks'])
    for m in additions:
        if hasattr(m,'direct'):m.direct(camera,meta['tracks'])
    s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True
    s.render.use_file_extension=True
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3
    s.cycles.transparent_max_bounces=24;s.cycles.sample_clamp_indirect=10.
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.fps=24;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    txt=bpy.data.texts.new('02 • Scope and credits.txt')
    txt.write('UCL East • public architecture study, version 002.\n'
              'Selected rooms and circulation, not an as-built survey. 1 unit = 1 metre.\n'
              'Legacy-mode park landmarks show only an estimated envelope.\n'
              'Attribution, viewing notes, sources and known limitations are also in 20_London/east/README.md.\n'
              'Footprints © OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright\n'
              'Marshgate architecture by Stanton Williams. One Pool Street by Lifschutz Davidson Sandilands.\n'
              'Sculptural studies after Luke Jerram, Larry Achiampong and David Blandy, Emma Hart.\n'
              'Earth: NASA/Goddard Space Flight Center Scientific Visualization Studio, Reto Stockli and NASA Earth Observatory.\n'
              'Cloud composite: NOAA CPC, NASA Scientific Visualization Studio.\n'
              'Sky and material libraries are credited in the campus references.\n')
    txt=bpy.data.texts.new('01 • Views.txt')
    txt.write('UCL EAST / Independent study. Edit CAMERA in 00 • View.py to switch shot.\n\n'+'\n'.join('%02d  %s'%(k,v['name'])for k,v in sorted(cap.CAMERAS.items()))+'\n\n'+'\n'.join('%02d  %s'%(v['id'],k)for k,v in meta['tracks'].items()))
    s['base_exposure']=s.view_settings.exposure
    initial=(1 if 1 in cap.CAMERAS else min(cap.CAMERAS))
    text="""import bpy
CAMERA = %d
s=bpy.context.scene
s.camera=next(o for o in s.objects if o.name.startswith('CAM %%02d ·'%%CAMERA))
s.frame_end=int(s.camera.get('frames',240))
s.render.resolution_y=round(s.render.resolution_x/s.camera.get('ratio',16/9))
s.view_settings.exposure=s['base_exposure']+s.camera.get('ev',0.)
s.frame_set(1)
"""%initial
    bpy.data.texts.new('00 • View.py').write(text);exec(text,{'bpy':bpy})
    for workspace in bpy.data.screens:
        for ar in workspace.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active;sp.clip_end=3000;sp.clip_start=.03;sp.region_3d.view_distance=8
                sp.region_3d.view_location=s.camera.location;sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
    if not a.temporary:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True)
        meta.update(sha256=digest(FILE),seconds=time.monotonic()-start,objects=len(bpy.data.objects),packed_images=sum(bool(i.packed_file)for i in bpy.data.images))
        META.write_text(json.dumps(meta,ensure_ascii=False,indent=1))
        note('Saved',FILE,meta['sha256'],FILE.stat().st_size)
    note('Ready')
if not a.bevel and (a.audit or a.views):
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type=='BEVEL':m.show_viewport=m.show_render=False
if a.audit:
    from east_check import audit
    audit(s,meta,camera,note,LOG/(a.tag+'_walk.json'),a.bevel)
if a.views:
    s.render.threads_mode='FIXED';s.render.threads=a.threads
    s.cycles.samples=a.samples;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.cycles.sample_clamp_indirect=6.;s.render.use_persistent_data=True
    s.render.resolution_x=a.width
    if a.review:
        practical={l.name:l.energy for l in bpy.data.lights if l.type!='SUN'}
        weather.apply(s,a.sky)
        for name,W in practical.items():bpy.data.lights[name].energy=W
    base=s.view_settings.exposure
    for k in a.views.split(','):
        row=list(map(int,k.split(':')));i=row[0];s.camera=ob=camera(i)
        s.frame_set(row[1] if len(row)>1 else 1)
        s.view_settings.exposure=base+ob.get('ev',0.)
        s.render.resolution_y=round(a.width/ob.get('ratio',16/9))
        s.render.filepath=str(TEST/(a.prefix+'_'+k.replace(':','-')+'.png'))
        bpy.ops.render.render(write_still=True);note('View',k)
