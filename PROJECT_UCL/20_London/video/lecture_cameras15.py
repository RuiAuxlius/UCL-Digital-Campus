"""Camera negatives for Between Lectures. All transformations occur in 3D.
Use --plan after changing a lens or trim. --check never alters camera data.
Spatial checks run on both campuses at every shutter sample.
"""
from pathlib import Path
import math,numpy as np,sys,io,subprocess as sp,struct,hashlib
import passage as P,near15,clearance15 as C,lecture_plan15 as score
from blocking14 import D,J,move
B=P.B;L=D/'logs';W=P.c.TEMP/'Lectures';V=D/'video';T=V/'Campus'
N=6912;PART=576;RATE=24;BEAT=18;LENGTH=N;WEST=P.DATA;EAST=B/'east'
PLAN=W/'negatives';RECORD=L/'LectureCameras15.json';CHECK=L/'LectureSafety15.json'
import venue_plan16
VENUES=venue_plan16.selected()
if VENUES:
 W=P.c.TEMP/'Lectures16';L=venue_plan16.logdir(L)
 WEST=B/'UCL_016/bloomsbury';C.SRC=WEST
 PLAN=W/'negatives';RECORD=L/'LectureCameras15.json';CHECK=L/'LectureSafety15.json'
 venue_plan16.arrange(score)
WEST_MODEL='UCL_016' if VENUES else 'UCL_015'
def binary(name):
 if VENUES:
  return {'London':'London016','LondonCamera':'LondonCamera016','london.metal':'london016.metal'}.get(name,name)
 return name
def east(i):return i==10
def data(i):return EAST if east(i)else WEST
def stage(i):return PLAN/('East'if east(i)else'West')
def number(group,j):return 6000+group*10+j+1
def key(row):return row['section']
def source_info():
 out={}
 for i in (1,10):
  src=data(i);meta=J.load(src/'inside.json')
  log=D/('east/logs/UCL_East_002.json' if east(i)else'logs/'+WEST_MODEL+'.json')
  assert meta['sha256']==J.load(log)['sha256']
  assert meta['source']==('UCL_East_002.blend'if east(i)else WEST_MODEL+'.blend')
  members=['scene.ucl','walk3.ucl','bookmarks.ucl','inside.json']+(['lamps3.ucl']if east(i)else['interiors.ucl','players3.ucl','traffic3.ucl','traffic3_bikes.ucl'])
  out[stage(i).name]=dict(source=meta['source'],sha256=meta['sha256'],inputs={a:J.sha(src/a)for a in members})
 out['engine']={a:J.sha(B/binary(a))for a in ('London','LondonCamera','london.metal','Soundwalk.ucl')}
 return out
def gate(raw):
 # Recover the central ray of a shifted architectural camera. The mobile
 # film sensor is centred. Preserve the focal length of the parent lens.
 m=raw.copy()
 rows=m[:,:16].reshape(-1,4,4).transpose(0,2,1)
 front=rows[:,3,:3].copy()
 sx=J.dot(front,rows[:,0,:3]);sy=J.dot(front,rows[:,1,:3])
 rows[:,0]-=sx[:,None]*rows[:,3];rows[:,1]-=sy[:,None]*rows[:,3]
 v=J.triad(m)
 if max(np.abs(sx).max(),np.abs(sy).max())>.00001:
  g=front-J.unit(rows[:,0,:3])*((sx/v[:,6])[:,None])-J.unit(rows[:,1,:3])*((sy/v[:,7])[:,None])
  v[:,3]=np.arctan2(g[:,0],g[:,1]);v[:,4]=np.arcsin(np.clip(J.unit(g)[:,2],-1.,1.))
 v[:,7]=v[:,6]*16/9
 return v
def support(i):
 folder=stage(i);folder.mkdir(exist_ok=True,parents=True)
 source=data(i);meta=J.load(source/'inside.json')
 for f in source.iterdir():
  if not f.is_file() or f.name.startswith('route') or f.name=='inside.json':continue
  out=folder/f.name
  if not out.is_symlink()and not out.exists():out.symlink_to(f)
  assert out.resolve()==f.resolve() and out.is_symlink()
 views={v['id']:(v,d)for v,d in zip(meta['shots'],np.fromfile(source/'bookmarks.ucl','<f4').reshape(-1,36),strict=True)}
 walks={w['id']:w for w in meta['walks']}
 meta['walks']=[]
 return walks,views,meta
