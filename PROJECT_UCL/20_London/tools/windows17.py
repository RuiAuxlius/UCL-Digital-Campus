"""The high windows of the Jeremy Bentham Room, in the C8 lecture layout.
One physical set for the low return, side-lit architectural views and insert.
C8's table, arrangement of loose chairs and original width of the room stay.
"""
from edition17 import *
from math import sin,cos,tau,pi
from refit16 import world,write,groups,light
from finishes16 import solid,bs,tint,bind,color,flat,surface
from forumjoinery16 import Run,collection
from seats16 import pose,drawings
from stock16 import positions
from mathutils.bvhtree import BVHTree
import bmesh,terrace17,listeners17,lecturetest17,recess17
SRC=ROOT/'C8/Jeremy Bentham Room.blend'
PRE=H/'C8/Location2.json';SURVIVE='04 '
SHORT='Windows';OUT=ROOT/'High Windows.blend'
REPORT=H/'Windows.json'
CODE=['windows17','recess17','parvis17','listeners17','lecturetest17','terrace17','lightcourt17','masonry16','forumjoinery16','interval16','stock16']
INPUTS=[recess17.META,listeners17.META,terrace17.LAND,D/'fronts/bentham16_arc.json',D/'fronts/bentham16_references.json',H/'Resections.json']
TITLE='197   /   Afternoon at Wilkins'
LECTURE='06 • Eleven rows for a public lecture'
BOWL='Asset · JB16 | Opaline dish'
def views():
 m=pose(drawings(),4,36)
 court=terrace17.data();p=positions()[2];ref='https://www.east2046.com/2026-ucl-market'
 west=next(t for t in read(H/'Resections.json')['plates']if t['id']==2705)
 return {
  3101:axis('Across the room',(3840,2560),.061,(4.92,45.2,2.798),(-6.521,46.45,2.798),27.8,0,.052),
  3102:axis('From the platform',(3840,1608),.061,m['eye'],None,m['lens'],*m['shift'],'C8, shot 04, frame 36',m['basis']),
  3103:axis('At the end of the colonnade',(2688,3840),-.288,(-8.674,39.347,2.691),(-8.09,48.758,2.691),25.8,-.073,.113),
  3104:axis('Wood and bent steel',(3840,2400),-.009,(-3.49,39.04,2.39),(-1.683,45.398,2.33),36.,-.051,.061),
  3105:axis('Ticket at the window',(2688,3840),-1.06,(-9.76,45.038,2.874),(-10.389,45.267,2.279),38.336,.013,.141),
  3106:axis('Books for sale',(3840,2560),-.061,(7.91,45.712,2.689),(9.06,49.073,2.689),30.231,-.067,.036,ref),
  3107:axis('Wilkins Terrace',court['size'],.376,court['eye'],[court['eye'][0],55.,court['eye'][2]],court['lens'],*court['shift'],court['project']),
  3108:axis('Before the lecture',(3840,2160),.123,(2.393,42.306,2.709),(-6.528,47.706,2.709),28.329,.032,.007),
  3109:measured('Back through the fanlights',west,.554,west['url'])}
