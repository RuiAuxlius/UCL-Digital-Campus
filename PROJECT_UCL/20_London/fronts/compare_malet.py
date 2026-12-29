"""Three station comparison with the frozen assembly around Malet Place.
Blank the same roofs and elevations in all 011-derived ground meshes.
"""
from clip import part
import study as su
from study import g,T,D,np
import ford as site
def main():
    environment=part('ford',((-4.332,-8.137,-.593),(52.264,13.974,25.037)),range(2869,2901))
    print('Context',len(environment[0]),'triangles',flush=True)
    dt=[('face','f4',(3,3)),('color','f4',(4,)),('packet','u4')]
    raw=np.memmap(T/'ford.bin',dt,'r')
    old=raw[(raw['packet']>=2869)&(raw['packet']<=2900)]
    prev=[(old['face'].copy(),np.maximum(old['color'][:,:3],.019))]
    site.build();nextone=su.packets(site.colors)
    print('Previously',len(old),'now',sum(len(r) for r,m in nextone),flush=True)
    for i,(p,t,w,r) in enumerate([
      ((28.34,-82,27.),(23.761,3.117,6.534),57,2.34),
      ((56.112,-11.643,6.416),(36.673,.133,4.973),29.386,1.92),
      ((21.952,-6.22,1.733),(7.781,-.332,4.42),23.301,1.87)]):
     for source,suffix in ((prev,'011'),(nextone,'F')):
      name='Malet'+str(i)+'-'+suffix
      su.render(source+[environment],D/('tests/'+name+'.png'),eye=p,at=t,span=w,w=1034,aspect=r,lights=8)
      for ext in ('.ppm','.tri'):(T/(name+ext)).unlink(missing_ok=True)
      print(name,flush=True)
if __name__=='__main__':main()
