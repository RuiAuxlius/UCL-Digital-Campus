"""Six ears for Before the Curtain. Re-evaluate the sound boundaries from
the actual three 016 GLBs. The optional return in the soundtrack uses only
the reflected component. All materials and source locations are estimates.
"""
from pathlib import Path
import math,os,sys,subprocess as sp,json,mmap,tempfile,hashlib,argparse
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[v]='1'
import numpy as np
import extract as src
from extract import D,read,write,file_hash as sha
sys.path.insert(0,str(D/'sections'))
from build import batches
LOG=D/'logs/Halls16/Overtones';TMP=D/'tmp/films/Overtones16'
V=D/'viewer/build/UCL_016/bloomsbury'
M=D.parent/'17_Exports/London/Workshop/Three Halls'
T=D/'acoustics'
TABLE=[
 ('Student Centre',[[14,52,-3],[56,87,28]],(8014,8015),[35.25,69.84,4.15]),
 ('Jeremy Bentham Room',[[-16,28,-1],[18,59,9]],(8019,8022),[1.09,51.32,3.01]),
 ('Bloomsbury Theatre',[[-15,53,.5],[12,91,18]],(8025,8029),[-1.8,74.12,4.6])]
RAYS=12288
def mesh(j,glb,box,out):
 # Read positions and transforms in the same convention as the online
 # sectional geometry. Independent of visibility, light or art direction.
 lo,hi=np.array(box,'f')
 tally=np.zeros(7,'d');nt=0
 with out.open('wb')as f,glb.open('rb')as stream,mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ)as b:
  for info,vertices,faces,matrices in batches(b,'H16'+str(j+1)):
   name,n,ix,k,glass,bounds,err=info
   if np.any(bounds[:3]>hi)or np.any(bounds[3:]<lo):continue
   name=name.casefold()
   xyz=np.ones((n,4),'f');xyz[:,:3]=vertices[:,:3]
   col=vertices[:,3].view('<u2')
   rgb=np.column_stack([(col>>11)/31,((col>>5)&63)/63,(col&31)/31]).astype('f')
   # Coarse reflectors are identified by material appearance and a handful
   # of purpose-made mesh labels. Both sides of a shell are retained.
   def has(*words):return any(t in name for t in words)
   for mat in matrices:
    q=xyz@mat.T
    if np.any(q.min(0)>hi)or np.any(q.max(0)<lo):continue
    for start in range(0,len(faces),35000):
     t=faces[start:start+35000];v=q[t]
     area=.5*np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
     keep=(area>.00053)&(v.max(1)>lo).all(1)&(v.min(1)<hi).all(1)
     if not keep.any():continue
     v=v[keep];a=area[keep];t=t[keep];shade=rgb[t[:,0]]
     ids=np.zeros(len(a),'<i4')
     ids[(shade[:,0]>1.24*shade[:,2])&(shade[:,0]>.29)]=2
     dark=shade.max(1)<.24
     if has('oak','timber','plywood','beech','maple','veneer','floorboards'):ids[:]=2
     if has('velour','velvet','folding','concert chair','padded','moquette','banquette','upholstery','cushion','seat pan'):ids[:]=3
     if has('wool','drape','tabs','curtain','baffle','absorber','acoustic panel'):ids[:]=4
     if has('brass','steel','aluminium','aluminum','baluster','chrome','bronze'):ids[:]=5
     if has('carpet','runner','raked floor','split rows'):ids[dark]=6
     if glass:ids[:]=1
     tally+=np.bincount(ids,weights=a,minlength=7)
     outpts=np.empty((len(v),10),'<f4');outpts[:,:9]=v.reshape(-1,9);outpts[:,9]=ids
     f.write(outpts.tobytes());nt+=len(a)
 assert nt>5000 and out.stat().st_size==nt*40
 return dict(count=nt,sha256=sha(out),by_type_m2_including_hidden_faces=tally.round(4).tolist())
