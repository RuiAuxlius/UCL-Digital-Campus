"""Wilkins Terrace in High Windows. Camera survey in lightcourt17.py.

The pierced stone screen, two masonry returns, Physics pressed white
window surrounds, stepped apron and plant screens are three-dimensional.
No traced picture is used as a material or backplate.
"""
from pathlib import Path
from math import sin,cos,pi,tau,atan2,ceil
from random import Random
import json
import bpy
import numpy as np
from mathutils import Vector
from forumjoinery16 import Run,collection
from finishes16 import solid,bs,flat,color,surface
from masonry16 import swatch
from refit16 import world,write,groups
D=Path(__file__).resolve().parents[1]
LAND=D/'fronts/terrace17.json'
COURT='198   /   Wilkins Terrace'
G=.794;F=55.193
def data():return json.loads(LAND.read_text())
def materials():
 m={}
 for k,n in zip(['mortar','lead','rail','slate','soil'],['Dust','Oxidised zinc','Georgian iron','Weathered lead','Soil']):
  m[k]=bpy.data.materials['VF / '+n]
 m.update((k,bpy.data.materials[k])for k in ['rfAlba','rfAsh','rfInox','rfCoir','rfBirch','rfHearth'])
 def new(k,c,r=.56,metal=0):m[k]=solid('Court   /   '+k,c,r,metal)
 for j in range(7):m['b'+str(j)]=bpy.data.materials['VF / London stock '+str(j)]
 for j,c in enumerate(['DDD6CB','DDD9D1','E2DFD8','E0DAD2','D8D2C5','E1DEDA','E2DCCC']):
  t=solid('Court   /   Shelly limestone '+str(j),c,.641)
  surface(t,(1.47,1.,2.34),color(c),1.619,82.7,(.73,.721,.702),(1.248,1.241,1.288),(.723,.536),.00031,.281)
  m['p'+str(j)]=t
 for j,c in enumerate(['B5845F','B88958','AB7951','A4744A','CC995F','BC935C']):
  t=solid('Court   /   bench '+str(j),c,.388)
  surface(t,(11.,11.57,.78),color(c),2.026,25.31,(.571,.51,.44),(1.48,1.447,1.389),(.502,.31),.000157,.226)
  m['oak'+str(j)]=t
 for j,c in enumerate(['677776','546664','405057','485861','766F62','535D61']):
  new('light'+str(j),c,.125+.012*j,.289)
  p=bs(m['light'+str(j)]);p.inputs['Coat Weight'].default_value=.492
  p.inputs['Coat Roughness'].default_value=.071;p.inputs['Specular IOR Level'].default_value=.668
 for j,c in enumerate(['8F744B','AD8859','A3835C','B39366','B59361','B99B6D','A88659']):
  m['t'+str(j)]=swatch('Terrace stock '+str(j),c)
 new('steel','4F4943',.359,.664)
 new('overhang','E3DFD4',.349,.6)
 new('paint','EBE8DF',.429,.082)
 new('lime','C2B9AB',.68)
 new('sash','D3D1C6',.463,.203)
 new('flash','998F79',.388,.742)
 new('pane','849298',.138,.426)
 new('tinted','67787F',.13,.441)
 new('flue','7B7B74',.302,.689)
 new('grout','9C917D',.713)
 new('bedding','857560',.718)
 new('felt','393533',.702)
 new('shoe','302F2D',.358,.61)
 new('rail','211F20',.43,.54)
 return m
def install(r,x=0.,y=0.,rot=0.):
 q=r.draw()
 if x or y or rot:
  for o in r.col.objects:o.location=(x,y,0);o.rotation_euler.z=rot
 return q
