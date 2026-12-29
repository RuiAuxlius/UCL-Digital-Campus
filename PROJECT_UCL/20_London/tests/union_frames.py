"""Independent local proof of the two rooms in After the Shower.
Run from 20_London (the 20_London logs and assets are used read-only):

  ../../.venv/bin/python -B tests/union_frames.py --master logs/Rain19.json
  ../../.venv/bin/python -B tests/union_frames.py --scene 12 --width 800 --spp 6

Each process meshes a single site, renders the start / midpoint / end of
one shot and one alternative wide view, then exits. The --dry path never
imports bpy. See union_forum_qa.py for the separate collision audit.
"""
import sys,subprocess,argparse,resource,time,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def options():
    p=argparse.ArgumentParser()
    p.add_argument('--scene',type=int,choices=[12,13])
    p.add_argument('--master',type=Path,help='optional reference route ledger')
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--spp',type=int,default=5)
    p.add_argument('--cpu',action='store_true',help='use Cycles CPU instead of Metal')
    p.add_argument('--dry',action='store_true',help='validate geometry, shots and routes without Blender')
    p.add_argument('--air',action=argparse.BooleanOptionalAction,default=True,help='use project compositing')
    return p.parse_args()

def main(args):
    start=time.monotonic()
    n=args.scene
    if n is None:
        # A fresh interpreter releases every Blender data-block, including the HDRI.
        for i in ('12','13'):
            subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),*sys.argv[1:],'--scene',i],check=True)
        return
    assert 160<=args.width<=960 and 1<=args.spp<=64
    import union_forum_qa as qa
    from union_forum_qa import api,g,np,reel
    output=D/'tests'/('union_frame_%d'%n)
    shot=reel.EDL[n-1]
    wide={12:2014,13:1998}[n]
    first,last=shot['first'],shot['last']
    assert n==shot['id'] and last>first
    offset,colours=qa.setup(n)
    missing={k[2]for k in g.DATA}-set(colours)
    assert not missing,missing
    roles=set(k[0]for k in g.DATA)|{k[0]for k in g.REFS}|{k[0]for k in g.TEXT}
    missing={k[2]for k in g.REFS}-roles
    assert not missing,missing
    target_frames=[first,first+(last-first+1)//2,last]
    film=[]
    for t in range(first,last+1):
        p,q,mm,sy,d,fstop,r=reel.lens(n,(t-first)/(last-first))
        assert mm>0. and np.isfinite(np.r_[p,q,mm,sy,d,fstop,r]).all()
        film.append([t,*p,*q,mm,sy,d,fstop,r])
    # In this isolated test other facilities and the garden are absent.
    tracks=dict(qa.allwalks(offset,n))
    report={'shot':n,'title':shot['title'],'frames':target_frames,'wide':wide,
            'pathFrames':sum(len(t)for t in tracks.values()),'routes':list(tracks),
            'film':film,'faces':sum(len(v[2])for v in g.DATA.values()),
            'scope':'Local geometry only. No crowd, adjacent buildings or post-production grade.',
            'fixedView':api.CAMERAS[wide],'images':[]}
    if args.master:
        baseline=json.loads(args.master.read_text())
        report.update(reference=args.master.name,**qa.compare_reference(tracks,baseline))
        del baseline
    print(n,len(film),'poses',len(tracks),'routes',report['pathFrames'],'frames',report['faces'],'local faces',flush=True)
    assert len(film)==last-first+1
    if args.dry:
        print('No Blender. Active frames:',target_frames,wide,'peak MiB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,2),flush=True)
        return
    import bpy,finishes,weather,interiors,optics
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    if n==12:
        import learn as module
    else:
        import unionlife as module
    finishes.PALETTE.update(interiors.PALETTE)
    finishes.PALETTE.update(module.PALETTE)
    assert not set(k[2]for k in g.DATA)-set(finishes.PALETTE)
    g.compile_scene(interiors.material)
    module.apply_materials()
    for o in bpy.data.objects:
        for mod in o.modifiers:
            if mod.type=='BEVEL' and mod.width<.03:mod.show_render=False
    s.render.engine='CYCLES'
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    optics.london_seasons(weather.PRESETS)
    weather.install(s)
    weather.apply(s,shot['sky'])
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' and o.data.type!='SUN':bpy.data.objects.remove(o,do_unlink=True)
    optics.on_load(s)
    s.render.use_compositing=args.air
    base_ev=s.view_settings.exposure
    for name,xyz,power,sx,sy,to,colour,group in api.AREAS:
        l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE'
        l.size=sx;l.size_y=sy;l.energy=power;l.color=colour
        o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=xyz
        o.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    if not args.cpu:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        if not any(d.use for d in prefs.devices):
            raise RuntimeError('No Metal device in this process. Use --cpu for a CPU proof.')
    cy=s.cycles;r=s.render
    r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=4
    r.resolution_percentage=100;r.resolution_x=args.width;r.resolution_y=round(args.width*816/1920)
    r.image_settings.file_format='PNG';r.image_settings.color_depth='8'
    r.image_settings.color_mode='RGB';r.image_settings.compression=19
    r.dither_intensity=.673;r.use_motion_blur=False;r.fps=24
    cy.device='CPU' if args.cpu else 'GPU';cy.samples=args.spp;cy.use_animated_seed=False;cy.seed=3819
    cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cy.denoising_prefilter='ACCURATE'
    if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=False
    cy.use_adaptive_sampling=False
    cy.max_bounces=7;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transparent_max_bounces=14
    cy.sample_clamp_indirect=3.12;cy.sample_clamp_direct=12.;cy.blur_glossy=.467
    cy.pixel_filter_type='BLACKMAN_HARRIS';cy.filter_width=1.467
    report.update(exposure=base_ev+shot['ev'],weather=shot['sky'],air=args.air,spp=args.spp,device=cy.device)
    # Derive transforms and DOF from the same Euler-unwrapped source as reel.install().
    frames,data=reel.channel(shot)
    assert np.array_equal(frames[1:-1],np.arange(first,last+1))
    assert np.allclose(data[1:-1,:3],np.asarray(film)[:,1:4])
    cam=bpy.data.cameras.new(shot['title']);cam.sensor_width=36.;cam.clip_start=.014;cam.clip_end=3600.
    ob=bpy.data.objects.new(shot['title'],cam);s.collection.objects.link(ob);s.camera=ob
    for t in target_frames+[None]:
        if t is not None:
            s.frame_set(t);row=data[t-first+1]
            ob.location=row[:3];ob.rotation_euler=row[3:6]
            cam.lens=row[6];cam.shift_y=row[7]
            cam.dof.use_dof=True;cam.dof.aperture_blades=11;cam.dof.focus_distance=row[8];cam.dof.aperture_fstop=row[9]
            s.view_settings.exposure=base_ev+shot['ev']
            label='f%02d'%(t-first)
        else:
            view=api.CAMERAS[wide]
            ob.location=view['eye'];ob.rotation_euler=(Vector(view['target'])-Vector(view['eye'])).to_track_quat('-Z','Y').to_euler()
            cam.lens=view['lens'];cam.shift_y=view.get('shift',0);cam.dof.use_dof=False
            s.view_settings.exposure=base_ev+view.get('ev',0.)
            label=str(wide)
        path=output.with_name(output.name+'_'+label+'.png')
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        assert path.exists() and path.stat().st_size>300
        report['images'].append(dict(file=path.name,frame=t,size=path.stat().st_size,elapsed=round(time.monotonic()-start,3)))
        print('Image',path.name,report['images'][-1],flush=True)
        report['rssMiB']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,2)
        output.with_suffix('.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))

if __name__=='__main__':main(options())
