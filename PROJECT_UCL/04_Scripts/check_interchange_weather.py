"""Audit the archived wet-weather GLB against the saved and season-switched Blender scene.

Run with project Python. A fresh process never writes a modified Blender source.
    python check_interchange_weather.py UCL_007 --output ../17_Exports/UCL_Bloomsbury_Extended.glb
"""
from pathlib import Path
from collections import Counter
import argparse, json, struct, hashlib, sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import weather

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('scene')
parser.add_argument('--output', required=True, type=Path, help='Existing GLB being tested')
args=parser.parse_args()
src=ROOT/'10_Master_Scenes'/(Path(args.scene).stem+'.blend')
out=args.output.resolve()
qa=ROOT/'16_QA'
record=json.loads((qa/(out.stem+'_interchange.json')).read_text())
def digest(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
assert record['sha256_source']==digest(src) and record['sha256_glb']==digest(out)
with out.open('rb') as fp:
    tag,v,_,ln,_=struct.unpack('<4s4I',fp.read(20))
    assert tag==b'glTF' and v==2
    gltf=json.loads(fp.read(ln))
assert gltf['asset']['extras']['source']==src.name
def family(name):
    if name.startswith('leaf'):return 'foliage'
    if name in ('glow','signalRed','signalGreen'):return 'luminous_geometry'
    return ''
def freeze(counter):
    return dict(sorted(counter.items()))
def summarise(named_by_material):
    return {k:{'placements':sum(v.values()),'unique':len(v),'object_name_digest':hashlib.sha256(json.dumps(freeze(v),sort_keys=True).encode()).hexdigest()} for k,v in sorted(named_by_material.items())}
def blank():return {k:Counter() for k in ('foliage','luminous_geometry')}
inventory=blank()
materials=Counter()
for n in gltf['nodes']:
    if 'mesh' not in n:continue
    me=gltf['meshes'][n['mesh']]
    for p in me['primitives']:
        name=gltf['materials'][p['material']]['name']
        if group:=family(name):
            inventory[group][me['name']]+=1
            materials[name]+=gltf['accessors'][p['indices']]['count']//3
assert 'KHR_lights_punctual' not in gltf.get('extensionsUsed',[])
assert not ({'Snow crystals','Condensate'} & {m['name'] for m in gltf['materials']})
bpy.ops.wm.open_mainfile(filepath=str(src))
sc=bpy.context.scene
sc.frame_set(1)
def audit():
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    seen=blank()
    for i in dg.object_instances:
        ob=i.object
        if ob.type!='MESH' or ob.hide_render or not i.show_self:continue
        if i.is_instance and i.parent and i.parent.hide_render:continue
        m=ob.active_material
        if m and (group:=family(m.name)):
            seen[group][ob.original.name]+=1
    leaves=[o for o in bpy.data.objects if o.type=='MESH' and o.active_material and family(o.active_material.name)=='foliage']
    lights=[o for o in sc.objects if o.type=='LIGHT']
    hidden=lambda o: bool(o.hide_viewport or o.hide_render or any(c.hide_viewport or c.hide_render for c in o.users_collection))
    atm={c.name:dict(render_hidden=c.hide_render,viewport_hidden=c.hide_viewport) for c in sc.collection.children if c.name.startswith(('11 Rain','11 Snow'))}
    return dict(weather=sc.get('Weather'),visible=summarise(seen),
        unique_leaf_objects=len(leaves),hidden_leaf_objects=sum(hidden(o) for o in leaves),
        precipitation=atm,light_objects=len(lights),hidden_lights=sorted(o.name for o in lights if hidden(o)),
        lights_with_positive_energy=sum(o.data.energy>0 for o in lights),solar_irradiance=bpy.data.lights['Solar key'].energy,
        power_digest=hashlib.sha256(json.dumps({o.name:o.data.energy for o in lights},sort_keys=True).encode()).hexdigest(),
        wetness=bpy.data.materials['paving2'].node_tree.nodes['Surface water'].outputs[0].default_value,
        sky=sc.world.node_tree.nodes['Radiance'].image.name)
states={'saved':audit()}
for key in ['winter','summer','rain']:
    weather.apply(sc,key)
    states[key]=audit()
a,w,s,r=[states[k] for k in ('saved','winter','summer','rain')]
as_glb=summarise(inventory)
checks={
 'saved_after_rain':a['weather']=='rain' and a['wetness']>.95,
 'no_precipitation_clouds':len(a['precipitation'])==2 and all(all(i.values()) for i in a['precipitation'].values()),
 'seasonal_leaves_hidden_in_winter':w['visible']['foliage']['placements']==0 and w['hidden_leaf_objects']==a['unique_leaf_objects']>0,
 'leaves_return_in_summer':s['visible']['foliage']==a['visible']['foliage'] and a['visible']['foliage']['placements']>0,
 'all_rain_leaves_visible':a['hidden_leaf_objects']==0,
 'lights_have_no_suppression':all(x['light_objects'] and not x['hidden_lights'] for x in states.values()) and a['solar_irradiance']>0,
 'luminous_geometry_persists':all(x['visible']['luminous_geometry']==as_glb['luminous_geometry'] for x in states.values()),
 'restored_rain_identical':a==r,
 'saved_matches_glb_by_name_and_placement':a['visible']==as_glb,
 'triangles_match_binary':all(t==record['materials'][k] for k,t in materials.items()) and len([k for k in materials if k.startswith('leaf')])==5,
 'source_unchanged':digest(src)==record['sha256_source']}
proof=dict(source=src.name,glb=out.name,source_digest=record['sha256_source'],output_digest=record['sha256_glb'],
    scope='Frame 1 visible geometry and practical-light meshes. Actual lights and the sky remain in the Blender scene.',
    blender=bpy.app.version_string,states=states,glb_visible=as_glb,triangles=freeze(materials),checks=checks,passed=all(checks.values()))
(qa/(out.stem+'_visibility.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2))
print(json.dumps(checks),flush=True)
if not proof['passed']:raise ValueError('Season or lighting mismatch. See the visibility report.')
