import numpy as np,json,subprocess as sp,struct,shutil,sys
from pathlib import Path
from PIL import Image
d=Path('tests/scout');d.mkdir(exist_ok=True)
for a in Path('Explore/data').iterdir():
 if a.suffix=='.ucl' and a.name!='bookmarks.ucl' or a.name=='scene.json':
    if not (d/a.name).exists():(d/a.name).symlink_to(a.resolve())
q=json.load(open('Explore/data/inside.json'));raw=bytearray(open('Explore/data/bookmarks.ucl','rb').read())
def unit(v):return v/np.linalg.norm(v)
pos=[]
for j in [(361.2,184.81,1.78),(356.2,189.232,1.68),(380.22,181.78,5.72),(371.797,176.673,2.8),(367.931,184.862,2.5),(345.24,184.83,2.81)]:pos.append((j,(364,205,9.58),20))
for j in [(40.5,74.88,1.77),(38.226,75.5,1.69),(39.411,72.712,1.942),(40.44,76.848,1.746),(31.82,74.471,1.89),(32.89,75.76,1.804)]:pos.append((j,(34.58,67.487,4.195),20))
for j in [(156.7,-18.6,1.98),(157.01,-17.6,2.03),(156.4,-16.778,1.955),(154.978,-19.76,1.945),(154.98,-17.76,1.95),(155.35,-18.3,1.95)]:pos.append((j,(156.273,-25.522,1.865),22))
li=[]
for ix,(eye,tar,lens) in enumerate(pos):
 c=q['shots'][ix];c.update(eye=eye,target=tar,lens=lens);z=unit(np.array(eye)-tar);x=unit(np.cross([0,0,1],z));y=np.cross(z,x);M=np.eye(4);M[:3,:3]=np.stack([x,y,z],axis=1);M[:3,3]=eye;v=lens/18;n=.045;f=1200
 A=np.array([[v,0,0,0],[0,v*16/9,0,0],[0,0,n/(f-n),n*f/(f-n)],[0,0,-1,0]])@np.linalg.inv(M)
 raw[ix*144:ix*144+144]=A.T.astype('<f4').tobytes()+np.linalg.inv(A).T.astype('<f4').tobytes()+struct.pack('<4f',*eye,1)
 li.append(f"-{c['id']} 1 1")
(d/'bookmarks.ucl').write_bytes(raw);(d/'inside.json').write_text(json.dumps(q));(d/'keys').write_text('\n'.join(li))
with sp.Popen(['Explore/UCL Inside.app/Contents/MacOS/UCLInside','--sequence',d,'512','0',d/'keys'],stdout=sp.PIPE) as p:
 for j in range(len(pos)):
    im=Image.frombytes('RGBA',(512,288),p.stdout.read(512*288*4));im.save(d/f'{j:02d}.png')
