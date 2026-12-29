"""Raking light and joints of the Student Centre. Same geometry in all views.
The two secondary windows, pavement and lamps are inferred from the architect's
loose spreads. No photograph, compositing matte or image-space relighting.
"""
import math
from collections import Counter
import bpy,numpy as np
from forumjoinery16 import Run,TITLE,STONE
from finishes16 import tint,bs,solid,surface,color,flat,bind
from refit16 import light,groups,world,write
def adjust(s):
 from mathutils import Vector
 glass=next(o.material_slots[0].material for o in s.objects if o.name=='M / Double glazed return')
 def mat(label):return bpy.data.materials[label]
 c=bpy.data.collections[TITLE]
 q=Run(c,{},'08   /   Side gallery and margins')
 used=Counter()
 def mottled(label,hex,metal=.0,contrast=.21):
  m=solid(label,hex,.51,metal)
  surface(m,(1.,1.,1.),color(hex),2.76,115.,(.72,.71,.733),(1.224,1.244,1.286),(.52,.329),.00018,contrast)
  return m
 # The original running-bond cross joint continues into the margin.
 # Reinstate the horizontal bed. Its top is only 0.3 mm proud at the
 # lowest adjacent slab. Each end goes into the stone, under the arris.
 lime=mottled('Limestone grout','B6ADA4')
 stone=mottled('Fine buff mortar','ADA396')
 grey=mottled('Re-cut flint','A59C92')
 warm=mottled('Dressed joint','9F988E')
 ql=[lime,stone,grey,warm]
 for i in range(1,31):
  y=74.1+.452*i
  q.slab('Honed bed joints',26.354,46.588,y-.00214,y+.00214,.04542,.04753,ql[(i*i+i//2)%4])
 # Fill in the light return of the guard. The black blades on the opposite
 # side are directly lit at a grazing angle and read brighter than this one.
 w=mottled('Oxidised edge','8C817A',.21)
 p=solid('Satin rail','797168',.359,.34)
 for y in np.linspace(65.12,74.113,round((74.134-65.099)/.101)):
  q.slab('Right edge of dark blade',42.9155,43.017,y-.0083,y-.0072,3.239,4.117,w)
  q.slab('Satin highlight',42.914,42.919,y-.0072,y+.0074,3.224,4.129,p)
 # Window ends and ladder-like intermediate beads. Metal, plate and rubber
 # are independent. The reveal above the reading alcove looks out across
 # the neighbouring services court. External guard and dark spandrels
 # help keep the openings legible when seen from a distance.
 rubber=solid('Glass channel','363633',.653)
 end=solid('Pale oxidised mullion','7A7367',.464,.37)
 backing=mottled('Board lining','9D9688')
 for x in (41.155,42.829,44.081,45.021,46.377):
  for t in (-.029,.029):
   q.slab(('Gasket',.00087),x+t-.004,x+t+.004,65.133,65.152,.141,2.792,rubber)
  q.slab('Covering strip',x-.041,x-.014,65.17,65.18,.147,2.791,end)
  for z in (.18,.322,1.428,2.196,2.508):
   q.pipe('Stud',(x-.029,65.177,z),(x-.029,65.182,z),.0048,.004,w,12)
 for z in (1.11,2.198):
  q.slab(('Fenestration guard',.0025),41.15,46.411,64.914,64.969,z,z+.047,p)
  q.slab('Gasket underside',41.154,46.408,64.963,64.972,z+.005,z+.019,rubber)
 for x in (41.145,42.908,44.593,46.418):
  q.slab('Service bay return',x-.062,x+.062,64.632,64.966,.051,2.765,backing)
 q.slab('Inner lining to window',41.172,46.375,64.694,65.129,.126,.154,stone)
 q.slab('Under window guard',41.18,46.361,64.924,64.977,.158,.609,backing)
 # The tilting clerestory gets a narrow kerf, two handles and stays.
 for x in (41.24,42.956,44.183,45.136):
  for z in (2.28,2.686):
   q.slab('Awning opening',x,x+.798,65.133,65.148,z,z+.015,end)
  for u in (x,x+.781):
   q.slab('Opening upright',u,u+.017,65.133,65.148,2.293,2.694,end)
   q.pipe('Restrictor',(u,65.15,2.446),(u+.049,65.218,2.314),.005,.005,end,8)
  q.slab(('Pull',.002),x+.341,x+.442,65.148,65.171,2.278,2.299,rubber)
  for u in (x+.101,x+.661):q.slab('Hinge',u,u+.061,65.154,65.177,2.677,2.701,end)
 # Narrow copper shadow returns on the three bench dividers.
 for i in range(1,5):
  x=38.791+i*.5321
  q.slab('Cushion support',x-.013,x+.013,73.292,73.306,.207,1.202,w)
 # Hide the service zone behind the open oak screen, with a black
 # acoustic veil set back from the blades as in the entrance photograph.
 scrim=mottled('Acoustic veil','3A322D')
 q.slab('Upper veil',31.873,40.209,65.087,65.099,7.201,8.147,scrim)
 q.slab(('Oak nosing at L1',.0016),31.873,40.209,65.102,65.197,8.117,8.169,end)
 for x in (32.027,32.988,33.934,34.997,35.747,36.655,37.358,38.18,39.02,39.711):
  q.slab('Guard shoe',x-.031,x+.031,65.067,65.103,7.196,8.184,rubber)
 fitted=q.draw()
 # Reduce reflected skylight in the secondary court, leave the world,
 # the pendant globes and the stair edge emitters unchanged.
 slab=mottled('Exposed beam','80786F');slab.name='M / Exposed beam'
 tint(slab,(.609,.645,.684))
 for obj in list(s.objects):
  n=obj.name
  if obj.type=='LIGHT':
   for token,strength in [
    ('Sunbreak',.88),('Return • Opposite limestone',.244),('Gallery seating',.664),
    ('Forum light',.692),('Court daylight',.34),('Finder / Forum / reflection',.62),
    ('Return • North clerestory',.30),('Return • Borrowed light',.207),('Return • Side window',.27),
    ('Return • Screen',.41),('Return • Reflected paving',.35),('Return • Glazing',.67),
    ('Bounce • Reader side',.242),('Bounce • Underside',.71),('Bounce • Landing side',.91),
    ('Welcome point',.526),('Study alcoves',.35)]:
    if token in n:obj.data.energy*=strength;used['lights']+=1;break
   continue
  if obj.type!='MESH'or not obj.material_slots:continue
  item=obj.material_slots[0].material
  if n.startswith('Handset limestone'):
   tint(item,(.603,.617,.672));used['flags']+=1
  if n.startswith('Full height oak fin'):
   tint(item,(.58,.585,.604));used['gallery timbers']+=1
  if n.startswith('Lid • fcFossil'):
   obj.material_slots[0].material=mottled("Limestone lid","777269")
  if n.startswith('Fin edge • sc16Maple'):tint(item,(.622,.63,.649))
  if n=='M / Landing beam':obj.material_slots[0].material=slab
  if n.startswith('M / Board-formed pier'):
   # Model kiln tone and laitance separately on pier and soffit, so the
   # edges of the cast and the formwork joints are legible.
   side=item.copy();side.name='Fairfaced pier'
   tint(side,(.723,.729,.746));obj.material_slots[0].material=side
   used['piers']+=1
  if n.startswith('M / Double glazed return'):
   # The glass is a separate unit. Do not recolour the roof or door panels.
   g=glass.copy();g.name='Facing window   /   low iron'
   p=bs(g)
   p.inputs['Base Color'].default_value=(.745,.765,.784,1.)
   p.inputs['Coat Weight'].default_value=.457
   p.inputs['Coat IOR'].default_value=1.456
   p.inputs['Coat Roughness'].default_value=.037
   obj.material_slots[0].material=g
  if n.startswith('M / Honed facing'):
   # Fit solid stone to the base on the exposed sunlit end.
   for slot in obj.material_slots:
    dressed=slot.material.copy();dressed.name='Dressed limestone facing'
    tint(dressed,(1.008,1.096,1.142));slot.material=dressed
  if n.startswith('M / Fair-faced soffit'):
   for slot in obj.material_slots:
    layer=slot.material.copy();layer.name='Grey cast soffit'
    tint(layer,(.924,.917,.928));slot.material=layer
  if n.startswith('M / Bridge blade'):
   obj.material_slots[0].material=w
 # A pair of reflections from the slot beside the cantilever.
 for n,a,b,power,span,tint0,spread in [
  ('Pier',(33.113,71.992,4.726),(31.82,72.863,3.777),36.7,(.386,.93),(1.,.966,.891),16.9),
  ('Suspended flight',(37.681,72.541,3.971),(40.891,72.347,5.918),45.8,(1.424,1.235),(.957,.987,1.),59.27),
  ('Return by garden',(36.812,65.021,5.365),(35.032,60.658,6.577),17.3,(3.562,.423),(.587,.798,1.),28.45),
  ('Low cheek',(31.884,74.929,1.834),(33.962,74.041,.238),6.45,(.928,.568),(1.,.954,.884),22.1),
  ('Step turn',(35.293,71.319,5.371),(34.814,71.684,1.091),160,(.321,.201),(1.,.994,.943),8.2),
  ('Balcony steel',(40.136,68.337,4.11),(42.937,71.038,3.66),202.,(1.296,3.363),(1.,.891,.769),43.7)]:
  ob=light(s,'M / '+n,a,b,power,*span,tint0)
  ob.data.spread=math.radians(spread);ob.visible_glossy=False
 s.view_layers[0].update()
 assert used['flags']==4
 print('Reveal',dict(used),fitted,flush=True)
 return dict(fittings=fitted,adjusted=dict(used))


