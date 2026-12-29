"""Render light-space maps from the same room model as the WebGL walk.
No local-space map includes a perspective from an audience or film camera.
All lengths are in metres. These maps provide an approximate real-time
direct term, distinct from the path traced, motion-blurred prints.
"""
from geometry17 import *
import argparse
# Original lamp index, half field slope, far clip (m), photometric trim.
ORDER={
 'Mezzanine':[(94,12,65,1.),(95,1.45,12,.92),(121,.56,12,1.),(120,.49,11,.86),(117,1.23,13,.74),(129,.31,11,.95),(125,.64,10,.95),(126,1.28,13,1.)],
 'Windows':[(550,19.5,88,1.),(569,1.12,24,.99),(570,1.12,24,.99),(571,1.12,24,.99),(6,1.15,8,1.26),(7,1.15,8,1.26),(8,1.15,8,1.26),(9,1.15,8,1.26)],
 'Circle':[(41,1.1,16,.8),(43,1.24,16,.45),(231,1.13,19,1.3),(219,1.13,19,1.3),(77,1.71,12,1.45),(73,1.24,15,1.44),(76,1.24,15,1.44),(42,1.24,18,.68)],
 'Panel':[(258,1.3,14,2.2),(259,1.14,17,2.4),(224,1.1,18,1.92),(212,1.1,18,1.92),(265,.45,21,1.45),(262,.97,18,1.38),(263,.414,14,1.5),(264,.396,14,1.61)]}
N=768
def norm(a):return a/np.linalg.norm(a)
def describe(data,key):
 cfg=[]
 for number,h,f,trim in ORDER[key]:
  l=data.lights[number];d=norm(np.array(l['d']));eye=np.array(l['p'])
  ortho=l['kind']=='SUN'
  if ortho:eye=(np.array((35.56,71.5,4))-37*d)if key=='Mezzanine'else(np.array((-18.8,43.5,5))-51*d)
  x=norm(np.cross(d,(0,1,0)if abs(d[2])>.99999 else(0,0,1)))
  # The glTF lighting extras only store the cone angle of SPOT lights.
  # Recover the area spreads from forumcross16 and sidelight16.
  spreadDeg={'Step slot':16.4,'North slot':15.2,'Step turn':8.2,'Pier':16.9,'Suspended flight':59.27}
  focus=next((deg for title,deg in spreadDeg.items()if l['name'].endswith(title)),0.) if key=='Mezzanine'else 0.
  y=norm(np.cross(x,d))
  assert abs(x@d)<1e-8 and abs(y@x)<1e-8
  spread=math.sqrt(np.prod(l['size']))*.5
  cfg.append(dict(index=number,name=l['name'],eye=eye.tolist(),right=x.tolist(),up=y.tolist(),d=d.tolist(),
           limit=h,far=f,near=.16 if ortho else .097,ortho=ortho,color=l['rgb'],power=l['watt'],trim=trim,
           radius=spread,aperture=[l["size"][0]*.5,l["size"][1]*.5,math.tan(math.radians(focus*.5)),0.],cosine=math.cos(l['angle']*.5)if l['kind']=='SPOT'else -1.))
 return cfg
def members(data):
 # Compact finish group. The material order and the models are linked
 # by the SHA above. This table affects every occurrence in every view.
 def tag(name):
  if name=='weCarpet':return 1
  if name.endswith(('House   /   Mask','House   /   Ink','House   /   Black','House   /   Charcoal')):return 2
  if name.endswith(('House   /   Apricot','House   /   Ochre','House   /   Thread','House   /   Tub')):return 3
  if 'Stained board' in name:return 4
  if name.endswith('opaline diffuser'):return 5
  if name.endswith(('jb16Ceiling','jb16Chalk')):return 6
  if name.endswith(('jb16Float','jb16Glass','Court   /   pane','Court   /   tinted')):return 7
  if 'Dressed limestone facing' in name:return 8
  if 'Mezzanine •' in name:return 9
  if any(x in name for x in ('Oiled oak ','Quarter sawn','Seasoned ash')):return 10
  if name.endswith('low iron'):return 11
  if name.endswith(('bt16Opera','bt16Piping','bt16Fraise','bt16Garnet','bt16Berry')):return 12
  if name=='pitBlack':return 13
  if name=='orDeck':return 14
  if name.startswith('C8 • Ink, hot foil'):return 15
  return 0
 return [tag(m['name'])for m in data.materials]
def stops(key):
 c=read(H/(key+'.json'))['cameras']
 return {idx:float(v['exposure'] if 'exposure' in v else v['camera']['ev']) for idx,v in c.items()}
