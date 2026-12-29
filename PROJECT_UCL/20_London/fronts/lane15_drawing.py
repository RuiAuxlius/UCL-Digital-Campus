"""Measured drawing sheets of the 015 inserts. Orthographic triangles only.
Petrie uses the published pair of door leaf widths, not a measured interior.
The Medical Sciences opening has been adjusted to fit the retained vault.
"""
from lane15_parts import g,D,colors,MATERIALS,Axis
import lane15_gate as gate, lane15_vault as v, petrie15_front as pe
from study import triangles
import south15_drawing as s, numpy as np, sys,json
from south15_drawing import rule,layer_title,txt,rect,badge,meter,line,dot,dim,arrow,INK,PAPER,SMOKE,GREY,WALK,RETURN,HAZE,MIST
from collections import defaultdict
def flat():
 parts=defaultdict(list);refs=defaultdict(list)
 for k in g.DATA:
  p,indices=triangles(k)
  assert np.all(np.isfinite(p)) and indices.min()>=0 and indices.max()<len(p),k
  parts[k[0]].append((p[indices],k[2],k[1]))
 for source,group,tag,o,r,f in g.REFS:
  refs[source].append((tag,np.array(o,'f4'),np.array(g.matrix(r),'f4').reshape(3,3)*f,group))
 def select(source=None,M=np.eye(3,dtype='f4'),t=np.zeros(3,'f4'),title=''):
  for p,mat,group in parts[source]:yield (p@M.T+t,mat,title or group)
  for sub,o,R,title2 in refs[source]:yield from select(sub,M@R,M@o+t,title2)
 return list(select())
def project(data,datum,extent,origin,scale,top=False,cut=None,filter=''):
 # Transform a world triangle to calibrated local u, v, z.
 # Elevations look toward +v. The drawing routine faces +X.
 a,b,c,A,B,C=extent
 unit=np.asarray([[datum.c,-datum.s,0],[datum.s,datum.c,0],[0,0,1]],'f4')
 shift=np.asarray([datum.x,datum.y,0],'f4')
 ink=[];t=[];glass=[];index=[]
 for p,mat,name in data:
  if filter and filter not in name:continue
  q=(p-shift)@unit
  q=q[(q.max(axis=1)>[a,b,c]).all(axis=1)&(q.min(axis=1)<[A,B,C]).all(axis=1)]
  if not len(q):continue
  typ=MATERIALS[mat]
  colour=np.asarray(list(bytes.fromhex(colors[mat])),'f4')
  amount={'paving':.398,'concrete':.591,'brickUnit':.773,'glass':.35,'window':.742}.get(typ,.843)
  index.append(np.full(len(q),len(t),'i4'))
  ink.append(tuple(np.round(amount*colour+(1-amount)*np.array([244,246,243])).astype('uint8')))
  glass.append(typ=='glass')
  if top:t.append(q)
  else:t.append(np.stack([-q[:,:,1],q[:,:,0],q[:,:,2]],axis=-1))
 bounds=(a,b,c,A,B,C) if top else(-B,a,c,-b,A,C)
 if cut==None:cut=(C if top else -b)+1.
 s.draw_crop(np.concatenate(t),np.concatenate(index),ink,glass,bounds,2 if top else 0,origin,scale,cut)
def header(title,caption,x):
 rect(0,0,1840,1220,PAPER)
 txt(58,57,title,44,INK,'hero')
 txt(x,57,caption,28,SMOKE,'regular')
 txt(1782,41,'UCL   /   BLOOMSBURY',16,INK,'mono','rm')
 txt(1782,74,'STUDY   015     •     GEOMETRY CHECK',13,SMOKE,'id','rm')
 rule(58,108,1782,108,INK,2)
def save(file,text):
 rule(58,1156,1782,1156,INK,1.2)
 txt(58,1185,text,14,SMOKE)
 txt(1782,1185,'© OpenStreetMap contributors   /   ODbL',13,SMOKE,'id','rm')
 d=D/'tests'/(file+'15');d.mkdir(exist_ok=True,parents=True)
 s.im.resize((1840,1220),s.Image.Resampling.LANCZOS).save(d/'sections.png')
 print(d.name,flush=True)
