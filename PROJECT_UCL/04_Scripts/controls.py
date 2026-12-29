"""Install an opt-in Text Editor tool and editable Geometry Nodes precipitation."""
import bpy,random,math
from pathlib import Path
def particles(s,snow):
    rng=random.Random(5 if snow else 11)
    name='11 Snow • Flurries' if snow else '11 Rain • Droplets'
    col=bpy.data.collections.new(name);s.collection.children.link(col)
    me=bpy.data.meshes.new(name+' / Seeds')
    pts=[(rng.uniform(-48,48),rng.uniform(-53,-10.5),rng.uniform(.08,24)) for i in range(20400 if snow else 31500)]
    me.from_pydata(pts,[],[]);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    ob.hide_select=True
    mat=bpy.data.materials.new('Snow crystals' if snow else 'Condensate');mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.93,.96,.99,1) if snow else (.59,.68,.81,1)
    p.inputs['Roughness'].default_value=.3 if snow else .085;p.inputs['Metallic'].default_value=.12
    p.inputs['Transmission Weight'].default_value=.02 if snow else .47;p.inputs['IOR'].default_value=1.333
    tree=bpy.data.node_groups.new(name,'GeometryNodeTree')
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    mo=ob.modifiers.new('Atmosphere • falling field','NODES');mo.node_group=tree
    nt=tree.nodes;ln=tree.links
    def n(k,x,y):
        a=nt.new(k);a.location=(x,y);return a
    gi=n('NodeGroupInput',-900,260);go=n('NodeGroupOutput',780,230)
    pos=n('GeometryNodeInputPosition',-920,0);tm=n('GeometryNodeInputSceneTime',-912,-151)
    translation=n('ShaderNodeVectorMath',-691,-112);translation.operation='SCALE'
    translation.inputs[0].default_value=(.23,-.18,-.93) if snow else (.62,.12,-6.81)
    ln.new(tm.outputs['Seconds'],translation.inputs['Scale'])
    off=n('ShaderNodeVectorMath',-475,24);off.operation='ADD';ln.new(pos.outputs[0],off.inputs[0]);ln.new(translation.outputs[0],off.inputs[1])
    wrap=n('ShaderNodeVectorMath',-268,-14);wrap.operation='WRAP';ln.new(off.outputs[0],wrap.inputs[0]);wrap.inputs[1].default_value=(48,-10.5,24);wrap.inputs[2].default_value=(-48,-53,.04)
    sp=n('GeometryNodeSetPosition',-30,278);ln.new(gi.outputs[0],sp.inputs['Geometry']);ln.new(wrap.outputs[0],sp.inputs['Position'])
    ico=n('GeometryNodeMeshIcoSphere',-53,-176);ico.inputs['Subdivisions'].default_value=1
    sm=n('GeometryNodeSetMaterial',163,-103);sm.inputs['Material'].default_value=mat;ln.new(ico.outputs['Mesh'],sm.inputs[0])
    inst=n('GeometryNodeInstanceOnPoints',465,231)
    ln.new(sp.outputs[0],inst.inputs['Points']);ln.new(sm.outputs[0],inst.inputs['Instance'])
    inst.inputs['Scale'].default_value=(.016,.015,.012) if snow else (.0018,.0018,.056)
    inst.inputs['Rotation'].default_value=(.016,-.09,0);ln.new(inst.outputs[0],go.inputs[0])
    col.hide_render=col.hide_viewport=True
def install(s,root):
    particles(s,False);particles(s,True)
    weather=(root/'04_Scripts/weather.py').read_text().replace('from finishes import tex','def tex(file): return bpy.data.images[file]')
    weather=weather[:weather.index('def install(')]+weather[weather.index('def apply('):]
    code="""# PROJECT UCL  •  Edit the values below and choose Text > Run Script (Alt-P).
# No automatic execution. The packaged scene renders without enabling scripts.
SETTING = 'rain'  # overcast, rain, drizzle, summer, autumn, winter, blue, night, snow
CAMERA = 2        # 1–32 fixed views except 11, 21 and 28, the moving camera
DAY_SEQUENCE = False  # set True with camera 11 or 28 on a fresh working copy. Adds lighting keys.
PEOPLE = True
BANNERS = True
QUALITY = 'review'  # preview, review, print
"""+weather+"\n"+(root/'04_Scripts/daylight.py').read_text()+"""
scene=bpy.context.scene
apply(scene,SETTING)
scene.camera=next(o for o in scene.objects if o.name.startswith('CAM %02d ·'%CAMERA))
scene.frame_end={21:3840,28:1440}.get(CAMERA,2688)
if DAY_SEQUENCE:animate_day(scene,CAMERA)
for collection in bpy.data.collections:
    if collection.name.startswith('10 Life'):collection.hide_render=collection.hide_viewport=not PEOPLE
    if 'bicenten' in collection.name.lower() or 'ucl200' in collection.name.lower():collection.hide_render=collection.hide_viewport=not BANNERS
width,samples={'preview':(960,4),'review':(1920,12),'print':(3840,24)}[QUALITY]
scene.render.resolution_x=width;scene.render.resolution_y=width*9//16;scene.cycles.samples=samples
"""
    txt=bpy.data.texts.new('00 • UCL Studio.py');txt.write(code);txt.use_fake_user=True
    for sc in bpy.data.screens:
        for ar in sc.areas:
            if ar.type=='TEXT_EDITOR':ar.spaces.active.text=txt
    (root/'11_Lighting/UCL_Studio.py').write_text(code)
    read=bpy.data.texts.new('01 • START HERE.txt');read.write('PROJECT UCL   /   After rain, Bloomsbury\n\nThe master opens at the quad. CAM 11 is the live camera track, 1–1752 is the unbroken walk. Choose the Scripting workspace and run 00 • UCL Studio.py to set a weather state. All sky and material dependencies packed. Metric local frame. The model is an interpretation, not a measured survey. See README and the evidence ledger.\n© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright')
