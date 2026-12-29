"""Workshop fittings in the sequence seen in UCL's Bloomsbury photographs.
Only fixed display geometry. All dimensions are indicative for a walk-through.
"""
from making15_parts import *
from making15_shop import MEZZ,MST,LEFTW,RIGHTW
from making15_library import body,jar
def rack(f,u,w,z,depth=.67,n=3,key='White',top='Stone'):
 f.b('Toe',u,depth*.49,z+.079,w-.046,depth-.088,.152,'Ink')
 f.b('Cabinet',u,depth*.49,z+.476,w-.018,depth-.062,.707,'GreyIron')
 f.b('Top',u,depth*.494,z+.881,w,depth+.053,.089,top,.007)
 for i in range(n):
  x=u+(i-(n-1)*.5)*w/n
  f.b('Door',x,depth-.003,z+.478,w/n-.012,.049,.708,key,.003)
  f.b('Pull',x-.181*w/n,depth+.035,z+.764,.156,.031,.017,'Steel')
def bench(f,w,d):
 z=LOW
 for s in (-1,1):
  u=s*(w/2-.113)
  for t in (-1,1):
   q=t*(d/2-.094)
   f.b('Foot',u,q,z+.04,.094,.091,.064,'Dark')
   f.b('Leg',u,q,z+.452,.078,.078,.833,'PaleStone')
  f.b('Stretcher',u,0.,z+.174,.062,d-.107,.078,'Stone')
  f.b('Apron',.0,s*(d*.5-.118),z+.776,w-.084,.05,.177,'Chalk')
  f.b('Drawer bank',-w*.204,s*d*.229,z+.504,w*.431,d*.408,.405,'Board')
  for j in range(3):
   f.b('Drawer',-w*.204,s*d*.446,z+.356+j*.142,w*.421,.055,.136,'Ply',.002)
   f.b('D pull',-w*.204,s*d*.474,z+.358+j*.142,.149,.02,.018,'Lip')
 f.b('Shelf',.0,.0,z+.243,w-.31,d-.234,.055,'Natural')
 f.b('Laminated top',.0,.0,z+.884,w,d,.079,'Pine',.01)
 for i in range(4):f.b('Glue line',.0,d*(i-1.5)/4,z+.922,w-.025,.004,.005,'Beech')
 # Workholding and green cutting mat with fine white ruled edge.
 f.b('Mat',-.07,.0,z+.927,.828,.638,.009,'Fern')
 for i in range(29):f.b('Registration',-.47+i*.027,.287,z+.932,.003,.011 if i%5 else .033,.0015,'Ivory')
 f.b('White rule',-.07,.287,z+.932,.789,.002,.0014,'Air')
 u=w*.5-.395
 f.b('Blue stock',u,d*.5-.033,z+.808,.316,.332,.197,'Blue',.008)
 f.b('Beech jaw',u,d*.5+.121,z+.842,.351,.067,.201,'Oak',.005)
 f.b('Jaw plate',u,d*.5+.171,z+.819,.238,.046,.151,'Blue',.006)
 f.disk('Spindle',u,d*.5+.239,z+.817,.051,.11,'GreyIron')
 for s in (-1,1):
  f.span('Lever',(u,.5*d+.227,z+.819),(u+s*.173,.5*d+.227,z+.819+s*.079),.013,'BrightSteel',9)
  ball('End',*f.p(u+s*.174,.5*d+.227,z+.819+s*.08),.025,'Steel')
 # Work lamp and scattered in-progress material studies.
 f.disk('Base',-w*.5+.267,-.271,z+.946,.059,.079,'GreyIron')
 p=(-w*.5+.267,-.304,z+.953);q=(p[0]-.103,-.352,z+1.391);r=(q[0]+.366,-.127,z+1.713)
 f.span('Lamp arm',p,q,.014,'Black')
 f.span('Lamp arm',q,r,.013,'Black')
 f.span('Shade',r,(r[0]+.044,-.066,z+1.596),.047,'Graphite',10,.095)
 f.span('Light',(r[0]+.044,-.066,z+1.596),(r[0]+.049,-.061,z+1.586),.079,'WhiteLite',10)
 for i in range(8):
  f.b('End grain block',-.988+.083*i,-.27,z+.946+RNG.uniform(.0,.03),.079,.314,.047,'Ply'if i%2 else 'Oak')
 for i in range(3):
  box('Testing offcut',*f.p(-.063+i*.145,.022,z+.944),.121,.106,.021,('Zinc','Copper','Ply')[i],.0,f.a+.108*i)
 f.b('Tote',w*.156,.043,z+.418,.583,d-.49,.298,'LeafGlass',.014)
 f.b('Lid',w*.156,.043,z+.574,.594,d-.468,.038,'Smoke',.004)
