"""Multi-view ground study. The 2026 UCL group view is used for building
controls and stone edges only. No relation to people's locations or sizes.
"""
from axis_fit import *
prior=json.loads((D/'survey/portico.json').read_text())['views']['April']
def april():
 w=np.array(prior['target'])-prior['eye']
 p=np.r_[prior['eye'],atan2(-w[0],w[1]),atan2(w[2],hypot(*w[:2])),prior['lens']*1350./36,prior['roll']]
 return p
def p1350(v,xyz):
 return project(v,xyz)+[-135,-34+1350*prior['sy']]
def group():
 # Unshifted origin, with the cast iron rail and lamp posts used as secondary evidence.
 pts=[]
 for j,x in enumerate((19,157,298,438,577,717,858,997,1136,1278)):
  pts.append([(j-4.5)*2.54,.0,5.445,x,115,4])
 for s,x,b in [(-1,122,222),(1,1175,1074)]:
  pts.extend([[s*6.734,-8.588,5.185,x,56,6],[s*6.734,-8.588,3.63,x,177,8],
    [s*6.425,-4.343,5.02,b,113,14]])
 for j in range(3):
  pts.append([.0,-11.14+.3147*j,.165*(j+1),652,446-j*15,18])
 for j,x in enumerate((158,258,357,455,552,653,748,847,945,1042,1140)):
  if j in (0,1,2,10):continue
  pts.append([(j-5)*1.15,-8.12,4.464,x,116,12])
 q=np.asarray(pts)
 def fun(v):
  test=project(v,q[:,:3])-[170,125]
  e=(test-q[:,3:5])/q[:,5:6]
  return np.r_[e.ravel(),(v[2]-1.49)/.29,(v[3]-.0)/.085,v[6]/.01]
 v=least_squares(fun,[0,-32,1.46,0,0.0,1768,0],loss='soft_l1',bounds=([-3,-52,.9,-.25,-.18,1250,-.04],[3,-23,2.2,.25,.18,2740,.04])).x
 print('Group estimated camera',v.round(4))
 print('Group residuals',np.round(abs((project(v,q[:,:3])-[170,125])-q[:,3:5]).mean(0),2))
 G=np.array([[705,767],[376,775],[1036,775],[705,703]])
 ground=inverse(v,G+[170,125],.01)
 print('Group XY',ground.round(2))
 return v,G,q
def ellipse(view,x,y,r):
 d=atan2(y-view[1],x-view[0])
 return np.array([(x,y,.01),(x-r*sin(d),y+r*cos(d),.01),(x+r*sin(d),y-r*cos(d),.01),(x+r*cos(d),y+r*sin(d),.01)])
