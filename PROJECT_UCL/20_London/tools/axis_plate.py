"""Produce a paired survey/mesh plate. All linework on the right is extracted
from construction polygons, at the same scale as the luminance analysis."""
from axis_test import *
from axis_map import response
from order_plate import f
from PIL import ImageDraw
import math
def create():
 cal=ax.CONTROL
 x,y,grey,signal=response(cal['UCL_roof']['params'])
 img=Image.new('RGB',(3630,2118),'#eee9df')
 p=ImageDraw.Draw(img)
 ink='#243739';green='#415c57';mint='#9fd9c5';coal='#152f34';rule='#aaa99d';orange='#b55430'
 base=[125,1851];W=1653;H=1208;start=376;stop=start+H
 def t(x,y,s,sz,color=ink,anchor='ls',serif=False):
  font=f('Baskerville.ttc' if serif else 'Avenir Next.ttc',sz)
  p.text((round(x),round(y)),s,font=font,fill=color,anchor=anchor)
 def ln(a,b,c,k=1):p.line((a,b),c,width=k)
 x0,x1=base
 t(x0,109,'B L O O M S B U R Y      /      T H E    W E S T    C O U R T',31,green)
 t(x1+W,109,'W  02      /      G R O U N D    S T U D Y',31,green,'rs')
 ln((x0,155),(x1+W,155),rule,2)
 t(x0,297,'A fan of stone',131,ink,serif=True)
 t(x1+W,282,'11 February 2026     ·     Inset and surrounding courses',54,green,'rs',True)
 # 34 by 24.85 m views with a common origin. X points toward the south.
 scale=W/34.;Y0=-9.71
 def P(i,x,y):return round(base[i]+W*.5+x*scale),round(start+(Y0-y)*scale)
 def on(x,y):return -16.9<x<16.9 and Y0-24.71<y<Y0
 p.rectangle((x0,start,x0+W,stop),coal)
 for k in range(-16,17):
  col='#375257' if k%4==0 else '#223e42'
  px,py=P(0,k,Y0);ln((px,start),(px,stop),col)
 for k in range(-34,-9):
  col='#375257' if k%4==0 else '#223e42'
  px,py=P(0,0,k);ln((x0,py),(x0+W,py),col)
 for j,k in np.argwhere((signal>1.96)&(x>-16.91)&(x<16.91)&(y<Y0)&(y>Y0-24.79)):
  a,b=P(0,float(x[j,k]),float(y[j,k]))
  v=signal[j,k]*.086;v=min(v,1.)
  c=tuple(round(u*(1-v)+b*v)for u,b in zip((55,103,115),(255,237,177)))
  p.rectangle((a-1,b-1,a+1,b+1),c)
 for a,b,label,rank in [(0,-21.4,'First estimate',-1),(ax.X,ax.Y,'Four views',1)]:
  px,py=P(0,a,b);r=ax.R*scale
  c='#e89e83' if rank<0 else '#bbf8dd'
  p.ellipse((px-r,py-r,px+r,py+r),outline=c,width=4)
  ln((px-8,py),(px+8,py),c,3);ln((px,py-8),(px,py+8),c,3)
  xend=x0+W-88 if rank>0 else x0+88
  yend=py+rank*109
  anchor='rs'if rank>0 else 'ls'
  q=px+rank*(r+11);p.line([(q,py),(q+rank*104,yend),(xend,yend)],c,width=2)
  x2=xend-rank*269
  p.rectangle((min(xend,x2)-12,yend-68,max(xend,x2)+12,yend-6),coal)
  t(xend,yend-22,label,35,c,anchor)
 # Right hand side from individual sources. Clipped only on this paper.
 stonecolors=['#b8b2a2','#d5ccb9','#e0d9c7','#d1c7b2','#beb5a2','#e2d5b8','#b4a995','#d3c5a7','#e1d6bf','#b9ad98']
 blue=['#485f62','#5a6e6c','#506265','#405c63','#3a5257','#344e51']
 palette={**dict(zip(ax.YORK,stonecolors)),**dict(zip(ax.SETS,blue))}
 lay=Image.new('RGB',(W,H),'#f5f1e7')
 layer=ImageDraw.Draw(lay)
 def pt(mx,my):return int(round(W/2+scale*mx)),int(round((Y0-my)*scale))
 def poly(a):return [pt(mx,my)for mx,my in a]
 for label,mat,vtx,z in ax.AREAS:layer.polygon(poly(vtx),fill=palette.get(mat,green),outline='#f1ecde',width=1)
 px,py=pt(ax.X,ax.Y);r=ax.R*scale
 for sl,c in [(1.01,green),(.862,'#71928b'),(.638,'#a54d31')]:
  u=r*sl;layer.ellipse((px-u,py-u,px+u,py+u),fill=c,outline='#f8ecde',width=2)
 for a in med.record['joints_rad'][0]:
  layer.line((px+r*.65*math.cos(a),py+r*.65*math.sin(a),px+r*.85*math.cos(a),py+r*.85*math.sin(a)),'#e5ded4',1)
 # The toe of the three lower steps.
 for j in range(3):
  v=-11.117+j*.3147;u=-14.171
  while u<14.17:
   U=min(14.17,u+.754 if u==-14.171 and j%2==0 else u+1.415)
   layer.polygon(poly(ax.rect(u,U,v,v+.311)),fill='#b2a893',outline='#8a8478')
   u=U
 for h,s in enumerate((-1,1)):
  for x in(6.706,12.771):layer.polygon(poly(ax.rect(s*x-1.12,s*x+1.12,-10.20,-8.75)),fill='#e2d7c3',outline=ink,width=2)
 for mx,my in ((-4.3,-42.5),(4.9,-51.25),(-10.5,-13.2),(13,-26)):
  px,py=pt(mx,my);r=.441*scale
  layer.ellipse((px-r,py-r,px+r,py+r),'#9e9581',outline=ink,width=3)
  for d in (6,12,16):layer.ellipse((px-d,py-d,px+d,py+d),outline='#d7d1bb')
 img.paste(lay,(x1,start))
 for x,c in zip(base,[mint,ink]):
  u=x+63;v=stop-67
  ln((u,v),(u+round(scale*5),v),c,3)
  for j in range(6):
   a=round(u+j*scale);ln((a,v+3),(a,v-(17 if not j%5 else 9)),c,3)
  t(u,v+37,'0',26,c);t(u+round(scale*5),v+37,'5 m',26,c,'rs')
  x2=x+W-64
  t(x2-38,stop-51,'GOWER STREET',26,c,'rs')
  ln((x2,stop-84),(x2,stop-42),c,3)
  p.line([(x2-12,stop-55),(x2,stop-42),(x2+12,stop-55)],c,width=3)
 for n,x,s,sub in [(1,x0,'Photometric traces','Bright lines show ground contrast measured in a UCL Estates aerial photograph.'),
   (2,x1,'Yorkstone and setts','Each flag is cut separately. The obscured north return mirrors the south side.')]:
  t(x,1689,'0'+str(n)+'    /',30,green)
  t(x+134,1691,s,63,ink,serif=True)
  t(x,1764,sub,35,green)
 t(x0,1855,'Four views   ·   Provisional centre   (−0.13, −25.17) m',37)
 t(x1,1855,'{:,} pieces   ·   {:,} blue-grey setts   ·   checked for overlap'.format(len(ax.AREAS),sum(a[0]=='Blue sett'for a in ax.AREAS)),37)
 ln((x0,1953),(x1+W,1953),rule,2)
 t(x0,2022,'P R O J E C T     U C L',31,green)
 t(x1+W,2022,'Wilkins Building     /     X increasing south     /     Assumed bay 2.54 m     /     Interpretive reconstruction',32,green,'rs')
 img.save(D/'proofs/detail/Axis.png')
 img.thumbnail((1254,990),Image.Resampling.LANCZOS);img.save(D/'tests/Axis.jpg',quality=94)
if __name__=='__main__':test();create()
