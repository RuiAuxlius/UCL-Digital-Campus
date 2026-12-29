"""The brick house next to the Student Centre. OSM and EA independent constraints.
Photograph 7 uses the same display scale and lens convention as gordon_survey.
Save the residuals as well as the parameters. Do not fit this house to stucco.
"""
from gordon_survey import *
S=F/'Gordon reference.json'
path=F/'26 reference.json'
no=557825734
def survey():
 dem.check();outline=line(no);p=Polygon(ways[no]['xy'])
 a,b=outline[-1,0],outline[-3,0];y0=outline[-1,1]
 def band(y,x0=a+.58,x1=b-.55):
  u,v=np.meshgrid(np.linspace(x0,x1,31),np.atleast_1d(y))
  return dem.sample(c*u-s*v+origin[0],s*u+c*v+origin[1],dem.DSM)
 base=float(np.median(band([-5.,-4.5,-4.])))
 def datum(y,*bounds):return round(float(np.median(band(y,*bounds)))-base,3)
 sections=[datum(y)for y in range(1,14)]
 q=dict(way=no,outline=outline.round(4).tolist(),ea=dem.sample_polygon(p),street=round(base,4),roof_relative_1_13m=sections,
  rail_footprint=line(557825723).round(4).tolist(),rear_return=datum([16,17,18],74.8,77.98),
  rear_grade=datum([15,16,17,18],71.65,72.97),front_area=datum([-.5,-1.],71.62,72.75))
 # Window centres at heads and sills, rail extremes and two return courses.
 # Local three-dimensional solve with priors. The outer edge at left is partly occluded.
 previous=next(k for k in json.loads(S.read_text())['photos']if k['photo']==7)
 old=np.array(previous['camera'])
 levels=[1.578,3.916,4.896,5.026,7.839,9.75,11.747,13.523,15.04,15.672]
 marks=[(1,.144,[(377,363),(446,368),(505,370)]),(0,.144,[(375,432),(447,432)]),
 (3,.148,[(376,331),(440,335),(499,341)]),(4,.148,[(374,256),(439,264),(499,271)]),
 (5,.141,[(377,205),(440,217),(497,227)]),(6,.141,[(377,157),(440,168),(497,180)]),
 (7,.143,[(379,113),(439,128),(493,142)]),(8,.143,[(378,77),(439,91),(493,107)])]
 ends=[(a+.014,-.957,2,348,330),(b-.018,-.957,2,541,343),(b-.055,-.242,9,526,87)]
 prior=np.r_[old,a+(b-a)*np.arange(1,6,2)/6,levels]
 sigma=np.r_[[.592,.526,.109,.054,.026,.022,.935,.008],[.134]*3,[.176]*9,.189]
 px=np.array([k for ht,d,col in marks for k in col]+[end[-2:]for end in ends])
 def residual(v):
  u=v[8:11];h=v[11:]
  xyz=[[u[j],y0+d,h[ht]]for ht,d,col in marks for j in range(len(col))]+[[x,y0+d,h[z]]for x,d,z,_,_ in ends]
  return predict(v[:8],850,np.asarray(xyz))-px
 f=least_squares(lambda v:np.r_[residual(v).ravel()/1.525,(v-prior)/sigma],prior,loss='soft_l1',max_nfev=130)
 v=f.x;e=np.linalg.norm(residual(v),axis=-1)
 assert f.success and e.max()<6 and np.median(e)<2.2 and np.diff(v[11:]).min()>.02
 q.update(photo=7,display_width=850,pixels=px.tolist(),count=len(px),camera=v[:8].round(7).tolist(),centres=v[8:11].round(4).tolist(),
  levels=dict(zip('ground head balcony first firstHead second secondHead attic atticHead coping'.split(),v[11:].round(4).tolist())),
  median_px=round(float(np.median(e)),4),max_px=round(float(e.max()),4),residuals=residual(v).round(3).tolist())
 return q
if __name__=='__main__':
 q=survey();t=json.dumps(q,indent=1,ensure_ascii=False)+'\n'
 if '--check'in sys.argv:assert t==path.read_text()
 else:path.write_text(t)
 print({k:v for k,v in q.items() if k not in ('pixels','outline','residuals','ea','camera')})
