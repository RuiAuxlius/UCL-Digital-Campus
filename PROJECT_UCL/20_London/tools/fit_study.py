from pathlib import Path
import sys,numpy as np
D=Path(__file__).resolve().parents[1]
for q in (sys.argv[1:]or ['015032','023017','027025','081004','042003','102019','040012','161013','023029','112018']):
 v=np.load(D/('data/performers/'+q+'.npz'))['v'];f=v[:,2]<.20
 cut=v[f,0].mean();h=v[:,2].max()
 print(q,round(float(h),3),'cut',round(float(cut),3))
 for side in [-1,1]:
  w=v[(v[:,0]-cut)*side>0];pref=w[w[:,2]<.185]
  vals=[]
  for z,d in [(0.,.071),(.135,.049),(.31,.11),(.49,.063),(.72,.086),(.9,.05)]:
   p=w[np.abs(w[:,2]-z)<d]
   if not len(p):vals.append('---');continue
   vals.append('/'.join(str(round(float(x*1000)))for x in np.mean(p[:,:2],0)))
  print(side,round(float(w[:,2].min())*1000),' '.join(vals),'ty',round(float(pref[:,1].max()*1000)),round(float(pref[:,1].min()*1000)))
