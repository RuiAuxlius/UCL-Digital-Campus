"""Experimental public-view fit on small controls. Review only."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import resource
np.set_printoptions(suppress=True,precision=2)
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parents[1]/'tools'))
from arcadeprofile16 import EDGES,CHECK,BAYS,X,Z,END,ENTRY,PIERS,project,basis,remaining,targets,WINS

# Bounds in native 498 x 332 UCL image. Coordinates are approximate.
art=np.array([[229.2,56,93.4,13],[261.4,52,92.7,15],[300.2,45.6,91.8,19],[347.3,39.7,91.4,22],[407.7,33,90,28],[481.56,24.5,89.8,34]])
lamps=np.array([[53.5,15.5,31],[78.3,1.2,30.1],[146.2,24.4,23.3],[180.8,11.4,25.8],[214.,32.,19.5],[252.,23.2,22],[368.0,.3,35.]])
doc=json.loads((base.parents[1]/'fronts/bentham16_arc.json').read_text())
def proj(q,v):
    rel=(v-q[:3])@basis(q)
    return rel[:,:2]*[-q[6],q[6]]/np.minimum(-.015,rel[:,2,None])+q[7:9]
def vp(q,axis=0):
    m=basis(q)[axis]
    return m[:2]*[-q[6],q[6]]/m[2]+q[7:9]
def vcart(art):
    x,y,z,t=art.T
    p=np.polyfit(x,y,1);q=np.polyfit(x,z,1)
    vx=(q[1]-p[1])/(p[0]-q[0])
    return np.array([vx,np.polyval(p,vx)])
def oldcam():
    B=np.array(doc['basis']);f=-B[:,2]
    yaw=np.arctan2(f[1],f[0]);pitch=np.arcsin(f[2])
    roll=np.arcsin(B[2,0]/np.cos(pitch))
    return np.r_[np.array(doc['eye'])-[0,0,Z],yaw,pitch,roll,doc['fx'],doc['centre'],doc['spring'],doc['rise']]
def ellipse(q,j):
    lo,hi=BAYS[j]
    t=np.linspace(0,np.pi,113)
    y=(lo+hi)*.5-(hi-lo)*.5*np.cos(t);z=q[9]+q[10]*np.sin(t)
    v=np.stack((np.full(len(y),X),y,z),axis=1)
    path=np.vstack(([X,lo,1.21],v,[X,hi,1.21]))
    return proj(q,path)
def arcerr(q,k):
    return np.r_[remaining(ellipse(q,k),EDGES[:11]),remaining(ellipse(q,k+1),EDGES[11:])]
windows,observed,weights=targets()
def werr(q,j):
    new=windows.copy()
    new[:,1]+=3.97875*(j-1)
    return proj(q,new)-observed
def cpt(q):return proj(q,np.array([[X,END,4.744]]))[0]
def mstory(q):
    # Advance camera rays to the fixed depth of the right-hand wall.
    def cast(uv,h,axis):
       ray=np.c_[(uv[:,:2]-q[7:9])/np.array([q[6],-q[6]]),-np.ones(len(uv))]@basis(q).T
       t=(h-q[axis])/ray[:,axis,None]
       return q[:3]+t*ray
    m=cast(art[:,:2],END,1)
    n=cast(art[:,[0,2]],END,1)
    a=cast(lamps,4.483,2)
    return (m,n,a)
def stats(q,k,j):
    norms=np.linalg.norm(arcerr(q,k),axis=1)
    winds=np.linalg.norm(werr(q,j),axis=1)
    def rms(a):return float(np.sqrt(np.mean(a*a)))
    return np.round([rms(norms),rms(norms[CHECK]),rms(winds),*cpt(q),*vp(q)],3)
def initial():
    q=oldcam()
    print('old',q,stats(q,2,1),vcart(art))
    for i in mstory(q):print(i)
def solve(k,j,prior=1.,weight=1.,wc=1.,index=0):
    q0=np.array([.82,41.8,1.673,2.29,-.144,0.,370.,249.,166.,2.975,1.27])
    if index==1:q0=np.r_[oldcam()];q0[3]=2.34
    if index==2:q0=np.array([1.44,43.9,1.687,2.57,-.166,0.,411.,249.,166.,2.975,1.27])
    span=np.array([6.,7.,.28,.62,.203,.042,171.,6.,6.,.024,.025])
    lo=np.array([-5.99,38.52,1.18,1.731,-.501,-.14,162.,225.,140.,2.88,1.17])
    hi=np.array([10.9,53.94,2.21,3.068,-.034,.14,819.,273.,187.,3.07,1.37])
    fit=np.setdiff1d(np.arange(len(EDGES)),CHECK)
    aim=vcart(art)
    def cost(q):
       a=arcerr(q,k)[fit]
       b=werr(q,j)
       c=cpt(q)-[229,25]
       return np.r_[a.ravel()/1.72,b.ravel()*weight/2.31,c*wc/[6.,8.],(vp(q)-aim)*prior/[24.,5.],(q-q0)/span]
    sol=least_squares(cost,q0,bounds=(lo,hi),ftol=1.e-9,xtol=1.e-9,max_nfev=260)
    return sol.cost,sol.x
if __name__=='__main__':
    initial()
    for k in range(3):
      for j in (0,1):
        c,v=solve(k,j)
        print(k,j,round(c,3),v,stats(v,k,j))
    print('mem',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