def blocks(r,side,label,a,b,z,Z,d,rand,stone='b',height=.0746,mod=.2202):
 # 215 mm stocks with a shallow separate recessed mortar bed.
 # Project slightly different depths for worn and repointed courses.
 assert b>a+.072 and Z>z+.07
 def slab(name,v,w,h,H,into,out,m):
  if side:r.slab(name,d+into,d+out,v,w,h,H,m)
  else:r.slab(name,v,w,d-out,d-into,h,H,m)
 slab(label+' • bed',a,b,z,Z,-.185,-.013,'bedding')
 # Half bond closes each bay with a trimmed half brick in alternate rows.
 rows=round((Z-z)/height);cols=max(1,round((b-a)/mod));u=(b-a)/cols;rise=(Z-z)/rows
 n=0
 for k in range(rows):
  count=cols+k%2
  for i in range(count):
   v=a+max(0,(i-.5*(k%2))*u);w=min(b,a+(i+1-.5*(k%2))*u)
   h=z+k*rise
   slab(label,v+.0033,w-.0033,h+.0037,h+rise-.0037,-.037,rand.uniform(-.0027,.00248),stone+str(rand.randrange(7)))
   n+=1
 return n
def physics(c,m,study):
 q=study['physics'];rand=Random(3023)
 r=Run(c,m,'01   /   Seven stacked surrounds and fourteen attic lights')
 pitch=q['pitch_m'];length=7*pitch
 (x,y),(X,Y)=q['boundary'];rot=atan2(x-X,Y-y)
 h=q['sill_m'];rise=q['storey_m'];e=q['course_m']
 crown=h+2*rise+2.578
 def course(a,b,d,D,mat,n='Coursing'):
  r.slab(n,-.324,d,-D,length+D,a,b,mat)
 def sash(j,a,A,z,Z,frame):
  # Physically separated glazing, lining, runners and old aluminium rails.
  # The four-part cross windows repeat up each stack.
  ground=frame==0;short=frame==2
  f=.065 if not short else .048;off=-.089 if ground else -.143
  r.slab('Undercoat at the recess',-.402,off-.038,a,A,z,Z,'felt')
  for lo,hi in [(a,a+f),(A-f,A)]:
   r.slab('Rebated lining',off-.069,off+.036,lo,hi,z,Z,'sash')
  for v in [z,Z-f]:
   r.slab('Window head and cill',off-.069,off+.043,a+f,A-f,v,v+f,'sash')
  r.slab('Painted weather bar',off-.012,off+.082,a-.014,A+.014,z-.018,z+.04,'paint')
  mid=(a+A)*.5
  pts=[(a+f,mid-.024),(mid+.024,A-f)]
  r.slab('Twin vertical lights',off-.038,off+.027,mid-.024,mid+.024,z+f,Z-f,'paint')
  heights=([z+.73*(Z-z)] if ground or short else [z+.205*(Z-z),z+.778*(Z-z)])
  for u in heights:
   r.slab('Top hung vent',off-.032,off+.032,a+f,A-f,u-.021,u+.022,'paint')
  for left,right in pts:
   tone=rand.randrange(4)
   for k,(lo,hi)in enumerate(zip([z+f]+[u+.022 for u in heights],[u-.021 for u in heights]+[Z-f])):
    r.slab('Garden reflection',off-.063,off-.018,left,right,lo,hi,'light'+str(tone if rng_light(j,k)else rand.randrange(6)))
    if k==1 and not short and rand.random()<.62:
     r.slab('Day blinds',off-.016,off-.012,left+.006,right-.006,hi-rand.uniform(.067,.394),hi,'lime')
  if not short:
   r.slab('Opening stay',off+.031,off+.051,mid+.019,mid+.039,z+.705,z+.856,'steel')
 def rng_light(j,k):return k!=0 and j%5!=3
 # Continuous return, rustication and the recessed basement storey.
 course(-.23,.52,.036,.045,'bedding')
 course(e-.113,e-.064,.043,.063,'p0')
 course(e-.064,e+.017,.107,.106,'p5')
 course(e+.017,h,.049,.053,'p3')
 n=0;lo=0.
 for j in range(7):
  center=pitch*(.5+j);a=center-.734;A=center+.734
  n+=blocks(r,True,'Bricks below cill',lo,center-.585,.516,e-.113,0.,rand,'t')
  n+=blocks(r,True,'Bricks below cill',center-.585,center+.585,.516,1.467,0.,rand,'t')
  n+=blocks(r,True,'Bricks below cill',center-.585,center+.585,3.208,e-.113,0.,rand,'t')
  r.slab('Bed joint',-.348,-.132,center-.614,center+.614,1.431,3.254,'bedding')
  sash(j,center-.585,center+.585,1.467,3.208,0)
  r.slab('Lower cast sill',-.119,.066,center-.639,center+.639,1.418,1.476,'p0')
  n+=blocks(r,True,'Yellow stocks',j*pitch,a,h,crown,0.,rand)
  n+=blocks(r,True,'Yellow stocks',A,pitch*(j+1),h,crown,0.,rand)
  for side in (-1,1):
   u=center+.666*side
   r.slab('Stone jamb',-.3,.034,u-.068,u+.068,h,crown,'p2')
   r.slab('Outer fillet',.034,.055,u-.016,u+.016,h,crown,'p5')
  for k in range(3):
   z=h+k*rise;Z=z+2.283
   sash(j+k,a+.136,A-.136,z,Z,1)
   R=h+(k+1)*rise if k<2 else crown
   r.slab('Pressed spandrel',-.377,-.051,a+.136,A-.136,Z,R,'p0')
   r.slab('Returned head',-.2,.025,a+.136,A-.136,Z,Z+.091,'p1')
   if k<2:
    for b in (.284,.818):
     r.slab('Recessed band',-.131,-.012,a+.136,A-.136,Z+b,Z+b+.046,'p3')
    r.slab('Sill • oversail',-.18,.029,a+.136,A-.136,R-.071,R-.01,'p5')
  lo=center+.585
 n+=blocks(r,True,'Bricks below cill',lo,length,.516,e-.113,0.,rand,'t')
 z=crown
 for a,b,d,mat in [(0,.051,.047,'p3'),(.051,.435,.069,'p2'),(.435,.492,.098,'p1'),(.492,.543,.147,'p0'),(.543,.639,.225,'p5'),(.639,.682,.248,'lead')]:
  course(z+a,z+b,d,d,mat,'Projecting cornice')
 z+=.682
 for j in range(7):
  mid=(j+.5)*pitch
  n+=blocks(r,True,'Attic stock',j*pitch,mid-.854,z,z+1.736,-.183,rand,'t')
  n+=blocks(r,True,'Attic stock',mid+.854,(j+1)*pitch,z,z+1.736,-.183,rand,'t')
  for u in (mid-.427,mid+.427):
   sash(14+j,u-.427,u+.427,z,z+1.736,2)
 course(z+1.736,z+1.864,.449,.429,'p3')
 course(z+1.864,z+1.927,.46,.44,'lead')
 r.slab('Attic flat',-5.66,-.32,-.16,length+.15,z+1.656,z+1.897,'slate')
 r.slab('West parapet',-5.66,-.478,-.145,length+.147,z+1.892,z+2.012,'lead')
 # Side and roof are inferred beyond the photographed elevation.
 r.slab('Inner leaf',-5.572,-.379,0,length,-.491,z+1.688,'t2')
 for j in range(4):
  y1=length-5.71+j*.361
  r.cyl('Flue',-1.07,y1,z+1.914,z+3.661,.086,'flue',16)
  for q0 in [2.25,3.369,3.628]:r.cyl('Restraint band',-1.07,y1,z+q0,z+q0+.048,.093,'steel')
 for k in (3.709,12.67):
  r.slab('High roof plant',-4.28,-1.29,k,k+4.72,z+1.89,z+2.918,'sash')
  r.slab('Plant capping',-4.4,-1.214,k-.06,k+4.789,z+2.915,z+2.974,'slate')
  for row in range(10):r.slab('Louvre',-1.338,-1.17,k+.143,k+2.557,z+2.036+row*.068,z+2.075+row*.068,'flue')
 # Close the 5.7m return to the western cloister.
 r.slab('Blind return',-6.518,-.479,-5.876,.012,-.49,z+.167,'t2')
 n+=blocks(r,True,'Return stock',-5.856,.008,.156,z+.144,-.443,rand,'t')
 for i in range(2):
  r.pipe('Wrinkled downpipe',(-.27,-.188-i*4.99,.59),(-.27,-.188-i*4.99,z+.156),.067,.067,'rail',12)
 r.slab('End above the covered way',-2.16,.09,length-.02,length+.58,.084,z+.052,'t1')
 return dict(**install(r,x,y,rot),stock=n,stacks=7,lights=42,storey=rise)