def stool(x,y,z):
 cyl('Foot',x,y,z+.733,.179,.051,'Soot',14)
 cyl('Seat',x,y,z+.764,.164,.026,'Cover',13)
 for i in range(4):
  a=pi*.5*i+.245
  tube('Leg',(x+.112*cos(a),y+.112*sin(a),z+.727),(x+.19*cos(a),y+.19*sin(a),z+.018),.019,'Black',7)
  cyl('Rubber shoe',x+.19*cos(a),y+.19*sin(a),z+.025,.023,.047,'Cover',7)
 arc('Hoop',x,y,z+.273,.162,.012,'Dark',12)
def cabinet(f,u,w,h,z=LOW):
 f.b('Body',u,.443,z+h*.5,w,.631,h-.09,'Soot')
 for i in (-1,1):
  f.b('End rib',u+i*(w/2-.021),.466,z+h/2,.033,.68,h,'Inox')
  for j in (-1,1):f.span('Castor',(u+i*(w/2-.091),.443+j*.247,z+.062),(u+i*(w/2-.091),.443+j*.247+.052,z+.062),.058,'Mat')
 for i in range(6):
  t=z+.147+(h-.138)*(i+.5)/6
  f.b('Drawer',u,.757,t,w-.068,.087,(h-.156)/6,'Shadow',.002)
  f.b('Rail',u,.807,t+(h-.196)/12,w-.071,.034,.024,'BrightSteel')
  f.disk('Number',u,.821,t+.029,.021,.025,'Orange' if i%2 else'Ivory')
 f.b('Top',u,.449,z+h,w+.063,.773,.059,'GreyIron')
def flywheel(f,u,d,z,r,key='Steel'):
 for i in range(3):
  t=tau*i/3
  f.span('Spoke',(u,d,z),(u+r*cos(t),d,z+r*sin(t)),.011,key,7)
 f.disk('Hub',u,d+.036,z,.036,.071,key)
 # Face normal is the x axis at the machine bay.
 ring('Handwheel',f.p(u,d,z),0 if abs(f.s)>.55 else 1,r,.013,'BrightSteel',17)
 f.span('Crank',(u+r,d,z),(u+r,d+.102,z),.015,'Black',8)
def equipment(f,u,z):
 f.b('Readout',u,.495,z,.339,.108,.202,'Shadow',.009)
 f.b('LCD',u-.063,.554,z,.185,.027,.17,'Net')
 for t in range(3):
  f.b('Display',u-.059,.575,z+.05-t*.053,.123,.017,.017,'Silver')
  for i in range(3):
   f.b('Key',u+.063+.038*i,.558,z+.05-.049*t,.03,.022,.031,'Signal' if i==2 and t==2 else 'Aluminium',.003)
 f.span('Arm',(u,.47,z),(u,.251,z-.231),.036,'Steel')
 f.span('Support',(u,.251,z-.231),(u,.255,LOW+.86),.037,'Inox')
