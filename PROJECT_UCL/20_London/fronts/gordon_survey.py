"""Gordon Square, north from Dr Williams's Library.
Check the ordering of the five pairs, window heads and eaves in street photographs.
This is an overdetermined fit of a small typological model, not a measured survey.
Input: local, 1 m EA last-return and terrain raster; OSM footprint; digitised
landmarks in Paul the Archivist's 2017 Wikimedia Commons street views.
No image is needed for the numerical reconstruction.
"""
import sys,math,json,hashlib
from pathlib import Path
from math import sin,cos,atan2
import numpy as np
from scipy.optimize import least_squares
from shapely.geometry import Polygon,Point
F=Path(__file__).resolve().parent;D=F.parent
sys.path.insert(0,str(D/'survey'))
import topography as dem
origin=np.array([134.575,86.449]); ang=atan2(.01764,-1.);c=cos(ang);s=sin(ang)
ways={v['id']:v for v in json.loads((D.parent/'19_Campus/geo/ways.json').read_bytes())}
ids=[557825760-i for i in range(16,26)]+[875290550,875290549]
def uv(v):return ((np.array(v)-origin)@np.array([[c,-s],[s,c]]))
def line(k):return uv(ways[k]['xy'])
left=[line(i)[line(i)[:,1]<1,0].min() for i in ids[:10]]+[line(ids[9])[line(ids[9])[:,1]<1,0].max()]
# Manual landmarks. Widths in the inspection display. Height is width * .75.
# Format: first house, first light, category and measured centres. idx L-R 0..2
# at pedestrian eye. Cases below windows loosely fitted. Blurred marks get
# the same robust loss as clean ones. Facade landmarks on glazing, not the iron.
views=[
 (2,1313,30,(-1.5,-16.,1.672,.57,.352,-.022),[
 (16,1,'glhead',[(304,645),(462,661),(611,679),(717,689),(817,702)]),
 (16,1,'glfoot',[(293,827),(455,831),None,(715,838),(814,840)]),
 (16,0,'first',[(189,331),(350,374),(495,409),(624,448),(725,477),(818,501)]),
 (16,0,'sill',[(211,219),(363,265),(500,317),(625,355),(729,388),(811,415)]),
 (16,0,'second',[(224,83),(374,142),(509,198),(628,246),(732,280),(813,312)]),
 (16,2,'third',[(511,29),(629,90),(722,138),(804,180)]),
 (16,2,'band',[(506,125),(624,178),(722,220),(801,253)]),
 (16,0,'crest',[(212,264),(378,309),(493,349),(639,386),(727,418),(826,442)]),
 (16,0,'bal',[(190,550),(359,575),(510,599),(641,619),(749,637),(835,648)]),
 (17,0,'door',[(604,888)]),
 (17,0,'bar',[(608,724)]),
 (17,2,'corner',[(875,654)])]),
 (3,1100,30,(1.,-15.,1.64,.92,.266,.019),[
 (17,1,'glhead',[None,(161,508),(264,514),(340,528),(409,538),(471,548),(521,555),(566,560)]),
 (17,2,'glfoot',[(148,641),None,(332,638),(404,641),None,(515,648),(562,647)]),
 (17,1,'first',[(96,235),(205,278),(291,340),(363,360),(425,377),(486,395),(531,409),(578,421)]),
 (17,1,'sill',[(98,155),(203,206),(289,260),(368,288),(424,311),(485,338),(539,360),(578,378)]),
 (17,1,'second',[(113,31),(212,85),(297,156),(377,202),(428,236),(489,265),(535,296),(576,315)]),
 (18,0,'third',[(312,41),(379,83),(438,123),(493,163),(537,189),(578,215)]),
 (18,0,'band',[(307,102),(373,145),(429,178),(491,220),(536,242),(574,267)]),
 (18,0,'bal',[(307,473),(382,489),(453,506),(514,518),(559,527),(601,534)]),
 (18,0,'door',[(260,675)]),(19,0,'door',[(471,671)]),
 (18,0,'bar',[(268,551)]),(19,0,'bar',[(467,577)]),
 (20,0,'crest',[(632,404),(678,420),(714,441),(745,460),(775,474),(806,488)]),
 (17,2,'corner',[(252,452)]),(20,0,'corner',[(596,526)]),(20,0,'eaves',[(595,171)])]),
 (4,1160,30,(13.,-15.,1.625,.777,.281,.015),[
 (18,2,'glhead',[(18,499),(214,518),(352,535),(471,546),(598,554),(697,565),(784,573),(869,581),(932,590),(987,596)]),
 (18,2,'glfoot',[(13,677),None,(343,681),(468,688),None,(698,690),(783,691),(871,692),(938,697)]),
 (18,2,'first',[(75,230),(250,275),(381,305),(492,333),(611,350),(699,374),(771,392),(848,415),(912,435),(966,451)]),
 (18,2,'sill',[(92,119),(267,169),(394,199),(494,245),(609,268),(698,292),(778,314),(850,337),(912,359),(961,379)]),
 (19,0,'second',[(264,51),(394,101),(495,144),(608,163),(691,200),(761,232),(839,261),(894,283),(951,305)]),
 (20,0,'third',[(608,27),None,(760,103),(835,136),(893,166),(943,197)]),
 (20,0,'band',[(608,109),None,(756,176),(836,205),(900,233),(950,257)]),
 (20,0,'crest',[(619,297),(717,321),(784,344),(850,368),(911,389),(968,405)]),
 (19,0,'door',[(202,732)]),(20,0,'door',[(593,722)]),
 (19,0,'bar',[(208,566)]),(20,0,'bar',[(597,594)]),(21,2,'bar',[(983,624)]),
 (20,0,'corner',[(541,492)]),(21,2,'corner',[(1001,560)]),(21,2,'eaves',[(992,158)])]),
 (5,1250,30,(44.3,-15.4,1.631,.343,.251,.00),[
 (21,2,'glhead',[(65,525),(281,550),(439,564),(582,575),(722,584),(834,594),(927,600),(1049,609),(1137,615),(1210,618)]),
 (22,0,'glfoot',[(262,732),(426,736),None,(723,737),(849,738),None,(1073,741),(1165,745)]),
 (21,2,'first',[(100,218),(294,265),(444,291),(577,317),(706,344),(815,366),(907,386),(1026,397),(1107,417),(1182,433)]),
 (21,2,'sill',[(117,82),(301,152),(449,186),(580,217),(709,248),(812,275),(901,296),(1019,314),(1104,335),(1171,353)]),
 (22,0,'second',[(314,30),(449,70),(576,105),(703,142),(802,173),(898,204),(1009,220),(1086,243),(1156,268)]),
 (23,1,'third',[(797,15),(878,49),(994,76),(1065,104),(1143,133)]),
 (23,0,'band',[(697,73),(792,103),(893,140),(990,166),(1066,192),(1138,216)]),
 (21,2,'crest',[(110,142)]),(24,0,'crest',[(1034,349),(1115,368),(1186,388)]),
 (21,2,'door',[(36,800)]),(22,2,'door',[(572,790)]),(23,2,'door',[(940,779)]),
 (21,2,'bar',[(68,589)]),(22,2,'bar',[(582,625)]),(23,2,'bar',[(925,635)]),
 (21,2,'corner',[(194,463)]),(24,0,'corner',[(966,543)])]),
 (6,1120,23,(56.6,-14.5,1.653,.51,.28,-.019),[
 (23,1,'glhead',[(35,457),(161,478),(311,493),(406,506),(483,516),(570,527),(627,534),(676,539)]),
 (24,0,'glfoot',[(299,609),(408,613),None,(570,617),(623,620)]),
 (23,1,'first',[(61,240),(189,276),(318,304),(404,332),(487,357),(559,382),(618,399),(665,414)]),
 (23,1,'sill',[(78,163),(203,203),(325,242),(417,273),(489,299),(563,327),(615,346),(662,363)]),
 (23,1,'second',[(95,67),(215,111),(332,151),(419,193),(489,226),(564,257),(613,281),(660,306)]),
 (24,0,'third',[(344,39),(424,80),(494,127),(561,161),(611,193),(658,221)]),
 (24,0,'band',[(340,103),(422,145),(493,182),(560,217),(613,242),(661,264)]),
 (24,0,'crest',[(330,268),(420,297),(492,323),(570,348),(624,369),(670,385)]),
 (23,2,'door',[(144,647)]),(24,2,'door',[(482,635)]),(25,2,'door',[(676,626)]),
 (23,2,'bar',[(158,518)]),(24,2,'bar',[(479,546)]),(25,2,'bar',[(674,565)]),
 (24,0,'corner',[(219,435)]),(25,2,'corner',[(706,506)]),(25,2,'eaves',[(707,202)])]),
 (7,850,23,(59.2,-15.5,1.683,.353,.27,-.016),[
 (24,2,'glhead',[(34,339),(138,342),(223,347),(300,350)]),
 (25,0,'glfoot',[(132,424),(219,428)]),
 (24,2,'first',[(41,196),(139,209),(226,222),(297,233)]),
 (24,2,'sill',[(48,143),(151,159),(232,168),(302,179)]),
 (24,2,'second',[(54,64),(151,87),(234,103),(303,121)]),
 (24,2,'band',[(58,24),(148,43),(236,64),(305,80)]),
 (24,2,'crest',[(50,159),(148,172),(233,189),(301,198)]),
 (25,2,'door',[(296,450)]),(25,2,'bar',[(298,375)]),
 (25,2,'corner',[(346,319)]),(25,2,'eaves',[(371,4)])])]