def setting(u):return -42.081+(u-297)*(29.837/854.)
def level(v):return G+(610-v)*13.374/387.
def aperture():
 return [setting(687),setting(804),level(419)]
def face(c,m):
 r=Run(c,m,'02   /   Splayed screen • running ashlar and brick recesses')
 rng=Random(31468)
 # A single construction grid across the facade. Full-height jambs at
 # the opening, open lights above, stock brick within the deep recesses.
 def panel(a,b,h,H,d=.592,off=0.,bond=1.,mat=None):
  if b-a<.003 or H-h<.003:return
  s=F+off
  r.slab('Limestone backing',a,b,s+.026,s+d,h,H,'grout')
  nh=max(1,round((H-h)/.431));mh=max(1,round((b-a)/bond))
  rise=(H-h)/nh;span=(b-a)/mh
  for j in range(nh):
   k=j%2 if mh>1 else 0
   for i in range(mh+k):
    x=max(a,a+(i-k*.5)*span);X=min(b,a+(i+1-k*.5)*span)
    r.slab(('Cut limestone',.00124),x+.0022,X-.0022,s+rng.uniform(-.0011,.0011),s+.0354,h+j*rise+.002,h+(j+1)*rise-.002,mat or 'p'+str(rng.randrange(7)))
  for x in (a,b-.029):
   r.slab('Through return',x,x+.029,s+.026,s+d,h,H,'p1')
  for z in (h,H-.038):
   r.slab('Soffit and nosing',a,b,s+.028,s+d,z,z+.038,'p0')
 n=0
 def bay(a,b,z,Z,top=False,twin=False):
  nonlocal n
  x=setting(a);X=setting(b);mid=(x+X)*.5
  if not top:n+=blocks(r,False,'Inset stock',x,X,z,Z,F+.557,rng,'t')
  r.slab(('Dressed sill',.0015),x,X,F+.009,F+.558,z,z+.042,'p1')
  for A,sgn in ((x,1),(X,-1)):
   r.slab('Plumb return',min(A,A+sgn*.047),max(A,A+sgn*.047),F+.031,F+.559,z,Z,'p2')
  if twin:r.slab(('Slender pier',.003),mid-.057,mid+.057,F+.046,F+.472,z,Z,'p3')
  if top:
   for u in (x+.112,mid+.074,X-.112):
    r.slab('Column ironwork',u-.012,u+.012,F+.481,F+.509,z,Z,'flash')
  if not top:
   for v in (x+.082,X-.082):
    r.slab('Drain kerf',v-.013,v+.013,F+.406,F+.544,z+.039,z+.046,'lead')
 def arcade(start,end,spans,z,Z,**kw):
  a=start
  for b,c0 in spans:
   panel(setting(a),setting(b),z,Z)
   bay(b,c0,z,Z,**kw);a=c0
  panel(setting(a),setting(end),z,Z)
 A=setting(297);B=setting(1151);L,R,H=aperture()
 s=level(597);t=level(457);u=level(416);v=level(313)
 w=level(296);z=level(233);Z=level(223)
 for a,b,bays in [(297,678,[(336,429),(449,543),(564,658)]),(861,1151,[(908,1002),(1023,1114)])]:
  panel(setting(a),setting(b),G,s)
  arcade(a,b,bays,s,t)
  panel(setting(a),setting(b),t,u)
 # The passage has its own inner lintel. It is deliberately off-centre.
 panel(setting(678),L,G,H,.94)
 panel(R,setting(861),G,H,.85)
 panel(setting(678),setting(861),H,v,.883,.054,.728)
 arcade(297,678,[(344,407),(429,490),(511,574),(595,658)],u,v,twin=True)
 arcade(861,1151,[(881,944),(965,1027),(1049,1112)],u,v,twin=True)
 panel(A,B,v,w)
 arcade(297,1151,[(323+58.79*i,361+58.79*i)for i in range(14)],w,z,twin=True,top=True)
 panel(A,B,z,Z,.658)
 r.slab('Cover flashing',A-.015,B+.015,F-.014,F+.675,Z,Z+.026,'p3')
 # A dark cut-back lining in the opening and a projecting low white ceiling.
 for a,b in [(L-.082,L),(R,R+.082)]:
  r.slab('Passage lining',a,b,F+.258,F+3.803,G,H,'bedding')
  r.slab('Shadow skirting',a-.004,b+.004,F+.453,F+3.803,G,G+.201,'felt')
 r.slab('Bridge soffit',L,R,F+.374,F+5.106,H-.19,H,'p2')
 q=(L+R)*.5
 r.slab('Suspension pocket',q-1.876,q+1.876,F+3.021,F+3.307,H-3.442,H-.117,'felt')
 r.outline('Dropped floating ceiling',q-1.514,q+1.514,
   [(F+.465,H-.144),(F+1.45,H-1.294),(F+2.301,H-2.058),(F+3.02,H-2.627),(F+3.12,H-2.501),(F+2.374,H-1.989),(F+1.563,H-1.173),(F+.571,H-.103)],'lime')
 for x in [q-1.493,q+1.493]:
  r.slab('Suspended edge',x-.029,x+.029,F+.627,F+3.375,H-.528,H-.361,'steel')
 # Return at the far north corner of the deck and work beneath mezzanine.
 r.slab('Return to Physics',-43.649,A,F-.228,F+.251,-.28,11.37,'t1')
 r.slab('Corner wall',-42.931,A-.018,F+.126,F+4.822,G,13.447,'p3')
 r.slab('Return lintel',A,B,F+.799,F+6.451,H+.03,w-.102,'t3')
 for a,b in ((A,L-.406),(R+.43,B)):
  r.slab('Solid rear of the screen',a,b,F+.708,F+6.451,G,H+.031,'t1')
 return dict(**install(r),ground_bays=5,paired_bays=7,paired_lights=14,recess_bricks=n,clear_opening=[L,R,H])
