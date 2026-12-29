"""Three printed frames at film and exhibition size with the same camera.
These are two actual Cycles exposures. The horizontal film gate, shot,
shutter, focus, geometry, bounce limit and sample ceiling are held fixed.
The wider image rounds the vertical gate to the nearest even pixel.
No sharpen pass. Never replace a movie frame with a scan of the card.
The layout proof is a labelled 2K test in an isolated directory.
"""
import argparse,json,math,struct,io,hashlib,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import contacts17 as C
from contacts17 import label,sha,file,picture,save,read,NEW,OLD,D,H
import live17 as live
from track17 import SITES
RED='#A24428';DARK='#153237';IVORY='#F6F1E6';GREY='#515F58'
OUT=D/'proofs/Halls/Interiors/At the Gate'
TEST=D/'tests/Counterfoil/Enlarger'
F=36
SIZE=(1600,1600)
TILE=(715,373)
# Centres in normalised 3,840-pixel negative coordinates.
KEYS={2:('学生中心','栏杆与木阶',.7384,.3984),
      4:('杰里米·边沁厅','扇窗与拱墙',.28945,.29757),
      7:('布卢姆斯伯里剧院','谱架与键盘',.56653,.64024)}
def get(j,mode,w,check=True):
 path,state=live.paths(j,F,mode)
 img,rec=picture(path)
 expected=live.manifest(j,w,16,6,True,mode)
 assert rec['state']==dict(expected,frame=F)
 assert rec['seconds']>0 and 0<=rec['light']<.076
 return path,img,rec
def proof_data(j):
 # 2048-pixel first cut and its 804-pixel test reduction. Neither side
 # is used for publication or as evidence for the production comparison.
 image,rec=picture(OLD/f'{j:02d}/F036.png')
 return image.resize((804,336),Image.Resampling.LANCZOS),image,rec
def sample(im,wide,rect):
 # Map the two horizontal gates by exact pixel centres, including the
 # <1px change in the vertical extent caused by even output sizes.
 x,y,s,t=rect
 k=im.width/wide.width
 v=(im.height-k*wide.height)*.5
 source=(x*k,y*k+v,(x+s)*k,(y+t)*k+v)
 assert source[0]>=0 and source[1]>=0 and source[2]<=im.width and source[3]<=im.height
 return im.resize((s,t),Image.Resampling.LANCZOS,box=source)
def region(j,im):
 zh,caption,cx,cy=KEYS[j];w,h=im.size;s,t=TILE
 return min(max(round(w*cx-s*.5),11),w-s-11),min(max(round(h*cy-t*.5),10),h-t-10),s,t
def poster(j,sm,big,proof):
 zh,caption,*_=KEYS[j]
 english=SITES[j][3]
 x,y,s,t=rect=region(j,big)
 left=sample(sm,big,rect);right=big.crop((x,y,x+s,y+t))
 canvas=Image.new('RGB',SIZE,IVORY);d=ImageDraw.Draw(canvas)
 def text(x,y,value,size=24,font='sans',colour=DARK,anchor='ls',limit=None):
  return label(canvas,(x,y),value,size,font,colour,anchor,limit)
 outlabel='试排   /   早期机位，仅供定位' if proof else '一 张 票    ·    门 里'
 text(64,70,'UCL    /    BLOOMSBURY',26,'sans',RED)
 text(1536,70,outlabel,27,'zh',RED,'rs')
 d.line((64,96,1536,96),fill=RED,width=2)
 text(59,193,english,85,'ital',DARK,'ls',1038)
 text(1536,189,zh,41,'zh',DARK,'rs',408)
 rw=1472;rh=round(rw*big.height/big.width)
 reduced=big.resize((rw,rh),Image.Resampling.LANCZOS)
 canvas.paste(reduced,(64,227))
 def vertex(i,k):return (64+round((x+i*s)*rw/big.width),227+round((y+k*t)*rh/big.height))
 l,u=vertex(0,0);r,b=vertex(1,1)
 d.rectangle((l-1,u-1,r+1,b+1),outline='#1B2122',width=4)
 d.rectangle((l,u,r,b),outline='#FFFEF3',width=2)
 for px,dx in [(l,-12),(r,12)]:
  for py,dy in [(u,-12),(b,12)]:d.line([(px+dx,py),(px,py),(px,py+dy)],fill='#FFFEF3',width=2)
 timecode=f'00:{(j-1)*3+1:02d}:11'
 text(64,895,f'0{j}     /     {timecode}     •     24 FPS',26)
 text(1536,895,caption,29,'zh',DARK,'rs')
 d.line((64,931,1536,931),fill='#9FA7A0',width=1)
 text(64,993,f'{sm.width} × {sm.height}',32,'sans',RED)
 text(779,992,'试排缩图' if proof else '电影原帧放大',27,'zh',GREY,'rs')
 text(821,993,f'{big.width} × {big.height}',32,'sans',RED)
 text(1536,992,'首剪原图' if proof else '独立渲染   /   1 ∶ 1',27,'zh',GREY,'rs')
 canvas.paste(left,(64,1020));canvas.paste(right,(821,1020))
 d.line((64,1434,1536,1434),fill=RED,width=2)
 text(64,1496,'同一机位   /   同一帧',33,'zh',DARK)
 text(1536,1496,'LAYOUT PROOF' if proof else 'BLENDER CYCLES     /     16 SPP     /     6 BOUNCES',25,'sans',DARK,'rs')
 text(64,1551,'仅用于检查字号和排版' if proof else '左侧使用 Lanczos 放大至同一画幅。右侧为原像素裁切，两侧都未加锐化。',24,'zh',GREY)
 text(1536,1551,'PROJECT UCL    /    0'+str([2,4,7].index(j)+1),22,'sans',GREY,'rs')
 return canvas,rect,left,right


