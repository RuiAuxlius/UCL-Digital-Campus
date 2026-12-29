"""Thin glass, box-sash furniture and interior screens for courtyard ranges.
The archived wings module still lays out the masonry and the timber profiles.
Their role and the native random stream are retained for the 010 interfaces.
"""
from math import *
from random import Random
import geo,wings
from geo import box,cyl,mesh,beam
from campus_api import CAMERAS,camera
from masonry import Surface
import campus_api as api
PALETTE=dict(georgianPane='536773',sashCream='DDD8CA',putty='C4BFAF',leadClip='5A534B',revealAsh='AA977A',
  sashCord='907E61',rCanvas='BEBDB5',rMuslin='D9D8D3',rFlax='9A917D',rShadow='6B6F72',rSilver='65584B',
  farCool='303237',farOchre='3B362C',farLibrary='232424',farWarm='785D41',mullionCopper='47706A',railGloss='242625',
  farInterior='352F2A',latchPin='82714D',sashEdge='B2ADA4',rubber='363736')
REG=[]
def pane(g,z,w,h,n,part,r,lift,large):
 # A visible difference in setback between the two sliding leaves makes the
 # meeting rail read in raking sunlight. Individual lights are puttied in.
 nr=int(n);unit=h/nr
 for j in range(nr):
  upper=j>=part;D=-.15 if upper else -.164
  bot=z+j*unit;top=bot+unit
  if not upper:bot+=lift;top+=lift
  for i in range(3):
   a=(i/3-.5)*w+( .046 if i==0 else .007)
   b=((i+1)/3-.5)*w-(.046 if i==2 else .007)
   c=bot+(.043 if j==0 else .004);d=top-(.043 if j==nr-1 else .004)
   shift=r.uniform(-.0027,.0027);tilt=r.uniform(-.0048,.0048)
   if not upper and lift>0:d=min(z+part*unit+.014,d)
   if d-c<.015:continue
   vs=[g.p(u,D+v,k)for u,v,k in [(a,shift,c),(b,-shift,c),(b,-shift+tilt,d),(a,shift+tilt,d)]]
   geo.mesh('Crown glass',vs,[(0,1,2,3)],'georgianPane')
   if large:
    for y,sign in ((a,1),(b,-1)):
     g.b(y+sign*.0025,D+.005,(c+d)*.5,.009,.013,d-c,'putty','Bedding putty')
    for y,sign in ((c,1),(d,-1)):
     g.b((a+b)*.5,D+.005,y+sign*.0035,b-a,.014,.008,'putty','Bedding putty')

def textiles(g,z,w,h,r,life,cabin):
 p=r.random()
 m=r.choices(('rCanvas','rMuslin','rFlax','rShadow'),(4.,3.,2.,1.))[0]
 if cabin:
  m='rCanvas' if p<.4 else 'rFlax'
 if p<.245 and h>1.8:
  # Real curved fabric edges with vertically varying pleats, pulled away
  # from a central field of view. Local Y remains behind the crown glass.
  for s in (-1,1):
   k=r.uniform(.112,.289)
   D=-.215 if cabin else -.254
   v=[];faces=[]
   for j in range(10):
    t=j/9.;x=k*(.843+.13*cos(t*tau+.68))
    for i in range(25):
     f=i/24;u=s*(w*.495-w*x*f);z0=z+.043+t*(h-.077)+.018*sin(f*18.+j*.47+t)
     v.append(g.p(u,D+.015*cos(f*27.8+.29*sin(t*3.2)),z0))
     if i and j:
      a=j*25+i;faces.append((a-26,a-25,a,a-1)if s<0 else(a-1,a,a-25,a-26))
   geo.mesh('Cotton side',v,faces,m,True)
 elif p<.5 and h>1.6:
  # Thin individual louvers with supporting tapes.
  D=-.212 if cabin else -.246
  fac=r.choice([.334,.592,.69,.935,.949])
  L=round(h*fac/.042)
  tilt=r.uniform(.327,1.15)
  for j in range(L):
   t=z+h-.065-.042*j
   box('Venetian slat',g.p(0,D,t),(w-.079,.049,.00245),m,(tilt,0,g.a))
  for x in (-w*.31,w*.31):
   g.b(x,D+.012,z+h-L*.021-.042,.007,.006,L*.042,'sashCord','Blind tape')
  g.b(0,D,z+h-L*.042-.051,w-.061,.039,.024,'rSilver','Blind weight')
 elif p<.809:
  hh=h*r.choice((.132,.319,.43,.721,.891))
  D=-.218 if cabin else -.248
  # Hint of camber in a rolled textile.
  vs=[]
  for j in range(5):
   for i in range(8):
    f=i/7-.5;v=j/4
    vs.append(g.p(f*(w-.047),D+.006*cos(f*6.12)*sin(v*pi),z+h-.024-hh*v-.009*(1-4*f*f)*v))
  geo.mesh('Interior blind',vs,[(i+8,i+9,i+1,i)for i in range(32)if i%8<7],m,True)
  g.rod((-w*.476,D,z+h-hh-.031),(w*.476,D,z+h-hh-.031),.013,'rSilver',7)
 if not cabin:
  # Depth is limited by the backing of the exterior-only rooms. Bright lamp
  # panels behind those screens switch with time of day.
  x=r.uniform(-.252,.252)*w
  if r.random()<.459:
   g.b(x,-.293,z+h*.693,w*.42,.017,.056,'farWarm' if life else 'rShadow','Pelmet')
  for s in (-1,1):
   g.b(s*(w*.5-.032),-.239,z+h*.5,.064,.162,h+.03,'sashEdge','Lining')

