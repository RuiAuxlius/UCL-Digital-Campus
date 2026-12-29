"""Relief window runs, local front faces -Y. Behind every depth-profile is a real wall.
Different mortar and wall finishes remain on the host building. Panels are instances
of jambs, reveal volumes, sills, frames, glazing and doors only. No facade cards."""
from blocks import Batch
from random import Random
from math import sin,cos,pi
PALETTE=dict(ldRecess='383632',ldFrame='D4CEC1',ldAlu='767878',ldGraphite='3A4040',ldHead='BBAD91',ldLight='A19070',ldSill='B5AFAA',
ldPale='B8B4AC',ldSash='EBE0CD',ldClay='7E4836',ldTerracotta='9A5A40',ldPanes0='3C454B',ldPanes1='344354',ldPanes2='596672',ldPanes3='2B3537',ldBlind='91948F',ldWarm='846549',ldSky='597480',ldLightRoom='AF8353',ldRim='656569',ldSlate='505661',ldDoor0='283F49',ldDoor1='2B3F35',ldDoor2='252628',ldDoor3='603131',ldLouvre='484643')
def unit(key):
 style,level,n,floors,entry=key
 q=Batch()
 rng=Random(967+n+431*floors+97*level+int(entry))
 # 3.15 m × 3.77 m reference bay. Up to 6 per run, up to 9 floors.
 pitch=3.15;rise=3.77
 def block(x,t,z,w,d,h,m):q.box(x,-t,z,w,d,h,m)
 def rebate(x,z,w,h,ref,trim,glass,lip=0):
  # From an outer edge set 5 mm behind the wall, through the front arris
  # to an opening set back from it. Save a few sides on the coarsest LOD.
  rect=lambda W,H,t:[(x+u*W*.5,-t,z+v*H*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
  r=.102 if level==0 else .086 if level==1 else .135
  if level>=3:
   rings=[rect(w+.14,h+.12,.01),rect(w,h,.162)]
   q.add(sum(rings,[]),[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7)],[ref]*4+[glass])
  else:
   rings=[rect(w+2*r,h+2*r,-.012),rect(w+2*r,h+2*r,.168),rect(w,h,.168),rect(w-.044,h-.034,.028)]
   fs=[(j+i,j+(i+1)%4,j+(i+1)%4+4,j+i+4)for j in (0,4,8)for i in range(4)]
   q.add(sum(rings,[]),fs+[(12,13,14,15)],[ref]*4+[trim]*4+[ref]*4+[glass])
  if level==0:
   for s in (1,-1):block(x+s*(w*.5-.013),.106,z,.069,.071,h-.028,trim)
   for s in (1,-1):block(x,.106,z+s*(h*.5-.043),w-.033,.074,.072,trim)
 for i in range(n):
  u=(i+.5-n*.5)*pitch
  for j in range(floors):
   ground=j==0;end=j==floors-1
   glass=rng.choice(('ldPanes0','ldPanes0','ldPanes1','ldPanes2','ldPanes3','ldPanes3','ldWarm','ldPanes0','ldPanes1','ldPanes3','ldLightRoom','ldPanes2'))
   if ground and entry and i==n//2:
    if style<=1:
     leaf='ldDoor%d'%rng.randrange(4)
     block(u,.07,1.456,1.469,.171,2.917,'ldRecess')
     block(u,.163,1.179,1.194,.095,2.336,leaf)
     for s in (-1,1):block(u+s*.792,.158,1.397,.18,.297,2.81,'ldFrame')
     block(u,.237,2.89,1.956,.581,.165,'ldHead')
     block(u,.322,.106,1.613,.714,.235,'ldSill')
     if level==0:
      block(u,.154,2.524,1.198,.078,.343,'ldPanes2')
      for s in (-1,1):
       block(u+s*.186,.233,2.538,.029,.046,.377,'ldSash')
       block(u+s*.775,.216,2.786,.27,.346,.152,'ldPale')
       for dz,h in ((.568,.558),(1.322,.718),(2,.37)):block(u+s*.27,.213,dz,.397,.036,h,leaf)
      block(u,.252,1.083,.375,.055,.084,'ldHead')
      block(u-.474,.257,.926,.078,.107,.101,'ldLight')
     continue
    rebate(u,1.477,2.69,2.89,'ldRecess','ldAlu','ldPanes3')
    block(u,.188,1.474,.092,.11,2.839,'ldGraphite')
    block(u,.364,3.,3.181,.9,.125,'ldRim')
    if level==0:
     for s in (-1,1):block(u+s*.164,.254,1.239,.042,.14,.643,'ldPale')
    continue
   if style==0:
    # London stock terrace, taller first-floor windows and a lower attic
    w=1.346;h=1.614 if end and floors>2 else 2.485 if j==1 else 2.022
    z=rise*j+(1.768 if end else 1.948)
    frame='ldFrame' if level<2 else 'ldPale'
   elif style==1:
    w=1.763;h=2.174 if not end else 1.952;z=rise*j+1.941
    frame='ldSill'if level<2 else 'ldRim'
   elif style==2:
    w=2.55;h=2.14 if not ground else 2.715;z=rise*j+1.899
    frame='ldGraphite'
   else:
    w=2.945;h=3.32;z=rise*j+1.886;frame='ldAlu'
    glass=rng.choice(('ldSky','ldSky','ldPanes2','ldPanes0','ldPanes2','ldPanes1','ldWarm'))
   rebate(u,z,w,h,'ldRecess',frame,glass)
   if level>=2:continue
   if style<=1:
    block(u,.138,z-h*.5-.062,w+.34,.431,.128,'ldSill')
    block(u,.111,z+.036,w,.079,.055,frame)
    block(u,.09,z,.049,.066,h,frame)
    if level==0:
     block(u,.111,z+h*.5+.096,w+.29,.21,.16,'ldHead' if style else 'ldLight')
     for s in (-1,1):block(u+s*w*.237,.082,z,.022,.053,h,frame)
     if rng.random()<.339:
      dh=rng.uniform(.15,.62)*h
      block(u,.048,z+h*.5-dh*.5,w-.047,.014,dh,rng.choice(('ldSill','ldBlind','ldPale')))
   else:
    block(u,.11,z,.076,.11,h,'ldAlu')
    if level==0 or style==3:block(u,.09,z+.209*h,w,.078,.086,'ldGraphite')
    if level==0 and style==2:block(u,.11,z-h*.5-.057,w+.24,.336,.105,'ldSill')
 return q
