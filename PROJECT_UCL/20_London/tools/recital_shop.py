"""Concert stage extracted from the actual campus assembly. Optional keys &
music in the freestanding workshop edition. Store the blend, reopen and test.
Run in the 20_London directory using the same environment as studio.py.
"""
from pathlib import Path
import sys,math,json,hashlib,argparse,resource,time
D=Path(__file__).resolve().parents[1];T=D/'tests';E=D.parent/'17_Exports/London/Workshop'
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts'),str(D/'score')]
import bpy,numpy as np
from mathutils import Vector
import campus_api as api,geo,interiors,finishes,westend,westend_house as house,recital
import reel,fastcurves,pianola
def stamp(q):
    print(q,'peak',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1e-6,1),'MB',flush=True)
def look(ob,p,t):
    ob.location=p
    ob.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def build(action=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.name='In the stalls     /     Bloomsbury Theatre'
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    s.frame_start=1;s.frame_end=1440;s.render.fps=24
    house.stage(split=action)
    for i in (79,88,89):api.CAMERAS[i]={}
    house.views()
    finishes.PALETTE.update(interiors.PALETTE);finishes.PALETTE.update(westend.PALETTE)
    data=dict(unique_faces=sum(len(v[2])for v in geo.DATA.values()))
    cols=geo.compile_scene(interiors.material);westend.apply_materials()
    s.world=bpy.data.worlds.new('Curtain')
    nt=s.world.node_tree.nodes;nt.get('Background').inputs[0].default_value=(.42,.56,.79,1.)
    nt.get('Background').inputs[1].default_value=.006
    def col(k):
        c=bpy.data.collections.new(k);s.collection.children.link(c);return c
    rig=col('31 Dimmer rack');views=col('32 Seats and details')
    for name,p,w,x,y,t,c,g in api.AREAS:
        l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=c
        l['interior_watts']=w;l['area']=g
        o=bpy.data.objects.new(name,l);rig.objects.link(o);look(o,p,t)
    recital.lighting(s,data)
    for path,c in cols.items():
        if len(path)!=3 or path[-1] not in ('Concert grand','Light and drapes'):continue
        c.asset_mark();a=c.asset_data;a.author='PROJECT UCL'
        a.description='Stage study in campus coordinates. '+('Pivot at the keys.'if 'grand'in c.name else 'For dimmers append 31 Dimmer rack.')
        if 'grand'in c.name:c.instance_offset=(recital.ANCHOR[0],recital.ANCHOR[1],recital.DECK+.002)
        for tag in ['London','Bloomsbury Theatre','Recital',path[-1]]:a.tags.new(tag)
    def camera(k,title,p,t,mm,shift=0.,focus=None,aperture=5.6,roll=0.):
        c=bpy.data.cameras.new(title);c.lens=mm;c.sensor_width=36.;c.clip_start=.01;c.clip_end=200
        c.shift_y=shift;c.display_size=.132
        c.dof.use_dof=True;c.dof.focus_distance=focus or math.dist(p,t);c.dof.aperture_fstop=aperture;c.dof.aperture_blades=11
        o=bpy.data.objects.new('CAM %04d  ·  '%k+title,c);views.objects.link(o);look(o,p,t)
        if roll:o.rotation_euler.rotate_axis('Z',roll)
        o['seat']=k
        return o
    for k in (1324,1326,1327,*range(2050,2057)):
        v=api.CAMERAS[k];camera(k,v['name'],v['eye'],v['target'],v['lens'],v.get('shift',0.),v.get('focus'),v.get('aperture',5.6))
    # A continuous take over the hands for the separate performance.
    f=recital.Face(*recital.ANCHOR)
    def at(x,y,z):return f.p(x,y,z+recital.DECK+.002)
    camera(2057,'Balance rail',at(.031,.503,1.881),at(.0,.245,.735),29.89,aperture=8.3)
    s.camera=camera(2058,'Borrowed Light',at(-.314,1.488,1.551),at(-.029,.191,.766),30.226,aperture=8.91)
    cam=camera(1815,'In the stalls',*reel.lens(15,0.))
    sh=reel.EDL[14];t,q=reel.channel(sh)
    fastcurves.curves(cam,t,dict(location=q[:,:3],rotation_euler=q[:,3:6]))
    fastcurves.curves(cam.data,t,{'lens':q[:,6],'shift_y':q[:,7],'dof.focus_distance':q[:,8],'dof.aperture_fstop':q[:,9]})
    for i,name in enumerate(json.loads((D/'score/orchestration.json').read_text())['chords']):
        s.timeline_markers.new('%02d   %s'%(i+1,name),frame=72*i+1)
    s.timeline_markers.new('House lights',frame=sh['first'])
    s.timeline_markers.new('Gower Street',frame=sh['last']+1)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.samples=48
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3;s.cycles.sample_clamp_indirect=5.
    s.render.resolution_percentage=100;s.render.resolution_x=2560;s.render.resolution_y=1440
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.39
    s.render.threads_mode='FIXED';s.render.threads=1
    if action:data['action']=pianola.rig(s,cols,recital,with_score=True)
    s.frame_set(1)
    data.update(objects=len(s.objects),meshes=len(bpy.data.meshes),materials=len(bpy.data.materials),lights=len(bpy.data.lights))
    stamp('Stage')
    return s,data
def save(s,d):
    E.mkdir(exist_ok=True,parents=True);p=E/'Recital.blend'
    s.render.threads_mode='AUTO'
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.region_3d.view_distance=1.937
                sp.region_3d.view_location=(*recital.ANCHOR[:2],recital.DECK+.812)
                sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
                sp.shading.light='STUDIO';sp.clip_start=.01
    bpy.data.texts.new('00   Read me.txt').write(
        'BLOOMSBURY THEATRE     /     IN THE STALLS                  UCL     1826 – 2026\n\n'
        'Play the timeline for the piano part of Borrowed Light with the whole ensemble.\n'
        'Piano actions are optional display motions from the two MIDI parts, not a hand simulation.\n'
        'The stand-alone keyboard is split into 88 individually pivoted keys. Each note is editable.\n'
        'The separate grand is a proposed hire for this set. No particular instrument lives here.\n'
        'In the campus edition the same instrument is at rest.\n\n'
        'The keyboard cameras are 2057 and 2058. Cameras 2050 through 2056 study details.\n'
        'CAM 1815 follows the short from frames 1117 to 1224. Choose 40 by 17 for this lens.\n'
        'This file holds the stage. Use UCL_011.blend for the auditorium, foyer and street.\n'
        'To append the instrument select the Concert grand collection and choose a collection instance.\n'
        'See 20_London/research/Recital.md for the references and 20_London/score for music credits.\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    d['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
    s=bpy.context.scene
    assert len(s.objects)==d['objects'] and len(bpy.data.libraries)==0
    assert len(bpy.data.sounds)==1 and bpy.data.sounds[0].packed_file
    assert len([l for l in bpy.data.lights if l.type=='SPOT'])==7
    assert len([l for l in bpy.data.lights if l.animation_data])==5
    d['audio_bytes']=bpy.data.sounds[0].packed_file.size
    d['assets']=[c.name for c in bpy.data.collections if c.asset_data]
    assert len(d['assets'])==2
    d['check']=pianola.validate(s)
    o=next(o for o in s.objects if o.get('seat')==1815)
    err=0.
    for i in range(1117,1225):
        s.frame_set(i);p,q,mm,sy,f,stop,roll=reel.lens(15,(i-1117)/107)
        err=max(err,math.dist(o.location,p),abs(o.data.lens-mm),abs(o.data.dof.focus_distance-f))
    assert err<1e-5,err
    d['lens_error']=err
    (D/'logs/recital_open.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
    print('Verified score, actions, lights, assets and cues',d['sha256'],d['check'],flush=True)
    s.frame_set(1)
    return s
def run():
    p=argparse.ArgumentParser()
    p.add_argument('numbers',nargs='*',type=int);p.add_argument('--spp',type=int,default=4)
    p.add_argument('--save',action='store_true');p.add_argument('--action',action='store_true')
    p.add_argument('--suffix',default='rehearsal');p.add_argument('--width',type=int,default=640)
    p.add_argument('--ev',type=float,default=.0);p.add_argument('--threads',type=int,default=1)
    p.add_argument('--metal',action='store_true')
    p.add_argument('--no-denoise',action='store_true')
    p.add_argument('--frame',type=int,default=1)
    a=p.parse_args();s,d=build(a.save or a.action)
    if a.save:s=save(s,d)
    cams={o['seat']:o for o in s.objects if 'seat'in o}
    s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=a.threads
    if a.metal:
        gpu=bpy.context.preferences.addons['cycles'].preferences
        gpu.compute_device_type='METAL';gpu.refresh_devices()
        for device in gpu.devices:device.use=device.type=='METAL'
        assert any(device.use for device in gpu.devices)
        s.cycles.device='GPU';s.render.threads_mode='AUTO'
    s.cycles.samples=a.spp;s.cycles.use_denoising=not a.no_denoise;s.cycles.max_bounces=4
    s.view_settings.exposure+=a.ev
    s.render.resolution_x=a.width
    for i in a.numbers:
        s.frame_set(i if 1117<=i<=1224 else a.frame)
        n=1815 if 1117<=i<=1224 else i
        s.camera=cams[n]
        s.render.resolution_y=round(a.width*(.425 if n==1815 else .5625))
        s.render.filepath=str(T/f'{a.suffix}_{i:04d}.png')
        bpy.ops.render.render(write_still=True)
        stamp(i)
if __name__=='__main__':run()
