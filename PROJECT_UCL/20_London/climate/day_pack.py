"""Inspect the 3D solar day and make a self-contained browser data folder.
The body contains a survey of the completed physics run, never painted colours.
Samples in the downloads are the full precision of the C++ read-back.
Browser precision is 0.1 °C, 0.1 W/m² rear flux and 1 W/m² irradiance.
"""
import numpy as np
import json,csv,sys,gzip,hashlib,base64,shutil,math
from pathlib import Path
from datetime import date,timedelta
D=Path(__file__).resolve().parent
L=D.parent
O=L/'observatory'; OUT=O/'snapshots'
TAGS=('石铺地','沥青','土壤与草地','砖墙','板岩屋面','混凝土','双层玻璃','薄金属板','木饰面','浅水','试验墙','石材外墙')
REFERENCE=[
 ('wilkins','Wilkins 主立面','Wilkins façade',(-19.30,6.53,9.5),(0,-1)),
 ('north','北翼','North Wing',(-45.257,-19.25,9.25),(1,0)),
 ('south','南翼','South Wing',(46.30,-19.25,9.25),(-1,0)),
 ('paving','庭院中轴','Main Quad',(0.,-29.,0.),None),
 ('portico','门廊上方','Portico',(0.,3.,19.46),None),
 ('dome','穹顶','Dome',(0.,15.5,31.24),None),
 ('street','高尔街','Gower Street',(-2.,-73.,0.),None),
 ('west','南门楼屋面','South Lodge roof',(4.80,-62.5,5.94),None)]
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def prop(p):return json.loads(p.read_text())
def block(packed,label,n):
 # Shuffle byte planes (and optionally temporal-difference before shuffling)
 # to make the payload locally compressible. Verify every lossless round trip.
 values=np.ascontiguousarray(packed)
 t=values.view('u1').reshape((n,-1)).T.copy()
 raw=t.tobytes()
 gz=gzip.compress(raw,compresslevel=5,mtime=0)
 assert gzip.decompress(gz)==raw
 payload=base64.b64encode(gz).decode('ascii')
 o=OUT/(label+'.js')
 tmp=o.with_suffix('.writing')
 tmp.write_text('quadRead("'+label+'",'+str(len(raw))+',"'+payload+'")\n')
 tmp.replace(o)
 return dict(size=len(raw),bytes=o.stat().st_size,sha256=sha(o))
def descriptor(source,points,n0):
 p16=points.view('<i2').reshape(-1,8)
 u=points.view('<u2').reshape(-1,8)
 m=points.reshape((-1,16))
 xyz=p16[:,:3].astype('f4')*.01
 yaw=u[:,3].astype('f4')*(2*math.pi/65533.)
 speed=np.linalg.norm(p16[:,5:8].astype('f4'),axis=1)/256.
 vertical=u[:,3]!=65535
 assert not vertical[:n0].any()and vertical[n0:].all()
 assert np.isfinite(xyz).all()and xyz[:,2].min()>=0
 fabric=m[:,8]
 assert fabric.max()<len(TAGS)and set(fabric).isdisjoint([10])
 return xyz,yaw,speed,vertical,fabric
def pick(p,vertex,n0):
 xyz,yaw,speed,vertical,fabric=descriptor(None,vertex,n0)
 rows={}
 for name,zh,en,xyz0,normal in REFERENCE:
  err=np.linalg.norm(xyz-np.array(xyz0,dtype='f'),axis=1)
  if normal is None:idx=int(np.argmin(err[:n0]))
  else:
   okay=np.where(vertical&(np.cos(yaw)*normal[0]+np.sin(yaw)*normal[1]>.885))[0]
   idx=int(okay[np.argmin(err[okay]+np.where(fabric[okay]==6,1.55,0.))])
  assert err[idx]<15.,(name,xyz0,xyz[idx],err[idx])
  rows[name]=dict(i=idx,z=zh,e=en,coord=xyz[idx].astype('f8').round(3).tolist(),offset_m=round(float(err[idx]),3),
                  speed_ms=round(float(speed[idx]),4),material=int(fabric[idx]),sky=round(float(vertex[idx,9])/255.,4))
 return rows
