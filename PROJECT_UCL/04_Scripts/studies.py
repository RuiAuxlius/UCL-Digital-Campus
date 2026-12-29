"""Blender studies of full topology, clay masses and actual surface nodes."""
import bpy,sys,time
from pathlib import Path
from math import radians
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
D=R/'15_Final_Renders/Technical';D.mkdir(parents=True,exist_ok=True)
def override(s,wire):
    m=bpy.data.materials.new('Topology · ink on bone' if wire else 'Basswood')
    m.use_nodes=True;tree=m.node_tree;n=tree.nodes;p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.58,.553,.497,1);p.inputs['Roughness'].default_value=.94
    if wire:
        w=n.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.64
        mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.77,.82,.83,1);mix.inputs[2].default_value=(.007,.018,.033,1)
        tree.links.new(w.outputs[0],mix.inputs[0]);tree.links.new(mix.outputs[0],p.inputs[0])
        p.inputs['Emission Strength'].default_value=.16;tree.links.new(mix.outputs[0],p.inputs['Emission Color'])
    s.view_layers[0].material_override=m
def specimen(s):
    s.view_layers[0].material_override=None
    for col in list(s.collection.children):col.hide_render=True
    def add(obj):s.collection.objects.link(obj);return obj
    c=add(bpy.data.objects.new('Material study',bpy.data.cameras.new('Material study')))
    c.data.type='ORTHO';c.data.ortho_scale=9.15;c.location=(0,-8,11)
    c.rotation_euler=(Vector((0,0,.27))-c.location).to_track_quat('-Z','Y').to_euler();s.camera=c
    l=add(bpy.data.objects.new('Raking softbox',bpy.data.lights.new('Raking softbox','AREA')))
    l.location=(-5,-2,6);l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler();l.data.size=4.4;l.data.energy=540
    def tile(x,y,z,w,h,d,k,r):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.dimensions=(w,h,d)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        o.data.materials.append(bpy.data.materials[k]);mod=o.modifiers.new('Round','BEVEL');mod.width=r;mod.segments=5
    tile(0,0,-.15,18,18,.24,'iron',.01)
    mats=['stone','trim','step','paving2','redbrick','stock','lead','bronze','iron','glass','bark','grass']
    for j,k in enumerate(mats):
        x=(j%4-1.5)*2.1;y=(1-j//4)*1.95
        tile(x,y,.094,1.993,1.816,.21,k,.027)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.544,location=(x,y,.74))
        o=bpy.context.object;o.data.materials.append(bpy.data.materials[k])
        for poly in o.data.polygons:poly.use_smooth=True
    (D/'Materials.txt').write_text('From back to front, left to right\n'+'\n'.join('   /   '.join(mats[i:i+4]) for i in (0,4,8)))
def main():
    import cameras
    bpy.ops.wm.open_mainfile(filepath=str(R/'10_Master_Scenes'/(sys.argv[1]+'.blend')))
    s=bpy.context.scene;s.cycles.device='CPU';s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.use_denoising=True
    s.render.use_persistent_data=False
    s.render.threads_mode='FIXED';s.render.threads=5
    for col in s.collection.children:
        if col.name.startswith(('11 Malet','06 Cruciform','06 West','09 Bloomsbury')):col.hide_render=True
    for o in bpy.data.objects:
        if o.name.startswith('Tilia • '):o.hide_render=True
    for name,i,w,spp in [('Clay',10,1600,4),('Wireframe',4,1664,4),('Materials',2,1920,8)]:
        if (D/(name+'.png')).is_file():continue
        s.render.resolution_x=w;s.render.resolution_y=w*9//16;s.cycles.samples=spp;s.camera=cameras.get(i)
        s.view_settings.exposure=-.1
        if name=='Wireframe':
            for col in s.collection.children:
                if not col.name.startswith(('02 Wilkins','03 Wilkins','11 Lighting','12 Cameras')):col.hide_render=True
        if name=='Materials':specimen(s)
        else:override(s,name=='Wireframe')
        s.render.filepath=str(D/(name+'.png'));t=time.time();bpy.ops.render.render(write_still=True)
        line=f'| {name} | CYCLES · CPU | {w}×{w*9//16} | {spp} | {time.time()-t:.1f} s | 15_Final_Renders/Technical |'
        with (R/'00_Project_Management/RENDER_LOG.md').open('a') as f:f.write(line+'\n')
        print(line,flush=True)
if __name__=='__main__':main()
