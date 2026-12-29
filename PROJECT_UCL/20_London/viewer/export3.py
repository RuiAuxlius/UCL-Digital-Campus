"""Build the native 3D archive from an actual packed Blender file.
    python viewer/export3.py UCL_011 visitor/Bloomsbury
    python viewer/export3.py UCL_East_002 visitor/Stratford --east
UCL444V1 packet layout is unchanged. All positions are metres; normals signed
bytes. A small flags word in the old padding records the extent and life cycle.
The packed file is opened read-only. Backend motion and signal heads have
their own scene packets and must not appear a second time in scene.ucl.
"""
import argparse,sys,hashlib,json,os,time,re,struct,collections,math,itertools
from pathlib import Path
from array import array
import numpy as np
HERE=Path(__file__).resolve().parent
D=HERE.parent
ROOT=D.parent
sys.path.insert(0,str(D/'fronts'))
from coatings import surface as street_material
OLD=ROOT/'04_Scripts'
pp=argparse.ArgumentParser(description=__doc__)
pp.add_argument('version');pp.add_argument('out',type=Path)
pp.add_argument('--test',action='store_true')
pp.add_argument('--east',action='store_true')
pp.add_argument('--leaves',type=float,default=.89)
pp.add_argument('--skip-textures',action='store_true')
pp.add_argument('--skip-city',action='store_true',help='Debugging small modules')
pp.add_argument('--tracks-only',action='store_true')
pp.add_argument('--static-only',action='store_true')
pp.add_argument('--only',default='',help='For direct inspections only. Match object or group names.')

a=pp.parse_args()
assert 0.<a.leaves<=1. and not(a.static_only and a.tracks_only)
base=D/'east'if a.east else D
src=(base/'tests'if a.test else ROOT/'10_Master_Scenes')/(a.version+'.blend')
with (base/'logs'/(a.version+'.json')).open()as f:info=json.load(f)
with src.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==info['sha256']
out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
clock=time.monotonic()
def tell(*z):print('%.2fs'%(time.monotonic()-clock),*z,flush=True)
def document(name,obj,indent=1):
 p=out/name;tmp=p.with_suffix(p.suffix+'.tmp')
 tmp.write_text(json.dumps(obj,indent=indent,ensure_ascii=False,allow_nan=False))
 tmp.replace(p)
