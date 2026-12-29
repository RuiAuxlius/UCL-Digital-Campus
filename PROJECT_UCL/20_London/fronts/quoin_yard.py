"""Back court of 16-25 Gordon Square.
Only the massing, rear level and number of exposed storeys are constrained.
The openings, return parapets, railings, colours and stair turns are inferred.
"""
from form import *
from random import Random
from math import hypot
import json
r=Random(12946)
LOW=-2.116
LAND=1.125
EY=20.947
def panel(x,y,z,w,h,t,m,n='Rear return'):
 box(x,-y,z,w,t,h,m,n)
def prepare():
 for j in range(3):
  with g.prototype('GS • return sash '+str(j)):
   m=['gl1','gl0','gl4'][j]
   w=1.231
   sash(0,.0,2.15,w,.108,glass=m,paint='cream'if j!=1 else'biscuit',cross=True,n='Rear • sash')
   for k in(-1,1):
    box(k*.179,.142,1.096,.014,.026,2.05,'biscuit','Fine astragal')
    box(k*.636,.066,1.094,.08,.168,2.211,'oldstock','Reveal')
   box(0,.067,2.151,1.374,.19,.164,'earth','Arch')
   for i in range(11):
    a=(i-5)/11.
    extrude([(1.29*a-.055,2.102),(1.29*a+.055,2.102),(1.474*a+.062,2.248),(1.474*a-.062,2.248)],.09,.184,['wing','oldstock','eff','fired'][i%4],'Gauged soldier')
   box(0,.112,-.036,1.476,.246,.102,'dapple','Rear sill',.005)
   if j==1:box(0,.083,1.809,1.101,.019,.478,'canvas2','Blind')
 with g.prototype('GS • rear entrance'):
  box(0,.041,1.103,1.094,.121,2.255,'deepRear','Recess')
  aperture(0,.02,2.085,.972,.118,.051,'darkred','Painted lining',.094)
  box(0,.108,1.043,.875,.077,2.044,'greenOxide','Rear door')
  for a,b in ((.34,.77),(.912,1.937)):
   box(0,.148,(a+b)*.5,.679,.019,b-a,'gl2'if b>1 else'dg','Light')
   aperture(0,a,b,.689,.164,.037,'greenOxide','Bead')
  box(0,.159,.141,.809,.021,.163,'lead','Kick plate')
  line((-.356,.223,.894),(-.356,.223,1.243),.011,'lead','Pull',8)
  for h in (.91,1.217):line((-.356,.156,h),(-.356,.223,h),.011,'lead','Pull',8)
  box(0,.133,2.217,1.131,.126,.316,'gl3','Transom')
  for z in (2.077,2.338):box(0,.188,z,1.19,.076,.06,'cream','Mullion')
  box(0,.142,2.449,1.284,.312,.144,'lime3','Lintel')
  box(0,.173,.038,1.141,.331,.071,'path','Sill')
  box(-.725,.069,1.588,.311,.087,.181,'plaque','Room identifier')
  box(-.725,.118,1.546,.305,.02,.012,'enamel','Ruling')
 with g.prototype('GS • valley pipe'):
  pier(0,.094,-.019,18.349,.061,'iron',n='Drain',N=8)
  for t in range(9):
   a=.428+2.099*t
   box(0,.061,a,.219,.102,.047,'graphite','Yoke')
   pier(0,.099,a-.011,a+.061,.082,'iron',n='Joint',N=8)
  box(0,.098,18.424,.291,.247,.243,'iron','Hopper')
