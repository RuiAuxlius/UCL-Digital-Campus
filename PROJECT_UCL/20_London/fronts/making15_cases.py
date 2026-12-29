"""Close-range Materials Library objects and cabinet joinery.
The layout follows the wide view of the Bloomsbury collection. The individual
objects are material studies. No accession numbers, attributions or scans.
"""
from making15_parts import *
finish('rubber',Mould='079c92',GloveEdge='1f796c',GloveWall='03605c')
finish('wood',Sapele='71462b',Fiddle='90623d',CedarEnd='a47c57')
finish('paint',Raku='293239',LinenCase='b4a077',Alabaster='f2e9cb',Mineral='393c43',Kelp='2c5146',Pearl='d0e1c4')
def loft(f,x,d,z,profiles,key,tag,n=16,ripple=0,face=1,cap=True):
 # Each row defines an elliptical centre line with independent radii and
 # optional turning. Use the winding of Face.p, where d points outwards.
 verts=[];polys=[]
 for j,line in enumerate(profiles):
  h,u,v,a,b=line[:5];phase=line[5]if len(line)>5 else 0.
  for i in range(n):
   t=tau*i/n
   offset=ripple*sin(t*4.+j*.473)
   dx=cos(t)*a*(1+offset);dd=-sin(t)*b*(1+offset*.671)
   U=u+cos(phase)*dx-sin(phase)*dd
   V=v+sin(phase)*dx+cos(phase)*dd
   verts.append(f.p(x+face*U,d+V,z+h))
   if j:
    k=j*n+i;p=j*n+(i+1)%n
    polys.append((k-n,p-n,p,k))
 if cap:polys.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
 if face<0:polys=[tuple(reversed(p))for p in polys]
 g.mesh(tag,verts,polys,m(key),True)
def gloves(f,x,d,z):
 # Flared gauntlets, moulded thumbs, rolled edge and shallow joint folds.
 for side in (-1,1):
  u=x+.077*side;v=d+side*.012
  hand=f.shift(u,v,-side*.131)
  layers=[(.0,0.,.0,.060,.047),(.007,.0,.0,.0605,.047),(.026,.0,.0,.057,.045),
    (.124,-.003,0.,.041,.029),(.138,-.002,.0,.04,.026),(.147,.002,.0,.042,.027),
    (.158,.006,.0,.044,.031),(.177,.009,.001,.051,.034),(.194,.01,.001,.055,.035),
    (.218,.004,.0,.056,.032),(.249,.001,.002,.056,.028),(.267,.0,.002,.051,.023),
    (.279,-.002,.001,.045,.017)]
  loft(hand,0,0,z,layers,'Mould','Natural latex  /  palm',20,.029,side)
  loft(hand,0,0,z,[(h,0,0,w,r)for h,w,r in ((.0,.061,.047),(.002,.0625,.048),(.005,.062,.048),(.008,.0602,.047))],
       'GloveEdge','Rolled hem',20,.012,side,False)
  for i in range(4):
   a=(i-1.5)*.026
   rise=(.073,.094,.105,.096)[i]
   root=(.249,.261,.267,.258)[i]
   def trace(t,r):
    return root+t*rise,a*(1.+t*.174)+.002*t,.004+.018*t*t,r,r*1.08
   layers=[trace(t,r)for t,r in ((-.09,.015),(.173,.0149),(.343,.0138),(.389,.0124),(.407,.0132),
    (.58,.0123),(.67,.0116),(.689,.0121),(.851,.0113),(.947,.0097),(.991,.0065),(1.012,.0029))]
   loft(hand,0,0,z,layers,'Mould','Natural latex  /  fingers',12,.012,side)
  # The thumb curves out of the palm then tips inward. Pair the two hands.
  loft(hand,0,0,z,[(.166,.026,.01,.021,.017),(.187,.041,.018,.025,.021),
    (.211,.054,.024,.022,.021),(.227,.065,.029,.017,.018),(.239,.071,.035,.015,.015),
    (.254,.074,.04,.014,.014),(.274,.073,.043,.0128,.012),
    (.283,.072,.044,.009,.009),(.286,.071,.044,.0038,.004)],'Mould','Natural latex  /  thumb',14,.012,side)
def upper(f,i,x,z):
 # Tall pieces interrupt the repeat of the shelf dividers. The tabulated
 # rest heights are limited by the underside of the next case light.
 high=z>2.7
 if high and i in (2,6,8,13) or not high and i in (1,9):
  # Fluted and thrown test pieces with hollow throats.
  a=[(.0,.102),(.021,.111),(.038,.091),(.059,.092),(.12,.139),(.24,.151),(.301,.138),
     (.345,.114),(.385,.119),(.423,.149),(.442,.156),(.45,.159),(.451,.144),(.426,.131),(.391,.112),(.338,.09)]
  factor=.76 if i in (2,13) else 1.
  prof=[(h*factor,.021*sin(8*h),.0,r*.991,r*.808,h*.884) for h,r in a]
  loft(f,x,-.257,z,prof,['Raku','Alabaster','LinenCase','Honey'][(3*i+int(high))%4],'Fired study',24,.047 if i!=2 else .133,cap=False)
  if high and i==13:
   for j in range(6):
    f.b('Hydrostatic sample',x-.203,-.168,z+.016+j*.035,.134,.183,.033,'Alabaster' if j%2 else 'Ply')
  return True
 if high and i in (4,11) or not high and i in (2,6):
  # A round laminated test resting on two small concealed stands.
  for side in (-1,1):f.b('Exhibit cradle',x+side*.10,-.274,z+.041,.036,.201,.082,'Sapele',.002)
  for j in range(9):
   rad=.161+.033*sin(j*.337)
   tag=['Mineral','Kelp','Fiddle','LinenCase'][(i+j//4)%4]
   ring('Rolled laminate',f.p(x,-.343+j*.021,z+.222),0,rad,.015,tag,30)
  for j in range(8):
   a=tau*(j+.5)/8
   f.span('Binding wire',(x+.143*sin(a),-.148,z+.222+.143*cos(a)),(x+.207*sin(a),-.148,z+.222+.207*cos(a)),.004,'Latten',7)
  return True
 if not high and i in (0,4,7,12):
  for j in range(3):
   u=x+.164*(j-1);h=(.323,.441,.276)[j]
   f.b('Upright block',u,-.258,z+h*.5,.149,.244,h,['Raku','CedarEnd','Pearl','Kelp','Honey','Kayak'][(i+j)%6],.012)
   for n in range(4):
    f.b('Rebate',u,-.135,z+.066+.033*n,.111,.005,.008,'Alabaster' if j==1 else 'Mineral')
  return True
 return False
def joinery(f,i,x,w):
 if i not in (4,5):return False
 for j in range(5):
  h=.1634
  a=.118+j*h
  f.b('Drawer   /   ends',x,.046,a+.5*h,w-.008,.024,h-.007,'Sapele',.0013)
  f.b('Drawer   /   inset',x,.062,a+.5*h,w-.015,.019,h-.014,'Walnut' if (j+i)%2 else 'Fiddle',.0016)
  f.b('Label lip',x,.074,a+.117,.117,.005,.036,'Latten')
  f.b('Cream card',x,.077,a+.117,.093,.002,.024,'Alabaster')
  f.b('Label rule',x-.006,.0785,a+.118,.061,.001,.004,'Mineral')
  f.disk('Lock rose',x,.078,a+.051,.017,.017,'Latten')
  f.disk('Knob',x,.093,a+.052,.009,.021,'Bronze',10)
 return True

