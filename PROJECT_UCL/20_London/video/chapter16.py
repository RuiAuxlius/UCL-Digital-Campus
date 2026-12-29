"""Inspect the actual release negative at three separate times within each shot.
Each row is a single shot. Its in and out handles leave room for fades. Decodes
the assembled master if the corresponding temporary reels have been retired.
"""
from pathlib import Path
import os,argparse,subprocess as sp,math
os.environ['UCL_HALLS16']='1'
from PIL import Image,ImageDraw,ImageFont
from lectures15 import A,W,L,J,D,N,PART,FEATURE,REPORT,FF,stamp
P=W/'print/3840';OUT=D/'tests/Release16'
def get_frames(movie,indices,w,h,i):
 assert indices==sorted(set(indices))
 # Decode exactly once. Work in BT.709, avoiding an RGB round-trip at 4K.
 take='+'.join('eq(n,%d)'%n for n in indices)
 filt=f"select='{take}',scale={w}:{h}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=area,format=rgb24,setpts=N/24/TB"
 head=[];base=0
 if movie==FEATURE:
  base=(i-1)*PART
  head=['-ss',str(base/24)]
 raw=sp.check_output([FF,'-v','error','-xerror','-nostdin','-threads','2',*head,'-i',movie,
       '-filter_threads','1','-vf',filt,'-an','-sn','-dn','-fps_mode','passthrough',
       '-threads','1','-frames:v',str(len(indices)),'-f','rawvideo','pipe:1'])
 frame=w*h*3
 assert len(raw)==len(indices)*frame,(movie,len(raw))
 return [Image.frombytes('RGB',(w,h),raw[a*frame:(a+1)*frame])for a in range(len(indices))]
def plate(edit,i,redo=False):
 root=P/str(i);folder=OUT/f'{i:02d}';folder.mkdir(exist_ok=True,parents=True)
 pic=root/'picture.json';state=J.load(pic);movie=root/'part3840.mp4'
 report=folder/'frames.json';contact=folder/'strip.jpg';sample=folder/'centre.jpg'
 shots=[r for r in edit['items'] if r['section']==i]
 assert len(shots)==len(state['measurements']) and stamp(shots)==state['binding']['rows']
 if not redo and report.exists() and contact.exists() and sample.exists():
  book=J.load(report)
  if (book['picture']==J.sha(pic) and book['sheet']==J.sha(contact) and book['centre']==J.sha(sample)
        and book.get('version')==J.sha(Path(__file__))):return book
 if movie.is_file():assert J.sha(movie)==state['sha256']
 else:
  summary=J.load(REPORT)
  assert summary['parts'][i-1]['record']==J.sha(pic) and FEATURE.stat().st_size==summary['encoded_bytes']
  movie=FEATURE
 indices=[]
 for r in shots:
  local=(r['first']-1)%PART
  indices.extend([local+round(t*(r['end']-1)) for t in (.107,.5,.893)])
 w=384;h=216
 exposures=get_frames(movie,indices,w,h,i)
 key=Image.new('RGB',(w*3+4,(h+23)*len(shots)),(14,18,20))
 detail=ImageDraw.Draw(key);font=ImageFont.load_default(size=14)
 cols=3 if len(shots)<=6 else 4
 scan=Image.new('RGB',(cols*(w+1)-1,math.ceil(len(shots)/cols)*(h+1)-1),(14,18,20))
 table=[]
 for j,s in enumerate(shots):
  y=(h+23)*j
  label=(s.get('label')or s['source']).split('|')[0].replace('•','·')
  row=[]
  for k in range(3):
   a=j*3+k;x=k*(w+2);image=exposures[a]
   key.paste(image,(x,y));num=indices[a]+1+(i-1)*PART
   assert s['first']<=num<s['first']+s['end']
   if k==1:scan.paste(image,((j%cols)*(w+1),(j//cols)*(h+1)))
   detail.text((x+4,y+h+3),'%04d   /   %s'%(num, (str(s['shot'])+'   '+label[:36]) if k==0 else ['','Centre','Out'][k]),(223,211,180),font)
   row.append(num)
  table.append(dict(shot=s['shot'],frames=row,title=label))
 key.save(contact,quality=94,subsampling=0)
 scan.save(sample,quality=95,subsampling=0)
 doc=dict(chapter=i,title=edit['chapters'][i-1]['name'],picture=J.sha(pic),version=J.sha(Path(__file__)),sheet=J.sha(contact),centre=J.sha(sample),shots=table)
 J.save(report,doc);return doc
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('chapters',type=int,nargs='*');p.add_argument('--force',action='store_true')
 a=p.parse_args();edit=J.load(A.RECORD)
 chapters=a.chapters or [i for i in range(1,13)if(P/str(i)/'picture.json').exists()]
 for i in chapters:
  rec=plate(edit,i,a.force);print(i,rec['title'],len(rec['shots'])*3,'exposures',flush=True)
