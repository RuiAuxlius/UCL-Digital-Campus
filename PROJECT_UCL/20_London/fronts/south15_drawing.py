"""South Gate evidence plate. Same section conventions as making15_drawing.
Uses the actual 015 insert. The front elevation rotates the two instances to
the shut pose for inspection; the plan and section use the walkthrough pose.
No images, screenshot planes, Blender, GPU or monolithic scene required.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import sys,json,numpy as np
import south15 as site
from south15_parts import D,g,colors,X,Y,MATERIALS
from study import triangles
from street15 import compile_routes
T=D/'tests/South15'
WALK='#c34727'
RETURN='#007b75'
# Common paper, typography and clipped triangle drawing adapted from the
# Making 015 sheet; keep the build independent of other frontage scripts.
PAPER='#f8f8f5';INK='#162d37';SMOKE='#52666b';GREY='#859297';HAZE='#d4dcda';MIST='#e9edeb'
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
 limits=np.full(len(v),cut)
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

def flatten(closed=False):
 chunks=[];inks=[]
 refs={name:(xyz,ang) for src,group,name,xyz,ang,scale in g.REFS}
 for key in g.DATA:
  tag,group,mat,_,_=key
  if group.startswith('176 South Gate / 13')or (tag and tag.startswith('SG15 screen')):continue
  if closed and group.startswith('176 South Gate / 01'):continue
  p,idx=triangles(key)
  if tag:
   xyz,a=refs[tag]
   M=np.array(g.matrix(0. if closed else a),dtype='f4').reshape(3,3)
   p=p@M.T+np.asarray(xyz,'f4')
  tri=p[idx]
  if closed:
   lo=tri.min(axis=1);hi=tri.max(axis=1)
   pick=(lo[:,2]<5.2)&(hi[:,2]>-.12)&(lo[:,1]<.82)&(hi[:,1]>-.291)&(hi[:,0]>-2.45)&(lo[:,0]<2.45)
   tri=tri[pick]
   if not len(tri):continue
  chunks.append(tri)
  col=np.array(list(bytes.fromhex(colors[mat])))
  amt=(.79 if closed else .612)if MATERIALS[mat] not in ('paving','concrete')else .412
  inks.append(tuple(np.round(amt*col+(1-amt)*np.array([246,247,242])).astype('uint8')))
 return np.concatenate(chunks),np.repeat(np.arange(len(chunks)),[len(a)for a in chunks]),inks,[False]*len(inks)

def dim(left,right,y,text,c=SMOKE):
 rule(left,y,right,y,c,.9)
 for x in (left,right):
  rule(x,y-6,x,y+6,c,1.1);rule(x-3,y+3,x+3,y-3,c,1.)
 txt(.5*(left+right),y-1,text,13,c,'mono','mm',4)

def render():
 T.mkdir(parents=True,exist_ok=True)
 site.build()
 records=json.loads((D/'logs/UCL_014.json').read_text())
 ways={}
 for label,key,w,prior in compile_routes(records,[site]):
  ways[key]=np.asarray(w['positions'])-[X,Y,0.]
 txt(58,57,'South Gate',45,INK,'hero')
 txt(363,57,'Gower Street to South Quad',33,SMOKE,'regular')
 txt(1782,41,'UCL   /   BLOOMSBURY',16,INK,'mono','rm')
 txt(1782,74,'STUDY   015     •     GEOMETRY CHECK',13,SMOKE,'id','rm')
 rule(58,108,1782,108,INK,2)
 rule(706,145,706,1134,HAZE)
 layer_title(58,149,'01','The 1923 entrance')
 txt(58,185,'Street elevation with both hinged leaves closed',15,SMOKE)
 # Position of outward edge 0.287 omits foreground gate piers; the depth
 # at the back of the draw volume is behind both leaves.
 v,i,col,trans=flatten(True)
 e=v[:,:,[1,0,2]]*np.array([-1.,1.,1.],'f4')
 el=draw_crop(e,i,col,trans,[-.714,-2.165,-.021,.291,2.165,4.908],0,(362.,882.),133.,.289)
 rule(70,883,651,883,INK,1.)
 for x in (-.71,.71):rule(362+x*133,889,362+x*133,921,GREY,.8)
 dim(362-.71*133,362+.71*133,918,'1.42 m')
 rule(58,965,664,965,HAZE)
 txt(58,996,'Locating the gate',20,INK,'hero')
 txt(58,1033,'The 1924 plan places the doorway one bay closer to Chadwick.',15,SMOKE)
 txt(58,1061,'This restores the missing sixth window north of the Anatomy entrance.',15,SMOKE)
 txt(58,1110,'CAM  2401     Stone lattice and lettering',13,INK,'id')
 for j in range(4):rect(507+j*33,1099,507+(j+1)*33,1103,INK if j%2==0 else GREY)
 for j,t in ((0,'0'),(2,'0.5'),(4,'1 m')):txt(507+j*33,1118,t,12,SMOKE,'id','mm')
 del e,v,i
 layer_title(745,149,'02','From covered passage to open yard')
 tri,sid,clr,trans=flatten()
 sc=24.05;base=828.;end=base+sc*38.285
 # Look north, preserving the exact threshold, western wall, cupboards
 # and bicycle racks. Clip through a clear aisle rather than a solid wall.
 sec=draw_crop(tri,sid,clr,trans,[-5.34,-3.39,-.218,.034,38.286,19.316],0,(base,653.),sc,0.)
 rule(746,655,end,655,INK,.93)
 xx=lambda y:base+sc*y
 # A second, independent cut across the open yard. No vertical exaggeration.
 txt(1274,212,'Cross-section through the yard',18,INK,'bold')
 txt(1274,241,'The two sides differ in height.',14,SMOKE)
 swap=tri[:,:,[1,0,2]]
 v0=1644.
 side=draw_crop(swap,sid,clr,trans,[22.774,-5.03,-.11,25.113,3.638,9.214],
                0,(v0,474.),23.8,24.1)
 rule(v0-23.8*5.035,475,v0+23.8*3.646,475,INK,.85)
 leader(*side((24.,1.535,8.55)),1582,238,'Anatomy')
 leader(*side((24.,-3.24,2.409)),1478,366,'Plant enclosure')
 txt(1274,302,'16.88 m',24,INK,'hero')
 txt(1274,331,'Roof over the street entrance',14,SMOKE)
 txt(1274,388,'8.41 m',24,INK,'hero')
 txt(1274,417,'Low wing beside the yard',14,SMOKE)
 txt(1274,457,'Median heights from the EA',13,SMOKE)
 txt(1274,478,'surface and terrain grids.',13,SMOKE)
 txt(1032,381,'1963–64 link',21,INK,'hero','mm')
 txt(1032,418,'Four laboratory levels',15,SMOKE,'body','mm')
 txt(1032,447,'Upper rooms omitted from this cut',13,SMOKE,'body','mm')
 # Path through the 1.42 m portal.
 path=ways[353];path=path[(path[:,1]>=-3.22)&(path[:,1]<=38.27)]
 pts=[sec(p)for p in path]
 line(pts,PAPER,4.3);line(pts,WALK,2.24)
 for j in (3.48,12.97,21.397,34.662):arrow(sec((0.,j,1.652)),(1,0),6.96,WALK)
 for x in (0.,17.08,37.781):
  rule(xx(x),660,xx(x),694,GREY,.76)
 dim(xx(0.),xx(17.08),688,'17.1 m   /   covered')
 dim(xx(17.08),xx(37.781),688,'20.7 m   /   open to the sky')
 rule(745,733,1782,733,HAZE)
 layer_title(745,777,'03','Ground plan and return walk')
 txt(1782,778,'CUT   +1.34 m',13,SMOKE,'id','rm')
 # The plan and long section share a horizontal datum and scale.
 sw=tri[:,:,[1,0,2]]*np.array([1.,-1.,1.],'f4')
 plan=draw_crop(sw,sid,clr,trans,[-3.39,-3.42,-.31,38.286,5.327,1.35],
                2,(base,957.),sc,1.34)
 for k,c,shift in ((353,WALK,2.6),(2415,RETURN,-2.6)):
  v=ways[k]
  v=v[(v[:,1]>=-3.22)&(v[:,1]<=38.269)]
  p=[(xx(y),957.+sc*x+shift)for x,y,z in v]
  line(p,PAPER,4.52);line(p,c,2.34)
  for j in (.11,.344,.573,.819):
   i=int(len(p)*j)
   arrow(p[i],np.subtract(p[i+2],p[i-2]),6.,c)
 txt(xx(1.8),865,'Gower Street',14,INK,'bold','mm',2)
 txt(xx(10.415),865,'Chadwick',14,INK,'bold','mm',2)
 txt(xx(36.295),819,'South Quad',14,INK,'bold','mm',2)
 txt(xx(10.43),1014,'Anatomy Building',14,INK,'bold','mm',2)
 txt(xx(26.04),1014,'Low Anatomy wing',14,INK,'bold','mm',2)
 for i,(n,c,t)in enumerate([(353,WALK,'To Foster Court'),(2415,RETURN,'Back to Gower Street')]):
  x=746+i*269
  rule(x,1088,x+31,1088,c,2.83);arrow((x+25,1088),(1.,0.),5.9,c)
  txt(x+42,1088,str(n),15,c,'mono');txt(x+97,1088,t,15,INK)
 txt(746,1123,'The two walks use the same centre line. The arrows are offset for clarity.',14,SMOKE)
 meter(1644,1091,sc)
 rule(58,1156,1782,1156,INK,1.2)
 txt(58,1185,'Drawn from the 015 model. The inner passage, plant enclosures and service details are approximate.',14,SMOKE)
 txt(1782,1185,'© OpenStreetMap contributors   /   ODbL',13,SMOKE,'id','rm')
 im.resize((1840,1220),Image.Resampling.LANCZOS).save(T/'sections.png')
if __name__=='__main__':render()

