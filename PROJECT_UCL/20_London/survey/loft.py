"""Height envelopes for the long lens crossing the Bloomsbury Theatre.
Read cell centres once only from the signed composite. The collection of
twelve trimmed patches is intentionally independent of the modelling grid.
"""
from pathlib import Path
import json,numpy as np
import topography as t
book={
 'quaddatum':(-3.,-35.,3.,-22.),'gordon':(-9.,93.,4.,97.),
 'street-north':(-23.,80.,-8.5,88.2),
 'street-south':(6.,78.,17.,88.2),
 'hood':(-3.5,78.6,3.,85.5),
 'high-north':(-11.8,79.4,-5.5,84.8),
 'north-screens':(-23.,70.,-17.5,79.),
 'high-south':(5.,78.6,8.,84.4),
 'roof-deck':(-13.,58.,-7.,69.5),
 'deck-axis':(-5.,57.,5.,65.4),
 'plant-bank':(-4.,67.8,8.,70.82),
 'valley':(-13.,72.,6.,77.2)}
def measure():
 t.check()
 p,q=np.meshgrid(*[np.arange(-168,169)for i in (1,2)])
 x0,y0=t.en(0,0)
 x,y=t.local(np.floor(x0)+.5+p,np.floor(y0)+.5+q)
 z=t.DSM[(183800-np.floor(y0)-1-q).astype(int),(np.floor(x0)-528120+p).astype(int)].astype('d')
 seen=np.zeros_like(x,dtype=bool)
 out={}
 for name,(x0,y0,x1,y1) in book.items():
  m=(x>=x0)&(x<x1)&(y>=y0)&(y<y1)
  seen|=m
  a=z[m]
  out[name]=dict(bounds=book[name],cells=int(len(a)),p10_p50_p90_mODN=np.quantile(a,[.1,.5,.9]).round(3).tolist())
 for k,r in out.items():
  for ref in ('quaddatum','gordon'):
   r['offset_from_'+ref]=round(r['p10_p50_p90_mODN'][1]-out[ref]['p10_p50_p90_mODN'][1],3)
  print(k, r['cells'],r['p10_p50_p90_mODN'],r['offset_from_quaddatum'],r['offset_from_gordon'])
 result=dict(unique_cells=int(seen.sum()),credits='Environment Agency 2022 last-return 1 m composite DSM. OS Crown copyright and database right. OGL 3.0. Source manifest in dsm.source.json.',
 notes='Medians do not distinguish structure, chimney or duct. Datum in metres ODN. High slope breaks are mixed cells. Local set-out uses the same Gordon Street architectural datum as the theatre façade.',
 transects=out)
 (t.D/'loft.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':measure()