if __name__=='__main__':
 A=april()
 D1=json.loads((D/'survey/axis.json').read_text())['v']
 T,G,q=group()
 M=np.array([[696,974],[602,975],[789,975],[696,961]])
 px=inverse(A,M+[135,34-1350.*prior['sy']],.01)
 print('April',np.round(px,3).tolist())
 print('Aerial',np.round(inverse(D1,(1098,756),.01),3))
 time=json.load(open(D/'survey/stone.json'))
 mv=np.array(time['solved'])
 # Anchor centre and main radius to the two frontal photographs. Use a
 # weaker y prior from the original oblique fit which was poorly conditioned
 # in depth, and no constraint on the local thickness of the outer course.
 def combined(w,log=False):
  x,y,r=w
  focus=np.array([x,y,.01])
  ac=ellipse(A,x,y,r)
  tc=ellipse(T,x,y,r)
  ea=p1350(A,ac)-M
  et=project(T,tc)-[170,125]-G
  ed=project(D1,focus)-[1098,756]
  if log:print('pixel residuals',np.round(ea,1),np.round(et,1),np.round(ed,1))
  return np.r_[(ea/[6,13]).ravel(),ed/[7.9,11.3],(et/[46,119]).ravel(),(x-mv[7])/.6,(y-mv[8])/3.1,(r-mv[9])/.214,x/.364]
 v=least_squares(combined,[-.2,-25.1,.88],loss='soft_l1').x
 print('Common',v.round(4));combined(v,True)
 print('independent planes')
 for h in (-.1,.0,.1,.2):print(h,inverse(A,M[0]+[135,34],h).round(3))

 import pavement_marker as older
 aerial=np.array(D1)
 dp=np.array([q['xyz']for q in data])
 du=np.array([q['uv']for q in data])
 dw=np.array([q['sd']for q in data])
 # Solve positions from the four sets of control points together. Allow the
 # inclination, roll and focal length to move instead of changing a marker
 # to compensate for an uncertain pose. Weight marked positions separately.
 def bundle(arr,report=False):
  x,y,r=arr[:3]
  a,t,d,rev=arr[3:10],arr[10:17],arr[17:24],arr[24:31]
  before=np.r_[rev,x,y,r]
  f=[]
  f.extend([x/.242,(r-.98)/.16])
  near=np.array([x,y,.01])
  for row in prior['landmarks']:
   sig=4./row['weight']
   if row['name'].startswith(('Rail','Memorial','Cone')):sig=11
   f.extend((p1350(a,row['point'])-row['obs'])/sig)
  f.extend([a[6]/.01,(a[2]-1.716)/.29,(a[5]-30*1350/36)/93])
  f.extend(((project(t,q[:,:3])-[170,125]-q[:,3:5])/q[:,5:6]).ravel())
  f.extend([(t[2]-1.52)/.353,(t[3]-.0)/.085,t[6]/.01])
  f.extend(((project(d,dp)-du)/np.maximum(dw[:,None],4.08)).ravel())
  f.extend([d[6]/.059,(d[5]-1640)/390])
  for *pts,ix,iy,sx,sy,name in older.markers(before):
   e=older.project(before,pts)-[ix,iy]
   f.extend(e/[sx,sy])
  f.extend((rev[[2,5,6]]-[1.53,1264.,0.])/[.343,86.,40.])
  ea=p1350(a,ellipse(a,x,y,r))-M
  et=project(t,ellipse(t,x,y,r))-[170,125]-G
  ed=project(d,near)-[1098,756]
  f.extend((ea/[[3.7,5.],[3.7,12.],[3.7,12.],[7.,8.]]).ravel())
  f.extend((et/[[10.,12.],[8.,17.],[8.,17.],[16.,13.]]).ravel())
  f.extend(ed/[4.8,5.7])
  if report:
   print('bundle',np.array([x,y,r]).round(3))
   print('UCL aerial',np.round(ed,3),'April',np.round(ea,2).tolist(),'Feb',np.round(et,2).tolist())
   ad=np.array([p1350(a,row['point'])-row['obs']for row in prior['landmarks']])
   print('April fit',np.median(np.linalg.norm(ad,axis=1)),np.mean((ad*ad).sum(1))**.5,'prior',np.median([np.linalg.norm(q['diff'])for q in prior['landmarks']]))
   print('Drone fit',np.median(np.linalg.norm(project(d,dp)-du,axis=1)))
   print('UCL positioning',older.project(before,near)-[393,544])
   print('Calibrated cameras',*[v.round(3).tolist()for v in [a,t,d,rev]])
   return dict(method='Ground plane, west colonnade 2.54m pitch. Soft L1 multi-view reconstruction. Unsurveyed.',xyr=[x,y,r],
     April=dict(camera=info(a,1350),params=list(a),coords=M.tolist(),offsets=ea.tolist(),landmark_offsets=ad.tolist()),
     UCL_Feb=dict(camera=info(t,1280),params=list(t),coords=G.tolist(),offsets=et.tolist()),
     UCL_roof=dict(camera=info(d),params=list(d),coords=[1098,756],offset=ed.tolist(),landmark_offsets=(project(d,dp)-du).tolist()),
     UCL_March=dict(raw=before.tolist(),centre=(older.project(before,near)-[393,544]).tolist()))
  return f
 b=least_squares(bundle,np.r_[v,A,T,aerial,mv[:7]],loss='soft_l1',f_scale=1.6,max_nfev=240)
 data_out=bundle(b.x,True)
 if '--save'in sys.argv:(D/'survey/axis_ties.json').write_text(json.dumps(data_out,indent=1))
