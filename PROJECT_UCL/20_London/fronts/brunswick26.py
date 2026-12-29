"""26 Gordon Square. The surviving stock-brick end of the earlier run.
Dimensions from square26_survey.py. Individual brick faces and real reveals.
The reverse and flues are inferred from the surface model. The two paths behind
the row are kept at different levels. See Gordon.md for interpretation limits.
"""
from form import *
import json, titling
from random import Random
import quoin_iron as ci
import quoin_door as jd
ref=json.loads((F/'26 reference.json').read_text())
L=ref['levels'];X=ref['centres']
l,y=ref['outline'][-1]
r=ref['outline'][-3][0]-.029
d=-y
B=L['balcony']
step=.063+.151*5
depth=13.879
seed=Random(261750)
group='176   /   Gordon Square   /   26   /   '
colors.update(saffron='a08b63',butterstock='9d8968',straw='ad946e',ochrestock='998463',lemonstock='b39b72',
 stock2='90795c',stock3='968463',gault='b4a686',gauged='887050',hotlime='ae9b80',chalk26='dbd6c9',
 wet26='81735e',lead26='656667',paving26='a09688',burnt26='80583b',plaster26='c4bcae')
stock=['saffron','butterstock','butterstock','straw','ochrestock','lemonstock','stock2','stock3','butterstock','saffron']
def build(q,back):
 seed.seed(261750)
 assert abs(q.span-l)<.0001
 g.group(group+'01   /   Stock and gauged arches')
 windows=[];upper=[];lower=[]
 for j,x in enumerate(X):
  for k,w,a,b in [(-1,1.042,-1.936,.061),(0,1.177,L['ground'],L['head']),(1,1.146,L['first'],L['firstHead']),
     (2,1.122,L['second'],L['secondHead']),(3,1.086,L['attic'],L['atticHead'])]:
   if j==2 and k<=0:continue
   windows.append((x,d,a,b,w,k,2610+10*j+k,False,True))
   (lower if k<1 else upper).append((x,w,a,b))
 lower.append((X[2],1.402,step,L['head']))
 q.wallbands(l,r,-2.596,B-.11,d,.458,lower,'chalk26','Rendered basement')
 q.wallbands(l,r,B-.121,15.679,d-.005,.432,upper,'hotlime','Stock backing')
 courses(upper)
 for x,w,a,b in upper:
  if a!=L['attic']:
   archhead(x,w,b)
  if a!=L['first']:box(x,d-.027,a-.064,w+.184,.343,.123,'chalk26','Portland sill',.004)
 for x,w,a,b in lower:
  if a!=step:box(x,d-.006,a-.041,w+.126,.268,.082,'plaster26','Sill')
 mouldings()
 g.group(group+'02   /   Six over six and French windows')
 for item in windows:q.fenestrate(*item)
 g.group(group+'03   /   Street plate and entrance')
 door()
 D=d+.029;x=73.732
 box(x,D,6.231,.974,.031,.555,'plaster26','Porcelain enamel',.009)
 box(x,D+.017,6.231,.947,.004,.521,'cream','Porcelain enamel')
 for i,k in enumerate(('GORDON','SQUARE')):
  titling.cast(x,D+.022,6.254-i*.188,k,.147,.145,.0036,'iron',False)
 for sx in (-.438,.438):
  for sz in (-.226,.226):dot(x+sx,D+.022,6.231+sz,.012,'graphite','Stud',7,4)
 g.group(group+'04   /   Wrought iron and area')
 balcony()
 area()
 g.group(group+'05   /   Slate slopes and paired stacks')
 roof(q)
 g.group(group+'06   /   Courtyard return')
 yard(q,back)
