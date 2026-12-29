"""Read the finite-volume surface solution and whole 3D wind field.
Optional --npz path.npz writes NumPy arrays directly from their mapped buffers.
Run this in the project Python environment, or import state() in Blender.
"""
from __future__ import annotations
import json,csv,sys,argparse
from pathlib import Path
import numpy as np
def state(path):
 p=Path(path)
 if p.is_file():p=p.parent
 scene=json.loads((p/'conditions.json').read_text())
 if scene.get('format')!='UCL.Field.1':raise ValueError('Not a Field Lab state')
 g=scene['grid'];meta=scene['projection']
 a=g['ny'],g['nx'];k=g['nz'],*a
 b=g['h'],g['w']
 binary=p/'state.field'
 with open(binary,'rb')as f:
  if f.read(8)!=b'UCLFLD01':raise ValueError('Bad header')
 pos=8
 def read(dtype,shape):
  nonlocal pos
  n=np.memmap(binary,dtype=dtype,offset=pos,shape=shape,mode='r')
  pos+=n.nbytes
  return n
 top=read('<u2',(*b,5));mask=read('u1',k)
 v=read('<f4',(*k,4))
 panels=read('<f4',(*b,8));fabric=read('<f4',(*b,8));sky=read('<f4',b);day=read('<f4',(*b,4))
 if binary.stat().st_size!=pos:raise ValueError('Unexpected file length')
 ox,oy=meta['bottom_left_xy']
 def axis(i,dim,scale):
  return np.arange(g[dim],dtype='f8')*g[scale]+.5*g[scale]+i
 entries={'x':axis(ox,'nx','dx'),'y':axis(oy,'ny','dx'),'z':axis(0,'nz','dx'),
 'surface_x':axis(ox,'w','ds'),'surface_y':axis(oy,'h','ds'),
 'roof_cm':top[:,:,0],'tree_cm':top[:,:,1],'material':top[:,:,2],'base_cm':top[:,:,3],'clear_to_cm':top[:,:,4],
 'mask':mask,'v_xyz_ms':v[...,:3],'density_ratio':v[...,3],'T_C':fabric,'sky_view':sky}
 names=['direct','diffuse','shortwave','beam_fraction','surface_C','inside_flux','outside_flux','h_conv']
 for j,key in enumerate(names):entries[key]=panels[...,j]
 if scene['state']['day_progress']==scene['state']['day_intervals']:
  for j,key in enumerate(('beam_hours','effective_hours','daily_kWhm2','beam_kWhm2')):
   entries[key]=day[...,j]
 walls=scene.get('facades',{});count=int(walls.get('samples',0))
 if count:
  if not 0<count<=1_700_000 or walls['format']!='UCLWLL01':raise ValueError('Unsupported façade table')
  if not np.isclose(float(walls['step_m']),g['dx']*.5):raise ValueError('Wall spacing does not match the air field')
  binary=p/'facades.field'
  if binary.stat().st_size!=8+count*116:raise ValueError('Wrong wall data length')
  with open(binary,'rb')as f:
   if f.read(8)!=b'UCLWLL01':raise ValueError('Wrong wall table signature')
  pos=8
  geom=read('<f4',(count,8));sheet=read('<f4',(count,8));therm=read('<f4',(count,8))
  skyface=read('<f4',(count,));integral=read('<f4',(count,4))
  if pos!=binary.stat().st_size:raise ValueError('Unexpected wall file length')
  entries.update(wall_xyz=geom[:,:3],wall_angle=geom[:,3],wall_clearance_m=geom[:,4],
   wall_material=geom[:,5],wall_mesh_material=geom[:,6],wall_mesh=geom[:,7],
   wall_T_C=therm,wall_sky_view=skyface)
  for j,key in enumerate(names):entries['wall_'+key]=sheet[:,j]
  if 'beam_hours'in entries:
   for j,key in enumerate(('beam_hours','effective_hours','daily_kWhm2','beam_kWhm2')):
    entries['wall_'+key]=integral[:,j]
 return scene,entries
