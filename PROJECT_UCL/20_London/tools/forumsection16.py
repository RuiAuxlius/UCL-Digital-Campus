"""Read the Student Centre's two flights from the published section.
Use only relative spacing. The drawing has no construction dimensions.
Full input is only required for --drawing. The little table checked into
fronts/ contains the inferred ratios and the reason for the short last line.
"""
from pathlib import Path
import math,hashlib,json,argparse
import numpy as np
D=Path(__file__).resolve().parents[1]
P=D/'research/Learn_sc_plan.pdf'
F=D/'fronts/forum_section16.json'
S='5d88754bd81d72905b677a9365388dff17d218c9b8fc7faa9299a491c11ff337'
PAPER='https://atlive-wp.s3.eu-west-2.amazonaws.com/wp-content/uploads/ATWEB-NickHareArchitects-UCL-DRGS.pdf#page=2'
CATALOGUE='https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=5'
CASE='https://www.ucl.ac.uk/estates/case-studies/2021/jun/ucl-student-centre'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,d,check=False):
 t=json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False)+'\n'
 if check:assert p.read_text()==t,p
 else:p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t)
def vertical(page):
 import pypdfium2.raw as c,ctypes as ct
 # Work in a north-up page coordinate system with a 1184-unit page height.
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
    low,high=sorted((v,py))
    if 305<u<401 and 557.6<low<high<592.55 and abs(px-u)<.0006 and .92<high-low<1.78:
     result.append((u,low,high))
   prev=px,py
 # Repeated outlines distinguish the solid edge from the lighter annotation.
 groups={}
 for item in result:groups.setdefault(tuple(round(z,1)for z in item),[]).append(item)
 candidates=np.array([np.mean(z,axis=0)for z in groups.values()if len(z)>=3])
 return candidates[np.argsort(candidates[:,0])]
def chain(candidates):
 # Find the longest continuous descent, allowing one or more level landings.
 path=[]
 for i,(x,y,_)in enumerate(candidates):
  links=[j for j,(xx,_,yy)in enumerate(candidates[:i])if abs(yy-y)<.02 and x>xx+.2]
  path.append(max((path[j]for j in links),key=len,default=[])+[i])
 seq=candidates[max(path,key=len)]
 intervals=np.diff(seq[:,0]);heights=seq[:,2]-seq[:,1]
 pitch=np.median(intervals);rise=np.median(heights)
 land=np.flatnonzero(intervals>pitch*1.6);assert len(land)==1
 j=int(land[0]);main=np.delete(intervals,j)
 assert max(abs(main/pitch-1))<.025
 assert max(abs(heights[:-1]/rise-1))<.01 and .42<heights[-1]/rise<.78
 ratio=(seq[-1,0]-seq[0,0])/np.mean(main)
 return dict(source=PAPER,sha256=S,photo=CATALOGUE,public=CASE,
   chart='Nicholas Hare Architects / Architecture Today, sheet 2. Graphics in elevation. Counts include the short edge adjacent to the floor buildup.',
   candidates=len(candidates),risers=len(seq),lower=len(seq)-1-j,upper=j+1,
   landing_in_goings=round(float(intervals[j]/np.mean(main)),5),
   top_to_bottom_in_goings=round(float(ratio),5),
   local_pitch_to_rise=round(float(np.mean(main)/rise),5),last_line_as_fraction=round(float(heights[-1]/rise),5),
   regular_pitch_variation=round(float(max(abs(main/np.mean(main)-1))),5),
   limitation='The drawing is a schematic environmental section. Equalise the final rise in the study, retain the existing G and M datums, and round the landing ratio. Dimensions are design estimates.')
def preflight(t):
 assert t['sha256']==S and (t['lower'],t['upper'],t['risers'])==(9,12,21)
 assert abs(t['landing_in_goings']-10)<.05 and abs(t['top_to_bottom_in_goings']-29)<.06
 assert t['regular_pitch_variation']<.02
 print(t['lower'],t['upper'],'landing',t['landing_in_goings'],'last partial',t['last_line_as_fraction'])
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--drawing',action='store_true');p.add_argument('--check',action='store_true')
 o=p.parse_args()
 if o.drawing:
  import pypdfium2 as pf
  assert sha(P)==S
  pdf=pf.PdfDocument(P);q=chain(vertical(pdf[1]));preflight(q);save(F,q,o.check)
 else:preflight(read(F))
if __name__=='__main__':main()
