"""Paired native renders. Use the same raw Blender lens and transform twice."""
from pathlib import Path
import numpy as np, argparse,json,sys,subprocess,hashlib
D=Path(__file__).resolve().parents[1];B=D/'viewer/build'
def get(p):return json.loads(p.read_text())
def poses(folder):
 a=get(folder/'inside.json')['shots']
 x=np.fromfile(folder/'bookmarks.ucl','<f4').reshape(-1,36)
 assert len(a)==len(x) and np.isfinite(x).all()
 return {q['id']:pos for q,pos in zip(a,x)}
def shots():
 return [*range(2300,2309),*range(2320,2329),*range(2340,2349),*range(2360,2371)]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('tag')
 ap.add_argument('views',type=int,nargs='*')
 ap.add_argument('--old',action='store_true')
 ap.add_argument('--width',type=int,default=1152)
 ap.add_argument('--weather',type=int,default=0)
 ap.add_argument('--builtin',action='store_true')
 ap.add_argument('--out',type=Path)
 ap.add_argument('--samples',type=int,default=4)
 args=ap.parse_args()
 which='013' if args.old else '014'
 dst=(args.out or D/'tests'/('Rooms'+args.tag)).resolve();dst.mkdir(exist_ok=True,parents=True)
 cam=poses(B/'UCL_014'/'bloomsbury')
 src=B/('UCL_'+which)/'bloomsbury'
 width=args.width
 sel=args.views or shots()
 q=[dict(label=f'plate{i}',pose=cam[i].tolist(),width=width,weather=args.weather,preset=2,snapshot=True,
         still=True,exact=True,fixed=True,warm=args.samples,frames=1,png=str(dst/f'{which}-{i}.png'))for i in sel]
 tasks=dst/('jobs'+which+'.json')
 tasks.write_text(json.dumps(q,ensure_ascii=False))
 trial='' if args.builtin else 'Trial'
 args2=[str(B/('London'+trial)),'--pace',str(src),str(B/('london'+trial+'.metal')),str(width),str(tasks)]
 subprocess.run(args2,check=True)
 for job in q:
  file=Path(job['png'])
  from PIL import Image
  with Image.open(file)as im:assert im.size==(width,width*9//16),(job['label'],im.size)
  assert file.stat().st_size>2400,(file,file.stat().st_size)
 print('Examined',len(q),'bookmarks from',which,width,'pixels')
if __name__=='__main__':main()
