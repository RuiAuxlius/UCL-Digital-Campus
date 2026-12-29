"""Connect the accessible surfaces and rehearse the walking controls.
A camera position may be suspended over an atrium or orchestra lift.
Only offer walking from a verified nearby floor or a marked public aisle.
"""
from geometry17 import *
import argparse
sys.path.insert(0,str(D/'fronts'))
import details17
# name, nearest photographic view, floor set, ordered waypoints, look-at
# stations. Heights are feet for stops, 3D targets for views. These are
# discrete guided walks, not accessibility advice for the real venues.
COMMON=[
 ('沿楼座看舞台',3202,2,[(6.28,61.42,9),(4.92,61.13,8.97),(1.45,60.2,9),(-2.,59.84,9)], [(-2.,73.,4.45),(-2.,73.96,4.32)]),
 ('走过池座',3203,1,[(6.69,60.15,4.18),(6.98,65,3.34),(6.66,69.36,2.68)],[(3.,70.2,3.45),(-4.4,74.,3.44)]),
 ('舞台回望',3206,0,[(-2.,80.45,3.19),(-2.,75.8,3.19)],[(-2.,63.65,5.76),(-1.91,63.62,6.52)])
]
TRIPS={
 'Mezzanine':[
 ('走上二十一级台阶',3001,1,[(35.42,81.26,.045),(35.42,75.18,.045),(35.42,69.92,1.345),(35.42,64.22,3.08),(35.66,62.66,3.08)],
  [(35.42,71.16,2.48),(35.42,71.12,1.95),(35.42,66.9,2.74),(35.56,62.52,4.33),(35.44,56.35,4.46)]),
 ('从夹层下楼',3005,1,[(35.42,62.62,3.08),(35.42,67.23,2.36),(35.42,69.92,1.345),(35.42,74.91,.045),(36.16,80.32,.045)],
  [(35.7,71.7,2.18),(35.4,72.5,1.71),(35.4,74.2,1.34),(35.4,82.24,1.21),(35.48,86.24,1.6)]),
 ('木阶前的长椅',3004,1,[(38.96,76.02,.045),(35.54,76.1,.045),(32.6,76.4,.045)],
  [(33.16,72.2,1.54),(33.36,72.32,1.75),(34.56,72.06,1.53)]),
 ('交叉梯与连桥',3003,0,[(42.55,73.4,7.22),(42.13,76.6,7.22),(36.55,76.9,7.22),(31.7,76.9,7.22)],
  [(35.16,68.51,6.58),(35.16,68.17,6.48),(34.26,71.73,5.95)])],
 'Windows':[
 ('走向讲台',3102,0,[(.02,39.1,1.228),(.02,45.,1.228),(.02,50.53,1.228)],
  [(.02,51.42,2.92),(.12,52.32,2.82),(-2.16,52.84,2.53)]),
 ('沿拱窗散步',3101,0,[(4.92,45.2,1.23),(1.2,43.8,1.23),(-5.9,43.8,1.23),(-8.54,47.67,1.23)],
  [(-11.3,46.93,3.13),(-11.4,45.29,3.41),(-11.4,47.47,3.48),(-11.74,49.98,3.74)]),
 ('从讲堂走到露台',3107,0,[(-8.66,47.38,1.228),(-9.77,50.76,1.228),(-15.3,50.82,.794),(-23,50.88,.794),(-26.3,46.8,.794),(-26.32,38,.794)],
  [(-10.42,52.08,2.82),(-16.8,50.87,2.34),(-26.36,50.8,2.76),(-26.2,42.,3.26),(-26.24,22.,4.26)]),
 ('威尔金斯露台',3109,0,[(-26.34,24.5,.79),(-26.7,34,.79),(-25.87,42.24,.79)],
  [(-26.31,53.35,3.49),(-25.45,54.14,4.02),(-12.12,47.35,3.69)])],
 'Circle':[COMMON[0],('下到乐池',3208,6,[(6.09,71.84,2.338),(4.24,71.84,1.14),(.08,72.64,1.14),(-3.46,72.56,1.14)],
   [(1.34,72.,1.7),(-.92,72.13,2.36),(-4.22,70.61,1.96),(-6.2,73.79,2.12)]),*COMMON[1:]],
 'Panel':[(COMMON[0][0],3302,*COMMON[0][2:]),
  ('前两排的座椅',3303,6,[(-.29,72.23,2.338),(-2.2,70.48,2.338)],[(1.49,75.54,4.63),(-.4,76.55,4.46)]),
  ('走过池座',3301,*COMMON[1][2:]),('从访谈席回望',3305,*COMMON[2][2:])]
}
def programs():
 exe=TMP/'connect'
 sp.run(['clang++','-std=c++17','-O3','-Wall',str(W/'connect.cpp'),'-o',str(exe)],check=True)
 return exe

