"""Author, archive, reopen and inspect small street studies.
Usage in 20_London:
  ../../.venv/bin/python -B fronts/workshop.py school --build --images 2101 2102
The shading file is shared by the full scene and the independent study.
"""
from pathlib import Path
import sys,os,math,hashlib,time,json,importlib,numpy as np
from math import sin,cos,pi
import bpy
from mathutils import Vector
from archive import W,triangles,sha
from form import g,D,F
from fabric import finish,ambience
from clip import part
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def make_layer(mod):
 assert not g.DATA and not g.REFS and not g.TEXT
 mod.build()
 n=sum(len(q[2])for q in g.DATA.values())
 v=sum(len(q[0])//3 for q in g.DATA.values())
 names=sorted({k[2]for k in g.DATA})
 refs=len(g.REFS)
 # An explicit collection root keeps the addition reversible in the master.
 s=bpy.context.scene
 old=set(s.collection.children)
 campus=hasattr(mod,'MATERIALS')
 if campus:
  from archive import Writer
  from coatings import named
  writer=Writer(mod)
  packet=writer.data()
  filename=W/(mod.name+'.glb');record=writer.record(filename,packet)
  tmp=filename.with_suffix('.upload');tmp.write_bytes(packet);tmp.replace(filename)
  (F/(mod.name+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1)+'\n')
  del writer,packet
 groups=g.compile_scene(lambda key:finish(key,mod.base,mod if campus else None))
 g.REFS.clear();g.TEXT.clear()
 root=bpy.data.collections.new('172  /  '+mod.name);s.collection.children.link(root)
 for c in list(s.collection.children):
  if c not in old and c!=root:root.children.link(c);s.collection.children.unlink(c)
 for ob in root.all_objects:
  ob['frontage']=mod.name
 for c in root.children:
  c.asset_mark();c.asset_data.description='Project UCL · '+mod.name+' / '+c.name
 anchor=bpy.data.objects.new('Datum • '+mod.name,None);anchor.empty_display_size=.35
 for ob in list(root.all_objects):ob.parent=anchor
 root.objects.link(anchor)
 if campus and callable(getattr(mod,'lights',None)):
  kit=bpy.data.collections.new(mod.base+' • luminaire photometry');root.children.link(kit)
  for tag,xyz,w,h,power,colour in mod.lights():
   assert w>0 and h>0 and 0<power<4000 and len(colour)==3,(mod.name,tag,power)
   nm=mod.base+' | '+tag
   data=bpy.data.lights.new(nm,'AREA');data.energy=power;data.color=colour
   data.shape='RECTANGLE';data.size=w;data.size_y=h
   ob=bpy.data.objects.new(nm,data);ob.parent=anchor;ob.location=xyz
   ob['frontage']=mod.name;kit.objects.link(ob)
 record=json.loads((F/(mod.name+'.json')).read_text())
 assert digest(W/(mod.name+'.glb'))==record['sha256']
 assert refs==record['instances']
 record.update(collection=root.name,datum=anchor.name,polygons=n,vertices=v,finishes=[named(mod,m) if campus else mod.base+' • '+m for m in names],lights=len(kit.objects)if campus and callable(getattr(mod,'lights',None))else 0)
 root['glb_sha256']=record['sha256'];root['origin']=mod.foot[0];root['yaw']=mod.ang
 return anchor,record
def exterior(mod):
 c=bpy.data.collections.new('175  /  Adjacent fabric  •  UCL_011');bpy.context.scene.collection.children.link(c)
 new=mod.name=='Malet Place'
 gordon=mod.name=='Gordon Square'
 if gordon:
  from clip import square
  v,color=square()
 elif new:v,color=part('ford',((-4.332,-8.137,-.593),(52.264,13.974,25.037)),range(2869,2901))
 else:v,color=part('74')
 # Join by albedo. The working surround is only for inspection of the street
 # edge in the workshop. In the master the original geometry stays in place.
 lights=((v.mean(axis=1)[:,1]<-2.74)&(v.mean(axis=1)[:,2]>.288))
 table=[('Existing street',~lights),('Street lamp',lights)]
 if new:table=[('011   /   Malet gate and surroundings',np.ones(len(v),dtype=bool))]
 if gordon:table=[('011   /   Student Centre and adjoining fabric',np.ones(len(v),dtype=bool))]
 for idx,(tag,mask)in enumerate(table):
  a=v[mask].reshape(-1,3).astype('f4');num=len(a);count=num//3
  m=bpy.data.meshes.new(tag);m.vertices.add(num);m.vertices.foreach_set('co',a.ravel())
  m.loops.add(num);m.loops.foreach_set('vertex_index',np.arange(num,dtype='i4'))
  m.polygons.add(count);m.polygons.foreach_set('loop_start',np.arange(0,num,3,dtype='i4'))
  m.update(calc_edges=True)
  col=np.ones((num,4),dtype='f4');col[:,:3]=np.repeat(color[mask],3,axis=0)
  mo=m.color_attributes.new(name='Connected fabric',type='FLOAT_COLOR',domain='POINT');mo.data.foreach_set('color',col.ravel())
  mat=bpy.data.materials.new(tag);mat.diffuse_color=(.458,.416,.364,1);mat.use_nodes=True
  tree=mat.node_tree
  N=tree.nodes.new('ShaderNodeVertexColor');N.layer_name=mo.name;N.location=(-364,189)
  tree.links.new(N.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color']);m.materials.append(mat)
  ob=bpy.data.objects.new(tag,m);c.objects.link(ob)
  if idx:ob.hide_render=True;ob.hide_viewport=True
 return len(v)
def local_cameras(mod):
 if mod.name=='Huntley Street':return [
  (2100,'University Street return',(-8.99,-11.25,1.717),(7.29,-.371,7.076),17.32),
  (2101,'Ionic entrance',(8.081,-9.306,1.806),(11.299,-.817,3.606),21.138),
  (2102,'The old sitting room',(6.616,-5.816,1.649),(3.711,-.56,2.267),31.82),
  (2103,'Volutes and reeds',(5.81,-3.618,2.785),(4.655,-1.118,2.904),54.47),
  (2104,'The name of the house',(12.21,-8.066,5.219),(11.208,-1.824,6.633),42.83),
  (2105,'Segmental pediment',(15.011,-8.194,10.482),(11.343,-.424,10.919),37.21),
  (2106,'Flemish bond',(4.519,-1.961,9.752),(5.074,-.156,9.463),48.54),
  (2107,'Fanlight and barrel',(11.026,-4.831,1.791),(11.18,-.63,4.3),25.11),
  (2108,'Rail and spear',(3.148,-3.277,1.733),(4.804,-1.367,1.46),40.99),
  (2109,'Upper cornice and quoin',(-2.495,-5.65,14.244),(1.449,-.218,15.13),31.05),
  (2110,'Doors at no 74',(12.693,-4.981,1.614),(11.217,-.332,1.861),30.11),
  (2111,'Huntley to the double bow',(19.105,-8.316,1.684),(11.708,-.42,3.426),18.72)]
 return mod.cameras()
def frame(target,xyz,number,name,col,mm):
 u=bpy.data.cameras.new(name);u.sensor_width=36.;u.display_size=.193;u.lens=mm;u.clip_start=.023;u.clip_end=3300
 q=bpy.data.objects.new('CAM %d · '%number+name,u);col.objects.link(q)
 A=Vector(target)-Vector(xyz)
 q.location=xyz;q.rotation_euler=A.to_track_quat('-Z','Y').to_euler();q['ev']=0.;q['plate']=number
 u.dof.focus_distance=A.length;u.dof.aperture_fstop=8.3;u.dof.aperture_blades=8
 return q
def angles(mod,installed=False):
 t=bpy.data.collections.new('173  /  '+mod.name+' • lenses');bpy.context.scene.collection.children.link(t)
 data=local_cameras(mod)
 if not installed and mod.name=='Gordon Square':data+=mod.extra()
 elif not installed and mod.name=='Malet Place':data+=[(2152,'Three heights',(24.414,-65.102,17.821),(23.96,2.,6.669),42.65),(2153,'Along the roofscape',(59.52,-28.06,23.141),(23.99,3.683,6.824),29.34)]
 elif not installed:data+=[(2112,'Workshop axonometric',(27.544,-38.551,22.844),(11.,-.053,10.316),41.4),(2113,'True elevation',(10.941,-54.,10.443),(10.941,0.,10.443),39.74)]
 def to(q):
  x,y,z=q
  if not installed:return tuple(q)
  return (mod.foot[0][0]+x*cos(mod.ang)-y*sin(mod.ang),mod.foot[0][1]+x*sin(mod.ang)+y*cos(mod.ang),z)
 cs={};labels={}
 for nr,name,eye,aim,mm in data:
  v=to(eye);a=to(aim);o=frame(a,v,nr,name,t,mm)
  cs[nr]=o;labels[str(nr)]=dict(name=name,eye=v,target=a,lens=mm)
  if nr==2192:o.data.type='ORTHO';o.data.ortho_scale=82.491
  if nr==2152:o.data.type='ORTHO';o.data.ortho_scale=53.19
  if nr==2113:o.data.type='ORTHO';o.data.ortho_scale=42.14
 return cs,labels
def scene_build(mod):
 s=bpy.context.scene;s.name='74   •   The Nurses’ Home'
 s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS';s.render.fps=24;s.frame_end=1
 s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.use_denoising=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX'
 try:s.view_settings.look='AgX - Medium High Contrast'
 except TypeError:pass
 s.view_settings.exposure=.14
 ford=mod.name=='Malet Place'
 gordon=mod.name=='Gordon Square'
 ambience(s,fixture=not (ford or gordon))
 anchor,rec=make_layer(mod)
 rec['surround']=exterior(mod)
 cameras,rec['cameras']=angles(mod)
 if gordon:
  s.name='01    /    Gordon Square   ·   16 to 26'
  s.camera=cameras[2181]
  s.view_settings.exposure=.09
  s['Survey file']=rec['file'];s['Source']=rec['sha256'];s['Origin']=mod.foot[0];s['Angle to London (radians)']=mod.ang
  text=bpy.data.texts.new('00   •   GORDON SQUARE.txt')
  text.write("""GORDON SQUARE    /    WEST SIDE    ·    PROJECT UCL

Walk the five pairs at 16–25, then look for the change in brick, cornice,
rail and threshold at 26. The area gates look down onto working light wells.
The reverse is a reconstruction of the court beside the Medawar Building,
including the locations behind Nos 18–19 and 21.
This is a study of the exterior. Window pockets are not full interiors.
Counts, building names, map evidence and limits are in fronts/Gordon.md.

Collection 172 holds the editable street and 173 the cameras.
175 holds a cut of the original neighbouring streets and Student Centre.
2180 to 2191 and 2194 to 2196 are also installed in the London master.
2192 is a true elevation. Use a 3.1 to 1 aspect for the clearest view.
2193 is the oblique roof study.

© OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright
Environment Agency composite digital terrain and surface models, OGL v3.
Reference views by Paul the Archivist, via Wikimedia Commons. Photographs
are not used as geometry or textures. See the reference inventory for links.
Poly Haven materials CC0. Letter outlines from DM Sans under OFL.
""")
 elif ford:
  s.name='01    /    Malet Place   ·   Block U'
  s.camera=cameras[2141]
  s.view_settings.exposure=.32
  s['Survey file']=rec['file'];s['Source']=rec['sha256'];s['Origin']=mod.foot[0];s['Angle to London (radians)']=mod.ang
  s['Old facade packets']='2869 to 2900 removed'
  text=bpy.data.texts.new('00   •   MALET PLACE.txt')
  text.write("""MALET PLACE    /    BLOCK U    ·    PROJECT UCL

The former factory on the east of Malet Place is three storeys high.
The older four-storey houses face Torrington Place. A low link lies between.
See 20_London/fronts/Malet.md for the 1931 plan, photo references and
the three public roof samples. Estimated apertures, glass and finishes.
Turn off 175 for the facade alone. Original terrain remains intact.
Cameras 2140 to 2151 are also installed in the main model.
2152 and 2153 show the whole reconstructed frontage from outside its street.

© OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright
Environment Agency composite terrain and surface models, OGL v3.
Poly Haven materials CC0. DM Sans outlines licensed under OFL.
""")
 else:
  s.camera=cameras[2101]
  import westlight74 as daylight
  rec['daylight']=daylight.bake(s,cameras[2100])
 if not (ford or gordon):
  s['Survey file']=rec['file'];s['Source']=rec['sha256'];s['West origin']=mod.foot[0];s['Angle to London (radians)']=mod.ang
  note=bpy.data.texts.new('00 • HUNTLEY STREET.txt');note.write("""UCL MEDICAL SCHOOL     /     74 HUNTLEY STREET
Former Nurses’ Home, 1906–07. Public frontage only.
The street elevations, doorway, bows and upper levels are reconstructed.
Later fenestration, door hardware, colours and roofline are approximate.

Collection 172 contains the new model. The pivot is the University Street
corner. In this workshop the long window wall follows +X. Z points up.
In UCL London transform it by the rotation and translation on the scene.
The glTF already uses that placement. Keep both sets of units in metres.

The setting in collection 175 is a clipped section of the UCL_011 meshes.
Enable the lamp there to include the foreground street lamp.
The 14 lenses are in 173.
Scene 02 is a daylight study with 288 editable poses. Select P01 to see
22 numeric channels at the same instant, from weather to the inner lining.
One frame is 5 minutes UTC on 22 June. The three peaks have timeline markers.
The distant building layer casts shadows only. Power scaled for photography. Select a camera then press Ctrl + NumPad 0.
Choose camera 2113 for an orthographic elevation.

Survey, coordinate anchors and the west-facing wall energy experiment
are in 20_London/fronts/README.md and index.html.
© OpenStreetMap contributors. https://www.openstreetmap.org/copyright
CC0 HDRI overcast_soil_puresky and sandstone_cracks maps via Poly Haven.
Carved lettering drawn from Shippori Mincho and DM Sans (OFL).
""")
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    v=a.spaces.active;v.clip_start=.021;v.clip_end=380.;v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA'
 bpy.data.orphans_purge(do_recursive=True);bpy.ops.file.pack_all()
 return rec
def verify(mod):
 s=bpy.context.scene
 assert len(s.objects)>110
 missing=[t.name for t in bpy.data.images if t.source=='FILE'and not t.packed_file]
 assert not missing and not bpy.data.libraries
 ref=json.loads((F/(mod.name+'.json')).read_text())
 ford=mod.name=='Malet Place';gordon=mod.name=='Gordon Square'
 first=2180 if gordon else 2140 if ford else 2100
 expected={str(p[0])for p in mod.cameras()+mod.extra()} if gordon else {str(k) for k in range(first,first+14)}
 cams={str(o['plate']):o for o in s.objects if o.type=='CAMERA'}
 assert set(cams)==expected and s.camera==cams[str(first+1)]
 assert s['Source']==ref['sha256']
 assert sum(bool(v.instance_collection)for v in (bpy.data.objects if gordon else s.objects))==ref['instances']
 assert all('Principled BSDF'in m.node_tree.nodes for m in bpy.data.materials)
 # Read instructions, independent meshes and registered instances after reopen.
 pack=[im.name for im in bpy.data.images if im.packed_file]
 assert len(pack)>=3
 unique=sum(len(m.polygons)for m in bpy.data.meshes)
 import westlight74 as daylight
 return dict(solar=None if (ford or gordon) else daylight.verify(),version=bpy.app.version_string,packed=pack,objects=len(bpy.data.objects),meshes=len(bpy.data.meshes),materials=len(bpy.data.materials),polygons=unique,assets=sum(bool(c.asset_data)for c in bpy.data.collections),views=len(cams))
def main():
 import argparse
 ap=argparse.ArgumentParser()
 ap.add_argument('module');ap.add_argument('--build',action='store_true')
 ap.add_argument('--images',nargs='+',type=int,default=[]);ap.add_argument('--width',type=int,default=1040);ap.add_argument('--spp',type=int,default=8)
 ap.add_argument('--metal',action='store_true');ap.add_argument('--tag',default='West')
 a=ap.parse_args();mod=importlib.import_module(a.module);dest=W/(mod.name+'.blend');report=D/'logs'/(mod.name+'.json')
 if a.build:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  r=scene_build(mod)
  bpy.context.preferences.filepaths.save_version=0
  temp=dest.with_name(dest.stem+'.pre.blend')
  bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)
  bpy.ops.wm.open_mainfile(filepath=str(temp),load_ui=False,use_scripts=False);r['readback']=verify(mod)
  r['blend']=dest.name;r['blend_sha256']=digest(temp);temp.replace(dest)
  report.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
 else:
  bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
  r=json.loads(report.read_text());assert r['blend_sha256']==digest(dest)and verify(mod)==r['readback']
 print('Verified',dest,r['readback'],flush=True)
 if not a.images:return
 s=bpy.context.scene
 if a.metal:
  p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices();p.metalrt='OFF';p.kernel_optimization_level='OFF'
  assert any(k.type=='METAL'for k in p.devices)
  for k in p.devices:k.use=k.type=='METAL'
  s.cycles.device='GPU'
 s.render.threads_mode='FIXED';s.render.threads=4
 s.cycles.denoising_use_gpu=a.metal;s.cycles.samples=a.spp;s.render.use_persistent_data=True
 for i in a.images:
  s.camera=next(o for o in s.objects if o.type=='CAMERA'and o['plate']==i)
  s.render.resolution_x=a.width;s.render.resolution_y=round(a.width/(3.095 if i==2192 else 16./9))
  s.render.filepath=str(D/'proofs'/(a.tag+'-%d.png'%i));bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
