"""CPU views of the reading poses. Display only geometry samples of the rig."""
from pathlib import Path
import numpy as np,sys,struct,subprocess,json
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'04_Scripts'))
import geo
T=P/'tests'
q=np.load(T/'readers.npz');meta=json.loads((P/'logs'/'Readers.json').read_text())
sel=list(meta.keys()) if len(sys.argv)<2 else sys.argv[1:]
out=Image.new('RGB',(378*min(3,len(sel)),(len(sel)+2)//3*422),(54,58,62))
for j,code in enumerate(sel):
 p=q[code];tri=np.load(P/'data/performers'/(code+'.npz'))['f'];r=meta[code];d=r['desk'];a=.302
 geo.DATA.clear()
 geo.box('Walnut',(0,d+.26,a-.036),(.842,.52,.072),'a')
 geo.box('Apron',(0,d+.145,a-.114),(.842,.058,.133),'a')
 geo.box('Leather',(0,-.21,-.021),(.452,.423,.042),'a')
 geo.box('Leather',(0,-.419,.236),(.414,.047,.268),'a')
 v,i,f,n=list(geo.DATA.values())[0]
 quad=np.frombuffer(i,'<i').reshape(-1,4)
 tri=np.concatenate([tri,quad[:,[0,1,2]]+len(p),quad[:,[0,2,3]]+len(p)])
 p=np.concatenate([p,np.frombuffer(v,'<f').reshape(-1,3)])
 fd=T/'reader.dat';preview=T/'reader.ppm'
 with open(fd,'wb')as f:
  f.write(struct.pack('<ii',len(p),len(tri)));p.astype('<f').tofile(f);tri.astype('<i').tofile(f)
 subprocess.run([str(T/'stone_detail'),str(fd),str(preview),'-1.908','.119','3.8','378','.982','1.273','.464','10'],check=True)
 top=j//3*422;left=j%3*378
 out.paste(Image.open(preview),(left,top))
 ImageDraw.Draw(out).text((left+12,top+392),code+'    '+r['pose'],fill=(254,248,228))
out.save(T/'reading_check.jpg',quality=95)
