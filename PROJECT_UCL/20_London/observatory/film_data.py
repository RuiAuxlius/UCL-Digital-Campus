"""Sample-accurate companion to the UCL_011 weather track. Read the CSV
printed by the solver, and the real Metal camera matrices for the same edit.
"""
from pathlib import Path
import csv,hashlib,json,math,sys,struct,os
from collections import defaultdict
from datetime import date,timedelta
F=Path(__file__).resolve().parent;D=F.parent
sys.path.insert(0,str(D/'video'))
from field_track import timing,DEFAULT,SECTIONS
def read(p):return json.loads(p.read_text())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
report=read(D/'logs/film_fields.json')
observed=report['observations']
origin=D/observed['file'];film=D/report['file']
traj=D/'viewer/build/bloomsbury'/report['track']['file']
assert report['sha256']==read(D/'logs/UCL_011.json')['sha256']
assert sha(film)==report['movie_sha256']
assert sha(origin)==observed['sha256']
assert sha(traj)==report['track_sha256']
assert report['fps']==24 and report['frames']==1152 and len(observed['sites'])==8
tracks=defaultdict(list);valid=defaultdict(int)
names={'quad':'主院中线','north_bed':'北侧花坛旁','gower':'高尔街','portico':'门廊顶','dome':'穹顶','wilkins':'Wilkins 西侧','north_wing':'北翼向庭院侧','south_wing':'南翼向庭院侧'}
with origin.open()as f:
 r=csv.DictReader(f);labels=r.fieldnames
 for row in r:tracks[row['site']].append(row)
assert set(tracks)==set(names)
params=['incident_W_m2','speed_m_s','outside_C','rear_in_W_m2','front_in_W_m2','direct_W_m2','indirect_W_m2','u_m_s','v_m_s','w_m_s','sun_fraction','hconv_W_m2K']
cam=list(struct.iter_unpack('<36f',traj.read_bytes()));assert len(cam)==1152
def project(xyz,p):
 v=[sum(p[i*4+j]*x for i,x in enumerate([*xyz,1]))for j in range(4)]
 if v[3]<=0.01:return None
 x,y=.5+v[0]/v[3]*.5,.5-v[1]/v[3]*.5
 if min(x,y)<.015 or max(x,y)>.985:return None
 return [round(x,5),round(y,5)]
clock=[[int(timing(i)[0]),round(.007*timing(i)[1],3),int(timing(i)[2])]for i in range(1,1153)]
sites={}
max_err=[0.,0.,0.]
for key,title in names.items():
 rows=tracks[key];m=observed['sites'][key];assert len(rows)==m['samples']==report['frames']
 strips=[];energy=0.
 for n,r in enumerate(rows):
  assert int(r['frame'])==n+1
  t=clock[n];v=[float(r[k])for k in params];assert all(math.isfinite(x)for x in v)
  assert abs(float(r['hour_UTC'])*3600-t[0])<.02 and abs(float(r['flow_s'])-t[1])<.001
  assert r['year']==str(DEFAULT['year']) and r['day_of_year']==str(DEFAULT['day'])
  assert list(map(float,(r['x_m'],r['y_m'],r['surface_z_m'])))==m['position']
  assert int(r['vertical'])==int(m['vertical'])
  assert int(r['material'])==m['material']
  max_err[0]=max(max_err[0],abs(v[0]-v[5]-v[6]))
  max_err[1]=max(max_err[1],abs(v[1]-math.hypot(*v[7:10])))
  if n:energy+=.5*(strips[-1][0]+v[0])*(clock[n][2]-clock[n-1][2])/3.6e6
  uv=project(m['position'],cam[n]);valid[key]+=uv!=None
  strips.append(v+[uv])
 max_err[2]=max(max_err[2],abs(energy-m['radiant_kWh_m2']))
 sites[key]=dict(label=title,at=m['position'],wall=m['vertical'],energy=m['radiant_kWh_m2'],values=strips)
out=dict(source=report['sha256'],camera=report['track']['id'],film=report['movie_sha256'],csv=observed['sha256'],
         camera_path=report['track_sha256'],probes=len(tracks),samples=sum(map(len,tracks.values())),
         date=str(date(DEFAULT['year'],1,1)+timedelta(days=DEFAULT['day']-1)),fps=24,keys=params,
         steps=SECTIONS,visible=dict(valid),checks=max_err)
print(out['date'],out['samples'],valid,max_err,flush=True)
assert max_err[0]<.00024 and max_err[1]<.00003 and max_err[2]<.000002
def put(name,s):
 p=F/name
 if '--check'in sys.argv:assert p.read_text()==s
 else:
  tmp=p.with_suffix('.new');tmp.write_text(s);tmp.replace(p)
put('timecode.json',json.dumps(out,indent=1)+'\n')
put('film_data.js','window.WeatherReel='+json.dumps(dict(keys=params,time=clock,sites=sites,record=out),ensure_ascii=False,separators=(',',':'))+';\n')