def glassware():
 # Individual opaline diffuser, rolled locking bead and stamped washer.
 # The existing struts, shade, suspension and fluted metal back survive.
 c=bpy.data.collections[BOWL]
 o=next(o for o in c.objects if o.name.startswith('Glass •'))
 orig=o.material_slots[0].material
 a=orig.copy();a.name='Pendant   /   opaline diffuser'
 b=bs(a);b.inputs['Emission Strength'].default_value=.782
 b.inputs['Emission Color'].default_value=flat(color('FFEAD5'))
 b.inputs['Base Color'].default_value=flat(color('877F76'))
 b.inputs['Specular IOR Level'].default_value=.283
 # Thicker glass is less luminous at its outer pressed edge. The housing
 # has its own emitter above the dish to maintain the pale ceiling pool.
 t=a.node_tree
 tex=t.nodes.new('ShaderNodeTexCoord');tex.location=(-1020,490)
 l=t.nodes.new('ShaderNodeVectorMath');l.operation='LENGTH';l.location=(-765,490)
 q=t.nodes.new('ShaderNodeMapRange');q.location=(-507,510)
 q.inputs[1].default_value=.154;q.inputs[2].default_value=.331
 q.inputs[3].default_value=.849;q.inputs[4].default_value=.237
 bind(t,tex,'Object',l,0);bind(t,l,'Value',q,0);bind(t,q,0,b,'Emission Strength')
 brass=solid('Black nickel retaining ring','675B52',.28,.804)
 tin=solid('Latch rim','DED3C0',.34,.687)
 matte=solid('Dark stop','4B4643',.625,.2)
 # A normal named collection under the prototype is instanced by all 23.
 pieces=Run(c,{},'Spun glass and locking rings')
 def turn(label,section,mat,sides=96):
  if sum(u*d-v*h for (u,v),(h,d)in zip(section,section[1:]+section[:1]))<0:section=section[::-1]
  pts=[(r*cos(tau*j/sides),r*sin(tau*j/sides),h) for r,h in section for j in range(sides)]
  a=[];n=len(pts)
  for i in range(0,n,sides):
   for j in range(sides):
    k=i+j;l=i+(j+1)%sides
    a.append((k,l,(l+sides)%n,(k+sides)%n))
  pieces.add(label,pts,a,mat)
  pieces.smooth[label].update(range(len(a)))
 turn('Reeded opaline',[(.028,-.198),(.064,-.1978),(.13,-.192),(.19,-.182),(.225,-.174),
       (.26,-.164),(.283,-.155),(.287,-.15),(.288,-.139),(.279,-.139),
       (.273,-.147),(.219,-.163),(.183,-.171),(.123,-.18),(.03,-.185)],a)
 turn('Domed locking bead',[(.278,-.153),(.28,-.155),(.293,-.155),(.297,-.154),(.297,-.134),
       (.292,-.134),(.29,-.149),(.28,-.149)],brass)
 turn('Circlip',[(.294,-.153),(.297,-.154),(.3,-.152),(.3,-.148),(.297,-.146),(.294,-.147)],tin)
 turn('Turning boss',[(.019,-.214),(.025,-.211),(.037,-.202),(.039,-.196),(.038,-.19),(.026,-.192),(.02,-.201)],brass,48)
 for j in range(6):
  t0=j*tau/6
  x=.286*cos(t0);y=.286*sin(t0)
  pieces.cyl('Clamp stem',x,y,-.157,-.148,.0046,matte,12)
  pieces.cyl('Clamp stud',x,y,-.158,-.156,.0032,tin,12)
 bpy.data.objects.remove(o,do_unlink=True)
 return pieces.draw()
def finish():
 tally=Counter()
 for m in list(bpy.data.materials):
  if not m.name.startswith('Bentham Hall •'):continue
  k=m.name.split('jb16')[-1]
  if k in ('Acoustic','Acoustic2','Acoustic3'):
   tint(m,(.763,.791,.819));tally['panel tones']+=1
   p=bs(m);p.inputs['Sheen Weight'].default_value=.132;p.inputs['Specular IOR Level'].default_value=.268
  if k in ('Shell','Shell2','Shell3'):
   p=bs(m)
   p.inputs['Coat Weight'].default_value=.184;p.inputs['Coat Roughness'].default_value=.293
   p.inputs['Specular IOR Level'].default_value=.302
   tint(m,(1.013,1.029,1.047));tally['shell finishes']+=1
  if k=='Lime':tint(m,(.926,.949,.981))
  if k=='Cloth':tint(m,(.72,.727,.773))
 assert tally['panel tones']==3 and tally['shell finishes']==3,tally
 return dict(tally)

def shells():
 # Rejoin the independently coloured skins and the return at the oval
 # handhold. Keep the existing grip opening, sprung profile and buffers.
 total=Counter()
 for j in (1,2,3):
  c=bpy.data.collections['Asset · JB16 | Chair '+str(j)]
  items=sorted((o for o in c.objects if o.name.startswith(('Pressed shell','Shell edge'))),key=lambda o:o.name)
  assert len(items)==2 and all(o.data.users==1 for o in items)
  pts=[];polys=[];mats=[]
  for i,o in enumerate(items):
   a=len(pts);pts.extend(world(o).tolist())
   for f in o.data.polygons:
    polys.append([a+q for q in f.vertices]);mats.append(i)
  data=bpy.data.meshes.new(f'Moulded chair {j}')
  data.from_pydata(pts,[],polys)
  for o in items:data.materials.append(o.material_slots[0].material)
  data.polygons.foreach_set('material_index',np.array(mats,np.int32))
  bm=bmesh.new();bm.from_mesh(data)
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000004)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
  ee=sum(not e.is_manifold for e in bm.edges)
  holes=2-(len(bm.verts)-len(bm.edges)+len(bm.faces))
  print('Handhold',j,len(bm.faces),ee,holes,flush=True)
  assert not ee and holes==2
  for f in bm.faces:f.smooth=True
  for e in bm.edges:e.smooth=e.calc_face_angle(0.)<1.016
  bm.to_mesh(data);bm.free()
  assert not data.validate()
  data.update()
  obj=bpy.data.objects.new('Through-grip   /   '+str(j),data)
  c.objects.link(obj)
  mod=obj.modifiers.new('Rolled edge • 1.45 mm','BEVEL')
  mod.width=.00145;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=1.016
  mod.use_clamp_overlap=True;mod.harden_normals=True
  for o in items:bpy.data.objects.remove(o,do_unlink=True)
  total['solid shells']+=1;total['quads']+=len(polys)
 return dict(total)
