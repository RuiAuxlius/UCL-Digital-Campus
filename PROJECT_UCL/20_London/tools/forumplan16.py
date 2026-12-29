"""Student Centre. Derive normalized dimensions using the first sheet
of the published NHA plan, independently of the second sheet section.
Lengths are multiples of a going. No raster or underlying PDF is packed.
"""
from forumsection16 import D,P,PAPER,S,sha,save,read
import numpy as np
import argparse
F=D/'fronts/forum_plan16.json'
def segments(page):
 import pypdfium2.raw as c,ctypes as ct
 result=[]
 for obj in page.get_objects(filter=[c.FPDF_PAGEOBJ_PATH]):
  a,b,g,d,x,y=obj.get_matrix().get();h=page.get_height()
  prev=None
  for k in range(c.FPDFPath_CountSegments(obj)):
   r=c.FPDFPath_GetPathSegment(obj,k)
   X,Y=ct.c_float(),ct.c_float()
   if not c.FPDFPathSegment_GetPoint(r,ct.byref(X),ct.byref(Y)):continue
   px=round((a*X.value+g*Y.value+x)/h*1184,4)
   py=round((h-b*X.value-d*Y.value-y)/h*1184,4)
   if prev and c.FPDFPathSegment_GetType(r)==c.FPDF_SEGMENT_LINETO:
    u,v=prev
    result.append((u,v,px,py))
   prev=px,py
 return np.array(result)

def derive(r):
 x,y,u,v=r.T
 z=(abs(x-u)<.001)&(x>425)&(x<480)
 lo=np.minimum(y,v);hi=np.maximum(y,v)
 def by_band(start,stop):
  m=z&(abs(lo-start)<.04)&(abs(hi-stop)<.04)
  return np.unique(x[m].round(3))
 step=by_band(311.47,327.45)
 assert len(step)==22,step
 d=np.diff(step);ix=np.flatnonzero(d>4.5)
 assert len(ix)==1
 spans=np.delete(d,ix)
 going=float(np.mean(spans))
 # At the head, the extra line under the overhead floor is the
 # boundary between M flooring and the three-going deep seat.
 boundary=step[0]
 head=step[1];foot=step[-1]
 assert abs((foot-head)/going-29)<.05
 sub=by_band(297.02,311.47)
 assert len(sub)==4
 # Inset slab on the intermediate landing. The high-end bench shares
 # its back line with the edge of M at one end of the plan.
 cuts=by_band(293.97,311.47)
 seats=np.array([p for p in cuts if min(abs(p-step))<.021])
 # Section and plan agree on the seven full width seats.
 assert len(seats)==8
 arr=seats[1:][::-1]
 assert abs(boundary-seats[0])<.03
 main=(abs(v-y)<.001)&(y>291)&(y<332)
 a=np.minimum(x,u);b=np.maximum(x,u)
 def shelf(w,k):
  lines=np.unique(y[main&(abs(a-w)<.05)&(abs(b-k)<.05)])
  assert len(lines)>0
  return np.unique(lines.round(2))
 left=shelf(sub[2],sub[3]);stair=shelf(boundary,step[12])
 top=shelf(469.115,475.194)
 rail=np.unique(y[main&(abs(a-432.579)<.01)&(abs(b-481.316)<.01)])
 assert len(rail)==2
 y0=top[1];y1,y2=left[-1],stair[-1]
 def to_x(r):return round(float((r-y1)/going),5)
 def to_y(r):return round(float((foot-r)/going),5)
 boxes=[]
 for m,n in [(469.115,475.194),(428.004,434.082)]:
  rows=shelf(m,n)
  assert len(rows)==4,(rows,m,n)
  for r,t in [(rows[0],rows[1]),(rows[2],rows[3])]:
   boxes.append([to_x(r),to_x(t),to_y(n),to_y(m)])
 return dict(source=PAPER.replace('page=2','page=1'),sha256=S,
   notes='Measured from the published plan. Origin lies at the corner of the lowest tread next to the bench. X positive toward the concrete cheek. Depth increases up the stairs. Local distances in stair goings.',
   ordinary_intervals=len(spans),max_deviation=round(float(np.max(abs(spans/going-1))),6),
   riser_offsets=[to_y(z)for z in step[:0:-1]],terrace_offsets=[to_y(z)for z in arr],
   benches=[[to_x(left[0]),to_x(left[-1]),to_y(t),to_y(q)]for q,t in [sub[2:],sub[:2]]],
   x_guard=to_x(y0),x_spine=to_x(rail.mean()),x_cheek=to_x(y2),x_cheek_outside=to_x(top[2]),
   cheek_foot_to_head=[to_y(481.917),to_y(428.004)],
   post_blocks=boxes,gap_in_goings=round(float(d[ix[0]]/going),5))
def preflight(data):
 assert data['sha256']==S and data['max_deviation']<.016
 assert np.max(np.abs(np.asarray(data['riser_offsets'])-[*range(9),*range(18,30)]))<.03
 assert np.max(np.abs(np.asarray(data['terrace_offsets'])-[0,3,6,18,21,24,27]))<.03
 assert abs(data['gap_in_goings']-10)<.04
 assert len(data['post_blocks'])==4
 assert abs(data['x_guard']+11.5)<.05
 assert abs(data['x_spine']-2.67)<.03
 print('Plan',len(data['riser_offsets']),'risers,',len(data['terrace_offsets']),'tiers and',data['benches'])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--drawing',action='store_true');p.add_argument('--check',action='store_true')
 a=p.parse_args()
 if a.drawing:
  import pypdfium2 as pdf
  assert sha(P)==S
  stream=pdf.PdfDocument(P)
  q=derive(segments(stream[0]));preflight(q);save(F,q,a.check)
 else:preflight(read(F))
