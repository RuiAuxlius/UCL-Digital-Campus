"""Use Cycles on the street insert without loading the London master.
The two finite backgrounds are only for luminaire tests. For final
photography the same lens runs against the real surroundings in studio.py.
"""
from pathlib import Path
import sys,math,resource,argparse
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import bpy
from mathutils import Vector
import geo,westend,westend_arrival as atrium,westend_front as front,westend_cafe as cafe
import campus_api as api,finishes,interiors,westend_parts as w,gordon_light as go,reel
def main():
    a=argparse.ArgumentParser()
    a.add_argument('views',nargs='*',type=int)
    a.add_argument('--width',type=int,default=640);a.add_argument('--spp',type=int,default=4)
    a.add_argument('--tag',default='Gordon');a.add_argument('--day',action='store_true')
    a.add_argument('--metal',action='store_true')
    a=a.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    for k in (78,):api.CAMERAS[k]={}
    front.arcade();front.views()
    atrium.canopy();atrium.doors();atrium.boxoffice();atrium.views()
    cafe.frontwall()
    geo.group('Foyer depth')
    geo.box('Test floor',(0.,80.,1.713),(41.,10.,.129),'weSlate')
    geo.box('Test wall',(0.,80.,3.649),(41.,.207,5.833),'weCream')
    geo.box('Street',(0.,103.,-.007),(57.,24.,.129),'weSlate')
    geo.box('Pavement',(0.,95.763,.061),(49.,1.779,.049),'weStone')
    for x in (-14.,-9.,-4.,2.,7.,12.):api.area('Context',(x,84.,5.443),263.,3.,3.,(x,84.,1.8),(1.,.803,.533))
    finishes.PALETTE.update(interiors.PALETTE);finishes.PALETTE.update(westend.PALETTE)
    geo.compile_scene(interiors.material);westend.apply_materials()
    s.world=bpy.data.worlds.new('Skylight')
    b=s.world.node_tree.nodes.get('Background')
    b.inputs[0].default_value=(.723,.837,1.,1.)if a.day else (.261,.401,.936,1.)
    b.inputs[1].default_value=.985 if a.day else .102
    for name,p,watts,x,y,target,c,g in api.AREAS:
        l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.color=c
        l.energy=watts*(.018 if a.day and name.startswith('Gordon |')else 1.)
        o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=p
        o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    if a.day:
        for m in bpy.data.materials:
            if m.get('Gordon Street'):m.node_tree.nodes['Gordon Street • dusk'].outputs[0].default_value=.018*m['Gordon Street']
    c=bpy.data.cameras.new('Theatre');c.clip_start=.02;c.clip_end=228.;c.sensor_width=36.
    o=s.camera=bpy.data.objects.new('Theatre',c);s.collection.objects.link(o)
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=a.spp
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.sample_clamp_indirect=4.9
    s.cycles.use_denoising=True
    if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
    s.render.resolution_percentage=100;s.render.resolution_x=a.width
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.39 if not a.day else .063
    if not a.metal:s.render.threads_mode='FIXED';s.render.threads=1
    else:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='METAL';pref.refresh_devices()
        for device in pref.devices:device.use=device.type=='METAL'
        s.cycles.device='GPU'
    s.render.use_persistent_data=True
    print(len(s.objects),'objects',len(bpy.data.lights),'lamps')
    for k in a.views:
        film=1063<=k<=1116
        if film:p,q,mm,sy,focus,stop,roll=reel.lens(14,(k-1063)/53)
        else:
            v=api.CAMERAS[k]
            p,q,mm=v['eye'],v['target'],v['lens']
            sy,focus,stop,roll=0.,math.dist(p,q),7.7,0.
        o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
        c.shift_y=sy;c.lens=mm;c.dof.focus_distance=focus;c.dof.use_dof=True;c.dof.aperture_fstop=stop
        s.render.resolution_y=round(a.width*(.425 if film else .578))
        s.render.filepath=str(D/f'tests/{a.tag}_{k}.png')
        bpy.ops.render.render(write_still=True)
    print('peak',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1.e-6,1),'MB')
if __name__=='__main__':main()
