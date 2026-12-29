"""Photographic crop trials on the portable Metal view.
Top and bottom kept, extra horizontal field beyond the edges of the photo.
"""
from views15 import *
from lane_scout import street,lens
sys.path.insert(0,str(D/'tools'))
from registration15 import PLATES
from lantern_fit import frame
def project(p):
 c=p['pose'];f=c[-1]
 w,h=p['size'];cx,cy=p['centre']
 # The native film gate is 16:9. The vertical crop is exact.
 rx=h*16/9
 cx+=(rx-w)/2;w=rx
 u,v,forward=frame(c)
 M=np.eye(4);M[:3,:]=np.array([u,v,-forward,c[:3]]).T
 R=np.zeros((4,4))
 R[0,0]=f*2/w;R[1,1]=f*2/h;R[2,2]=.023/(3500-.023);R[2,3]=3500.*R[2,2];R[3,2]=-1
 R[0,2]=1-2*cx/w;R[1,2]=2*cy/h-1
 VP=R@np.linalg.inv(M)
 return np.r_[VP.T.ravel(),np.linalg.inv(VP).T.ravel(),c[:3],1].astype('f4').tolist()
def tryouts():
 opts={
  2540:((169.17,-58.533,1.452),(169.22,-61.331,.73),17.482),
  2541:((169.17,-58.533,1.452),(169.22,-61.331,.374),15.382),
  2542:((169.17,-58.533,1.452),(169.22,-61.331,.174),17.482),
  2543:((169.298,-56.385,2.578),(169.184,-61.187,.783),17.184),
  2544:((169.298,-56.385,2.578),(169.184,-61.187,1.182),15.984),
  2545:((169.298,-56.385,2.578),(169.184,-61.187,-.229),19.6)}
 def lmn(p):return [185.518-p[0],-11.946-p[1],p[2]]
 for i,t in enumerate([(4.132,-3.559,1.641),(5.141,-3.342,1.72),(6.748,-3.275,1.636),(6.849,-3.847,1.667),
   (7.268,-3.342,1.683),(7.509,-2.491,1.543),(7.947,-2.298,1.569),(6.721,-3.039,1.52),(8.877,-1.361,1.48)]):
  opts[2550+i]=(lmn(t),lmn((9.334,1.337,1.791)),[20.1,21.,18.,19.5,23.,19.67,21.5,17.4,24.36][i])
 return {k:lens(street,*angles) for k,angles in opts.items()}
def output(dest,width,candidate,picks):
 root=B/'UCL_015/bloomsbury';dest=dest.resolve()
 jobs=[]
 bundle={k:project(p)for k,p in PLATES.items()}
 if picks:bundle.update(tryouts())
 for k,pose in bundle.items():
  jobs.append(dict(label=f'view{k}',pose=pose,width=width,weather=0,preset=2,snapshot=True,
          still=True,exact=True,fixed=True,warm=5,frames=1,png=str(dest/f'015-{k}.png'),gate=0. if k==2520 else 1.,iron=0. if k in (2521,2522) else 1.))
 native(root,dest,width,jobs,candidate,'observations')
if __name__=='__main__':output(Path(sys.argv[1]),int(sys.argv[2]),'--preview'in sys.argv,'--extras'in sys.argv)
