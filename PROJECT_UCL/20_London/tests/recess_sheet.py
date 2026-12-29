"""Arrange the five local CPU proofs with the actual XY silhouettes and camera path."""
from recess_qa import D,B,R,np,json,Path
from PIL import Image,ImageDraw,ImageFont
W,H=1400,1576
PAPER='#F5F1E9';INK='#182D31';CELADON='#287165';STONE='#CFCEC4';RUST='#A7492F'
root=D/'tests'
fonts=Path('/System/Library/Fonts')
def face(style,size):
 fn,index={'h':('Avenir Next.ttc',2),'s':('Avenir Next.ttc',5),'n':('Supplemental/Georgia.ttf',0),'c':('STHeiti Light.ttc',0)}[style]
 return ImageFont.truetype(str(fonts/fn),size,index=index)
def word(draw,at,text,style='s',size=20,col=INK,pin='ls'):
 draw.text(at,text,fill=col,font=face(style,size),anchor=pin)
def plot():
 S=3
 image=Image.new('RGB',(640*S,360*S),'#E3E0D8')
 d=ImageDraw.Draw(image)
 def xy(x,y):return (round(S*(320+x*24)),round(S*(2-y*24)))
 def slab(l,b,r,t):
  d.rectangle((xy(l,t),xy(r,b)),fill='#F8F6F0',outline=STONE,width=2)
 for i in range(16):
  y,z=R.nosing(i);w=5.79 if i<13 else 12.79-.29*(i-13)
  slab(-w,y,w,y+.28)
 slab(-5.85,-7.955,5.85,-5.26)
 for sign in (-1,1):
  for j in range(9):
   y,z=R.nosing(j,True);a,b=sorted((sign*7.492,sign*11.823));slab(a,y,b,y+3.074/9)
  a,b=sorted((sign*8.05,sign*11.83));slab(a,-6.852,b,-5.234)
  for j in range(5):
   a,b=sorted((sign*(5.85+.44*j),sign*(6.29+.44*j)));slab(a,-7.94,b,-5.24)
 for j in range(3):
  y=-11.117+j*.3147
  slab(-13.3,y,13.3,y+.3147 if j<2 else -9.95)
 meta=json.loads((D/'logs/Rain19.json').read_text())
 for item in meta['seated']:
  if item['place']=='Upper flight':
   x,y,z=item['anchor'];d.ellipse((xy(x-.254,y+.154),xy(x+.254,y-.51)),fill='#939590')
 for area,code,title,point,angle,dye,n in R.placement():
  c,s=np.cos(angle),np.sin(angle)
  with np.load(B.DATA/(code+'_pose.npz'))as data:
   p=data['v'][:,:2]@np.array([[c,s],[-s,c]])+point[:2]
   verts=[xy(x,y)for x,y in p]
   for a,b,k in data['f']:d.polygon((verts[a],verts[b],verts[k]),fill=CELADON)
 key=next(k for k,q in meta['tracks'].items()if q['id']==116)
 path=[xy(*v[:2])for v in meta['routes'][key] if -12<v[1]<3]
 d.line(path,fill=RUST,width=6,joint='curve')
 for x,y in path[2:9:2]:d.ellipse((x-7,y-7,x+7,y+7),fill=RUST)
 y=300*S
 for i in range(5):
  d.rectangle(((24+i*24)*S,y,(48+i*24)*S,y+6*S),fill=(INK if i%2==0 else PAPER),outline=INK,width=2)
 word(d,(154*S,y+6*S),'5 m','h',14*S)
 word(d,(616*S,y+6*S),'WILKINS   /   PORTICO     +Y', 'h',12*S,pin='rs')
 for x,col,name in [(28,CELADON,'21  April figures'),(209,'#939590','6  existing seats'),(397,RUST,'CAM 116  ·  control points')]:
  d.ellipse(((x-4)*S,330*S,(x+4)*S,338*S),fill=col)
  word(d,((x+12)*S,339*S),name,'s',14*S)
 return image.resize((640,360),Image.Resampling.LANCZOS)
def sheet():
 im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im)
 word(d,(44,46),'BLOOMSBURY     /     WILKINS BUILDING                                        27 APR  2026   ·   APRIL LIGHT','h',17,CELADON)
 word(d,(1356,46),'STUDY    65     /     LOCAL PROOFS','h',16,CELADON,'rs')
 word(d,(42,113),'Between lectures','n',62)
 word(d,(552,110),'四月课间','c',36)
 word(d,(1356,110),'21 figures    /    27 props    /    132,942 unique triangles','s',22,INK,'rs')
 d.line((44,136,1356,136),fill=INK,width=2)
 titles=[(1950,'Fifteen on the upper steps','主阶新增坐姿'),(0,'Footprints and the visitor route','人物投影与步行路线'),
         (1952,'A picture together','合照'),(1953,'Notes for tomorrow','划出重点'),(1951,'Apple green mug','陶杯与节目单'),(1954,'Across the steps','南侧回望')]
 for j,(k,label,suffix)in enumerate(titles):
  x=44+j%2*672;y=164+j//2*428
  p=Image.open(root/f'recess_{k}.jpg') if k else plot()
  im.paste(p.resize((640,360),Image.Resampling.LANCZOS),(x,y))
  word(d,(x,y+390),str(k or 'PLAN'),'h',18,RUST)
  word(d,(x+72,y+390),label,'s',20)
  word(d,(x+640,y+390),suffix,'c',18,CELADON,'rs')
 d.line((44,1443,1356,1443),fill=INK,width=2)
 word(d,(44,1477),'Isolated Cycles studies on simplified stonework. Low-resolution proof textures. The occupied steps are an artistic interpretation.','s',18)
 word(d,(44,1509),'局部试片采用简化石阶和低分辨率贴图。平面图中灰点代表原有六位坐者。人物和活动均为虚构。','c',18)
 word(d,(44,1543),'Digital Reality Lab   /   HSRD-100   /   CC BY 4.0      ·      Articulated and relit by PROJECT UCL. Full credits and methods in research/recess.md.','s',16,CELADON)
 im.save(root/'recess_sheet.jpg',quality=93,subsampling=0)
if __name__=='__main__':sheet()