def stair(x,y,z=LAND,width=.994,hand=1):
 # Open risers leading up from the lower courtyard. Modelled flight,
 # landings and handrails. Stair direction is an architectural estimate.
 rise=(z-LOW)/17;tread=.253
 start=y+1.176;end=start+tread*17
 panel(x,y+.659,z-.058,width+.066,.114,1.31,'iron','Landing')
 for i in range(9):
  panel(x,y+.103+i*.135,z+.001,width-.051,.009,.037,'lead','Landing • rib')
 for i in range(17):
  u=start+(i+.5)*tread;h=z-(i+1)*rise
  panel(x,u,h-.029,width,.063,tread+.022,'graphite','Open stair')
  panel(x,u+tread*.5,h-.017,width-.011,.032,.054,'lemon','Tread marking')
  for j in range(4):panel(x,u+.041*j-.104,h,.922*width,.007,.022,'lead','Grating')
 for k in(-1,1):
  pos=x+k*width*.505
  for h in (-.112,.502,1.007):
   a,b=(pos,-start,z+h),(pos,-end,LOW+h)
   line(a,b,.025 if h>0 else .049,'iron','String and rail',8)
   line(a,(pos,-(y+.088),z+h),.027 if h>0 else .056,'iron','Landing • guard',8)
  for t in (0,4,9,13,17):
   pier(pos,-(start+t*tread),z-t*rise-.191,z-t*rise+1.015,.023,'iron',n='Rail support',N=7)
  pier(pos,-start,LOW,z-.119,.045,'graphite',n='Landing post',N=8)
  line((pos,-start,z-.787),(pos,-(y+.089),z-.063),.036,'iron','Knee',7)
  for j in range(1,13):pier(pos,-(start-j*.089),z,z+1.01,.009,'graphite',n='Guard',N=5)
  for t in range(36):
   h=z-t*rise*17/36
   pier(pos,-(start+t*17/36*tread),h-.152,h+.967,.012,'iron',n='Guard',N=5)
def sign(x,y,z,n):
 # Neutral numerals. No assumptions about the present graphics.
 import titling
 with g.prototype('GS • rear number '+str(n)):
  titling.cast(-.725,.134,1.58,str(n),.088,.008,.002,'porc',False)
 g.instance('GS • rear number '+str(n),(x,y,z),pi)
def acs(x,y,z,n,s=1.,turn=pi):
 g.instance('GS • rear entrance',(x,y,z),turn,(s,1,1))
 if turn==pi:sign(x,y,z,n)
