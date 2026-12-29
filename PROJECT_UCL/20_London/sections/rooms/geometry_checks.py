"""Check the geometric agreement of 32 independently projected light maps.
Reproject central samples of each depth layer through the other seven lights.
Surface agreement and behind-surface results are physically consistent.
A point in front of a clear sample indicates a potential mismatch, ray
passing a discontinuity, or near clip. Report each direction separately.
"""
from geometry17 import *
import argparse
def unit(d,k):return np.array(d[k],'d')
def unpack(key,rec):
 entry=W/'banks'/(key+'Direct.js')
 data=readjs(entry)
 assert sha(entry)==rec['file'] and data['source']==rec['source'] and data['key']==key
 assert sha(W/'lantern.cpp')==data['script']
 n=data['size'];raw=un64(data['z']);assert digest(raw)==rec['raw']==data['sha256']
 layers=data['config'];maps=np.frombuffer(raw,'<u2').reshape(len(layers),n,n)
 assert n==768 and len(layers)==8
 return layers,[a*(c['far']/65535.)for a,c in zip(maps,layers)]
def plane(p,n,u,v,z):
 k=p['limit']*np.ones_like(z)if p['ortho']else p['limit']*z
 return (unit(p,'eye')+np.outer(z,unit(p,'d'))+
    np.outer(k*((u+.5)*2/n-1),unit(p,'right'))+np.outer(k*((v+.5)*2/n-1),unit(p,'up')))
def project(x,p,n):
 r=x-unit(p,'eye')
 z=r@unit(p,'d')
 width=p['limit'] if p['ortho'] else p['limit']*np.maximum(.001,z)
 u=(r@unit(p,'right')/width+1)*(.5*n)-.5
 v=(r@unit(p,'up')/width+1)*(.5*n)-.5
 return u,v,z
def nearby(u,v,z,b,p):
 n=len(b)
 ok=(u>=2)&(v>=2)&(u<=n-3)&(v<=n-3)&(z>=max(.32,1.6*p['near']))&(z<.995*p['far'])
 if ok.sum()<8:return [0,0,0,0,[]]
 i=u[ok].astype('i');j=v[ok].astype('i');du=u[ok]-i;dv=v[ok]-j;depth=z[ok]
 a=b[j,i];c=b[j+1,i];d=b[j,i+1];e=b[j+1,i+1]
 taps=np.array([a,c,d,e])
 # Exclude depth edges and points beyond a light's useful range.
 regular=(np.ptp(taps,axis=0)<.078)&(taps.max(axis=0)<.999*p['far'])
 if not regular.any():return [0,0,0,0,[]]
 def interpolate(a,c,d,e):
  return ((1-du)*a+du*d)*(1-dv)+((1-du)*c+du*e)*dv
 if p['ortho']:surface=interpolate(a,c,d,e)
 else:surface=1./interpolate(1./a,1./c,1./d,1./e)
 diff=surface[regular]-depth[regular]
 eps=.029
 support=abs(diff)<=eps
 return [len(diff),int((diff< -eps).sum()),int((diff>eps).sum()),int(support.sum()),np.abs(diff[support]).tolist()]
def review(key,rec):
 config,maps=unpack(key,rec)
 rows=[];agree=[];n=len(maps[0])
 for i,(p,data) in enumerate(zip(config,maps)):
  # Alternate phases so coplanar maps with very different slopes are
  # not repeatedly tested against a single line of the raster.
  v,u=np.mgrid[6+(i//3):n-6:3,6+(i%3):n-6:3]
  tested=u.size
  z=data[v,u];valid=(z<.995*p['far'])&(z>p['near']+.062)
  u=u[valid];v=v[valid];z=z[valid]
  x=plane(p,n,u,v,z);pu,pv,pz=project(x,p,n)
  assert np.max(np.abs(pu-u))<.0001 and np.max(np.abs(pv-v))<.0001 and np.max(np.abs(pz-z))<.00001
  for j,(q,b) in enumerate(zip(config,maps)):
   if j==i:continue
   total,hid,miss,hits,span=nearby(*project(x,q,n),b,q)
   assert 0<=total<=tested and total==hid+hits+miss
   rows.append([p['index'],q['index'],total,hid,miss,hits]);agree.extend(span)
 v=np.array(rows,dtype=int);total,behind,miss,shared=map(int,v[:,2:].sum(0))
 quality=dict(considered=total,occluded=behind,in_front=miss,same=shared,bad_ratio=round(miss/total,6),
   median_mm=round(float(np.median(agree))*1000,4),p90_mm=round(float(np.percentile(agree,90))*1000,4))
 print(key,quality,flush=True)
 assert shared>=1000 and len(rows)==56 and quality['median_mm']<2.2
 assert quality['bad_ratio']<.025
 return dict(result=quality,tests=rows,source=rec['file'])
def main(check):
 receipt=T/'Lantern.json';log=read(receipt)
 response={k:review(k,log[k])for k in NAMES}
 report=dict(algorithm=sha(Path(__file__)),input=sha(receipt),layers=32,tolerance_mm=29,views=response)
 f=T/'Reproject.json'
 if check:assert read(f)==report
 else:put(f,report)
if __name__=='__main__':
 arg=argparse.ArgumentParser()
 arg.add_argument('--check',action='store_true');main(arg.parse_args().check)
