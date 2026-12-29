import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from edition17 import *
import forestage17 as f
class Select:
 PRE=H/'Circle.json'
 SRC=ROOT/'Circle Slips.blend'
 SURVIVE='3202 '
s=source(Select)
col=f.collection(s.collection,f.SC)
m=f.finishes()
report=[f.change(s),f.apron(col,m),f.seating(s,col,m)]
s.view_layers[0].update()
print(report[-1])
print(f.floor(s))

