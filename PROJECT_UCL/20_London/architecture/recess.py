"""April sunshine at the Portico. Opt-in still-life layer for Blender only.
Build adds five named camera marks. animate() adds a self-contained, hidden
collection of posed, editable UV meshes with no dependency on playback time.
"""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,dist,copysign
import numpy as np
D=Path(__file__).resolve().parents[1]
ASSETS=D/'data/recess'
CLOSET=D/'data/performers'
NAME='65 April / Recess'
ATTRIBUTION='Digital Reality Lab · HSRD-100 · CC BY 4.0 · https://huggingface.co/datasets/digitalrealitylab/HSRD-100 · https://creativecommons.org/licenses/by/4.0/ · static articulation, contact shaping, reduced topology, wardrobe and props by PROJECT UCL'
CAMERA=(
 (1950,'April · afternoon at the Portico',(-.174,-25.583,12.331),(0.,-3.519,4.891),56,9.),
 (1951,'April · on the sunny side',(1.95,-7.312,4.597),(2.903,-3.357,4.819),36,7.8),
 (1952,'April · sending a picture',(-2.453,-5.882,5.698),(-3.767,-1.666,5.548),50,8.),
 (1953,'April · notes for tomorrow',(-9.823,-10.756,2.296),(-10.771,-8.602,1.846),39,8.5),
 (1954,'April · above the steps',(5.385,-6.708,5.449),(-.295,-3.409,4.707),30,10.))
def build():
 from campus_api import camera,CAMERAS
 for k,title,eye,goal,mm,ap in CAMERA:
  camera(k,title,eye,goal,mm);CAMERAS[k].update(focus=dist(eye,goal),aperture=ap)
def nosing(n,lower=False):
 # The nine lower courses are the replacement geometry in ashlar.return_stair.
 # Both anchors are at the front projection, rather than the face of the riser.
 if lower:return -9.924-.0295+n*3.074/9,.165*(4+n)
 return -5.24-.021+.28*n,2.805+.165*(n+1)
# position in metres on a physical course, optional cloth dye in linear RGB
UPPER=(
 ('081034','A wave from the steps',-1.004,4,None),
 ('112023','One last call',-5.363,10,(.73,.67,1.24)),
 ('015049','A picture together',-4.813,13,None),
 ('102034','Waiting for the shutter',-3.946,13,None),
 ('042018','After the seminar',-2.736,13,None),
 ('028053','Reading the group chat',-1.655,10,None),
 ('102052','Leaning into the sunshine',-4.928,6,None),
 ('027038','Pointing across the lawn',-3.659,1,(1.54,.53,.39)),
 ('023046','Checking directions',-2.844,1,None),
 ('027025','Folding the programme',4.316,13,None),
 ('028021','Between appointments',1.837,8,None),
 ('161013','Apple green mug',3.221,7,(.58,1.04,.82)),
 ('023017','Talking about the show',4.571,3,(.73,.86,1.44)),
 ('027048','Framing the dome',3.351,2,None),
 ('042003','The next lecture',1.366,12,(.69,1.1,.9)))
LOWER=(
 ('015032','Marking a passage',-10.379,4,(1.62,.69,.81)),
 ('040023','A moment to listen',-11.17,4,(.83,1.28,.81)),
 ('102019','Replying',10.459,6,(.38,.58,1.52)),
 ('112018','Looking up',11.184,6,(1.58,.41,.28)))
LANDING=(
 ('081050','Across the courtyard',-10.176,-6.049,2.72),
 ('112065','One sip before class',-11.218,-6.221,4.083))
def placement():
 for group,rows in [('Upper flight',UPPER),('Return flights',LOWER)]:
  for code,title,x,n,dye in rows:
   y,z=nosing(n,group=='Return flights')
   yield group,code,title,(x,y,z),pi,dye,n
 for code,title,x,y,a in LANDING:
  yield 'Half landing',code,title,(x,y,1.98),a,None,None

