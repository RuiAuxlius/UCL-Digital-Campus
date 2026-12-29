"""Typesetting, chapter metadata and a separate, frame-derived location list."""
from pathlib import Path
import subprocess as sp,math,json,csv
import lecture_cameras15 as A,letterpress15 as art
from lecture_cameras15 import W,V,T,L,J,P,N,BEAT,PART,key
from letterpress15 import Frame
c=P.c;FF=P.FF
GOLD='FFDC9D';WARM='FFF9EB';SHADOW='11171F'
DISPLAY=r'Between {\i1}Lectures'
# Some architectural details have names in the index. Hold the image alone
# on those cuts so a reader has a chance to look away from the titles.
SILENT={6013,6034,6045,6048,6076,6085,6093,6104}
def tt(n):
 m=round((n-1)*1000/24)
 return '%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000)
def card(row):
 if not row['label']or row['shot']in SILENT or row['shot']==6011:return None
 en,zh=row['label'].split('|')
 if row['shot']==6031:zh='弗拉克斯曼雕塑廊'
 if row['shot']==6086:en='IOE';zh='教育学院'
 if row['shot']==6046:en='Mathematics';zh='数学系  ·  戈登街 25 号'
 if row['shot']==6111:en='Bloomsbury';zh='回到主校区'
 if row['shot']==6103:en='Marshgate Atrium';zh='中庭与《盖娅》'
 if row['shot']==6078:en='Malet Place';zh='托灵顿街入口'
 if row['shot']==6063:zh='马利特巷'
 if row['shot']==6067:en='Darwin B40'
 if row['shot']==6043:zh='哈里·马西讲堂'
 return en,zh
def stamps(edit,root):
 root.mkdir(parents=True,exist_ok=True)
 labels=[];rows=edit['items'];n=len(rows)
 for idx,r in enumerate(rows):
  if not r['label']:continue
  a=r['first'];b=next((w['first']for w in rows[idx+1:]if w['label']),N+1)
  b=min(b,a+max(r['end'],121))
  en,zh=r['label'].split('|')
  labels.append((a,b,en,zh))
 last=[r for r in rows if r['shot'] in (6126,6127)]
 assert len(last)==2 and labels[-1][1]<=last[0]['first']
 labels.extend([(last[0]['first'],last[1]['first'],'The Dome','主楼穹顶'),
                (last[1]['first'],N-21,'Main Quad','主庭院')])
 labels.sort()
 assert all(a<b and (i+1==len(labels)or b<=labels[i+1][0])for i,(a,b,*_)in enumerate(labels))
 for j,suffix in [(0,'Locations.srt'),(1,'沿途地点.srt'),(2,'UCL.srt')]:
  body=[]
  for i,(a,b,en,zh)in enumerate(labels):
   body.extend([str(i+1),tt(a)+' --> '+tt(b),[en,zh,en+'   ·   '+zh][j],''])
  (root/suffix).write_text('\n'.join(body)+'\n',encoding='utf-8')
 with (root/'Shots.csv').open('w',encoding='utf-8-sig',newline='')as f:
  dest=csv.writer(f);dest.writerow(['Chapter','Camera','In','Out (exclusive)','Frames','Landmark','地点','Source rig','Scene','Travel (m)','Lens at start (mm)'])
  for row in rows:
   dest.writerow([key(row),row['shot'],tt(row['first']),tt(row['first']+row['end']),row['end'],
    *(row['label']or'|').split('|'),row['rule'][0],'East'if row['east']else'Bloomsbury',row['length'],row['mm']])
 return labels
def sequence(i,rows,folder):
 f=Frame(1920,1080)
 for r in rows:
  at=(r['first']-1-(i-1)*PART)/24
  assert 0.<=at<24
  if r['shot']==6011:
   f.at(.42,4.95,814,587)
   f.block(-241,453,1490,865,SHADOW,77,164)
   f.rule(111,666,79,GOLD)
   f.print('UCL    /    BLOOMSBURY    +    STRATFORD',216,666,31,GOLD,'caption',4.35,4,fx=r'\shad1.1\blur.28')
   f.at(.51,4.91,780,533)
   f.print(DISPLAY,101,782,146,WARM,align=4,fx=r'\shad1.6\blur.29')
   f.at(.77,4.76,685,447)
   f.print('课 间',116,913,61,WARM,'zh',10,4,fx=r'\shad1\blur.22')
   continue
  pair=card(r)
  if not pair:continue
  en,zh=pair
  chapter=r==rows[0];size=76 if chapter else 67
  if len(en)>=20:size=66
  start=at+(.18 if chapter else .127)
  end=at+min((3.17 if chapter else 2.68),r['end']/24-.107)
  f.at(start,end,393 if chapter else 285,404)
  margin=101;y=865
  # Feather a patch of negative fill. The letters stay inside 90% title safe.
  dx=min(1000,round(295+.445*size*len(en)))
  f.block(-180,711,dx+236,490,SHADOW,99,117)
  f.rule(109,y-21,62 if chapter else 44,GOLD)
  if chapter:
   f.print('%02d'%i,197,y-21,34,GOLD,'caption',2,4,fx=r'\shad.86\blur.23')
   f.print(zh,262,y-22,41,GOLD,'zh',4.5,4,fx=r'\shad1.15\blur.14')
  else:f.print(zh,178,y-22,39,GOLD,'zh',4.,4,fx=r'\shad1.12\blur.18')
  f.at(start+.054,end,346 if chapter else 312,350)
  f.print(en,margin,y+50,size,WARM,'display',0,4,fx=r'\shad1.34\blur.235')
 if i==12:
  verify_end(rows)
  # Credit the music over the return to the wide shot of the pit.
  f.at(12.98,16.25,566,562)
  f.block(-167,691,988,519,SHADOW,128,137)
  f.rule(109,837,62,GOLD)
  f.print('ORIGINAL   SCORE',191,837,28,GOLD,'caption',4,4,fx=r'\shad1.21\blur.26')
  f.print(r'{\i1}Concertino',105,911,84,WARM,align=4,fx=r'\shad1.15\blur.21')
  f.at(19.84,23.44,617,497)
  f.block(-200,766,2340,511,SHADOW,88,106)
  f.print('UCL     /     A  3D  CAMPUS  STUDY',960,935,31,WARM,'caption',6,fx=r'\shad1.1\blur.31')
 dest=folder/'cards.ass'
 dest.write_text('\n'.join(f.lines)+'\n',encoding='utf-8')
 return dest