def backdrop(c,m):
 r=Run(c,m,'03   /   Returns, roof lights, perforated metal and service court')
 rng=Random(1947)
 # The new glass roof rises behind the open top course. Width and height
 # set by the photograph. The rear elevation, out of frame, is conjectural.
 y=59.336;z=10.914;W=18.251
 p=-39.979
 r.slab('Rear return',p-.237,p+W+.173,y+.469,y+7.768,z-.62,19.663,'lime')
 n=13
 for j in range(n):
  a=p+W*j/n;b=p+W*(j+1)/n
  r.slab('Curtain return',a,b,y+.162,y+.514,z,18.446,'tinted' if j%3 else 'pane')
  for k in range(2):
   u=z+1.015+k*3.062
   r.slab('Recessed daylight',a+.069,b-.069,y+.104,y+.169,u,u+1.641,'light'+str(rng.randint(0,2)))
   r.slab('Vitreous enamel',a+.015,b-.015,y+.077,y+.175,u+1.655,u+2.998,'pane' if j%4 else 'sash')
  for k in range(19):
   v=17.381+k*.111
   r.slab('Fritted louvres',a,b,y-.299,y-.233,v,v+.071,'overhang')
  for k in range(3):
   v=z+k*3.062
   r.slab('Stringers',a,b,y+.06,y+.187,v+.973,v+1.038,'sash')
 for j in range(n+1):
  x=p+W*j/n
  r.slab('White curtain mullions',x-.045,x+.045,y-.54,y+.13,z,20.323,'paint')
  r.slab('Fin top',x-.034,x+.034,y-.542,y+1.186,20.233,20.322,'overhang')
 for j in range(3):
  v=19.766+j*.241
  r.slab('Top guard',p,p+W,y-.155,y-.101,v,v+.04,'sash')
 # Warm older storey behind screens and narrow service stair at east end.
 n=blocks(r,False,'Brick penthouse',-24.03,-18.62,12.506,17.428,60.158,rng,'b')
 r.slab('Roof flue capping',-24.185,-18.554,60.1,67.611,17.428,17.618,'lead')
 r.slab('Rear yellow brick flank',-22.71,-5.218,56.306,67.625,2.571,15.758,'t1')
 n+=blocks(r,False,'Back of the service court',-22.719,-5.215,10.486,15.754,56.224,rng,'b')
 n+=blocks(r,False,'Back of the service court',-12.237,-5.215,6.0,10.486,56.224,rng,'b')
 r.slab('Old roof coping',-22.795,-5.172,56.109,67.62,15.751,15.853,'p3')
 r.slab('Back stair',-8.034,-6.758,56.163,56.224,6.82,10.393,'shoe')
 for i in range(14):
  x=-11.691+i*.346
  r.cyl('Handrail post',x,55.777,5.96,7.706+i*.091,.023,'rail')
 r.pipe('Handrail',(-11.829,55.777,7.676),(-7.154,55.777,8.91),.039,.039,'rail',14)
 # Close the strip at the northern edge of the registered deck.
 r.slab('North stone return',-46.027,-41.986,28.559,55.338,.18,G-.004,'p4')
 r.slab('Return strip',-48.186,-41.986,28.525,34.386,.141,G-.017,'bedding')
 return dict(**install(r),built=n)