# Optical material tags 0–21 keep the first two generations intact.
# Class 23 carries the colours of Gaia on the vertices, 24 the cloth of the flag.
DYNAMICS={'vehRed','vehAmber','vehGreen','walkRed','walkGreen'}
REDUCE_SHADOW=1
DISTRICT=2
BLOSSOM=4
SASH=8
SMALL=16
GROUND=32
MAYBE_ROOM=64
TINY=128
WATER=256
LEAF=512
EXCLUDED=0x80000000
def classify(m,ob,key):
 if m and (study:=street_material(m.name)) is not None:return study[0]
 n=key.lower()
 if key=='uBlueMarble':return 23
 if a.version=='UCL_016':
  if n in ('weburgundy','wepoppy','werose','wecherry','weruby','wecarpet','wemask','weblackbox'):return 16
  if n in ('webrass','webronze','wemirror','wepassalloy','wealuminium'):return 45
  if n in ('orlino','orlinoleum','orvinyl','orrubber'):return 47
  if n in ('oroak','ordeck','wedeck','weveneer','wemaple','weoak'):return 15
 # Material names in the west court are more specific than the general
 # suffix rules. Carved leaves in a cornice must stay attached to the stone.
 if not a.east:
  if n in ('bed01','bed02','bed03','bed04','bed05'):return 34
  if n.startswith(('flute_','carving_','acanthus'))or n in ('wcleaf','wccarve','wccast'):return 35
  if n in ('tabletstone','honedbed','pointingmud','pedwall','pedreturn','vaultbuff','vaultgrey','oldlip'):return 13
  if n.startswith(('caen0','attic_','limestonemould','dadostone','dado_','wcportland','wclight','wcshell','wcrepair','wcash','wcrecess','wccove','wcbed','wcdrip','wcbrow')):return 13
  if n in ('wcmint','wctab','wcmalachite','wcoxide','wcroof','wccopper','wcrooflight','wcseam','verdigris','copperne','coppernw','coppers','copperj'):return 36
  if n in ('wcwood','wcpolish','wcworn'):return 15
  if n in ('wciron','wcframe','wcsteel','wczinc','wcgold','wcrooflead','wcgutter','prismsteel','flashclip','channeliron','tarnishpb'):return 7
  if n in ('leadedwhite','prismdust'):return 37
  if n in ('wcglass','wcglass2','wcsheet'):return 14
 if not a.east and ob.name.startswith(('University flag','Selvedge','Flag embroidery')) and any(c.name=='06 Lantern and flag'for c in ob.users_collection):return 24
 # The acrylic drum screen is transparent. Keep paper scores opaque.
 if n in ('pitshield','ubetch'):return 14
 if n in ('msvellum','msleaf','mscopy','msred'):return 0
 if n in ('msbulb','mswarm','orlamp','pittint','pitblue'):return 19
 if n.startswith('printed')and n[7:].isdigit():return 25+int(n[7:])
 if n in ('pgwater','water','sqwater','canal','puddle','surfacerain','rainlens','filmwater')or n.startswith('wetpuddle'):return 12
 if n in ('wdaylight','wdayscreen','farwarm','farinterior'):return 21
 # Faceted blue channel letters, the edge of a laminate and the recital set.
 if n=='btside':return 38
 if n in ('btledstrip','btlight','btopal','btbatten'):return 39
 if n in ('pianoforte','pianoblack','pianobezel','pianomatte','pianoprop'):return 40
 if n in ('pianogold','pianobronze','pianopin','pianowire','pianobass','riggold','rigscrew'):return 41
 if n in ('btfrost','btcanopymain','btcanopyside'):return 14
 if n in ('btlens','btcase','btdrip','btterne','btchase','btbaffle','btbronze'):return 7
 if n in ('rigwarm','rigcool'):return 17
 if n in ('rigvelour','rigwing','rigblack','rigsilk','rigwine','pianobench','pianofelt','pianolace'):return 16
 if n in ('pianobridge','pianoliner','pianocedar','wedance','rigdeck'):return 15
 if n.startswith(('clearpane','seethrough','opticalglass','clearglass','glassclear')):return 14
 if any(k in n for k in ('glass','glaz','pane','lucent','window','acrylic','vellum','veil','lens'))and m and m.node_tree:
  for v in m.node_tree.nodes:
   if v.type in ('BSDF_GLASS','BSDF_TRANSPARENT','BSDF_REFRACTION'):return 14
   if v.type=='BSDF_PRINCIPLED':
    for inp in ('Transmission Weight','Transmission'):
     z=v.inputs.get(inp)
     if z and z.default_value>.25:return 14
    if v.inputs['Alpha'].default_value<.88:return 14
 if 'panel'not in n and n.endswith(('glass','pane','skylight','clear','daypane','glazing')):return 2
 if n.startswith(('glass','darkglass','window','skyglass','farglass','ldglass','ldwindow')):return 2
 if n.startswith(('opal','w_lamp','wlamp','ledwhite','lightpanel','weneon','gywhite','weletter','weday','lampbulb','gydisplay')):return 17
 if n.startswith(('screenblue','hubscreen','scmonitor','gyblueLight'.lower(),'gyscreen','nboardlit','gywhiteled','weglow')):return 19
 if n.startswith(('glow','lit','lamp','light','warm','bulb','emiss'))or n.endswith(('bulb','neon','glow','ledstrip')):return 3
 if n.startswith(('leaf','leaves','hedge','foliage','shrub','fern','flower','pgbud','pgbloom','pgjade','pgholly','pgsage','pgyew','pgleaf'))or any(w in n for w in ('leaf','folliage','canopygreen','petal','sakura')):return 4
 if n.startswith(('grass','turf','lawn','moss','farpark'))or n.endswith(('grass','lawn','meadow')):return 5
 if n.startswith(('paving','paver','cobble','york','flagstone','sett','sidewalk'))or n.endswith(('pavers','paving','pave','york','setts','plaza')):return 1
 if n in ('stock','redbrick','terracotta','ldstock')or n.startswith(('brick','ldbrick','stockbrick','stockglaze','lodgebrick','greybrick'))or n.endswith(('brick','terracotta','brickred')):return 6
 if n.startswith(('brushed','aluminium','metallic','hubsteel','ioesteel','scgunmetal','ioegunmetal'))or n.endswith(('stainless','galv','galvanised','aluminium','silver')):return 18
 if n.startswith(('iron','lead','zinc','brass','blackiron','copper','steel','metal','bronze','gold','crpearl','crdross','crflute','crflash','crcurl','crfield','crstud','crcone'))or n.endswith(('copper','brass','bronz','bronze','steel','lead','patina','iron','metal','zinc','nickel','pewter','chrome')):return 7
 if n.startswith(('bark','planewood','planetwigs'))or n.endswith(('bark','trunk')):return 8
 if n.startswith(('asphalt','tarmac','road','farstreet'))or n.endswith(('asphalt','tarmac','road')):return 9
 if n.startswith(('step','granite','stair','kerb'))or n.endswith(('step','steps','stair','kerb')):return 10
 if n.startswith(('slate','roof','ldroof'))or n.endswith(('slate','roof','bitumen')):return 11
 if n.startswith(('oak','wparquet','w_parquet','walnut','teak','wood','timber','hubbirch'))or n.endswith(('oak','teak','cedar','walnut','ply','birch','wood','veneer','timber','beech','mahogany')):return 15
 if n.startswith(('carpet','fabric','wvelvet','wvelour','upholstery','scfelt','wlinen','ioevelvet','hubcoir','hublinen'))or n.endswith(('carpet','wool','felt','fabric','velvet','chenille','linen','tweed','velour')):return 16
 if n.startswith(('terrazzo','concretefine','plasterwhite','wallivory','hubstone','wstone','wivory','scstone','sctile'))or n.endswith(('plaster','concrete','terrazzo','floor','ceiling','soffit','tile','grout','porcelain')):return 20
 if n.startswith(('stone','pale','trim','soot','stucco','chalk','limestone','portland','mortar'))or n.endswith(('stone','portland','trim','granite','ashlar','limestone')):return 13

 return 0
