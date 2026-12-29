"""Low-resolution diagnostic of final AgX display values. No regrading.
Reports point white clipping, broad flat shadow clipping and tonal range.
"""
import sys,json,re
from pathlib import Path
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parent
report={}
for tag in sys.argv[1:]:
    if not re.fullmatch(r'(?:learn|union)_[A-Za-z0-9_]+',tag):raise ValueError(tag)
    for p in sorted(D.glob(tag+'_*.jpg')):
        x=np.asarray(Image.open(p).convert('RGB'),dtype='f4')
        y=x@np.asarray([.2126,.7152,.0722],dtype='f4')
        a,b,c=np.round(np.percentile(y,[1,50,99]),2)
        allclip=round(float((x.min(axis=2)>=252).mean()*100),4)
        over=round(float((y>243).mean()*100),3)
        crush=round(float((y<6).mean()*100),4)
        report[p.stem]=dict(p01=float(a),p50=float(b),p99=float(c),above243_pct=over,white252_pct=allclip,below6_pct=crush)
        print(p.stem,round(float(a)),round(float(b)),round(float(c)),'bright',over,'clip',allclip,'black',crush)
if report:
    (D/'learn_light.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
