"""Close the gap where two separately surveyed street envelopes meet.
The Nicholas Hare plate on page 6 shows the white-brick jamb, the dark
vertical joint and a return in vitreous brick. Shape in depth, roof,
floor positions behind the narrow strip and secondary flashings are
interpretations in the photo model. This file makes no change to navigation.
"""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
from random import Random
from collections import Counter
from masonry16 import Pieces
from finishes16 import solid
from letterpress16 import D,sha
import numpy as np
LAYER='Gordon Street   /   Brick return and expansion joint'
def add(scenes):
 c=bpy.data.collections.new(LAYER)
 for s in scenes:s.collection.children.link(c)
 c.color_tag='COLOR_04'
 c['Reference']='https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=6'
 c['Limit']='Street materials and meeting of jambs from photo. Width, depth, fixings and upper termination inferred.'
 brick=[]
 for title in ('South slips','Vitrified brick'):
  a=[o.data.materials[0]for o in scenes[0].objects if o.type=='MESH' and o.name.startswith(title+' • ') and o.material_slots]
  a=sorted(set(a),key=lambda m:m.name);brick.append(a)
 assert min(map(len,brick))>=5
 g=Pieces(c);rng=Random(18768)
 bed=solid('Gordon joint   /   Stone dust','B7A99B',.847)
 soot=solid('Gordon joint   /   Weathered joint','433637',.866)
 graphite=solid('Gordon joint   /   Black aluminium','242126',.42,.711)
 trim=solid('Gordon joint   /   Zinc','6A7277',.36,.676)
 bend=solid('Gordon joint   /   Lead','443732',.443,.516)
 black=solid('Gordon joint   /   Recess','211E1D',.736)
 bronze=solid('Gordon joint   /   Manganese','4B3A2E',.48,.611)
 def make(a,b,Y,z,Z,k,step=.0758):
  t=z;i=0;n=0;tag=('Pale','Vitrified')[k]
  g.slab('Return   /   '+tag+' bed',a,b,Y-.184,Y-.0171,z-.002,Z+.002,soot if k else bed)
  while t<Z-.013:
   end=min(t+step-.008,Z)
   x=a-(i%2)*.1117
   while x<b-.021:
    p=max(a,x)+.004;q=min(x+.2234,b)-.004
    if q>p+.016:
     g.slab('Return   /   '+tag+' units',p,q,Y-.019,Y+rng.uniform(-.0016,.0009),t,end,rng.choice(brick[k]));n+=1
    x+=.2234
   t+=step;i+=1
  return n
 # The studio volume ends to the north of the left jamb of the Student
 # Centre. Neither study supplied a street-facing surface in this cut.
 white=make(20.986,21.568,88.174,.054,19.59,0)
 brown=make(17.536,20.832,88.549,.062,19.24,1)
 g.slab('Return   /   Recess',20.771,21.056,87.983,88.121,.016,19.642,black)
 g.slab('Return   /   Brick arris',20.805,20.828,88.092,88.527,.03,19.213,soot)
 g.slab('Return   /   Side of party wall',17.495,17.57,87.879,88.71,.06,19.622,soot)
 g.slab('Return   /   Sockle',17.572,20.817,88.41,88.558,.004,.209,graphite)
 for x in [20.825,20.974]:
  g.slab('Return   /   Bronze trim',x-.009,x+.009,88.152,88.516,.056,19.638,bronze)
 # Stepped cover flashings and separately fixed drain clips.
 g.slab('Return   /   Lead box',20.849,20.948,88.129,88.299,.026,19.498,bend)
 for i in range(9):
  h=1.047+i*2.16
  g.slab('Return   /   Box cleat',20.837,20.961,88.274,88.322,h-.012,h+.012,graphite)
  for x in [20.845,20.954]:g.slab('Return   /   Clip head',x-.005,x+.005,88.319,88.326,h-.004,h+.004,trim)
 for z in [5.908,9.424,12.94,16.456,19.18]:
  g.slab('Return   /   Band',17.527,20.832,88.546,88.582,z-.03,z+.028,bend)
  g.slab('Return   /   Fold',17.525,20.833,88.559,88.606,z+.023,z+.038,graphite)
 g.slab('Return   /   Cap on west bay',17.51,20.854,88.298,88.609,19.234,19.305,graphite)
 g.slab('Return   /   Lead cover',20.796,21.57,87.963,88.352,19.59,19.674,trim)
 # The last fin stops at x=17.18. Close its return all the way to the
 # recessed bed. The edge-on gap was only visible from the orange tables.
 g.slab('Return   /   Vitreous quoin',17.481,17.591,88.368,91.275,.064,6.326,soot)
 g.slab('Return   /   Pocket',17.092,17.559,88.324,91.407,5.912,19.189,soot)
 g.slab('Return   /   Bronze corner',17.111,17.574,91.355,91.539,6.054,12.686,bronze)
 g.slab('Return   /   Fold to side',17.543,17.582,88.411,91.482,6.071,12.677,bronze)
 g.slab('Return   /   Head',17.119,17.579,91.309,91.553,12.625,19.261,soot)
 for z in [6.162,6.996,9.452,10.029,12.478]:
  g.slab('Return   /   Bronze lintel',17.104,17.59,91.504,91.584,z-.031,z+.027,graphite)
  g.slab('Return   /   Fin trim',17.581,17.61,88.501,91.584,z-.031,z+.027,trim)
 for x in (17.197,17.533):
  g.slab('Return   /   Mullion closure',x-.03,x+.03,91.525,91.761,6.098,12.733,graphite)
  g.slab('Return   /   Edge light',x-.029,x+.029,91.759,91.769,6.098,12.733,trim)
 for i in range(77):
  h=.067+.0758*i
  y=88.567-(i%2)*.1117
  while y<91.279:
   a=max(88.55,y)+.004;b=min(91.28,y+.2234)-.004
   if b>a+.011:
    g.slab('Return   /   Glazed corner',17.59,17.606+rng.uniform(-.001,.001),a,b,h,h+.067,rng.choice(brick[1]))
    brown+=1
   y+=.2234
 # Fill the shaded canopy with the warm reflected light of the vestibule.
 from refit16 import light
 for j,x in enumerate([9.43,11.673]):
  o=light(scenes[0],'Vestibule spill '+str(j),(x,90.703,2.956),(x,92.391,1.124),91.,1.178,.389,(1.,.794,.543))
  o.visible_glossy=False
  for sc in scenes[1:]:sc.collection.objects.link(o)
 for j,x in enumerate([9.072,10.462,11.793]):
  o=light(scenes[0],'Canopy downlight '+str(j),(x,92.777,3.664),(x,93.184,.883),57.,.139,.129,(1.,.831,.68))
  o.visible_glossy=False
  for sc in scenes[1:]:sc.collection.objects.link(o)
 n=g.draw()
 print('Junction',n,white,brown,flush=True)
 return dict(pale=white,vitreous=brown,pieces=n,script=sha(Path(__file__)),layers=len(c.objects))
def check(s,record):
 c=bpy.data.collections[LAYER];assert c.name in s.collection.children
 assert record['script']==sha(Path(__file__)) and len(c.objects)==record['layers']
 bpy.context.window.scene=s;s.view_layers[0].update()
 g=bpy.context.evaluated_depsgraph_get()
 samples=[]
 for z in (.343,1.375,2.173,4.886,6.79,9.333,13.648,16.643,19.105):
  for x in (17.61,17.88,18.73,19.23,20.19,20.628,20.906,21.241,21.548):
   hit,p,n,idx,o,m=s.ray_cast(g,Vector((x,94,z)),Vector((0,-1,0)),distance=9.)
   assert hit and 87.9<p.y<92.31,(x,z,hit,p)
   samples.append([round(p.y,3),o.name in c.objects])
 assert sum(x[1]for x in samples)>=68
 return dict(hits=len(samples),added=sum(x[1]for x in samples),depth=[min(x[0]for x in samples),max(x[0]for x in samples)])

