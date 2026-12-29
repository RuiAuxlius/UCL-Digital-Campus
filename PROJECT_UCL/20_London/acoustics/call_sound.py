"""A sound edit for the three-dimensional theatre film.

Use the actual animation timing for felt and motor gestures. The individual
effects are authored here. No public recording or attempt to reproduce the
mechanics of the venue is involved. Lengths are sample-accurate.
"""
import math,json,sys
from pathlib import Path
from extract import D,W,tmp,read,write,np,file_hash
sys.path.insert(0,str(D/'score'))
from performance import db,rms,soft,shelf,SR
import pianola
SR=int(SR);N=42*SR
movie=read(D/'logs/Before_the_Call.json')
folder=tmp/'feature';folder.mkdir(parents=True,exist_ok=True)
where=W/'mix';where.mkdir(exist_ok=True)
def amp(x):return 20*math.log10(max(1.e-10,rms(x)))
def contact():
 events=read(D/'score/Before the Call.performance.json')
 part=[]
 for e in events:
  if e['unit']!='piano':continue
  lead=.0074 if e['n']>63 else .012
  start=e['beat']*pianola.Q+e['delay']-lead
  assert round(start*SR)==e['start_sample']
  part.append(dict(e,start=start))
 for i,notes,curve in pianola.tracks(part):
  for j,(t,d,v,p)in enumerate(sorted(notes)):
   # The hammer reaches the string at the maximum of the action.
   idx=np.argmin(np.abs(curve[:,0]-1-24*t))
   assert abs(curve[idx,0]-1-24*t)<.00001
   u=(curve[idx+5,0]-1)/24 # rest felt before the small rebound
   assert .1<u-t<.9
   yield i,round(t*SR),round(u*SR),v
