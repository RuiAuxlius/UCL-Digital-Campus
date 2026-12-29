"""Hand-drawn castwork and area bridges at 16–25 Gordon Square.
Reed and palmette derived from views 2 and 5, urn and gates from 4 and 6.
A spindle, a half-leaf, a rail standard and a pavement gate have separate
profiles rather than a generic balustrade or an opacity tile.
"""
from form import *
from math import hypot
from random import Random
# Decorative leaves with raised midrib. The four spans each side of the leaf
# can fold forwards, so silhouettes work from the back as well as the road.
def frond(x,d,z,dx,dz,hw,m='iron',n='Palm leaf',curl=0):
 h=hypot(dx,dz);u=dx/h;t=dz/h
 pts=[];fs=[]
 for i,(a,w,y)in enumerate(((0,.27,0),(.21,.53,.37),(.56,1.,.72),(.84,.53,1.),(1.,.066,.64))):
  l=hw*w;k=a*(1-a)*4*curl
  for j,b in ((-l,0),(0,.46*l),(l,0),(0,-.46*l)):
   pts.append(loc(x+dx*a+(j+k)*t,d+y*hw+b,z+dz*a-(j+k)*u))
  if i:
   for j in range(4):
    p=4*i+j;q=4*i+(j+1)%4;fs.append((p-4,q-4,q,p))
 # Check the winding of a slice normal, also when dz changes sign.
 fs.extend([(3,2,1,0),(16,17,18,19)])
 g.mesh(n,pts,fs,m,False)
def lathe(x,d,z,levels,m='iron',n='Turned collar',N=10,spin=0,ratio=1.):
 pts=[];fs=[]
 for i,(a,r)in enumerate(levels):
  for k in range(N):
   t=tau*k/N+spin*i
   pts.append(loc(x+r*cos(t),d-r*sin(t)*ratio,z+a))
   if i:
    j=(i-1)*N+k;u=(i-1)*N+(k+1)%N
    fs.append((j,u,u+N,j+N))
 fs+=[tuple(reversed(range(N))),tuple(range(len(pts)-N,len(pts)))]
 g.mesh(n,pts,fs,m,False)
def flourish(x,d,z,r=.038,side=1,m='iron',name='Volute',N=13,angle=0,sweep=1.384,bar=.0071):
 pts=[];fs=[]
 # One continuous square-section spiral with a taper.
 for j in range(N+1):
  t=j/N;ab=angle+sweep*tau*t;rho=r*(1.-t*.89);rad=bar*(1-.41*t)
  u=cos(ab)*side;v=sin(ab)
  for offset,face in ((1,-1),(1,1),(-1,1),(-1,-1)):
   pts.append(loc(x+u*(rho+offset*rad),d+face*rad,z+v*(rho+offset*rad)))
  if j:
   for k in range(4):
    i=j*4+k;t=j*4+(k+1)%4;fs.append((i-4,t-4,t,i))
 fs+=[(3,2,1,0),tuple(range(len(pts)-4,len(pts)))]
 g.mesh(name,pts,fs if side<0 else [tuple(reversed(t))for t in fs],m)