def courses(holes):
 # Flemish bond, including clipped closures. Gauged headers fill arched gaps.
 # Narrow beds remain in the mortar surface 12–18 mm behind the arrises.
 z0=B-.06;pitch=.0742
 for j in range(146):
  a=z0+j*pitch;b=a+pitch
  if b>15.692 or 12.522<a<13.324:continue
  cuts=[]
  for x,w,u,v in holes:
   if b<=u or a>=v+(.236 if u!=L['attic']else .0):continue
   w*=.5
   if a>=v:w+=.057
   cuts.append((x-w,x+w))
  v=l-.327+.1635*(j%2)
  for i in range(52):
   t=v+(.109 if i%2 else .218)
   left=max(v,l);right=min(t,r)
   for lo,hi in merge(cuts,left,right):
    if hi-lo<.02:continue
    mid=(lo+hi)/2
    k=seed.random()
    stain=.453*math.exp(-((mid-72.946)/.22)**2)+.363*math.exp(-((mid-78.55)/.19)**2)
    if a>14.98 or 12.22<a<12.58 or any(aa-.234<b<aa and abs(x-mid)<.68 for x,w,aa,_ in holes):stain+=.276
    m=seed.choice(('wet26','gauged','stock2'))if k<stain else seed.choice(stock)
    if 8.48<a<8.916 and seed.random()<.47:m='gault'
    if seed.random()<.013:m='burnt26'
    wall(lo+.0035,hi-.0035,d-.021,d+seed.uniform(.0002,.0038),a+.0035,b-.0034,m,'London stocks')
   v=t
   if v>=r:break
def archhead(x,w,b):
 n=15
 for i in range(n):
  a=i/n-.5;t=(i+1)/n-.5
  extrude([(x+a*w+.0035,b),(x+t*w-.0035,b),(x+t*(w+.125)-.0035,b+.242),(x+a*(w+.125)+.0035,b+.242)],d-.109,d+.012,seed.choice(['saffron','gauged','ochrestock','stock3']),'Gauged head')
def mouldings():
 run(l,r,12.461,[(.345,d+.034,'cream'),(.051,d+.092,'chalk26'),(.046,d+.136,'plaster26'),(.188,d+.098,'plaster26'),(.057,d+.22,'cream'),(.049,d+.268,'chalk26'),(.036,d+.226,'plaster26'),(.099,d+.129,'cream'),(.077,d+.21,'chalk26'),(.04,d+.25,'plaster26')],'Dentilled string',d-.095)
 for j in range(54):
  x=l+(r-l)*(j+.5)/54;box(x,d+.157,12.997,.075,.102,.165,'chalk26','Dentil')
 run(l,r,15.498,[(.077,d+.054,'plaster26'),(.048,d+.135,'cream'),(.072,d+.164,'plaster26'),(.117,d+.189,'chalk26'),(.067,d+.155,'plaster26'),(.036,d+.231,'chalk26'),(.03,d+.234,'lead26')],'Stepped coping',d-.428)
 for x,z,a,w in [(73.145,13.292,12.789,.06),(74.102,13.32,12.57,.11),(74.337,13.37,12.85,.048),(76.04,13.45,12.829,.071),(77.061,15.939,15.6,.085),(72.581,15.939,15.53,.059)]:
  for j in range(3):
   u=x+j*w*.334
   t=seed.uniform(a,z)
   if z>15:wall(u,u+w*.26,d+.189,d+.192,max(t,15.699),15.813,'drizzle','Mineral stain')
   else:wall(u,u+w*.26,d+.098,d+.1,max(t,12.91),13.085,'drizzle','Mineral stain')
 for j in range(6):pier(l+.058+(r-l-.116)*j/5,d-.235,15.916,16.502,.016,'iron',n='Roof guard',N=7)
 for z in (16.178,16.501):line((l+.054,d-.235,z),(r-.054,d-.235,z),.016,'iron','Roof rail',8)
def door():
 x=X[2];u=d-.375;h=L['head']
 box(x,u-.092,(step+h)/2,1.409,.113,h-step,'hall','Portal')
 aperture(x,step,h,1.375,u,.064,'porc','Lining',.141)
 fr=step+2.356
 for j in (-1,1):box(x+j*.531,u+.034,.5*(step+fr),.176,.169,fr-step,'chalk26','Panelled reveals')
 box(x,u+.03,(fr+step)/2,.91,.097,fr-step,'bootblack','Front door')
 for j in (-1,1):
  for z,t in ((.481,.574),(1.274,.739),(1.984,.431)):jd.panel(x+.211*j,u+.087,step+z,.326,t)
 g.instance('GS • pull',loc(x+.318,u+.102,step+1.027),scale=.874)
 g.instance('GS • square catch',loc(x+.354,u+.089,step+1.233))
 for z,w,t,hh,m in ((fr,1.256,.106,.116,'cream'),(fr+.069,1.287,.183,.047,'chalk26'),(fr+.113,1.232,.108,.069,'cream')):
  box(x,u+.06,z,w,t,hh,m,'Transom')
 box(x,u-.144,(h+fr)/2,1.233,.021,h-fr,'glOchre','Fanlight')
 for i in range(16):box(x+(i-7.5)*.075,u-.057,(h+fr)/2,.072,.019,h-fr-.063,'canvas'if i%2 else'linen','Transom curtain')
 titling.cast(x,u+.088,step+1.825,'26',.124,.122,.007,'bronze',False)
 wall(x-.729,x+.729,u-.077,d+.097,step-.084,step+.011,'path','Threshold',.006)
