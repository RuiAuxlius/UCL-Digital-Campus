"""Rain and room perspective for the Bloomsbury edit.
Every component is synthesised here. No field recording, voice or
third-party sound effects. Distances are artistic mixing parameters.
"""
from pathlib import Path
import json,math,sys,os,subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,sosfilt,bessel
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
from performance import SR,D,db,rms,level,soft,add,shelf,hall
import imageio_ffmpeg
sys.path.insert(0,str(D.parent))
from reel import EDL
SR=int(SR);T=60.
rng=np.random.default_rng(2657)
R=rng.uniform
U=np.arange(round(T*SR),dtype='f')/SR
place=np.zeros((len(U),2),'f');close=place.copy();room=place.copy()
body=place.copy();FX={}
def t(d):return np.arange(round(d*SR),dtype='f')/SR
def stamp(k,at):FX.setdefault(k,[]).append(round(at,4))
def rand(n):return rng.standard_normal(n,dtype='f')
def tone(f,t,phase=0.):return np.sin(2*np.pi*f*t+phase)
def mix(p,q,x):return p+(q-p)*x
def srise(t,d):return soft(t/d)
def fall(t,d):return soft((d-t)/min(d*.139,.25))
def wind(n,b,r=2):
 x=shelf(rand(n),b,'bandpass',r)
 return x/max(rms(x),.0000001)
def curve(stamps):return np.interp(U,*zip(*stamps)).astype('f')
def bus(b,x,p,level0,time):
 p=np.asarray(p);angle=np.clip((p+1)*np.pi*.25,0,1)
 x=np.asarray(x,dtype='f')
 g=db(level0)*1.41421356
 st=np.column_stack((x*(g*np.cos(angle)),x*(g*np.sin(angle))))
 add(b,st,time)
def noise(b,d,range0,decay,atk,lv,p,when,shape=1.):
 u=t(d);a=wind(len(u),range0)
 env=srise(u,atk)**shape*np.exp(-u/decay)*fall(u,d)
 bus(b,a*env,p,lv,when)
def curve_bed(dst,knots,frequencies,avg,mod=.17):
 env=curve([(x,db(y))for x,y in knots])
 knot=np.arange(-1.,T+1,.61)
 wave=np.interp(U,knot,R(1-mod,1+mod,len(knot))).astype('f')
 common=wind(len(U),frequencies)
 for i in (0,1):
  breath=np.interp(U,knot,R(1-mod,1+mod,len(knot))).astype('f')
  dst[:,i]+=(.69*common+.716*wind(len(U),frequencies))*env*(.71*wave+.29*breath)*db(avg)
def water(at,scale,pan,g):
 # A changing radius gives a rising Minnaert-like ringing response.
 u=t(.189);freq=1385./scale
 ring=(tone(freq*(1.+.983*u),u)+.36*tone(2.213*freq*(1.+.57*u),u,.24))
 ring*=np.exp(-u*117/scale)*srise(u,.0011)
 burp=(tone(freq*.294*(1.+1.471*u),u)+.34*tone(freq*.678,u))
 burp*=np.exp(-u*61/scale)*srise(u,.002)
 hiss=wind(len(u),[746,9276])*np.exp(-u*382.2)
 bus(close,ring+.593*burp+.583*hiss,pan,g,at)
 # The water drop breaks into beads, followed by distant reflections.
 for j in range(rng.integers(2,5)):
  f=freq*R(1.19,2.856)
  env=tone(f*(1.+.317*u),u)*np.exp(-u*R(108.,243.))*srise(u,.00163)
  bus(close,env,pan+R(-.036,.056),g+R(-13.4,-7.33),at+R(.008,.054))
 stamp('pinned water',at)