def wardrobe(code,dye):
 import bpy
 p=ASSETS/(code+'.jpg')
 if not p.is_file():p=CLOSET/(code+'.jpg')
 # Do not change any image, material or node tree used by the regular cast.
 im=next((v for v in bpy.data.images if v.name.split('.')[0]=='Wardrobe '+code and v.packed_file),None)
 if im is None:
  im=bpy.data.images.load(str(p),check_existing=True)
  if not im.packed_file:im.pack()
  if p.parent==ASSETS:im.name='April cloth · '+code
 mat=bpy.data.materials.new('April • Outfit '+code)
 if not mat.use_nodes:mat.use_nodes=True
 tree=mat.node_tree;link=tree.links.new
 def add(key,x,y):
  node=tree.nodes.new('ShaderNode'+key);node.location=(x,y);return node
 bs=tree.nodes.get('Principled BSDF')
 bs.location=(380,240);tree.nodes.get('Material Output').location=(694,240)
 bs.inputs['Roughness'].default_value=.693;bs.inputs['Specular IOR Level'].default_value=.233
 bs.inputs['Sheen Weight'].default_value=.046
 tex=add('TexImage',-1034,244);tex.image=im
 uv=add('UVMap',-1260,242);uv.uv_map='Measured UV';link(uv.outputs[0],tex.inputs[0])
 out=tex.outputs['Color']
 if code=='023046':
  # The published LOD2 archive lacks its second UDIM image. Those measured
  # trouser and sole corners retain their own diffuse OBJ vertex colours.
  attr=add('VertexColor',-982,-104);attr.layer_name='Source colour'
  mix=add('MixRGB',-708,203)
  link(attr.outputs['Alpha'],mix.inputs[0]);link(out,mix.inputs[1]);link(attr.outputs['Color'],mix.inputs[2])
  out=mix.outputs[0]
 balanced=add('HueSaturation',-515,230)
 balanced.inputs['Value'].default_value=.838;balanced.inputs['Saturation'].default_value=.912
 link(out,balanced.inputs['Color']);source=balanced.outputs[0]
 if dye:
  # Mask expressed in the original scan's material coordinates. The red
  # excess test protects fingers and forearms, including crossed hands.
  cloth=add('Attribute',-610,-415);cloth.attribute_name='Cloth'
  channels=add('SeparateColor',-580,-90);link(out,channels.inputs[0])
  red=add('Math',-372,-112);red.operation='SUBTRACT'
  link(channels.outputs[0],red.inputs[0]);link(channels.outputs[1],red.inputs[1])
  protect=add('MapRange',-188,-181);protect.clamp=True
  link(red.outputs[0],protect.inputs[0])
  for i,x in enumerate((.005,.034,1.,0.)):protect.inputs[i+1].default_value=x
  mask=add('Math',1,-161);mask.operation='MULTIPLY'
  link(protect.outputs[0],mask.inputs[0]);link(cloth.outputs['Fac'],mask.inputs[1])
  base=add('RGBToBW',-259,174);link(source,base.inputs[0])
  tone=add('MixRGB',-73,227);tone.blend_type='MULTIPLY';tone.inputs[0].default_value=1.
  link(base.outputs[0],tone.inputs[1]);tone.inputs[2].default_value=(*dye,1.)
  final=add('MixRGB',133,224)
  link(mask.outputs[0],final.inputs[0]);link(source,final.inputs[1]);link(tone.outputs[0],final.inputs[2]);source=final.outputs[0]
 link(source,bs.inputs['Base Color'])
 return mat