def run(j,glb,exe,edit,folder):
 # Source points represent a musical line near a stair landing, a lectern
 # and the stage. Receivers are in the middle of the six camera moves.
 name,bounds,ids,source=TABLE[j];target=folder/'room.bin'
 meta=mesh(j,glb,bounds,target)
 meta.update(venue=name,glb=sha(glb),radius_box=bounds,source=source,rays=RAYS,ears=[])
 for shot in ids:
  r=next(r for r in edit['items']if r['shot']==shot)
  f=TMP/'negatives/West'/r['file'];assert sha(f)==r['sha256']
  at=round((r['end']-1)*.5);m=np.fromfile(f,'<f4').reshape(-1,36)[at]
  right=m[[0,4,8]];right/=np.linalg.norm(right)
  eye=m[32:35]
  meta['ears'].append(dict(shot=shot,frame=at+r['first'],eye=eye.tolist(),right=right.tolist()))
 inputs=folder/'settings.txt'
 with inputs.open('w')as fp:
  print(2,1,file=fp)
  for mic in meta['ears']:print(*mic['eye'],*mic['right'],file=fp)
  print(*source,file=fp)
 histfile=folder/'bins.f32'
 output=sp.check_output([exe,target,inputs,histfile,str(RAYS)],text=True)
 lines=output.splitlines()
 assert len(lines)==4
 hist=np.fromfile(histfile,'<f4').reshape(2,12,1400,3)
 assert np.isfinite(hist).all()and hist.min()>=0
 for i,mic in enumerate(meta['ears']):
  xyz=np.array(source)-mic['eye'];d=float(np.linalg.norm(xyz));delay=d*1000/343.2
  v=hist[i].sum(0,dtype='d');nz=np.flatnonzero(v.sum(1)>0.)
  assert len(nz)>0 and nz[0]+1.05>=delay,(name,delay,nz[:1])
  counts=list(map(int,lines[2*i+1].split()))
  assert counts[0]>0 and counts[2]>=counts[3]>0
  mid=v[:,1];split=int(delay+80)
  c80=10*math.log10((mid[:split].sum()+1e-12)/(mid[split:].sum()+1e-12))
  mic.update(length=round(d,6),free_ms=round(delay,4),direct_blocked=bool(int(lines[2*i])),
   first_energy_bin_ms=int(nz[0]),side=round(float(xyz@mic['right']/d),7),indirect=hist[i].sum((0,1),dtype='d').round(10).tolist(),
   early_late_reflected_dB=round(c80,3),statistics=dict(zip(('interactions','escaped','tests','visible','very_near'),counts,strict=True)))
  print(name,mic['shot'],meta['count'],round(delay,1),int(nz[0]),counts,flush=True)
 return meta,hist
def main():
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');opts=p.parse_args()
 records=read(D/'logs/Whole16.json')
 edit=read(LOG/'Cameras.json');assert records['master']==edit['sources']['West']['sha256']
 exe=TMP/'Paths16';source=T/'room.cpp';report=LOG/'Response16.json'
 dest=TMP/'reflections.f32'
 log=dict(master=records['master'],edit=sha(LOG/'Cameras.json'),code=sha(Path(__file__)),solver=sha(source),
          speed_m_s=343.2,model='Geometric energy with seven estimated material categories, three bands and 12 azimuth bins',rooms=[])
 if not opts.check:
  sp.run(['xcrun','clang++','-std=c++17','-O3',source,'-o',exe],check=True)
 data=[]
 for j,row in enumerate(TABLE):
  f=M/(row[0]+'.glb');assert sha(f)==records['files'][f.name]['sha256']
  with tempfile.TemporaryDirectory(dir=TMP)as tmp:
   details,hist=run(j,f,exe,edit,Path(tmp))
  log['rooms'].append(details);data.append(hist)
 bins=np.vstack(data)
 log['sha256']=src.digest(bins.tobytes());log['rays']=len(bins)*RAYS
 if not opts.check:
  bins.tofile(dest);write(report,log)
 assert log==read(report)and sha(dest)==log['sha256'] and log['rays']==73728
 print('Checked',log['rays'],'paths and',sum(r['count']for r in log['rooms']),'boundaries',flush=True)
if __name__=='__main__':main()
