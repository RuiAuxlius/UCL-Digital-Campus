"""Read three real frames per shot from each vertical reel and again from
the final master at identical presentation times. One contact print per verse.
"""
import argparse,hashlib,json,os
os.environ['UCL_HALLS16']='1'
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import chapter16 as ch
from intermezzo15 import J,L,D,S,W,UHD,UHD_REPORT,PART,N
ch.FEATURE=UHD;ch.PART=PART
BOOK=L/'VerticalCuts16.json'
ROOT=D/'tests/Release16/Portrait'
def section(edit,i,final,check):
 d=ROOT/str(i)
 d.mkdir(exist_ok=True,parents=True)
 f=W/'print/3840'/str(i);ref=f/'report.json'
 record=J.load(ref);p=f/'phone3840.mp4'
 movie=UHD if final or not p.exists()else p
 if movie==p:assert J.sha(p)==record['sha256']
 else:assert dict(verse=i,sha256=record['sha256'],engines=record['binding']['engines'],checks=record['checks'])==J.load(UHD_REPORT)['reels'][i-1]
 w,h=216,384
 name=d/'strip.jpg'
 shots=[r for r in edit['items'] if r['verse']==i]
 assert [r['shot']for r in shots]==[m['shot']for m in record['checks']]
 indices=[]
 for r in shots:
  indices.extend([(r['first']-1)%PART+round(t*(r['end']-1))for t in (.129,.5,.871)])
 frames=ch.get_frames(movie,indices,w,h,i)
 assert len(frames)==3*len(shots)
 table=Image.new('RGB',((w+3)*len(shots),(h+23)*3),(15,21,23))
 pen=ImageDraw.Draw(table);font=ImageFont.load_default(size=14)
 samples=[]
 for a,img in enumerate(frames):
  x,y=a//3*(w+3),a%3*(h+23)
  t=indices[a]+(i-1)*PART+1
  q=shots[a//3]
  assert q['first']<=t<q['first']+q['end']
  table.paste(img,(x,y))
  pen.text((x+9,y+h+2),f"{q['shot']}   /   {t:04d}",fill=(242,224,201),font=font)
  samples.append(dict(frame=t,shot=q['shot'],rgb=hashlib.sha256(img.tobytes()).hexdigest()))
 log=d/'proof.json'
 if not final and not check:
  table.save(name,quality=95,subsampling=0)
 result=dict(verse=i,frames=samples,source=record['sha256'],sheet=J.sha(name),record=J.sha(ref))
 if final or check:assert J.load(log)==result
 else:J.save(log,result)
 print('Verified',i,'frames',len(samples),'from',movie.name,flush=True)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('chapters',nargs='*',type=int)
 p.add_argument('--final',action='store_true');p.add_argument('--check',action='store_true')
 o=p.parse_args()
 spec=L/'TallCameras15.json';edit=J.load(spec)
 assert PART==288 and N==2304
 if o.final:
  assert not o.chapters and J.sha(UHD)==J.load(UHD_REPORT)['sha256']
 ids=o.chapters or list(range(1,9))
 result=[section(edit,i,o.final,o.check)for i in ids]
 if o.final:
  full=dict(rows=result,src=J.sha(spec),video=J.sha(UHD_REPORT),samples=sum(len(a['frames'])for a in result))
  assert full['samples']==120
  if o.check:assert J.load(BOOK)==full
  else:J.save(BOOK,full)