def sitter(col,code,name,point,angle,dye):
 import bpy
 with np.load(ASSETS/(code+'_pose.npz')) as raw:
  me=bpy.data.meshes.new('April • '+name)
  me.from_pydata(raw['v'].tolist(),[],raw['f'].tolist())
  me.uv_layers.new(name='Measured UV').data.foreach_set('uv',np.ascontiguousarray(raw['t'].ravel(),'f4'))
  me.attributes.new(name='Cloth',type='FLOAT',domain='POINT').data.foreach_set('value',raw['cloth'])
  if 'fallback'in raw:
   me.color_attributes.new(name='Source colour',type='FLOAT_COLOR',domain='CORNER').data.foreach_set('color',raw['fallback'].ravel())
  me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
  me.update()
 me.materials.append(wardrobe(code,dye))
 obj=bpy.data.objects.new('April • '+name,me);col.objects.link(obj)
 obj.location=point;obj.rotation_euler.z=angle
 obj['April scan']=code;obj['credit']=ATTRIBUTION
 return obj

# The carry pieces share actual meshes. Colour changes are object overrides.
# All dimensions are local metres. The wearer's +Y is towards the pavement.
COLOURS={
 'Twill':'244747','Bark':'6D4338','Cornflower':'47638B','Canvas':'D2C5A8',
 'Cord':'805E4C','Zip':'C8AB77','Seam':'273337','Steel':'9C9A8E',
 'Folio':'284F71','Coral':'CA5D42','Olive':'A09558','Pulp':'E7E2D0',
 'Ruled':'889496','Acid':'C3DD32','Lead':'394656','Kraft':'B38555',
 'Rib':'906341','Pear':'7A9D39','Mocha':'4E2B18','Cream':'EFE5D4',
 'Oat':'BD7F49','Cardinal':'823F49','Forest':'2F583C','Lime':'8CA943'}
def swatch(key,materials):
 if key in materials:return materials[key]
 import bpy
 m=bpy.data.materials.new('April • '+key)
 if not m.use_nodes:m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF')
 rgb=tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(COLOURS[key]))
 node.inputs['Base Color'].default_value=m.diffuse_color=(*rgb,1.)
 if key in ('Steel','Zip'):
  node.inputs['Metallic'].default_value=.74;node.inputs['Roughness'].default_value=.38
 elif key in ('Pear','Mocha','Lime'):node.inputs['Roughness'].default_value=.192
 elif key in ('Twill','Cornflower','Bark','Seam','Canvas'):
  node.inputs['Sheen Weight'].default_value=.124;node.inputs['Roughness'].default_value=.738
 else:node.inputs['Roughness'].default_value=.538
 materials[key]=m
 return m

class Detail:
 def __init__(self):
  self.v=[];self.f=[];self.col=[];self.smooth=[]
 def rings(self,m,rows,cap=True,smooth=True):
  k=len(self.v);n=len(rows[0])
  for row in rows:self.v.extend(row)
  for j in range(len(rows)-1):
   a=k+j*n
   for i in range(n):
    q=a+i;b=a+(i+1)%n
    self.f.append((q,b,b+n,q+n));self.col.append(m);self.smooth.append(smooth)
  if cap:
   a=k+(len(rows)-1)*n
   self.f.extend([tuple(range(k+n-1,k-1,-1)),tuple(range(a,a+n))])
   self.col.extend([m,m]);self.smooth.extend([False,False])
 def turn(self,m,profile,n=16):
  self.rings(m,[[(r*cos(tau*j/n),r*sin(tau*j/n),z)for j in range(n)]for z,r in profile])
 def block(self,m,xyz,dims,yaw=0.):
  u,v,w=xyz;x,y,z=[d*.5 for d in dims];a,b=cos(yaw),sin(yaw)
  self.rings(m,[[(u+i*a-j*b,v+i*b+j*a,h+w)for i,j in ((-x,-y),(x,-y),(x,y),(-x,y))]for h in (-z,z)],smooth=False)
 def stroke(self,m,points,r,n=7):
  rows=[];last=None
  for i,p in enumerate(points):
   d=np.subtract(points[min(i+1,len(points)-1)],points[max(0,i-1)])
   d=d/np.linalg.norm(d)
   if last is None:last=np.eye(3)[np.argmin(abs(d))]
   b=np.cross(d,last);b/=np.linalg.norm(b);last=np.cross(b,d)
   rows.append([p+r*(last*cos(tau*j/n)+b*sin(tau*j/n)) for j in range(n)])
  self.rings(m,rows)
 def cloth(self,m,sections,start=0.,power=.53,n=24):
  rows=[]
  for k,(h,x,y)in enumerate(sections):
   def shell(t):
    s=lambda u:copysign(abs(u)**power,u)
    return (x*s(cos(t))+.005*sin(28*h+t*2),start-.069*h+y*s(sin(t))+.0031*sin(t*6+25*h),
            h+.0026*sin(t*3+32*h)*(1 if k else 0))
   rows.append([shell(tau*j/n)for j in range(n)])
  self.rings(m,rows)
 def mesh(self,label,materials):
  import bpy
  me=bpy.data.meshes.new('April • '+label)
  me.from_pydata(self.v,[],self.f)
  keys=list(dict.fromkeys(self.col))
  for key in keys:me.materials.append(swatch(key,materials))
  me.polygons.foreach_set('material_index',np.array([keys.index(c) for c in self.col],'i4'))
  me.polygons.foreach_set('use_smooth',np.array(self.smooth,bool))
  me.update()
  return me,keys

