"""Compare two architectural editions with a byte-identical camera.
--old uses 015, --light-only uses the new lens on 015 geometry, and
the default uses the finished 016 lighting zones and Blender export.
"""
from views14 import get,poses,B,D,Path,argparse,sys,subprocess,hashlib,json,np
from PIL import Image
sys.path.insert(0,str(D/'tools'))
from pressure import wait_for_view
CORE=[2031,2035,918,900,2014,904,2003,2005,2007,902,915,
      45,713,714,821,823,1351,1303,1304,1305,1327,
      2080,2084,2088,2090,2051]
def sha(f):
 with f.open('rb')as v:return hashlib.file_digest(v,'sha256').hexdigest()
def show(opts):
 old=opts.old or opts.light_only
 key='015'if old else'016';num=''if opts.old else'016';name='optics'if opts.light_only else key
 root=B/('UCL_'+key)/'bloomsbury';latest=B/'UCL_016/bloomsbury'
 scene=get(root/'inside.json')
 assert scene['sha256']==get(D/('logs/UCL_'+key+'.json'))['sha256']
 ref=get(latest/'inside.json')
 assert ref['sha256']==get(D/'logs/UCL_016.json')['sha256']
 marks=poses(latest)
 ids=opts.ids or CORE+sorted(i for i in marks if 2600<=i<2700)
 dest=opts.dest.resolve();dest.mkdir(exist_ok=True,parents=True)
 w,q,t=opts.width,opts.samples,opts.weather
 src=B/('London'+num);shader=B/('london'+num+'.metal')
 tag=f'{name}-w{t}-{w}'
 data=dict(ids=ids,master=scene['sha256'],lens=ref['sha256'],native=sha(src),shader=sha(shader),
    lux=sha(root/'interiors.ucl'),cast=sha(root/'players3.ucl'),warm=q,width=w,weather=t)
 proof=dest/(tag+'-verified.json');hist=get(proof)if proof.is_file()else{}
 results=hist.get('images',{})if hist.get('settings')==data else {}
 def output(i):return dest/f'{name}-{i}-{t}.png'
 jobs=[]
 for i in ids:
  f=output(i)
  if f.is_file()and results.get(str(i),{}).get('picture')==sha(f):continue
  jobs.append(dict(label='venues'+str(i),pose=marks[i].tolist(),width=w,weather=t,preset=2,
             snapshot=True,still=True,exact=True,fixed=True,warm=q,frames=1,png=str(f)))
 step=5 if w>2000 else 32
 for j in range(0,len(jobs),step):
  wait_for_view();tasks=jobs[j:j+step];sheet=dest/f'{tag}-{j}.json'
  sheet.write_text(json.dumps(tasks,ensure_ascii=False))
  subprocess.run([src,'--pace',root,shader,str(w),sheet],check=True)
  for task in tasks:
   f=Path(task['png']);code=task['label'][6:]
   with Image.open(f)as im:
    assert im.size==(w,w*9//16)
    a=np.asarray(im.convert('L'))
    spread=np.quantile(a[::5,::5],[.01,.1,.5,.9,.99]).round(1).tolist()
    assert spread[4]-spread[0]>9 and a.std()>4.,(code,spread)
   results[code]=dict(path=f.name,picture=sha(f),light=spread,
       matrix=hashlib.sha256(marks[int(code)].tobytes()).hexdigest())
  proof.write_text(json.dumps(dict(settings=data,images=results),indent=1)+'\n')
 assert set(results)==set(map(str,ids))
 print('Inspected',tag,len(results),'frames',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('dest',type=Path);p.add_argument('ids',nargs='*',type=int)
 p.add_argument('--samples',type=int,default=4)
 p.add_argument('--weather',type=int,default=0)
 p.add_argument('--width',type=int,default=960)
 p.add_argument('--old',action='store_true');p.add_argument('--light-only',action='store_true')
 args=p.parse_args();assert args.width%16==0 and not(args.old and args.light_only)
 show(args)