def restore(s):
 # Move the entire short passage with its paired glazed doors. Do not
 # collapse the door aperture when narrowing the two front reveals.
 c=bpy.data.collections['06 Portland stone screen']
 old=len(c.objects)
 for ob in list(c.objects):bpy.data.objects.remove(ob,do_unlink=True)
 assert old>=18
 L,R,H=aperture()
 delta=(L+R)*.5+27.989
 q=bpy.data.collections['07 Gordon Street passage']
 for o in q.objects:
  assert not o.parent
  if o.type=='LIGHT':o.data.energy*=.287
  if o.type=='MESH' and o.name.startswith(('Plinth •','Return in stock','Rebate •','Base •')):
   o.data.materials[0]=bpy.data.materials['rfCoal']
  o.location.x+=delta
 return dict(screen_removed=old,passage_count=len(q.objects),passage_offset=round(delta,6))

def study(s):
 import parvis17
 p=data();c=collection(s.collection,COURT)
 c.color_tag='COLOR_05'
 c['Source']=p['project'];c['Location']=p['copyright']
 c['Licence']=p['licence'];c['Interpretation']=p['treatment']
 a=restore(s);m=materials();sun=afternoon(s)
 b=physics(c,m,p);e=face(c,m);f=backdrop(c,m)
 print('Wilkins Terrace',a,b,e,f,flush=True)
 return dict(old=a,physics=b,screen=e,crown=f,lower=cloister(c,m),light=sun,detail=parvis17.build(s,c,m))

