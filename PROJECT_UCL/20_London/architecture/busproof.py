from motorcar import *
import routemaster
from campus_api import camera
PALETTE.update(chipAsh='565352')
def build():
 group('Double deck study')
 wheel()
 rec=routemaster.build()
 instance(rec['name'],(0,0,0))
 for s in (-1,1):
  for x in rec['axles']:instance('Traffic · radial wheel',(x,s*rec['track'],rec['r']),pi if s<0 else 0,rec['r'])
 box('Ground',(0,0,-.05),(330,330,.1),'chipAsh')
 for i,v in enumerate([(11,-10,1.89),(10,14,2.47),(-11,9,1.38),(-10,-12,4.72),(15.34,1.414,2.63)]):
  camera(420+i,'Bus',(v),(0,0,2.246),39)
def apply_materials():
 import bpy
 materials()
 for k in ('busBody','busStrip','busDestination'):
  m=bpy.data.materials[k]
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  if k=='busBody':
   b.inputs['Coat Weight'].default_value=.66;b.inputs['Coat Roughness'].default_value=.184;b.inputs['Roughness'].default_value=.267
  else:
   b.inputs['Emission Color'].default_value=(1,.683,.424,1)
   b.inputs['Emission Strength'].default_value=.72 if k=='busStrip' else 2.28
   m.cycles.emission_sampling='NONE'