def balcony():
 # Street photograph shows simple square pales between wider leaves.
 for t,h,z,m in [(.911,.138,-.091,'chalk26'),(.984,.045,-.034,'cream'),(.918,.039,-.005,'lead26')]:
  box(.5*(l+r),d+.5*t-.056,B+z,r-l,1.*t+.112,h,m,'Running balcony')
 for x in [l+.107,r-.11,73.501,73.999,76.077,76.582]:
  g.instance('GS • console',loc(x,d,B-.125),scale=(1.09,.96,.754))
 with g.prototype('GS • 26 • wrought screen'):
  for side in (1,-1):
   x=side*.108
   box(x,0,.474,.023,.031,.936,'iron','Frame')
   for s in (-1,1):
    ci.flourish(.044*side,.004,.46+.309*s,.061,side,angle=(pi if s==1 else 0.),bar=.0093)
   for i in range(4):
    ci.frond(0.,.001,.153+i*.148,.106*side,.136,.024,'iron','Acorn leaf',.021*side)
    ci.frond(0.,-.002,.344+i*.135,.076*side,-.067,.019,'iron','Lobe',.022*side)
  box(0.,0.,.473,.017,.044,.89,'iron','Spine')
  dot(0,.012,.466,.032,'iron','Cuff',10,5)
 with g.prototype('GS • 26 • twisted pale'):
  ci.lathe(0,0,.017,[(0,.031),(.04,.022),(.061,.026),(.080,.013),(.202,.013),(.217,.023),(.226,.017),(.417,.014),(.448,.022),(.476,.012),(.662,.012),(.690,.024),(.739,.014),(.879,.014),(.91,.025)],'iron','Square shank',4,.26)
 for z,w,h in ((.048,.046,.043),(.969,.071,.033),(.944,.046,.021)):box((l+r)/2,d+.89,B+z,r-l,w,h,'iron','Rail')
 for s in (l+.057,r-.057):
  for z in (.052,.958):box(s,d+.445,B+z,.048,.89,.037,'iron','Return')
  for j in range(6):g.instance('GS • 26 • twisted pale',loc(s,d+.147*j,B+.037))
 centres=[l+.158,72.405,73.766,75.033,76.342,77.61,r-.158]
 for x in centres:g.instance('GS • 26 • wrought screen',loc(x,d+.891,B+.026))
 for a,b in zip(centres,centres[1:]):
  n=round((b-a-.22)/.132)
  for j in range(1,n):g.instance('GS • 26 • twisted pale',loc(a+.11+(b-a-.22)*j/n,d+.89,B+.031))
