import numpy as np
pts=[
(-.7945,.27,2.856,421,91),(.7945,.27,2.856,809,25),
(-.7235,.243,2.755,441,127),(.7235,.243,2.755,768,68),
(-.5055,.233,2.218,465,235),(.5055,.233,2.218,753,205),
(-.5055,.233,.03,464,651),
(-.406,.067,1.967,563,277),(.406,.067,1.967,703,264),
(.942,.257,2.033,844,217),(1.5325,.257,2.033,972,207),
(1.5325,.257,1.181,972,404),(.942,.257,1.181,844,403),
(1.418,.267,1.10,956,420),(1.418,.267,.846,956,488),
(-.834,.2,1.073,422,429),(-1.998,.89,1.073,136,471)]
def project(p,pts=pts):
 u,d,z,x,y=np.array(pts).T
 E,B,H,a,f=p
 X=(E-d)*np.cos(a)+(u-B)*np.sin(a)
 r=(d-E)*np.sin(a)+(u-B)*np.cos(a)
 return np.array([500+r*f/X,333-(z-H)*f/X]).T
def residuals(p):return(project(p)-np.array(pts)[:,3:]).ravel()
def solve(q,iterations=30):
 q=np.array(q,'d')
 rate=1.e-6
 for i in range(iterations):
  r=residuals(q);M=np.vstack([(residuals(q+b)-r)/rate for b in np.eye(len(q))*rate]).T
  k=np.linalg.lstsq(M,r,rcond=None)[0];u=1.
  while np.linalg.norm(residuals(q-u*k))>np.linalg.norm(r)and u>=.01:u*=.5
  q-=k*u
  if np.linalg.norm(k)<.0001:break
 print(q,'rms',np.sqrt((residuals(q)**2).mean()*2))
 print('Cam',(-5.711+q[0],29.758+q[1],1.228+q[2]),'target',(-5.441,29.758+q[1]+(q[0]-.27)*np.tan(q[3]),1.228+q[2]),'lens',q[4]*.036)
 print(np.hstack([np.array(pts)[:,3:],project(q).round(1)]))
 return q
if __name__=='__main__':solve((3.,1.7,1.6,-.48,838))

