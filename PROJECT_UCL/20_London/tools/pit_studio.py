"""The orchestra pit, returned to the full house, and a smooth empty lift.
Independent Blender scene states in metres, also used for visual proofs.
The master itself is built from the same mesh modules, in full pit mode.
"""
from pathlib import Path
import sys,math,json,time,hashlib,os
from collections import Counter,defaultdict
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(D),str(D/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts'),str(D/'tests'),str(D/'score')]
import geo as g,campus_api as api,westend,westend_house as house,pit_desks as desk,pit_shell as pit,pit_play as show

import argparse,resource
import bpy,numpy as np
from mathutils import Vector
import finishes,interiors,recital,pianola,fastcurves,reel
from recital_shop import look,stamp
E=R/'17_Exports'/'London'/'Workshop'
def configure(s):
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    s.frame_start=1;s.frame_end=1440;s.render.fps=24
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.samples=48
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3
    s.cycles.transparent_max_bounces=16;s.cycles.sample_clamp_indirect=3.18;s.cycles.sample_clamp_direct=14.
    s.render.resolution_percentage=100;s.render.resolution_x=2560;s.render.resolution_y=1440
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=16
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.498
    s.render.threads_mode='FIXED';s.render.threads=3
    s.use_audio=True
    return s
def coll(s,name):
    c=bpy.data.collections.new(name);s.collection.children.link(c)
    return c
def camera(col,n,name,e,t,lens,focus=0.,stop=6.7,sy=0.):
    c=bpy.data.cameras.new(name);c.sensor_width=36.;c.lens=float(lens);c.clip_start=.009;c.clip_end=225.;c.display_size=.108
    c.dof.use_dof=True;c.dof.aperture_fstop=float(stop);c.dof.aperture_blades=9
    c.dof.focus_distance=float(focus or math.dist(e,t))
    c.shift_y=sy
    o=bpy.data.objects.new('CAM %04d  ·  '%n+name,c)
    col.objects.link(o);look(o,e,t);o['seat']=n
    return o
def build(release=False,no_audience=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=configure(bpy.context.scene);s.name='01    Full pit   •   rehearsal'
    for i,title in ((79,'The auditorium'),(88,'Out from the stage'),(89,'From the slips')):api.CAMERAS[i]=dict(name='Bloomsbury • '+title)
    house.pit();house.circle();house.walls();house.stage(split=release,with_apron=False);house.views()
    show.standby()
    if no_audience:g.REFS[:]=[a for a in g.REFS if 'WE folding ' not in a[2]]
    if release:
        house.removable()
        g.group(pit.ROW+' / Plate over steps')
        pit.upright('Stair infill',pit.HALF,pit.SIDE,pit.STAIR-pit.MOUTH/2,pit.STAIR+pit.MOUTH/2,pit.A-.152,pit.A,'weWear')
        pit.strip('Face curtain',pit.arc1,.026,.062,pit.LOW,pit.H-.112,'weMask',-pit.HALF+.018,pit.HALF-.018)
    data=dict(polys=sum(len(v[2])for v in g.DATA.values()),instances=len(g.REFS))
    stamp(data)
    finishes.PALETTE.update(interiors.PALETTE);finishes.PALETTE.update(westend.PALETTE)
    cols=g.compile_scene(interiors.material)
    westend.apply_materials()
    s.world=bpy.data.worlds.new('Velvet darkness')
    nt=s.world.node_tree.nodes
    nt.get('Background').inputs[0].default_value=(.376,.41,.55,1.)
    nt.get('Background').inputs[1].default_value=.036
    rack=coll(s,'40 Stage and auditorium LX')
    practical=coll(s,'41 Orchestra LX')
    lenscase=coll(s,'42 Angles')
    for name,p,w,x,y,t,c,gp in api.AREAS:
        l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=c
        l['interior_watts']=w;l['area']=gp
        o=bpy.data.objects.new(name,l)
        where=practical if gp.startswith(pit.BAY) else rack
        where.objects.link(o);look(o,p,t)
    westend.animate(s,{},data)
    cameras={}
    for i,b in api.CAMERAS.items():
        cameras[i]=camera(lenscase,i,b['name'],b['eye'],b['target'],b['lens'],b.get('focus'),b.get('aperture',6.7),b.get('shift',0.))
    p,t,lens,shift,focus,stop,roll=reel.lens(15,0.)
    cam=camera(lenscase,1815,'House to the stage',p,t,lens,focus,stop,shift)
    cameras[1815]=cam
    sh=reel.EDL[14];t,q=reel.channel(sh)
    fastcurves.curves(cam,t,dict(location=q[:,:3],rotation_euler=q[:,3:6]))
    fastcurves.curves(cam.data,t,{'lens':q[:,6],'shift_y':q[:,7],'dof.focus_distance':q[:,8],'dof.aperture_fstop':q[:,9]})
    s.camera=cameras[2080]
    s.frame_set(1175)
    data.update(stills=len(cameras),lights=len(api.AREAS),id=s.name)
    stamp(('Ready',s.name,len(s.objects),len(bpy.data.images)))
    return s,data,cameras,cols
def test_render(s,cams,a):
    if a.metal:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='METAL';pref.refresh_devices();pref.kernel_optimization_level='OFF'
        for d in pref.devices:d.use=d.type=='METAL'
        if not any(d.use for d in pref.devices):raise RuntimeError('Metal')
        s.cycles.device='GPU'
    s.view_settings.exposure+=a.ev
    s.render.engine='CYCLES';s.render.use_persistent_data=True
    s.cycles.samples=a.spp;s.render.threads=a.threads
    s.render.resolution_x=a.width;s.render.resolution_y=round(a.width/a.aspect)
    s.frame_set(a.frame);s.cycles.use_adaptive_sampling=a.spp>10
    if a.width<1024:s.cycles.max_bounces=4
    if a.width<=980:
        for o in bpy.data.objects:
            for m in o.modifiers:
                if m.type=='BEVEL'and m.width<.004:m.show_render=False
    schedule=[(n,a.frame,str(n))for n in a.view]
    if a.reel:
        schedule+=[(1815,f,'f'+str(f))for f in (1117,1137,1152,1171,1187,1201,1224)]
    for n,f,k in schedule:
        s.camera=cams[n];s.frame_set(f)
        dst=D/'tests'/(a.tag+'_%s.png'%k)
        s.render.filepath=str(dst)
        bpy.ops.render.render(write_still=True,scene=s.name)
        stamp(dst.name)
def args():
    p=argparse.ArgumentParser()
    p.add_argument('view',type=int,nargs='*');p.add_argument('--save',action='store_true')
    p.add_argument('--metal',action='store_true');p.add_argument('--width',type=int,default=696)
    p.add_argument('--threads',type=int,default=3);p.add_argument('--spp',type=int,default=5)
    p.add_argument('--frame',type=int,default=1175);p.add_argument('--tag',default='PitA')
    p.add_argument('--ev',type=float,default=0.);p.add_argument('--aspect',type=float,default=16/9)
    p.add_argument('--check',action='store_true');p.add_argument('--reel',action='store_true')
    return p.parse_args()
def main():
    a=args();s,d,c,k=build(a.save)
    if a.save:
        from pit_release import release
        release(s,d,c,k,configure,coll,camera)
        s=bpy.context.scene;c={o['seat']:o for o in s.objects if o.type=='CAMERA' and 'seat' in o}
    if a.view or a.reel:test_render(s,c,a)
    if a.check:
        from pit_measure import survey
        survey(s,c,d)
if __name__=='__main__':main()
