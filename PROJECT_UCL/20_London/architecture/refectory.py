"""Wilkins basement, cloisters, the garden and terrace.
Requires 'gallery' earlier in a London build. The streetward connection is in
'westend'. Dimensions, control points and chosen level offsets in research/food.md.
"""
from dining_terrace import *
import dining_land,dining_hall,dining_servery,dining_terrace
EXCLUDE={845163822,845163819,845163820}
OLD='10 Central Campus / Wilkins Terrace'
NC='03 Wilkins / North Cloister'
def omit(group,name,mat,center,size):
 if group==OLD:return True
 if group==NC and abs(center[0]-PORT)<1.096 and 22.469<center[1]<23.764 and .704<center[2]<3.492 and size[0]<2.364:return True
 return False
def prepare():
 for key in ('01 Site / Datum','10 Central Campus / Public realm'):
  # The Grade I shell occupies the upper storeys. These cutters also remove
  # the old mortar and aggregate layers which otherwise pass through a window.
  for rect in [(-23.55,23.02,16.343,55.103),(15.99,23.947,47.505,29.193),
               (16.31,48.196,20.841,55.081),(-7.974,54.902,10.176,67.082)]:
   x,y,X,Y=rect
   cap.excavate(key,(x,y,-4.066,X,Y,.151))
 cap.excavate('06 Main Library / Donaldson range',(-11.68,27.263,-.383,11.68,54.998,.907))
 cap.excavate(NC,(PORT-1.011,22.372,.69,PORT+1.011,23.712,4.128))
 cap.excavate('10 Central Campus / Bloomsbury Theatre',(-30.3,55.264,.646,-22.126,66.471,5.233))
 # Replace just the central fanlight with the accessible opening. Every other
 # arch and all books, doors and legacy camera IDs remain unchanged.
 import gallery_ground as cl
 base=cl.lightwell
 def through(q,i):
  if i==5 and q.x<0:
   assert abs(q.x-PORT)<.002
   f=q.at(0,.187)
   frame(f,0,0,1.228,2.137,.218,2.512,.106,D,.004,'Terrace architrave',False)
   for s in(-1,1):
    p=f.at(.964*s,.026,-1.501*s)
    frame(p,-s*.468,0,1.193,.944,.081,2.372,.087,D,.004,'Door')
    screen(p,-s*.468,0,1.331,.819,1.942,2,2,D,'clearPane',.026)
    p.b('Base panel',-s*.468,0,.203,.817,.101,.364,D,.004)
    p.b('Kick',-s*.468,.061,.121,.817,.028,.18,'rfBrass',.002)
    for v in(-1,1):p.rod('Hand pull',(-s*.816,v*.091,.933),(-s*.816,v*.091,1.321),.017,J,9)
    f.b('Pier',s*1.612,-.249,2.126,.332,.348,4.233,'glCove')
   f.b('Transom',0,-.103,2.484,2.272,.277,.133,D,.007)
   f.b('Sill',0,.046,.037,2.128,.816,.074,'rfSand1')
   f.b('Cove',0,.127,2.932,2.309,.218,.857,'glBone')
   f.b('Slate plaque',0,-.122,2.84,1.862,.086,.257,'glBlue')
   f.txt('Wilkins Terrace',0,-.176,2.823,.134,W)
   f.light('Wilkins | door',0,-.991,2.641,41.,2.164,1.898)
  else:return base(q,i)
 cl.lightwell=through
def connections():
 g.group(PLAZA+'08 Transitions')
 # Guard the exterior edge of the upper garden. Leave space at the bridge.
 for a,b in((16.37,29.667),(33.042,45.127)):
  guard(O,29.227,a,b,G,1.069,.107)
  O.slab('Low wall',a,b,29.131,29.373,G-.237,G+.074,'rfLimestone')
 O.slab('Pedestrian way',-19.06,-12.056,23.004,23.198,-.172,G+.027,'stock')
 O.slab('Coping',-19.106,-12.046,23.026,23.211,G+.014,G+.103,'rfLimestone')
 O.slab('Garden edge',16.298,20.663,48.206,48.553,G-.209,A-.077,'rfLimestone')
 O.slab('Landing',20.568,20.841,48.247,50.479,A-.167,A,'rfLimestone')
 O.slab('Underside of bay',-23.566,-12.238,23.061,24.631,-.718,-.159,'stock')
 # Three courses below the JBR terrace doors instead of a slab through the dining arcade.
 O.slab('Basement head',-12.052,-11.792,27.737,49.444,.181,.633,'rfAlba')
 O.slab('Basement head',11.768,12.04,26.986,49.471,.181,.611,'rfAlba')
 O.slab('Foundation',-12.104,-11.64,23.051,27.853,Z,.612,'stock')
 O.slab('Foundation',11.648,12.04,23.834,27.841,Z,.594,'stock')
 O.slab('North store wall',-12.034,-11.757,49.412,55.182,Z,.541,'stock')
 O.slab('South store wall',11.778,12.029,49.529,55.131,Z,.663,'stock')
 for x,y,a,txt in [(-23.927,27.776,.0,'Refectory'),(-24.311,47.407,pi,'Refectory'),(19.647,48.284,pi,'Refectory')]:
  f=O.at(x,y,a,A if x>0 else U)
  f.b('Sign support',0,0,.531,.074,.074,1.062,I)
  f.b('Wayfinding',0,0,1.224,1.04,.063,.347,I,.006)
  f.txt(txt,0,-.036,1.232,.115,W)
