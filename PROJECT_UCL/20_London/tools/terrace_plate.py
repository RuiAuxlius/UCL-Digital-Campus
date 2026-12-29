"""Shop drawings from the CPU projection checks. No imported photography."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,sys
from order_plate import f
D=Path(__file__).resolve().parents[1]
r=json.loads((D/'logs/terrace_survey.json').read_text())
survey=json.loads((D/'survey/summer_entry.json').read_text())
C='#F1EFE7';ink='#263B3C';grey='#596E6C';pale='#B7BFB7';accent='#316250'
wide=3280
img=Image.new('RGB',(wide,2158),C)
d=ImageDraw.Draw(img)
def t(x,y,string,size,c=ink,end='ls',serif=False):
 fn=f('Baskerville.ttc' if serif else 'Avenir Next.ttc',size)
 d.text((x,y),string,font=fn,fill=c,anchor=end)
def panel(num,x,y,w):
 src=Image.open(D/'tests'/('Garden3_'+str(num)+'.png')).convert('RGB')
 out=src.resize((w,round(w*src.height/src.width)),Image.Resampling.LANCZOS)
 img.paste(out,(x,y))
 return y+out.height
def rule(x,y,u,v,c=pale,k=2):d.line((x,y,u,v),fill=c,width=k)
t(124,111,'U C L      /      B L O O M S B U R Y          •          M A I N   Q U A D',30,grey)
t(3156,111,'L A N D S C A P E      /      0 3',30,grey,'rs')
rule(124,148,3156,148)
t(124,287,'Two doors off the court',117,ink,serif=True)
t(3156,280,'Summer 2026     •     Light, seating and cycles',51,grey,'rs',True)
bottom=panel(1910,124,356,1431)
panel(1916,1609,356,768);panel(1911,2419,356,737)
def note(x,y,tag,h,desc,width):
 t(x,y,tag,29,accent)
 t(x,y+73,h,52,ink,serif=True)
 t(x,y+135,desc,29,grey)
 rule(x,y+180,x+width,y+180)
note(124,bottom+59,'01     /     CAM 1910','South Cloisters','Door, grille, back-to-back benches and the passage between the lawns.',1431)
t(1609,887,'02     /     CAM 1916',29,accent)
t(2419,887,'03     /     CAM 1911',29,accent)
t(1609,960,'Blue stone setts',50,ink,serif=True)
t(2419,960,'Twin shades',50,ink,serif=True)
rule(1609,1003,3156,1003)
t(1609,1072,'Width and height',47,ink,serif=True)
for i,(v,n)in enumerate([('%.2f m'%survey['pole'][1][2],'Estimated height to cap'),('%.2f m'%(r['-31.335 nearest lateral edge m']*2),'North clear strip'),('%.2f m'%(r['31.433 nearest lateral edge m']*2),'South clear strip')]):
 x=1609+537*i
 t(x,1187,v,70,ink,serif=True)
 t(x,1243,n,29,grey)
t(1609,1330,'Widths describe the new furniture and edging only. The small entrance bridges are narrower.',30)
t(1609,1387,'The lamp pole position uses two views. Fitting residuals are documented in Terrace.md.',30)
rule(1609,bottom+239,3156,bottom+239)
# Three additional details share a consistent horizon.
a=bottom+293
for i,(n,head) in enumerate([(1913,'Slade and the North-West Wing'),(1914,'Lock, hoop and frame'),(1915,'Spokes and chainset')]):
 x=124+i*1023
 q=panel(n,x,a,984)
 t(x,q+54,'0%d   /   CAM %s     %s'%(4+i,n,head),30,ink)
h=q+203
if img.height!=h:
 result=Image.new('RGB',(wide,h),C)
 result.paste(img,(0,0));img=result;d=ImageDraw.Draw(img)
 for i,(n,head)in enumerate([(1913,'Slade and the North-West Wing'),(1914,'Lock, hoop and frame'),(1915,'Spokes and chainset')]):
  x=124+i*1023;q=panel(n,x,a,984)
  t(x,q+54,'0%d   /   CAM %s     %s'%(4+i,n,head),30,ink)
rule(124,q+103,3156,q+103)
t(124,q+168,'Geometry preview    /    CPU rasterisation of the actual meshes. Trees, most surrounding buildings, bevels and text omitted.',28,grey)
t(3156,q+168,'PROJECT UCL     •     2026',29,accent,'rs')
img.save(D/'proofs/detail/Terraces.jpg',quality=96,subsampling=0)

