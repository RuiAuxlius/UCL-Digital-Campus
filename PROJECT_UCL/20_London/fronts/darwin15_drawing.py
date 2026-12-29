"""Darwin architectural study. Orthographic sections of the 015 meshes.
Run with the project Python. Does not load Blender or any reference image.
"""
from pathlib import Path
from functools import lru_cache
import json,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import darwin15 as model
from darwin15_walk import RAMP0,RAMP1
from darwin15_front import F0,F1,MIDDLE,FACADE,LENGTH,girth
from street15 import compile_routes
import study
D=model.D
T=D/'tests/Darwin15'
S=2
PAPER='#f8f8f5';INK='#162d37';SMOKE='#52666b';GREY='#859297';HAZE='#d4dcda';MIST='#e9edeb'
COLOURS={340:'#c34727',2438:'#007b75'}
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
def text(x,y,s,size=15,fill=INK,k='body',anchor='lm',edge=None):
 kwargs=dict(stroke_fill=PAPER,stroke_width=thick(edge))if edge else{}
 d.text(xy((x,y)),s,font=font(size,k),anchor=anchor,fill=fill,**kwargs)
def section(x,y,i,s):
 text(x,y,i,16,SMOKE,'mono')
 text(x+40,y,s,23,INK,'hero')
def leader(p,q,s,k='mm',colour=INK):
 x,y=p;u,v=q
 a=v+15 if v<y else v-15
 line([(x,y),(x,a),(u,a)],SMOKE,.83)
 dot(x,y,2.76,INK)
 text(u,v,s,14,colour,'body',k,2)
def arrow(p,vec,size=8,c=INK):
 a=np.asarray(vec,dtype='d');a/=np.linalg.norm(a)
 b=np.array([-a[1],a[0]]);v=np.array(p)
 d.polygon([xy(v+a*size),xy(v-a*size*.72+b*size*.68),xy(v-a*size*.72-b*size*.68)],fill=c)
def meter(x,y,unit,n=4):
 for j in range(4):
  l=x+j*unit*n/4;r=x+(j+1)*unit*n/4
  rect(l,y,r,y+3.8,INK if j%2==0 else GREY)
 for j in (0,1,2):text(x+unit*j*n*.5,y+18,'%.0f'%(n*j*.5)+(' m' if j==2 else ''),12,SMOKE,'id','mm')
def badge(p,n):
 x,y=p
 dot(x,y,12.7,PAPER)
 dot(x,y,10.7,INK)
 text(x,y-.4,str(n),12,PAPER,'mono','mm')
def marker(x,y,n,s,cam):
 badge((x,y),n)
 text(x+25,y,s,15)
 text(1022,y,'CAM  '+str(cam),13,SMOKE,'id','rm')
def bracket(x1,x2,y,title):
 rule(x1,y,x2,y,SMOKE,.82)
 for x in (x1,x2):rule(x,y-5,x,y+5,SMOKE)
 rect((x1+x2)*.5-119,y-11,(x1+x2)*.5+119,y+11,PAPER)
 text((x1+x2)*.5,y,title,14,SMOKE,'id','mm')