def verify(p,s,q):
 for k,v in q.items():
  if not np.all(np.isfinite(v)):raise ValueError('Non-finite sample '+k)
 g=s['grid']
 tol=.0001
 for key in ['sky_view','beam_fraction']:
  v=q[key];assert v.min()>=-tol and v.max()<=1+tol,key
 assert np.max(np.abs(q['direct']+q['diffuse']-q['shortwave']))<=tol
 if 'beam_hours'in q:
  assert q['beam_hours'].max()<=24.0001
  assert np.all(q['effective_hours']<=q['beam_hours']+tol)
  assert np.all(q['beam_kWhm2']<=q['daily_kWhm2']+tol)
 if 'wall_xyz'in q:
  w=q['wall_xyz'];r=q['wall_material']
  assert r.min()>=0 and r.max()<len(s['assembly']) and np.array_equal(r,np.round(r))
  assert np.max(np.abs(q['wall_direct']+q['wall_diffuse']-q['wall_shortwave']))<tol
  assert np.all((q['wall_sky_view']>=-tol)&(q['wall_sky_view']<.5+tol))
  assert np.all((q['wall_beam_fraction']>=-tol)&(q['wall_beam_fraction']<=1.+tol))
  assert np.all((q['wall_surface_C']>-85)&(q['wall_surface_C']<155))
  if 'wall_beam_hours'in q:
   assert np.all(q['wall_effective_hours']<=q['wall_beam_hours']+tol)
   assert q['wall_beam_hours'].max()<=24.+tol
   assert np.all(q['wall_beam_kWhm2']<=q['wall_daily_kWhm2']+tol)
  print(len(w),'external wall samples, temperature range',q['wall_surface_C'].min(),q['wall_surface_C'].max())
 mask=q['mask']==255
 assert np.all(q['v_xyz_ms'][mask]==0.)
 assert s['state']['alarms']==0,'Unstable state'
 assert np.min(q['density_ratio'][~mask])>0.
 jump=g['w']//g['nx'];assert jump==g['h']//g['ny']
 k=int(round(g['plane_centre_m']/g['dx']-.5))
 ids=q['material']
 assert ids.max()<len(s['assembly'])
 peak=0.;count=0;air=0
 columns={**dict(zip(['beam_Wm2','diffuse_Wm2','shortwave_Wm2','sky_fraction','surface_C','back_flux_Wm2','front_flux_Wm2','convection_Wm2K'],['direct','diffuse','shortwave','sky_view','surface_C','inside_flux','outside_flux','h_conv']))}
 expected=[]
 with open(Path(p)/'samples.csv',encoding='utf8') as f:
  for j,r in enumerate(csv.DictReader(f)):
   assert None not in r and None not in r.values(),('Wrong column count',j)
   y,x=divmod(j,g['nx']);u=jump*x+jump//2;v=jump*y+jump//2
   assert abs(float(r['x_m'])-q['x'][x])<tol
   assert abs(float(r['y_m'])-q['y'][y])<tol
   if not int(r['solid']):
    air+=1
    assert not mask[k,y,x]
    expected.append([float(r['vx_ms']),float(r['vy_ms']),float(r['vz_ms']),*q['v_xyz_ms'][k,y,x].tolist()])
   else:assert not r['vx_ms']
   if not j%211:
    for a,b in columns.items():peak=max(peak,abs(float(r[a])-float(q[b][v,u])))
    for b in range(8):peak=max(peak,abs(float(r[f'T{b+1}_C'])-float(q['T_C'][v,u,b])))
   count+=1
 vec=np.array(expected)
 delta=np.max(np.abs(vec[:,:3]-vec[:,3:]))
 assert peak<.0002 and delta<.00002
 assert count==g['nx']*g['ny']
 print('Checked',count,'CSV positions,',air,'air samples,',mask.sum(),'solid 3D cells. CSV/buffer max wind difference',delta,'surface probes',peak)
 print('Wind',q['v_xyz_ms'].shape,'surface balance',q['T_C'].shape,'sky fraction',q['sky_view'].mean())
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('folder',type=Path);parser.add_argument('--npz',type=Path)
 parser.add_argument('--skip-check',action='store_true')
 a=parser.parse_args();s,q=state(a.folder)
 if not a.skip_check:verify(a.folder,s,q)
 if a.npz:np.savez_compressed(a.npz,conditions_json=np.asarray(json.dumps(s,ensure_ascii=False)),**q)
if __name__=='__main__':main()