def daypack(p):
 p.cloth('Twill',[(0,.124,.066),(.012,.137,.074),(.083,.14,.078),(.123,.134,.072),(.179,.14,.081),
                  (.227,.133,.075),(.302,.135,.071),(.344,.122,.068),(.376,.101,.061),(.4,.058,.041),(.407,.008,.006)])
 p.cloth('Seam',[(.017,.093,.014),(.03,.112,.024),(.124,.11,.025),(.153,.096,.021),(.161,.081,.008)],.082)
 p.block('Canvas',(.04,.102,.117),(.064,.003,.031))
 p.block('Bark',(.052,.104,.118),(.029,.002,.019))
 p.stroke('Seam',[(-.042,-.031,.388),(-.036,-.033,.433),(-.019,-.034,.446),(.021,-.033,.448),(.041,-.033,.43),(.044,-.028,.39)],.009)
 for i in (-1,1):
  x=i*.073
  p.stroke('Seam',[(x,-.059,.371),(x,-.106,.338),(x,-.128,.28),(x,-.133,.179),(x*1.43,-.085,.047)],.013)
  p.stroke('Cord',[(i*.125,.05,.113),(i*.127,.043,.241),(i*.122,.033,.314),
          (i*.103,.029,.355),(i*.048,.019,.389),(0,.014,.395)],.0042)
  p.block('Zip',(i*.104,.033,.344),(.014,.007,.024))
 p.stroke('Zip',[(x,.103-abs(x)*.056,.131+.004*sin(18*x)) for x in (-.09,-.07,-.035,0,.037,.071,.092)],.0024,5)

def carrier(p):
 # A soft tote with two straps flopped to one side and the spines of books.
 p.cloth('Canvas',[(0,.122,.047),(.016,.127,.054),(.076,.134,.056),(.164,.13,.049),
   (.214,.138,.055),(.265,.14,.051),(.288,.142,.045),(.289,.137,.041),(.257,.13,.042)],power=.37)
 for i in (-1,1):
  y=.051*i-.019
  p.stroke('Cord',[(-.086,y,.275),(-.096,y+.003,.314),(-.043,y+.035,.365),(-.01,y+.061,.38),
          (.027,y+.062,.37),(.067,y+.043,.326),(.086,y,.28)],.0083)
  for x in (-.086,.086):p.block('Cord',(x,y+.004*i,.246),(.023,.007,.079))
 p.block('Folio',(-.013,-.039,.292),(.18,.019,.064),-.046)
 p.block('Pulp',(-.009,-.039,.324),(.17,.014,.001),-.046)
 p.block('Olive',(.021,-.017,.281),(.158,.02,.036))
 p.block('Pulp',(.024,-.017,.299),(.15,.016,.001))
 for j in range(7):
  h=(.047,.062,.078,.092,.078,.061,.049)[j]
  p.block('Coral',((j-3)*.016,.045,.109+h*.5),(.012,.007,h))
 p.block('Lead',(0,.045,.096),(.12,.006,.008))