def lightwell(s):
 p=Counter();channels=[]
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  n=o.name
  if 'Reflector 'in n:
   assert abs(o.data.energy-(21.009 if abs(o.location.x)>8 else 25.479))<.01
   p['existing bowls']+=1
   o.data.color=(1.,.966,.932)
   o.data.energy*=.876+.047*math.sin(o.location.y*1.632+o.location.x*.373)
  if 'C8    /    court'in n:
   j=int(n[-1]);o.data.energy=[178.,205.,217.][j]
   channels.append(j)
   p['court windows']+=1
 l=light(s,'Garden end',(-10.473,53.26,4.312),(-4.059,52.758,2.078),65.,1.55,2.54,(.771,.881,1.))
 l.visible_glossy=False
 assert sorted(channels)==[0,1,2] and p['existing bowls']==23
 return dict(p)
def construct(s):
 a=glassware();b=shells();c=finish();e=lightwell(s);f=terrace17.study(s)
 s.view_layers[0].update()
 seats=[o for o in bpy.data.collections[LECTURE].objects if o.name.startswith('JB16 | Chair ')and o.type=='EMPTY']
 cast=listeners17.import_cast(s,seats)
 recess=recess17.link(s)
 return dict(interval=recess,listeners=cast,diffusers=a,shells=b,materials=c,returns=e,terrace=f)
def measure(s,record):
 a=[o for o in s.objects if o.name.startswith('JB16 | Chair ') and o.type=='EMPTY' and any(c.name==LECTURE for c in o.users_collection)]
 k=[o for o in s.objects if o.name.startswith('JB16 | Opaline dish') and o.type=='EMPTY']
 assert len(a)==110 and len(k)==23,(len(a),len(k))
 assert len([o for o in s.objects if o.get('Seat')=='Stalls C8'])==1
 for v in a:
  assert any(o.name.startswith('Through-grip')for o in v.instance_collection.objects)
 floor,d=lecturetest17.floor_test(s,a)
 f=lecturetest17.scan(s,a,floor,record['listeners'])
 plan=lecturetest17.gallery(s)
 return dict(chairs=len(a),ceiling=len(k),support=d,cast=f,openings=plan,outside=lecturetest17.outdoor(s))
def notes():
 arc=read(D/'fronts/bentham16_arc.json')
 study=terrace17.data()
 return """HIGH WINDOWS     /     THE JEREMY BENTHAM ROOM
WILKINS BUILDING     •     UNIVERSITY COLLEGE LONDON

用场景下拉菜单切换镜头。每景保留独立的相机、曝光和原始长宽比。
按数字键盘 0 切换相机视角，空格预览。此文件不运行任何自动脚本。
第 36 帧为定格位置。每秒 24 帧，1 至 72 帧内室内外十三人均可编辑。
相机图幅的长边为 3840 像素。场景为方便试拍先用 50%，需要原尺寸时改回 100%。

3101  在台下横看内拱、挂灯和露台一侧的窗桌
3102  讲台上的回望，与《一张票》第四镜的第 36 帧同机位
3103  走入弧窗和柱子之间，沿窗下长桌向前
3104  从活动椅的开孔、弯木和钢脚之间望向讲台
3105  窗台上的虚构音乐会票
3106  书摊和厅内的升降机围护
3107  走到 Wilkins Terrace，面朝通往 Gordon Street 的石墙开口
3108  讲座开始前的座席
3109  从露台回望扇形窗，与 Viewfinder 的 2705 同机位

The three rows of windows on the Physics side, fourteen pairs of clear
lights above the masonry, five ground bays, two foreground steps and the
passage are modelled independently. Look up collections 198–200.
The eight inner openings are separate from the terrace glazing. Only two
were legible in the historical event photograph. Six repeat their profile.
The existing lift closes one bay. The light, the movable furniture and
the lecture are a reconstruction combining several dates. Positions within
the planted edge and levels behind the screen are approximate.
The campus master, its walks and the exposed C8 negative remain separate.

摄影、平面及立面参照。照片只用于比对。人员和活动是虚构的，模型不代替测量图。
""" + '\n'.join([arc['source'],arc['map'],arc['modern'],
   read(D/'fronts/bentham16_references.json')[1]['url'],study['project'],
   study['diagram'],study['copyright'],study['licence'],*study['geometry'],
   '',listeners17.roster.CREDIT,
   'Bodies adapted to sit, walk and gesture. Foot pressure and clothing edited.\n'])

