"""Check new walks against all new faces along the entire body."""
from repath14 import *
import ramsay14_check as c
import maths14 as maths,ioe14
from form import g
from types import SimpleNamespace
def test(mods,info,walks):
 def build():
  for mod in mods:mod.build()
 c.rh=SimpleNamespace(g=g,build=build,MATERIALS={k:v for mod in mods for k,v in mod.MATERIALS.items()},colors=mods[0].colors)
 tri,ids,names,bad=c.gather()
 print('Mesh',len(tri),'triangles. Degenerate faces',bad[:4],flush=True)
 g.DATA.clear();g.REFS.clear();g.TEXT.clear()
 tests=c.Clearance(tri,ids,names)
 stats={}
 for t,pr in info['tracks'].items():
  k=pr['id']
  q=walks.get(k,info['routes'][t]);path=local(q,mods[0])
  extent=[tri.min(axis=(0,1)),tri.max(axis=(0,1))]
  if np.any((path.min(0)>extent[1]+1.78)|(path.max(0)<extent[0]-.65)):continue
  f,x,a,l,r=camera(path)
  v=c.track(path,int(f[-1]))
  p=(v[:,None,:]+np.array([[0,0,.026],[0,0,-.496],[0,0,-1.073],[0,0,-1.312]])[None,:,:]).reshape(-1,3).astype('f4')
  d,o=tests.near(p)
  i=d.argmin()
  errors={}
  for j in np.unique(o[d<.235]):
   ix=np.where(o==j)[0];a=ix[d[ix].argmin()]
   errors['|'.join(names[j])]=[round(float(d[a]),3),p[a].round(3).tolist()]
  stats[k]=[len(f),int(f[-1]),round(float(d[i]),4),errors]
  if errors or k in walks:print(k,stats[k][2],str(errors)[:290],flush=True)
 (D/'tests/Before14'/(mods[0].base+'.json')).write_text(json.dumps(stats,indent=1))
if __name__=='__main__':
 info=json.loads((D/'logs/UCL_013.json').read_text())
 walks={k:path for t,k,path in plans(info,dict(landings14=land,ioe14=ioe14))}
 test([maths,land],info,walks)
 test([ioe14],info,walks)
