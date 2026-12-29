"""A reproducible numeric review of the portal section, bus stops and queue."""
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
def run():
 import sys
 sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
 import euston as e
 a=[(y,round(e.cf(y),3),round(e.height(y),3),round(e.east(y),3),round(e.westside(y),3)) for y in range(-198,-29,3)]
 print('Portal height, x, grade, lanes',a[0],a[-1])
 print('residual',min((e.cf(y)-e.cw(y)-e.east(y)-e.width(y,-1),y)for y in range(-195,-67)))
if __name__=='__main__':run()