def tyre(at,side,distance=7.,speed=8.75,amp=-35.5):
 u=t(6.3);z=(u-3.15);dx=z*speed;r=np.sqrt(distance**2+dx**2)
 gain=(distance/r)**1.33*srise(u,.842)*soft((6.29-u)/1.13)
 swish=(.86*wind(len(u),[336,1816])+.44*wind(len(u),[2457,6674])+.273*wind(len(u),[84,239]))
 # Retarded phase, a mechanical undertone and a second axle crossing water.
 p=side*dx/r*.818;w=u-r/342.
 f=R(63,103);engine=.486*tone(f,w)+.227*tone(2*f,w)+.163*tone(f*4,w)
 bus(body,(swish+engine)*gain,p,amp,at-3.15)
 for a in (0.,2.74/speed):
  noise(body,.59,[1842,9441],.168,.021,amp-3,side*(.219+a),at-.211+a)
 stamp('wet tyre pass',at)
def sole(at,pan,db0,inside=False):
 ankle=R(.89,1.153);u=t(.241);f=R(86,153)
 turn=.673*tone(f,u)*np.exp(-u*42.)+.352*tone(f*1.876,u)*np.exp(-u*68.)
 dust=wind(len(u),[92.,441.])*np.exp(-u*55.)
 stamp('footfall',at)
 target=room if inside else close
 bus(target,(turn+.656*dust)*srise(u,.002),pan,db0,at)
 noise(target,.173,[631.,3693.],.026,.004,db0-5.3,pan,at-.003)
 noise(target,.179,[173.,675.],.041,.017,db0-3.2,pan+.034,at+.063/ankle)
 if not inside:
  noise(target,.28,[1608.,7730.],.083,.022,db0-11.3,pan-.021,at+.053)
  for i in range(6):
   j=R(0.,.095);pos=int(SR*(at+j+.047));q=R(.8,1.3)
   bus(target,wind(1111,[926,5629])*np.exp(-t(1111/SR)*345)*.6,pan+R(-.082,.075),db0-11.*q,at+j+.053)
def steps(t0,count,pace,pan,gain,inside=False):
 x=t0
 for i in range(count):
  u=i/max(1.,count-1);s=math.sin(u*math.pi)
  sole(x,mix(*pan,u)+.026*(-1)**i,gain+R(-1.62,1.7)-5.16*(1-s),inside)
  x+=pace+R(-.029,.029)
def birds(at,p,n,amp):
 for j in range(n):
  u=t(R(.118,.244));q=u/u[-1];f=R(1793.,3287.)
  phase=u*f*(1.041+.133*np.sin(np.pi*q)-.067*q)+.061*np.sin(119*u)
  chirp=np.sin(2.*np.pi*phase)+.189*np.sin(4.*np.pi*phase)
  bus(body,chirp*np.maximum(0,np.sin(q*np.pi))**1.119,p,amp+R(-2.36,1.19),at)
  at+=R(.187,.284)
def impact(b,at,p,f0,rats,g,decay):
 u=t(1.1);a=np.zeros(len(u),'f')
 for f,strength in rats:
  a+=tone(f0*f,u,R(-2.,2.))*strength*np.exp(-u/(decay*R(.78,1.08)))
 bus(b,a*srise(u,.0014)*fall(u,1.1),p,g,at)
 noise(b,.194,[224.,4201.],.031,.002,g-7.4,p,at)
def turn(at,p,g):
 stamp('turn page',at)
 u=t(.649);q=soft(u/.416)
 env=np.sin(q*math.pi)**2*(.716+.192*np.sin(u*109.)+.113*np.sin(u*249.8))
 sheet=wind(len(u),[632,7179],3)
 bus(room,env*sheet,p+.223*q,g,at)
 for j in range(12):
  noise(room,.0851,[1221,8174],.011,.0006,g+R(-10.38,-1.416),p+R(.046,.29),at+R(.03,.382))
 noise(room,.227,[186,1451],.048,.0023,g+4.,p+.173,at+.411)
