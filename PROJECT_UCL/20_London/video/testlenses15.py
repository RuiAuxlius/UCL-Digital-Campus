"""Choose the vertical lens and clock using the live model, lights and traffic."""
from pathlib import Path
import refrain as A,sys,math,numpy as np,subprocess as sp
from blocking15 import J
D=A.D;P=D/'tests/Portrait15';P.mkdir(exist_ok=True);src=A.DATA
edit=A.read(A.STAGE/'edit.json');scenes=A.read(src/'inside.json')
stills={j['id']:J.triad(p[None])[0]for j,p in zip(scenes['shots'],np.fromfile(src/'bookmarks.ucl','<f4').reshape(-1,36)) if j['id']in (411,412,413,414,2431,2427,2439,2460)}
W=P/'source';W.mkdir(exist_ok=True)
for f in src.iterdir():
 if f.name.startswith('route')or f.name=='inside.json'or not f.is_file():continue
 z=W/f.name
 if not z.exists():z.symlink_to(f)
meta=A.read(src/'inside.json');meta['walks']=[]
frames=[];jobs=[];series=[]
def take(k,mm,weather=0,ev=.12,shift=(0,0,0,0,0),moment=0.,iron=1.,gate=1.,progress=.5,taps=1):
 shot=5400+len(frames)
 if k<5300:p=stills[k].copy()
 else:
  r=edit[k-5301]
  v=J.triad(np.fromfile(A.STAGE/r['file'],'<f4').reshape(-1,36))
  p=v[round((len(v)-1)*progress)].copy()
 p[:3]+=shift[:3];p[3:5]+=np.radians(shift[3:]);p[6:8]=[mm/10.125,mm/18.]
 name=f'cam{shot}.ucl';J.camera(p[None]).tofile(W/name)
 meta['walks'].append(dict(id=shot,frames=1,file=name,name=str(shot),length=0,jumps=0))
 jobs.append(dict(id=shot,first=1,last=1,seconds=moment,weather=weather,ev=ev,
                  iron=iron,gate=gate,baked=False,taps=taps,path=str(P/('%03d.png'%len(frames)))))
 frames.append([shot,k,list(p),weather,ev,moment])
for w,e in [(0,.08),(1,.06),(2,.31),(3,.61),(5,.24),(6,.27),(9,.19),(8,.174)]:
 take(5301,33,w,e,(0,0,.649,0,-2.9),.38)
for k,mm,ev,pan,t in [(411,17,.129,0,0),(2427,18,.074,0,-5),(2427,33,.114,16,0),(2439,18,.121,-2,0),(412,18,.13,0,0),(413,20,.096,0,0),(414,23,.13,0,0),(2431,29,.234,0,10)]:
 take(k,mm,0,ev,(0,0,0,pan,t),18.4)
for i in range(8):
 q=i%4;f=[24.,28.,29.,33.9][q]
 take(2460,f,3,.74,(.0,[.3,1.66,3.27,.92][q],[.0,.08,.39,.21][q],[1.,-7.,-16.,-3.4][q],2.),
      [91.5,94.93][i//4],float(i<4))
for k,mm,h,t in [(5302,27,.06,-1),(5302,30,.26,-4),(5304,29,.0,6.),(5304,26,.0,11),(5312,39,-1.72,-4),(5312,44,-.96,-5.5),(5313,41,-1.15,1),(5315,34,3.21,-1.8)]:
 take(k,mm,2 if k==5315 else 0,-.18 if k==5312 else .178,(0,0,0,h,t),6. if k<5310 else 34.,gate=0.)
J.save(W/'inside.json',meta);J.save(P/'test.json',jobs);J.save(P/'variants.json',frames)
sp.run([A.B/'London015','--portrait',W,A.B/'london015.metal','640',P/'test.json'],check=True)
for i in range(2):
 sp.run([A.FF,'-v','error','-y','-start_number',str(16*i),'-i',P/'%03d.png','-vf','scale=201:358,tile=4x4:nb_frames=16:padding=3:color=21242a','-q:v','2','-frames:v','1',P/f'panel{i}.jpg'],check=True)