def publish(run,coarse=False):
 proof=prop(D/'assets/surface.json')
 source={}
 if not coarse:
  source=prop(run/'geometry.json')
  for name in ('grid','walls'):
   if source[name]!=sha(D/'assets'/('quad.'+name)):
    raise ValueError('The geometry has changed since the solve. Regenerate this physical day.')
  for key,signature in source['kernels'].items():
   if sha(D/key)!=signature:raise ValueError('Recompute the solar day after edits to '+key)
 info=prop(run/'run.json')
 assert info['year']==2026 and info['doy']==173 and info['alarms']==0
 assert info['samples']==info['width']*info['height']+info['facets'] and info['snap_min']==30
 n=info['samples'];count=49;flat=info['width']*info['height']
 assert n==flat+int(info['facets'])
 assert (run/'series.bin').stat().st_size==n*6*count
 pts=np.fromfile(run/'points.bin','u1').reshape(n,16)
 assert np.max(pts[flat:,9])<=128
 sites=pick(run,pts,flat)
 print(n,'samples',count,'hours + half-hours',flush=True)
 print({k:(v['coord'],v['offset_m'])for k,v in sites.items()})
 if not coarse:
  assert info['thermal_spin_days']>=3 and info['wind_steps']>=9000
  assert info['max_midnight_K']<.135 and info['rms_midnight_K']<.05
  assert info['rms_energy_balance_kWh_m2']<.0025 and info['max_energy_balance_kWh_m2']<.019
  assert info['max_density_departure']<.113
  assert info['range_max_C']<79. and info['range_min_C']>1.
 else:
  print('Smoke data inspected. The public page is unchanged.');return
 assert info['wind_samples']==24
 assert {k:sites[k]['material']for k in ['dome','portico','north','south','wilkins','paving','street','west']}==dict(
   dome=7,portico=7,north=11,south=11,wilkins=11,paving=0,street=1,west=7),sites
 assert all(v['sky']>.015 for v in sites.values()),sites
 OUT.mkdir(parents=True,exist_ok=True)
 sky=[{k:float(v)for k,v in q.items()}for q in csv.DictReader((run/'sky.csv').open())]
 sun=[q for q in sky if int(q['minutes_UTC'])%30==0]
 assert len(sun)==count and sun[0]['minutes_UTC']==0 and sun[-1]['minutes_UTC']==1440
 assert abs(sun[24]['altitude_deg']-61.91)<.4
 wake=sorted(set(int(r['minutes_UTC'])for r in sky if r['DNI_W_m2']>0))
 assert len(wake)>62
 # The field in the viewer has horizontal cells and vertical samples.
 # The three temperature and flux components originate from the same solve.
 inventory={'vertices':block(pts,'vertices',n)}
 totals=np.fromfile(run/'dose.bin','<f4').reshape(n,4)[:,:3]
 assert totals[:,0].min()>=0 and np.isfinite(totals).all()
 kwh=np.rint(totals[:,0]*100).astype('<u2')
 inventory['energy']=block(kwh,'energy',n)
 print('Total incident radiation range kWh/m²',kwh.min()*.01,kwh.max()*.01)
 prev=None
 chart={k:[] for k in sites}
 stats=[];hist=np.zeros((count,3,3))
 sums=np.zeros(n,'f')
 with (run/'series.bin').open('rb')as handle:
  for j in range(count):
   a=np.fromfile(handle,'<i2',n*3).reshape(n,3)
   scaled=a.astype('f4')/np.array([100,100,10],dtype='f')
   assert np.all(np.isfinite(scaled)) and (scaled[:,2]>=0).all()
   lo,hi=scaled.min(0),scaled.max(0)
   hist[j]=np.array([lo,scaled.mean(0),hi])
   assert lo[0]>-20.0 and hi[0]<82.3 and lo[1]>-102.4 and hi[1]<102.3 and hi[2]<2047.4,(lo,hi)
   if sun[j]['altitude_deg']<=0.:assert hi[2]==0.,(j,sun[j],hi)
   sums+=scaled[:,2]*(.00025 if j in (0,48)else .0005)
   # Temp in tenths above -20 ºC (10 bits), rear flux signed tenths
   # offset by 102.4 (11), solar whole W/m² (11). One word per sample.
   q=np.round(scaled*np.array([10.,10.,1.],dtype='f')).astype('i4')
   now=((q[:,0]+200)|((q[:,1]+1024)<<10)|(q[:,2]<<21)).astype('<u4')
   assert np.array_equal(q[:,2],now>>21)
   assert np.array_equal(q[:,0],(now&1023).astype('i4')-200)
   assert np.array_equal(q[:,1],((now>>10)&2047).astype('i4')-1024)
   label='t%02d'%j
   # Checkpoints every three hours so the first image can be opened
   # without inflating an entire day. Deltas wrap modulo 2^32.
   diff=now if j%6==0 else now-prev
   if j%6:assert np.array_equal(diff+prev,now)
   prev=now
   inventory[label]=block(diff,label,n)
   stats.append(hist[j].round(4).tolist())
   for k,v in sites.items():chart[k].append(scaled[v['i']].astype('f8').round(4).tolist())
   if j%6==0:print(j,'of 48',np.round(lo,2),np.round(hi,2),flush=True)
 gap=np.abs(sums-totals[:,0]);print('30 min integration residual',gap.mean(),np.percentile(gap,95))
 p=O/'stations.csv'
 with p.open('w',newline='',encoding='utf-8-sig')as handle:
  columns=['key','station','sample','minute_UTC','x_m','y_m','z_m','material','sky_fraction','speed_ms',
           'temp_C','rear_Wm2','solar_Wm2','SW_daily_kWhm2','rear_daily_kWhm2','front_daily_kWhm2']
  file=csv.writer(handle);file.writerow(columns)
  for k,r in sites.items():
   v=np.array(chart[k]);n0=r['i']
   r['temperature_peak_C']=round(float(v[:,0].max()),3);r['irradiance_peak_Wm2']=round(float(v[:,2].max()),3)
   r['peak_minutes']=[int(np.argmax(v[:,i])*30)for i in (0,1,2)]
   r['dose']=totals[n0].astype('f8').round(5).tolist()
   print(k,r['peak_minutes'],r['dose'])
   for j in range(count):
    file.writerow([k,r['e'],n0,j*30,*r['coord'],TAGS[r['material']],r['sky'],r['speed_ms'],*chart[k][j],*r['dose']])
 labels={k:v for k,v in info.items()}
 labels.update(geometry=source,scene=proof['scene'],source=proof['sha256'],stations=sites,material=list(TAGS),sky=sun,
  date=(date(info['year'],1,1)+timedelta(days=info['doy']-1)).isoformat(),
  day_bounds=[min(wake),max(wake)],summary=stats,filenames=list(inventory),horiz=flat,
  comparison=dict(mean_kWh_m2=float(gap.mean()),p95_kWh_m2=float(np.percentile(gap,95))),
  sources={name:sha(run/name) for name in ('sky.csv','points.bin','series.bin','dose.bin','days.csv','flow.csv')})
 (O/'day.js').write_text('const OBS='+json.dumps(labels,ensure_ascii=False,separators=(',',':'))+';\n')
 for name in ('days.csv','flow.csv','sky.csv'):shutil.copyfile(run/name,O/name)
 (O/'audit.json').write_text(json.dumps(dict(domain=labels,files=inventory,station_data=sha(p)),indent=1,ensure_ascii=False))
 print('Published',sum(v['bytes']for v in inventory.values()),'bytes',O,flush=True)
if __name__=='__main__':
 publish(Path(sys.argv[1])if len(sys.argv)>1 else D/'checks/day','--smoke'in sys.argv)