def malet():
 gate.entry();v.build();data=flat()
 header('Malet Place','Torrington Place to Medical Sciences',367)
 layer_title(58,152,'01','Torrington Place  /  gates open')
 layer_title(1186,152,'03','Medical Sciences  /  south face')
 rule(1151,147,1151,1118,HAZE)
 f=gate.FACE
 x=603;y=699;r=92
 project(data,f,[-5.36,-.955,-.02,4.44,1.93,5.18],(x,y),r)
 rule(65,y,1100,y,GREY)
 h=gate.HALF*r
 dim(x-h,x+h,203,f'{gate.HALF*2:.2f} m centres  /  fitted')
 dim(x-r*1.65,x+r*1.65,750,'3.30 m opening')
 dim(x+r*(gate.WEST-.425),x+r*(gate.WEST+.425),750,'0.85 m')
 for xp,word in [(x+r*gate.WEST,'West gate'),(x,'Central gates'),(x+r*gate.EAST,'East gate')]:
  txt(xp,784,word,14,SMOKE,'regular','mm')
 layer_title(58,838,'02','Plan at 1.10 m')
 ox=515;oy=1038;k=78
 project(data,f,[-5.34,-.434,-.049,4.385,2.08,1.245],(ox,oy),k,True,1.1)
 rule(107,oy+42,871,oy+42,HAZE)
 for u,caption,col in [(gate.WEST,'WEST',RETURN),(0,'NORTHBOUND',WALK)]:
  uu=ox+u*k
  rule(uu,oy+37,uu,oy-148,col,2.65)
  arrow((uu,oy-148),(0,-1),9,col)
  txt(uu,oy+70,caption,13,col,'mono','mm')
 rule(909,880,909,1092,HAZE)
 for i,t in enumerate(['The two large leaves','pivot into Malet Place.','The west gate also','stands open.']):txt(937,915+i*24,t,15,SMOKE)
 X=1482;Y=1064;R=50
 project(data,v.q,[-5.62,-1.277,-.61,5.52,1.184,16.847],(X,Y),R)
 rule(1186,Y+.5*R,1777,Y+.5*R,GREY)
 meter(1204,1112,R)
 txt(1778,1126,'4 PAIRS OF LIGHTS',13,SMOKE,'mono','rm')
 save('Malet','Opening dimensions follow AccessAble. The lamp centres and window positions come from photographs. Only the new masonry is shown at right.')
def petrie():
 pe.build();data=flat()
 header('Petrie Museum','Malet Place  /  street elevation and entrance',453)
 layer_title(58,151,'01','Seven bays facing the lane')
 x=447;y=841;r=74
 project(data,pe.p,[pe.A-.05,-3.26,-.04,pe.B+.071,1.12,8.832],(x,y),r)
 rule(58,y,1399,y,GREY)
 for i,(a,b)in enumerate(zip(pe.BAYS,pe.BAYS[1:])):
  X=x+r*.5*(a+b)
  badge(X,886,str(i+1))
  rule(x+a*r,850,x+a*r,886,HAZE)
 rule(x+r*pe.B,850,x+r*pe.B,886,HAZE)
 meter(79,924,61)
 txt(1376,942,'ROLLING GRILLES    /    PAINTED IRON    /    STOCK BRICK',13,SMOKE,'mono','rm')
 rule(1412,147,1412,972,HAZE)
 layer_title(1442,151,'02','Paired leaves')
 X=1614;Y=545;k=125
 project(data,pe.p,[-1.25,-.435,-.009,1.25,.647,3.003],(X,Y),k)
 dim(X-.69*k,X+.69*k,Y+21,'2 × 0.69 m')
 for i,t in enumerate(['Both leaves are shown open.','The step up from the paving','is taken up by two short ramps','behind the low stone wall.']):txt(1449,620+24*i,t,16,SMOKE)
 rule(1446,734,1778,734,HAZE)
 for i,c in enumerate(['Projecting sign','Handrail and cap','Drainage channel']):
  badge(1464,784+47*i,chr(65+i),RETURN)
  txt(1493,784+47*i,c,17,INK)
 for X,Y,tag in ((x+r*1.56,560,'A'),(x-24,778,'B'),(x+188,832,'C')):badge(X,Y,tag,RETURN)
 layer_title(58,1004,'03','Approach  /  horizontal cut at 1.15 m')
 X=901;Y=1051;k=46
 project(data,pe.p,[-5.207,-1.877,-.047,12.578,1.058,1.295],(X,Y),k,True,1.15)
 a=X+k*4.61;b=X+.211*k
 line([(a,Y+.756*k),(b,Y+.756*k),(b,Y-.68*k)],WALK,2.3)
 arrow((b,Y-.68*k),(0,-1),8,WALK)
 txt(169,1086,'Ramp from Anatomy Yard',17,SMOKE)
 txt(169,1116,'Museum entrance on the upper side of the plan',14,SMOKE)
 save('Petrie','The museum door widths follow AccessAble. Bay spacing and parapet heights are approximate. The cut isolates the street insert from the retained galleries.')
if __name__=='__main__':
 if sys.argv[-1]=='petrie':petrie()
 elif sys.argv[-1]=='malet':malet()
 else:
  import subprocess
  for sheet in ('malet','petrie'):subprocess.run([sys.executable,'-B',__file__,sheet],check=True)

