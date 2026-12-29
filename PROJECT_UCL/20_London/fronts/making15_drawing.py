"""Diagnostic ground cut and sections of the actual 015 procedural geometry.
No reference photography, textures or user artwork required. Uses Pillow.
"""
from pathlib import Path
import re,sys,json
import numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import making15_check as check
from making15_parts import colors,DOWN,G,LOW,F1,MEZ,RAMP
from making15_lobby import S0,S1,XLOW,XHIGH,DECK
from making15_shop import MEZZ
from making15 import MATERIALS
from making15_check import D,T
PAPER='#f8f8f5';INK='#162d37';SMOKE='#52666b';GREY='#859297';HAZE='#d4dcda';MIST='#e9edeb'
TRAVEL={337:'#c34727',338:'#744f99',2511:'#007b75'}
TITLE='Malet Place'
S=2
im=Image.new('RGB',(1840*S,1220*S),PAPER)
d=ImageDraw.Draw(im)
def xy(p):return (round(p[0]*S),round(p[1]*S))
def thick(v):return max(1,round(v*S))
def line(points,fill=GREY,w=1):
 d.line([xy(p)for p in points],fill,width=thick(w),joint='curve')
def rule(x,y,u,v,fill=GREY,w=1):
 line([(x,y),(u,v)],fill,w)
def dot(x,y,r,fill=INK,outline=None,w=1):
 d.ellipse((xy((x-r,y-r)),xy((x+r,y+r))),fill=fill,outline=outline,width=thick(w))
def rect(x,y,X,Y,fill=HAZE):
 d.rectangle((xy((x,y)),xy((X,Y))),fill=fill)
@lru_cache(None)
def font(size,kind):
 root=Path('/System/Library/Fonts')
 name,idx={'hero':('HelveticaNeue.ttc',1),'body':('Avenir Next.ttc',5),'bold':('Avenir Next.ttc',2),
           'regular':('Avenir Next.ttc',7),'id':('Menlo.ttc',0),'mono':('Menlo.ttc',1)}[kind]
 try:return ImageFont.truetype(str(root/name),round(size*S),index=idx)
 except OSError:return ImageFont.truetype('DejaVuSans.ttf',round(size*S))
def txt(x,y,s,size=15,fill=INK,k='body',anchor='lm',edge=None):
 kwargs=dict(stroke_fill=PAPER,stroke_width=thick(edge))if edge else{}
 d.text(xy((x,y)),s,font=font(size,k),anchor=anchor,fill=fill,**kwargs)
def trim(p,a,b,keep=1):
 c=[]
 n=p[-1]
 for m in p:
  if (m[a]-b)*keep>=0:
   if (n[a]-b)*keep<0:c.append(n+(m-n)*((b-n[a])/(m[a]-n[a])))
   c.append(m)
  elif (n[a]-b)*keep>=0:c.append(n+(m-n)*((b-n[a])/(m[a]-n[a])))
  n=m
 return c
def cut_at(arr,a,b):
 prev=arr[-1];edge=[]
 for v in arr:
  if (prev[a]<=b)!=(v[a]<=b):edge.append(prev+(v-prev)*((b-prev[a])/(v[a]-prev[a])))
  prev=v
 return edge
def arrow(p,vec,size=8,c=INK):
 a=np.array(vec)/np.linalg.norm(vec)
 b=np.array([-a[1],a[0]])
 v=np.array(p)
 d.polygon([xy(v+a*size),xy(v-a*size*.72+b*size*.68),xy(v-a*size*.72-b*size*.68)],fill=c)