def ret(no,a,b,d,lights,depth,data):
 # A shaft of light behind the street rooms. The common upper facade
 # is vertically aligned, but the projections below vary for every house.
 w=b-a
 setback=(4.05,4.49,4.476,4.906,4.311,4.027,4.497,4.098,4.069,4.36)[no-16]
 high=(4.561,4.523,4.501,4.559,4.484,6.06,9.536,-1.978,.501,7.425)[no-16]
 x0=(a if no<=20 else b-setback)
 x1=x0+setback
 # Use full plan in Gordon reference for the returns. The stair at 24
 # crosses a mapped low footprint, not an additional four-storey annexe.
 landing=(22.125,17.921,18.018,17.91,17.792,18.639,18.286,20.29,18.14,18.11)[no-16]
 panel((a+b)/2,depth-.234,6.897,w,18.59,.47,'wing','Back wall • London stock')
 for z in (1.054,5.149,9.471,13.234,15.965):
  panel((a+b)/2,depth-.028,z,w,.094,.167,'eff','Brick bond')
 for h,t,m in ((15.992,.088,'oldstock'),(16.109,.146,'wing'),(16.262,.167,'cement'),(16.366,.041,'lead')):
  panel((a+b)/2,depth,h,w,t,.278,m,'Coping')
 g.instance('GS • valley pipe',(a+.133,depth,LOW),pi)
 side=1 if no<=20 else -1
 u=b-1.127 if no<=20 else a+1.179
 is_stair=no in(19,20,24,25)
 dooru=u
 if no==24:dooru=b-.659
 if no==25:dooru=a+1.117
 for col,x in enumerate(lights):
  for floor,(z,h) in enumerate(((-1.804,1.997),(1.987,2.375),(5.741,2.534),(10.079,2.167),(13.823,1.841))):
   if x>x0-.237 and x<x1+.237 and z<high+.197:continue
   if floor==0 or floor==1 and is_stair and abs(x-dooru)<1.691:continue
   g.instance('GS • return sash '+str(r.randrange(3)),(x,depth,z),pi,(.917,1,h/2.15))
 if no in(17,18,21,24):acs(u,depth,LOW,no,.94 if no==19 else 1)
 if is_stair:
  g.instance('GS • rear entrance',(dooru,depth,LAND-.046),pi,(1.,1.,1.))
  stair(dooru,depth)
 if no not in(23,24):
  z0=LOW-.249
  panel((x0+x1)*.5,(depth+landing)*.5,(high+z0)*.5,x1-x0,high-z0,landing-depth,'oldstock','Back extension')
  panel((x0+x1)*.5,(depth+landing)*.5,high+.035,x1-x0+.08,.107,landing-depth+.086,'felt','Lower roof')
  for x in (x0+.059,x1-.059):
   panel(x,(depth+landing)*.5,high+.126,.137,.236,landing-depth+.104,'eff','Parapet')
   panel(x,(depth+landing)*.5,high+.251,.178,.051,landing-depth+.122,'cement','Coping')
  panel((x0+x1)*.5,landing,high+.036,x1-x0+.071,.172,.202,'lead','Gutter')
  for x in (x0+.134,x1-.133):
   pier(x,-(landing+.131),LOW,high+.035,.051,'iron',n='Stack',N=8)
  for j in range(2):
   x=x0+(j+.5)*.5*setback
   for f,z in enumerate([-1.698,1.68,5.496]):
    if z+2.13>high-.085:continue
    if j==0 and f==0 and no in (16,19,20,22,25):
     acs(x,landing,LOW,no)
    elif no!=17 or f>0:g.instance('GS • return sash '+str((no+j+f)%3),(x,landing,z),pi,(.862,1,.911))
  for j in range(2):
   yy=depth+(landing-depth)*(.33+j*.404)
   if depth+.676<yy<landing-.661:
    g.instance('GS • return sash '+str((no+j)%3),(x1 if no<=20 else x0,yy,1.956),side*pi/2,(.861,1,.915))
  # Vented curb above the lower range.
  xx=(x0+x1)*.5
  panel(xx,landing-1.477,high+.148,1.477,.221,1.434,'graphite','Rooflight upstand')
  for j in range(5):
   panel(xx+(j-2)*.285,landing-1.477,high+.269,.274,.046,1.399,'gl3','Rooflight glazing')
   panel(xx+(j-2)*.285-.141,landing-1.477,high+.294,.017,.04,1.43,'lead','Rooflight cover')
 elif no==23:
  acs(u,depth,LOW,no)
  # No evidence of an upper volume over this mapped footprint.
  panel((x0+x1)/2,(landing+depth)/2,LOW-.034,setback,.092,landing-depth,'path','Sunken pavement')
 elif no==24:
  # The low part of the mapped footprint stops before the metal stair.
  panel(x0+1.216,(depth+landing)/2,(LOW+high)*.5,2.43,high-LOW,landing-depth,'oldstock','Low lean-to')
  panel(x0+1.216,(depth+landing)/2,high,2.546,.119,landing-depth,'lead','Lean-to cap')
 if no==17:
  # Rounded end of the long return is explicit on the mapped contour.
  panel(10.983,20.016,1.093,4.761,6.52,4.272,'eff','Lower return')
  panel(10.983,20.016,4.365,4.819,.192,4.295,'felt','Return • cap')
  pier(10.992,-21.237,LOW-.177,4.321,1.52,'wing',n='Bow',N=18)
  pier(10.992,-21.237,4.304,4.445,1.559,'lead',n='Bow roof',N=18)
  for i in range(3):
   a1=pi+(i-1)*.74
   g.instance('GS • return sash '+str((i+1)%3),(10.992+1.482*sin(a1),21.237-1.482*cos(a1),1.84),a1,(.67,1,.87))
 return

