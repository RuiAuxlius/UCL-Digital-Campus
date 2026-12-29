import sys,math
sys.path[:0]=['fronts','.']
from retain14 import *
class Site:
 foot=[(0.,0.)]
 ang=0.
keys=[l.split('\t')[2]for l in (D/'tests/Before15/near.tsv').read_text().splitlines()[1:] if l.split('\t')[0] in ('913','914','916') and not l.split('\t')[3]]
with bpy.data.libraries.load(str(D.parent/'10_Master_Scenes/UCL_014.blend'),link=False)as (r,w):
 w.objects=[k for k in set(keys) if k in r.objects]
for o in w.objects:
 if o.type!='MESH': continue
 g,lo,hi=survey(o,Site)
 active=(lo[:,0]<114)&(hi[:,0]>108.31)&(hi[:,1]>-14)&(lo[:,1]<-1.68)
 if not active.any():continue
 sel=np.hstack([lo[active],hi[active]])
 print(o.name,len(sel),len(lo))
 if len(sel)>20:sel=sel[(sel[:,4]-sel[:,1]>.51)|(sel[:,5]-sel[:,2]>.71)]
 for v in sel[:12]:print(' '.join(str(x)for x in np.round(v,3)))
