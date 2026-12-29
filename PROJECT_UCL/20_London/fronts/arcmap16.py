"""Export projected edges to an offline comparison sheet for lens 2804.
Check the actual 3D curve to within the rounding of the research record.
Coordinates are on the original published 498 by 332 pixel image.
"""
from three16 import *
from PIL import Image
import numpy as np
ARC=R/'bentham16_arc.json'
PUB=R/'arc-projection.js'
OUT=L/'Halls16/ArcPrint.json'
def project(q,n):
 v=(np.asarray(n)-q['eye'])@q['basis']
 assert np.max(v[:,2])<-.1
 return v[:,:2]*[-q['fx'],q['fx']]/v[:,2,None]+q['centre']
def case(q,old):
 x=q['plane'];z=q['floor']
 dots=np.array(q['grid']);curves=[];nearest=[]
 for i,inputs in [(2,dots[:11]),(3,dots[11:])]:
  lo,hi=q['opening'][i]
  if old:
   shape=np.array([(x,lo,1.21),(x,lo,4.399),(x,hi,4.399),(x,hi,1.21)])
  else:
   t=np.linspace(0,np.pi,121)
   arc=np.stack((np.full(len(t),x),(lo+hi)*.5-(hi-lo)*.5*np.cos(t),q['spring']+q['rise']*np.sin(t)),axis=1)
   shape=np.vstack(([x,lo,1.21],arc,[x,hi,1.21]))
  path=project(q,shape+[0.,0.,z]);curves.append(path.round(4).tolist())
  a=path[:-1];d=np.diff(path,axis=0);b=inputs[:,None,:]-a
  w=np.clip((b*d).sum(-1)/(d*d).sum(-1),0,1)
  edges=a+w[:,:,None]*d
  ii=np.argmin(((inputs[:,None,:]-edges)**2).sum(-1),axis=1)
  nearest.extend(edges[np.arange(len(ii)),ii].tolist())
 err=np.linalg.norm(nearest-dots,axis=1)
 tag='flat' if old else 'shaped'
 assert max(abs(err-q['readings'][tag]['error']))<.001
 rms=float(np.mean(err[q['check_indices']]**2)**.5)
 assert abs(q['readings'][tag]['check']['rms']-rms)<.001
 return dict(paths=curves,nearest=np.array(nearest).round(4).tolist(),delta=err.round(4).tolist(),rms=round(rms,4))
def emit(o):
 q=read(ARC); ref=D/'tests/Bentham16/dinner.jpg'
 pic=D/'tests/Arcade16/New.png' if o.proof else P/'Arcade/Arcade 2804.png'
 c=D/'tests/Arcade16/Old.png';preview=D/'tests/Arcade16/New.png'
 for p in [pic,c,preview]:
  m=read(p.with_suffix('.json'));assert m['spec']['control']==sha(ARC)
  assert sha(p)==m['sha256']
  with Image.open(p)as im:assert list(im.size)==m['spec']['dimensions']
  if p!=c:assert m['spec']['model']==read(L/'Halls16/Case2.json')['sha256']
 assert m['spec']['dimensions']==[768,512]
 assert sha(ref)==q['ref_archive']
 with Image.open(ref)as f:assert list(f.size)==q['mosaic']
 with Image.open(pic)as f:w=f.size[0]
 assert w==(768 if o.proof else 3840)
 closing=P/'C8/Through the Arcade.png'
 doc=dict(reference=src(ref),study=src(pic),plain=src(c),trial=src(preview),url=q['source'],
  shot=src(closing)if not o.proof else None,plan=q['map'],event=q['modern'],proof=o.proof,width=w,grid=q['grid'],
  check=q['check_indices'],controls=q['controls'],projected=project(q,q['jambs']).round(3).tolist(),
  new=case(q,False),old=case(q,True))
 save(PUB,'const ARCADE='+json.dumps(doc,ensure_ascii=False,separators=(',',':'))+';\n',o.check)
 if not o.proof:
  files=[ARC,PUB,R/'Arcade.html',R/'arc.css',R/'arc.js',Path(__file__),D/'tools/arcadeprofile16.py',closing,pic,c,preview]
  save(OUT,json.dumps(dict(files={src(p):sha(p)for p in files},study=sha(pic),case=sha(L/'Halls16/Case2.json'),
   old=doc['old']['rms'],new=doc['new']['rms'],source=sha(ref),probes=len(doc['check'])),ensure_ascii=False,indent=1)+'\n',o.check)
 print('Arcade',w,'px',doc['old']['rms'],doc['new']['rms'])
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--proof',action='store_true');a.add_argument('--check',action='store_true')
 emit(a.parse_args())