def mapdata():
 model.build()
 offset=np.array([model.X0,model.Y0,0.],dtype='f4')
 packets=study.packets(model.colors)
 geom=[(p.astype('f4')+offset,c[0]) for p,c in packets]
 del packets
 # Datum geometry for the retained imperial stair in the bottom-right section.
 model.g.DATA.clear();model.g.REFS.clear()
 sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus')]
 import eng_darwin as old
 old.stair()
 model.g.DATA={k:v for k,v in model.g.DATA.items()if k[2]!='screenBlue'}
 oldcol=dict(plasterWhite='eeeadc',teal='2a8077',terrazzo='d5c7af',opalGlow='fff4cf',carpetWarm='716457',
          brass='b39466',oakDark='624936',engLake='367d80',oakLight='bd9869',wallIvory='ece6d9',
          lead='434546',brushedMetal='b1afad',oakMid='94643d',steel='959da4')
 geom.extend((p.astype('f4'),c[0])for p,c in study.packets(oldcol))
 idx=np.repeat(np.arange(len(geom)),[len(p)for p,c in geom])
 tri=np.concatenate([p for p,c in geom])
 rgb=np.rint(np.stack([c for p,c in geom])**(1/2.2)*255)
 glass={tuple(bytes.fromhex(model.colors[k])) for k,kind in model.MATERIALS.items()if kind=='glass'}
 paving={tuple(bytes.fromhex(model.colors[k])) for k,kind in model.MATERIALS.items()if kind in ('terrazzo','paving')}
 clr=[]
 for c in rgb:
  a=.29 if tuple(c)in paving else .703 if c.mean()<145 else .663
  clr.append(None if tuple(c)in glass else tuple((c*a+(1-a)*np.array([248,248,245])).astype('uint8')))
 paths={}
 info=json.loads((D/'logs/UCL_014.json').read_text())
 for t,k,w,prior in compile_routes(info,[model]):
  keys=w['keys']
  paths[k]=np.column_stack([np.interp(np.arange(1,keys[-1]+1),keys,x)for x in w['positions'].T])
 return tri,idx,clr,paths

def clip(poly,j,x,s):
 out=[]
 p=poly[-1]
 for q in poly:
  if ((p[j]-x)*s>=0)!=((q[j]-x)*s>=0):
   out.append(p+(q-p)*((x-p[j])/(q[j]-p[j])))
  if (q[j]-x)*s>=0:out.append(q)
  p=q
 return out

def draw(data,axes,box,origin,scale,cut=True):
 tri,idx,clr,_=data
 x0,y0,z0,x1,y1,z1=box
 # Signed axis order specifies screen-right, up and toward the viewer.
 a,b,c=axes
 v=tri[:,:,np.abs(axes)-1]*np.sign(axes).astype('f4')
 lo=np.array([x0,y0,z0]);hi=np.array([x1,y1,z1])
 lower=v.min(axis=1);upper=v.max(axis=1)
 ok=np.all((lower<hi-1.e-6)&(upper>lo+1.e-6),axis=1)
 v=v[ok];idx=idx[ok];upper=upper[ok];lower=lower[ok]
 inside=np.all((lower>=lo)&(upper<=hi),axis=1)
 normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 area=np.abs(normal[:,2])*scale*scale*S*S
 visible=area>.083
 def screen(q):
  return (origin[0]+(q[0]-x0)*scale,origin[1]-(q[1]-y0)*scale)
 def proj(p):
  return screen((p[abs(a)-1]*int(np.sign(a)),p[abs(b)-1]*int(np.sign(b))))
 xyv=np.rint(((v[:,:,:2]-lo[:2])*[scale,-scale]+origin)*S).astype('i4')
 edges=[]
 for i in np.argsort(v[:,:,2].mean(axis=1),kind='stable'):
  color=clr[idx[i]]
  if inside[i]:
   if not visible[i] or color is None:continue
   d.polygon([tuple(x)for x in xyv[i]],fill=color)
   continue
  poly=v[i]
  for j in range(3):
   if len(poly)and lower[i,j]<lo[j]:poly=clip(poly,j,lo[j],1)
   if j!=2 and len(poly)and upper[i,j]>hi[j]:poly=clip(poly,j,hi[j],-1)
  if len(poly)<3:continue
  if upper[i,2]>=z1:
   poly=clip(poly,2,z1,-1)
   if cut:
    ends=[screen(q)for q in poly if abs(q[2]-z1)<.00001]
    if len(ends)==2:edges.append((ends,color is None))
  if len(poly)<3 or not visible[i]or color is None:continue
  d.polygon([xy(screen(q)) for q in poly],fill=color)
 for u,is_glass in edges:
  line(u,'#528391' if is_glass else '#213a40',.58 if is_glass else .86)
 return proj