class Foley:
 def __init__(self):
  self.rng=np.random.default_rng(569435)
  self.lanes={k:np.zeros(N,'f')for k in ('lift','grand','chair','stage')}
  self.events=[]
 def secs(self,len_s):return np.arange(round(SR*len_s),dtype='f')/SR
 def white(self,t):return self.rng.standard_normal(len(t),dtype='f')
 def band(self,t,f0,f1):
  a=shelf(self.white(t),[f0,f1],'bandpass')
  return a/max(rms(a),1e-8)
 def place(self,desk,t,x,level,mark=None):
  k=round(t*SR);n=min(len(x),N-k)
  y=x[:n]*db(level-amp(x[:n]))
  self.lanes[desk][k:k+n]+=y
  if mark:self.events.append(dict(desk=desk,sample=k,s=n,mark=mark,input_rms=level))
 def click(self,colour=.86,length=.134,rate=.033):
  t=self.secs(length)
  a=np.zeros(len(t),'f')
  for freq,wet,tau in [(112,.47,.74),(207,.56,1.),(483,.271,.63),(831,.123,.48),(1384,.076,.36),(2409,.065,.23)]:
   pitch=freq*colour*self.rng.uniform(.94,1.06)
   a+=wet*np.sin(pitch*(2*math.pi)*t)*np.exp(-t/(tau*rate))
  a+=.584*self.band(t,118*colour,2114*colour)*np.exp(-t/(rate*.47))
  a+=.086*self.band(t,1200,6361)*np.exp(-t/.0041)
  return a*soft(t/.00096)*soft((t[-1]-t)/.014)
 def lift(self):
  # The Blender control uses the descending minimum-jerk polynomial.
  a,b=movie['from_frame'],movie['to_frame']
  assert (a,b)==(121,312)
  seconds=(b-a)/24;t=self.secs(seconds+1/SR)
  u=np.arange(len(t),dtype='d')/(len(t)-1)
  z=movie['travel_m']*(1-u**3*(10-15*u+6*u*u))
  vel=movie['travel_m']/seconds*(30*u*u*(1-u)**2)
  assert abs(np.trapezoid(vel,dx=1/SR)-movie['travel_m'])<1.e-6
  w=(vel/vel.max()).astype('f')
  spin=2*np.pi*np.cumsum(32.51+17.25*w+1.21*np.sin((2*np.pi*.603)*t)*w,dtype='d')/SR
  rumble=self.band(t,39,122)*.52
  rotation=(np.sin(spin)*.295+np.sin(2*spin+.17)*.177+np.sin(3*spin+.34)*.047+np.sin(9*spin+.31)*.018).astype('f')
  box=self.band(t,110,329)*.074+self.band(t,184,214)*.097
  whisk=self.band(t,568,1482)*.022+self.band(t,2214,4816)*.009
  x=(rotation+box+rumble)*np.power(w,.52)+whisk*w
  under=(a-1)/24
  self.place('lift',under,x,-42.2,'low drive · tied to lift velocity')
  for j,(s,vol,scale)in enumerate([(-.049,-41.8,.766),(0.032,-49,.83),(seconds-.074,-46.1,.704),(seconds+.037,-50.6,1.07)]):
   self.place('lift',under+s,self.click(scale,.294,.065),vol,'settle '+str(j))
  for i,d in enumerate((.17,.43,.73,.96)):
   k=int(np.argmin(np.abs(z-(movie['travel_m']-d))))
   self.place('lift',under+k/SR,self.click(self.rng.uniform(.36,.73),.482,.102),-52.0+self.rng.uniform(-1,2),'board '+str(i))
  return dict(first=a,last=b,delta=round(float(z[0]-z[-1]),6),peak_ms=float(vel.max()),start_sample=(a-1)*2000,end_sample=(b-1)*2000)
 def keys(self):
  rows=[]
  for key,k,r,vel in contact():
   t=k/SR
   # On the keyboard insert the mechanical action is in the foreground.
   level=-58.8+11.5*math.exp(-.5*((t-37.35)/1.48)**2)+4.1*math.exp(-.5*((t-30.57)/1.03)**2)
   level+=12*math.log10(max(.5,vel/53))
   self.place('grand',t,self.click(.82+(key-60)*.003,.123,.021),level)
   self.place('grand',r/SR,self.click(1.22,.111,.018),level-5.4)
   rows.append([key,k,r,vel])
  assert len(rows)==movie['piano_attacks']==76
  return sorted(rows,key=lambda r:r[1])
 def air(self):
  # Distant unoccupied volume, low ventilation, the hollow tail of the riser.
  t=self.secs(42)
  for k,base in [('stage',-.4),('chair',.42)]:
   vent=(self.band(t,48,113)*.377+self.band(t,103,508)*.258+self.band(t,513,1405)*.041+self.band(t,2171,4196)*.009)
   vent*=.911+.093*np.sin(t*.516+base)+.031*np.sin(t*1.6+base*3)
   self.place(k,0,vent*soft(t/.24)*soft((42.-t)/1.42),-56.4,'air in the room')
  # Short fabric and cabinet cues, masked by the score except at the cuts.
  for desk,s,dur,f,dbv in [('chair',2.66,.5,421,-54.5),('lift',14.69,.47,606,-52.4),
    ('chair',17.9,.49,944,-52.9),('chair',32.91,.31,1343,-53.2),('stage',38.72,.47,339,-60.15)]:
   t=self.secs(dur)
   e=np.sin(t*math.pi/dur)**1.8
   noise=self.band(t,f*.4,f*2.8)+.17*self.band(t,f*2.9,6.2*f)
   self.place(desk,s,e*noise,dbv,'fabric')
  for t,desk,pitch in [(3.032,'chair',.61),(14.974,'lift',.913),(18.075,'chair',1.44),(32.929,'chair',1.13)]:
   self.place(desk,t,self.click(pitch,.364,.058),-52,'quiet contact')
 def run(self):
  travel=self.lift();keys=self.keys();self.air()
  stats={}
  for k,s in self.lanes.items():
   assert np.isfinite(s).all()and np.abs(s).max()<.5
   f=folder/(k+'.npy');np.save(f,s)
   stats[k]=dict(sha256=file_hash(f),rms=amp(s),peak=float(np.abs(s).max()))
  report=dict(source=movie['sha256'],rate=SR,frames=N,lift=travel,keys=keys,actions=self.events,tracks=stats)
  write(where/'cues.json',report)
  print(travel,stats,flush=True)
if __name__=='__main__':Foley().run()
