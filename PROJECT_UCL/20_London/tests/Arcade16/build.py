import sys
sys.path.insert(0,'tools')
from upholstery16 import *
from pathlib import Path
print(error(OLD),error(nodes(45)))
for p in Path('tests/Arcade16').glob('*.npz'):
 name=p.name.split(' • ')[0]
 if name in ['Back fixing','Button cap','Arm mount']:continue
 obj=Skin()
 v=np.load(p)['p']
 if name=='Shell button':obj.rivets(v)
 else:obj.body(name,v,0,False)
 print(name, len(obj.X),len(obj.q),np.round(np.min(obj.X,axis=0),5),np.round(np.max(obj.X,axis=0),5),obj.panels)
