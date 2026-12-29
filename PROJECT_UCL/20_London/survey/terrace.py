"""Sample the unfiltered 1 m DSM at the walking surfaces and the roof of the colonnade.
The number stored is the raw cell, not a spot height of the floor. Edges are mixed.
"""
import topography as t,json
from pathlib import Path
import numpy as np
Q=[
 ('centre','Main Quad • central axis',0.,-28.,0.),
 ('gate','Main Quad • towards Gower',0.,-47.,0.),
 ('north','Wilkins Terrace • upper paving',-28.,40.,.794),
 ('ref','Wilkins Terrace • outside tables',-18.,41.,-3.474),
 ('cafe','Wilkins Terrace • entrance platform',-18.,37.,-3.474),
 ('bridge','South Cloister • bridge',32.,27.,.704),
 ('well','South Cloister • below bridge approach',25.,27.,-3.474),
 ('lower','Japanese Garden • lower terrace',35.,34.,.704),
 ('upper','Japanese Garden • Student Centre end',35.,54.,1.364),
 ('jbr','Jeremy Bentham Room • terrace link',-18.,49.,.794),
 ('gordon','Gordon Street • pavement',35.,93.,.021)]
def run():
 t.check()
 ref=float(t.sample(0.,-28.,t.DSM))
 out=[]
 for k,title,x,y,z in Q:
  e,n=t.en(x,y)
  u,v=int(e-528120),int(183800-n)
  h=t.DSM[v-1:v+2,u-1:u+2]
  m=float(h[1,1]);out.append(dict(id=k,label=title,local_xy=[x,y],intended_z=z,xy_OSGB=[round(e,3),round(n,3)],
   pixel=[u,v],ODN=round(m,3),nearby_range=list(map(float,[h.min(),h.max()])),above_quad=round(m-ref,3),model_minus_surface=round(z+ref-m,3)))
 r=dict(dsm='EA 2022 Composite Last Return 1m',data='dsm.source.json',reference=ref,points=out,
   limits='DSM returns are not a survey of finished floors. Central datum is deliberately flattened across street connections. See research/food.md.')
 (t.D/'food_levels.json').write_text(json.dumps(r,ensure_ascii=False,indent=1))
 for v in out:print(v['label'],v['ODN'],v['model_minus_surface'])
if __name__=='__main__':run()
