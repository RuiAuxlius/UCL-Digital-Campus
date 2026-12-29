"""Cross-check a saved wall survey against Blender faces and rear conduction."""
from pathlib import Path
import json,sys,csv,math,hashlib,struct
import numpy as np
from decode import state
C=Path(__file__).resolve().parent
def verify(folder):
 s,q=state(folder)
 region=s['district'];f=C/'assets'/(region+'.walls')
 a=s['facades'];n=a['samples']
 g=s['grid'];ox,oy=s['projection']['bottom_left_xy']
 with f.open('rb')as h:
  magic,w,hgt,nz,count,refs,size,ver=struct.unpack('<8I',h.read(32))
  assert magic==0x57434c36 and count==n and size==32 and ver==1
  raw=f.stat().st_size-32*n
  assert raw==72+w*hgt*4*8+refs*4
  h.seek(raw)
  faces=np.fromfile(h,'<f4').reshape(n,8)
 assert np.array_equal(faces[:,:3],q['wall_xyz'])
 for j,m in enumerate(['angle','clearance_m','material','mesh_material','mesh'],3):
  assert np.array_equal(faces[:,j],q['wall_'+m])
 assert np.all(np.isfinite(faces))
 t=q['wall_T_C'];mat=q['wall_material'].astype('i')
 layers=np.array([k['layers_d_k_rhoCp']for k in s['assembly']])
 resistance=layers[:,:,0]/(2.*layers[:,:,1])
 film=np.array([1./l['h_back'] for l in s['assembly']])
 rear=(t[:,7]-s['forcing']['inside_C'])/(resistance[mat,7]+film[mat])
 outer=t[:,0]+q['wall_outside_flux']*resistance[mat,0]
 err=np.abs(q['wall_inside_flux']-rear);d=np.abs(q['wall_surface_C']-outer)
 assert err.max()<.00025 and d.max()<.0001,(err.max(),d.max())
 direct=q['wall_direct'];nxy=np.column_stack((np.cos(faces[:,3]),np.sin(faces[:,3])))
 unit=s['sun']['toward_local']
 normal=np.maximum(0,nxy@np.array(unit[:2]))
 expect=s['forcing']['DNI']*normal*q['wall_beam_fraction']
 delta=np.abs(expect-direct)
 assert delta.max()<.002,(delta.max(),n,unit)
 # A vertical face has at most half the sky in the isotropic convention.
 assert np.max(q['wall_sky_view'])<=.50001
 categories={}
 for j in np.unique(mat):
  used=mat==j;u=q['wall_surface_C'][used]
  k=s['assembly'][j]['surface']
  categories[k]=dict(count=int(used.sum()),range_C=[float(u.min()),float(u.max())],
    avg_kWhm2=float(q['wall_daily_kWhm2'][used].mean()),mean_beam_hours=float(q['wall_effective_hours'][used].mean()),
    avg_transfer_Wm2=float(rear[used].mean()))
 for k in ('Masonry wall','Glass','Brick'):assert categories[k]['count']>20
 rec=dict(region=region,count=n,max_beam_error_Wm2=float(delta.max()),
   max_rear_error_Wm2=float(err.max()),max_front_error_K=float(d.max()),
   min_sky=float(q['wall_sky_view'].min()),max_sky=float(q['wall_sky_view'].max()),
   areas=categories,verified_face_records=n,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
 name=C.parent/'logs'/('sensor_'+region+'.json');name.write_text(json.dumps(rec,indent=2))
 print(region,n,'faces match. Max rear flux error',err.max(),'W/m². Max front surface error',d.max(),'K. Max direct SW error',delta.max(),'W/m².')
 return rec
def compare(folder):
 for region in ('quad','campus'):
  rows=list(csv.DictReader((folder/('comparison_'+region+'.csv')).open()))
  assert [v['key']for v in rows]==['A','B'] and all(r['kind']=='wall' and None not in r and None not in r.values()for r in rows)
  one,two=rows
  azimuth=lambda r:float(r['normal_deg'])
  assert math.cos(math.radians(azimuth(one)-azimuth(two)))<-.75
  print(region,'Comparison', [(r['material'],r['normal_deg'],r['z_m'],r['daily_kWhm2'])for r in rows])
if __name__=='__main__':
 for arg in sys.argv[1:]:
  p=Path(arg)
  if (p/'facades.field').exists():verify(p)
  else:compare(p)
