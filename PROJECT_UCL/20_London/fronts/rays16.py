"""Photographic plates / three public buildings, UCL_016.
Work at the dimensions of each published plate, not the film raster.
All marks in campus metres refer to 3D elements. No pixel or object warp.
The photographs helped construct the meshes. The residuals measure visual
correspondence, not out-of-sample accuracy or as-built dimensions.
"""
from pathlib import Path
import argparse, json, math, os
import numpy as np
from scipy.optimize import least_squares
import three16 as T
from three16 import D, L, R, src, read, sha, save
OUT=L/'Halls16'
DATA=OUT/'Resections.json'
STUDY=OUT/'Finder16.json'
BLEND=T.WORK/'Viewfinder.blend'
PUB=R/'Viewfinder.js'
PROFILES=T.references(False)
GRIDS={2601:(1199,1696),2005:(538,760),2014:(538,760),2643:(1000,666),2645:(640,480),2646:(1000,666),2698:(1004,1179),2696:(1400,933)}
CAM=read(L/'UCL_016.json')['cameras']
def matrix(a,b,c):
 # a measured from +X towards +Y, b positive pitch, c positive roll.
 f=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)])
 r=np.array([math.sin(a),-math.cos(a),0.])
 u=np.cross(r,f)
 return np.stack((r*math.cos(c)+u*math.sin(c),u*math.cos(c)-r*math.sin(c),-f),1)
def optics(eye,target,f,pp):
 x,y,z=np.array(target)-eye
 return np.array([*eye,math.atan2(y,x),math.atan2(z,math.hypot(x,y)),0,f,*pp])
def project(q,world):
 v=(np.array(world)-q[:3])@matrix(*q[3:6])
 assert v[:,2].max()<-.01
 return v[:,:2]*[-q[6],q[6]]/v[:,2,None]+q[7:9]
def summarise(e):
 return None if len(e)==0 else dict(n=len(e),rms=round(float(np.mean(e**2)**.5),3),max=round(float(e.max()),3),median=round(float(np.median(e)),3))
def image(path):
 from PIL import Image
 with Image.open(path) as f:wh=f.size
 return dict(ref=src(path),sha=sha(path),wh=wh)
def collect(n,title,description,k,lst,first=None,params=None,vary=None,pixtol=3.,sigma=None):
 sources=[PROFILES[g]for g in ([2005,2014]if k==2631 else [k])]
 photos=[dict(ref=p['path'],sha=p['sha'],wh=GRIDS[j])for j,p in zip(([2005,2014]if k==2631 else [k]),sources,strict=True)]
 for info in photos:
  f=R/info['ref']
  if f.exists():assert image(f)==info
 w=sum(p['wh'][0]for p in photos)
 h=photos[0]['wh'][1];assert all(p['wh'][1]==h for p in photos)
 assert len({p['venue']for p in sources})==1
 c=CAM[str(k)]
 group,xyz,mark,incl=zip(*lst,strict=True)
 uv=np.array(mark)
 used=np.array(incl,bool)
 if params is None:
  q0=optics(c['eye'],c['target'],c['lens']*w/36,(w*.5,h*.5))if first is None else np.array(first)
  if sigma is None:sigma=[.9,1.,.18,.22,.11,.04,w*.23,w*.03,h*.03]
  ii=np.array(vary)
  def cam(v):
   x=q0.copy();x[ii]+=v*np.array(sigma)[ii];return x
  def err(v):
   try: delta=project(cam(v),xyz)[used]-uv[used]
   except AssertionError:return np.full(2*used.sum()+len(v),1e4)
   return np.r_[delta.flatten()/pixtol,v]
  a=least_squares(err,np.zeros(len(ii)),bounds=(-3.,3.),loss='soft_l1',ftol=1.e-12,xtol=1.e-12)
  assert a.success
  q=cam(a.x)
 else:q=np.asarray(params)
 assert q[6]>w*.32
 pred=project(q,xyz);error=np.linalg.norm(pred-uv,axis=1)
 rows=[dict(name=g,xyz=p,observed=a,projected=b.round(4).tolist(),in_fit=i,delta=round(float(z),3)) for g,p,a,i,b,z in zip(group,xyz,mark,incl,pred,error,strict=True)]
 row=dict(id=2700+n,site=sources[0]['venue']+1,source=k,name=title,caption=description,photos=photos,credit=sources[-1]['credit'],url=sources[-1]['url'],
          size=[w,h],eye=q[:3].tolist(),basis=matrix(*q[3:6]).tolist(),focal_px=q[6],principal=q[7:9].tolist(),lens=q[6]*36/w,
          shift=[.5-q[7]/w,(q[8]-.5*h)/w],fit=summarise(error[used]),separate=summarise(error[~used]),markers=rows)
 return row
