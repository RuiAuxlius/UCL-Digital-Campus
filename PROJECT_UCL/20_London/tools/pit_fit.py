"""Vector survey of the two dashed lift outlines. Pure coordinates and a fit
report only. Provide a copy of the public licence plan to reproduce the fit.
The 2018 sheet is a plan, 1:100 at A1. Official 2026 centre depths take priority.
"""
import pypdfium2 as pf
from pathlib import Path
import hashlib,math,json,sys
D=Path(__file__).resolve().parents[1]
url='https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=3'
f=Path(sys.argv[1])
P=pf.PdfDocument(str(f))
import pypdfium2.raw as r,ctypes
page=P[2]
def paths():
 for o in page.get_objects(filter=[r.FPDF_PAGEOBJ_PATH]):
  xs=[ctypes.c_uint()for i in range(4)]
  if not r.FPDFPageObj_GetStrokeColor(o,*map(ctypes.byref,xs)):continue
  R,G,B,A=[x.value for x in xs]
  if R<15 and G>244 and B<14:yield o
def extract(o):
 m=o.get_matrix()
 for i in range(r.FPDFPath_CountSegments(o)):
  x,y=ctypes.c_float(),ctypes.c_float()
  s=r.FPDFPath_GetPathSegment(o,i)
  if r.FPDFPathSegment_GetPoint(s,ctypes.byref(x),ctypes.byref(y)):yield tuple(round(t,3) for t in m.on_point(x.value,y.value))
rows=[list(extract(o)) for o in paths()]

assert page.get_rotation()==90
verts=sorted(set((x,y) for a in rows for x,y in a if 720<x<920 and 1000<y<1400))
k=25.4/720.;x0=min(x for x,y in verts);x1=max(x for x,y in verts)
left=min(y for x,y in verts);right=max(y for x,y in verts);mid=.5*(left+right)
xm=min(x for x,y in verts if abs(y-mid)<4 and 806<x<880)
def station(x,y):return round((y-mid)*k,5),round((x-x0)*k,5)
def fit(x):
 v=[station(a,b) for a,b in verts if x-.12<=a<x+33 and left+.2<b<right-.2]
 a0=(x-x0)*k
 def loss(radius):
  d=[a0+radius-math.sqrt(radius**2-u**2)-h for u,h in v]
  return sum(t*t for t in d)/len(d),max(map(abs,d))
 r=min((t/1e3 for t in range(17000,29000,5)),key=loss)
 rms,peak=loss(r)
 return dict(controls=len(v),r=r,rms_mm=round(1e3*rms**.5,2),worst_mm=round(1e3*peak,2),sag=round(r-math.sqrt(r*r-((right-left)*k*.5)**2),5))
table=dict(sheet=url,source_sha=hashlib.sha256(f.read_bytes()).hexdigest(),date='2018',scale='1:100 A1',page=3,rotation=page.get_rotation(),marks=len(verts),
       vertices_pdf_points=dict(y_back=x1,y_inner=xm,y_front=x0,x_left=left,x_right=right),
       width=round((right-left)*k,5),stage_end_width=round((max(y for x,y in verts if x==x1)-min(y for x,y in verts if x==x1))*k,5),
       lift1=round((x1-xm)*k,5),lift2=round((xm-x0)*k,5),
       lift1_radius=fit(xm),lift2_radius=fit(x0))
print(json.dumps(table,indent=1))
assert abs(table['lift1']-2.565)<.025 and abs(table['lift2']-3.085)<.025
(D/'research/pit_fit.json').write_text(json.dumps(table,indent=2)+'\n')
