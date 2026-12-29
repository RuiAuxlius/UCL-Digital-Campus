"""The clock facing into the passage on the SOUTH pavilion.
Gower Street, view by Dhowes9. See research/gateway.md. The retained older
pavilions are available by omitting this layer from the source building list.
"""
from math import pi,sin,cos,tau,hypot
import geo as g
from wings import Face,circle
from campus_api import camera,CAMERAS
import gateway as gate
from random import Random
PALETTE={'timeLead':'4C5153','timeFace':'eeeada','timePaper':'e9e7da','timeSerif':'262024',
'timePaint':'e2e0d4','timeGutter':'626367','timeWet':'a19e94','timeLip':'b7b5a9',
'timeWash':'b0aea6','timeGloss':'1a191d','timeCopper':'6b5545','timeEdge':'777066',
'timeGilt':'b3935e','timeFilm':'d6d5cb','timeInk':'413c3b'}
DARK='timeSerif'
CLOCK='timeFace'
CAP='timePaint'
FLASH='timeLead'
T=.039
def letters(f,z):
 # Draw radial Roman numerals with a narrow stem, a hairline and a serif.
 # Numeral tops point outwards even in the lower half.
 def letter(k):
  s,c=sin(k*pi/6),cos(k*pi/6)
  def pos(x,r):
   a=k*pi/6+x/.283
   return (r*sin(a),z+r*cos(a))
  def polygon(v):
   f.poly([pos(i*.00093,h*.001)for i,h in v],T-.0005,T+.0017,DARK,'Roman enamel')
  def rect(x,a,b,d):
   polygon([(x-a,b),(x+a,b),(x+a,d),(x-a,d)])
  body=('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')[k]
  width={'I':29,'X':52,'V':49}
  x=-sum(width[c]for c in body)*.5
  for c in body:
   w=width[c];x+=.5*w
   if c=='I':
    polygon([(x-6.1,223),(x+6.4,223),(x+5.1,314),(x+6.3,337),(x-6.4,337),(x-5.25,313)])
    for h in (224,334):rect(x,12.03,h-1.94,h+1.94)
   elif c=='V':
    polygon([(x-22,335),(x-10,335),(x+4,246),(x+1,218),(x-2,218)])
    polygon([(x+1,226),(x+3,216),(x+22,336),(x+17,336)])
    for h in (-15,16):rect(x+h,9,332,336)
   else:
    polygon([(x-22,335),(x-9,335),(x+24,223),(x+11,223)])
    polygon([(x-20,223),(x-15,223),(x+19,336),(x+13,336)])
    for u in (-16,16):
     for h in (224,334):rect(x+u,9.93,h-1.8,h+1.8)
   x+=.5*w
 for k in range(12):letter(k)
def arms(f,z):
 # 15.931 UTC under the September sky. Minute hand at 55.86 min.
 for j,(a,length)in enumerate((((4+.931)/12*tau,.208),(.931*tau,.302))):
  w=.0148 if j==0 else .011
  def uv(x,y):return (x*cos(a)+y*sin(a),z+y*cos(a)-x*sin(a))
  t=.052+j*.016
  from_xy=[(-.106,.593),(-.075,.77),(-.038,.608),(-.016,1.32),(.017,1.21),(.038,.59),
    (length*.435,.702),(length*.635,1.4),(length,.0)]
  shape=[uv(u*w,y)for y,u in from_xy]+[uv(-u*w,y)for y,u in from_xy[-2::-1]]
  f.poly(shape,t,t+.006,'timeGloss','Blued steel')
  u,v=uv(0.,-.087)
  circle(f,u,t+.003,v,.02,.0045,'timeGloss',28,6)
  u,v=uv(0.,.625*length)
  f.rod((u,t+.005,v),(u,t+.008,v),.008,'timeInk',18)
  f.rod((0,t-.001,z),(0,t+.009,z),.022-j*.002,'timeGloss',40)
 f.rod((0,T,z),(0,.091,z),.009,'timeCopper',16)
 f.rod((0,.079,z),(0,.089,z),.0127,'timeGilt',6)
 f.rod((-.0063,.091,z-.0031),(.0063,.091,z+.0031),.0019,'timeGloss',5)
