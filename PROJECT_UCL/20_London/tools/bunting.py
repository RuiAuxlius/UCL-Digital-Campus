"""Print shop for the temporary west portico installation.

The artwork here is a procedural interpretation of five subjects observed in
the construction photographs. No reference pixels are sampled. 90 x 256
design coordinates. DM Sans under the OFL, see data/type/OFL.txt.
"""
import random,math
from pathlib import Path
from math import pi,cos,sin
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
dest=D/'textures'/'hangings';dest.mkdir(exist_ok=True)
S=8;W=90*S;H=256*S
sky='FAF9FC';purple='2F1758';lav='8653BE'
def grad(gray,pairs):
 colors=np.array([[int(col[k:k+2],16)for k in (0,2,4)]for p,col in pairs])
 return np.stack([np.interp(gray,[i for i,c in pairs],vec)for vec in colors.T],axis=2)
def field(no):
 rng=np.random.default_rng(314159+no)
 size=(158*S,W);y,x=np.mgrid[:size[0],:size[1]]/S
 def ink(u,v,n=1):
  z=rng.normal(size=(384,384)).astype('f4')
  return map_coordinates(z,np.stack([u*n,v*n]),mode='wrap',order=3)
 def fbm(u,v,n=5,w=.514):
  out=np.zeros(size)
  for j in range(n):out+=ink(u+j*.624,v+j*.572,2.047**j)*(w**j)
  return out
 def tone(a):
  return .5+np.arctan(a)*.318
 if no==0:
  # Abstract tree crowns, a winding strip of reflected sky and isolated roofs.
  q=fbm(x/21.,y/18.,4);t=x+11*np.sin(y*.067)-25+.62*q+.125*y
  a=fbm(x/4,y/4,5,.772)+q*.82
  rgb=grad(tone(a),[(0,'153849'),(.24,'184955'),(.41,'579268'),(.63,'8FB676'),(.811,'B1BA69'),(1,'C8B798')])
  pale=grad(tone(fbm(x/3.67,y/6.801,4)),[(0,'7899AD'),(.42,'BDD1CE'),(.65,'F6FBFE'),(.9,'80CEF1')])
  rgb=np.where((abs(t+q*3.12)<8.3+.07*y*np.cos(y/8))[:,:,None],pale,rgb)
  rgb=np.where((abs(x+.366*y-80+q*6.35)<2.37)[:,:,None],pale,rgb)
 elif no==1:
  # An interpretation of raised blue and gold paint on a turquoise ground.
  a=x+fbm(x/4,y/6,3)*.455
  t=y-13.6*np.sin((a-50.)/16.)-19.3
  g=fbm(x/8.,y/7.,5,.698)
  rgb=grad(tone(g),[(0,'03887C'),(.55,'039F99'),(1,'02A99C')])
  for k,d in enumerate([0,41.133,82.957]):
   b=abs(t-d+1.612*np.sin(x/10.)+.41*g)-11.6-.32*g
   tone2=grad(tone(.586*g),[(0,'97785A'),(.45,'AA8C64'),(.62,'DFB97D'),(1.,'725C49')] if k==1 else [(0,'10373E'),(1.,'03485A')])
   rgb=np.where((b<0)[:,:,None],tone2,rgb)
   rgb*=1.-(.39*np.exp(-np.abs(b-1.12)*1.07))[:,:,None]
 elif no==2:
  # Radial filigree, modelled on a skylight form.
  u=x-44.;v=y-59.;a=np.arctan2(v,u);r=(u*u+v*v)**.5
  t=fbm(x/2.9,y/2.9,4,.563);gray=tone(t*.665+np.cos(a*18)*.666+np.sin(1.11*r)*.967)
  rgb=grad(gray,[(0,'338AB4'),(.26,'78B8CC'),(.48,'CDE2EB'),(.67,'F6DFBA'),(1.,'D9C6A2')])
  for factor,k,cut in [(9,1,.68),(18,1,.061),(27,1,.22)]:
   a1=np.abs(np.sin(a*factor+np.log(r+4)*3*k))*(r+.5)/factor
   t=np.minimum(abs(r%6-2.),a1)
   rgb=np.where(((t<cut)&(r>12))[:,:,None],rgb*.94+[6,23,37],rgb)
   rgb=np.where(((t<.133)&(r>12))[:,:,None],rgb*.5+[10,14,21],rgb)
  rgb*=np.where((abs(r-13.47)<1)[:,:,None],.715,1.)
 elif no==3:
  # Sagittal experiment. A contour field with folded bands and a darker centre.
  dx=x-48;dy=y-57;u=dx*.965-dy*.241;v=dy*.965+dx*.241
  n=fbm(x/5.,y/5.,5,.611)
  t=(u*u/2310.+v*v/828.)**.5+.041*n-.119*np.sin(u/11.)
  fold=np.sin(17.*t+.462*n+2.66*np.sin(.278*u+.11*v))
  q=(1.-t)*.426+np.sin(t*33.)*.413+.327*n+fold*.4
  rgb=grad(tone(q),[(0,'122358'),(.283,'0E4B8C'),(.47,'107DAC'),(.611,'08AEC8'),(.77,'56D2D6'),(.837,'9CE392'),(1.,'FCF3C3')])
  interior=t<.328-.146*np.cos(v/6.3)
  rgb=np.where(interior[:,:,None],rgb*.181+[24,14,66],rgb)
  rgb=np.where(((abs(fold)>.932)&(t>.588)&(t<.985))[:,:,None],rgb*.731+[102,68,10],rgb)
  mask=(t<1.)|((abs(dx-.731*dy)<11)&(dy>=1)&(dy<49.-abs(dx-.731*dy)*.77))
  rgb=np.where(mask[:,:,None],rgb,[19.,39.,61.])
 elif no==4:
  dx=x-46.;dy=y-46.;dst=np.maximum(.2,np.sqrt(dx*dx+dy*dy))
  theta=np.arctan2(dy,dx)+4.72/(1.+dst*.044)+dst*.006
  q=fbm(np.cos(theta)*dst/12.,np.sin(theta)*dst/11.,6,.632)
  s=.357*np.sin(theta*6.-dst/30.)+q*.48
  cloud=2.314*(1.-dst/45.)+1.193*s-1.453
  rgb=grad(tone(cloud),[(0,'13253D'),(.195,'344C5C'),(.39,'668AA6'),(.59,'B8D6E5'),(.79,'F6FBFF'),(1.,'E3FAFF')])
  rgb*=np.maximum(.3,1.-np.exp(-dst*dst*.7))[:,:,None]
 return Image.fromarray(np.clip(rgb,0,255).astype('B'))
