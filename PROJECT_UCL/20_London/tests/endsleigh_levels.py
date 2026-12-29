"""Elevation cross-checks in the four local building frames. No network access required."""
import json,gzip,sys
from pathlib import Path
from math import atan2
U=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(U),str(U/'architecture'),str(U.parent/'19_Campus'),str(U.parent/'04_Scripts')]
from survey.topography import sample,DSM
from north_parts import Frame
B=Frame(-70.64,260.46,atan2(-33.98,-1.9))
D0=Frame(-112.677,120.415,atan2(-2.88,37.43))
D=D0.at(-2.284,-2.057)
C=Frame(-14.815,117.499,atan2(-.71,37.32))
G=Frame(39.091,109.653,atan2(-.2,12.4))
def blocks():
    return {o['id']:o for o in json.load(gzip.open(U/'survey'/'city.json.gz'))['buildings']}
def report(i,f,x0,x1,y0,y1,dx=2,dy=2,street=-3.7):
    from statistics import median
    front=[float(sample(*f.xy(u,street),DSM)) for u in range(x0,x1)]
    z=round(median(front),2)
    print(i,'front',z)
    for k in i:print(k,[(round(a,2),round(b,2))for a,b in (f.un(*q)for q in W[k]['rings'][0])])
    print('   ',' '.join('%3d'%x for x in range(x0,x1,dx)))
    for y in range(y0,y1,dy):
        print('%3d'%y,' '.join('%3d'%round(float(sample(*f.xy(x,y),DSM))-z)for x in range(x0,x1,dx)))
if __name__=='__main__':
    W=blocks()
    q=sys.argv[1:] or ['B','D','G','C']
    if 'B'in q:report([40253194,40253195],B,-36,5,-4,36)
    if 'D'in q:report([15703989],D,-20,22,-4,35)
    if 'G'in q:report([40253189],G,-12,15,-3,18)
    if 'D0'in q:report([15703989],D0,-23,22,-4,35)
    if 'C'in q:report([40205764],C,-41,42,-9,34,3,2,-12.5)
