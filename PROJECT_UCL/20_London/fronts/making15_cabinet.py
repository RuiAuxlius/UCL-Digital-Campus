"""The four-bay display at hand level, Bloomsbury Materials Library.

The overlapping clusters follow the 9 March 2024 reference published by
the Institute of Making. Silhouettes describe colours and positions only.
Their identities, internal construction and today's arrangement are unknown.
The optical view is registered to the shelf edges in detail_fit.py.
"""
from making15_parts import *
from making15_cases import loft,gloves
finish('fabric',Horsehair='30221b',Wisp='64584c',Fleece='706560',
       Velvet='2e3641',Roving='aea198',CobaltFelt='233d6a',SandFelt='a99b84')
finish('stone',Basalt='464145',WhiteQuartz='dfd4be',Vein='644028',
       Apricot='c6853c',Almond='e2bb6e',Onyx='734437',Heart='9a6134',PaleQuartz='dbcfb5')
finish('paint',Slip='f3e5cb',Milk='ebe2cd',Saffron='c78217',TeaRed='9c4217',
       Butter='e2c266',Bistre='55331e',Auburn='62372b',Porcelain='f0ede2')
R=Random(90324)
def chipped(f,x,d,z,r,w,h,tone,tag='Ore',seed=9):
 # Staggered, non-repeated rings of planar triangular facets.
 n=11;v=[];faces=[]
 gen=Random(seed)
 for j,(scale,rise) in enumerate([(.71,0),(1.,.259),(.86,.684),(.57,.905),(.198,.981)]):
  for i in range(n):
   t=(i+.48*j)*tau/n;rad=scale*gen.uniform(.808,1.2)
   v.append(f.p(x+r*(rad*cos(t)+.114*j/4),d+w*rad*sin(t),z+h*rise*(1 if not j else gen.uniform(.918,1.028))))
   if j:
    a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
    faces.extend([(a,b+n,b),(a,a+n,b+n)])
 faces.append(tuple(range(n)));faces.append(tuple(range(len(v)-1,len(v)-n-1,-1)))
 g.mesh(tag,v,faces,m(tone))
def vessel(f,x,d,z,r,h,tone,tag='Slip casting',pinch=0):
 loft(f,x,d,z,[(h*a,.0,.0,r*b,r*b)for a,b in [
     (0,.53),(.12,.634),(.36,.92),(.597,1.),(.785,.874),(.962,.743),(1,.81),
     (.992,.69),(.91,.64),(.8,.714),(.6,.846),(.425,.755),(.3,.621),(.21,.51)]],
     tone,tag,21,pinch)
def agate(f,x,d,z,scale):
 # A polished section, with successive dark and light bands at the rim.
 n=31;ratios=[1.,.977,.913,.894,.787,.753,.69,.54,.491,.428,.324,.298,.223,.183,.147]
 def ring_at(j,h):
  poly=[]
  for i in range(n):
   t=tau*i/n;r=(1+.043*cos(3*t+.25)+.027*sin(4*t)+.016*sin(11*t+j*.134))*ratios[j]*scale
   poly.append(f.p(x+r*.111*cos(t)+.019*scale*sin(t),d+h,
                   z+scale*.146+r*.134*sin(t)))
  return poly
 a=ring_at(0,-.022)
 g.mesh('Matrix   /   cut face',a,[tuple(range(n-1,-1,-1))],m('Basalt'))
 for j,k in enumerate(['Vein','Onyx','Heart','Vein','Apricot','Almond','Apricot','Heart','Almond','Apricot','Heart','WhiteQuartz','Almond','PaleQuartz','Heart']):
  b=ring_at(j,.00016*j)
  g.mesh('Agate   /   band',a+b,[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)],m(k))
  a=b
 g.mesh('Quartz heart',a,[tuple(range(n))],m('Vein'))
 for k in (-1,1):f.span('Specimen fork',(x+.070*k,d+.002,z+.064),(x+.049*k,d-.033,z),.0034,'Bronze',7)
 f.b('Cradle',x,d-.021,z+.007,.115,.071,.014,'Ebony')
def brush(f,x,d,z):
 f.b('Comb',x,d,z,.146,.019,.014,'Ebony',.001)
 for i in range(58):
  u=(i/57-.5);j=x+u*.136;h=R.uniform(.235,.302)-abs(u)*.044
  t=R.uniform(.0026,.0068);v=d+R.uniform(-.016,.012)
  a=[(j,v,z),(j+.007,v+.009,z-h*.31),(j-.002+u*.013,v+.016,z-h*.67),
     (j+R.uniform(-.007,.008)+u*.027,v+.032,z-h)]
  for n in range(3):
   f.span('Bound fibre',a[n],a[n+1],t,('Wisp'if i%8==0 else 'Horsehair'),5,t*.24 if n==2 else None)