def street():
 s=read(R/'student16_refs.json')['calibration']
 a=-math.pi/2-s['yaw_from_negative_y']
 q=[*s['frame_metres'],a,0.,0.,s['pixel_focal_length'],*s['principal_px']]
 return collect(1,'戈登街立面','三开间立面决定透视。单独看折檐的七处转角。照片校正过竖线，相机通过移轴还原取景。',2601,
  [(r['landmark'],r['scene'],r['observed'],r['landmark']!='folded eaves') for r in s['marks']],params=q)
def forum():
 # NHA pages 4–5. No correction for binding or any page overlap.
 pts=[]
 for j,u in enumerate([300,396,508,603,700]):
  pts.append(('Pendant',(34.447+(4-j)*1.133,74.514,4.831),(u,133),True))
 for j,(u,v,t) in enumerate([(653,613,1002),(646,556,954),(640,515,916),(625,478,815),(618,455,785),(613,434,773)]):
  x=74.1-j*7.72/6-(1.28 if j>=3 else 0)
  z=.045+(j+1)*3.035/6
  pts.append(('Oak seat beside flight',(34.043,x+.027,z-.011),(u,v),j<3))
  pts.append(('Oak seat outer edge',(31.439,x+.027,z-.011),(t,v),False))
 pts.extend([
  ('Stone, bottom left',(38.305,74.112,.045),(338,658),True),
  ('Stone, bottom centre',(36.23,74.11,.045),(574,659),True),
  ('Stone, bottom right',(31.439,74.116,.045),(1002,658),True),
  ('Rail centre',(36.23,74.1,.045+.94),(573,563),False),
  ('Left return',(38.305,65.1,3.08),(437,419),False),
  ('Centre post',(36.23,65.1,3.08+.96),(565,371),False)])
 first=optics([36.037,81.966,1.603],[36.037,72.,1.603],720,[538.,488.])
 return collect(2,'大阶梯','建筑师手册相邻两页在书脊处拼读。灯、石阶和左侧座沿参与拟合。靠近扶手的上层木座进深和侧墙仍有差距。',2631,pts,first=first,
  vary=[0,1,2,3,6,7,8],sigma=[.6,1.25,.17,.09,.03,.02,155,18,109],pixtol=6.)
def jbr():
 import bentham16_survey as b
 checked=b.check()
 for j,(key,title,hint) in enumerate([('lift','上层平台','门框的分缝、楼层牌和按钮面板在三个不同的平面。扶手端部在靠近镜头的一侧。'),
   ('case','展柜与门套','从门廊透过两重门套对准展柜。保留玻璃和分层木框，展品是为模型新作的图案。'),
   ('terrace','露台拱窗','用中央两扇拱窗的窗台、拱顶和窗格对位。部分位置由横幅两边的框线推算。')]):
  d=checked[key]
  w,h=d['width'],d['height']
  p=collect(j+3,title,hint,d['camera'],[(m['item'],m['metres'],m['reference'],True) for m in d['controls']],
    params=optics(d['eye'],d['target'],d['lens_mm']*w/36,[w*.5,h*.5]))
  assert p['size']==[w,h] and abs(p['fit']['rms']-d['rms_px'])<.02
  yield p
