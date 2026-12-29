"""Limestone and blue-grey bands associated with the February 2026 inset.
Fit the geometry to the independent photographic response, not a circle decal.
"""
from axis_map import *
axis=json.loads((D/'survey/axis_ties.json').read_text())
# Anchor readings in the survey plot. Keep arcs and tangents separate, no
# circular extrapolation through the obscured cafe furniture or lawns.
STONES=[
 [(397,349),(407,326),(437,313),(465,326),(474,350)],
 [(341,336),(357,306),(390,280),(420,270),(455,270),(495,289),(519,318),(532,355)],
 [(332,260),(374,236),(432,225),(499,235),(548,268),(583,312)],
 [(288,234),(339,205),(381,193),(441,189),(515,199),(584,237),(621,272)],
 [(271,194),(340,167),(408,157),(473,157),(551,171),(605,195),(679,245)],
 [(296,141),(372,128),(475,127),(555,137),(643,166),(688,188)],
 [(275,110),(353,99),(480,96),(560,101),(643,120),(730,147)],
 [(227,81),(331,75),(536,75),(622,78),(707,86)],
]
# Lateral returned course. The reflection beyond the principal axis is an
# interpretation. This is the south side of the open court.
FLANK=[(520,342),(567,323),(594,304),(634,274),(668,243),(699,201),(721,148)]
def metric(x,y):return (x-438)/20.,(16-y)/20.-9.
def chain(p):return np.transpose(metric(*np.asarray(p).T))
def circle(p):
 x,y=p.T;X,Y,k=np.linalg.lstsq(np.column_stack([2*x,2*y,x*0+1]),x*x+y*y,rcond=None)[0]
 return np.array([X,Y,sqrt(k+X*X+Y*Y)])
def treat(stone):
 x,y,r=circle(chain(stone))
 print('Centre/R',np.round([x,y,r,y+r],2))
def locate(stone,resp):
 p=chain(stone)
 c=circle(p)
 x,y,G,F=resp
 def angles(c):
  return np.unwrap(np.arctan2(p[:,1]-c[1],p[:,0]-c[0]))
 theta=angles(c)
 candidates=[]
 for i in range(5):
  first,last=angles(c)[[0,-1]]
  anglesAt=np.linspace(first,last,int(abs(first-last)*c[2]*10+1))
  n=np.stack((np.cos(anglesAt),np.sin(anglesAt)),1)
  step=np.linspace(-max(.336-.021*i,.187),max(.336-.021*i,.187),49)
  sample=c[:2]+n[:,None,:]*(c[2]+step[None,:,None])
  px=(sample[:,:,0]+21.)*20
  py=(-9-sample[:,:,1])*20
  val=map_coordinates(F,np.stack((py,px)),order=1)
  best=np.argmax(val-1.719*(step[None,:]/.31)**2,axis=1)
  wgt=np.max(val,axis=1)
  ok=wgt>3.1
  p1=sample[np.arange(len(sample)),best][ok]
  def fun(b):return np.r_[np.linalg.norm(p1-b[:2],axis=1)-b[2],(np.linalg.norm(p-b[:2],axis=1)-b[2])*.67]
  fit=least_squares(fun,c,loss='soft_l1',f_scale=.058);c=fit.x
 error=abs(np.linalg.norm(p1-c[:2],axis=1)-c[2])
 q=angles(c)
 raw=np.quantile(error,.5)
 print('centre, radius, high',np.round([*c,c[1]+c[2]],3),'angles',np.round([q[0],q[-1]],3),'n',len(p1),'p50',round(raw,3))
 return dict(circle=c.round(5).tolist(),ab=q[[0,-1]].round(6).tolist(),pulses=len(p1),median_trace_m=round(raw,4))
def survey():
 v=axis['UCL_roof']['params']
 p=response(v)
 return [locate(g,p)for g in STONES+[FLANK]]
if __name__=='__main__':
 model=survey()
 if '--save'in sys.argv:
  (D/'survey/radials.json').write_text(json.dumps(dict(arcs=model[:-1],flank=model[-1],coords='Metres in the column frame, not measurements. p50 is the offset of the 1D luminance peaks from the fitted curves, conditional on the fitted camera.'),indent=1))