def extra(g,base,w,h,n,appearance,economy):
 r=Random(round(1385*base+1654*g.x+963*g.y))
 chamber=economy
 choice=r.random()
 living=choice<.396 or appearance=='glow'
 backing=('farWarm' if appearance=='glow' else 'farInterior' if living else r.choice(('farCool','farLibrary','farOchre')))
 # Prefer the actual scene interior wherever an extension opened a void.
 p=g.p(0,-.199,base+h/2)
 if any(fn(geo.GROUP,'Glass',appearance,p,(w,.035,h))for fn in api.OMIT):return
 g.b(0,-.238 if chamber else -.322,base+h/2,w+.005,.015,h+.029,backing,'Back reveal')
 lift=0.
 nr=n if n is not None else 2 if h<1.8 else 4 if h<2.83 else 5
 part=(nr+1)//2
 # Pane layout is complete even if a secondary elevation has limited detailing.
 pane(g,base,w,h,nr,part,r,lift,not economy)
 textiles(g,base,w,h,r,living,chamber)
 if not economy:
  for s in (-1,1):
   # Parting bead, lower rail, hardware and two pull latches.
   g.b(s*(w*.5-.061),-.097,base+h*.5,.018,.035,h-.1,'sashCream','Parting bead',.002)
   g.b(s*(w*.5-.046),-.057,base+h*.5,.018,.012,h-.027,'putty','Sash stile',.002)
   g.b(s*w*.274,-.101,base+.089,.081,.019,.046,'latchPin','Sash lift',.002)
   g.rod((s*w*.274-.038,-.07,base+.098),(s*w*.274+.038,-.07,base+.098),.005,'latchPin',6)
  g.b(0,-.125,base+.062,w-.097,.053,.062,'sashCream','Bottom rail',.003)
  top=base+h*(part/nr)
  g.b(0,-.119,top+.039,.089,.026,.023,'latchPin','Fitch fastener',.002)
  g.rod((-.041,-.096,top+.049),(.041,-.096,top+.079),.006,'latchPin',8)
 REG.append((g.x,g.y,base,h,backing))
def prepare():
 original=wings.sash
 def sash(f,u,base,w,h,style='plain',t=0,lit=None,economy=False,rows=None):
  g=f.offset(u,t);state=[];old=wings.box
  def fitted(name,c,d,m,*args,**kwargs):
   if name=='Glass':state.append(m)
   if name in ('Glass','Back reveal','Interior blind','Blind weight'):return
   if name in ('Box sash','Glazing bar','Meeting rail'):
    m='sashCream'
    if not economy:kwargs['bevel']=.002
   return old(name,c,d,m,*args,**kwargs)
  wings.box=fitted
  try:original(f,u,base,w,h,style,t,lit,economy,rows)
  finally:wings.box=old
  extra(g,base,w,h,rows,state[0]if state else 'glass',economy)
 wings.sash=sash