def bays(f,W):
 R.seed(90324)
 layer('14b • Materials Library / vessels, films and rolls')
 # The row just above eye level.
 z=2.197
 chipped(f,.142,-.307,z,.115,.125,.272,'Vein','Bark   /   fractured end',16)
 f.b('Specimen plinth',.407,-.2,z+.012,.223,.19,.024,'Ebony',.002)
 vessel(f,.412,-.183,z+.024,.122,.285,'TeaRed','Burnished earthenware',.045)
 f.span('Applied handle',(.508,-.154,z+.275),(.553,-.154,z+.254),.013,'TeaRed')
 f.span('Applied handle',(.553,-.154,z+.254),(.514,-.154,z+.156),.014,'TeaRed')
 cyl('Milk-glass cylinder',*f.p(.946,-.283,z+.151),.149,.301,'Slip',32,.136)
 ring('Flanged top',f.p(.946,-.283,z+.299),2,.154,.011,'Milk',32)
 # Two small, dark, naturally irregular containers.
 for j,(u,r,h)in enumerate(((1.361,.084,.199),(1.522,.09,.244))):
  vessel(f,u,-.24,z,r,h,'Black' if j else 'Graphite',pinch=.107)
  ring('Pot handle',f.p(u-r,-.246,z+h*.484),0,.037,.011,'Ebony',14)
 f.b('Slate',1.686,-.382,z+.167,.161,.056,.334,'Shadow',.003)
 for j,(u,h,r)in enumerate([(1.994,.219,.043),(2.098,.328,.035),(2.246,.206,.064),(2.411,.337,.046)]):
  cyl('Roll',*f.p(u,-.246,z+h/2),r,h,('Milk','Aluminium','Silver','Porcelain')[j],16)
  for t in (.004,h-.004):
   cyl('Rolled edge',*f.p(u,-.246,z+t),r+.006,.007,('Copper','GreyIron','Clay','Soot')[j],18)
 layer('14c • Materials Library / polished sections')
 z=1.594
 f.b('Yellow panel',.379,-.395,z+.177,.35,.045,.353,'Butter',.004)
 for j in range(35):
  f.disk('Inclusion',R.uniform(.228,.523),-.370,z+R.uniform(.015,.317),R.uniform(.001,.004),.004,'Rim',6)
 for k,n in enumerate(['Ply','CedarEnd','Shell']):
  f.b('Veneer',.114+k*.026,-.266,z+.186,.012,.29,.372-.04*k,n)
 for i in range(8):
  ring('Elastic coil',f.p(.228+.009*i,-.087+i*.011,z+.014+i*.011),2,.086-.006*i,.007,'Shell',18)
 for j in (1,2):
  x=(j+.5)*W if j==1 else 3*W
  f.b('Thin glass shelf',x,-.246,1.854,W*(j if j==2 else 1)-.033,.511,.012,'Flint')
  f.b('Polished edge',x,.009,1.857,W*(j if j==2 else 1)-.034,.007,.004,'Brushed')
 chipped(f,.768,-.282,z,.104,.124,.164,'Auburn','Manganese',221)
 chipped(f,.754,-.277,z+.132,.067,.075,.121,'GreyIron','Manganese',212)
 agate(f,1.129,-.151,z,.913)
 f.b('Dark stone tile',1.366,-.374,z+.115,.177,.041,.226,'Basalt')
 f.span('Angled rod',(1.31,-.223,z+.24),(1.552,-.191,z+.028),.016,'Fiddle',10)
 for j in range(9):
  u=1.63+.062*j
  chipped(f,u,-.268+.073*sin(j),z,.031+.008*(j%4),.053,.127+.044*cos(j),
          ('WhiteQuartz','Earth','PaleQuartz','PaleStone','Ivory','Roving','SandFelt','Fleece','Roving')[j],
          'Found specimen',381+j)
 f.b('Striped block',2.359,-.382,z+.112,.203,.065,.224,'Rag')
 for i in range(8):f.b('Felt',2.359,-.345,z+.018+.025*i,.2,.006,.008,'Wisp')
 z=1.865
 vessel(f,.763,-.21,z,.074,.157,'Safety')
 for i in range(5):
  f.span('Test rod',(.769,-.218,z+.02),(.71+.021*i,-.206+.012*i,z+.174+.027*(i%3)),.0056,['Ply','CedarEnd','Ply','Brass','CedarEnd'][i])
 for j in range(6):
  x=.924+.05*j;t=.082+.038*(j%3)
  cyl('Sample',*f.p(x,-.241,z+t/2),.019,t,'AmberGlass'if j%2 else 'Honey',9)
 for j in range(5):
  f.b('Film samples',1.51+.023*j,-.149,z+.058,.022,.146,.116,['Velvet','Honey','Pearl','Black','Clay'][j],.002)
 # A large folded basket and two loops of bent wire.
 for i in range(6):
  ball('Cobalt braid',*f.p(1.941+.013*i,-.263,z+.014+.012*i),(.142-.013*i,.08,.016),'CobaltFelt' if i%2 else 'Velvet',10,6)
 for i in range(2):
  pts=[f.p(1.727+t*.418,-.302+.035*sin(pi*t)+i*.029,z+.032+.151*sin(t*pi)+.01*i)for t in [j/22 for j in range(23)]]
  path('Basket hoop',pts,.0043,'Wire',6)

 # Bottom register. A clear jar, compressed fibres, latex forms and a
 # brush hang in front of several larger samples. Leave air between objects.
 layer('14d • Materials Library / fibre, quartz, latex')
 z=.981
 brush(f,.91,.078,1.595)
 # Hand-shaped ochre form with ridges running around the split mould
 chipped(f,.168,-.226,z,.12,.122,.331,'Apricot','Amber form',653)
 for j in range(4):
  ring('Pressed curl',f.p(.157,-.114+j*.002,z+.121),0,.052+.0093*j,.0041,'Honey',19)
 for j in range(6):
  x=.414+.063*j
  f.b('Standing specimen',x,-.387,z+.103,.054,.034,.206,'Onyx'if j%3 else 'Heart')
 f.b('Sample slide',.456,-.358,z+.071,.062,.014,.132,'Chalk')
 cyl('Wood pin',*f.p(.608,-.139,z+.093),.022,.186,'Natural',15)
 f.b('Split plank',.712,-.296,z+.19,.071,.083,.379,'CedarEnd',.003)
 # Glass wall and shoulder of a sample pot are a revolved mesh.
 loft(f,.981,-.272,z,[(h,0,0,r,r)for h,r in ((.0,.143),(.016,.158),(.267,.153),(.319,.122),(.327,.075),
   (.363,.072),(.365,.066),(.332,.069),(.305,.116),(.261,.145),(.02,.151),(.012,.128))],
   'Float','Glass collecting jar',28)
 for i in range(9):
  chipped(f,.933+.068*sin(i*1.95),-.256+.058*cos(i*1.95),z+.016+.024*(i//3),
          .029,.023,.069,'Almond'if i%3==0 else 'PaleQuartz','Loose stone',132+i)
 f.b('End grain',1.017,-.076,z+.068,.198,.113,.136,'Sapele',.004)
 gloves(f,2.235*W,-.205,z+.005)
 for x,d,w,h,tone in [(1.685,-.398,.184,.331,'Heart'),(1.882,-.377,.222,.436,'Brushed'),
                       (2.061,-.381,.087,.337,'Auburn'),(2.237,-.396,.097,.374,'Mineral')]:
  f.b('Stacked tile',x,d,z+.5*h,w,.044,h,tone,.002)
 for j in range(6):
  u=1.684+.077*j
  if j%2==0:
   chipped(f,u,-.173,z,.049,.074,.071+.034*j,'Chalk'if j else 'Raku','Plaster study',1641+j)
  else:
   h=.056+.019*j
   cyl('Chipped biscuit',*f.p(u,-.207,z+.5*h),.031,h,'Sapele'if j==5 else 'Porcelain',13)
 for j in range(19):
  p=(2.283+j*.006,-.246+j*.002,z)
  q=(2.404+j*.006,-.313,z+.466+.051*sin(j/5.))
  f.span('Fibre bundle',p,q,.0047,'Ply'if j%2 else 'Fiddle',6)
 for j in range(6):
  for k in range(6):
   ring('Chain mesh',f.p(2.335+.024*j,-.103+.004*(k%2),z+.016+.023*k),0,.0135,.0015,'Brass',9,4)
 # Accession cards have fronts, folded bases and engraved dashes. Keep
 # stepping clear of the pale jar, whose front nearly touches the case.
 for i in (0,2,3,4,5,7,8,10,11,12,13,14,16):
  u=.073+i*.144+.013*sin(i)
  f.b('Catalogue number',u,.046,z+.008,.049,.039,.016,'Ivory',.001)
  for j in range(5):f.b('Small type',u-.011+.005*j,.066,z+.009,.0029,.0015,.004+.0019*(j%2),'Ink')
  if i%2 or i in (2,4,12):
   chipped(f,u,-.009,z-.001,.025,.021,.034,['Bistre','Lime','Vein','Honey'][i%4],'Touch sample',97+i)