def locations():
 city=[(0,-11),(.8,-5),(3.91,-3),(4.41,4.),(7.43,4.),(8.9,2.),(12,-3),(16.3,-4),(18.5,-7),(23.1,-6),(27.9,-11),(32.7,-9),(33.415,-34),(43.72,-34),(44.6,1),(46.364,-3),(46.89,-47),(50.61,-44),(51.183,4.),(53.9,2),(55.14,-3),(59.3,-14),(60.,-31)]
 curve_bed(place,city,[44,292],-40.46,.22)
 curve_bed(place,city,[278,1073],-46.81,.28)
 leaves=[(0,-6),(2.,-1),(7.,-3),(12.7,-4),(16.,2),(19.231,1.),(22.,-6),(25.8,-9),(28.67,-1.),(31.6,2.318),(32.77,-2),(33.49,-38),(43.8,-38),(44.62,-5),(46.54,-7),(46.9,-37),(50.9,-31),(51.5,-4),(54.564,-7),(59.,-9),(60.,-26)]
 curve_bed(place,leaves,[626,2991],-48.73,.39)
 rain=[(0,4.),(1.,5.),(3.71,1.),(4.451,-3),(8.52,-4.),(12.388,-9.),(15.764,-6.),(16.887,-3),(19.64,-8),(23.388,-11),(27.,-16.),(32.8,-19),(33.36,-42),(44.05,-46),(44.611,-10),(46.37,-8),(46.75,-44),(50.683,-41),(51.28,-7),(54.61,-9),(59.3,-9),(60.,-31)]
 curve_bed(place,rain,[1132,9722],-47.56,.21)
 curve_bed(room,[(0,-45),(32.75,-32),(33.26,1.),(36.,1),(39.18,-2.),(40.1,1),(44.052,2.),(44.56,-31),(46.18,-36),(46.77,-1.7),(50.819,-2),(51.374,-29),(60.,-45)],[97,472],-46.5,.17)
 for at,h,p,g in [(.196,.736,.57,-37.6),(.756,1.443,-.136,-19.43),(.792,.857,-.066,-27.8),(1.834,1.063,.633,-31.37),(2.147,.81,-.573,-38.6),(3.146,.861,.461,-36.7),(4.269,.964,-.126,-29.43),(5.724,.79,.684,-38.61),(9.951,.786,-.516,-34.866),(17.14,.866,-.643,-35.81),(18.955,.962,.533,-38.3),(31.217,.754,.844,-40.73),(55.532,1.0,.47,-35.85),(58.69,.863,-.41,-38.26)]:water(at,h,p,g)
 for a,b,level0,n in [(.13,4.64,-49.82,36),(4.65,10.87,-54.29,22),(16.52,19.47,-48.51,27),(28.18,32.61,-50.5,29),(51.111,54.0,-54.14,22)]:
  for j in range(n):noise(close,R(.057,.116),[1347,11156],R(.009,.039),.0011,level0+R(-5.41,6.03),R(-1.,1.),R(a,b))
 for args in [(5.53,-1,6.79,8.43,-33.84),(8.481,1,7.4,7.76,-37.62),(44.515,-1,6.13,7.1,-41.3),(52.391,1,6.,8.384,-34.41)]:tyre(*args)
 for a,b,c,d,g,i in [
   (4.68,6,.563,(.662,-.853),-37.473,False),(7.702,9,.539,(-.101,.075),-27.66,False),(11.565,6,.552,(.748,.073),-37.71,False),(14.367,5,.621,(-.814,-.174),-35.97,False),(18.176,5,.59,(.483,.703),-37.16,False),(22.342,6,.509,(-.217,.412),-30.46,False),(24.226,4,.506,(.514,-.421),-34.42,False),(33.266,5,.592,(-.367,.773),-36.73,True),(39.81,4,.55,(.552,-.49),-35.71,True),(45.317,4,.494,(.661,.17),-37.69,False),(52.024,4,.519,(.392,-.492),-35.04,False)]:
   steps(a,b,c,d,g,i)
 birds(10.12,-.69,2,-45.57);birds(16.423,.53,3,-43.88)
 for j in range(18):noise(close,.108,[1807,4943],.03,.017,-57+R(-5.,5.),R(-.81,-.412),R(16.49,18.735))
 noise(close,1.644,[783,6243],.546,.385,-43.6,-.572,16.833)
 # Card cup on metal table, circling rims and opened umbrella cloth.
 impact(close,20.643,.26,346,[(1,1),(1.36,.31),(4.95,.194)],-37.9,.068)
 impact(close,21.014,.509,1613,[(1.,.72),(1.731,.348)],-43.46,.073)
 noise(body,1.113,[414,1642],.44,.45,-43.6,.19,24.278)
 noise(body,.77,[120,650],.375,.34,-47.43,.32,24.683)
 # A page in Donaldson, distant café glass in the Huntley and the house
 # briefly settling just as the theatre comes into view.
 turn(36.62,-.439,-43.79);turn(38.873,.448,-49.84)
 for j in (0,.082,.163):impact(room,42.754+j,.492,1228+R(-97,121),[(1,.89),(1.897,.442),(2.295,.294)],-43.08,.182)
 impact(room,43.639,-.319,401,[(1,.75),(1.371,.28),(3.778,.213)],-39.227,.072)
 noise(room,.682,[117,917],.32,.182,-47.813,-.623,46.791)
 target=place+body+close+room
 target+=.283*hall(room,2.7,.021,33)+.226*hall(close,1.461,.012,42)+.131*hall(body,1.286,.028,16)
 target*=soft(U/.271)[:,None]*soft((60.-U-.072)/1.023)[:,None]
 return target
