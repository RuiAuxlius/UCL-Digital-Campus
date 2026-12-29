"""Rear of Medical Sciences. Perspective returns distances in our existing
arch frame. The fitted plane cannot determine recesses or roof depth.
Grid starts 720 px from left and 288 down in the 1600 x1200 source.
"""
from lantern_fit import frame,least_squares,np,F,json
REF='https://londonwithlittles.com/visiting-the-petrie-museum/'
PLANES=[[(287,704),(417,706),(352,612)],[(73,189),(229,177),(409,164),(477,158)]]
V=[((193,191),(216,609)),((245,180),(267,638)),((311,227),(326,558)),((353,230),(369,558)),
   ((399,208),(427,486)),((164,237),(185,557)),((464,222),(484,554))]
# Survey points use the masonry, excluding railings projecting towards the lens
H=[((140,225),(467,203)),((183,302),(380,275)),((296,577),(395,575)),
   ((261,503),(427,498)),((269,537),(442,531))]
WINS=[
 (294,541,333,574),(357,539,396,572),(288,412,326,474),(347,410,386,472),
 (282,311,319,355),(340,308,375,352),(278,225,314,278),(335,221,370,275),
 (177,461,222,568),(175,329,221,431),(166,231,193,302),(199,230,225,300),
 (432,516,488,562),(439,445,461,483),(435,302,457,346),(427,209,481,268),
 (169,188,219,217),(428,166,482,200)]
def recover(rx=1.898,top=16.58):
 def unproject(cam,pix):
  u,v=np.asarray(pix,dtype='d').T
  directions=np.c_[(u-80.)/cam[-1],(312.-v)/cam[-1],np.ones_like(u)]@frame(cam)
  return (cam[:3]-directions*(cam[1]/directions[:,1])[:,None])[:,(0,2)]
 # Second plane, from the OSM footprint and the street door.
 # High-variance secondary constraints keep the lens and depth observable.
 controls=np.array([(136.45,-11.303,7.93),(136.45,-9.616,7.93),
        (136.45,-11.303,4.788),(136.45,-9.616,4.788),
        (131.221,-11.617,.069),(118.705,-11.593,.026),(118.705,-11.557,4.612)])
 uv=np.array([(289,62),(370,50),(278,239),(366,232),(345,533),(437,491),(439,399)])*2
 def error(cam):
  def line(v,coord):
   return [(unproject(cam,pair)[0,coord]-unproject(cam,pair)[1,coord])/.066 for pair in v]
  P=unproject(cam,PLANES[0]);Q=unproject(cam,PLANES[1])
  u,v,w=((np.c_[controls[:,1]+6.59,108.974-controls[:,0],controls[:,2]]-cam[:3])@frame(cam).T).T
  pr=np.c_[800.+u/w*cam[-1],600.-v/w*cam[-1]]
  return np.r_[((pr-uv)/np.array([25,24,25,24,21,12,12])[:,None]).ravel(),(P[:2,0]-[-rx,rx])/.079,P[2,0]/.076,(P[:2,1]+.523)/.082,(P[2,1]-2.515)/.117,
               (Q[:,1]-top)/.177,line(V,0),line(H,1),
               (cam[2]-1.62)/.137,(cam[-1]-1161.)/177.,cam[5]/.043,(cam[0]+2.32)/2.39]
 cam=least_squares(error,[-1.,-30.,1.56,-.2,.265,.0,1146.],loss='soft_l1').x
 p=unproject(cam,PLANES[0]);q=unproject(cam,PLANES[1])
 loc=[108.974-cam[1],-6.59+cam[0],cam[2]]
 r=frame(cam)[2]
 def arr(x):return np.round(x,5).tolist()
 def rect(l,t,r,b):
  a,c,d,e=unproject(cam,[(l,b),(l,t),(r,b),(r,t)])
  return arr([.5*(a[0]+c[0]),.5*(d[0]+e[0]),.5*(a[1]+d[1]),.5*(c[1]+e[1])])
 return dict(ref=REF,sample_px=[1600,1200,720,288],camera=arr(cam),eye=arr(loc),look=arr(loc+np.array([-r[1],r[0],r[2]])*32),
    lens_mm=round(36*cam[-1]/1600,4),opening=arr(p),coping=arr(q),openings=[rect(*w) for w in WINS],
    remark='Approximate fit constrained to the existing vault and parapet. Upper sashes and downpipes are interpreted. Not a survey.')
if __name__=='__main__':
 a=recover()
 print(a)
 (F/'vault_fit.json').write_text(json.dumps(a,indent=1)+'\n')