def pattern():
 with g.prototype('GS • anthemion'):
  # Alternating cast pattern mounted between the top two bands.
  line((0,0,.002),(0,0,.131),.009,'iron','Middle rib',6)
  for k in (-1,1):
   frond(0,0,.008,.045*k,.052,.013,curl=.009*k)
   frond(0,.007,.008,.027*k,.091,.011,curl=-.006*k)
   frond(.029*k,0,.006,.045*k,.014,.009,curl=-.006*k)
   flourish(.042*k,0,.082,.023,k,angle=pi,bar=.0069,N=9,sweep=1.04)
  frond(0,0,.029,0,.091,.015)
  box(0,0,.007,.125,.043,.014,'iron','Shoe')
  box(0,0,.128,.053,.044,.011,'graphite','Claw')
 with g.prototype('GS • balcony cast'):
  # Spiral arrises, lobes at the shoe and branching scrolls beneath the rail.
  lathe(0,0,0,[(.014,.036),(.05,.038),(.058,.021),(.163,.018),(.169,.024),(.187,.027),(.203,.015)],N=8)
  lathe(0,0,0,[(.2+.039*k,.0129 if 1<k<10 else .0164)for k in range(13)],N=5,spin=.279)
  for k in (-1,1):
   flourish(.045*k,0,.137,.031,k,N=9,bar=.008,angle=pi)
   frond(.008*k,-.001,.164,.034*k,.078,.014,curl=.006*k)
   frond(.019*k,.008,.19,.021*k,.067,.009,curl=-.009*k)
   flourish(.032*k,0,.689,.026,k,N=8,bar=.007,angle=1.72)
  frond(0,.011,.175,0,.136,.017)
  box(0,.001,.044,.094,.039,.027,'iron','Shoe')
  box(0,0,.706,.082,.044,.019,'iron','Capital')
  # An acanthus blossom with a narrower neck.
  lathe(0,0,.726,[(.0,.024),(.013,.027),(.022,.014),(.059,.016),(.109,.037),(.138,.035)],N=7)
  for k in (-1,1):frond(.009*k,.012,.804,.043*k,.059,.014,curl=-.006*k)
  g.instance('GS • anthemion',(.087,0,.731))
 with g.prototype('GS • console'):
  box(0,-.057,-.269,.095,.159,.503,'iron','Foot')
  box(0,.427,-.064,.106,1.023,.086,'iron','Bedplate')
  # Concave bracket springing out of the wall. Parallel flanges.
  for u in (-1.,1.):
   for i in range(11):
    t=i/11;q=(i+1)/11
    def pos(a):return (.035*u,.004+.81*(a**1.71),-.085-.395*(1-a)**1.524)
    line(pos(t),pos(q),.022,'iron','Knee',7)
    a,b=pos(t),pos(q)
    if i in(2,5,8):box(.014*u,a[1],(a[2]-.07)*.5,.03,.037,-a[2]-.046,'iron','Stiffener')
  for z in (-.228,-.456):line((0,.013,z),(0,.044,z),.019,'graphite','Hot rivet',8)
 with g.prototype('GS • grille spear'):
  lathe(0,0,0,[(0,.0125),(1.135,.0125),(1.155,.02),(1.179,.014),(1.193,.023),(1.224,.021),(1.241,.028),(1.344,.021),(1.391,.0031)],N=6,ratio=.71,n='Faceted finial')
  for k in (-1,1):frond(.009*k,0,1.243,.018*k,.103,.0084,curl=.004*k)
 with g.prototype('GS • urn'):
  lathe(0,0,.0,[(0,.034),(.047,.032),(.06,.023),(.108,.021),(.138,.026),(.159,.041),(.194,.049),(.208,.048),(.216,.032),(.241,.022),(.247,.009)],N=12,n='Urn')
  for k in range(7):
   a=tau*k/7
   line((.027*sin(a),.027*cos(a),.133),(.047*sin(a),.047*cos(a),.202),.006,'graphite','Gadroon',5)
  dot(0,0,.252,.011,'graphite','Bead',8,4)
 with g.prototype('GS • foundry stay'):
  # Viewed through the gate from the pavement. Diagonal decorated strap.
  lathe(0,0,0,[(0,.049),(.067,.042),(.092,.024),(1.12,.024),(1.156,.039),(1.206,.031)],N=9,n='Standard')
  g.instance('GS • urn',(0,0,1.193))
  line((0,0,.835),(0,-.268,.084),.023,'iron','Brace',8)
  for j,(d,z,r) in enumerate(((-.134,.157,.098),(-.089,.332,.065),(-.061,.439,.043),(-.04,.546,.028))):
   def curl(t):
    q=r*(1-.82*t);v=(1 if j%2 else-1)*tau*1.08*t
    return 0,d+q*cos(v),z+q*sin(v)
   for k in range(17):line(curl(k/17),curl((k+1)/17),.011,'iron','Return scroll',6)
  for z in (.083,1.18):box(0,0,z,.091,.095,.037,'iron','Collar')
def balcony(l,r,d,h,xx):
 w=r-l;u=(l+r)/2;yr=d+.914
 for a,b,t,m in ((-.231,-.047,.967,'porc'),(-.091,-.039,.992,'drizzle'),(-.048,.0,.997,'porc'),(0,.022,.927,'lead')):
  wall(l,r,d-.177,d+t,h+a,h+b,m,'Continuous balcony • cast gutter')
 # Pairs of consoles align with joints between the window groups.
 pts=[l+.094,r-.094]
 for a,b in zip(xx,xx[1:]):pts.extend([.5*(a+b)-.251,.5*(a+b)+.251])
 for x in pts:g.instance('GS • console',loc(x,d,h-.174))
 def balustrade(a,b,y,rot=False):
  n=max(1,round((b-a)/.173));t=(b-a)/n
  for i in range(n):
   mid=a+(i+.5)*t
   x,f=(y,mid)if rot else(mid,y)
   g.instance('GS • balcony cast',loc(x,f,h+.066),-pi/2 if rot else 0.,(t/.174,1.,1.))
  for width,rise,height in ((.077,.053,.033),(.053,.775,.022),(.054,.94,.027),(.069,.959,.014)):
   p=(a+b)/2
   if rot:box(y,p,h+rise,width,b-a,height,'iron','Balcony • cast band')
   else:box(p,y,h+rise,b-a,width,height,'iron','Balcony • cast band')
 balustrade(l,r,yr)
 for x in (l+.025,r-.025,(l+r)/2):
  box(x,yr,h+.482,.052,.073,.927,'iron','Newel')
  box(x,yr,h+.966,.071,.084,.026,'graphite','Newel cap')
 return balustrade
