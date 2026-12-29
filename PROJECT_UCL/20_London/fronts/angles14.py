"""Candidate eye-level views in the assembled campus. 9:16 sensor crop."""
from views14 import *
import ramsay14 as hall, landings14 as stair, ioe14 as ioe
import repath14
def lens(site,pos,aim,mm):
 eye,at=repath14.world([pos,aim],site)
 def unit(v):return v/np.linalg.norm(v)
 f=unit(at-eye);u=unit(np.cross(f,[0,0,1]));v=np.cross(u,f)
 M=np.eye(4);M[:3,:]=np.array([u,v,-f,eye]).T;R=np.zeros((4,4))
 R[0,0]=mm/18;R[1,1]=mm/18*16/9;R[2,2]=.023/(3500-.023);R[2,3]=3500.*R[2,2];R[3,2]=-1
 VP=R@np.linalg.inv(M)
 return np.r_[VP.T.ravel(),np.linalg.inv(VP).T.ravel(),eye,1].astype('f4').tolist()
def plan():
 out=[]
 for x,y,z in ((41,-8,8),(40,-12,11.57),(43,-7,8.27),(36,-13.45,11.6),(38,-11,1.63),(30,-13,7.81),(38,-12.8,6.4),(29,-10,1.62),(49,-6,12.3)):
  out.append(lens(hall,(x,y,z),(21.84,5.34,11.01 if z>5 else 8.46),17.3))
 for x,y,z in ((-3.411,-7.26,1.64),(-7.379,-8.21,1.67),(-4.5,-8.285,1.675),(-4.417,-7.608,1.574)):
  out.append(lens(hall,(x,y,z),(-4.771,.102,2.656),21.))
 for x,y,z in ((7.19,-3.46,1.64),(9.38,-3.57,1.65),(7.68,-4.76,1.63),(5.34,-4.57,1.64),(-3.85,-4.54,1.69)):
  out.append(lens(stair,(x,y,z),(1.03,.0,2.478),20.))
 for x,y,z in ((2.92,10.77,1.704),(1.895,10.433,1.69),(2.491,10.834,1.719)):
  out.append(lens(stair,(x,y,z),(2.141,14.748,1.627),21.3))
 for x,y,z in ((3.709,12.46,16.69),(3.101,11.025,16.676),(1.988,10.647,16.61)):
  out.append(lens(stair,(x,y,z),(2.854,15.591,17.167),17.7))
 return out
if __name__=='__main__':
 q=[]
 out=D/'tests/RoomsBores';out.mkdir(exist_ok=True,parents=True)
 for i,frame in enumerate(plan()):
  q.append(dict(label='candidate'+str(i),pose=frame,width=848,weather=0,preset=1,exact=True,still=True,fixed=True,warm=2,frames=1,png=str(out/f'014-{8000+i}.png')))
 for i,(key,frame)in enumerate(sorted(poses(B/'UCL_014'/'bloomsbury').items())):
  if key in (64,65,740,741,742,743,744,745,746,747,748,749,750,751,752,753,754,755,756,757,501,502,506,530,539,1440,1442,1454,1740,1750):
   q.append(dict(label=str(key),pose=frame.tolist(),width=848,weather=0,preset=1,exact=True,still=True,fixed=True,warm=2,frames=1,png=str(out/f'014-{key:04d}.png')))
 queue=out/'plan.json';queue.write_text(json.dumps(q))
 subprocess.run([B/'LondonTrial','--pace',B/'UCL_014/bloomsbury',B/'londonTrial.metal','848',queue],check=True)
