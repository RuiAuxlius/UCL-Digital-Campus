"""Quick probe of raw paths in the two public institute buildings. No Blender needed."""
from pathlib import Path
import sys,contextlib,io,json
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'19_Campus/tools'),str(D.parent/'04_Scripts')]
import geo as g, aisle_probes as p, campus_api as cap, ioe_arch as old
mode=sys.argv[1] if len(sys.argv)>1 else 'arch'
assert mode in ('arch','ioe')
mod=__import__('learn_'+mode)
mod.prepare()
original=g.mesh
g.mesh=p.capture
if mode=='arch':
    old.ioe_build=lambda:None;old.build()
else:
    old.book_modules();old.ioe_build()
if hasattr(mod,"build"):mod.build()
else:mod.features();mod.food.build();mod.bar.build()
g.mesh=original
import numpy as np
from math import dist
for k,v in cap.CAMERAS.items():
    q=v['eye'];cap.ROUTES['CAM '+str(k)]=[q,[q[0]+.01,*q[1:]]]
file=D/'tests'/('learn_'+mode+'_preflight.json')
with contextlib.redirect_stdout(io.StringIO()):p.examine(file)
d=json.loads(file.read_text())
for k,v in d.items():
    if v['warnings']:print(k,len(v['warnings']),v['warnings'][:4])
print(len(d),'tests',sum(len(r['warnings'])for r in d.values()),'probes triggered')
