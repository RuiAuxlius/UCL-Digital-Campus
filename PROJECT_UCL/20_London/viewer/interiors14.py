"""Compile and validate local light-transfer volumes from the site archive."""
from pathlib import Path
import hashlib,json,sys,tempfile,subprocess,os
import numpy as np
from crossing15 import layout,stations
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parents[1];B=D/'viewer/build'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(src):
 path=src/'interiors.ucl';source=json.loads((src/'inside.json').read_text())
 record=json.loads((src/'scene.json').read_text())
 assert record['sha256']==source['sha256'] and source['site']=='bloomsbury'
 code=D/'viewer/interiors14.cpp'
 venues=source['source']=='UCL_016.blend'
 if venues:
  import venues16
  blocks,base,total,room=venues16.layout()
 else:
  extended=source['source']=='UCL_015.blend'
  blocks,base,total=layout(None if extended else 3)
  room=stations(None if extended else 3)
  assert (base,total)==((683,57) if extended else (371,19))
 with tempfile.TemporaryDirectory(dir=src,prefix='light.')as temp:
  p=Path(temp);out=p/path.name
  (p/'lights').write_text(''.join(' '.join(str(t)for t in [*eye,*aim,w,h,power])+'\n' for title,eye,power,w,h,aim,*_ in source['lights']))
  tool=['xcrun','clang++']if sys.platform=='darwin'else[os.environ.get('CXX','c++')]
  subprocess.run([*tool,'-std=c++17','-O3','-ffast-math',code,'-o',p/'bake'],check=True)
  (p/'zones').write_text(str(total)+'\n'+''.join(' '.join(map(str,(*r['origin'],r['scale'],r['depth'])))+'\n' for r in blocks))
  (p/'probes').write_text(''.join(' '.join(map(str,(k,r['at'],*room[k][:3])))+'\n'for r in blocks for k in range(r['start'],r['end'])))
  subprocess.run([p/'bake',src/'scene.ucl',p/'lights',out,p/'probes',p/'zones'],check=True)
  assert out.stat().st_size==224*160*(base+total)*2
  # Each chart occupies one slice. Blur the three RGB channels in linear
  # light before re-encoding, with a broader horizontal lobe for satin steel.
  maps=np.memmap(out,dtype='u1',mode='r+',offset=base*160*224*2,shape=(total,2,80,224,2))
  a=np.concatenate([maps[:,0],maps[:,1,:,:,0:1]],axis=-1).astype('f')/255.
  linear=gaussian_filter(a*a,sigma=(0,2.32,5.12,0),mode='reflect')
  encoded=np.rint(np.sqrt(linear)*255).astype('u1')
  maps[:,0]=encoded[:,:,:,:2];maps[:,1,:,:,0]=encoded[:,:,:,2]
  assert all(v.mean()>4 and v.std()>1. for v in encoded)
  maps.flush();del maps
  buf=np.memmap(out,dtype='u1',mode='r',shape=(base,160,224,2))
  stats={}
  for r in blocks:
   key=r['key'];v=buf[r['at']:r['at']+r['depth']]
   values=np.array(v[::2,::2,::2]).reshape(-1,2)
   assert np.min(values.std(0))>5.
   stats[key]=dict(mean=values.mean(0).round(1).tolist(),quintiles=[np.percentile(c,[5,20,50,80,95]).tolist()for c in values.T])
   if 'bleed' in r:
    bleed,sky=[np.array(buf[r[k]:r[k]+r['depth']:2,::2,::2]).reshape(-1,2) for k in ('bleed','sky')]
    light=np.column_stack((bleed,sky))
    assert light.shape[1]==4 and light.max(axis=0).min()>18 and light.std(axis=0).min()>1
    stats[key]['bounce']=dict(bands=['red','green','blue','sky'],avg=light.mean(0).round(2).tolist(),std=light.std(0).round(2).tolist())
  report=dict(format='RG8Unorm',grid=[224,160,base+total],reflection_charts=room,regions=blocks,limits=f'Ambient visibility, local lamp intensity and {total} rough reflections. Render aid only.',source=source['source'],scene_sha256=source['sha256'],sha256=sha(out),rooms=stats)
  print(json.dumps(stats,indent=1).replace('\n',''),flush=True)
  (p/'interiors.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
  out.replace(path);(p/'interiors.json').replace(src/'interiors.json')
if __name__=='__main__':build(Path(sys.argv[1]) if len(sys.argv)>1 else B/'UCL_014/bloomsbury')
