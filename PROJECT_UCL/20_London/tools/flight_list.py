"""Build a reversible occlusion mask for After the Shower, shot 17.
Uses the matched, unpacked London viewer geometry for *depth only*.
An active bit imports the original Blender object by name, with its
materials, modifiers, particle systems and motion intact.
"""
from pathlib import Path
import json,sys,struct,hashlib,subprocess,os,shutil,collections
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
import film_shelf as fs
def make(name='UCL_011'):
 src=D.parent/'10_Master_Scenes'/(name+'.blend')
 b=fs.get(src)
 v=D/'viewer/build/bloomsbury'
 q=json.loads((v/'scene.json').read_text())
 assert q['source']==src.name and q['sha256']==b['source']
 a=Path(__file__).with_name('flight_mask.cpp')
 exe=D/'tmp/flight_mask';tmp=D/'tmp/flight'
 subprocess.run(['xcrun','clang++','-std=c++17','-arch','arm64','-O3','-Wall',str(a),'-o',str(exe)],check=True)
 boxes=tmp.with_suffix('.box');mask=tmp.with_suffix('.vis')
 with boxes.open('wb')as f:
  for n,g,parent,*coords in b['rows']:f.write(struct.pack('<7f',*coords))
 first=1297;last=1440;guard=2.4
 subprocess.run([str(exe),str(v),str(boxes),str(mask),str(first),str(last),str(guard)],check=True)
 byteset=mask.read_bytes()
 assert len(byteset)==len(b['rows']) and set(byteset)=={0,1,2}
 assert 5000 < byteset.count(2) < 25700
 meta=dict(schema=1,source=b['source'],camera=1817,packet='1799',interval=[first,last],guard_m=guard,
  bounds=fs.rows_digest(b),triangles=q['triangles'],route=fs.fp(v/'route_1799.ucl'),filter=fs.fp(a),
  policy='19 poses, 704 x 314, face depth, 3 px and 5.6% margins. State 2 retained. Restore roots, siblings, lighting, seasonal controls and paired elevations.',
  states=[byteset.count(i)for i in range(3)],mask=fs.fp(mask))
 out=D/'data/Flight17.bin';out.write_bytes(byteset)
 log=D/'data/Flight17.json';log.write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
 check=fs.flight(b,1817)
 meta.update(loaded=len(check),openings=sum(n.startswith('London · Openings · ') for n in check),candidate_count=len(b['rows']))
 (D/'logs/Frame17.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
 print('Load',meta['loaded'],'objects, including',meta['openings'],'banks of windows.',flush=True)
if __name__=='__main__':make(*sys.argv[1:])