def west_annex():
 # Gordon Square 21 back court. In the contour a high room of 6.30x5.39 m
 # is joined by a 2.96x1.86 m shoulder facing the houses. No room plan.
 with g.prototype('GS • rear of 21'):
  w=6.297;l=5.389
  def core(x0,x1,y0,y1,h,high):
   panel((x0+x1)/2,(y0+y1)/2,h/2-.068,x1-x0,h+.164,y1-y0,'oldstock' if high else 'wing','Converted outbuilding')
   panel((x0+x1)/2,(y0+y1)/2,h-.316,x1-x0+.07,.172,y1-y0+.074,'eff','Corbelled band')
   panel((x0+x1)/2,(y0+y1)/2,h-.058,x1-x0+.111,.133,y1-y0+.17,'felt','Bitumen')
   panel((x0+x1)/2,(y0+y1)/2,.189,x1-x0+.064,.436,y1-y0+.066,'cement','Skirting')
   for x in (x0+.081,x1-.081):
    panel(x,(y0+y1)/2,h+.069,.236,.138,y1-y0+.197,'drizzle','Coping')
   for y in (y0,y1):
    panel((x0+x1)/2,y,h+.068,x1-x0+.092,.152,.185,'drizzle','Coping')
   if high:
    for j in range(1,9):
     panel(x0+j*(x1-x0)/9,(y0+y1)/2,h+.024,.023,.044,y1-y0-.183,'wet','Seam')
    for y in (y0+.17,y1-.17):
     pier(x1+.105,-y,.016,h+.072,.057,'iron',n='Cast down pipe',N=9)
     for z in (.256,1.846,4.156,6.766):panel(x1+.059,y,z,.132,.046,.222,'graphite','Lug')
    # Bonded London stock on the visible panel at the lane.
    for i in range(87):
     z=.412+.078*i
     for k in range(28):
      a=k*.223+.082+.108*(i%2)
      panel(a,l+.004,z,.213,.069,.037,r.choice(['eff','lightstock','wing','oldstock','oldstock']),'Stretcher')
    for k in range(5):
     x=.149+k*1.483
     panel(x,l+.042,3.622,.257,6.473,.168,'eff','Shallow buttress')
     panel(x,l+.052,6.913,.301,.113,.187,'cement','Cap')
     panel(x,l+.053,.517,.312,.116,.196,'wing','Return')
  core(0,w,0,l,7.364,True)
  core(0,2.951,-1.861,.011,3.789,False)
  for z in (.037,2.748):
   panel(1.483,-1.943,z,1.686,.154,.328,'cement','Header')
  box(1.486,1.891,1.413,1.473,.097,2.588,'graphite','Yard opening')
  aperture(1.486,.116,2.72,1.528,1.963,.064,'greenOxide','Steel portal',.122)
  box(1.778,1.96,1.42,.027,.077,2.573,'iron','Rebate')
  for j in range(2):
   xx=.934+j*.938
   for y in (.568,2.193):box(xx,1.965,y,.166,.094,.067,'iron','Strap')
  box(4.777,.052,5.612,.833,.117,.459,'iron','Recessed louvre')
  for i in range(9):g.box('Louvre blade',loc(4.777,.121,5.424+i*.047),(.808,.066,.012),'graphite',rot=(.338,0.,0.))
 g.instance('GS • rear of 21',(34.909,22.897,0),.0482)
def shelter():
 # Mapped seam at x=20.53, matching the two volumes of the approved works.
 with g.prototype('GS • rear of 18 and 19'):
  W=10.169;Y=8.735;C=4.501
  for a,b,h in ((0,C,3.462),(C,W,3.552)):
   y=(a+b)/2
   panel(y,Y/2,h/2,b-a,h,Y,'fibre','Painted modular shell')
   panel(y,Y/2,.126,b-a+.014,.317,Y+.019,'graphite','Deck')
   panel(y,Y/2,h-.039,b-a+.13,.176,Y+.125,'aluminium','Flashing')
   panel(y,Y/2,h+.069,b-a+.114,.063,Y+.119,'felt','Flat roof')
   for i in range(1,round((b-a)/.438)):
    x=a+i*(b-a)/round((b-a)/.438)
    panel(x,Y/2,h+.107,.026,.024,Y+.059,'fillet','Seam')
   n=round((b-a)/1.111)
   for k in range(n+1):
    x=a+k*(b-a)/n
    for p in (0,Y):
     panel(x,p,h/2,.047,h,.068,'aluminium','Joint')
     for z in (.373,1.235,2.966):panel(x,p-.038,z,.022,.022,.091,'lead','Fixing')
   for k in range(n):
    x=a+(k+.5)*(b-a)/n
    if k==1:
     # Simple independent door panel on the inward elevation.
     box(x,.024,1.202,.974,.077,2.172,'greenOxide','Joinery')
     aperture(x,.072,2.339,1.062,.07,.062,'aluminium','Case',.086)
     box(x+.242,.068,1.508,.166,.044,.701,'glReeded','Reeded glass')
     box(x,.056,.389,.87,.048,.131,'aluminium','Kick plate')
    else:
     box(x,.041,2.404,.817,.056,.551,'glReeded','Frosted clerestory')
     aperture(x,2.124,2.686,.853,.088,.044,'aluminium','Case')
    panel(x,Y+.026,2.508,.822,.678,.042,'glReeded','Upper light')
    for dx in (-.427,0,.427):panel(x+dx,Y+.046,2.508,.032,.721,.081,'aluminium','Bar')
    for zz in (2.168,2.845):panel(x,Y+.046,zz,.884,.031,.095,'aluminium','Flashing')
  for x in (0,W):
   for i in range(9):panel(x,Y/8*i,1.815,.071,3.405,.06,'aluminium','Side joint')
  panel(C,Y/2,1.795,.089,3.675,Y+.167,'greenOxide','Principal joint')
  for x in (.151,C-.112,W-.129):
   pier(x,.071,.064,3.408,.037,'iron',n='Down pipe',N=7)
   for z in (.513,1.973,3.244):box(x,.062,z,.129,.134,.037,'aluminium','Collar')
 g.instance('GS • rear of 18 and 19',(16.153,21.223,.018),.01653)
