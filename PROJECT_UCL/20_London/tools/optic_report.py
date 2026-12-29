"""Camera sheets for the two original 24 fps Blender films.

The source scene exposed by render_write may hold the original batch-start
camera transform even though the dependency graph has evaluated the actual
frame. Keep the original exposure records. Resolve each image hash against
the sealed camera channel digest or evaluated slotted action for the film.

Run between render jobs. --check requires existing, identical reports.
"""
from pathlib import Path
import csv,sys,os,hashlib,math,io,json,argparse
D=Path(__file__).resolve().parents[1];L=D/'logs';V=D/'video'
sys.path[:0]=[str(D),str(V),str(D/'tools')]
def read(p):return json.loads(p.read_text())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 if OPT.check:assert p.read_bytes()==data,p
 else:
  t=p.with_suffix('.lensnew');t.write_bytes(data);t.replace(p)
def publish(name,shots,rows):
 rows.sort()
 assert [r[0]for r in rows]==list(range(1,len(rows)+1))
 assert len(rows)==(1440 if name=='After the Shower'else 1008)
 assert all(len(r)==18 and len(r[-1])in (0,64)and len(r[-2])==64 for r in rows)
 seen=sum(bool(r[-1])for r in rows)
 if OPT.require_all:assert seen==len(rows),(name,seen)
 file=V/(name+' · Cameras.csv')
 buf=io.StringIO()
 w=csv.writer(buf,lineterminator='\n')
 w.writerow('frame elapsed_s shot camera title x_m y_m z_m euler_xyz_x_rad euler_xyz_y_rad euler_xyz_z_rad lens_mm shift_y focus_m f_stop source blend_sha256 image_sha256'.split())
 for r in rows:
  for v in r[5:15]:assert math.isfinite(v),r
  assert min(r[11],r[13],r[14])>0,r
  w.writerow(r[:5]+[format(v,'.10g')for v in r[5:15]]+r[15:])
 payload=buf.getvalue().encode('utf-8-sig')
 report=dict(name=name,format='Blender XYZ radians, 36 mm horizontal, metre, 24 frames/sec. First image at t=0.',file=str(file.relative_to(D)),frames=len(rows),exposed=seen,shots=shots,sha256=hashlib.sha256(payload).hexdigest())
 put(file,payload)
 put(L/('camera_'+name.replace(' ','_')+'.json'),(json.dumps(report,ensure_ascii=False,indent=1)+'\n').encode())
 print(name,len(shots),len(rows),seen,report['sha256'],flush=True)
def meta(num,title,cam,method,poses,source,entry,sha_key):
 import numpy as np
 n=np.array([p[5:15]for p in poses]);d=np.linalg.norm(np.diff(n[:,:3],axis=0),axis=1)
 assert len(n)>0 and len(d)>0 and np.max(d)>1.e-6,(title,len(d),np.max(d))
 assert all(v[16]==source and v[2]==num for v in poses)
 return dict(shot=num,title=title,camera=cam,frames=[poses[0][0],poses[-1][0]],method=method,
    source=source,complete=len(poses)==sum(bool(p[-1])for p in poses),
    path_m=round(float(d.sum()),7),max_speed_m_s=round(float(d.max())*24.,7),
    focus_m=[round(float(f(n[:,8])),7)for f in (min,max)],
    exposure_records=len(entry),older_camera_metadata=sum('optics'not in v for v in entry),
    channel=sha_key,channel_sha256=hashlib.sha256(n.astype('<f4').tobytes()).hexdigest())