def views():
 spot(1611,'Wilkins Terrace · towards Gordon Street',(-28.379,24.566,2.414),(-27.891,55.147,3.136),23,.03,0,shift=.097)
 spot(1612,'Wilkins Terrace · lower court',(-16.566,25.943,1.431),(-17.969,42.114,2.343),21,.127,Z,shift=.096)
 spot(1613,'Wilkins Terrace · from the reading rooms',(-14.742,49.78,3.271),(-32.593,39.201,1.426),24,.076,0)
 spot(1614,'Wilkins Terrace · stair',(-22.286,30.212,2.097),(-20.344,38.112,-1.744),21,.139,0)
 spot(1615,'Wilkins Terrace · the two levels',(-19.343,40.763,9.621),(-19.116,29.907,.318),19,.075,0)
 spot(1616,'Wilkins Terrace · open double doors',(-27.892,62.862,2.337),(-28.34,42.212,2.184),26,.14,0)
 spot(1617,'Japanese Garden · the concealed stair',(17.531,51.347,.923),(16.247,54.343,-1.728),18,.17,0)
 spot(1618,'South Cloister · garden bridge from below',(19.079,25.961,1.616),(33.566,26.253,1.831),22,.22)
 spot(1619,'North Cloisters · towards the terrace',(-31.416,17.699,2.163),(-31.368,24.344,2.614),28,.15,0)
 spot(1620,'Wilkins Terrace · stair and dome',(-37.323,54.412,3.24),(-16.82,28.482,8.667),24,.11,0,shift=.15)
 spot(1621,'Wilkins Terrace · planted edge',(-34.806,25.567,2.462),(-37.189,40.894,2.914),26,.057,0,shift=.09)
 spot(1622,'Wilkins Terrace · planting palette',(-35.443,33.613,1.941),(-37.342,34.623,1.677),58,.067,0,focus=2.17,stop=3.1)
def routes():
 # All local heights are foot levels. The converter adds 1.62 m of eye height.
 n='Wilkins Terrace · ';k='Wilkins Refectory · '
 west=[(PORT,18.607,G),(PORT,21.876,G),(PORT,22.632,G+.043),(PORT,23.47,U),
       (-31.314,24.428,U),(-30.716,25.462,U),(-29.773,26.009,U),(-28.946,26.158,U)]
 lower=[(AX,37.429,HALF),(-21.104,37.438,HALF),(-20.967,37.45,HALF),(-18.396,37.451,Z),
        (-17.621,37.469,Z),(-15.93,37.492,Z),(-14.351,37.584,Z),(-13.933,37.898,Z),(-13.653,38.561,Z),(-13.655,40.106,Z),
        (-13.436,40.577,Z),(-13.027,40.837,Z),(-12.493,40.948,Z),(-11.464,40.957,Z),(-9.519,40.959,Z)]
 approach=west+[(-26.651,26.646,U),(-23.654,27.219,U),(-22.722,27.537,U),(-22.293,28.211,U),(AX,29.011,U),
        (AX,35.601,HALF),(AX,36.731,HALF),(-22.171,37.161,HALF)]+lower
 O.walk(n+'North Cloisters to lunch',approach)
 west2=[(-22.2,64.757,U),(-26.254,64.757,U),(-27.136,64.633,U),(-27.757,64.155,U),(-27.927,63.491,U),(-27.987,60.768,U),(-27.987,57.461,U),(-27.914,52.752,U)]
 b=[(-25.937,50.607,U),(-23.537,50.177,U),(-22.706,49.921,U),(-22.325,49.266,U),(AX,48.234,U),(AX,46.982,U),(AX,39.271,HALF),(AX,38.031,HALF),(-22.204,37.581,HALF)]
 O.walk(n+'Gordon passage to the lower court',west2+b+lower)
 O.walk(n+'Gordon passage to North Cloisters',west2+[(-28.322,47.421,U),(-28.508,33.687,U),(-28.545,28.023,U),(-28.593,27.085,U)]+west[::-1])
 O.walk(n+'Bentham Room to the covered walk',[(-17.981,49.376875,U),(-19.683,49.36,U),(-21.041,49.272,U),(-21.9,48.911,U)]+b[4:]+lower)
 P.walk(k+'From the cloister to the serving island',[(-9.519,40.959,0),(-7.065,40.946,0),(-1.751,40.931,0),(-.753,40.967,0),(-.207,41.212,0),(-.04,41.741,0),(-.014,46.486,0),(-.007,48.372,0),(-.549,49.349,0),(-1.012,49.88,0),(-1.174,50.642,0),(-1.212,53.169,0),(-1.42,54.199,0),(-1.488,55.744,0),(-1.372,57.718,0),(-1.415,60.172,0),(-1.721,61.325,0)])
 P.walk(k+'Along the two aisles',[(-8.984,47.191,0),(-8.994,42.231,0),(-8.924,41.342,0),(-8.576,40.987,0),(-6.517,40.948,0),(-1.714,40.937,0),(1.561,40.941,0),(6.379,40.945,0),(8.374,40.953,0),(8.776,40.684,0),(8.968,39.951,0),(8.974,30.06,0)])
 P.walk(k+'From the entrance to the central tables',[(0,24.347,0),(0,29.681,0),(0,39.233,0),(-.084,40.41,0),(-.377,40.704,0),(-1.427,40.932,0),(-6.634,40.949,0),(-9.519,40.959,0)])
 a=A-(A-Z)*8/29;b=A-(A-Z)*23/29
 cross=[(20.795,49.48,A),(20.614,49.451,A),(18.317,49.429,a),(17.881,49.507,a),(17.523,49.708,a),(17.364,50.237,a),(17.372,50.331,a),(17.391,53.871,b),
 (17.324,54.232,b),(17.074,54.468,b),(16.371,54.476,b),(14.532,54.444,Z),(13.97,54.402,Z),(13.571,54.013,Z),(13.389,53.333,Z),
 (13.382,46.19,Z),(13.427,42.817,Z),(13.366,41.798,Z),(13.012,41.238,Z),(12.517,41.004,Z),(11.437,40.959,Z),(9.519,40.959,Z)]
 O.walk(k+'Japanese Garden to the dining hall',cross+[(0,40.94,Z),(-9.519,40.959,Z)])
 P.walk(k+'South lightwell beneath the garden bridge',[(9.519,40.959,0),(12.692,40.934,0),(13.079,40.668,0),(13.456,40.003,0),(13.438,27.679,0),(13.684,26.729,0),(14.407,26.393,0),(15.453,26.297,0),(23.886,26.339,0),(35.931,26.371,0),(43.889,26.403,0)])