def draw_crop(t,id,clr,glass,box,depth,origin,scale,cut):
 # Orthographic cut from right, or top cut through the ground level.
 lo=np.array(box[:3]);hi=np.array(box[3:]);axis=(0,1)if depth==2 else(1,2)
 m=(t.max(axis=1)>lo+1.e-6).all(axis=1)&(t.min(axis=1)<hi-1.e-6).all(axis=1)
 v=t[m];i=id[m]
 if depth==2:
  drop=np.where((v[:,:,0].mean(axis=1)>3.822)&(v[:,:,1].mean(axis=1)>DOWN),G-LOW,0.)
  limits=cut-drop
 else:limits=np.full(len(v),cut)
 sel=v[:,:,depth].min(axis=1)<=limits
 v=v[sel];i=i[sel];limits=limits[sel]
 lo3=v.min(axis=1);hi3=v.max(axis=1)
 inside=(lo3>lo).all(axis=1)&(hi3<hi).all(axis=1)&(hi3[:,depth]<limits)
 projected=(v[:,:,axis]-[0.,0.])*[scale,-scale]+origin
 normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 face=np.abs(normal[:,depth])>1./(scale*S)**2*.048
 def project(a):
  return origin[0]+scale*a[axis[0]],origin[1]-scale*a[axis[1]]
 def crop(a):
  arr=v[a]
  for ax in range(3):
   if (hi3[a,ax]>hi[ax])and len(arr):arr=trim(arr,ax,hi[ax],-1)
   if (lo3[a,ax]<lo[ax])and len(arr):arr=trim(arr,ax,lo[ax],1)
  return arr
 lines=[]
 for a in np.argsort(v[:,:,depth].mean(axis=1)):
  if (not face[a] or glass[i[a]])and inside[a]:continue
  if inside[a]:
   q=projected[a]
  else:
   p=crop(a)
   if len(p)<3:continue
   if hi3[a,depth]>=limits[a]:
    edge=cut_at(p,depth,limits[a])
    if len(edge)==2:
     lines.append((list(map(project,edge)),glass[i[a]]))
    p=trim(p,depth,limits[a],-1)
   if not face[a]or len(p)<3 or glass[i[a]]:continue
   q=list(map(project,p))
  color=clr[i[a]]
  sq=[xy(p)for p in q]
  d.polygon(sq,fill=color)
 for p,gl in lines:
  line(p,'#729ca7' if gl else '#23383c',.71 if gl else .92)
 return project
def badge(x,y,n,c=INK):
 dot(x,y,12.9,PAPER)
 dot(x,y,10.8,c)
 txt(x,y-.35,str(n),12,PAPER,'mono','mm')
def layer_title(x,y,k,s):
 txt(x,y,k,16,SMOKE,'mono')
 txt(x+40,y,s,23,INK,'hero')
def meter(x,y,s):
 for j in range(4):rect(x+j*s,y,x+(j+1)*s,y+4,INK if j%2==0 else GREY)
 for j,text in ((0,'0'),(2,'2'),(4,'4 m')):txt(x+j*s,y+19,text,12,SMOKE,'id','mm')
def leader(x,y,u,v,caption,ox=0,align='mm',number=None):
 line([(x,y),(x,v+18 if v<y else v-17),(u,v+18 if v<y else v-17)],SMOKE,.8)
 dot(x,y,2.9,INK)
 if number:badge(u-19+ox,v,number)
 txt(u+ox,v,caption,14,INK,'body',align,2)