def area():
 # AccessAble survey records 5 risers of medium height, a single .9m leaf
 # and a lip under 20 mm. The neighbouring well has its own higher curb.
 f=2.294;g0=X[2]-.841;g1=X[2]+.878
 wall(l,g0,d-.09,f-.06,-2.628,ref['front_area'],'slate','Area floor')
 wall(l,g0,f-.121,f+.096,-2.61,.08,'plaster26','Retaining wall')
 wall(l,g0,f-.135,f+.104,.043,.11,'kerb','Coping',.007)
 for k in (l+.049,g0-.046):wall(k-.051,k+.051,d-.071,f-.104,-2.62,.104,'chalk26','Cheek')
 ci.gate(l+.064,g0-.055,f,.11,True)
 for i in range(18):
  u=d+(i+.5)*(f-d)/18
  g.instance('GS • grille spear',loc(l+.049,u,.096),scale=.987)
 box(l+.049,(d+f)*.5,1.238,.037,f-d,.044,'iron','Boundary rail')
 for i in range(6):box(l+.424+i*.039,d+.613,-2.451,.013,.443,.028,'iron','Sump')
 x=l+.093
 pier(x,d+.084,-2.524,3.941,.061,'iron',n='Pipe',N=9)
 for z in (-1.71,.094,1.473,3.524):box(x,d+.038,z,.211,.118,.048,'iron','Saddle')
 for i in range(5):
  u=f-.302*i;h=.063+.151*(i+1)
  wall(g0,g1,u-.313,u,-2.537 if i<2 else -.213,h-.043,'terrace','Five risers')
  wall(g0-.012,g1+.012,u-.308,u+.026,h-.043,h,'pave3','Pressed nosing',.006)
 landing=f-1.51
 wall(g0,g1,d-.162,landing+.009,-2.453,step-.056,'cement','Approach')
 wall(g0,g1,d-.173,landing+.009,step-.056,step,'path','Landing',.002)
 # Low guard only on well side. No continuous pair on the stair.
 for i in range(18):
  u=d+(f-d)*(i+.47)/18;h=step-max(0,(u-landing)*.5)
  pier(g0,u,h-.081,h+1.04,.013,'iron',n='Guard',N=6)
  ci.lathe(g0,u,h+1.03,[(0,.018),(.021,.024),(.177,.003)],N=6)
 for a,b,z,Z in [(d,landing,step,step),(landing,f,step,.063)]:line((g0,a,z+.962),(g0,b,Z+.962),.017,'iron','Guard rail')
 wall(g1,r,d-.119,f+.084,-2.567,.063,'paving26','Shoulder')
 wall(l,r,f+.063,5.969,-.227,.018,'wet','Street bed')
 for i in range(7):
  a=f+.087+.5*i
  if a>5.803:break
  left=l
  while left<r-.001:
   right=left+seed.uniform(.761,1.08)
   if right>r-.26:right=r
   wall(left+.003,right-.003,a,min(5.802,a+.495),-.23,.063,seed.choice(['pave2','paving26','pave3','path']),'Street flags',.003)
   left=right
 for i in range(6):wall(l+.003+(r-l)*i/6,l-.003+(r-l)*(i+1)/6,5.802,6.114,-.053,.072,'kerb','Kerb',.005)
def roof(q):
 # Plane returns by 26cm on the party line to the student building.
 pts=[(l,.671),(r,.671),(78.521,depth),(l,depth)]
 g.prism('Solid between window pockets',[(l,2.021),(78.696,2.021),(78.553,12.132),(l,12.132)],-2.616,15.151,'oldstock')
 for x0,x1 in [(l,l+.175),(r,78.521)]:
  if x0==l:wall(l,x1,-depth,d,-2.549,15.251,'oldstock','Party wall')
  else:g.prism('Skewed party line',[(x0-.238,y),(x0,y),(x1,depth),(x1-.238,depth)],-2.54,15.237,'oldstock')
 g.prism('Wall plate',pts,14.994,15.391,'slate2')
 H=ref['roof_relative_1_13m'][6]
 q.triangle(l,78.511,y,depth,7.129,15.301,H-.074,'oldstock')
 for a,b,z,Z,n in [(.811,7.129,15.286,H,27),(7.129,13.771,H,14.917,28)]:
  for j in range(n):
   ya=a+(b-a)*j/n;yb=a+(b-a)*(j+1)/n
   za=z+(Z-z)*j/n;zb=z+(Z-z)*(j+1)/n
   q.roofplane(l,78.521,ya-.008,yb+.009,za,zb,.093,seed.choice(['slate2','slate2','slate1','slate4']),'Lead and slate')
 line((l,-7.129,H+.032),(78.519,-7.129,H+.032),.11,'slate1','Clay roll',11)
 for x,Y,h,t in [(78.164,4.478,19.667,2.022),(78.133,9.816,19.71,2.162),(l+.368,9.415,18.754,1.171)]:
  box(x,-Y,(h+15.24)/2,.562,t,h-15.24,'stock2','Stock chimney')
  for i in range(12):box(x,-Y+t/2,h-.22-i*.075,.523,.011,.068,seed.choice(stock),'Stack bonds')
  for z,w,m in ((h-.166,.592,'earth'),(h-.054,.607,'gauged'),(h+.069,.662,'cement')):
   box(x,-Y,z,w,t+.109,.11,m,'Weathering')
  for i in range(4):box(x,-Y+t*(i-1.5)/4,h+.131,.357,.232,.02,'soot','Flue')
