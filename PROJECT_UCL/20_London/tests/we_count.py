"""Count printed seat marks in two pages of the theatre's Visual Story.
pdftoppm -scale-to 4300 -f 12 -l 12 -x 1660 -y 2540 -W 915 -H 847 -png tests/we_story.pdf tests/we_plan
pdftoppm -scale-to 4300 -f 13 -l 13 -x 1655 -y 2762 -W 1350 -H 566 -png tests/we_story.pdf tests/we_plan
No source imagery is used as an asset in Blender.
"""
from PIL import Image
from scipy.ndimage import label,find_objects
import numpy as np
from pathlib import Path
D=Path(__file__).parent
for page in (12,13):
 a=np.array(Image.open(D/f'we_plan-{page}.png').convert('L'))
 pts=[]
 for y,x in find_objects(label(a<93)[0]):
  if 11<=x.stop-x.start<=20 and 11<=y.stop-y.start<=20 and not (page==12 and y.start<135 and 371<x.start<536):
   pts.append(((x.start+x.stop)//2,(y.start+y.stop)//2))
 print(page,len(pts))
 if page==12:
  yy=np.array([713,669,621,579,534,490,445,399,356,310,266,219,168,126])
  for i in range(len(yy)):
   row=sorted([(x,y)for x,y in pts if np.argmin(np.abs(y-yy-.00051*(x-460)**2))==i])
   print(chr(65+i),len(row),row[:2],row[-2:])
 else:
  yy=np.array([227,189,152,113,76])
  for i in range(len(yy)):
   row=sorted([(x,y)for x,y in pts if 250<x<1100 and np.argmin(np.abs(y-yy-.00047*(x-676)**2))==i])
   print(chr(65+i),len(row),row[:2],row[-2:])
  print([p for p in pts if p[0]<250])