def build(partial=False):
 assert len(score.CHAPTERS)==12
 world=source_info()
 if not partial:assert set(score.G)==set(range(1,13))
 sup={k:support(k)for k in (1,10)}
 cuts=[];rows=[];warnings=[];cast=list(C.actors())
 worldkeys={};duration=0
 for i,plan in sorted(score.G.items()):
  walks,views,meta=sup[10 if east(i)else 1]
  C.STAGE=folder=stage(i);host=data(i)
  assert len(plan)<=9 and sum(t.beats for t in plan)==32,(i,len(plan),sum(t.beats for t in plan))
  leg=[];frame=1+(i-1)*PART
  for j,t in enumerate(plan):
   k=t.rule[0];n=BEAT*t.beats;clip=number(i,j)
   active=len(t.rule)==3
   if active:
    f=host/walks[k]['file'];parent=J.sha(f)
    original=gate(np.fromfile(f,'<f4').reshape(-1,36))
    v=move({k:original},{},t.rule,n);reference=walks[k]['name']
   else:
    ref,base=views[k];parent=hashlib.sha256(base.tobytes()).hexdigest()
    v=move({},{k:gate(base[None])[0]},t.rule,n);reference=ref['name']
   v[:,:3]+=np.array(t.shift[:3]);v[:,3:5]+=np.radians(t.shift[3:])
   if t.mm:
    v[:,6]=t.mm/18.;v[:,7]=v[:,6]*16/9
   raw=J.camera(v);x=J.triad(raw)
   assert np.isfinite(raw).all() and np.all(np.abs(v[:,4])<math.radians(89.8)),clip
   ds=J.norm(np.diff(x[:,:3],axis=0));da=np.degrees(J.norm(J.wrap(np.diff(x[:,3:6],axis=0))))
   speed=float(ds.max());pan=float(da.max())
   if speed>(.45 if k in (1980,1982,1981) else .085) or pan>1.99:warnings.append(('speed',clip,round(speed,3),round(pan,3)))
   # Preserve the optical change on the two orbit tracks. Reject discontinuities.
   lens=18*x[:,6]
   if np.max(np.abs(np.diff(lens)))>.139:warnings.append(('lens step',clip,round(float(np.max(np.abs(np.diff(lens)))),4)))
   out=folder/f'cam{clip}.ucl'
   raw.tofile(out)
   length=round(float(ds.sum()),4)
   cue=t.clock if t.clock is not None else (frame-1)/RATE
   assert t.ear in walks,(i,t.ear,list(walks))
   row=dict(section=i,shot=clip,id=t.ear,rule=t.rule,source=reference,parent=parent,start=1,end=n,first=frame,length=length,
      label=t.label,file=out.name,sha256=J.sha(out),east=east(i),weather=t.sky,ev=t.ev,gate=t.oak,iron=-1,seconds=cue,
      shutter=(.298 if VENUES and clip in (6051,6091,6092,6093,6094,6115,6116,6117,6121,6122,6123,6124,6125) else .386),taps=t.taps,move=active and k not in (11,21,1980,1981,1982),mm=round(float(lens[0]),4),lens_travel=round(float(np.ptp(lens)),5),
      peak_speed=round(speed*RATE,4),peak_turn=round(pan,5))
   if t.focus:
    assert not active and 1.4<=t.focus<=32
    point=views[k][0]['target'];direction=raw[:,:16].reshape(-1,4,4)[:,:3,3]
    if np.min(J.dot(direction,np.asarray(point)-x[:,:3]))<=.35:
     warnings.append(('focus',clip,point))
    row.update(sharp=point,stop=t.focus)
   if not east(i):
    # If a moving extra occupies the near field, choose a different
    # moment in the same physical simulation. Keep the oak cue fixed.
    for add in [0.,4.3,12.6,-2.,17.45,27.,38.,51.,71.,-21.2,-31.,92.]:
     if (add and t.clock is not None) or cue+add<0:continue
     row['seconds']=round(cue+add,6);q=C.test(row,cast)
     if not q['contact']and not q['foreground']:break
    if q['contact']or q['foreground']:warnings.append(('actors',clip,q['contact'][:1],q['foreground'][:1]))
   meta['walks'].append(dict(id=clip,frames=n,name=reference,file=out.name,length=length,jumps=0))
   cuts.append(row);leg.append(clip);duration+=n;frame+=n
  assert frame==i*PART+1
  rows.append(dict(id=i,name=score.CHAPTERS[i-1],shots=leg))
 for k,s in sup.items():J.save(stage(k)/'inside.json',s[2])
 info=dict(sources=world,frames=duration,rate=RATE,items=cuts,chapters=rows,warnings=warnings)
 J.save(RECORD,info)
 print('Campus cameras',len(cuts),duration,len(warnings),warnings[:18],flush=True)
 if not partial:assert duration==N and not warnings
 return J.load(RECORD)