def takeaway(p):
 p.turn('Pulp',[(0,.027),(.004,.029),(.106,.042),(.112,.043),(.114,.041)],18)
 p.turn('Kraft',[(.026,.032),(.027,.034),(.084,.041),(.086,.04)])
 for i in range(3):p.turn('Rib',[(.033+i*.005,.035+i*.00064),(.035+i*.005,.0353+i*.00064)])
 p.turn('Seam',[(.109,.043),(.11,.045),(.115,.045),(.116,.04),(.126,.038),(.128,.034),(.123,.031)],18)
 p.block('Lead',(0,.036,.127),(.015,.005,.003))

def hot_bottle(p):
 p.turn('Steel',[(0,.027),(.004,.032),(.016,.034),(.021,.034)])
 p.turn('Twill',[(.012,.033),(.015,.035),(.164,.035),(.174,.033),(.184,.027),(.188,.026)])
 p.turn('Steel',[(.187,.027),(.192,.027),(.194,.024),(.198,.024)])
 p.turn('Seam',[(.196,.028),(.222,.029),(.226,.026)])
 p.stroke('Cord',[(.02*cos(i*pi/10),0,.224+.024*sin(i*pi/10)) for i in range(11)],.0031)

def reading(p):
 p.block('Folio',(0,0,.001),(.227,.164,.002))
 p.block('Pulp',(.001,0,.014),(.221,.159,.024))
 p.block('Folio',(0,0,.027),(.227,.164,.002))
 p.block('Folio',(-.112,0,.014),(.003,.164,.026))
 p.block('Coral',(.013,-.01,.03),(.191,.109,.004),.112)
 p.block('Pulp',(.013,-.01,.038),(.19,.108,.013),.112)
 p.block('Coral',(.013,-.01,.045),(.191,.109,.002),.112)
 p.block('Pulp',(.014,-.012,.0462),(.095,.015,.0004),.112)
 p.block('Olive',(.031,.009,.0463),(.063,.006,.0006),.112)

def mug(p):
 p.turn('Pear',[(0,.034),(.004,.038),(.015,.041),(.112,.046),(.121,.045),(.122,.044),
               (.121,.042),(.113,.042),(.099,.042)],24)
 p.turn('Mocha',[(.103,.0422),(.108,.0422),(.107,.0414)],24)
 p.turn('Oat',[(.106,.037),(.1074,.037),(.10745,.031),(.10726,.029)],24)
 # The source contains the original grip in the hand. The top and bottom
 # join its two ends and leave the original skin between the knuckles.
 for path in [
   [(.039,0,.02),(.068,0,.017),(.085,0,.024),(.094,0,.037),(.095,0,.048)],
   [(.041,0,.113),(.059,0,.124),(.079,0,.126),(.094,0,.12),(.102,0,.106)]]:
  p.stroke('Pear',path,.0092,10)


def workbook(p):
 # Text block, tucked bookmark and ruled, half-filled spread. The last
 # highlighted line ends at the tip of the marker in the author's hand.
 p.block('Coral',(0,0,-.00488),(.192,.15,.0017))
 p.block('Pulp',(0,0,.0005),(.19,.147,.01015))
 p.block('Folio',(-.029,.079,.0006),(.008,.023,.0006))
 for s in (-1,1):
  x=s*.048
  for i in range(14):
   y=.058-.009*i
   p.block('Ruled',(x,y,.00564),(.075,.00047,.00009))
   if i>11 or (s<0 and i>3):continue
   for j in range(3 if s>0 or i<3 else 2):
    w=.008+.012*(.5+.5*sin(45*i+j*31))
    p.block('Folio',(x+.0245*(j-1),y+.0016,.00574),(w,.00104,.00009),.043*sin(i*2+j))
  p.block('Acid',(x+.011,.0318,.00578),(.04,.0032,.00009))
 p.stroke('Ruled',[(0,-.073,.0051),(0,.073,.0051)],.0007,5)
 for i in range(10):
  y=-.061+.0134*i
  p.stroke('Steel',[(-.003,y,.004),(-.003,y,.007),(-.001,y,.008),(.001,y,.008),(.003,y,.007),(.003,y,.004)],.00056,5)
