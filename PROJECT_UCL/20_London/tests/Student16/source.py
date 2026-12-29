"""Footprint-level audit of legacy primitive removals. Does not invoke Blender."""
from pathlib import Path
import sys,math,json
import numpy as np
from collections import Counter,defaultdict
D=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(D/'fronts'),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import student16 as m
import student_science as old
import learn_centre as lc
import geo as g
from campus_api import CAMERAS,AREAS
parts=defaultdict(list);records=[]
names=defaultdict(list)
def capture(name,verts,faces,mat,*a,**kw):
 if g.PROTO or not g.GROUP.startswith('23 Student Centre / '):return
 group=g.GROUP.split(' / ')[-1]
 if group in ('Study rooms','Gallery and stair'):
  k=int(g.GROUP.split('Level ')[1].split(' / ')[0])
  if k>1:group+='.%03d'%(k-1)
 if group in m.REPLACE:return
 x,y,z=zip(*verts)
 lo=(min(x)-m.X,min(y)-m.Y,min(z));hi=(max(x)-m.X,max(y)-m.Y,max(z))
 parts[group].append((name,mat,lo,hi,len(faces)))
def main():
 prev=g.mesh;g.mesh=capture
 lc.prepare();old.library=lambda:None
 old.build();lc.build()
 g.mesh=prev
 totals=Counter()
 for i,r in enumerate(m.CUTS):
  group=r['collections'][0];low,high=np.array(r['box']).reshape(2,3)
  hit=Counter();faces=0
  for name,mat,lo,hi,n in parts[group]:
   ctr=(np.array(lo)+hi)*.5
   if np.any(ctr<low) or np.any(ctr>high):continue
   if 'filter' in r:
    num=r['filter'](name+' • '+mat,np.array(lo)[None],np.array(hi)[None])
    if not np.any(num):continue
   hit[name]+=1
   faces+=n;totals[name]+=1
  print(i,group,dict(hit),faces)
 assert totals['Acoustic backing']==len(m.forum.RAFTS)
 assert totals['Return wall']==1 and totals['Pavilion cheek']==1
 for _,grp,name,loc,rot,s in g.REFS:
  if grp.startswith('23 Student Centre')and 18.72<loc[2]<18.9 and loc[1]>73:
   print('L4',name,loc)
if __name__=='__main__':main()

