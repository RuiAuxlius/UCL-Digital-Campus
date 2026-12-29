"""Layout the two clay studies. Same view matrix, same physical scale, no crop."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
def f(x,sz,id=0):
 p=Path('/System/Library/Fonts')
 for short in (x,'Supplemental/'+x):
  if (p/short).exists():return ImageFont.truetype(str(p/short),sz,index=id)
 return ImageFont.truetype('DejaVuSerif.ttf' if 'Baskerville' in x else 'DejaVuSans.ttf',sz)
def main():
 w=2518;h=1464
 c=Image.new('RGB',(w,h),'#F4F1E9');d=ImageDraw.Draw(c)
 txt='#212A30';blue='#315266'
 def put(x,y,t,font,col=txt,anchor='ls',space=0):
  if not space:d.text((x,y),t,font=font,fill=col,anchor=anchor);return
  for a in t:
   d.text((round(x),y),a,font=font,fill=col,anchor='ls')
   x+=d.textlength(a,font)+space
 b=f('Baskerville.ttc',79)
 sans=f('Avenir Next.ttc',24)
 put(75,74,'BLOOMSBURY    /    WILKINS BUILDING',sans,blue,space=4.35)
 put(2443,74,'W 01     /     1 : 1   GEOMETRY',sans,blue,'rs')
 put(75,175,'The Corinthian order',b)
 put(2443,165,'West portico   ·   Study of a single capital',f('Baskerville.ttc',47),txt,'rs')
 for i,(s,title,lower) in enumerate([('Base','Earlier study','45,276 faces per order'),('III','Double crown, pierced leaves and carved volutes','221,606 faces per order')]):
  left=75+i*1202
  im=Image.open(P/f'tests/clay{s}.ppm')
  c.paste(im,(left,225))
  idx=f('Avenir Next.ttc',24,2)
  put(left,1315,'0'+str(i+1)+'   /',idx,blue)
  put(left+93,1315,title,f('Baskerville.ttc',43))
  put(left+93,1363,lower,sans,blue)
 d.line((75,1392,2443,1392),fill='#A9AAA7',width=1)
 put(75,1433,'PROJECT  UCL',f('Avenir Next.ttc',21),blue,space=3)
 put(2443,1433,'Local mesh inspection   /   Same projection, size and light   /   Reconstructed detail, grade C',f('Avenir Next.ttc',23),blue,'rs')
 c.save(P/'proofs/detail/Order.jpg',quality=97,subsampling=0)
 c.thumbnail((1050,800),Image.Resampling.LANCZOS);c.save(P/'tests/order_plate.jpg',quality=94)
if __name__=='__main__':main()