def steel(x,y,t):
 n=max(1,round(t/.135))
 for j in range(n+1):
  u=x+j*t/n
  pier(u,-y,-.067,1.071,.022 if j%12==0 else .012,'iron',n='Court rail',N=6)
 for z in (.036,.932,1.056):line((x,-y,z),(x+t,-y,z),.022,'iron','Handrail',6)
def yard(span):
 # The depth comes from the UK surface model and UCL accounts of the two
 # levels. The old map has a single height. Return to it at the campus lane.
 panel(span/2,11.063,LOW-.184,span,.351,19.905,'slate','Pit substrate')
 for x in (.11,span-.112):panel(x,9.56,LOW/2-.011,.209,-LOW+.153,23.17,'eff','Return to grade')
 # Rough Yorkstone and patch repairs separated by drain channel.
 for i in range(15):
  y=11.655+i*.632
  a=.158
  while a<span-.189:
   b=min(span-.148,a+r.uniform(.58,1.388))
   panel((a+b)/2,y,LOW-.022+r.uniform(-.00061,.0007),b-a-.006,.066,.627,r.choice(['kerb','darkpave','greenSlab','pave2','pave2','terrace']),'Rear flags')
   a=b
 for a,b in ((.091,4.54),(5.941,30.443),(31.903,43.246),(44.666,52.321),(53.741,span-.059)):
  panel((a+b)/2,EY-.028,LOW*.5-.079,b-a,-LOW+.169,.183,'wing','Transition to campus datum')
  panel((a+b)/2,EY-.023,.023,b-a,.102,.238,'kerb','Retaining cap')
  left=max(a,.061)
  for i,j in ((left,min(b,7.975)),(max(left,13.431),b)):
   if j>i:steel(i,EY+.003,j-i)
 # Interrupted grating and four short transitions. No claim of access.
 for x in (5.24,31.173,43.956,53.031):
  for j in range(12):
   z=LOW+(j+1)/12*(.049-LOW)
   panel(x,EY-(11.5-j)*.256,(z+LOW)*.5-.016,1.419,z-LOW+.053,.259,'kerb','Steps to grade')
   panel(x,EY-(11.5-j)*.256,z,1.428,.048,.262,'pave3','Nosing')
  for h in (-1,1):
   u=x+h*.708
   line((u,-EY,.985),(u,-EY+3.09,LOW+.97),.021,'iron','Rail',8)
   for j in (0,4,8,11):
    z=LOW+j/12*(.049-LOW);pier(u,-(EY-3.064+j*.256),z-.046,z+1.157,.019,'iron',n='Stanchion',N=7)
 # The high bases under the previous contour are cut down only in the
 # house/court strip. These two independent buildings remain on lane level.
 g.group('177   /   Medawar   /   A004   •   rear of 21')
 west_annex()
 g.group('177   /   Medawar   /   A034   •   Hut 34')
 shelter()