def highlighter(p):
 # Only the part below the folded fingers is new. The green click end and
 # the grip are already in the scan.
 a=np.array((-.03761,.310699,.273853));b=np.array((-.061,.236,.406))
 q=lambda t:a+t*(b-a)
 for m,t0,t1,r in [('Acid',.0,.052,.0022),('Lead',.051,.098,.0042),
                   ('Acid',.095,.772,.0063),('Lime',.16,.245,.0069)]:
  p.stroke(m,[q(t0),q(t1)],r,9)

def programme(p):
 # A two-colour wayfinding diagram on the reader's side, geometric print
 # outside. Local Z+ faces the reader.
 p.block('Pulp',(0,0,0),(.1189,.168,.0024))
 p.block('Coral',(0,.056,.00128),(.11,.048,.00014))
 p.block('Lead',(-.021,.071,.00138),(.062,.005,.00014))
 for i in range(4):
  p.block('Pulp',(-.031,.046+.0041*i,.0014),(.03+i*.004,.0014,.00014))
 for i in (-1,1):
  for j in range(3):
   p.block('Ruled',(.031*i,.016-j*.019,.00129),(.022,.017,.0001))
  p.block('Folio',(.046*i,-.006,.00131),(.006,.064,.0001))
 p.block('Twill',(0,-.037,.00133),(.086,.009,.0001))
 p.block('Coral',(0,-.013,.00137),(.011,.035,.0001))
 p.block('Folio',(0.,0.,-.00127),(.117,.166,.00014))
 p.block('Olive',(.0,.008,-.00139),(.072,.004,.00015))
 for i in range(7):
  h=.029+.014*(3-abs(i-3))
  p.block('Coral',(.012*(i-3), .01+.5*h,-.00146),(.009,h,.00016))
 for i in range(4):p.block('Pulp',(.003,.008-.005*i,-.00154),(.057-.004*i,.0019,.00013))
 p.block('Olive',(.026,-.064,-.0016),(.038,.004,.0002))

def soda(p):
 p.turn('Steel',[(0,.026),(.003,.027),(.01,.032),(.103,.032),(.111,.026),(.113,.027),(.116,.027),(.116,.026),(.114,.024)])
 p.turn('Coral',[(.01,.0321),(.012,.0324),(.103,.0324)])
 p.turn('Kraft',[(.031,.0326),(.039,.0326)])
 p.block('Lead',(0,.012,.1143),(.011,.013,.0005))
 p.block('Steel',(0,-.004,.115),(.009,.017,.0012),.12)
 p.block('Seam',(0,-.008,.11565),(.004,.006,.0004),.12)

DESIGNS={
 'Rucksack':daypack,'Tote':carrier,'Coffee':takeaway,'Flask':hot_bottle,
 'Coursework':reading,'Book':workbook,'Marker':highlighter,'Venue map':programme,
 'Apple mug':mug,'Can':soda}