def rawcheck(partial=False):
 edit=J.load(RECORD)
 assert edit['sources']==source_info()
 if not partial:
  assert edit['frames']==N and len(edit['chapters'])==12 and not edit['warnings']
  assert [f for r in edit['items']for f in range(r['first'],r['first']+r['end'])]==list(range(1,N+1))
 for row in edit['items']:
  assert J.sha(stage(key(row))/row['file'])==row['sha256']
 return edit
def job(row,first=None,last=None,taps=None):
 cut={k:row[k]for k in ['weather','ev','gate','iron','shutter','taps','sharp','stop'] if k in row}
 return dict(id=row['shot'],first=first or 1,last=last or row['end'],takeTime=row['seconds'],baked=False,**{**cut,'taps':taps or row['taps']})
def check(edit,partial=False):
 cast=list(C.actors());results=[];issues=[];doors=None
 for group in [1,10]:
  rows=[r for r in edit['items'] if east(key(r))==east(group)]
  if not rows:continue
  C.STAGE=stage(group);points=[C.positions(r)[1]for r in rows]
  q=io.StringIO();np.savetxt(q,np.vstack(points),fmt='%.8f')
  out=sp.run([near15.compile(),data(group)],input=q.getvalue(),capture_output=True,text=True,check=True)
  distances=np.loadtxt(io.StringIO(out.stdout))
  b=0
  for row,pts in zip(rows,points,strict=True):
   t=distances[b:b+len(pts),0];b+=len(pts)
   if row['gate']==-3:doors=C.opening_margin([{**row,'shot':5203}])
   v=J.triad(np.fromfile(C.STAGE/row['file'],'<f4').reshape((-1,36)))
   near=v[:,9]/(1+v[:,8]);corner=near*np.sqrt(1.+v[:,6]**-2+v[:,7]**-2)
   pupil=.009*float(v[:,6].max())/row['stop'] if row.get('stop') else 0.
   limit=max(float(corner.max())+.014+pupil,.045)
   record=C.test(row,[] if east(group)else cast)
   record.update(wall=round(float(t.min()),6),closest_frame=int(t.argmin())//row['taps']+1,near=round(limit,6))
   if t.min()<=limit or record['contact']or record['foreground']:issues.append(record)
   results.append(record)
  assert b==len(distances)
 n=sum(v['samples']for v in results);assert n==sum(r['end']*r['taps']for r in edit['items'])
 report=dict(edit=J.sha(RECORD),samples=n,checked=results,alerts=issues,oak=doors,actors=len(cast))
 print('Tested',n,'temporal samples,',len(issues),'issues',issues[:6],flush=True)
 J.save(CHECK,report)
 if not partial:assert not issues and doors and min(p['metres']for p in doors)>.28
 return report
def ready():
 edit=rawcheck();status=J.load(CHECK)
 assert status['edit']==J.sha(RECORD) and not status['alerts'] and len(edit['items'])==len(status['checked'])
 return edit
if __name__=='__main__':
 partial='--partial'in sys.argv
 if '--check'in sys.argv:check(rawcheck(partial),partial)
 else:check(build(partial),partial)