def moving(ob):
 while ob:
  if any(ob.get(k)is not None for k in ('walk_id','seated_id','cyclist_id')):return True
  if ob.get('tyre_radius')is not None and ob.get('route')in ('Euston','Gower','Underpass'):return True
  ob=ob.parent
 return False
def nameOf(m,ob,one):
 return (ob.get('finish')if one else None)or (m.name.removeprefix('Model · ')if m else 'untitled')
def xyz(data,key,k=3,kind='f4'):
 b=np.empty(len(data)*k,dtype=kind)
 if b.size:data.foreach_get(key,b)
 return b.reshape(-1,k)
def chunks(groups):
 for wh,flat in groups.values():
  matrices=np.frombuffer(flat,dtype='<f4').reshape(-1,16)
  if len(matrices)>11:
   grid=np.floor(matrices[:,12:14]/45).astype('i4')
   ix=np.lexsort((grid[:,0],grid[:,1]))
   matrices=matrices[ix].copy()
  yield wh,matrices
def instances(dg):
 import bpy
 # Object.users_collection builds object slices for all collections every
 # time. Invert the exact direct memberships once for large .blend files.
 groups={};used={};blocked=collections.Counter();spring=set()
 names=collections.defaultdict(list);parent_state={};superseded=set()
 for c in (*bpy.data.collections,*(s.collection for s in bpy.data.scenes)):
  if c.get('Superseded by'):
   assert c.hide_viewport and c.hide_render
   superseded.update(o.as_pointer() for o in c.all_objects)
  if c.name.startswith('65 April'):spring.update(o.as_pointer() for o in c.objects)
  if a.only:
   for o in c.objects:names[o.as_pointer()].append(c.name)
 tell('April collection members',len(spring))
 for i,ins in enumerate(dg.object_instances):
  if i and i%75000==0:tell('Instances examined',i)
  ob=ins.object
  if ob.type not in ('MESH','FONT','CURVE','SURFACE')or not ins.show_self:continue
  parent=ins.parent if ins.is_instance else None
  if parent:
   p=parent.original.as_pointer()
   if p not in parent_state:parent_state[p]=moving(parent.original)
   if parent.hide_render or parent_state[p]:
    blocked['parent']+=1;continue
  raw=ob.original
  key=raw.as_pointer()
  if key in superseded or (parent and parent.original.as_pointer()in superseded):
   blocked['superseded']+=1;continue
  if key not in used:
   m=raw.get('finish')
   show=True
   if raw.hide_render and not raw.get('PG blossom'):show=False;blocked['hidden']+=1
   if key in spring:show=False;blocked['april']+=1
   if m in DYNAMICS or moving(raw):show=False;blocked['actor']+=1
   if a.skip_city and (raw.get('district')or raw.get('aperture_rig')is not None):show=False
   if a.only and not re.search(a.only,raw.name+' '+','.join(names[key]),re.I):show=False
   used[key]=show
  if not used[key]:continue
  if key not in groups:groups[key]=(raw,array('f'))
  groups[key][1].extend(v for col in ins.matrix_world.transposed()for v in col)
 tell('Evaluated',len(groups),'unique objects,',sum(len(v[1])//16 for v in groups.values()),'object placements. Skips',dict(blocked))
 return groups
def bits(raw,tag,key,extent):
 flags=0
 if raw.get('district'):flags|=DISTRICT
 if raw.get('aperture_rig')is not None:flags|=SASH|DISTRICT|REDUCE_SHADOW|EXCLUDED
 if raw.get('PG blossom'):flags|=BLOSSOM|EXCLUDED
 if tag==4:flags|=LEAF|EXCLUDED
 if tag==12:flags|=WATER|EXCLUDED
 if tag in (2,3,12,14,17,19,21,23,38,39):flags|=REDUCE_SHADOW
 if tag in (1,5,9,10):flags|=GROUND
 if raw.type in ('FONT','CURVE')or max(extent)<.55:flags|=SMALL
 if max(extent)<.087:flags|=TINY
 if flags&SMALL and max(extent)<.26:flags|=REDUCE_SHADOW
 if '.pbr'in raw.name.lower():flags|=MAYBE_ROOM
 return flags
def geometry(raw,xf,dg):
 ob=raw.evaluated_get(dg)
 direct=ob.type=='MESH'
 if not direct and ob.type not in ('FONT','CURVE','SURFACE'):return
 mesh=ob.data if direct else ob.to_mesh()
 if not mesh:return
 try:
  if not len(mesh.polygons):return
  mesh.calc_loop_triangles()
  if not len(mesh.loop_triangles):return
  idx=xyz(mesh.loop_triangles,'vertices',3,'i4')
  vertices=np.zeros((len(mesh.vertices),4),'<f4')
  vertices[:,:3]=xyz(mesh.vertices,'co')
  bytes4=vertices.view('i1').reshape(-1,16)[:,12:]
  if 'gaia_rgb'in mesh.color_attributes:
   assert mesh.color_attributes['gaia_rgb'].domain=='POINT'
   colors=xyz(mesh.color_attributes['gaia_rgb'].data,'color',4)
   bytes4.view('u1')[:,:3]=np.rint(np.sqrt(np.clip(colors[:,:3],0.,1.))*255.).astype('u1')
   bytes4[:,3]=1
  elif 'Open bedding' in mesh.attributes and not a.east:
   # Convert the two piecewise-linear boundary distances to half-millimetre
   # intervals. Keep the flat face normal computed in the fragment stage.
   field=xyz(mesh.attributes['Open bedding'].data,'vector',3)
   assert 0<=field[:,:2].min() and field[:,:2].max()<.1276
   bytes4.view('u1')[:,:2]=np.rint(field[:,:2]*2000).astype('u1')
   bytes4[:,3]=2
  elif mesh.polygons[0].use_smooth:
   normals=xyz(mesh.vertices,'normal')
   bytes4[:,:3]=np.clip(np.rint(normals*127),-127,127).astype('i1')
  split=len(mesh.materials)>1
  if split:
   assignment=xyz(mesh.loop_triangles,'material_index',1,'i4').ravel()
   slots=np.unique(assignment)
  else:slots=(0,)
  for num in slots:
   mat=mesh.materials[num]if len(mesh.materials)else raw.active_material
   key=nameOf(mat,raw,not split)
   if key in DYNAMICS:continue
   tag=classify(mat,raw,key)
   if tag==34:assert 'Open bedding'in mesh.attributes
   col=list(mat.diffuse_color[:3])if mat else [.4,.39,.36]
   ix=idx[assignment==num] if split else idx
   if not split and tag==4 and a.leaves<1. and len(mesh.polygons)>96:
    polys=xyz(mesh.loop_triangles,'polygon_index',1,'i4').ravel()
    keep=np.random.default_rng(712).random(len(mesh.polygons))<a.leaves
    ix=ix[keep[polys]]
   if not len(ix):continue
   if len(ix)<len(idx):
    live,remap=np.unique(ix,return_inverse=True)
    v=vertices[live];ix=remap.reshape(-1,3).astype('<u4')
   else:v=vertices
   span=np.ptp(v[:,:3],axis=0)
   assert np.isfinite(span).all()and np.isfinite(xf).all(),raw.name
   flags=bits(raw,tag,key,span)
   yield key,tag,col,v,ix,flags
 finally:
  if not direct:ob.to_mesh_clear()
def sceneBuild(dg):
 groups=instances(dg)
 materials={};flagsInfo=collections.Counter();stats=collections.Counter();usage={}
 tmp=out/'scene.tmp';start=0
 with tmp.open('wb')as f:
  f.write(b'UCL444V1'+struct.pack('<II',0,0))
  count=0;tr=0
  for ob,xfm in chunks(groups):
   n=len(xfm)
   for key,tag,col,v,ix,flags in geometry(ob,xfm,dg):
    count+=1
    f.write(struct.pack('<4I4f',len(v),ix.size,n,flags,*col,tag))
    v.tofile(f);xfm.tofile(f);ix.astype('<u4',copy=False).tofile(f)
    f.write(bytes(-f.tell()%16))
    unique=len(ix);full=unique*n
    stats.update(meshes=1,vertices=len(v),triangles=full,unique=unique,placements=n)
    if flags&DISTRICT:stats.update(district=full)
    if flags&SASH:stats.update(sashes=full)
    if flags&BLOSSOM:stats.update(blossom=full)
    k=materials.setdefault(key,dict(rgb=col,code=int(tag),triangles=0,unique=0))
    k['triangles']+=full;k['unique']+=unique
    usage[int(tag)]=usage.get(int(tag),0)+full
    if count%8000==0:tell(count,'mesh packets',stats['triangles'],'triangles',round(f.tell()/1e6,2),'MB')
  size=f.tell();f.seek(8);f.write(struct.pack('<I',count))
 assert count and size%16==0
 tmp.replace(out/'scene.ucl')
 tell('Mesh statistics',dict(stats),'MB',round(size/1e6,2))
 desc=dict(stats);desc.update(source=src.name,sha256=info['sha256'],materials=materials,leaf_fraction=a.leaves,skip_bevel=True,tag_usage=usage,bytes=size)
 document('scene.json',desc)
 return desc

def materials():
 from PIL import Image
 import bpy
 folder=ROOT/'08_Textures'
 maps=('old_sandstone_02','asphalt_02','mixed_brick_wall','tree_bark_03','worn_mossy_plasterwall')
 with (out/'atlas.tmp').open('wb')as fp:
  for m in maps:
   with Image.open(folder/(m+'_Diffuse.jpg'))as im:t=np.asarray(im.convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)).astype('f')/255.
   t=((t+.055)/1.055)**2.4
   t=np.clip(t/(2*t.mean(axis=(0,1),keepdims=True)),0.,1.)
   raw=np.full((1024,1024,4),255,np.uint8);raw[:,:,:3]=np.rint(t*255.)
   raw.tofile(fp)
  if not a.east:
   for j in range(6):
    loc=D/'textures'/'hangings'/('%02d.png'%j)
    with Image.open(loc)as image:q=np.asarray(image.convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS),dtype='u1')
    raw[:,:,:3]=q;raw.tofile(fp)
 (out/'atlas.tmp').replace(out/'atlas.ucl')
 with (out/'skies.tmp').open('wb')as fp:
  for key in ('kloofendal_overcast_puresky','qwantani_dusk_2_puresky','kloofendal_38d_partly_cloudy_puresky'):
   im=bpy.data.images.load(str(folder/(key+'_hdri.hdr')),check_existing=False)
   im.scale(1536,768);t=np.empty(1536*768*4,dtype=np.float32);im.pixels.foreach_get(t);t=t.reshape(768,1536,4)[::-1].copy()
   t[:,:,:3]*=.97/max(.00001,float(np.median(t[80:335,:,1])))
   t[:,:,:3]=np.clip(t[:,:,:3],0.,20.)
   t.astype('<f2').tofile(fp);bpy.data.images.remove(im)
 (out/'skies.tmp').replace(out/'skies.ucl')
 tell('Wrote texture and environment arrays')
