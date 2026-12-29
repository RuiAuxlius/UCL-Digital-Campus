"""Compare local image appearance. ROI medians do not estimate real lux, K, or material reflectance."""
from pathlib import Path
from PIL import Image
import numpy as np
import json
D=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
FILES={
 'dinner':('tests/Bentham16/dinner.jpg',498,dict(
  wall=(373,40,389,85), pier=(121,43,135,74), glass=(56,69,67,81),corner=(175,65,194,86),
  arch=(130,25,141,50), light=(172,14,188,17), ceiling=(196,3,212,9),floor=(470,264,492,317))),
 'event':('tests/Bentham16/event0.jpg',1000,dict(
  wall=(604,5,636,88),pada=(507,3,569,92),padb=(661,4,737,92),westwall=(146,6,192,103),westpad=(216,7,280,93),opening=(896,16,952,105),
  facing=(343,16,406,124),returning=(435,94,462,127))),
 'arcade':('proofs/Halls/Arcade/Arcade 2804.png',1170,dict(
  wall=(307,119,346,217),pier=(308,148,335,189),pada=(56,82,98,121),padb=(68,190,110,222),glass=(403,146,421,193),
  arch=(306,77,348,133),light=(216,60,223,66),ceiling=(252,7,285,14),floor=(441,654,589,761),deck=(634,325,857,492), 
  exterior=(272,210,291,225),screen=(718,165,758,202))),
 'c8':('tmp/films/C8/cycles/print/04/F036.png',1100,dict(
  wall=(133,143,165,180),pier=(988,147,1028,266),pada=(184,158,212,208),padb=(242,168,264,207),
  westwall=(936,134,974,246),westpad=(705,145,735,204),glass=(619,212,659,273),
  arch=(684,99,754,123),light=(362,28,391,36),ceiling=(448,42,505,65),floor=(931,392,1044,435), 
  seat=(310,429,349,450),exterior=(801,211,819,232),column=(391,162,399,229),jacket=(687,361,696,391))),
 'desk':('tmp/films/C8/cycles/print/05/F036.png',1100,dict(laminate=(313,69,588,138),paper=(585,202,696,211),jacket=(786,175,835,181)))}
def patch(im,ratio,roi):
 p=np.array(im.crop(tuple(round(z*ratio) for z in roi)).convert('RGB'),np.float32)
 c=p.reshape(-1,3)
 l=c@np.array([.2126,.7152,.0722])
 raw=np.clip(c/255,0,1);lin=np.where(raw<.04045,raw/12.92,((raw+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722])
 md=np.median(c,axis=0)
 return dict(region=roi,rgb=[int(k)for k in md],spread=[round(k,1)for k in np.percentile(l,[10,50,90])],linear=round(float(np.median(lin)),4))
def gather():
 result={}
 for k,(path,width,boxes) in FILES.items():
  with Image.open(D/path)as im:
   r=im.width/width;a={name:patch(im,r,b)for name,b in boxes.items()}
  print(k,' '.join(name+'='+str(row['rgb'])+':'+str(row['spread'][1])for name,row in a.items()))
  result[k]={'file':path,'logical_width':width,'patches':a}
 (OUT/'patches.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':gather()
