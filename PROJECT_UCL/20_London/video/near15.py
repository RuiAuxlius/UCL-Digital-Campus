"""Test every sub-frame position against the 015 collision mesh and both moving gates.
Report even short near misses. The mesh is simplified for first-person walking.
Fine hardware and glass are also reviewed in the renders and Blender.
"""
import subprocess as sp,io,sys,numpy as np
import clearance15 as C
from clearance15 import D,J,L,SRC
def compile():
 source=D/'video/near15.cpp'
 exe=D/'tests/Near15';exe.parent.mkdir(exist_ok=True)
 watch=[source,D/'viewer/walk3.hpp']
 if not exe.is_file()or max(p.stat().st_mtime for p in watch)>exe.stat().st_mtime:
  sp.run(['xcrun','clang++','-std=c++17','-O3',source,'-o',exe],check=True)
 return exe
def check():
 exe=compile();master=J.load(SRC/'inside.json')['sha256']
 stamp=dict(master=master,nav=J.sha(SRC/'walk3.ucl'),results=[])
 for key in ['Passage','Refrain']:
  C.STAGE=D/'tmp/films'/key/'cameras'
  report=J.load(C.STAGE/'edit.json')
  eyes=[C.positions(row)[1]for row in report]
  q=io.StringIO();np.savetxt(q,np.vstack(eyes),fmt='%.8f')
  output=sp.run([exe,SRC],input=q.getvalue(),capture_output=True,text=True,check=True)
  measured=np.loadtxt(io.StringIO(output.stdout))
  nearest=0;tiles=[];failures=[]
  for row,positions in zip(report,eyes,strict=True):
   block=measured[nearest:nearest+len(positions)]
   nearest+=len(positions);sub=int(block[:,0].argmin())
   # Use the actual diagonal distance of each corner at the near plane.
   data=np.fromfile(C.STAGE/row['file'],'<f4').reshape(-1,36)
   v=J.triad(data);near=v[:,9]/(1.+v[:,8])
   radius=float((near*np.sqrt(1.+(1./v[:,6])**2+(1./v[:,7])**2)).max())
   limit=max(radius+.014,.045)
   entry=dict(shot=row['shot'],frames=len(data),samples=len(block),minimum_m=round(float(block[sub,0]),6),
              frame=sub//row['taps']+1,corner_m=round(radius,7),required_m=round(limit,7))
   if block[sub,0]<limit:failures.append(entry)
   tiles.append(entry)
  assert nearest==len(measured)
  print(key,nearest,'tests',len(failures),'alerts',failures,'closest',min(tiles,key=lambda d:d['minimum_m']))
  stamp['results'].append(dict(edit=J.sha(C.STAGE/'edit.json'),title=key,tests=nearest,shots=tiles,alerts=failures))
 J.save(L/'FilmClearanceMesh15.json',stamp)
 assert not any(r['alerts']for r in stamp['results'])
if __name__=='__main__':check()
