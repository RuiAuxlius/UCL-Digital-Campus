import json,sys,math
from pathlib import Path
D=Path(__file__).resolve().parents[1]
data=json.load(open(D/'../19_Campus/geo/ways.json'));args=sys.argv
A,B,C,E=map(float,args[1:5])
for w in data:
 p=w['xy']
 if not w.get('highway') or not any(A<=x<=C and B<=y<=E for x,y in p):continue
 if len(args)>5 and w.get('highway')not in args[5:]:continue
 print(w['id'],w.get('name','_'),w['highway'],w.get('lanes','?'),w.get('layer',''),w.get('tunnel','')," ".join('%0.1f,%0.1f'%(x,y)for x,y in p if A-26<x<C+26 and B-26<y<E+26))