def yard(q,back):
 # Low back extension (surface at ~4m over the pavement), with a taller step
 # toward the main volume. A historically plausible rear wing, no interior.
 low=back.LOW
 F=ref['rear_return']
 end=19.151;a=74.211;b=78.507
 wall(l,78.53,-depth,-depth+.427,low-.225,15.417,'oldstock','West elevation')
 for j,x in enumerate([72.441,75.018,77.407]):
  for i,z in enumerate([-1.549,1.375,5.069,9.351,12.782]):
   if z<4.011 and j>0:continue
   g.instance('GS • return sash '+str((i+j)%3),(x,depth+.007,z),pi,(.944,1,.884 if i>=3 else 1.0))
 wall(a,b,-end,-depth+.032,low-.212,F-.121,'wing','Rear wing')
 wall(a-.047,b+.042,-end-.041,-depth+.02,F-.19,F,'lead26','Lead coping')
 wall(a+.099,b-.071,-15.132,-depth,F,10.117,'eff','Stair bay')
 wall(a+.06,b-.052,-15.182,-depth,10.117,10.241,'lead','Crown')
 for x in (75.611,77.374):
  for i,z in enumerate([1.202,5.086,7.78]):
   g.instance('GS • return sash '+str(i),(x,end if i==0 else 15.13,z),pi,(.892,1.,.951))
 g.instance('GS • valley pipe',(73.861,depth,low),pi,scale=(.959,.959,.934))
 for x in (a+.112,b-.116):
  pier(x,-end-.069,low,F,.052,'iron',n='Downpipe',N=8)
  for j in range(5):box(x,-end-.044,low+.221+1.292*j,.182,.104,.048,'iron','Strap')
 for i in range(9):
  z=low+.94+i*.294
  box(a-.023,-16.827,z,.046,2.742,.021,'hotlime','Bed joint')
 for i in range(3):
  box(a-.032,-(15.822+i*1.062),1.783,.081,.792,1.349,'gl1','Side light')
  for dz in (-.671,0,.671):box(a-.081,-(15.822+i*1.062),1.783+dz,.063,.842,.044,'cream','Transom')
  for dy in (-.391,.391):box(a-.077,-(15.822+i*1.062)+dy,1.783,.067,.043,1.402,'cream','Casement')
 wall(l,b,-20.972,-12.529,low-.353,low-.042,'slate','Underpinning')
 for i in range(11):
  y=13.483+i*.683
  for j in range(8):
   x=l+(b-l)*j/8;w=(b-l)/8
   wall(x+.004,x+w,-y-.674,-y,low-.068,low,seed.choice(['paving26','darkpave','kerb','greenSlab','path']),'Lower court • flags')
 for a0,b0 in ((l,72.014),(73.333,b)):
  wall(a0,b0,-21.039,-20.812,low-.026,.023,'oldstock','Retaining wall')
  wall(a0,b0,-21.072,-20.788,.02,.084,'kerb','Coping')
  back.steel(a0,20.969,b0-a0)
 for j in range(13):
  z=low+(j+1)*(.03-low)/13;Y=20.931-(12-j)*.258
  wall(72.014,73.333,-Y-.056,-Y+.205,low-.048,z,'kerb','Courtyard stair')
  wall(72.013,73.334,-Y-.063,-Y+.222,z-.036,z+.012,'path','Nosing')
 for x in (72.017,73.331):
  line((x,-17.638,low+1.13),(x,-20.94,1.073),.032,'iron','Stair rail')
  for j in range(13):
   z=low+(j+1)*(.03-low)/13;Y=20.931-(12-j)*.258
   pier(x,-Y,z-.103,z+1.064,.02,'iron',n='Upright',N=6)
 wall(b-.168,b,-20.961,-13.83,low-.157,.018,'oldstock','Student Centre party return')
 back.acs(76.095,end,low+.157,26,.918)
 q.roofplane(75.545,76.664,end+.116,20.773,low+.189,low+.018,.065,'terrace','Approach slope')
 box(76.11,-end-.125,low+.157,1.134,.227,.082,'kerb','Door cill')
 for x in (75.52,76.689):
  line((x,-end-.114,low+.22),(x,-20.776,low+.051),.029,'lead26','Ramp upstand')
 for j in range(5):
  box(74.971,-(19.624+j*.175),low+.011,.549,.099,.033,'iron','Gully')