def afternoon(s):
 # Lighting at the two elevations has to agree. A hazy warm patch from
 # over the quad catches the pale front and comes back through the JBR
 # glazing. Camera exposure can then be changed independently per plate.
 t=s.world.node_tree
 sky=next(n for n in t.nodes if n.type=='BACKGROUND')
 ramp=next(n for n in t.nodes if n.type=='VALTORGB')
 a=ramp.color_ramp
 assert len(a.elements)==4
 for pt,v in zip(a.elements,[(1.31,1.387,1.493),(1.082,1.29,1.528),(.591,.893,1.206),(.403,.667,.971)]):pt.color=(*v,1.)
 sky.inputs['Strength'].default_value=1.36
 # Soft bands of broken high cloud. Direction only, no sky dome holding
 # a flat horizon or luminous lamps visible in glossy surfaces.
 d=next(n for n in t.nodes if n.type=='TEX_COORD')
 def connect(a,p,b,q):t.links.new(a.outputs[p],b.inputs[q])
 n=t.nodes.new('ShaderNodeVectorMath');n.location=(-861,-216);n.operation='MULTIPLY'
 n.inputs[1].default_value=(5.136,4.61,9.1);connect(d,'Generated',n,0)
 cloud=t.nodes.new('ShaderNodeTexNoise');cloud.location=(-579,-227)
 cloud.inputs['Scale'].default_value=1.76;cloud.inputs['Detail'].default_value=6.31
 cloud.inputs['Roughness'].default_value=.592;cloud.inputs['Distortion'].default_value=.221
 connect(n,0,cloud,0)
 f=t.nodes.new('ShaderNodeMapRange');f.location=(-369,-241)
 for i,v in enumerate((.415,.664,.015,.755),1):f.inputs[i].default_value=v
 connect(cloud,'Fac',f,0)
 mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-154,69)
 mix.inputs[2].default_value=(1.226,1.308,1.399,1.)
 connect(f,0,mix,0);connect(ramp,0,mix,1);connect(mix,0,sky,0)
 sun=next(o for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN')
 sun.data.angle=.136;sun.data.energy=3.45;sun.data.color=(1.,.902,.787)
 direction=Vector((-.559,.384,-.783)).normalized()
 sun.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
 return dict(sun=list(direction),irradiance=3.45,world=1.36,angle=.136)

def cloister(c,m):
 # The independent cut of the hall omitted the basement behind the row
 # of columns. Continue the panelling below JBR so a view down the steps
 # does not look into the sky at the rear of the bay.
 r=Run(c,m,'09   /   Lower refectory backing and panelled screens')
 a=-3.474;start=23.252;length=23.682;pitch=length/8
 r.slab('Return below the lecture room',-11.779,-11.176,23.011,47.063,-3.586,.126,'p4')
 for side in (start-.149,start+length):
  r.slab('Dark corner',-12.297,-11.772,side,side+.103,a,-.063,'p3')
 for i in range(8):
  u=start+i*pitch;v=u+pitch;q=(u+v)*.5
  r.slab('Soffit',-12.426,-11.76,u,v,-.76,.03,'p2')
  r.slab('Head trim',-12.071,-11.938,u,v,-.859,-.71,'p1')
  for j in range(2):
   lo,hi=(u,q) if j==0 else (q,v)
   r.slab('Panelled screen',-11.919,-11.723,lo,hi,a,-.753,'steel')
   r.slab('Inset leaf',-11.936,-11.775,lo+.124,hi-.123,a+.182,-.844,'p3')
   r.slab('Dark return',-11.949,-11.935,lo+.173,hi-.173,a+.681,-.989,'shoe')
   r.slab('Ground glazing',-11.974,-11.953,lo+.19,hi-.19,a+.697,-1.01,'light3')
   r.slab('Bead',-11.993,-11.934,lo+.164,hi-.164,-1.353,-1.301,'p3')
   r.slab('Kick plate',-11.958,-11.942,lo+.122,hi-.12,a+.029,a+.319,'flash')
   y=q+.207*(2*j-1)
   r.cyl('Pull',-12.014,y,a+.972,a+1.467,.018,'rfInox',10)
  r.slab('Column',-12.08,-11.751,u-.058,u+.058,a,-.7,'p2')
 r.slab('Dark strip',-12.207,-11.738,start-.084,start+length,a-.049,a+.013,'lime')
 return install(r)
