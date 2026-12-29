"""Reading Rooms • five independent scenes. Default is a CPU-only dry run.
Python -B build.py --only L07 --audit      never imports bpy
Python -B build.py --only L07 --proof 701,702,@130
Python -B build.py --audit --save          writes Reading Rooms.blend
"""
from pathlib import Path
from math import pi,hypot,atan2
import os, sys, gc, importlib, json, hashlib, time, argparse

for v in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v]='1'
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path[:0]=[str(HERE),str(ROOT/'04_Scripts'),str(ROOT/'19_Campus'),str(ROOT/'20_London')]
import geo
import campus_api as api
import rrpaths

BOOK=('L06','L07','L10','L14','L17')
TEST=HERE/'tests'
REPORT=HERE/'research'
TARGET=HERE/'Reading Rooms.blend'
SUPPORT=('build.py','rrcraft.py','l06_joinery.py','rrpaths.py','rrcheck.py','rrfinish.py',
         'NOTES.txt','select_view.py','../04_Scripts/geo.py','../19_Campus/campus_api.py',
         '../20_London/fastcurves.py')


def reset():
    geo.DATA.clear();geo.REFS.clear();geo.TEXT.clear()
    geo.GROUP='00 Datum';geo.PROTO=None
    api.CAMERAS.clear();api.ROUTES.clear();api.AREAS.clear()
    gc.collect()


def digest(file):
    with Path(file).open('rb')as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1)+'\n',encoding='utf-8')