def tickets():
 pts=[]
 def pick(tag,u,t,z,x,y,keep=True):
  pts.append((tag,(13.994-t,86.846-u,z),(x,y),keep))
 for u,h,l in zip([-1.595,-.414,.091,.914,1.352],[(35,395),(460,477),(585,502),(774,536),(845,548)],
                 [(28,1134),(468,1036),(594,1004),(791,953),(857,937)]):
  pick('Mullion head',u,.078,4.274,*h)
  pick('Mullion foot',u,.078,2.798,*l)
 for s,h,l,g in [(-1,(896,82),(934,1094),(914,542)),(1,(944,114),(984,1078),(962,553))]:
  pick('Box office top',1.472+s*.165,.415,5.8465,*h)
  pick('Box office foot',1.472+s*.165,.415,1.9195,*l)
  pick('Box office joint',1.472+s*.165,.421,4.002,*g,False)
 pick('Clock',-1.454,-1.322,3.698,103,688,False)
 pick('Headset',-.204,-.611,3.014,548,879,False)
 pick('Cornice',1.777,.282,4.329,925,532,False)
 pick('Counter',1.723,.276,2.746,904,962,False)
 return collect(6,'售票窗口','窗棂与粉色灯箱控制取景。墙钟和耳机在玻璃后方，偏差有助于判断台后进深。海报和节目单用本项目的演出设计。',2698,pts,
     vary=[0,1,2,3,4,5,6,7,8],pixtol=8.,sigma=[.71,.85,.24,.25,.13,.06,350,28,46])
def diagnostic(d):
 print(d['id'],d['name'],'rms',d['fit'],d['separate'])
 print('E',np.round(d['eye'],3),'F',np.round(-np.array(d['basis'])[:,2],4),'mm',round(d['lens'],3),'shift',np.round(d['shift'],4))
 for m in d['markers']:
  print(' +' if m['in_fit'] else ' -',m['name'],m['observed'],np.round(m['projected'],1),m['delta'])
def stalls():
 pts=[]
 def add(tag,p,u,v,use=True):pts.append((tag,p,(u,v),use))
 for i,(y,z,w,left,right,mx,my)in enumerate([(62.162,4.146,1.355,(844,345),(919,343),882,408),
    (66.965,3.247,1.347,(1116,380),(1208,376),1162,451),(69.521,2.775,1.483,(1359,397),None,0,0)]):
  x=-12.774+(.15 if i==1 else 0)
  for t,uv in [(-1,left),(1,right)]:
   if uv:add('Walnut casing',(x+.197,y+t*(w/2+.089),z+2.342),*uv)
  if mx:
   add('Brass push',(x+.109,y,z+1.141),mx,my)
   add('Exit sign',(x+.208,y,z+2.556),mx,my-70-(i*10),False)
 # rear sound desk, cantilever end, high door on the side of the circle
 for side,uv in [(1,(360,315)),(-1,(619,348))]:
  add('Sound desk',(-2.018+side*2.422,60.931,5.109),*uv)
 add('Sound screen',(-2.018,60.931,5.109),493,332,False)
 add('Upper exit light',(-12.566,59.121,10.74),943,100,False)
 add('Balcony end',(-10.363,67.195,7.109),1319,246,False)
 return collect(7,'池座与挑台','池座后部木门和调音台是主要参照。上层出口与挑台转角保留作复核。模型为全乐池演出，前两排移走，座位视线有变化。',2696,pts,
  vary=[0,1,2,3,4,5,6,7,8],pixtol=7.,sigma=[.21,.11,.023,.21,.075,.026,180,52,53])