def field(key,exe):
 data=read(TMP/(key+'.bake.json'))
 steel=TMP/(key+'.floor');lamps=TMP/(key+'.light')
 assert data['sha256']==sha(source(key)) and data['script']==sha(W/'optics.cpp') and sha(steel)==data['walk'] and sha(lamps)==data['light']
 b=data['bounds'];s=data['pitch'];width,height=[round((b[i+3]-b[i])/s)for i in (0,1)]
 ids=TMP/(key+'.ids');command=[str(exe),str(width),str(height),str(steel),str(ids)]
 sp.run(command,input=b'',check=True)
 components=np.fromfile(ids,'<i4')
 xyz=np.fromfile(steel,'<i2').reshape(-1,3)
 assert data['samples']==len(xyz)==len(components)
 g=TRIPS[key]
 snap={}
 for k in set(t[2] for t in g):
  base=np.where(components==k)[0];assert len(base)>5000
  z=xyz[base].astype('f4')*[s,s,.001]+[b[0]+s*.5,b[1]+s*.5,0]
  for t in g:
   if t[2]!=k:continue
   for wanted in t[3]:
    distance=((z-wanted)**2)@np.array([1,1,2.1])
    j=distance.argmin();v=math.sqrt(distance[j]);i=int(base[j])
    if v>.12:print(t[0],wanted,'corrected',np.round(z[j],3),'offset',round(v,3))
    if v>1.8:raise ValueError((t[0],wanted,np.round(z[j],3),v))
    snap[wanted]=i
 def segments(t):return [(snap[a],snap[c])for a,c in zip(t[3],t[3][1:])if snap[a]!=snap[c]]
 tasks=[p for t in g for p in segments(t)]
 stream=''.join(f'{u} {v}\n'for u,v in tasks)
 results=sp.check_output(command,input=stream,text=True).splitlines()
 assert len(results)==len(tasks)
 index={p:list(map(int,r.split()))for p,r in zip(tasks,results)}
 tris=[];routes=[];summary=[];length=0
 for t in g:
  points=[snap[t[3][0]]]
  for u,v in segments(t):
   line=index[(u,v)];assert line[0]==u==points[-1]and line[-1]==v
   points+=line[1:]
  foot=xyz[points].astype(int)
  delta=abs(np.diff(foot,axis=0))
  assert len(foot)>8
  assert (delta[:,:2].max(1)==1).all()and max(delta[:,2])<=194 and (components[points]==t[2]).all()
  metres=np.linalg.norm(delta*[s,s,.001],axis=1).sum()
  if metres>55:raise ValueError((t[0],metres))
  if key=='Mezzanine'and t[1]in (3001,3005):
   assert abs(foot[0,2]-foot[-1,2])>3010
   assert 20<=np.sum(delta[:,2]>90)<=24
  if key=='Circle'and t[1]==3208:assert abs(foot[0,2]-foot[-1,2])>=1190
  length+=metres
  print(key,t[0],len(foot),round(metres,3),'m, highest step',max(delta[:,2]),'mm')
  routes.append(dict(name=t[0],camera=t[1],floor=t[2],trace=foot.tolist(),look=t[4],metres=round(float(metres),4)))
  summary.append(dict(name=t[0],samples=len(foot),step=int(max(delta[:,2])),distance=round(float(metres),4),
    start=foot[0].tolist(),end=foot[-1].tolist(),height_mm=int(foot[-1,2]-foot[0,2])))
 # Encode a sorted series of floor samples using deltas. Several independent
 # walk surfaces can share the same horizontal grid address.
 active=sorted(set(v[2]for v in g))
 keys=np.isin(components,active)
 al=xyz[keys]
 body=np.zeros((len(al),4),'<i2');body[:,:3]=al;body[:,3]=components[keys]
 delta=body.copy();delta[1:]-=body[:-1]
 walk=delta.tobytes();illum=lamps.read_bytes()[12:]
 result=dict(**data,key=key,w=width,h=height,points=len(body),routes=routes,levels=active,
     grid=digest(walk),bake=digest(illum),a=b64(walk),b=b64(illum))
 out=W/'banks'/(key+'Field.js');out.parent.mkdir(exist_ok=True)
 put(out,'window.FIELD='+short(result)+';\n')
 return check(key,summary)