def deliver():
 wav=locations()
 (D/'foley.json').write_text(json.dumps(FX,indent=1))
 rate,melody=wavfile.read(D/'music_float.wav')
 assert rate==SR and len(melody)==len(U)
 # Leave space around the first droplet. The music comes forward with
 # the first unobstructed view across the court.
 vol=curve([(0,-1.63),(4.53,-1.1),(7.29,-1.27),(11.938,.02),(14.331,.16),(18.716,.17),(23.968,.31),(29.85,.14),(36.,.032),(39.193,-.261),(44.416,-.29),(47.79,-.09),(50.689,-.46),(54.335,.252),(59.77,-1.0)])
 music=melody*(10.**(vol[:,None]*.05))
 side=curve([(0.,3.81),(2.,3.029),(4.,.1),(10.52,1.61),(15.,1.37),(21.67,1.87),(25.4,1.112),(29.716,1.2),(31.971,2.141),(34.512,.64),(42.,.986),(45.86,2.16),(48.,.49),(55.,1.81),(60.,1.239)])
 wav*=10.**(side[:,None]*.05)
 output=(music+wav)*db(.412)
 assert np.isfinite(output).all()
 peak=np.max(abs(resample_poly(output,4,1,axis=0)))
 volume=min(1.,db(-1.5)/peak);output*=volume
 for name,x in [('After the Shower',output),('Borrowed Light',melody*db(.43)),('Rain • ambience',wav)]:
  print(name,'RMS',round(level(rms(x)),2),'peak',round(level(np.abs(x).max()),2),flush=True)
  ff=imageio_ffmpeg.get_ffmpeg_exe();out=D/(name+'.wav')
  raw=np.ascontiguousarray(x,dtype='<f4').tobytes()
  subprocess.run([ff,'-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','pipe:0','-codec:a','pcm_s24le','-metadata','title='+name,'-y',str(out)],input=raw,check=True)
  if name.endswith('ambience'):continue
  subprocess.run([ff,'-v','error','-i',str(out),'-codec:a','aac','-b:a','288k','-metadata','title='+name,'-metadata','album=After the Shower · UCL Bloomsbury','-movflags','+faststart','-y',str(out.with_suffix('.m4a'))],check=True)
  subprocess.run([ff,'-hide_banner','-i',str(out),'-af','ebur128=peak=true','-f','null','-'],stderr=(D/(name+'.levels.log')).open('wb'),check=True)
 print('True peak ceiling',level(peak*volume))
if __name__=='__main__':deliver()

