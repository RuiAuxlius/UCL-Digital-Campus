"""Reproduce the same raw Blender lens in both campus versions.
The full GPU renderer includes lighting, occlusion, weather and the street.
"""
from views14 import *
from lane_scout import angles,scene_list
from PIL import Image
def native(root,dest,width,tasks,candidate,tag):
 dest.mkdir(parents=True,exist_ok=True)
 jobs=dest/(tag+'.json')
 jobs.write_text(json.dumps(tasks,ensure_ascii=False))
 ident='015' if candidate else ''
 subprocess.run([B/('London'+ident),'--pace',root,B/('london'+ident+'.metal'),str(width),jobs],check=True)
 records=[]
 for task in tasks:
  p=Path(task['png'])
  with Image.open(p)as im:assert im.size==(width,width*9//16),p
  assert p.stat().st_size>2400
  records.append(dict(label=task['label'],file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 (dest/(tag+'-verified.json')).write_text(json.dumps(records,ensure_ascii=False,indent=1)+'\n')
 print(tag,'verified',len(records),'plates, width',width,flush=True)
def shoot(ids,dest,width,weather,new,samples,preview,street=False,gate=None):
 which='015' if new else '014';suffix='-'+which+'-w'+str(weather)
 site=B/('UCL_'+which)/'bloomsbury';dest=dest.resolve()
 master=get(D/'logs/UCL_015.json');source=get(site/'inside.json')
 assert source['sha256']==get(D/('logs/UCL_'+which+'.json'))['sha256']
 if street:
  tasks=scene_list(ids or range(len(angles)),dest,width,samples,weather)
  return native(site,dest,width,tasks,preview,'scout'+suffix)
 selected=ids or sorted(int(k)for t,v in master['street_studies'].items() if t.endswith('15') for k in v['installed_cameras'])
 cam=poses(B/'UCL_015/bloomsbury')
 tasks=[dict(label=f'south{i}',pose=cam[i].tolist(),width=width,weather=weather,preset=2,snapshot=True,
      still=True,exact=True,fixed=True,warm=samples,frames=1,png=str(dest/f'{which}-{i}.png'))for i in selected]
 if gate is not None:
  for t in tasks:t['gate']=gate
 return native(site,dest,width,tasks,preview,'plates'+suffix)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('dest',type=Path);p.add_argument('ids',type=int,nargs='*')
 p.add_argument('--width',type=int,default=896);p.add_argument('--samples',type=int,default=3)
 p.add_argument('--weather',type=int,default=0);p.add_argument('--preview',action='store_true')
 p.add_argument('--old',action='store_true');p.add_argument('--street',action='store_true')
 p.add_argument('--gate',type=float,help='Hinge time, 0 is closed and 1 is fully open')
 args=p.parse_args();assert args.width%16==0
 shoot(args.ids,args.dest,args.width,args.weather,not args.old,args.samples,args.preview,args.street,args.gate)