def credits(file,tune):
 P.chapter_notes(file,tune)
 meta=file.read_text(encoding='utf-8').splitlines()
 assert meta[4].startswith('comment=')
 meta[4]+=' | Globe in Marshgate after Gaia by Luke Jerram. Earth imagery Reto Stöckli (NASA/GSFC), NASA Earth Observatory, NASA SVS. Clouds NOAA CPC / NASA SVS. https://svs.gsfc.nasa.gov/2915/ https://svs.gsfc.nasa.gov/4439/'
 file.write_text('\n'.join(meta)+'\n',encoding='utf-8')
def notes(edit,file):
 points=tuple(((r['id']-1)*PART+1,f"{r['id']:02d}   {r['name'][0]}   /   {r['name'][1]}")for r in edit['chapters'])
 movie=c.Film('Between Lectures','Between Lectures   /   课间',116,0,points)
 info=c.chapters(movie,{},1,N,file)
 credits(file,'Concertino')
 return info
# The last movement crosses from the black stage into a bright sky.
# Each bracket is applied before the lettering. Keep the keys white, hold
# detail in the pit floor, and leave the evening sky's pink edge intact.
END_LOOKS=[
 (6121,6121,0,90,1.017,21.0,1.055,-.002),
 (6122,6122,90,162,1.008,27.0,1.115,-.002),
 (6123,6124,162,306,1.021,18.6,1.073,-.002),
 (6125,6125,306,396,1.017,22.4,1.062,-.002),
 (6126,6126,396,468,1.021,-8.3,1.109,-.023),
 (6127,6127,468,576,1.045,7.8,1.037,-.003)]
def final_look(still=None):
 out=[]
 for a,b,lo,hi,contrast,toe,sat,level in END_LOOKS:
  if still is not None and not a<=still<=b:continue
  gate='' if still is not None else f":enable='between(n,{lo},{hi-1})'"
  out.extend([f'eq=contrast={contrast}:brightness={level}:saturation={sat}'+gate,P.curve(toe)+gate])
 assert len(out)==(2 if still is not None else 12)
 return out
def verify_end(rows):
 for row in rows:
  frame=row['first']-1-11*PART
  assert sum(a<=row['shot']<=b and lo<=frame<frame+row['end']<=hi for a,b,lo,hi,*_ in END_LOOKS)==1
def filters(i,cards=True,still=None):
 # Trim highlights and lift the toe of the print. Keep the saturated
 # purple banners, warm oak, low winter sun and evening slate distinct.
 lift=[7.4,4.0,6.7,6.1,7.8,9.7,6.4,6.7,5.9,3.3,8.5,7.1][i-1]
 sat=[1.035,.982,.97,.981,.991,1.021,.981,1.019,.972,.929,.947,.991][i-1]
 cn=[1.039,1.037,1.055,1.039,1.045,1.037,1.032,1.048,1.056,1.048,1.036,1.055][i-1]
 q=[f'eq=contrast={cn}:brightness=-0.002:saturation={sat}',P.curve(lift)]
 if i==12:q=final_look(still)
 if cards:q+=['ass=cards.ass']
 if i==1:q+=['fade=t=in:s=0:n=14:color=0x11161c']
 if i==12:q+=['fade=t=out:s=538:n=37:color=0x11161c']
 return ','.join(q)

def preview(edit,shots,w=960):
 dest=W/'testtype';dest.mkdir(exist_ok=True)
 for section in range(1,13):
  folder=dest/str(section);folder.mkdir(exist_ok=True)
  rows=[r for r in edit['items']if key(r)==section]
  seq=sequence(section,rows,folder)
  for row in rows:
   no=row['shot']
   if not no in shots:continue
   t=1+round((row['end']-1)*.5)
   p=W/'scout'/f'LondonCamera-{no}-{t:03d}.png'
   if not p.is_file():print('Awaiting image',no,flush=True);continue
   tick=row['first']-(section-1)*PART-1+t-1
   filt=f'scale={w}:{w*9//16}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setpts={tick}/24/TB,'
   filt+=filters(section,still=no).split(',fade=')[0]+',setpts=0,scale=out_range=full:out_color_matrix=bt601,format=yuvj444p'
   sp.run([FF,'-nostdin','-y','-v','error','-threads','1','-i',p,'-filter_threads','1','-vf',filt,'-q:v','2',
           '-threads','1','-frames:v','1',dest/f'{no}.jpg'],cwd=folder,check=True)
 print('Read through',len(stamps(edit,dest)),'locations;',len(shots),'proofs',flush=True)
if __name__=='__main__':
 import sys
 preview(A.ready(),list(map(int,sys.argv[1:]))or [6011,6021,6022,6031,6037,6046,6065,6074,6082,6086,6095,6101,6115,6121,6125,6127])