def run():
 check.scene.build()
 tri,sid,mats,labels=check.flatten()
 paths,_=check.collect(json.loads((D/'logs/UCL_014.json').read_text()))
 rgb=np.array([list(bytes.fromhex(colors[k]))for k in mats])
 clr=np.clip(.636*rgb+.364*np.array([247,248,243]),0,255).astype('uint8')
 for i,m in enumerate(mats):
  if m in ('mk15Studio','mk15Screed','mk15Screed2','mk15Screed3','mk15Landing','mk15Poured','mk15Gravel','mk15Grey'):
   clr[i]=(.287*rgb[i]+.713*np.array([247,248,243])).astype('uint8')
 clr=[tuple(c)for c in clr]
 transparent=[MATERIALS[m]=='glass' for m in mats]
 txt(58,57,TITLE,45,INK,'hero')
 txt(337,57,'Engineering & the Institute of Making',33,SMOKE,'regular')
 txt(1782,41,'UCL   /   BLOOMSBURY',16,INK,'mono','rm')
 txt(1782,74,'STUDY   015     •     GEOMETRY CHECK',13,SMOKE,'id','rm')
 rule(58,108,1782,108,INK,2)
 layer_title(58,149,'01','The two street entrances')
 layer_title(816,149,'02','From the Materials Library to the workshop')
 rule(775,145,775,1134,HAZE)
 # Plan and two sections share model coordinates, but use different print scales.
 plan=draw_crop(tri,sid,clr,transparent,[-6.111,-2.79,-.752,13.868,25.534,1.119],
                2,(285.,946.),29.03,1.079)
 # Reserve the adjoining core (outside this reconstruction) for a printed
 # elevation taken from the same model, looking in from Malet Place.
 rect(105,202,392,728,MIST)
 rect(117,214,381,716,PAPER)
 txt(135,245,'East elevation',18,INK,'bold')
 txt(135,270,'View from Malet Place',14,SMOKE,'body')
 street=(tri[:,:,1].min(axis=1)<3.686)&(tri[:,:,1].max(axis=1)>-2.572)
 v=tri[street][:,:,[1,0,2]]*[-1.,1.,1.]
 elev=draw_crop(v,sid[street],clr,transparent,[-3.616,-14.356,-.075,2.592,13.875,35.676],0,(251.,581.),8.08,2.571)
 leader(*elev((.0,.0,.39)),199,614,'Engineering')
 leader(*elev((.0,9.135,.55)),325,614,'Making')
 txt(135,658,'Slatted blade above the library,',13,SMOKE)
 txt(135,679,'glass stair next to Roberts.',13,SMOKE)
 # Draw active walk paths above the ground cut, including the rise and return.
 for k in (338,337,2511):
  pts=paths[k].copy()
  if k==338:pts[:,0]-=np.clip((pts[:,1]+1.01)*.275,.0,.224)
  q=[plan(p)for p in pts]
  line(q,PAPER,6.35);line(q,TRAVEL[k],3.27)
  for j in ([.21,.56,.83]if k!=2511 else[.119,.453,.809,.921]):
   i=round(j*(len(pts)-1));p=pts[i];a=pts[i+4]-pts[i-4]
   arrow(plan(p),(a[0],-a[1]),7.48,TRAVEL[k])
  for i in (0,-1):dot(*q[i],4.6,PAPER,TRAVEL[k],2.2)
 # Separate the two overlaid centre lines at the same gate for legibility.
 for x,y,j in [(-4.562,4.163,1),(1.921,2.547,2),(10.994,5.891,3),(6.694,2.917,4),
               (5.221,11.353,5),(4.859,15.311,6),(12.774,17.617,7),(8.299,21.985,8)]:
  badge(*plan((x,y)),j)
 for x,y,label in ((-1.81,-.378,'Engineering'),(10.643,-.578,'Making')):
  u,v=plan((x,y));txt(u,v,label,13,INK,'bold','mm',2)
 rule(58,1044,73,1044,SMOKE,1.5)
 arrow((63,1044),(-1.,0.),4.,SMOKE)
 txt(76,1044,'Roberts',14,SMOKE,'body')
 txt(656,1044,'Science Library',14,SMOKE,'body','rm')
 rule(664,1044,679,1044,SMOKE,1.5)
 arrow((676,1044),(1.,0.),4.,SMOKE)
 txt(358,1044,'M A L E T   P L A C E',14,INK,'bold','mm')
 meter(65,1104,29.03)
 txt(682,1112,'Opposing paths through the same gate are offset for clarity.',13,SMOKE,'body','rm')
 # Long section through the four steps and exposed crane.
 sec=draw_crop(tri,sid,clr,transparent,[3.869,-.223,-.835,7.643,25.595,4.818],
                0,(837.,437.),35.41,7.597)
 for a,b in [(.1,DOWN),(DOWN+1.101,25.339)]:
  pts=paths[337];pts=pts[(pts[:,1]>a)&(pts[:,1]<b)]
  line([sec(p)for p in pts],PAPER,4.82)
  line([sec(p)for p in pts],TRAVEL[337],2.02)
 line([sec((0,DOWN,G+1.63)),sec((0,DOWN+1.108,LOW+1.63))],TRAVEL[337],2.02)
 for y in (2.251,8.117,16.103):
  arrow(sec((0,y,(LOW if y>DOWN else G)+1.63)),(1.,0.),6.,TRAVEL[337])
 for y,z,name,x in [(3.208,2.711,'Phial cabinets',947),(10.948,3.162,'10 t bridge crane',1220),
                     (16.009,4.201,'Suspended strips',1409),(23.511,2.448,'Mezzanine',1667)]:
  leader(*sec((0,y,z)),x,223,name)
 for y,z,name,x in [(3.758,G,'Library   +0.03 m',963),(11.144,LOW+.226,'Four risers',1220),
                     (15.762,LOW,'Work floor   −0.62 m',1419),(22.917,LOW+.863,'Wet and hot benches',1658)]:
  leader(*sec((0,y,z)),x,502,name)
 txt(837,554,'The orange line follows the projected camera height along walk 337.',15,SMOKE)
 meter(1622,546,35.41)
 rule(816,597,1782,597,HAZE)
 layer_title(816,638,'03','Engineering stair')
 stair=draw_crop(tri,sid,clr,transparent,[1.312,-2.527,-.145,3.093,7.525,8.413],
                 0,(929.,1054.),39.88,XLOW)
 for v in (((S1+.097,RAMP+1.63),(S0+.111,DECK+1.63)),((S0-.101,DECK+1.63),(S1-.128,F1+1.63))):
  p,q=[stair((0.,a,b))for a,b in v]
  line([p,q],PAPER,4.21)
  line([p,q],TRAVEL[2511],2.41)
  arrow(.5*(np.array(p)+np.array(q)),np.array(q)-np.array(p),6.75,TRAVEL[2511])
 txt(827,698,'Two flights with a turn at the street window',14,SMOKE)
 rule(*stair((0,S0+.111,DECK+1.63)),*stair((0,S0-.101,DECK+1.63)),TRAVEL[2511],2.1)
 for x,y,t in [(859,861,'L1'),(859,955,'½'),(859,1048,'G')]:
  txt(x,y,t,13,INK,'mono')
  rule(x+26,y,915,y,SMOKE,.87)
 meter(828,1102,39.88)
 txt(1237,1111,'East glazing on left',13,SMOKE,'body','rm')
 rule(1288,635,1288,1134,HAZE)
 layer_title(1324,638,'04','Walks and key')
 for j,(n,t)in enumerate([(337,'Materials Library to the worktables'),(338,'Gates to the roller entrance'),(2511,'Entrance to level one')]):
  y=694+j*39
  rule(1326,y,1357,y,TRAVEL[n],3.8)
  arrow((1351,y),(1.,0.),6.6,TRAVEL[n])
  txt(1378,y,str(n),15,TRAVEL[n],'mono')
  txt(1439,y,t,15,INK)
 rule(1324,808,1782,808,HAZE)
 for j,(name,cam)in enumerate([('Lift alcove','2448'),('Stair and blue return wall','2446'),('Oak cases and rolling ladder','2453'),
    ('Glass phial bank','2454'),('Lift beside the lower workshop','2455'),('Lathe and bandsaw','2457'),
    ('Mezzanine stair and electronics','2459'),('Rear workbench','2456')]):
  y=846+j*38
  badge(1337,y,j+1)
  txt(1363,y,name,15,INK)
  txt(1781,y,'CAM  '+cam,13,SMOKE,'id','rm')
 rule(58,1156,1782,1156,INK,1.2)
 txt(58,1185,'Study sections extracted from the model. Internal levels and movable fittings are approximate. Levels refer to the campus datum.',14,SMOKE)
 txt(1782,1185,'© OpenStreetMap contributors   /   ODbL',13,SMOKE,'id','rm')
 im.resize((1840,1220),Image.Resampling.LANCZOS).save(T/'sections.png')
if __name__=='__main__':run()

