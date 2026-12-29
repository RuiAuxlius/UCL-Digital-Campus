"""Read-only geometry, access and frame compatibility test for the offline section book."""
from build import *
from collections import Counter
b=decode(W/'book.js');B=b['plates'];T=b['tracks']
assert b['sha256']==read(D/'logs/UCL_011.json')['sha256']
parts=read(W/'parts/index.json')
used={k for p in B for k in p['parts']}
assert used==set(b['parts'])==set(p['part']for p in parts)
assert {str(k)for p in B for k,_ in p['tours']}==set(T)
assert len({s['key']for s in B})==len(B)
files={name:sha(W/name)for name in ('index.html','folio.css','graph.js','reader.js','book.js','parts/index.json')}
for p in parts:
 k=p['part'];f=W/'parts'/(k+'.js')
 assert sha(G/p['file'])==p['source']and check_file(f)==p
 assert p['sha256']==b['parts'][k] and b['files'][k]==p['file']
 files['parts/'+k+'.js']=sha(f)
max_displacement=max_angle=max_lens=0
for scope in B:
 lo=scope['box'][:3];hi=scope['box'][3:]
 for i,_ in scope['tours']:
  t=T[str(i)];p=V/t['file']; assert sha(p)==t['sha256']
  src=np.fromfile(p,'<f4').reshape(-1,36).astype('d')
  dest=np.array(t['samples'],'d').reshape(-1,7)
  assert len(src)==len(dest)==t['frames']
  eye=dest[:,:3]*.001
  delta=src[:,32:35]-eye
  assert np.all(eye>=lo)and np.all(eye<=hi)
  f=dest[:,3:6]*1.e-4;g=src[:,[3,7,11]]
  a=np.degrees(np.arctan2(np.linalg.norm(np.cross(f,g),axis=1),(f*g).sum(1)))
  max_angle=max(max_angle,float(a.max()))
  max_lens=max(max_lens,float(abs(dest[:,6]*1.e-4-np.linalg.norm(src[:,[0,4,8]],axis=1)).max()))
  max_displacement=max(max_displacement,float(np.linalg.norm(delta,axis=1).max()))
assert max_displacement<.00087 and max_angle<.006 and max_lens<.00006
result=dict(source=b['sha256'],sections=len(B),routes=len(T),samples=sum(t['frames']for t in T.values()),
 metres=round(sum(t['length']for t in T.values()),3),position_mm=round(max_displacement*1000,5),
 heading_deg=round(max_angle,6),projection=round(max_lens,7),vertices=sum(x['vertices']for x in parts),
 triangle_instances=sum(x['triangles']for x in parts),max_mesh_error_m=max(x['max_error_m']for x in parts))
print(result,flush=True)
result['files']=files
blob=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
if '--check'in sys.argv:assert (W/'audit.json').read_text()==blob
else:put(W/'audit.json',blob)
