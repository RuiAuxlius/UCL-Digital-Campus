"""Annotated plan diagram using this folder's map extracts. Requires Pillow."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json, math
D=Path(__file__).resolve().parent
dt=json.loads((D/'main_quad.json').read_text())
ctx=json.loads((D/'campus_context.json').read_text())
im=Image.new('RGB',(2280,1610),'#f9f8f4'); d=ImageDraw.Draw(im)
def font(s,b=False):
    for loc in ('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if b else '')+'.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf'):
        try:return ImageFont.truetype(loc,s)
        except OSError:pass
    return ImageFont.load_default(size=s)
def T(p,t,s=21,c='#233b43',b=False,a='mm'):d.text(p,t,font=font(s,b),fill=c,anchor=a)
def xy(p):return (1140+p[0]*11,576-p[1]*11)
def L(ps,c='#3c4c53',w=2):d.line([xy(p) for p in ps],fill=c,width=w)
def poly(b,c,outline,w=2):
    ps=[xy(p) for p in b['xy']];d.polygon(ps,fill=c,outline=outline,width=w)
def mark(p,t,s=21,c='#203a43',b=True):T(xy(p),t,s,c,b)
def circle(p,r,c,stroke=None):
    u,v=xy(p);d.ellipse((u-r,v-r,u+r,v+r),fill=c,outline=stroke,width=2)
for p in ctx['polygons']:
    if 'building' in p and p['id']!=863409196:poly(p,'#e8e9e6','#f9f8f4',3)
    if p['id'] in (27432119,863409202,863409200,863409199):poly(p,'#ccada2','#866a61',2)
for k in range(-100,101,10):L([(k,-86),(k,35)],'#d3d8d7',1)
for k in range(-80,31,10):L([(-100,k),(100,k)],'#d3d8d7',1)
for p in ctx['routes']:
    if p['name']=='Gower Street' and p.get('highway') in ['primary','secondary','tertiary','unclassified']:
        L(p['xy'],'#bcc9d0',76)
for p in dt['buildings']:
    if p['id'] in (863409196,863409202):continue
    part=p.get('building:part');poly(p,'#d8b18b' if not part else '#ecd3b8','#896e59',3)
for i in (847530485,863414326,863414333):
    p=next(q for q in dt['buildings'] if q['id']==i)
    poly(p,'#f4e3cd','#996d49' if i!=863414333 else '#88603f',3)
for p in dt['lawns']:poly(p,'#c9dcb3','#829e78')
for p in dt['trees']:circle(p['xy'],12,'#487865','#fff')
for p in dt['barriers']:L(p['xy'],'#44464b',3)
for y in range(-63,2,3):L([(0,y),(0,y+1.3)],'#b44431',4)
for a in [((0,15.8),'Dome',18),((0,3.2),'PORTICO',19),((-31,15),'North Cloisters'),((30,15),'South Cloisters'),((-57.4,15),'Wilkins',18),((57,15),'Wilkins',18),((-61,-19),'North Wing'),((-61,-22),'Slade',18),((59,-20),'South Wing'),((-38,-56),'North-West Wing'),((36,-56),'Chadwick Building'),((0,-17),'MAIN QUAD',23),((0,-74),'G O W E R    S T R E E T',19),((0,-86.6),'Cruciform',18),((-70,-86.7),'Elizabeth Garrett Anderson Wing',18),((65,-87),'Rockefeller',18),((0,-53.8),'Gate lodges',17),((0,-24),'Observatories',16)]:
    mark(*a)
for x in (-1,1):
    L([(6*x,-24),(13*x,-24)],'#b58f66',1);L([(5.5*x,-55),(5.5*x,-58.8)],'#8d6958',2)
L([(-50.8,-45.0),(51.8,-45.0)],'#943f35',2)
for x in (-50.8,51.8):L([(x,-44.0),(x,-46.0)],'#943f35',3)
d.rounded_rectangle((965,1053,1325,1089),8,fill='#fff9f0');mark((0,-45.0),'≈ 102 m  •  clear court width',18,'#943f35')
circle((0,0),6,'#be422c');L([(0,0),(4,-3),(11,-3)],'#b44431',2);mark((7.2,-4.5),'0, 0',16,'#ad4029')
d.rectangle((0,0,2280,194),fill='#152f39')
T((80,64),'PROJECT UCL    /    BLOOMSBURY',24,'#bfd0cb',True,'lm')
T((80,126),'Main Quadrangle   /   local architectural grid',45,'#f9f8f4',True,'lm')
T((2200,72),'02   /   SURVEY REFERENCE',22,'#bfd0cb',True,'rm')
T((2200,128),'1 unit = 1 m     •     +Y is 055.7° true',25,'#f9f8f4',False,'rm')
d.rounded_rectangle((1940,232,2232,385),18,fill='#f9f8f4')
L([(90,21),(81.74,26.64)],'#203a43',6);L([(82.8,24.6),(81.74,26.64),(84.4,26.25)],'#203a43',5)
mark((80.5,28),'N',20);mark((94.2,21.8),'+Y ↑',19)
d.rectangle((0,1550,2280,1610),fill='#152f39')
T((65,1580),'© OpenStreetMap contributors   •   ODbL 1.0   •   openstreetmap.org/copyright',19,'#f9f8f4',False,'lm')
T((2200,1580),'Map-derived outlines. Estimated origin and dimensions. Not a measured survey.',19,'#f9f8f4',False,'rm')
d.rounded_rectangle((58,1390,485,1520),12,fill='#f9f8f4')
for j in range(4):d.rectangle((101+55*j,1441,156+55*j,1457),fill='#203a43' if j%2==0 else '#e2d4c1',outline='#203a43')
for j in (0,1,2,4):T((101+j*55,1482),str(j*5)+(' m' if j==4 else ''),17)
T((104,1410),'LOCAL SCALE',15,'#203a43',True,'lm')
im.save(D/'main_quad_plan.png')