def gate(l,r,d,a=.096,last=True):
 if r-l<.055:return
 n=max(1,round((r-l)/.196));t=(r-l)/n
 for i in range(n):g.instance('GS • grille spear',loc(l+t*(i+.5),d,a))
 for z in (.027,1.143):
  box((l+r)/2,d,a+z,r-l,.044,.038,'iron','Grating band')
 if r-l>.93:
  for j in range(1,1+round((r-l)/1.986)):
   gap=(r-l)/(1+round((r-l)/1.986));x=l+j*gap
   g.instance('GS • foundry stay',loc(x,d,a))
   box(x,d-.097,.083,.117,.387,.039,'lead','Stay plate')
 for x in ([l,r]if last else[l]):g.instance('GS • foundry stay',loc(x,d,a))
def bridge(l,r,d,centre,threshold,street,number):
 # Area gates, six risers, bridge over basement, slope rails and nosings.
 w=min(1.957 if number!=16 else 2.009,2*min(centre-l,r-centre)-.21)
 a,b=centre-w/2,centre+w/2
 side=.058;count=6;rise=(threshold-.096-side)/count;tread=.294
 nosing=street-tread*count
 wall(a,b,d-.164,nosing+.083,threshold-.426,threshold-.089,'lime1','Bridge')
 wall(a-.018,b+.018,d-.105,nosing+.045,threshold-.124,threshold-.096,'path','Landing')
 for x in (a+.115,b-.115):
  wall(x-.102,x+.102,d-.03,street-.189,-2.43,threshold-.234,'lime2','Area wall')
 for i in range(count):
  y=street-i*tread;h=side+rise*(i+1)
  wall(a,b,y-tread-.022,y,-.283,h-.056,'kerb','Stair • riser')
  wall(a-.015,b+.015,y-tread-.012,y+.027,h-.056,h,'path','Stair • projecting tread',.006)
 for hand,x in ((-1,a),(1,b)):
  for j in range(17):
   t=(j+.4)/17
   y=d+(street-d)*t;f=min(1,max(0,(street-y)/tread/count))
   z=side+rise*count*f
   lat=(x+hand*.025)
   bot=side+rise*max(0,min(count,int((street-y)/tread)))
   pier(lat,y,bot-.046,z+1.149,.0122,'iron',n='Stair pale',N=6)
   if j%2 or f>.97:lathe(lat,y,z+1.139,[(.0,.021),(.041,.017),(.047,.021),(.131,.016),(.188,.003)],'iron','Stair spear',6)
  for p,q in [((x,d+.04,threshold+1.045),(x,nosing,threshold+1.045)),((x,nosing,threshold+1.045),(x,street,side+1.141))]:
   line(p,q,.026,'iron','Continuous handrail',9)
  for y,h in ((street,side),(nosing,threshold-.096),(d+.061,threshold-.096)):
   pier(x,y,h-.04,h+1.183,.029,'iron',n='Stair post',N=8)
   g.instance('GS • urn',loc(x,y,h+1.17),scale=.755)
 for k,j in ((l,a-.053),(b+.053,r)):
  if j-k>.068:
   wall(k,j,street-.141,street+.103,-2.567,.039,'drizzle','Pavement liner')
   wall(k,j,street-.166,street+.107,.027,.094,'kerb','Coping',.006)
   gate(k,j,street,.092,last=j!=r or number==25)
 # A set of three service pipes, window bars and sump are visible below the walk.
 for h in (-.181,-.314,-.456):
  x=l+.116 if number>20 else r-.116
  line((x,d+.032,h),(x,street-.136,h),.026,'lead','Barrel pipe',8)
 for x in (l+.054,r-.054):
  wall(x-.054,x+.054,d-.052,street-.114,-2.579,.03,'porc','Partition on party line')
 wall(l,r,d-.18,street-.136,-2.62,-2.517,'slate','Light well • floor')
 x=(l+a)/2 if number>20 else(r+b)/2
 box(x,street-.637,-2.513,.329,.388,.033,'iron','Sump')
 for t in range(6):box(x-.134+t*.054,street-.637,-2.487,.018,.388,.019,'lead','Drain')

