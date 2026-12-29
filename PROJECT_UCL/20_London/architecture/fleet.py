"""Vehicle library inspection set, independent from the campus and never in the master."""
from motorcar import *
from campus_api import camera,CAMERAS
from geo import group
PALETTE.update(chipAsh='504C4C',testStucco='C6BDB1')
lib={}
def build():
 group('Inspection / lane')
 box('Grade',(0,0,-.1),(124,120,.2),'chipAsh')
 for side in (-1,1):
  for i in range(7):
   x=i*4-11
   box('Studio returns',(x,side*12.67,3.29),(3.92,2.,6.58),'testStucco')
   for q in range(2):
    box('Sidelight',(x,side*11.625,1.603+q*3.1),(2.75,.103,2.12),'darkglass')
    box('Return',(x-.65,side*11.55,1.603+q*3.1),(.21,.155,2.14),'sash')
    box('Return',(x+.65,side*11.55,1.603+q*3.1),(.21,.155,2.14),'sash')
 group('Inspection / traffic')
 wheel()
 for i,(type,paint,plate)in enumerate([('cab','coachJet','LC 20 UCL'),('hatch','coachBerry','RJ 72 LDH'),('estate','coachAzure','EC 19 LSQ'),('van','coachBone','WX 25 NOV')]):
  rec=Car(type,paint,plate).make(type);lib[type]=rec
  y=(i-1)*3.563-1.751
  instance(rec['name'],(0,y,0))
  for x in rec['axles']:
   for s in (-1,1):
    instance('Traffic · radial wheel',(x,y+s*rec['track'],rec['r']),pi if s<0 else 0,rec['r'])
  camera(400+i,type+' · three-quarter',(5.557,y-3.716,1.401),(.181,y,.861),41.5)
  camera(404+i,type+' · rear',(-6.07,y-3.61,1.713),(.24,y,.917),43.)
 camera(408,'Cab · detail',(3.328,-7.49,.741),(1.966,-5.436,.679),47)
 camera(409,'Fleet · quarter',(7.993,-10.667,3.267),(-1.6,-2.,.36),32)
def apply_materials():materials()
