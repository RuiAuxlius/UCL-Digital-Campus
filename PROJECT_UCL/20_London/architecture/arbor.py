"""West lawn collection • mesh trees in local metres. No alpha cards.
Scaffolds and secondary branches attach on the sampled axis of each parent.
The tree forms are art-directed approximations, not individually scanned records.
"""
from math import *
from mathutils import Vector as V
from random import Random
from geo import mesh
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def radial(a):return V((cos(a),sin(a),0))
def loft(P,R,n,r,mat='phloem',rug=.064):
 """Rotation-minimising frames on the changing tangent with coherent ridges."""
 P=[V(p)for p in P]
 ph=r.random()*tau;Vt=[];F=[];b=X if abs((P[-1]-P[0]).normalized().x)<.8 else Y
 for k,(p,rad)in enumerate(zip(P,R)):
  z=(P[min(k+1,len(P)-1)]-P[max(0,k-1)]).normalized()
  a=(b-z*b.dot(z)).normalized();c=z.cross(a);b=a
  for i in range(n):
   u=tau*i/n;v=u+ph+.081*k
   rr=rad*(1+rug*(.78*sin(v*3)+.51*sin(v*5+.81)+.53*sin(v*8+1.74)+r.uniform(-.28,.28)))
   Vt.append(p+a*(rr*cos(u))+c*(rr*sin(u)))
   if k:
    j=(k-1)*n+i;j2=(k-1)*n+(i+1)%n
    F.append((j,j2,j2+n,j+n))
 s=(len(P)-1)*n
 F.append(tuple(s+i for i in range(n)))
 mesh('Cambium • continuous growth',Vt,F,mat,True)
def pull(r,p,end,base,tip,n=7,steps=5,sag=.035,bow=.04,mat='phloem'):
 D=end-p;u=Z.cross(D).normalized()
 t=r.uniform(-1.,1.)*bow
 path=[p];R=[base*1.12]
 for j in range(1,steps):
  f=j/steps;s=sin(f*pi)
  node=p+D*f+u*(s*t+r.uniform(-.27,.27)*bow)+Z*(s*sag+bow*r.uniform(-.29,.29))
  path.append(node);R.append(base+(tip-base)*f**.872)
 path.append(end);R.append(tip)
 loft(path,R,n,r,mat,.078 if n>=9 else .041)
 return path

def blade(r,p,az,h,L,kind,tone):
 U=radial(az);W=Z.cross(U)
 # Droop under gravity towards the tip; twist varies between successive nodes.
 T=U*cos(h)+Z*sin(h);B=Z*cos(h)-U*sin(h)
 q=r.uniform(-.88,.88)
 W=W*cos(q)+B*sin(q);B=T.cross(W);B*=L;W*=L;T*=L
 curl=r.uniform(-.22,.016)
 def a(x,y,z=0):return p+T*x+W*y+B*(z+curl*x*x)
 if kind=='ginkgo':
  # Fan with petiole, a small cleft and an irregular spreading lamina.
  verts=[p,a(.36,-.023),a(.39,.021),a(.477,-.206,.049),a(.806,-.444,.039),a(.943,-.216,-.04),
   a(.891,.0,-.036),a(.987,.193,-.018),a(.841,.46,.01),a(.518,.24,.068),a(.647,.001,.06)]
  F=[(0,1,2),(1,3,4,10),(4,5,6,10),(6,7,8,10),(8,9,2,10),(1,10,2)]
 elif kind=='catalpa':
  # Paired cordate leaves. The rolled lower lobes and narrow acuminate tip read
  # clearly from the gallery and from the circular well.
  verts=[p,a(.189,-.024),a(.138,-.184,-.006),a(.294,-.323,.035),a(.519,-.317,.011),
   a(.773,-.174,-.014),a(1.07,-.013,-.04),a(.739,.152,-.002),a(.58,.348,-.038),
   a(.331,.338,.018),a(.126,.212,.035),a(.191,.018),a(.391,.003,.075),a(.657,-.018,.064)]
  F=[(0,1,11),(1,2,3,12),(3,4,13,12),(4,5,6,13),(6,7,8,13),(8,9,12,13),(9,10,11,12),(11,1,12)]
 else:
  verts=[p,a(.124,-.191),a(.404,-.368,.048),a(.677,-.24,.021),a(1.084,.016,-.028),
   a(.623,.31,-.043),a(.247,.334,-.008),a(.136,.119,.022),a(.44,.014,.066)]
  F=[(0,1,2,8),(2,3,4,8),(4,5,6,8),(6,7,0,8)]
 mesh('Terminal • '+kind,verts,F,tone,True)

