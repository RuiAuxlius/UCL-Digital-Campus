"""The lower landing. Fast camera-height and relief test, no dependency on bpy."""
import sys,json,math,ast,struct,subprocess
from pathlib import Path
from types import ModuleType
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1];C=P.parent
sys.path[:0]=[str(P/'architecture'),str(P),str(C/'19_Campus'),str(C/'04_Scripts')]
import geo,portico,civic,stonework,acanthus,ashlar,campus_api as cap
# Re-use the original knots and cubic interpolation without importing Blender.
spec=ast.parse((C/'04_Scripts/travel.py').read_text())
m=ModuleType('travel');m.__dict__.update(vars(math))
for n in spec.body:
 if isinstance(n,ast.Assign)or isinstance(n,ast.FunctionDef)and n.name in ('ease','interp','level'):
  exec(compile(ast.Module(body=[n],type_ignores=[]),'<knots>','exec'),m.__dict__)
sys.modules['travel']=m
mods=[civic,acanthus,ashlar,stonework];cap.begin(mods)
ashlar.travel_changes()
portico.stairs(False)
cap.finish()
if '--order'in sys.argv:portico.order();portico.entablature(False)
for mod in mods:mod.build()
from sightlines import camera
base=[[x,y,m.level(x,y)+1.66]for t,x,y,_,_ in m.P if 38<=t<=67.5]
fr,p,*_=camera(base)
up=np.array([np.interp(np.arange(1,fr[-1]+1),fr,q)for q in p.T]).T
main=[]
for f in range(39*24,67*24):
 x,y,*_=m.interp(f/24,m.P)
 main.append([x,y,m.level(x,y)+1.673])
allv=[];allt=[];offset=0
for (lib,g,mat,s,b),(v,i,st,n)in geo.DATA.items():
 if lib or (g.startswith('02 Wilkins / 04')and '--order'not in sys.argv):continue
 vs=np.frombuffer(v,'f').reshape(-1,3);ii=np.frombuffer(i,np.int32)
 st=np.frombuffer(st,np.int32);count=np.diff(np.r_[st,len(ii)])
 tr=[]
 for j in range(1,max(count)-1):
  sel=st[count>j+1]
  tr.append(np.stack([ii[sel],ii[sel+j],ii[sel+j+1]],axis=1))
 tr=np.concatenate(tr)+offset
 allv.append(vs);allt.append(tr)
 offset+=len(vs)
v=np.concatenate(allv);t=np.concatenate(allt)
print('Treads',len(v),len(t),'entries',len(geo.DATA))
def check(sequence):
 V=v[t]
 a,b,c=V[:,0],V[:,1],V[:,2]
 n=np.cross(b-a,c-a)
 viable=(abs(n[:,2])>.00001)&(V[:,:,0].max(1)>-.3)&(V[:,:,1].max(1)>-11.6)
 a,b,c,n=[q[viable]for q in (a,b,c,n)]
 d=b-a;e=c-a
 def det(p,q):return p[:,0]*q[:,1]-p[:,1]*q[:,0]
 heights=[];risk=[]
 for ix,q in enumerate(sequence):
  if q[1]>-5.446 or q[1]<-11.6:continue
  u=det(q-a,e)/n[:,2];r=det(d,q-a)/n[:,2]
  z=a[:,2]+u*d[:,2]+r*e[:,2]
  mask=(u>=-.00005)&(r>=-.00005)&(u+r<=1.00005)
  h=q[2]-max(z[mask].max(initial=0),.0)
  if h<1.43 or h>1.88:risk.append([ix,float(h)])
  heights.append(h)
 return dict(count=len(heights),min_height=float(min(heights)),max_height=float(max(heights)),inspect=risk)
out=dict(link=check(up),cam11=check(np.array(main)))
(P/'logs'/'return_check.json').write_text(json.dumps(out,indent=1))
print(str(out)[:440],flush=True)
if '--plate'not in sys.argv:sys.exit(0)
def view(id,pos,point,focal,w=1024,ratio=1.77):
 l=np.asarray(pos)-point
 length=math.dist(pos,point);tgt=P/'tests'/('landing'+id)
 yaw=math.atan2(l[0],-l[1]);pitch=math.asin(l[2]/length)
 with open(tgt.with_suffix('.dat'),'wb')as f:
  f.write(struct.pack('<ii',len(v),len(t)))
  (v-point).astype('f').tofile(f)
  t.astype('i').tofile(f)
 subprocess.run([str(P/'tests/stone_detail'),str(tgt)+'.dat',str(tgt)+'.ppm',*map(str,(yaw,pitch,length,w,ratio,36*length/focal,0,20))],check=True)
 Image.open(str(tgt)+'.ppm').save(str(tgt)+'.jpg',quality=93)
view('A',(-10.,-19.,1.784),(-7.221,-8.604,2.121),34.)
view('B',(-4.,-19.061,7.322),(-.443,-7.906,1.084),15.,1140,2.421)
q=cap.CAMERAS[1715];view('C',q['eye'],q['target'],q['lens'],780)