# Additional, explicitly local reconstruction pass. Independent of the
# UCL_016 motion plates. The numbers are estimates in metres.
SC=[34.043,36.23,36.713,1.133,4.831]
BT=[0.,1.9195,5.8465,-1.454,3.698,-.204,0.,0.]
def local_solve(d,q0,dq,e0,de,include,move,tol,loss):
 rows=d['markers']
 pts=np.array([i['xyz']for i in rows])
 obs=np.array([i['observed']for i in rows])
 keep=np.array([j in include for j in range(len(rows))])
 pred0=np.r_[q0,e0]
 sig=np.r_[dq,de]
 def go(v):
  p=pred0+sig*v;xyz=move(pts.copy(),p[9:])
  return p,xyz,project(p[:9],xyz)
 def err(v):
  try:p,xyz,uv=go(v)
  except AssertionError:return np.full(2*keep.sum()+len(v),1e4)
  return np.r_[(uv-obs)[keep].ravel()/tol,v]
 result=least_squares(err,np.zeros_like(sig),loss=loss,bounds=(-3.,3.))
 assert result.success
 p,xyz,uv=go(result.x)
 pars=p[9:].round(4)
 xyz=move(pts.copy(),pars)
 # Compare old and revised datums under exactly the same camera.
 same_lens=project(p[:9],pts)
 delta=np.linalg.norm(same_lens-obs,axis=1)
 points=[(r['name'],a.tolist(),r['observed'],i in include) for i,(r,a)in enumerate(zip(rows,xyz,strict=True))]
 caption={2631:'把相邻两页拼读。依照灯距、木坐阶和扶手脚线调整三维构件。书脊存在局部裁切，靠近夹层的外沿仍有偏差。',
          2698:'对照同一台相机下的窗棂、粉色灯箱、挂钟和耳机。传递槽和窗台随桌面降低。原模型有柱子横在售票窗前，研究版将它移到侧墙转角，这个位置和台后进深仍为推算。'}[d['source']]
 out=collect(d['id']-2700,d['name'],caption,d['source'],points,params=p[:9])
 for marker,i,pt in zip(out['markers'],same_lens,pts,strict=True):
  marker.update(previous=i.round(4).tolist(),previous_xyz=pt.tolist())
 out.update(fabrication=pars.tolist(),previous_fit=summarise(delta[keep]),previous_separate=summarise(delta[~keep]))
 assert out['fit']['rms']<out['previous_fit']['rms']*.3
 return out
def student_form():
 # The unconstrained centre lay inside the parked glass leaf at y=84.632.
 # With a real lens we need space inside the automatic entrance doors.
 def move(x,m):
  a,c,l,s,z=m
  x[:5,0]=l+(2-np.arange(5))*s
  x[:5,2]=z
  x[np.isclose(x[:,0],34.043),0]=a
  x[np.isclose(x[:,0],36.23),0]=c
  return x
 return local_solve(forum(),optics([36.15,83.75,1.767],[36.15,72,1.767],830,[538.,487.]),
  [.72,.125,.184,.05,.0001,.0001,104,18,64],[34.98,35.92,36.648,1.014,5.095],
  [.136,.156,.2,.102,.19],[0,1,2,3,4,5,6,7,8,9,11,15,17,18,19,21,22],move,4.,'soft_l1')
def ticket_form():
 # Keep the lens in front of the stair lining. The site photograph shows
 # unobstructed glazing to the left. The end pier in this study is set
 # at the outer return of the counter. Its position is a hypothesis.
 def move(x,m):
  dt,z0,z1,wc,hc,hs,dh,dw=m
  x[:10:2,2]+=dh
  x[1:10:2,2]+=dw
  x[10:16,0]-=dt
  x[10:16,2]=z0+(x[10:16,2]-1.9195)*(z1-z0)/3.927
  x[16,1:]=[86.846-wc,hc];x[17,1]=86.846-hs
  x[17,2]+=dw
  x[18,2]+=dh;x[19,2]+=dw
  return x
 return local_solve(tickets(),optics([11.6,88.39,3.61],[14.,86.86,3.75],1045,[502.,598.]),
   [.52,.033,.18,.06,.102,.04,260,28,64],[0.,2.026,5.76,-1.016,3.71,.30,.035,-.055],
   [.036,.047,.035,.08,.09,.061,.025,.032],[*range(8),10,11,13,14,16,17],move,6.,'linear')