def tuft(r,root,az,run,lift,kind,small,factor):
 """The tips form irregular flattened rosettes. Every petiole starts on wood."""
 n={'lime':13,'catalpa':10,'ginkgo':18}[kind]
 if small:n-=2
 n=max(6,int(n*factor))
 end=root+radial(az)*run+Z*lift
 bend=Z*r.uniform(-.17,.1)+radial(az+1.57)*r.uniform(-.115,.115)
 p=[root,root.lerp(end,.412)+bend,root.lerp(end,.756)+bend*.54,end]
 loft(p,[.0075,.005,.0037,.0018],3,r,'phloemTip',.0)
 # Mature shoots carry darker leaves at their base.
 turn=r.random()*tau;margin=r.uniform(-.51,.25)
 for i in range(n):
  f=(i+r.uniform(.08,.782))/n
  H=(.162+.829*f)*3.;j=int(H);t=H-j;at=p[j].lerp(p[j+1],t)
  v=az+pi*.72*(-1 if i%2 else 1)+.326*sin(turn+i*.756)+r.uniform(-.37,.37)
  h=r.uniform(-.32,.84)+margin+.13*f
  size=r.uniform(.144,.223) if kind=='lime'else r.uniform(.203,.326) if kind=='catalpa'else r.uniform(.119,.188)
  v+=pi if i%4>1 and kind=='ginkgo'else 0
  k=max(1,min(5,round(2.48+margin+1.13*f+r.gauss(0,.854))))
  blade(r,at,v,h,size*(.851 if small else 1.0)*(1.09-.221*f),kind,'leaf%d'%k)

