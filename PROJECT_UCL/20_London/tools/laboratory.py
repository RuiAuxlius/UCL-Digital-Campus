from pathlib import Path
import bpy
import numpy as np,math
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.world=bpy.data.worlds.new('Study');s.world.use_nodes=True
w=s.world.node_tree.nodes.new('ShaderNodeTexSky')
print('SKY',w.sky_type,[j.identifier for j in w.bl_rna.properties['sky_type'].enum_items])
print([(j.identifier,str(getattr(w,j.identifier))[:17])for j in w.bl_rna.properties if j.identifier in ('air_density','ozone_density','dust_density','altitude','aerosol_density','sun_rotation','sun_elevation','sun_disc','sun_size','sun_intensity','sun_direction','sun_diameter','turbidity','ground_albedo','sun_intensity','atmosphere_density')])
print('Compositor',hasattr(s,'compositing_node_group'),hasattr(s,'node_tree'))
print('View',[(k.name)for k in s.view_settings.bl_rna.properties['view_transform'].enum_items])
t=bpy.data.node_groups.new("Haze", "CompositorNodeTree")
for n in ['CompositorNodeRLayers','CompositorNodeMixRGB','ShaderNodeMix','ShaderNodeMath','ShaderNodeMapRange','CompositorNodeGlare','CompositorNodeDenoise','ShaderNodeRGBToBW','CompositorNodeColorBalance','CompositorNodeCurveRGB','CompositorNodeTonemap']:
 try:o=t.nodes.new(n)
 except Exception as e:print('reject',n);continue
 print(n,','.join(k.name for k in o.inputs),'/ ',','.join(k.name for k in o.outputs)[:132])
for path in sorted(list((D/'textures').glob('*hdri.hdr'))+list((D.parent/'08_Textures').glob('*hdri.hdr'))):
 im=bpy.data.images.load(str(path))
 X,Y=im.size;v=np.empty(X*Y*4,np.float32);im.pixels.foreach_get(v)
 rgb=v.reshape(Y,X,4)[Y//2:,:,:3];y=rgb@np.array([.212,.714,.074],'f4');j,i=np.unravel_index(np.argmax(y),y.shape)
 print('SKYLIGHT',path.stem,round(i*360/X,2),round(j*180/Y,2),np.round(np.percentile(y,[10,50,90,99,100]),3),np.round(rgb[:Y//8].mean((0,1)),3))
 bpy.data.images.remove(im)

