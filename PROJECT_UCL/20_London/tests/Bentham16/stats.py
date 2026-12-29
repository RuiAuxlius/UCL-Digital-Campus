import sys,json,struct,numpy as np,importlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,'fronts')
from bentham16_parts import g,colors,MATERIALS,key
from types import SimpleNamespace
from archive import Writer
for src in sys.argv[1:]:
 m=importlib.import_module('bentham16'+('_'+src if src!='.'else''))
 m.build()
 print('module',src,'faces',sum(len(d[2])for d in g.DATA.values()),'objects',len(g.DATA),'refs',len(g.REFS))
print('surfaces',len({k[2]for k in g.DATA}),'unknown materials',list({k[2]for k in g.DATA}-MATERIALS.keys()))
for group,total in Counter(k[1]for k in g.DATA).items():
 keys=[k for k in g.DATA if k[1]==group]
 print(group,total,'nPolys',sum(len(g.DATA[k][2])for k in keys))
w=Writer(SimpleNamespace(__name__='bentham16',ang=0.,foot=[(0.,0.)],MATERIALS=MATERIALS,colors=colors,name='Jeremy Bentham Room',base='Bentham Hall'))
b=w.data();print('glb',w.record(Path('sample.glb'),b))