def draw(code,do_audit=False):
    reset()
    module=importlib.import_module(code.lower())
    module.build()
    palette=module.PALETTE
    used={k[2]for k in geo.DATA}|{item[6] for item in geo.TEXT}
    bad=used-palette.keys()
    if bad:raise ValueError((code,'unresolved materials',bad))
    if not api.CAMERAS or not api.ROUTES:raise ValueError((code,'missing views'))
    if not all(int(c)//100==int(code[1:])for c in api.CAMERAS):raise ValueError((code,'camera namespace'))
    rails=rrpaths.rails(module,api.ROUTES)
    rec=dict(code=code,title=module.TITLE,zh=module.ZH,address=module.ADDRESS,
             approximate_lonlat=list(module.LONLAT),datum=module.DATUM,
             source=code.lower()+'.py',module_sha256=digest(module.__file__),fps=rrpaths.FPS,
             unique_faces=sum(len(q[2])for q in geo.DATA.values()),
             vertices=sum(len(q[0])//3 for q in geo.DATA.values()),
             mesh_batches=len(geo.DATA),instances=len(geo.REFS),signs=len(geo.TEXT),lights=len(api.AREAS),
             materials=sorted(used),cameras=dict(api.CAMERAS),
             walks=[{k:v for k,v in t.items() if k!='keys'} for t in rails])
    print(code,rec['unique_faces'],'unique faces',rec['mesh_batches'],'batches',rec['instances'],'instances',
          rec['signs'],'texts',rails[-1]['last'],'frames',flush=True)
    if do_audit:
        from rrcheck import check
        qa=rec['audit']=check(geo,rails,api.CAMERAS)
        print(code,qa['samples'],'samples',qa['contacts'],'contact',qa['support'],'support',flush=True)
        for key,r in qa['probes'].items():
            if r['flags']:print('  ',key,r['flags'][0],flush=True)
    return module,rails,rec


def camera(scene,col,name,lens,eye=None,target=None):
    import bpy
    lensdata=bpy.data.cameras.new(name)
    lensdata.lens=lens;lensdata.sensor_width=36;lensdata.sensor_fit='HORIZONTAL'
    lensdata.display_size=.145;lensdata.clip_start=.026;lensdata.clip_end=420.
    ob=bpy.data.objects.new(name,lensdata);col.objects.link(ob)
    if eye:
        ob.location=eye
        yaw,pitch=rrpaths.angles(eye,target)
        ob.rotation_euler=(pi/2+pitch,0.,yaw)
    return ob


def illumination(scene,code):
    import bpy
    from mathutils import Vector
    col=bpy.data.collections.new(code+' / Daylight and fittings')
    scene.collection.children.link(col)
    for title,at,power,w,h,target,colour,label in api.AREAS:
        light=bpy.data.lights.new(code+' / '+title,'AREA')
        light.shape='RECTANGLE'
        light.energy=power;light.size=w;light.size_y=h
        light.color=colour
        obj=bpy.data.objects.new(light.name,light)
        # Fixtures have visible diffuser meshes. Sampling patches, especially
        # the daylight sources behind the glass, must not read as cards.
        obj.visible_camera=False
        obj.visible_transmission=False
        obj.visible_glossy=False
        col.objects.link(obj)
        obj['Source group']=label
        obj.location=at
        vec=Vector(target)-Vector(at)
        if abs(vec.x)+abs(vec.y)<1e-8:
            obj.rotation_euler=(pi if vec.z>0 else 0,0,0)
        else:obj.rotation_euler=vec.to_track_quat('-Z','Y').to_euler()
    world=scene.world=bpy.data.worlds.new(code+' / Sky outside')
    world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.67,.815,1,1)
    bg.inputs['Strength'].default_value=.66


def configure(scene,ww,ss,threads):
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=ss
    scene.cycles.preview_samples=8
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.035
    scene.cycles.max_bounces=7;scene.cycles.diffuse_bounces=4
    scene.cycles.glossy_bounces=3;scene.cycles.transmission_bounces=5
    scene.cycles.transparent_max_bounces=8
    scene.cycles.sample_clamp_indirect=7.
    scene.cycles.caustics_refractive=False;scene.cycles.caustics_reflective=False
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
    if hasattr(scene.cycles,'use_auto_tile'):scene.cycles.use_auto_tile=True;scene.cycles.tile_size=256
    scene.render.resolution_x=ww;scene.render.resolution_y=2*round(ww*9/32)
    scene.render.resolution_percentage=100
    scene.render.fps=rrpaths.FPS;scene.render.fps_base=1.
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.use_persistent_data=False
    scene.render.threads_mode='FIXED';scene.render.threads=threads
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'


def compile_scene(code,module,rails,rec,options,first):
    import bpy
    import rrfinish
    from fastcurves import curves
    scene=bpy.context.scene if first else bpy.data.scenes.new(code+' · '+module.TITLE)
    bpy.context.window.scene=scene
    scene.name=code+' · '+module.TITLE
    scene['Site']=module.ADDRESS
    scene['Local datum']=module.DATUM
    scene['Scope']='Partial interior reconstruction • calibrated locally • model metres'
    scene['Site locator WGS84']=list(map(float,module.LONLAT))
    scene['Reading room ID']=code
    if not first:scene.use_fake_user=True
    configure(scene,1920,32,options.threads)
    scene.view_settings.exposure=float(getattr(module,'EXPOSURE',0))
    scene.render.filepath='//frames/'+code+'_'
    geo.compile_scene(rrfinish.make_resolver(module))
    illumination(scene,code)
    cams=bpy.data.collections.new(code+' / Photographs')
    scene.collection.children.link(cams)
    views={}
    for ident,c in api.CAMERAS.items():
        ob=camera(scene,cams,'CAM %04d / %s'%(ident,c['name']),c['lens'],c['eye'],c['target'])
        ob['Camera ID']=ident
        views[str(ident)]=ob
    walks=bpy.data.collections.new(code+' / Walks')
    scene.collection.children.link(walks)
    for i,t in enumerate(rails,1):
        ob=camera(scene,walks,code+' W%d / '%i+t['name'],getattr(module,'WALK_LENS',21.5))
        times=[q[0] for q in t['keys']]
        curves(ob,times,dict(location=[q[1:4]for q in t['keys']],rotation_euler=[q[4:]for q in t['keys']]))
        marker=scene.timeline_markers.new('W%d • '%i+t['name'],frame=t['first'])
        marker.camera=ob
        ob['Travel m']=t['length_m']
        if i==1:scene.camera=ob
    scene.frame_start=1;scene.frame_end=rails[-1]['last']
    scene.frame_set(1)
    bpy.context.view_layer.update()
    for t in rails:
        obj=next(m.camera for m in scene.timeline_markers if m.frame==t['first'])
        channels={(f.data_path,f.array_index):f for layer in obj.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for f in bag.fcurves}
        err=max(abs(channels[(kind,j)].evaluate(k[0])-k[offset+j])
                for kind,offset in (('location',1),('rotation_euler',4))for k in t['keys'] for j in range(3))
        if err>.00004:raise ValueError(('animation channel drift',err))
        next(w for w in rec['walks']if w['first']==t['first'])['animation_max_abs_error']=round(err,8)
    rec.update(scene=scene.name,objects=len(scene.objects))
    if options.proof:
        configure(scene,options.width,options.samples,options.threads)
        for token in options.proof.split(','):
            token=token.strip()
            if token.startswith('@'):
                frame=int(token[1:])
                if not 1<=frame<=scene.frame_end:raise ValueError(frame)
                scene.frame_set(frame)
                scene.camera=max((m for m in scene.timeline_markers if m.frame<=frame),key=lambda m:m.frame).camera
            elif token in views:
                scene.camera=views[token]
            else:raise ValueError(('unknown camera',token))
            p=TEST/(options.stem+'_'+code+'_'+token.replace('@','F')+'.png')
            scene.render.filepath=str(p)
            # Explicit static cameras must not be overridden by timeline cuts at render init.
            transient=[]
            if not token.startswith('@'):
                for marker in list(scene.timeline_markers):
                    transient.append((marker.name,marker.frame,marker.camera))
                    scene.timeline_markers.remove(marker)
                scene.camera=views[token]
                bpy.context.view_layer.update()
                if scene.camera!=views[token]:raise ValueError(('static camera',token))
            print('Rendering',scene.camera.name,tuple(scene.camera.location),flush=True)
            try:
                bpy.ops.render.render(write_still=True,scene=scene.name)
            finally:
                for name,frame,ob in transient:scene.timeline_markers.new(name,frame=frame).camera=ob
            print('Wrote',p.name,flush=True)
    return scene


def save(scenes,records):
    import bpy
    scene=scenes[0]
    bpy.context.window.scene=scene
    scene.frame_set(1)
    for sc in scenes:
        sc.use_fake_user=True
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.show_gizmo=False
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
            space.shading.light='STUDIO'
            space.shading.show_cavity=True
            space.shading.cavity_type='WORLD'
            space.region_3d.view_perspective='CAMERA'
    for name,txt in [('00 · Reading Rooms.txt',(HERE/'NOTES.txt').read_text('utf-8')),
                     ('01 · View.py',(HERE/'select_view.py').read_text('utf-8')),
                     ('02 · Scenes.json',json.dumps(records,ensure_ascii=False,indent=1))]:
        bpy.data.texts.new(name).write(txt)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
    return dict(blend=TARGET.name,bytes=TARGET.stat().st_size,sha256=digest(TARGET),
                version=bpy.app.version_string,support_sha256={p:digest(HERE/p)for p in SUPPORT})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',default=','.join(BOOK),help='One or more comma separated L-codes')
    parser.add_argument('--audit',action='store_true')
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--proof',help='one room only, CAM numbers or @frame separated by comma')
    parser.add_argument('--stem',default='Check')
    parser.add_argument('--width',type=int,default=640)
    parser.add_argument('--samples',type=int,default=8)
    parser.add_argument('--threads',type=int,default=2)
    args=parser.parse_args()
    rooms=[s.upper() for s in args.only.split(',')]
    if not set(rooms)<=set(BOOK):parser.error('Unknown room code.')
    if args.save and (rooms!=list(BOOK) or args.proof):parser.error('Save the complete clean book separately.')
    if args.proof and len(rooms)!=1:parser.error('Proof one room at a time.')
    if args.proof or args.save:
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True)
    TEST.mkdir(exist_ok=True)
    REPORT.mkdir(exist_ok=True)
    failed=False
    out={};scenes=[]
    for code in rooms:
        module,rails,rec=draw(code,args.audit or args.save)
        if 'audit' in rec and (rec['audit']['contacts'] or rec['audit']['support']):failed=True
        if args.save and failed:
            write(TEST/(code+'_failed.json'),rec)
            raise ValueError(('review clearance before save',code))
        if args.proof or args.save:scenes.append(compile_scene(code,module,rails,rec,args,not scenes))
        out[code]=rec
        write(TEST/(code+('_audit.json' if 'audit' in rec else '_draft.json')),rec)
        reset()
    if args.save:
        core=save(scenes,out)
        write(REPORT/'verification.json',dict(**core,scenes=out))
        print(core)
    return int(failed)


if __name__=='__main__':sys.exit(main())

