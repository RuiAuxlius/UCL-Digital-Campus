import sys;sys.path.insert(0,'fronts')
from lane15_gate import *
from study import packets,render,D
entry()
q=packets(colors)
for i,(e,a,w,asp) in enumerate([((.08,-10.365,2.23),(.08,0.,2.33),11.,1.82),
    ((-5.,-8.,2.65),(-1.34,0,2.4),7.9,1.55),
    ((-.2,-2.57,3.93),(-2.33,0,3.985),2.27,1.29)]):
 print('triangle count',render(q,D/'tests/Before15'/('cage%d.png'%i),e,a,w,928,asp,5),flush=True)

