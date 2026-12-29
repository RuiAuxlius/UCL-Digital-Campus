from pathlib import Path
import sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=Path(__file__).resolve().parents[1]
def slices(q,heights):
 d=np.load(D/('data/performers/'+q+'.npz'))
 v=d['v'];f=d['f'];x,y,z=v.T
 print(q)
 i=f.ravel();j=f[:,[1,2,0]].ravel()
 a=coo_matrix((np.ones(len(i)),(i,j)),shape=(len(v),len(v))).tocsr()
 for mn,mx in heights:
  sel=(z>=mn)&(z<mx)
  n,lab=connected_components(a[sel,:][:,sel],directed=False)
  info=[]
  for i in np.argsort(-np.bincount(lab))[:6]:
   if i<0:continue
   points=v[sel][lab==i]
   if len(points)<4:continue
   l=points.min(0).round(3);r=points.max(0).round(3)
   info.append(str(len(points))+':'+','.join(str(round(float(u)*1000))for u in (l[0],r[0],l[1],r[1])))
  print(mn,mx,'  '.join(info))
if __name__=='__main__':
 for code in sys.argv[1:]:slices(code,[(-1,.22),(.022,.55),(.66,1.02),(.701,1.13),(.798,1.16),(.8,1.27)])
