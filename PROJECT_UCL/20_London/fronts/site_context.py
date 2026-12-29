"""Offline survey reel: precise glTF, connected street, wider shadow casters.
Reads the 011 scene and 011 Bloomsbury and district height fields. No network.
"""
from study import *
import base64,hashlib,argparse,importlib
def h(b):return hashlib.sha256(b).hexdigest()
def city(mod):
 lookup=json.loads((D/'climate/assets/surface.json').read_text())
 rows={row['region']:row for row in lookup['sheets']}
 # 161 m out in front and 20 m behind. Sample the tighter DSM where available.
 s=.75;w=325;t=245;ox=-111.;oy=-162.
 y,x=np.mgrid[0:t,0:w];x=ox+(x+.5)*s;y=oy+(y+.5)*s
 heights=np.zeros_like(x);c,v=math.cos(mod.ang),math.sin(mod.ang)
 X=c*x-v*y+mod.foot[0][0];Y=v*x+c*y+mod.foot[0][1]
 for what in ('london','campus'):
  p=D/'climate/assets'/(what+'.grid')
  assert rows[what]['sha256']==h(p.read_bytes())
  magic,ww,hh,nz,ratio,fields,x0,y0,dx,ds=struct.unpack('<6I4f',p.open('rb').read(40))
  assert magic==0x55434c33 and fields==5
  a=np.memmap(p,'<u2','r',offset=40,shape=(hh,ww,5))
  i=np.floor((X-x0)/ds).astype('i4');j=np.floor((Y-y0)/ds).astype('i4')
  keep=(i>=0)&(i<ww)&(j>=0)&(j<hh)
  heights[keep]=a[j[keep],i[keep],0]*.01
  print(what,ds,int(keep.sum()),flush=True)
 # Remove the small area represented by fully three-dimensional foreground
 # triangles. Trees are stored in a separate channel, not treated as masonry.
 heights[((x>-6.5)&(x<28.3)&(y>-6.8)&(y<6.5))|(heights<3.05)]=0.
 # Merge adjacent 0.75 m cells if their heights agree to within 10 cm.
 z=heights.round(1)
 tris=[]
 def quad(a,b,c,d):tris.extend([a,b,c,a,c,d])
 for j in range(t):
  cuts=np.r_[0,np.flatnonzero(np.diff(z[j]))+1,w];l=oy+s*j;r=l+s
  for i,k in zip(cuts[:-1],cuts[1:]):
   if not z[j,i]:continue
   x1=ox+s*i;x2=ox+s*k;u=z[j,i]
   quad((x1,l,u),(x2,l,u),(x2,r,u),(x1,r,u))
 for j,i in zip(*np.nonzero(z[:,1:]!=z[:,:-1])):
  a,b=z[j,i:i+2];q=ox+s*(i+1);d=oy+s*j
  quad((q,d,a),(q,d,b),(q,d+s,b),(q,d+s,a))
 for j,i in zip(*np.nonzero(z[1:]!=z[:-1])):
  a,b=z[j:j+2,i];q=ox+s*i;d=oy+s*(j+1)
  quad((q,d,a),(q,d,b),(q+s,d,b),(q+s,d,a))
 return np.array(tris,dtype='f4').reshape(-1,3,3),{k:rows[k]['sha256']for k in ('london','campus')}
def pack(array,scale):
 a=np.rint(array*scale)
 assert np.abs(a).max()<=32767
 return a.astype('<i2').tobytes()
def put(mod,tag,check):
 spec=json.loads((F/(mod.name+'.json')).read_text())
 b=(D.parent/'17_Exports/London/Workshop'/(mod.name+'.glb')).read_bytes()
 assert spec['sha256']==h(b)
 from clip import part
 v,c=part(tag);centres=v.mean(axis=1)
 lamp=(centres[:,1]<-2.74)&(centres[:,2]>.288)
 v=np.concatenate((v[~lamp],v[lamp]));c=np.concatenate((c[~lamp],c[lamp]))
 geom=pack(v,512);cols=(np.clip(c,0,1)**(1/2.2)*255+.5).astype('u1').tobytes()
 terrain,grids=city(mod);land=pack(terrain,128)
 meta=dict(sha256=h(b),adjacent=int(np.sum(~lamp)),lamp=int(lamp.sum()),district=len(terrain),grids=grids,yaw=mod.ang,bounds=[spec['lower'],spec['upper']],origin=mod.foot[0],meshTriangles=spec['triangles'])
 data=b'window.STREET='+json.dumps(meta,separators=(',',':')).encode()+b';\n'
 for k,r in [('GLB',b),('LANE',geom),('COLOR',cols),('MASS',land)]:
  data+=b'window.STREET.'+k.encode()+b"='"+base64.b64encode(r)+b"';\n"
 path=F/(tag+'.b64.js');print(path.name,len(data),meta)
 if check:assert path.read_bytes()==data
 else:path.write_bytes(data)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('module');p.add_argument('tag');p.add_argument('--check',action='store_true')
 a=p.parse_args();put(importlib.import_module(a.module),a.tag,a.check)
