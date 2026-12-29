"""Performer instances. Native independent armatures, NLA clips, world-space
motion and stitched accessories. No runtime handler or external dependency.
"""
import sys,json,math,random
from pathlib import Path
import geo
import circulation as lanes
from math import pi,tau
from campus_api import CAMERAS,camera
import numpy as np
import bpy
SRC=lanes.ROOT/'Rehearsal.blend'
D=SRC.parents[2]
STAGE=lanes.ROOT/'marks.json'
def prepare():
 import life
 before=life.build
 def sitting(draft=False):
  # Keep the actual seated positions on the treads. The figures in the court
  # and peristyle are replaced by scan-based actors later in the build.
  old=life.instance
  def place(*args):
   if geo.GROUP.endswith('Upper flight'):old(*args)
  life.instance=place
  before(draft)
  life.instance=old
  for key in list(geo.DATA):
   if key[0]and key[0].startswith('Figure ')and int(key[0][7:9])>3:del geo.DATA[key]
 life.build=sitting
def build():
 for i,title,eye,target,mm,shift in [
  (284,'When the rain stops',(-6.17,-41.815,1.624),(3.13,-3.87,6.786),34.2,.117),
  (285,'The morning crowd',(2.304,-56.873,1.524),(-1.294,-9.117,5.032),57,.098),
  (286,'From the cloister',(-26.075,-24.041,1.76),(1.492,-15.246,2.911),51,.045),
  (287,'The hour between lectures',(-104.874,-69.547,1.674),(-37.865,-67.564,3.772),70,.037),
  (288,'Gower in the rain',(9.776,-68.393,1.568),(81.2,-69.216,3.794),67,.053),
  (289,'Outside the lodges',(7.475,-80.407,1.586),(-.124,-62.57,3.663),45,.084)]:
  camera(i,title,eye,target,mm);CAMERAS[i]['shift']=shift
def tint(m):
 if m.get('costume'):return
 m['costume']=True
 # A luminance multiplier, restricted to the torso with a smooth hem so
 # skin, shoes and hair keep their recorded colours.
 tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
 before=p.inputs['Base Color'].links[0].from_socket
 def node(name,x,y):
  a=tree.nodes.new('ShaderNode'+name);a.location=(x,y);return a
 link=tree.links.new
 info=node('ObjectInfo',-425,-10)
 tc=node('TexCoord',-1025,-262)
 sep=node('SeparateXYZ',-792,-293)
 link(tc.outputs['Generated'],sep.inputs[0])
 mask=node('ValToRGB',-565,-277)
 ramp=mask.color_ramp;ramp.interpolation='EASE'
 ramp.elements[0].position=.39;ramp.elements[1].position=.525
 ramp.elements.new(.765).color=(1,1,1,1)
 ramp.elements.new(.857).color=(0,0,0,1)
 link(sep.outputs[2],mask.inputs[0])
 mix=node('MixRGB',-65,42);mix.blend_type='MULTIPLY'
 # Protect fingers and exposed faces in the middle of a coat from garment colour.
 # A small red excess in the source suppresses this non-essential variation.
 rgb=node('SeparateColor',-895,-563);link(before,rgb.inputs[0])
 comp=node('Math',-682,-584);comp.operation='SUBTRACT'
 link(rgb.outputs[0],comp.inputs[0]);link(rgb.outputs[1],comp.inputs[1])
 m0=node('MapRange',-480,-614);link(comp.outputs[0],m0.inputs[0])
 m0.inputs[1].default_value=.0041;m0.inputs[2].default_value=.023
 m0.inputs[3].default_value=1.;m0.inputs[4].default_value=0.;m0.clamp=True
 eligible=node('Math',-166,-271);eligible.operation='MULTIPLY'
 link(mask.outputs[0],eligible.inputs[0]);link(m0.outputs[0],eligible.inputs[1])
 link(eligible.outputs[0],mix.inputs[0]);link(before,mix.inputs[1]);link(info.outputs['Color'],mix.inputs[2]);link(mix.outputs[0],p.inputs['Base Color'])
 p.location=(198,294);tree.nodes.get('Material Output').location=(550,293)