def machinery():
 layer('20 • Machine shop / lathe, mill and saw')
 f=Face(LEFTW,.0,pi/2);z=LOW
 # Mill, blue vice and jib display.
 u=13.045
 f.b('Plinth',u,.448,z+.429,.683,.763,.796,'Forest',.018)
 for t in range(2):
  f.b('Door',u,.837,z+.251+t*.359,.56,.031,.317,'Greywall',.008)
  f.b('Latch',u-.213,.865,z+.269+t*.364,.028,.031,.093,'Ink')
 f.b('Base',u,.433,z+.793,.73,.876,.109,'Bottle',.012)
 f.b('Column',u,.236,z+1.311,.265,.217,1.036,'Forest')
 f.b('Saddle',u,.591,z+.937,.438,.563,.222,'Bottle',.009)
 flywheel(f,u,.918,z+.933,.092)
 f.b('Bed',u,.604,z+1.075,.964,.399,.083,'Steel',.007)
 for t in range(5):f.b('Slot',u,.448+t*.075,z+1.118,.952,.019,.004,'Dark')
 for t in (-1,1):
  f.b('Vice',u+.139*t,.582,z+1.189,.089,.175,.138,'Blue')
  f.b('Jaw',u+.094*t,.582,z+1.206,.019,.173,.073,'Inox')
 f.b('Head',u,.46,z+1.653,.391,.47,.482,'Ivory',.028)
 cyl('Cover',*f.p(u,.346,z+1.973),.147,.261,'Dark',13)
 cyl('Spindle',*f.p(u,.593,z+1.391),.071,.187,'Inox',10,.091)
 cyl('Tip',*f.p(u,.593,z+1.283),.031,.049,'GreyIron',9,.046)
 for t,k in enumerate(('Red','Read','Signal')):
  f.disk('Button',u+.098*(t-1),.744,z+1.557,.037,.064,k)
 f.span('Lever',(u+.149,.571,z+1.636),(u+.34,.571,z+1.776),.014,'Inox')
 ball('Tip',*f.p(u+.34,.571,z+1.776),.032,'Black')
 equipment(f,13.427,z+1.885)
 cabinet(f,14.079,.771,.901)
 for i in range(5):
  f.b('Tool block',13.796+.151*i,.059,z+1.727,.135,.081,.182,'Crimson'if i%2 else'Signal')
  f.span('Tool',(13.804+i*.151,.2,z+1.658),(13.804+i*.151,.2,z+1.851),.027,'Dark',6)
  f.b('Holder',13.811+.151*i,.14,z+1.707,.137,.129,.094,'Red')
 # Green lathe with separate headstock, ways, carriage and tailstock.
 u=15.553
 for s in (-1,1):
  x=u+.553*s
  f.b('Foot',x,.482,z+.411,.443,.761,.757,'Bottle',.013)
  for t in (-1,1):f.b('Shoe',x+t*.154,.747,z+.034,.116,.136,.063,'Mat')
 f.b('Tray',u,.526,z+.803,1.719,.854,.104,'Bottle',.013)
 f.b('Rear tray',u,.152,z+1.169,1.632,.098,.732,'Bottle')
 f.b('Bed',u,.536,z+.966,1.512,.451,.171,'Forest')
 for t in (.412,.597,.809):
  f.span('Guide',(u-.663,t,z+1.041),(u+.764,t,z+1.041),.024,'Inox')
 f.b('Headstock',u-.569,.515,z+1.223,.379,.522,.539,'Greywall',.031)
 f.b('Tailstock',u+.526,.491,z+1.172,.257,.192,.271,'Mint',.013)
 for t in (0,1):
  k=u-.337+.671*t
  f.span('Spindle',(k-.051,.532,z+1.229),(k+.052,.532,z+1.229),.115 if not t else .073,'Steel',11)
  for i in range(3):f.disk('Knob',u-.638+i*.085,.833,z+1.148+.071*t,.021,.072,('Inox','Dark','Red')[i])
 f.b('Carriage',u+.109,.627,z+1.039,.286,.447,.137,'Fern')
 f.b('Tool post',u+.071,.591,z+1.167,.149,.173,.086,'Zinc')
 f.b('Apron',u+.109,.806,z+.953,.331,.113,.208,'Mint')
 flywheel(f,u+.138,.901,z+.94,.097)
 equipment(f,u-.564,z+1.791)
 # Rolling bin with unequal lengths of timber in front of the saw.
 u=17.031
 for s in (-1,1):
  f.b('End',u+s*.39,.421,z+.424,.052,.622,.684,'Ply')
  f.b('Side',u,.421+s*.296,z+.291,.798,.04,.367,'Natural')
  f.disk('Wheel',u+s*.31,.617,z+.069,.063,.083,'Ink')
 f.b('Bottom',u,.42,z+.153,.813,.632,.094,'Oak')
 for i in range(27):
  a=u+RNG.uniform(-.318,.31);h=RNG.uniform(.411,1.38);d=RNG.uniform(.198,.664)
  trim('Offcut',f.p(a,d,z+.207),f.p(a+RNG.uniform(-.129,.139),d+RNG.uniform(-.081,.087),z+h+.207),RNG.uniform(.026,.066),RNG.choice(('Beech','Ply','Natural','Pine')),.046,True)
 # Bandsaw with heavy floor casting, black upper arm and silver table.
 u=18.311
 f.b('Shoe',u,.566,z+.036,.827,.789,.068,'Mat')
 f.b('Case',u,.402,z+.481,.667,.473,.919,'Dark',.029)
 f.b('Lower door',u,.643,z+.506,.593,.031,.809,'Ivory',.014)
 f.b('Blade arm',u+.237,.394,z+1.31,.174,.454,.894,'Dark')
 f.b('Top housing',u,.436,z+1.807,.748,.508,.663,'Dark',.033)
 f.b('Access cover',u,.693,z+1.806,.695,.068,.609,'Greywall',.021)
 f.b('Table',u,.598,z+.977,.703,.717,.048,'Inox',.008)
 f.b('Guide',u-.083,.655,z+1.324,.082,.109,.483,'Safety')
 f.b('Blade',u-.082,.626,z+1.063,.021,.012,.154,'Steel')
 f.disk('Lock',u+.296,.753,z+1.811,.029,.045,'Black')
 for i in range(4):f.disk('PPE badge',u+.141,.739,z+1.651+i*.087,.033,.019,'Arrow')
 f.cover(u-.104,.731,z+1.798,.249,.293,'Slate',6)
 f.b('Stop',u-.366,.562,z+.39,.141,.106,.126,'Safety')
 f.disk('Stop',u-.381,.649,z+.384,.036,.049,'Signal')