def fit(key,data,exe,cfg):
 out=TMP/(key+'.lantern');limit=EXT[key][0];total=0
 with sp.Popen([str(exe),str(out)],stdin=sp.PIPE)as p:
  send=p.stdin.write
  send(struct.pack('<ii',N,len(cfg)))
  for v in cfg:
   send(struct.pack('<16f',*v['eye'],*v['right'],*v['up'],*v['d'],v['limit'],v['far'],v['near'],int(v['ortho'])))
  for i,m in enumerate(data.meshes):
   mat=data.inside(i,limit).astype('<f4')
   if not len(mat):continue
   for prim in m['primitives']:
    material=data.materials[prim['material']]
    alpha=material['pbrMetallicRoughness']['baseColorFactor'][-1]
    if alpha<.63 or ('glass'in material['name'].lower()and alpha<.95):continue
    xyz=data.attr(prim['attributes']['POSITION']);ids=data.attr(prim['indices']).astype('<u4')
    send(struct.pack('<3i',len(xyz),len(ids),len(mat)))
    send(xyz.tobytes());send(ids.tobytes());send(mat.tobytes());total+=len(ids)*len(mat)
  send(struct.pack('<i',0));p.stdin.close()
  r=p.wait()
  if r:raise RuntimeError((key,'direct illumination',r))
 b=out.read_bytes()
 assert len(b)==2*N*N*len(cfg) and total>3500000,(len(b),total)
 return dict(key=key,source=data.hash,config=cfg,size=N,ev=stops(key),bytes=len(b),sha256=digest(b),faces=total,
    shaderInput='Light-space linear metres / far',script=sha(W/'lantern.cpp'),z=b64(b))
def validate(bank,key,data,cfg):
 assert bank['key']==key and bank['source']==data.hash and bank['script']==sha(W/'lantern.cpp') and bank['config']==cfg and bank['ev']==stops(key)
 b=un64(bank['z']);n=bank['size'];assert len(b)==bank['bytes']and n==N and digest(b)==bank['sha256']
 m=np.frombuffer(b,'<u2').reshape(len(cfg),n,n)
 metrics=[]
 for v,pix in zip(cfg,m):
  depth=pix.astype('f')*(v['far']/65535.)
  assert depth.min()>=v['near']-.02
  values=np.percentile(depth[::3,::3],(3,25,50,75,98))
  row=dict(lamp=v['index'],name=v['name'],m=values.round(3).tolist(),coverage=round(float((pix<65535).mean()),5),centre=round(float(depth[N//2,N//2]),4))
  assert row['coverage']>.015 and np.ptp(values)>.005,row
  metrics.append(row)
 print(key,bank['faces'],len(bank['z']),[(r['lamp'],round(r['coverage']*100),round(r['m'][2],2),r['centre'])for r in metrics])
 return metrics
def probe(exe):
 # A clipped foreground triangle, oblique receiver, a second transformed
 # instance and the same tests with an orthographic projection.
 binary=bytearray(struct.pack('<ii',64,2))
 for flat in (0,1):
  binary+=struct.pack('<16f',0,0,0,1,0,0,0,1,0,0,0,1,1,10,.1,flat)
 xyz=np.array([[-4,-4,2],[4,-4,4],[-4,4,2],[4,4,4],[.01,-.05,-.2],[.15,-.04,.4],[.06,.12,.4]],'<f4')
 ids=np.array([[0,1,2],[1,3,2],[4,5,6]],'<u4')
 mat=np.array([np.eye(4)[:3],np.eye(4)[:3]],'<f4');mat[1,0,3]=17
 binary+=struct.pack('<3i',len(xyz),len(ids),len(mat))+xyz.tobytes()+ids.tobytes()+mat.tobytes()+struct.pack('<i',0)
 out=TMP/'shadow_sanity.depth';sp.run([str(exe),str(out)],input=binary,check=True)
 m=np.fromfile(out,'<u2').reshape(2,64,64)/65535*10
 for i in (4,9,22,38,51):
  x=(i+.5)/32-1
  assert abs(m[0,12,i]-3/(1-.25*x))<.00009 and abs(m[1,12,i]-(3+.25*x))<.00009
 assert (m[:,28:36,:]<.5).sum()>4 and m.min()>.099
 print('Visibility, clipping, affine instances, plane depth OK')
def main():
 arg=argparse.ArgumentParser();arg.add_argument('--draft',action='store_true');arg.add_argument('--check',action='store_true')
 arg.add_argument('--rooms',nargs='+',default=list(NAMES),choices=NAMES)
 a=arg.parse_args()
 exe=TMP/'lantern'
 sp.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',str(W/'lantern.cpp'),'-o',str(exe)],check=True)
 probe(exe)
 log={};report=T/('Lantern-test.json'if a.draft else'Lantern.json')
 for key in a.rooms:
  model=Model(key);cfg=describe(model,key)
  p=(TMP if a.draft else W/'banks')/(key+'Direct.js')
  bank=readjs(p)if a.check else dict(**fit(key,model,exe,cfg),members=members(model))
  assert bank['members']==members(model) and max(bank['members'])>0
  metrics=validate(bank,key,model,cfg)
  if not a.check:put(p,'window.DIRECT='+short(bank)+';\n')
  log[key]=dict(source=model.hash,file=sha(p),script=bank['script'],raw=bank['sha256'],geometry=bank['faces'],maps=metrics)
  del bank,model
 if a.check:assert all(read(report)[key]==v for key,v in log.items())
 elif len(log)==4:put(report,log)
if __name__=='__main__':main()