def rain():
 import bpy,reel,numpy as np
 allrows=[];shots=[]
 for plan in reel.EDL:
  i=plan['id'];cam=plan['camera'];a=plan['first'];b=plan['last'];title=plan['title']
  folder=D/'tmp/cut'/OPT.rain/('%02d'%i)
  manifest=folder/'negative.json';neg=read(manifest)if manifest.exists()else {'frames':{}}
  cfg=neg.get('setup');name=cfg['source']if cfg else OPT.default
  model=read(L/(name+'.json'));source=model['sha256']
  t,poses=reel.channel(plan,model.get('axis_setting',{}).get('centre'))
  assert (int(t[0]),int(t[-1]))==(a-1,b+1)
  sealed=hashlib.sha256(poses.tobytes()).hexdigest()
  if cfg:
   assert (source,sealed,cam,a,b,plan['sky'])==(cfg['sha256'],cfg['lens_motion'],cfg['cam'],cfg['first'],cfg['last'],cfg['sky']),i
   assert all(a<=int(k)<=b for k in neg['frames'])
  rows=[]
  for k in range(a,b+1):
   p=poses[k-a+1];entry=neg['frames'].get(str(k),{});h=entry.get('png_sha256','')
   if entry:
    if OPT.pixels:assert sha(folder/('%04d.png'%k))==h
    if entry.get('optics')=='reel.channel':
     check=[*entry['position'],*entry['radians'],entry['mm'],entry['shift'],entry['focus'],entry['stop']]
     assert np.max(np.abs(p-check))<.00002,k
   rows.append([k,round((k-1)/24,9),i,cam,title,*p,name,source,h])
  shots.append(meta(i,title,cam,'reel.channel + handles',rows,source,neg['frames'].values(),sealed));allrows+=rows
 publish('After the Shower',shots,allrows)
def call_film():
 import numpy as np
 from call import read as open_scene,shots as get_cams,span,plan,DEST
 from motiondata import curves
 neg=read(OPT.call/'negative.json'if OPT.call else L/'Before_the_Call_exposure.json')
 source=neg['setup']['source'];assert sha(DEST)==source
 s=open_scene();cams=get_cams(s);tbl=[];res=[]
 for j,line in enumerate(plan):
  a,b=span(j);title=line[1];i=j+1
  o=cams[i];lens=curves(o.data);motion=curves(o)
  entry=[];rows=[];assert s.timeline_markers.get(o.name).frame==a
  for k in range(a,b+1):
   p=[motion[prop,u].evaluate(k)for prop in ('location','rotation_euler') for u in range(3)]
   p.extend([lens['lens',0].evaluate(k),o.data.shift_y,lens['dof.focus_distance',0].evaluate(k),lens['dof.aperture_fstop',0].evaluate(k)])
   e=neg['records'].get(str(k),{});h=e.get('sha256','')
   if e:
    if OPT.pixels:
     assert OPT.call and sha(OPT.call/('%04d.png'%k))==h
    assert (e['frame'],e['shot'])==(k,i)
    entry.append(e)
    if e.get('optics')=='camera action':
     assert np.max(np.abs(np.subtract([*p[:3],p[6],p[8]],[*e['location'],e['lens_mm'],e['focus']])))<.00001,k
   if k in (a,(a+b)//2,b):
    s.frame_set(k)
    assert s.camera==o
    dp=o.data
    check=[*o.location,*o.rotation_euler,dp.lens,dp.shift_y,dp.dof.focus_distance,dp.dof.aperture_fstop]
    assert np.max(np.abs(np.subtract(check,p)))<.00003,(i,k,check,p)
   rows.append([k,round((k-1)/24,9),i,o.name,title,*p,'Before the Call',source,h])
  res.append(meta(i,title,o.name,'evaluated camera & camera-data FCurves',rows,source,entry,'scene camera actions'))
  tbl.extend(rows)
 assert sum(sh['exposure_records']for sh in res)==len(neg['records'])
 publish('Before the Call',res,tbl)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--film',choices=['rain','call','both'],default='both')
 p.add_argument('--rain',default='rain');p.add_argument('--call',type=Path)
 p.add_argument('--default',default='UCL_011')
 p.add_argument('--check',action='store_true');p.add_argument('--require-all',action='store_true')
 p.add_argument('--pixels',action='store_true')
 OPT=p.parse_args()
 if OPT.film!='call':rain()
 if OPT.film!='rain':call_film()

