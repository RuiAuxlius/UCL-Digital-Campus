"""Equiregular sampling from the actual Blender animation track exported to the Metal renderer."""
from pathlib import Path
import json,struct,tempfile,subprocess as sp
from PIL import Image
D=Path(__file__).resolve().parent;A=D/'Explore';data=A/'data';dest=D/'journey';dest.mkdir(exist_ok=True)
db=json.loads((data/'inside.json').read_text());w=1440;h=810
track=next(q for q in db['walks']if q['id']==116)
raw=(data/track['file']).read_bytes();frames=[round(j*(track['frames']-1)/100)+1 for j in range(101)]
items=[]
with tempfile.NamedTemporaryFile('w') as li:
    li.write('\n'.join(f'116 {u} {u}' for u in frames));li.flush()
    with sp.Popen([A/'UCL Inside.app/Contents/MacOS/UCLInside','--sequence',data,str(w),'0',li.name],stdout=sp.PIPE) as p:
        for i,u in enumerate(frames):
            frame=p.stdout.read(w*h*4)
            assert len(frame)==w*h*4
            im=Image.frombytes('RGBA',(w,h),frame).convert('RGB');name=f'step_{i:03d}.jpg'
            im.save(dest/name,quality=91,subsampling=0)
            eye=struct.unpack_from('<3f',raw,(u-1)*144+128)
            items.append(dict(frame=u,eye=[round(k,3) for k in eye],src='journey/'+name))
        assert p.wait()==0
(dest/'track.json').write_text(json.dumps(dict(source=db['sha256'],camera=116,name=track['name'],frames=items),indent=1,ensure_ascii=False))