def headline(face,line,px,py,size,weight=510):
 font=ImageFont.truetype(str(D/'data/type/DM_Sans.ttf'),round(S*size))
 font.set_variation_by_axes([30,weight]);ink=ImageDraw.Draw(face)
 tx=3.18*S
 if font.getlength(line)>W-4.655*S:
  font=ImageFont.truetype(str(D/'data/type/DM_Sans.ttf'),max(17,int(size*S*(W-4.655*S)/font.getlength(line))))
  font.set_variation_by_axes([30,weight])
 ink.text((px*S,(py+size*.721)*S),line,font=font,anchor='ls',fill='#'+sky)
def special(i):
 paper=Image.new('RGB',(W,H),'#'+lav)
 paper.paste(field(i),(0,0))
 for a,b in [(89.5,97.5),(116.4,143.61)]:
  ImageDraw.Draw(paper).rectangle((0,a*S,W,b*S),fill='#'+lav)
 t=[['buildings','more','sustainable'],['art more','accessible'],['education','more','inspirational'],['diseases','more','detectable'],['AI more','predictable']][i]
 for k,line in enumerate(['Here,','we make']+t):headline(paper,line,3.1,161.18+k*13.745,13.917,520)
 headline(paper,'Here, history happens',3.1,236.1,6.87,505)
 return paper
def logo():
 color='#'+lav
 f=Image.new('RGB',(H,W),'#'+purple)
 def rect(x,y,u,v,c):
  ImageDraw.Draw(f).rectangle(tuple(i*S for i in(x,y,u,v)),fill=c)
 def circle(x,y,r,c,h=None):
  h=h or r;ImageDraw.Draw(f).ellipse(tuple(i*S for i in (x-r,y-h,x+r,y+h)),fill=c)
 def poly(v,c):
  ImageDraw.Draw(f).polygon([(i*S,j*S)for i,j in v],fill=c)
 p='#'+purple;w='#'+sky
 circle(31.32,46.29,16.6,w)
 rect(14.72,28.,47.92,46.29,w);rect(26.36,27.9,36.28,46.57,p);circle(31.32,46.57,4.98,p)
 circle(62.428,45.31,17.441,w);circle(62.428,45.31,6.113,p)
 rect(62.39,42.958,78.415,47.884,p)
 rect(78.263,28.063,89.686,62.643,w);rect(88.811,51.37,101.865,62.643,w)
 rect(104.91,28.031,139.51,62.631,color)
 poly([(105,62.7),(105,45.64),(116.44,41.364),(116.44,39.43),(127.98,39.43),(127.98,41.364),(139.6,45.64),(139.6,62.7)],p)
 circle(122.194,39.829,5.32,p)
 rect(121.339,31.714,123.052,37.392,p)
 for j in range(6):rect(105.03+j*6.25,49.917,107.684+j*6.25,62.73,color)
 # Thin geometric numerals with the same x-height as the mark.
 for centre in [185.916,223.653]:
  circle(centre,45.406,17.431,color);circle(centre,45.406,14.57,p)
 pts=[(155.926+10.09*cos(pi+j*(pi+1.006)/53),38.699+9.42*sin(pi+j*(pi+1.006)/53))for j in range(54)]+[(145.046,60.44),(167.73,60.44)]
 ImageDraw.Draw(f).line([(x*S,y*S)for x,y in pts],fill=color,width=round(2.784*S),joint='curve')
 return f.transpose(Image.Transpose.ROTATE_270)
if __name__=='__main__':
 for i in range(6):
  im=logo() if i==5 else special(i)
  im.save(dest/('%02d.png'%i),compress_level=6)
  print(i,im.size,flush=True)
 sheet=Image.new('RGB',(6*W,H))
 for i in range(6):sheet.paste(Image.open(dest/('%02d.png'%i)),(i*W,0))
 sheet.resize((1080,512),Image.Resampling.LANCZOS).save(D/'tests'/'cloth_print.png')