def route(proj,points,k,indices,begin=False,end=False,w=2.85,spacing=1):
 colour=COLOURS[k]
 p=[proj(v)for v in points]
 line(p,PAPER,w+2.65)
 line(p,colour,w)
 for f in indices:
  i=round(f*(len(p)-1))
  a=np.array(p[min(len(p)-1,i+spacing)])-np.array(p[max(i-spacing,0)])
  if np.linalg.norm(a)>1.e-6:arrow(p[i],a,6.36,colour)
 if begin:dot(*p[0],4.1,PAPER,colour,1.95)
 if end:dot(*p[-1],4.1,PAPER,colour,1.95)

def run():
 T.mkdir(exist_ok=True,parents=True)
 data=mapdata()
 paths=data[3]
 text(58,57,'Darwin Building',45,INK,'hero')
 text(428,57,'Gower Street & Darwin Walk',33,SMOKE,'regular')
 text(1782,41,'UCL   /   BLOOMSBURY',16,INK,'mono','rm')
 text(1782,74,'STUDY   015     •     GEOMETRY CHECK',13,SMOKE,'id','rm')
 rule(58,108,1782,108,INK,2)
 section(58,149,'01','Gower Street elevation')
 section(1111,149,'02','The entrance on Darwin Walk')
 rule(1076,145,1076,1134,HAZE)
 for x,r in ((58,1044),(1111,1782)):rule(x,593,r,593,HAZE)

 # West facade, including its 21 bays and the recessed entrances. The adjoining
 # Roberts return and roof plant are outside this crop.
 sx=13.
 elev=draw(data,(1,3,-2),(120.55,-.145,64.381,195.816,21.56,67.804),(62.,498.),sx,False)
 bracket(62,62+LENGTH*sx,190,'21 bays   /   about 75 m')
 rule(61,496.6,1043,496.6,SMOKE,.95)
 for i in (0,1):
  q=FACADE.at(girth(8)-LENGTH*.5).p(0,.119,3.686) if not i else (MIDDLE,-67.1,2.53)
  leader(elev(q),((380,717)[i],535),('Charles Darwin plaque','Former entrance')[i])
 text(62,559,'Corfiato’s Portland stone frontage',15,SMOKE)
 text(1028,558,'CAM  2431',13,SMOKE,'id','rm')
 meter(779,548,sx,10)

 # Crop before the passage turns. Reverse X to look toward the old vestibule.
 east=draw(data,(-1,3,2),(-177.32,-.16,-61.684,-160.913,7.503,-46.137),(1115,498),40.3,False)
 rule(1115,492,1777,492,SMOKE,.92)
 for p,u,caption in [((172.46,-50.,2.618),1211,'Service door'),((170.618,-47.,.982),1377,'Ramp landing'),((model.STAIR,model.TOE,.422),1506,'Six steps'),((166.28,-47.,1.898),1692,'North wall')]:
  leader(east(p),(u,532),caption)
 text(1115,562,'The stair is offset from the doorway.',15,SMOKE)
 text(1775,562,'CAM  2422',13,SMOKE,'id','rm')
 meter(1497,552,40.3,4)

 section(58,636,'03','Two approaches to the foyer')
 section(1111,636,'04','From Darwin Walk to the split stair')
 for x,k,title in ((491,340,'Malet Place to B40'),(762,2438,'Ramp to split stair')):
  rule(x,636,x+34,636,COLOURS[k],3.5)
  arrow((x+28,636),(1,0),6.31,COLOURS[k])
  text(x+46,636,str(k),15,COLOURS[k],'mono')
  text(x+102,636,title,15,INK)

 # Shared datum, plan looking down. MPEB outline is context only.
 s=28.52
 box=(164.799,-58.332,-.267,199.34,-42.946,1.64)
 plan=draw(data,(1,2,3),box,(58,1115),s)
 xx=lambda x:plan((x,0,0))[0]
 yy=lambda y:plan((0,y,0))[1]
 rect(58,yy(-42.95),xx(166.26),yy(-46.79),MIST)
 rect(xx(171.455),yy(-42.95),1042,yy(-45.49),MIST)
 rule(xx(171.455),yy(-45.49),1042,yy(-45.49),GREY,.8)
 text(659,707,'M A L E T   P L A C E   E N G I N E E R I N G',14,SMOKE,'body','mm')
 north=np.array(json.loads((D.parent/'02_GIS/transform.json').read_text())['true_north_xy'])*[1,-1]
 end=np.array([987.,719.])+north*34
 rule(987,719,*end,SMOKE,1.31)
 arrow(end,north,6.22,SMOKE)
 text(942,689,'N',14,SMOKE,'mono','mm')
 text(140,704,'Darwin',12,SMOKE,'bold','mm',2)
 text(140,721,'Walk',12,SMOKE,'bold','mm',2)
 for k in (340,2438):
  p=paths[k]
  q=p[(p[:,1]<-42.989)&(p[:,1]>-58.303)&(p[:,2]>0)]
  if k==2438:q=q[q[:,1]>=-51.75]
  route(plan,q,k,([.147,.477,.827]if k==340 else [.105,.363,.669,.934]),begin=k==2438)
 rule(xx(191.446),yy(-45.012),xx(191.446),yy(-46.331),INK,.78)
 dot(xx(191.446),yy(-46.331),2.42,INK)
 for j,(x,y)in enumerate([
    (191.446,-45.012),(167.391,-47.27),(170.805,-52.926),
    (167.26,-54.85),(170.74,-55.657),(174.214,-54.706)],1):
  badge(plan((x,y,0)),j)
 # Blank rear laboratories give space for the plan key, outside the public path.
 rect(433,896,1044,1116,PAPER)
 rule(461,903,1026,903,HAZE)
 for j,(t,c) in enumerate([('Side ramp   1.34 m wide',2428),('Six risers and a central handrail',2435),
    ('Main doors   1.80 m clear',2423),('Reception window',2425),('Glazed entrance gates',2424),('Lift pair',2426)],1):
  marker(472,926+33.8*(j-1),j,t,c)
 rect(297,1079,431,1113,PAPER)
 meter(308,1085,s)
 text(62,1134,'Plan cut at +1.64 m. The two walks share the open doorway.',13,SMOKE)

 # Longitudinal section follows the camera in plan projection. Include existing
 # upper returns, middle descent, vestibule and B40 access at the lower datum.
 sec=draw(data,(2,3,1),(-62.112,-3.286,165.51,-43.381,5.319,169.323),(1115,1028),35.3)
 line340=paths[340]
 # Stop at the wall, before the basement route doubles back towards B40.
 ii=np.argmax(line340[:,1]<-62.05)
 trace=line340[:ii]
 trace=trace[trace[:,1]<=-43.437]
 route(sec,trace,340,[.14,.448,.696,.871],w=2.24)
 for y,z,x,s in [(-60.277,3.617,1181,'Upper landing'),(-55.649,1.763,1358,'Gates'),(-52.738,4.038,1490,'Canopy'),(-47.791,1.515,1641,'Handrail')]:
  leader(sec((0,y,z)),(x,690),s)
 leader(sec((0,-60.22,-1.012)),(1168,1069),'To B40')
 leader(sec((0,-54.171,.98)),(1401,1069),'Foyer   +0.98 m')
 leader(sec((0,-45.279,.016)),(1694,1069),'Walk   +0.02 m')
 meter(1121,1100,35.3)
 text(1777,1114,'Orange traces the eye level on walk 340.',14,SMOKE,'body','rm')
 rule(58,1156,1782,1156,INK,1.2)
 text(58,1185,'Orthographic views from the model. Levels refer to the campus datum. Ramp length, internal geometry and fixtures are approximate.',14,SMOKE)
 text(1782,1185,'© OpenStreetMap contributors   /   ODbL',13,SMOKE,'id','rm')
 output=T/'sections.png'
 im.resize((1840,1220),Image.Resampling.LANCZOS).save(output)
 print(output)
if __name__=='__main__':run()