def flatten(obj):return (json.dumps(obj,indent=1,ensure_ascii=False)+'\n').encode('utf8')
def strip(p,im,check):
 with Image.open(p)as r:
  assert r.size==SIZE and r.mode=='RGB'
  assert r.crop((821,1020,1536,1393)).tobytes()==im.tobytes()
def proof(j,trial,check):
 folder=TEST if trial else OUT
 stem=SITES[j][2]
 if trial:
  a,b,r=proof_data(j)
  info=dict(test=True,source=r['sha256'])
 else:
  pa,a,u=get(j,'print',2048)
  pb,b,v=get(j,'screen',3840)
  ka,kb=u['state'],v['state']
  assert ka.keys()==kb.keys()
  assert all(ka[k]==kb[k]for k in ka if k not in ('width','dimensions','mode'))
  assert ka['dimensions']==[2048,858] and kb['dimensions']==[3840,1608]
  assert max(abs(x-y)for x,y in zip(u['eye'],v['eye'],strict=True))<.000002
  assert u['sha256']!=v['sha256'] and abs(u['mean']-v['mean'])<1.6
  # Save an untouched native frame beside the annotated image.
  target=folder/(stem+' 3840.png')
  if not check:
   target.parent.mkdir(parents=True,exist_ok=True)
   tmp=target.with_suffix('.pending')
   shutil.copyfile(pb,tmp)
   assert sha(tmp)==v['sha256']
   tmp.replace(target)
  assert sha(target)==v['sha256']
  info=dict(frame=F,sources=[str(q.relative_to(D))for q in [pa,pb]],records=[u,v],native=target.name,
        bpp='RGB 16 bits per channel',focus='3D, same shot and shutter, fixed image width ratio',scene=kb['volume'])
  file(target.with_suffix('.json'),flatten(v),check)
 card,rect,lo,hi=poster(j,a,b,trial)
 p=folder/(stem+' • Gate.png')
 info.update(shot=j,info=p.name,region=rect,crop_pixels=lo.width*lo.height,
          native_crop=hashlib.sha256(hi.tobytes()).hexdigest(),card=save(p,card,check))
 strip(p,hi,check)
 print(stem,rect,info['card'][:12],flush=True)
 return info
def main(o):
 results=[proof(k,o.proof,o.check) for k in KEYS]
 out=dict(trial=o.proof,results=results,pixel_check=sum(r['crop_pixels']for r in results),
          script=sha(Path(__file__)),typesetter=sha(Path(C.__file__)))
 file((TEST if o.proof else H/'Tracks')/'Enlargement.json',flatten(out),o.check)
 print('Passed',out['pixel_check'],'pixels',flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--check',action='store_true');ap.add_argument('--proof',action='store_true')
 main(ap.parse_args())