def build():
 library();dining_hall.build();dining_servery.build();dining_land.build();dining_terrace.build()
 connections();views();routes()
def apply_materials():
 import bpy,finishes
 for k,hx in PALETTE.items():
  mat=bpy.data.materials.get(k)
  if not mat or not mat.node_tree:continue
  tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
  if not bs:continue
  c=finishes.rgb(hx)
  if k in(E,'rfHearth'):
   bs.inputs['Emission Color'].default_value=c
   bs.inputs['Emission Strength'].default_value=4.007 if k==E else 4.61
   continue
  def node(t,name,x,y):
   v=tree.nodes.new('ShaderNode'+t);v.label=name;v.name='Wilkins '+name;v.location=(x,y)
   return v
  link=tree.links.new
  leather=k in(V,'rfPlum');sheet=k in(W,K)
  grain=k.startswith('rfOak')or k in(D,B,'rfAsh')
  lime=k.startswith('rfSand')or k in('rfLimestone','rfAlba','rfLime')
  metal=k in(J,'rfBrass')
  bs.inputs['Roughness'].default_value=.229 if metal else .336 if leather else .426 if grain else .266 if sheet else .681
  if metal:bs.inputs['Metallic'].default_value=.897
  if metal or leather or grain or sheet:
   bs.inputs['Coat Weight'].default_value=.204 if leather else .287
   bs.inputs['Coat Roughness'].default_value=.203 if metal else .286
  if not(metal or grain or lime or leather or k in('rfStock','rfAlabaster','rfBread','rfKitchen')):continue
  tex=node('NewGeometry','Material position',-1587,217)
  scale=node('VectorMath','Board direction',-1390,213);scale.operation='MULTIPLY'
  scale.inputs[1].default_value=(3.788,.322,5.03)if grain else (.873,1.212,4.688)if metal else (1,1,1)
  link(tex.outputs['Position'],scale.inputs[0])
  v=node('TexNoise','Pores and fibres',-1146,225)
  v.inputs['Scale'].default_value=301 if leather else 88 if metal else 15.6 if grain else 27.
  v.inputs['Detail'].default_value=3.75;v.inputs['Roughness'].default_value=.623
  if grain:v.inputs['Distortion'].default_value=.45
  link(scale.outputs[0],v.inputs[0])
  a=node('ValToRGB','Patina',-863,219)
  for u,p,gain in zip(a.color_ramp.elements,(.327,.728),(.664,1.18) if grain else (.782,1.191) if lime else (.794,1.117)):
   u.position=p;u.color=tuple(t*gain for t in c[:3])+(1.,)
  link(v.outputs[0],a.inputs[0]);link(a.outputs[0],bs.inputs['Base Color'])
  b=node('Bump','Surface grain',-571,7)
  b.inputs['Distance'].default_value=.00082 if leather else .00036 if grain else .00174 if lime else .000119
  b.inputs['Strength'].default_value=.216 if leather else .326 if lime else .107
  link(v.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])