# Prop marks are x in studio space, course difference and distance behind
# the lip, then angle and optional swatch. Do not occupy the central aisle.
STEPS={
 '015049':(('Tote',-5.352,0,.126,.059,'Canvas'),('Coffee',-5.171,-1,.146,-.067,'Kraft')),
 '102034':(('Flask',-4.386,0,.104,.19,'Cardinal'),),
 '042018':(('Rucksack',-3.288,0,.132,.063,'Cornflower'),('Can',-2.363,-1,.138,-.453,None)),
 '028053':(('Coffee',-2.022,0,.145,.207,'Forest'),),
 '102052':(('Coursework',-4.478,0,.129,-.17,None),('Flask',-5.305,-1,.103,.415,'Twill')),
 '027038':(('Tote',-4.114,0,.141,-.155,'Kraft'),('Can',-4.023,-1,.119,.11,None)),
 '023046':(('Rucksack',-2.356,0,.125,.076,'Twill'),),
 '027025':(('Tote',4.793,0,.144,.131,'Canvas'),('Coffee',4.686,-1,.123,.193,'Cardinal')),
 '028021':(('Coursework',1.371,0,.144,.086,None),),
 '161013':(('Rucksack',2.721,0,.125,.016,'Bark'),),
 '023017':(('Coffee',4.981,-1,.141,.114,'Kraft'),),
 '027048':(('Rucksack',2.886,0,.124,-.06,'Cornflower'),('Flask',3.75,0,.106,.327,'Cornflower')),
 '042003':(('Coffee',1.839,-1,.108,.524,'Kraft'),),
 '015032':(('Coffee',-10.764,0,.176,.297,'Forest'),),
 '040023':(('Tote',-10.773,-1,.166,-.158,'Canvas'),),
 '102019':(('Flask',10.853,0,.169,.316,'Cardinal'),),
 '112018':(('Coffee',10.829,-1,.148,.321,'Kraft'),)}
INK={'Coffee':'Kraft','Rucksack':'Twill','Tote':'Canvas','Flask':'Twill'}
HELD={
 '015032':(('Book',(-.0211,.2791,.2699),(-.204,.255,-.00086)),('Marker',(0,0,0),(0,0,0))),
 '027025':(('Venue map',(.00289,.2941,.31968),(.91794,-.06443,.05106)),),
 '161013':(('Apple mug',(-.046,.262,.49),(0,0,0)),)}
def accessories(code,point,course,lower):
 for label,position,angle in HELD.get(code,()):
  yield label,position,angle,None
 for label,x,delta,v,angle,ink in STEPS.get(code,()):
  y,z=nosing(course+delta,lower)
  yield label,(point[0]-x,point[1]-y-v,z-point[2]+.00115),(0.,0.,angle),ink
def animate(s,cam,report):
 import bpy
 if NAME in bpy.data.collections:raise RuntimeError(NAME+' already built')
 top=bpy.data.collections.new(NAME)
 top.hide_render=True;top.hide_viewport=True
 top['attribution']=ATTRIBUTION
 top['use']='Optional, static April illustration · enable in viewport and camera'
 s.collection.children.link(top)
 meshes={};swatches={};groups={};rows=[]
 total=0
 for group,code,title,point,angle,dye,n in placement():
  if group not in groups:
   c=bpy.data.collections.new(NAME+' / '+group)
   top.children.link(c);groups[group]=c
  col=groups[group]
  actor=sitter(col,code,title,point,angle,dye)
  total+=len(actor.data.polygons)
  marks=[]
  for label,p,a,ink in accessories(code,point,n,group=='Return flights'):
   if label not in meshes:
    product=Detail();DESIGNS[label](product)
    meshes[label]=product.mesh(label,swatches)
    total+=sum(len(f)-2 for f in product.f)
   me,keys=meshes[label]
   prop=bpy.data.objects.new('April • '+code+' • '+label,me)
   col.objects.link(prop)
   prop.parent=actor;prop.location=p;prop.rotation_euler=a
   if ink and ink!=INK[label]:
    slot=prop.material_slots[keys.index(INK[label])];slot.link='OBJECT'
    slot.material=swatch(ink,swatches)
   marks.append(dict(node=prop.name,item=label,location=p,rotation=a,material=ink))
  rows.append(dict(code=code,node=actor.name,title=title,place=group,anchor=list(point),course=n,
                   yaw=angle,dye=dye,props=marks))
 assert total<135000,total
 top['distinct triangles']=total
 report['recess']=rows
 print(NAME,len(rows),'figures,',sum(len(m['props'])for m in rows),'carry pieces,',total,'unique triangles',flush=True)
 return top