def curves(obj):
 anim=obj.animation_data
 if not anim or not anim.action:return []
 try:return list(anim.action.fcurves)
 except AttributeError:
  return [q for j in anim.action.layers for i in j.strips for s in i.channelbags if s.slot_handle==anim.action_slot_handle for q in s.fcurves]
def sample(cam,frames,first=1):
 """Extract a whole slotted Blender action. Shifts are expressed in sensor widths.
 Depth is reversed for the Metal rasteriser (near 1, far 0).
 """
 from mathutils import Euler,Quaternion
 action=curves(cam);op=curves(cam.data)
 if cam.parent or cam.constraints or (cam.animation_data and not action)or(cam.data.animation_data and not op):
  raise ValueError('Non-baked camera '+cam.name)
 dp=cam.data
 lo,qu,_=cam.matrix_world.decompose();rot=cam.rotation_euler.copy()
 loc=np.tile(np.asarray(lo),(frames,1));ang=np.tile(np.asarray(rot),(frames,1))
 quat=np.tile(np.asarray(qu),(frames,1))
 lens=np.full(frames,dp.lens,'d');sx=np.full(frames,dp.shift_x,'d');sy=np.full(frames,dp.shift_y,'d')
 times=range(first,first+frames)
 for q in action:
  y={'location':loc,'rotation_euler':ang,'rotation_quaternion':quat}.get(q.data_path)
  if y is not None:y[:,q.array_index]=np.fromiter((q.evaluate(t)for t in times),'f',frames)
 for q in op:
  y={'lens':lens,'shift_x':sx,'shift_y':sy}.get(q.data_path)
  if y is not None:y[:]=np.fromiter((q.evaluate(t)for t in times),'f',frames)
 if cam.rotation_mode=='QUATERNION':
  R=np.asarray([np.asarray(Quaternion(q).to_matrix())for q in quat])
 else:
  R=np.asarray([np.asarray(Euler(q,cam.rotation_mode).to_matrix())for q in ang])
 n=max(.008,min(.045,dp.clip_start));far=max(3500.,dp.clip_end)
 P=np.zeros((frames,4,4))
 M=np.tile(np.eye(4),(frames,1,1));M[:,:3,:3]=R;M[:,:3,3]=loc
 ar=16/9
 assert dp.type in ('ORTHO','PERSP'),(cam.name,dp.type)
 if dp.type=='ORTHO':
  d=2./dp.ortho_scale
  P[:,0,0]=d;P[:,1,1]=d*ar;P[:,2,2]=1/(far-n)
  P[:,0,3]=-2*sx;P[:,1,3]=-2*sy*ar;P[:,2,3]=far/(far-n);P[:,3,3]=1
 else:
  P[:,0,0]=2*lens/dp.sensor_width;P[:,1,1]=P[:,0,0]*ar
  P[:,0,2]=2*sx;P[:,1,2]=2*sy*ar
  P[:,2,2]=n/(far-n);P[:,2,3]=n*far/(far-n);P[:,3,2]=-1.
 vp=P@np.linalg.inv(M)
 inv=M@np.linalg.inv(P)
 raw=np.empty((frames,36),'<f4')
 raw[:,:16]=vp.transpose(0,2,1).reshape(frames,16)
 raw[:,16:32]=inv.transpose(0,2,1).reshape(frames,16)
 raw[:,32:35]=loc;raw[:,35]=np.arange(first,first+frames)
 assert np.isfinite(raw).all()
 return raw