def animate(s,cam,report):
 if not STAGE.is_file():raise FileNotFoundError('Prepare the stage with tools/staging.py')
 plan=json.loads(STAGE.read_text())
 rows=plan['actors']
 if 'move_to_landing'in globals():
  for mark in rows:move_to_landing(mark)
 lib={}
 with bpy.data.libraries.load(str(SRC),link=False)as(a,b):
  b.collections=[c for c in a.collections if c.startswith('Cast ')]
 for col in b.collections:
  body=next(o for o in col.objects if o.type=='ARMATURE');raw=body['study']
  lib[raw]=(body,[o for o in col.objects if o.type=='MESH'])
 parent=bpy.data.collections.new('42 London life / Between lectures');s.collection.children.link(parent)
 subs={}
 for i,r in enumerate(rows):
  name='Walk %03d • '%(i+1)+r['place']
  body,parts=lib[r['role']]
  if r['place']not in subs:
   c=bpy.data.collections.new('42 London life / '+r['place']);parent.children.link(c);subs[r['place']]=c
  c=subs[r['place']]
  arm=body.copy()
  arm.name=name;arm.animation_data_clear()
  c.objects.link(arm);arm.show_in_front=False;arm.hide_render=True
  arm['walk_id']=i;arm['role']=r['role']
  root=bpy.data.objects.new('Path • '+name,None)
  root.empty_display_type='CIRCLE';root.empty_display_size=.29;c.objects.link(root)
  root['walk_id']=i;root['surface']='Walking circuit'if r.get('circuit')else'Conversational posture'
  arm.parent=root;arm.location=(0,0,0);arm.rotation_euler=(0,0,0)
  scale=r.get('scale',1.);arm.scale=(scale,scale,scale)
  for part in parts:
   ob=part.copy();ob.parent=arm;ob.name=name+' / '+part.name
   c.objects.link(ob);ob['walk_id']=i;ob.color=(*r.get('tint',[1]*3),1.)
   for m in ob.modifiers:
    if m.type=='ARMATURE':m.object=arm
   if ob.get('study'):tint(ob.data.materials[0])
  a=body.animation_data.action
  period=lanes.strideperiod(r);offset=r.get('offset',0.)*period
  data=arm.animation_data_create()
  tk=data.nla_tracks.new();tk.name='Motion in place'
  strip=tk.strips.new('Steps'if r.get('circuit')else'Gesture',int(-37.-offset),a)
  strip.scale=period/body['period'];strip.repeat=980.;strip.extrapolation='HOLD'
  if r.get('circuit'):
   length,T=lanes.period(r);root['period']=T;root['length']=float(length);root['speed']=float(length*24./T)
   stamps=list(range(0,T,2 if r.get("surface") else 5))+[T]
   xyz,yaw=lanes.poses(r,np.array(stamps))
   from fastcurves import curves
   for cr in curves(root,np.asarray(stamps)+1,{'location':xyz,('rotation_euler',2):yaw}):
    mod=cr.modifiers.new(type='CYCLES')
    if cr.data_path=='rotation_euler':mod.mode_before=mod.mode_after='REPEAT_OFFSET'
  else:
   root.location=r['stand'][:3];root.rotation_euler.z=r['stand'][3]
  r['node']=root.name;r['step_frames']=round(float(period),4)
 # Discard only the unused templates. Linked mesh datablocks remain editable.
 clean=[ob for b,parts in lib.values()for ob in [b,*parts]]
 bpy.data.batch_remove(ids=clean)
 for col in list(bpy.data.collections):
  if col.name.startswith('Cast ') and not col.objects:bpy.data.collections.remove(col)
 bpy.data.texts.new('03 • Cast credits.txt').write(__import__('roster').CREDIT+'\nSee 20_London/CORE.md for source IDs, attribution and reproduction.')
 report['actors']=rows;report['blocking']=plan.get('check',{})
 print('Performers',len(rows),'of which',sum('circuit'in q for q in rows),'travel',flush=True)
