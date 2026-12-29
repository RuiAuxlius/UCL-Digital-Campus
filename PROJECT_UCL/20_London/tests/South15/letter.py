from pathlib import Path
import os,sys,math
D=Path.cwd()
sys.path[:0]=[str(D/'fronts'),str(D)]
import study
study.T=D/'tests/South15'
import south15 as site
import south15_portal as p
from archive import Writer
p.carving();p.fanlight()
w=Writer(site);buf=w.data();print(len(buf),w.flat,w.notes)
tri=study.packets(site.colors)
for no,name,eye,aim,lens in site.cameras():
    if no==2401:
        study.render(tri,study.T/'tablet.png',eye,aim,math.dist(eye,aim)*36/lens,896,1.776,5)
for ext in ('.ppm','.tri'):(study.T/('tablet'+ext)).unlink(missing_ok=True)