def ceramics():
 layer('21 • Ceramics / wet side and samples')
 f=Face(RIGHTW,.0,-pi/2);z=LOW
 u=-13.474
 rack(f,u,1.342,z,.74,2,'Black','Steel')
 for s in (-1,1):
  a=u+s*.333
  f.b('Sink',a,.429,z+.924,.616,.487,.013,'Lead')
  f.b('Inset',a,.431,z+.93,.576,.453,.006,'Dark')
  f.b('Drain',a,.441,z+.936,.074,.073,.006,'Aluminium')
  f.span('Tap',(a,.114,z+.92),(a,.114,z+1.227),.019,'BrightSteel')
  f.span('Spout',(a,.114,z+1.227),(a,.393,z+1.227),.018,'BrightSteel')
  f.span('Return',(a,.393,z+1.227),(a,.394,z+1.159),.018,'BrightSteel')
 for i in range(8):
  for j in range(3):f.b('Splashback',u+(i-3.5)*.168,.024,z+1.009+j* .173,.165,.044,.17,'Honey'if (i+j)%3 else'Ochre')
 for j in range(3):
  f.b('Shelf',u,.221,z+1.526+j*.256,1.369,.373,.049,'Steel')
  for i in range(9):
   a=u-.591+.148*i
   h=z+1.55+j*.256
   cyl('Glaze',*f.p(a,.212,h+.08),.068,.159,'Ivory',9)
   cyl('Glaze label',*f.p(a,.212,h+.084),.069,.089,('Turquoise','Azure','Vinyl')[j],9)
   cyl('Glaze lid',*f.p(a,.212,h+.168),.072,.029,'White',9)
 u=-11.695
 rack(f,u,2.204,z,.56,4,'White','Pine')
 for j in range(4):
  a=z+1.159+j*.294
  f.b('Display',u,.281,a,2.122,.488,.036,'Pine')
  for i in range(12):
   if RNG.random()>.76:continue
   x=u-.966+i*.177
   p=f.p(x,.271,a+.018)
   h=RNG.uniform(.067,.158);r=RNG.uniform(.034,.081)
   material=RNG.choice(('Ivory','Vinyl','Clay','White','White','Sienna'))
   body('Slip casting',*p,[(.0,r*.55),(.029,r*.77),(h,r),(h+.001,r-.011),(h-.046,r*.677)],material,9)
   if i%4==2:ring('Handle',f.p(x-r,.271,a+h*.617),0,.032,.008,material,10,4)
  if not j:continue
  for t in range(5):f.b('End',u+(t-2)*.532,.282,a-.151,.034,.449,.284,'Beech')
 for i in range(3):f.b('Plastic box',u-.777+i*.543,.256,z+2.203,.494,.451,.259,'LowIron',.027)
 # Partly glazed trial mugs and a board of tools on the adjacent bench.
 f=Face(11.817,12.311,-pi/2)
 f.b('Table',.0,.0,z+.887,2.16,.671,.073,'Ply',.006)
 for s in (-1,1):
  for t in (-1,1):f.b('Post',.944*s,.267*t,z+.44,.083,.073,.84,'Pine')
  f.b('Leg crossbar',s*.952,.0,z+.16,.079,.536,.078,'Pine')
 f.b('Drying',0,.0,z+.231,1.947,.574,.044,'Beech')
 for j in range(7):
  a=-.862+.274*j
  body('Pot',*f.p(a,.094,z+.924),[(0.,.062),(.011,.068),(.111,.091),(.121,.092),(.122,.077),(.049,.054)],'Clay' if j%2 else 'Ivory',9)
  body('Bowl',*f.p(a,.089,z+.255),[(0.,.049),(.086,.124),(.095,.126),(.094,.112),(.042,.073)],'Ivory',10)
def build():
 machinery();ceramics()
 layer('22 • Project benches / lamps and work surfaces')
 for f in (Face(6.748,16.111,-pi/2),Face(10.736,16.31,pi/2)):
  bench(f,3.209,1.246)
 stool(5.617,16.862,LOW);stool(11.751,15.684,LOW)
 stool(7.954,16.744,LOW);stool(9.667,15.557,LOW)