# 5 projective stations and one common floor relief. EXIF effective focal length
# is a prior. Doorway, display rail and muntin centres are not in the same
# plane. Assign measured depth priors and allow a small radial residual.
default=dict(door=1.031,bar=3.52,glfoot=1.98,glhead=4.42,bal=5.238,corner=5.238,first=8.38,crest=9.24,sill=10.93,second=13.02,band=14.22,third=16.33,eaves=18.326)
zidx={k:i for i,k in enumerate(default)}
def fore(no,offset):
 return (0.,offset,-.0,.706,.706-offset)[(no-16)//2]
def coords(point,model):
 no,j,key=point;a,b=left[no-16:no-14]
 u=a+(j+.5)*(b-a)/3
 if key in ('corner','eaves'):u=a if j==0 else b
 elif len(model)>len(default)+1:u+=model[len(default)+j+3*(no-16)]
 if key in ('bar','door','glhead')and (j==0 and no<21 or j==2 and no>20):u+=.014 if j==0 else -.014
 d=fore(no,model[-1])+dict(glhead=.153,door=.286,bar=.206,glfoot=.15,crest=-.343,first=.154,sill=-.181,second=.159,bal=-.94,eaves=-.515,third=.157,band=-.077).get(key,0)
 return u,d,model[zidx[key]]
def predict(cam,width,xyz):
 cx,cy,cz,yaw,pitch,roll,m,r0=cam
 basis=np.array([[cos(yaw),-sin(yaw),0],[-sin(yaw)*sin(pitch),-cos(yaw)*sin(pitch),cos(pitch)],[sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)]])
 p=(xyz-[cx,cy,cz])@basis.T
 q=p[:,:2]/p[:,2:]
 q*=1+r0*np.sum(q*q,axis=1)[:,None]
 return q@np.array([[cos(roll),sin(roll)],[sin(roll),-cos(roll)]])*(m*width*1.25/43.267)+[width/2,width*.375]
