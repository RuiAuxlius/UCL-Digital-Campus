"""Set the titles over real footage. All coordinates refer to the output raster.
Baskerville, Avenir Next and Songti SC are selected through Core Text on macOS.
No font binaries or third-party images are embedded or distributed.
"""
from pathlib import Path
import math,sys,subprocess as sp
import campus as c
D=c.D;F=c.VIDEO;FF=c.FF
W=c.TEMP/'Letterpress'
W.mkdir(exist_ok=True,parents=True)
INK='27232B';BRASS='A65828';WHITE='FFF9EF';GOLD='FFDB9F'
def bgr(h):return ''.join(h[i:i+2] for i in (4,2,0))
def fmt(t):
 cs=round(100*t);return f'{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}'
class Frame:
 def __init__(self,w,h):
  self.w=w;self.h=h
  self.lines=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {w}',f'PlayResY: {h}',
   'ScaledBorderAndShadow: yes','WrapStyle: 2','YCbCr Matrix: TV.709','',
   '[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding']
  for key,font in [('display','Baskerville'),('caption','AvenirNext-DemiBold'),('zh','Songti SC')]:
   self.lines.append(f'Style: {key},{font},36,&H00F6F9FA,&H00F6F9FA,&HC024170F,&H5524170F,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1')
  self.lines.extend(['','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'])
  self.at(0,1,0,0)
 def at(self,first,last,attack=270,tail=340):
  self.t=(fmt(first),fmt(last),attack,tail)
 def print(self,text,x,y,size,colour=INK,face='display',space=0,align=5,layer=2,fx=''):
  start,stop,i,o=self.t
  cmds=rf'\an{align}\pos({x},{y})\fad({i},{o})\fs{size}\fsp{space}\1c&H{bgr(colour)}&'+fx
  self.lines.append(f'Dialogue: {layer},{start},{stop},{face},,0,0,0,,{{{cmds}}}{text}')
 def block(self,x,y,w,h,c,t=0,blur=0):
  self.print(f'm 0 0 l {w} 0 {w} {h} 0 {h}',x,y,24,c,'caption',align=7,layer=0,fx=rf'\p1\bord0\blur{blur}\1a&H{t:02X}&')
 def rule(self,x,y,w,c=BRASS):
  self.block(x,y,w,2,c,0,.4)
 def save(self,key):
  f=W/(key+'.ass');f.write_text('\n'.join(self.lines)+'\n',encoding='utf-8')
  return f
def intro(a,zh):
 # The upper sky lies above the Wilkins flag. Reserve 12% for the app chrome.
 a.at(.05,2.86,252,376)
 a.print('UCL    /    BLOOMSBURY',540,281,35,BRASS,'caption',6)
 a.print(r'Between {\i1}Two{\i0} Gates',540,383,104,INK)
 if zh:a.print('两扇门之间',540,486,50,INK,'zh',15)
 else:a.print('A  3D  CAMPUS  FILM',540,481,28,INK,'caption',6)
def track(zh=True):
 a=Frame(1080,1920)
 intro(a,zh)
 for j,(start,end,place,detail) in enumerate([
  (3.13,5.81,'South Gate','高尔街南门'),
  (12.22,14.16,'Darwin Walk','达尔文楼'),
  (24.12,26.19,'Institute of Making','材料库与工坊'),
  (36.16,38.13,'Malet Place','马利特巷')]):
  a.at(start,end,302,363)
  a.block(-200,1148,1080,485,'101319',109,128)
  a.rule(89,1281,57,GOLD)
  a.print(f'0{j+1}     /     '+(detail if zh else 'BLOOMSBURY'),176,1281,36 if zh else 30,GOLD,'zh' if zh else 'caption',4,4,fx=r'\shad1\blur.33')
  a.print(place,84,1354,79,WHITE,align=4,fx=r'\shad1.6\blur.28')
 a.at(44.52,47.69,546,472)
 a.block(-145,1166,1370,747,'111724',90,188)
 a.print('UCL   /   3D  RECONSTRUCTION',526,1319,28,GOLD,'caption',3,fx=r'\shad1\blur.28')
 a.print(r'Music    {\i1}Refrain',526,1392,62,WHITE,'display',fx=r'\shad1\blur.24')
 return a.save('PhoneCN' if zh else 'PhoneEN')
def cover(key):
 if key=='Wide':
  a=Frame(1920,1080)
  a.block(-268,451,1512,906,'10131A',95,234)
  a.rule(122,723,82,GOLD)
  a.print('UCL    /    BLOOMSBURY',234,723,34,GOLD,'caption',5,4)
  a.print(r'Between {\i1}Two{\i0} Gates',112,831,134,WHITE,align=4,fx=r'\shad1\blur.32')
  a.print('两扇门之间',122,961,47,WHITE,'zh',11,4)
 elif key=='Feed':
  a=Frame(1200,1600)
  a.print('UCL   /   BLOOMSBURY',600,123,34,BRASS,'caption',7)
  a.print(r'Between {\i1}Two{\i0} Gates',600,243,119,INK)
  a.print('两扇门之间',600,344,52,INK,'zh',17)
 elif key=='Lamp':
  a=Frame(1080,1920)
  a.block(-207,1045,1518,1111,'10151B',85,172)
  a.print('UCL    /    BLOOMSBURY',540,1285,34,GOLD,'caption',6)
  a.print(r'Between {\i1}Two{\i0} Gates',540,1390,105,WHITE)
  a.print('两扇门之间',540,1504,58,WHITE,'zh',15)
 else:
  a=Frame(1080,1920)
  a.print('UCL    /    BLOOMSBURY',540,240,37,BRASS,'caption',7)
  a.print(r'Between {\i1}Two{\i0} Gates',540,367,110,INK)
  a.print('两扇门之间',540,486,58,INK,'zh',18)
 return a.save(key)
def plate(src,key,t,out,quality=1):
 # When preparing a 3:4 poster retain the whole dome, flag and title sky.
 # Both cover shapes come from the dedicated vertical camera.
 a=cover(key)
 scale={'Wide':'1920:1080','Feed':'1200:-2'}.get(key,'1080:1920')
 crop=',crop=1200:1600:0:173' if key=='Feed' else ''
 vf=f'scale={scale}:flags=lanczos+accurate_rnd:out_color_matrix=bt709{crop},setsar=1,ass={a.name},scale=out_range=full:out_color_matrix=bt601,format=yuvj444p'
 sp.run([FF,'-y','-nostdin','-v','error','-ss',str(t),'-i',str(src.resolve()),'-vf',vf,'-q:v',str(quality),'-frames:v','1',str(out.resolve())],cwd=W,check=True)
if __name__=='__main__':
 for zh in [True,False]:print(track(zh))
 for title in ['Tall','Wide','Feed','Lamp']:print(cover(title))