def watch(f,z):
 # The cast rim is narrow. A continuous dark metal ring reads too heavily
 # from the street. A very thin minute track sits just behind the rim.
 for a,b,r,m in [(.001,.015,.38,'timeEdge'),(.015,T-.002,.377,CLOCK),(T-.002,T,.368,CLOCK)]:
  f.rod((0,a,z),(0,b,z),r,m,128)
 for r,a,h,m in [(.376,.005,T-.006,'timeLip'),(.37,.0035,T-.003,CAP),(.352,.0013,T,'timeEdge'),
                   (.148,.0011,T,'timeWash'),(.141,.001,T,'timeWash'),(.027,.003,T,'timeCopper')]:
  circle(f,0,h,z,r,a,m,128,7)
 for k in range(60):
  a=k*pi/30;s,c=sin(a),cos(a)
  u,v=.363,.3395 if k%5==0 else .35
  f.rod((u*s,T+.00066,z+u*c),(v*s,T+.00066,z+v*c),.002 if k%5 else .0031,DARK,5)
  if k%15==0:
   f.rod((.344*s,T,z+.344*c),(.344*s,T+.0024,z+.344*c),.004,'timeCopper',8)
 # Light raised bands inside the original dial. No unverified maker's name.
 letters(f,z);arms(f,z)
def vents(f,z):
 # Six shadow gaps, five deep, inclined white louvre boards.
 f.b(0,.003,z,.856,.025,.851,'gateUmbra','Dark reveal')
 for s in (-1,1):
  f.b(s*.429,.019,z,.052,.057,.9,CAP,'Fillet',.002)
  f.b(0,.019,z+.424*s,.86,.058,.051,CAP,'Ogee',.003)
  f.b(0,.035,z+.421*s,.815,.045,.023,'timeFilm','Stop',.002)
 for i in range(5):
  dz=(i-2)*.133
  g.box('Weatherboard',f.p(0,.037,z+dz),(.805,.063,.075),CAP,(.096,0,f.a),.0035)
  # Turn the lip over the exterior arris. The canted face sheds rain.
  g.box('Splayed drip',f.p(0,.066,z+dz+.016),(.808,.028,.056),CAP,(-.383,0,f.a),.003)
  f.b(0,.067,z+dz-.027,.811,.016,.009,'timeLip','Drip groove',.001)
def crown(x,y,h,cap,head):
 w=head*2
 g.box('Painted boarding',(x,y,(cap+h-.116)*.5),(w,w,cap-h-.221),CAP,bevel=.005)
 for k,m,d,a,b in [
 (0,FLASH,.019,-.022,.082),(1,'timeGutter',.026,.06,.082),(2,'timeFilm',.05,.077,.096),
 (3,'timeLip',.018,.093,.105),(4,'timeLip',.022,cap-h-.208,cap-h-.169),
 (5,CAP,.045,cap-h-.176,cap-h-.15),(6,'timeFilm',.074,cap-h-.156,cap-h-.132),
 (7,FLASH,.081,cap-h-.132,cap-h-.113),(8,'timeGutter',.077,cap-h-.117,cap-h-.105),
 (9,'timeLead',-.016,cap-h-.111,cap-h-.016),(10,'timeGutter',-.009,cap-h-.024,cap-h)]:
  g.box('Lead cap · '+str(k),(x,y,h+.5*(a+b)),(w+2*d,w+2*d,b-a),m,bevel=.003)
 z=(cap+h)*.5-.057
 south=x>gate.X
 for j in range(4):
  f=Face(x,y,j*pi/2).offset(0,head)
  for s in (-1,1):
   f.b(s*(head-.01),.00056,z,.024,.004,cap-h-.32,'timeFilm','Mitre',.001)
  if j in (0,2):vents(f,z)
  elif j==3 and south:watch(f,z+.008)
  else:
   # The unrevealed sides are treated as plain boarding.
   for i in range(-3,4):
    f.b(i*w/8,.00043,z,.001,.001,cap-h-.308,'timeFilm','Paint edge')
  for i in range(-2,3):
   for zz in (cap-.086,h+.039):
    f.rod((i*.218,-.015,zz),(i*.218,.022 if zz<h+.1 else -.013,zz),.004,'gateBeam',8)
  for i in range(3):
   u=(i-1)*.338
   f.b(u,.013,h+.06,.044,.019,.083,'timeGutter','Clip',.0018)
   f.rod((u,.022,h+.07),(u,.025,h+.07),.004,CAP,7)