def reseat():
 # Set the view in a real row on the raked floor. Anonymous lamps constrain
 # the projected curve, without assuming the bulb count matches the image.
 a=stalls()
 pts=np.array([x['xyz']for x in a['markers']])
 obs=np.array([x['observed']for x in a['markers']])
 keep=np.array([x['in_fit']for x in a['markers']])
 arc=np.array([[617,33],[665,100],[686,124],[735,142],[763,161],[823,191],[862,202],[908,224],
               [941,229],[1013,240],[1051,244],[1091,248],[1132,249],[1178,250],[1218,251],[1268,247]])
 X=-2.018
 f=-np.array(a['basis'])[:,2]
 j=3.52
 def row(x):return 70.665-.828*j+.0212*(x-X)**2
 x=a['eye'][0]
 origin=np.r_[x,row(x),3.172+1.093-.157*(6.6-j),math.atan2(f[1],f[0]),math.asin(f[2]),.05,904.,668.,434.]
 scale=np.r_[1.042,.071,.044,.246,.071,.023,134.,105.,68.]
 def params(v):
  p=origin+v*scale
  p[1]=row(p[0])+v[1]*scale[1]
  return p
 u=np.linspace(3.113,-8.345,200)
 edge=np.stack([X+u,65.228+.026*u*u+.16,7.108+u*0],1)
 def delta(p):
  v=project(p,edge)
  t=v[1:]-v[:-1]
  q=arc[:,None,:]-v[None,:-1,:]
  x=np.clip((q*t).sum(2)/(t*t).sum(1),0.,1.)
  k=q-x[:,:,None]*t
  return k[np.arange(len(arc)),np.argmin((k*k).sum(2),1)]
 def loss(v):
  p=params(v)
  return np.r_[(project(p,pts)-obs)[keep].ravel()/15,delta(p).ravel()/27.,v]
 fit=least_squares(loss,np.zeros(9),bounds=(-2.3,2.3),loss='soft_l1',ftol=1e-11,max_nfev=320)
 assert fit.success
 p=params(fit.x)
 final=collect(7,a['name'],'取景点移到池座的坐姿视高，按木门、调音台和挑台的灯弧拟合。高位出口仍有偏差。全乐池演出时前两排移走。',2696,
    [(m['name'],m['xyz'],m['observed'],m['in_fit'])for m in a['markers']],params=p)
 final['circle_probe']=dict(method='Shortest image distance from light centres to the projected fascia. No bulb numbering inferred.',observed=arc.tolist(),
    residuals=delta(p).round(4).tolist(),n=len(arc),rms=round(float(np.sqrt(np.mean((delta(p)**2).sum(1)))),3))
 return final
def register(check):
 views=[street(),student_form(),*jbr(),ticket_form(),reseat()]
 for d in views:
  print(d['id'],d['name'],d['fit']['n'],d['fit']['rms'],d.get('fabrication',''))
 for d in views:
  assert np.linalg.det(d['basis'])>.99999
  assert d['fit']['rms']<30.0
  assert d['source'] in (2631,2698)or not d.get('fabrication')
 item=dict(source=read(L/'Inside16.json')['sha256'],units='Campus metres. Image coordinates in source pixels with +Y down. Photographs used as design evidence.',plates=views)
 save(DATA,json.dumps(item,ensure_ascii=False,indent=1)+'\n',check)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--check',action='store_true')
 o=p.parse_args();register(o.check)