def check(key,summary):
 p=W/'banks'/(key+'Field.js');payload=readjs(p)
 walk=un64(payload['a']);illum=un64(payload['b'])
 assert digest(walk)==payload['grid'] and digest(illum)==payload['bake'] and len(illum)==int(np.prod(payload['dims']))*4
 g=np.frombuffer(walk,'<i2').reshape(-1,4).cumsum(0,dtype='i4')
 w=payload['w'];h=payload['h'];v=g[:,1]*w+g[:,0]
 assert len(g)==payload['points'] and min(v)>=0 and max(v)<w*h and np.all(v[:-1]<=v[1:])
 for t,s in zip(payload['routes'],summary):
  q=np.array(t['trace'])
  assert s['samples']==len(q) and q[0].tolist()==s['start'] and q[-1].tolist()==s['end']and len(q)>=8
  assert np.abs(np.diff(q[:,2])).max()==s['step']<=194
  for x,y,z in q:
   j=y*w+x
   assert [x,y,z,t['floor']]in g[np.searchsorted(v,j):np.searchsorted(v,j+1)].tolist()
 assert payload['sha256']==sha(source(key))
 return dict(asset=sha(p),source=payload['sha256'],size=p.stat().st_size,levels=payload['levels'],walkable=len(g),
   lamps=payload['lamps'],dims=payload['dims'],routes=summary)
def run():
 ap=argparse.ArgumentParser();ap.add_argument('rooms',nargs='*')
 ap.add_argument('--check',action='store_true');a=ap.parse_args()
 if not a.check:exe=programs()
 data={}
 for k in a.rooms or NAMES:
  report=H/('Walk'+k+'.json')
  if a.check:result=check(k,read(report)['routes'])
  else:
   result=field(k,exe)
   put(report,result)
  assert result==read(report)
  data[k]=result
 if set(data)!=set(NAMES):return
 desk={}
 for title,order in zip(details17.chapters(),details17.ORDER):
  key=title['code'];mobile=read(H/('Mobile'+key+'.json'));info=read(source(key).with_suffix('.json'))
  assert mobile['source']==data[key]['source']==info['sha256']
  entry=dict(code=key,name=title['name'],cn=title['cn'],label=title['en'],basis=title['basis'],detail=title['detail'],
    frame=info['geometry']['frame'],camera=title['plate'],trips=[t[0]for t in TRIPS[key]],glb=info['file'],
    blend=source(key).stem+'.blend',bytes=mobile['bytes']+data[key]['size'],order=order,
    views={i:details17.COPY[i]for i in order})
  assert set(info['geometry']['views'])=={str(i)for i in order}
  desk[key]=entry
 p=W/'index17.js';content='window.STOPS='+short(desk)+';\n'
 if not a.check:put(p,content)
 assert p.read_text()==content
 print('Verified',len(data),'rooms',sum(len(r['routes'])for r in data.values()),'guided walks')
if __name__=='__main__':run()