def crown(seed,kind='lime',small=False,broad=False,street=False):
 r=Random(seed);cat=kind=='catalpa';gin=kind=='ginkgo'
 bark='phloemBean' if cat else 'phloem'
 if cat:
  # Local X along the ray towards the photographer before placement.
  H=[(0,0,-.094),(.004,.002,.134),(-.033,.008,.304),(-.024,.009,.584),(-.036,.029,1.12),
   (-.024,.082,1.776),(-.047,.097,2.136),(-.133,.136,2.393),(-.169,.117,2.614),(-.207,.126,3.062),(-.524,.421,3.71),
   (-.56,.412,4.514),(-.73,.434,5.64),(-.89,.514,6.238)]
  R=[.39,.32,.277,.244,.226,.213,.239,.222,.177,.151,.129,.098,.064,.014]
  arms=[(6,-1.139,2.92,2.026,.156),(6,2.49,3.18,1.353,.128),(7,.449,2.075,1.686,.12),
   (8,1.54,3.11,1.52,.102),(9,-2.04,2.883,1.381,.113),(9,-.42,2.481,1.893,.142),
   (10,.951,2.614,1.989,.097),(10,-2.937,2.271,1.541,.113),(11,2.14,1.944,1.812,.099),
   (11,-1.38,1.741,2.187,.088),(12,.29,1.247,1.536,.066),(12,-2.741,1.125,1.45,.047),(13,1.573,.947,1.08,.039)]
 elif small:
  H=[(0,0,-.046),(.01,.03,.173),(.022,.041,1.085),(.004,.064,2.147),(.013,.058,2.471)]+[(-.014-.021*i,.04+.022*i,2.78+.568*i)for i in range(8)]
  R=[.162,.113,.097,.092,.081]+[.079-.009*i for i in range(8)]
  arms=[(4+int(i*.539),tau*i*.382,1.849-.076*i,r.uniform(.24,1.21),.037-i*.0014)for i in range(16)]
 else:
  H=[(0,0,-.071),(.01,.012,.163),(.032,.032,.432),(.01,.04,1.071),(-.065,.034,1.847)]
  R=[.47,.392,.341,.291,.269]
  for j in range(13):
   x,y,_=H[-1];H.append((x+r.uniform(-.124,.121),y+r.uniform(-.135,.15),2.527+j*(.592 if gin else .514)))
   R.append(.256*(1-(j/13)**.884)+.006)
  if gin:R=[w*.76 for w in R]
  arms=[]
  for i in range(19):
   A=tau*i*.382+r.uniform(-.163,.17)
   k=(i/19);length=(2.63 if gin else 3.528)*(1.-.749*k**1.742)*r.uniform(.788,1.093)
   arms.append((5+int(i*.67),A,length,r.uniform(.71,1.541)+.24*k if gin else r.uniform(.838,2.124)+.36*k,(.132-.00471*i)*(.683 if gin else 1.)))
 if street:
  # Raised crown by the Gordon St steps. The effective footway here is
  # nearly 1.8 m above the tree pit. Grow the first laterals above it.
  H=[(x,y+.33*min(1.,max(0.,(z-1.0)*.63)),z+2.665*min(1.,max(0.,(z-.45)/2.06))) for x,y,z in H]
  arms=[(k,a,span*(1.+.604*min(0.,sin(a))),rise+.373-.362*min(0.,sin(a)),w)
         for k,a,span,rise,w in arms]
 H=list(map(V,H))
 loft(H,R,28 if not small else 14,r,bark)
 # A flared root plate, progressively disappearing into the mulch.
 for j in range(9):
  a=j*tau/9+r.uniform(-.18,.18);base=R[3]
  x=base*r.uniform(1.61,2.46)
  path=[H[3],H[1]+radial(a)*base*.734+Z*base*.867,H[1]+radial(a+.021)*x*.823-Z*base*.248,radial(a+.138)*x-Z*.016]
  loft(path,[base*.37,base*.449,base*.349,.026],9,r,bark,.096)
 if cat:
  # Insert low drooping laterals visible against the southern portico.
  # Coordinates follow the local trunk so changing wind preserves attachment.
  for i,(level,az,span,up) in enumerate([(7,-1.41,2.513,1.284),(7,.167,1.132,1.611),(8,.786,1.745,.761),
       (8,-.732,1.952,.891),(9,1.941,2.667,.531),(8,2.468,2.341,.956)]):
   start=H[level];end=start+radial(az)*span+Z*up
   p=pull(r,start,end,.064,.015,9,6,.126,.186,bark)
   for j in (2,3,4,5,6):
    a=az+(-1)**j*r.uniform(.542,1.119)
    v=p[j]+radial(a)*r.uniform(.347,.932)+Z*r.uniform(-.281,.242)
    twig=pull(r,p[j],v,.018,.006,5,3,.077,.048,'phloemTip')
    for k in range(7):
     lift=r.uniform(-.281,.426)
     tuft(r,twig[min(3,1+k%4)],a+k*2.4,r.uniform(.267,.597),lift,kind,small,1.284)
  r.seed(seed+13691)
 for j,(ind,a,liftout,dz,width)in enumerate(arms):
  root=H[ind];end=root+radial(a)*liftout+Z*dz
  arm=pull(r,root,end,width,.021 if not small else .012,13 if not small else 7,7,.186 if not gin else -.213,.208,bark)
  # Inner elbow and leaders grow up, terminal lengths decrease at the crown.
  points=[2,4,6,7] if not cat else [2,4,5,6,7]
  for k,ii in enumerate(points):
   az=a+(1 if k%2 else -1)*r.uniform(.65,1.44) if ii<7 else a+r.uniform(-.48,.48)
   L=(.566 if small else .896 if gin else 1.085)*r.uniform(.642,1.367)
   rise=r.uniform(.212,1.439)*(.711 if small else 1.)+(.19 if gin else 0.)
   b=arm[ii]
   shoot=pull(r,b,b+radial(az)*L+Z*rise,max(.013,width*(.7-.068*ii)),.012,6,4,r.uniform(-.067,.121),.127)
   for side in range(2 if small else 3):
    az1=az+(-1.11,1.062,.061)[side]+r.uniform(-.462,.392)
    spread=(.416 if small else .681 if gin else .969)*r.uniform(.441,1.1)
    rise1=r.uniform(-.482,.814)+(.163 if gin else .0)
    b=shoot[2+side] if not small else shoot[2+side*2]
    tip=b+radial(az1)*spread+Z*rise1
    p=pull(r,b,tip,.0153 if not small else .011,.006,4,3,.057,.077,'phloemTip')
    # The whorls point in every direction. Overlapping tips avoid spherical clumps.
    count=4 if small else 6 if cat or broad else 5
    for c in range(count):
     idx=[1,2,3,3,3,2][c];az2=az1+c*2.397+r.uniform(-.29,.31)
     run=r.uniform(.246,.792)*(.743 if small else 1)
     high=r.uniform(-.379,.612)+.164*rise1
     tuft(r,p[idx],az2,run,high,kind,small,1.097 if broad else 1.)

