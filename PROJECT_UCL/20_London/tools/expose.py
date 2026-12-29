"""Run Cycles passes serially. Example: python tools/expose.py StageB 2 3
Intermediate negatives and individual SHA-256 manifests are keyed by --cut.
The verify pass never starts another scene. A failed exposure stops the batch.
"""
import sys,subprocess,time,hashlib,json,argparse,shlex,os
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
import reel
PY=sys.executable
FLAGS={
 1:'--fresh',
 2:'--radius 58 --guard 7 --bevel .004 --above-street',
 3:'--radius 107 --guard 12 --bevel .009',
 4:'--radius 114 --guard 11 --bevel .013',
 5:'--radius 89 --guard 11 --bevel .012',
 6:'--radius 67 --guard 9 --bevel .008',
 7:'--radius 81 --guard 12 --bevel .009',
 8:'--radius 47 --guard 10 --bevel .003 --above-street',
 9:'--radius 124 --guard 15 --bevel .011 --above-street',
 10:'--bevel .011',
 11:'--bevel .006',
 12:'--bevel .011',
 13:'--bevel .006',
 14:'--bevel .01',
 15:'--bevel .007',
 16:'--bevel .013',
 17:'--bevel .023',
}
def options(n):
 return shlex.split(FLAGS[n])+(['--hold-ripples','--crop-distant-motion']if n!=1 else [])
def expose(opt,number):
 plan=reel.EDL[number-1]
 v=opt.version
 name=f'logs/take{number}'+opt.suffix+'.log'
 cmd=[PY,'-u','photograph.py',v,str(number),'--cut',opt.cut]+options(number)
 if opt.recycle_mb:cmd+=['--recycle-mb',str(opt.recycle_mb)]
 if opt.kernels:cmd+=['--kernels',opt.kernels]
 if opt.accel:cmd+=['--accel',opt.accel]
 if opt.max_tex:cmd+=['--max-tex',str(opt.max_tex)]
 if opt.mip:cmd+=['--mip',str(opt.mip)]
 if opt.cpu:cmd.append('--cpu')
 if opt.tile:cmd+=['--tile',str(opt.tile)]
 if opt.compact:cmd.append('--compact')
 if opt.indexed:cmd.extend(['--zone',str(number)])
 if opt.width:cmd+=['--width',str(opt.width)]
 if opt.spp:
  if '--spp'in cmd:cmd[cmd.index('--spp')+1]=str(opt.spp)
  else:cmd+=['--spp',str(opt.spp)]
 if opt.no_shutter:cmd.append('--no-shutter')
 if opt.fresh and '--fresh'not in cmd:cmd+=['--fresh']
 if opt.fast_light and '--quality'not in cmd:cmd+=['--quality','1']
 if opt.to is not None:cmd+=['--to',str(opt.to)]
 print(time.strftime('%H:%M:%S'),number,plan['title'],' ',name,shlex.join(cmd[2:]),flush=True)
 if opt.show:return
 log=D/name
 with log.open('a',buffering=1)as f:
  print(time.strftime('%Y-%m-%d %H:%M:%S %Z'),shlex.join(cmd),file=f,flush=True)
  # Delimit cache lifetimes on unified memory devices while retaining the
  # complete camera interval for culling, interpolation and per-frame hashes.
  if opt.batch and opt.to:raise ValueError('Choose --batch or --to')
  if opt.mount or opt.store:
   prep=cmd+['--mount','store']
   print(time.strftime('%H:%M:%S'),'Set store',shlex.join(prep),file=f,flush=True)
   subprocess.run(prep,cwd=D,stdout=f,stderr=subprocess.STDOUT,check=True)
   if opt.store:return
   cmd+=['--mount','read']
  endframes=[0]
  if opt.batch:
   file=D/'tmp/cut'/opt.cut/f'{number:02d}'/'negative.json'
   found=json.loads(file.read_text())['frames']if file.exists()else{}
   a=next((j for j in range(plan['first'],plan['last']+1)if str(j) not in found),plan['first'])
   endframes=list(range(a+opt.batch-1,plan['last'],opt.batch))+[plan['last']]
  for stop in endframes:
   args=cmd+(['--to',str(stop)]if stop else[])
   if stop:print(time.strftime('%H:%M:%S'),'Exposure window through',stop,file=f,flush=True)
   for attempt in range(2+plan['last']-plan['first']):
    p=subprocess.run(args,cwd=D,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode==57 and opt.recycle_mb:
     print(time.strftime('%H:%M:%S'),'Reopen set with fresh Metal buffers',file=f,flush=True)
     continue
    if p.returncode!=0:raise SystemExit(f'{name} stopped, Blender exited with {p.returncode}')
    break
   else:raise RuntimeError('No progress after multiple restarts')
  subprocess.run([PY,'video/inspect_negative.py',str(number),'--cut',opt.cut]+(['--partial']if opt.to is not None else []),
     cwd=D,check=True,stdout=f,stderr=subprocess.STDOUT)
 print('Checked',number,time.strftime('%H:%M:%S'),flush=True)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('version');p.add_argument('shots',type=int,nargs='+')
 p.add_argument('--suffix',default='a');p.add_argument('--cut',default='rain')
 p.add_argument('--spp',type=int);p.add_argument('--fresh',action='store_true');p.add_argument('--fast-light',action='store_true')
 p.add_argument('--mount',action='store_true',help='Use a verified, reduced Blender render file for the complete moving shot')
 p.add_argument('--store',action='store_true',help='Assemble a reduced shot file and exit before rendering it')
 p.add_argument('--width',type=int,help='Width of the camera negative, 1920 by default')
 p.add_argument('--kernels',choices=('off','intersect','full'),help='Metal kernel optimisation, off avoids background compilation')
 p.add_argument('--mip',type=int,choices=(256,512,1024,2048))
 p.add_argument('--max-tex',type=int,choices=(256,512,1024,2048,4096,8192))
 p.add_argument('--accel',choices=('on','off','auto'))
 p.add_argument('--cpu',action='store_true')
 p.add_argument('--no-shutter',action='store_true')
 p.add_argument('--indexed',action='store_true',help='Load the shot envelope directly from a catalogued master')
 p.add_argument('--compact',action='store_true',help='Use a camera enclosure. Only for calibrated views.')
 p.add_argument('--tile',type=int)
 p.add_argument('--recycle-mb',type=int,default=0,help='Reopen a set between verified frames when physical memory charges exceed this soft limit (macOS)')
 p.add_argument('--batch',type=int,default=0,help='Release Metal buffers in a fresh Blender process after this many frames')
 p.add_argument('--show',action='store_true');p.add_argument('--to',type=int)
 a=p.parse_args()
 if a.recycle_mb and a.recycle_mb<1024:p.error('Set a memory limit in MB or use the default zero to disable it')
 if a.width and (a.width<240 or a.width%2 or a.width>8192):p.error('Use an even width in 240 to 8192')
 if a.to is not None and len(a.shots)>1:p.error('Use --to on one shot at a time')
 for n in a.shots:expose(a,n)
if __name__=='__main__':main()