def build():
 for num,name,p,t,l,sh in [
 (780,'Window light',(22.987,-1.081,1.574),(19.054,6.344,2.493),65,.087),
 (781,'The high sash',(28.508,-2.961,7.227),(24.873,6.54,7.231),61,.094),
 (782,'Courtyard façade',(24.468,-15.536,2.572),(24.459,6.477,2.574),39,.174),
 (783,'Between the limes',(-42.446,-27.516,1.657),(-51.67,-19.413,2.597),49,.121),
 (784,'North range from the café',(-14.322,-17.321,1.723),(-41.895,-17.779,2.021),55,.093),
 (785,'Court • column and plane',(10.171,-13.427,1.574),(27.087,3.663,2.147),46,.095)]:
  camera(num,name,p,t,l);CAMERAS[num]['shift']=sh
def finalise(s,report):report['sash_units']=len(REG)
def apply_materials():
 import bpy
 f=Surface(bpy.data.materials['georgianPane'])
 n=f.noise(f.p,3.771,1.376,-1208,125,'Drawn glass')
 w=f.noise(f.vector(f.p,(2.16,2.47,15.421),-2268,-641),1.777,2.6,-1214,-534,'Light striae')
 norm=f.bump(n,.179,.00543,41,-94,'Crown variation')
 norm=f.bump(w,.124,.000718,455,-66,'Striae',norm)
 f.set(Metallic=1.,Roughness=.036,Base_Color=(.941,.96,1.,1),Normal=norm)
 t=f.n('BsdfTransparent',1948,837);t.inputs[0].default_value=(.857,.916,.932,1)
 fr=f.n('Fresnel',769,1072,'Reflectance, air to glass')
 fr.inputs[0].default_value=1.517
 f.connect(fr.inputs['Normal'],norm)
 inv=f.calc('SUBTRACT',1.,fr.outputs[0],1044,1235)
 double=f.calc('MULTIPLY',inv,fr.outputs[0],1266,1012)
 eff=f.calc('ADD',fr.outputs[0],double,1502,984,'Two faces',True)
 mix=f.n('MixShader',2200,628,'Thin-sheet approximation')
 f.connect(mix.inputs[0],eff);f.connect(mix.inputs[1],t.outputs[0]);f.connect(mix.inputs[2],f.bsdf.outputs[0])
 f.out.location=(2441,663);f.connect(f.out.inputs[0],mix.outputs[0])
 for name in ['rCanvas','rMuslin','rFlax','rShadow','sashCream','putty','farCool','farLibrary','farOchre','farWarm','farInterior','latchPin','sashEdge']:
  m=bpy.data.materials.get(name)
  if not m:continue
  g=Surface(m);metal=name=='latchPin'
  if name.startswith('far'):
   n=g.noise(g.p,2.435,1.67,-913,130,'Ambience')
   hot=name=='farWarm';moderate=name=='farInterior'
   a=g.mix(.418,g.c,n,-872,801,'Interior paint','MULTIPLY')
   i=g.knob('Evening room',.02,-611,-181)
   g.set(Base_Color=a,Emission_Color=((1.,.71,.434,1)if hot else(1.,.746,.471,1)if moderate else(.61,.748,1.,1)),Emission_Strength=i,Roughness=.788)
  else:
   n=g.noise(g.p,119.37,2.04,-813,682,'Fibre')
   a=g.mix(.37,g.c,n,-242,651,'Paint','MULTIPLY')
   g.set(Base_Color=a,Roughness=.373 if name=='sashCream'else .61,Normal=g.bump(n,.287,.00131,322,14),Metallic=.68 if metal else 0.)
   if name in ('rCanvas','rMuslin','rFlax'):
    nt=m.node_tree;tr=g.n('BsdfTranslucent',1581,-241,'Soft transmission')
    g.connect(tr.inputs[0],a)
    mix=g.n('MixShader',2184,441,'Fabric')
    g.inputs(mix,.104,g.bsdf.outputs[0],tr.outputs[0]);g.out.location=(2435,452);g.connect(g.out.inputs[0],mix.outputs[0])