def tours(s):
 marks=[];walks=[];lookup={}
 for o in s.objects:
  if o.type=='CAMERA'and (m:=re.match(r'^CAM (\d+) ',o.name)):
   k=int(m.group(1));lookup[k]=o
 static=set(map(int,info['cameras']))
 tracks={int(q['id']):(t,int(q['frames']))for t,q in info['tracks'].items()}
 for track in info.get('flights',[]):
  tracks[int(track['id'])]=(track['name'],int(track['frames']))
 if not a.east:
  static.update(set(i for i in lookup if 1<=i<=32 and i not in (11,21,28)))
  for i,desc,total in [(11,'Gower Street · Main Quadrangle',2688),(21,'South Gate · Malet Place',3840),
     (28,'After Rain · Campus film',1440),(120,'Inside Bloomsbury · Twelve rooms',1440),
     (1799,'After the Shower · 17 shots',1440)]:
   if i in lookup and curves(lookup[i]):tracks[i]=(desc,total)
 with (out/'bookmarks.tmp').open('wb')as fp:
  for i in sorted(static-set(tracks)):
   if i not in lookup:
    if a.test:continue
    raise ValueError('Missing camera %d'%i)
   cam=lookup[i];data=sample(cam,1)
   data.tofile(fp)
   q=dict(info['cameras'].get(str(i),{}));q.setdefault('name',cam.name.split(' · ',1)[-1])
   q.setdefault('eye',data[0,32:35].tolist());q.setdefault('lens',cam.data.lens)
   if 'target'not in q:
    from mathutils import Vector
    vec=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
    q['target']=list(cam.location+vec*8)
   q['id']=i;marks.append(q)
   # A static marker must reconstruct the world origin of its camera accurately.
   assert np.linalg.norm(data[0,32:35]-np.asarray(cam.matrix_world.translation))<.01,cam.name
 (out/'bookmarks.tmp').replace(out/'bookmarks.ucl')
 total=0;longest=0.
 for i,(key,frames)in sorted(tracks.items()):
  if i not in lookup:
   if a.test:continue
   raise ValueError('No track %d'%i)
  filename={11:'track.ucl',21:'south.ucl'}.get(i,'route_%d.ucl'%i)
  tmp=out/(filename+'.tmp')
  raw=sample(lookup[i],frames);raw.tofile(tmp)
  assert tmp.stat().st_size==144*frames;tmp.replace(out/filename)
  d=np.linalg.norm(np.diff(raw[:,32:35],axis=0),axis=1)
  total+=frames
  jumps=int((d>.88).sum())
  if i not in (28,120,1799)and not a.test:
   if jumps:tell('Inspect movement',i,jumps,round(float(d.max()),3))
   longest=max(longest,float(d.max()))
  walks.append(dict(id=i,name=key,frames=frames,file=filename,length=round(float(d.sum()),2),jumps=jumps))
 meta=dict(schema=3,site='east'if a.east else'bloomsbury',source=src.name,sha256=info['sha256'],walks=walks,shots=marks,lights=info['lighting'],
  attribution='© OpenStreetMap contributors · ODbL 1.0. © Environment Agency 2022. Contains OS data © Crown copyright and database right. OGL 3.0. Textures and HDRI by Poly Haven. HSRD-100 by Digital Reality Lab, CC BY 4.0. See Credits.')
 document('inside.json',meta)
 tell(len(marks),'bookmarks,',len(walks),'tracks,',total,'sampled camera positions, longest walk delta (m)',round(longest,5))
def run():
 import bpy
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
 s=bpy.context.scene
 tell('Opened',src.name,len(s.objects))
 if not a.tracks_only:
  count=0
  for ob in bpy.data.objects:
   if ob.get('PG blossom'):
    ob.hide_render=ob.hide_viewport=False;count+=1
   for mod in ob.modifiers:
    if mod.type=='BEVEL'and mod.width<.035:mod.show_viewport=False
  s.frame_set(1)
  graph=bpy.context.evaluated_depsgraph_get()
  tell('Sakura mesh classes',count)
  sceneBuild(graph)
  if not a.skip_textures:materials()
 if not a.static_only:tours(s)
 tell('Finished',a.version)
if __name__=='__main__':run()
