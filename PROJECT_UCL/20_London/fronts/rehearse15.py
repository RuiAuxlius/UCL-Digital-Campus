"""Quick cast test for changed walks before making another Blender revision.
Only writes logs/TrialSouth*, never the signed manifests.
The final walk audit uses Blender's own curves for every camera.
"""
import json,sys,shutil,subprocess
from pathlib import Path
import numpy as np
import street15
import south15,darwin15,making15,lane15,petrie15
D=Path(__file__).resolve().parents[1];L=D/'logs'
batch=[south15,darwin15,making15,lane15,petrie15]
def run(ref='UCL_015'):
 trial='TrialSouth'
 meta=json.loads((L/'UCL_014.json').read_text())
 m=json.loads((L/(ref+'.json')).read_text())
 desired={};names={}
 def save(k,t,a):
  names[str(k)]='CAM %d · %s'%(k,t)
  desired[str(k)]=np.asarray(a,'f4')
 for t,k,d,prior in street15.compile_routes(meta,batch):
  p=np.array(d['positions'])
  save(k,t,np.stack([np.interp(np.arange(1,d['keys'][-1]+1),d['keys'],c)for c in p.T],1))
 for mod in batch:
  for k,t,pos,aim,mm in mod.cameras():save(k,t,street15.world([pos],mod))
 (L/(trial+'_eyes.json')).write_text(json.dumps(names))
 np.savez_compressed(L/(trial+'_eyes.npz'),**desired)
 shutil.copyfile(L/(ref+'_motion.npz'),L/(trial+'_motion.npz'))
 m['tracks']=meta['tracks'];(L/(trial+'.json')).write_text(json.dumps(m))
 subprocess.run([sys.executable,'-B',D/'tools/motioncheck.py',trial],check=True)
 assert not json.loads((L/(trial+'_motion.json')).read_text())['flags']
if __name__=='__main__':run(*sys.argv[1:])
