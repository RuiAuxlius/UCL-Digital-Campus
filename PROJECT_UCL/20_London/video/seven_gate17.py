"""Independent scope lenses for Half Past Seven.
Keep the camera paths, open an appreciably wider lens for the new gate on
eight shots. Test the uncropped edges from the complete draw, not a digital
shrink with synthetic margins. Link only the stage geometry and materials.
"""
from seven_plan17 import *
from pressure import reserve_check,wait_for_view
SPLIT=L/'Gate.json'
SCOPE={6021:(.831,.28),6025:(.89,.131),6014:(.912,.39),6046:(.861,.49),
       6082:(.887,.278),6102:(.922,.328),6115:(.955,.203),6127:(.90,.233)}
def stage(site):return T/site
def join(p,k,check):
 if not check and not k.is_symlink():k.symlink_to(p.resolve())
 assert k.is_symlink()and k.resolve()==p.resolve() and k.is_file()
def conform(x,check=False):
 meta=edit(full=check)
 assert meta==x
 src=read(A.RECORD)
 lookup={r['shot']:r for r in src['items']}
 result=[];view={};tests={}
 for site in ('West','East'):
  old=A.stage(1 if site=='West'else 10)
  dest=stage(site);dest.mkdir(exist_ok=True)
  for p in old.iterdir():
   if p.is_file() and p.is_symlink() and p.name!='inside.json':join(p,dest/p.name,check)
  root=read(old/'inside.json')
  keys=[r['shot'] for r in x if r['site']==site]
  root['walks']=[w for w in root['walks']if w['id']in keys]
  assert len(root['walks'])==len(keys)
  for fn in root['walks']:
   j=fn['id'];path=old/fn['file'];out=dest/fn['file'];pos=lookup[j]
   assert pos['sha256']==sha(path)
   raw=np.fromfile(path,'<f4').reshape(-1,36)
   cam=J.triad(raw)
   assert len(raw)==fn['frames'] and len(raw)==pos['end']
   if j in SCOPE:
    scale,y=SCOPE[j]
    v=cam.copy();v[:,6:8]*=scale
    p=J.camera(v);b=J.triad(p)
    assert not out.is_symlink()
    if not check:p.tofile(out)
    assert out.read_bytes()==p.tobytes()
    assert np.array_equal(b[:,:3],cam[:,:3]) and np.max(abs(J.wrap(b[:,3:6]-cam[:,3:6])))<.000003
    assert np.max(abs(b[:,6:8]-cam[:,6:8]*scale))<.000001
    peak=0.
    # Reproject an array of 3D control points, comparing the new and
    # previous gates. Only the ratio of the two focal lengths changes.
    def project(m,g):
     M=m[:,:16].reshape(-1,4,4).transpose(0,2,1).astype('d')
     G=g[:,:16].reshape(-1,4,4).transpose(0,2,1).astype('d')
     sam=np.array([[i*d,k*d,d,1]for d in (.85,3.,34.)for i in (-1,0,1)for k in (-1,0,1)])
     target=M.copy();target[:,:2]*=scale
     base=m[:,32:35].astype('d')
     r=J.unit(M[:,0,:3]);u=J.unit(M[:,1,:3]);f=J.unit(M[:,3,:3])
     grid=base[:,None]+r[:,None]*sam[None,:,0,None]+u[:,None]*sam[None,:,1,None]+f[:,None]*sam[None,:,2,None]
     world=np.concatenate([grid,np.ones((*grid.shape[:2],1))],axis=-1).transpose(0,2,1)
     aa,bb=G@world,target@world
     peak=float(np.max(abs((aa[:,:2]/aa[:,3:4]-bb[:,:2]/bb[:,3:4])*np.array([1920.,1080.])[None,:,None])))
     assert peak<.17,(j,peak)
     return peak,len(m)*len(sam)
    peak,count=project(raw,p)
    tests[str(j)]=dict(frames=len(p),points=count,worst_px=round(peak,6),
        before=pos['mm'],mm=round(float(b[0,6]*18),5),scale=scale,y=y)
   else:join(path,out,check)
   view[j]=sha(out)
  dump(dest/'inside.json',root,check)
 for item in x:
  j=item['shot'];d=item.copy()
  if j in SCOPE:d.update(vertical=SCOPE[j][1],engine='London016')
  if j>10:
   d['lens']=view[j];d['job']=A.job(lookup[j],d['start'],d['stop'])
  result.append(d)
 assert set(map(int,tests))==set(SCOPE)
 record=dict(script=sha(Path(__file__)),source=sha(L/'Camera.json'),settings=tests,
         samples=sum(w['n']*8 for w in result if w['site']!='Cycles'),plan=result)
 dump(SPLIT,record,check)
 print('Gate',len(tests),'lenses',sum(x['points']for x in tests.values()),'points. Max',
   max(x['worst_px']for x in tests.values()),'pixels. Time samples',record['samples'],flush=True)
 return result
def read_gate(check=False):
 seq=edit();sheet(seq,True)
 if check:return conform(seq,True)
 note=read(SPLIT)
 assert note['source']==sha(L/'Camera.json') and note['script']==sha(Path(__file__))
 return note['plan']

def axes(rows):
 before=T/'probes';before.mkdir(exist_ok=True)
 for site in ('West','East'):
  ids=[r for r in rows if r['shot']in SCOPE and r['site']==site]
  jobs=[]
  for r in ids:
   k=r['shot']
   for n in (r['start'],(r['start']+r['stop'])//2,r['stop']):
    out=before/f'Gate-{k}-{n}.png'
    jobs.append(dict(r['job'],first=n,last=n,path=str(out),taps=4))
  if not jobs:continue
  f=before/(site+'.json')
  dump(f,jobs)
  wait_for_view();reserve_check()
  sp.run([A.B/'London016','--job',stage(site),A.B/'london016.metal','1296',f],cwd=D,check=True)
  assert all(Path(r['path']).is_file()for r in jobs)
def montage(rows):
 chosen=[r for r in rows if r['shot']in SCOPE]
 w=344;h=round(w*H/W)
 img=Image.new('RGB',(3*w+4,(h+4)*len(chosen)),(21,19,17))
 report={}
 for i,r in enumerate(chosen):
  k=r['shot']
  for t,n in enumerate((r['start'],(r['start']+r['stop'])//2,r['stop'])):
   p=T/'probes'/f'Gate-{k}-{n}.png'
   img.paste(scope(p,r['vertical'],w),(t*(w+2),i*(h+4)))
   report[p.name]=sha(p)
 img.save(TEST/'Scope.jpg',quality=93,subsampling=0)
 dump(L/'Rehearsal.json',dict(edition=sha(SPLIT),pictures=report))
if __name__=='__main__':
 if '--try'in sys.argv:
  v=read_gate(True);axes(v);montage(v)
 else:
  seq=edit();sheet(seq,True)
  conform(seq,'--check'in sys.argv)