def solve():
 seeds=np.array([list(v)+[m,0.]for i,w,m,v,g in views])
 rows=[]
 for i,w,m,v,group in views:
  pairs=[((n+(k+j)//3,(k+j)%3,key),p)for n,j,key,li in group for k,p in enumerate(li)if p]
  rows.append(([a for a,b in pairs],np.array([b for a,b in pairs])))
 setup=np.array(list(default.values())+[0.]*30+[.428])
 sigma=np.array([.066,.184,.232,.26,.309,.309,.42,.43,.53,.64,.72,.81,.228,.171])
 sigma=np.r_[sigma[:-1],np.full(30,.098),sigma[-1:]]
 def split(s):return s[:-len(setup)].reshape(-1,8),s[-len(setup):]
 def cost(s,full=False):
  cams,model=split(s)
  r=[((cams-seeds)/[12.,6.,.088,.438,.169,.053,1.3,.047]).ravel(),(model-setup)/sigma,(model[4:5]-model[5:6])/.025]
  # Shared lens at two zoom settings. Prevent an implausibly strong warp
  # compensating an imperfect party wall registration.
  for a in (cams[:4],cams[4:]):
   r.extend(((a[:,6]-np.mean(a[:,6]))/.252,(a[:,7]-np.mean(a[:,7]))/.008))
  details=[]
  for (id,w,m,v,g),cam,(marks,pix)in zip(views,cams,rows):
   xyz=np.array([coords(t,model)for t in marks]);pred=predict(cam,w,xyz);error=pred-pix
   r.append(error.ravel()/3.8)
   if full:
    e=np.hypot(*error.T)
    details.append(dict(photo=id,width=w,eq=m,count=len(marks),camera=cam.round(7).tolist(),median_px=float(np.round(np.median(e),3)),p90_px=float(np.round(np.quantile(e,.90),3)),max_px=float(np.round(max(e),3)),worst=[(marks[k],pix[k].tolist(),pred[k].round(1).tolist())for k in np.argsort(e)[-3:]]))
  return details if full else np.concatenate(r)
 s=np.r_[seeds.ravel(),setup]
 fit=least_squares(cost,s,loss='soft_l1',max_nfev=143,ftol=1e-8)
 cams,z=split(fit.x)
 return dict(success=bool(fit.success),heights=dict(zip(default,z[:-1].round(4).tolist())),bay_shift=z[len(default):-1].round(4).reshape(10,3).tolist(),offset=float(z[-1].round(4)),photos=cost(fit.x,True))
def section():
 # Street and back court have different grade. The DTM interpolates
 # through the basement. Use pavement as the local zero, not roof-DTM.
 out=[]
 for i,k in enumerate(ids[:10]):
  a,b=left[i:i+2]
  x=np.linspace(a+.49,b-.49,23)
  def ond(levels,p=50):
   xx,yy=np.meshgrid(x,np.array(levels))
   X=c*xx-s*yy+origin[0];Y=s*xx+c*yy+origin[1]
   return round(float(np.percentile(dem.sample(X,Y,dem.DSM),p)),3)
  pv=ond([-5.,-4.5]);roof=ond([6.,6.5]);court=ond([16.55,17,18,19.,20.],10)
  out.append(dict(no=i+16,street=pv,top=roof,court=court,front_on_pitch=ond([1.,1.5]),rear_on_pitch=ond([11.]),rear_return_upper_quartile=ond([14.8,15.9,17.1],75),ridge_over_street=round(roof-pv,3),court_over_street=round(court-pv,3)))
 return out
def roofs():
 dem.check();data=[]
 for i,k in enumerate(ids):
  p=Polygon(ways[k]['xy']);a=line(k)
  r=dem.sample_polygon(p)
  q=dict(way=k,name=str(16+i)if i<10 else ('Rear of 21'if i==10 else 'Rear of 18 and 19'),outline=a.round(4).tolist(),ea=r)
  if i<10:
   x0,x1=left[i:i+2]
   xx,yy=np.meshgrid(np.linspace(x0+.96,x1-.96,13),np.arange(1,14,1.))
   X=c*xx-s*yy+origin[0];Y=s*xx+c*yy+origin[1]
   roof=dem.sample(X,Y,dem.DSM)-dem.sample(X,Y)
   q.update(front=[round(float(z),4)for z in (x0,x1)],p50_1_to_13m=np.percentile(roof,50,axis=1).astype('f8').round(2).tolist())
   back=Polygon(ways[k]['xy']).intersection(Polygon((np.array([[x0,14.3],[x1,14.3],[x1,23],[x0,23]])@np.array([[c,s],[-s,c]])+origin).tolist()))
   if back.area>7:q.update(rear=dem.sample_polygon(back,.46))
  data.append(q)
 return data
if __name__=='__main__':
 result=solve();result['buildings']=roofs();result['section_ODN']=section();result['surface_data']={k:json.loads((D/'survey'/(k+'.source.json')).read_text())['sha256']for k in ('dsm','dtm')}
 print('FIT',result['success'],result['heights'],result['offset'])
 for d in result['photos']:print(d['photo'],d['camera'],d['count'],d['median_px'],d['p90_px'],d['worst'])
 for x in result['buildings']:print(x['name'],x['ea']['h50'],(x.get('rear')or{}).get('h50'))
 p=F/'Gordon reference.json';raw=json.dumps(result,ensure_ascii=False,indent=1)+'\n'
 if '--check'in sys.argv:assert raw==p.read_text()
 else:p.write_text(raw)