def prepare():
 gate.finale=crown
def build():
 x=gate.X+gate.P['centres']/2-gate.P['louvre']/2
 y=gate.Y+gate.P['skew'];z=(gate.P['cap']+gate.P['ridge'])*.5-.049
 p=(x-.047,y,z)
 if 982 in CAMERAS:CAMERAS[982].update(eye=[-.632,-63.157,1.703],target=[x,y,4.241])
 for i,name,q,l,a in [
 (1776,'Time at the South Lodge',(-.424,-62.461,5.045),125.,8.094),
 (1777,'The clock above the gate',(-1.041,-66.771,2.359),61.2,4.5),
 (1778,'West light and slate',(.706,-64.334,3.967),59.81,5.06)]:
  camera(i,name,q,p,l);CAMERAS[i].update(focus=sum((q[k]-p[k])**2 for k in range(3))**.5,aperture=a)

def apply_materials():
 import bpy,finishes
 for k,h in {**PALETTE,**{n:c for n,c in gate.PALETTE.items()if n.startswith('gateSlate')}}.items():
  b=bpy.data.materials.get(k)
  if not b or not b.node_tree:continue
  tree=b.node_tree
  bs=tree.nodes.get('Principled BSDF')
  if not bs or tree.nodes.get('Enamel / metres'):continue
  def mk(typ,label,x,y):
   n=tree.nodes.new('ShaderNode'+typ)
   n.location=(x,y);n.name=n.label=label
   return n
  def connect(n,v,r,a):
   tree.links.new(n.outputs[v],r.inputs[a])
  base=finishes.rgb(h)
  paint=k in ('timeFilm','timePaint','timeLip')
  slate=k.startswith('gateSlate')
  metal=k in ('timeLead','timeGloss','timeCopper','timeGutter','timeGilt','timeEdge')
  if metal:bs.inputs['Metallic'].default_value=.74
  bs.inputs['Roughness'].default_value=.458 if paint else .304 if metal else .35
  bs.inputs['Coat Weight'].default_value=.061 if paint else .188 if not slate else .082
  bs.inputs['Coat Roughness'].default_value=.29
  p=mk('NewGeometry','Enamel / metres',-1541,455)
  def noise(label,scale,detail,x,y):
   node=mk('TexNoise',label,x,y)
   node.inputs['Scale'].default_value=scale;node.inputs['Detail'].default_value=detail
   node.inputs['Roughness'].default_value=.668 if paint else .637
   return node
  v=mk('VectorMath','Water track',-1320,486);v.operation='MULTIPLY'
  v.inputs[1].default_value=(2.07,2.07,.483 if paint else 1.504)
  connect(p,'Position',v,0)
  n=noise('Streaks',10.21 if not slate else 3.87,5.93,-1091,581)
  connect(v,0,n,'Vector')
  ram=mk('ValToRGB','Flaked coat' if paint else 'Age',-802,626)
  for e,pos,mul in zip(ram.color_ramp.elements,(.326,.489) if paint else (.269,.732),(.645,1.06)if paint else (.529,1.433)if slate else (.743,1.13)):
   e.position=pos;e.color=tuple(min(1.,x*mul)for x in base[:3])+(1.,)
  connect(n,'Fac',ram,'Fac');connect(ram,0,bs,'Base Color')
  a=noise('Pores',175.,3.5,-1029,184)
  connect(p,'Position',a,'Vector')
  wear=mk('Bump','Minerals',-484,197)
  wear.inputs['Distance'].default_value=.00053 if paint else .00132 if slate else .00012
  wear.inputs['Strength'].default_value=.236 if paint else .148 if slate else .109
  connect(a,'Fac',wear,'Height')
  if paint or slate:
   b=mk('Bump','Recess',-274,249)
   b.inputs['Distance'].default_value=.0027 if paint else .00129
   b.inputs['Strength'].default_value=.381 if paint else .347
   connect(wear,0,b,'Normal')
   connect(ram,0,b,'Height');connect(b,0,bs,'Normal')
  else:connect(wear,0,bs,'Normal')

