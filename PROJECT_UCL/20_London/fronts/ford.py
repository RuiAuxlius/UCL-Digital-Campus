"""Malet Place / Block U and the two houses on Torrington Place.
Origin is the northern end of Ford's Warehouse. The public frontage,
stepped roof and entrance trimmings supersede three older proxy volumes.
See Malet.md and Malet reference.json. No surveyed room plans implied.
"""
from form import *
import titling
from random import Random
name='Malet Place'
base='Ford • U'
foot=[(189.457,-2.455),(219.182,-2.729)]
W=math.dist(*foot);ang=atan2(foot[1][1]-foot[0][1],foot[1][0]-foot[0][0])
REPLACE=['Malet Place • houses '+str(i)for i in (1,2,3)]
r=Random(144214)
T=36.738;Y=11.352;Z=47.798
colors.update(yell='a68a5a',straw='b79b6c',pale='b1986b',lond='9a8058',khaki='928058',
 smoke='806544',kiln='ae7551',patch='917d63',tuck='b5a686',deep='5b4b39',newstock='b9a072',
 cream='ede4cb',win='d1c8b4',stucco='d4c9af',cill='bdb095',plum='503733',umber='513e34',
 inkblue='343238',ashblue='39373d',wine='6e4641',forest='335847',ivy='495431',ivy2='6f7e47',
 moss='9b9d6d',londonred='96533d',copper='7b826d',matte='343d41')
A=['yell','lond','pale','straw','yell','khaki','yell','smoke','pale','yell','lond','pale','patch']
B=['pale','straw','newstock','yell','straw','newstock','lond','yell','pale']
C=['khaki','lond','yell','patch','smoke','khaki','patch','straw','lond','khaki','yell','smoke']
DADO=['plum','umber','inkblue','ashblue','umber','plum','wine']
def brickwork(x,X,z,Z,d=0.,palette=A,cuts=(),name='London stocks',course=.0762,w=.221,th=.097,start=.021,headers=False):
 if X-x<.03 or Z-z<.009:return
 h=round((Z-z)/course)
 for i in range(max(1,h)):
    a=z+(Z-z)*i/h;b=z+(Z-z)*(i+1)/h
    stop=[(max(x,u),min(X,v))for u,v,s,t in cuts if s<(a+b)/2<t and v>x and u<X]
    for l,m in merge(stop,x,X):
     if m-l<.024:continue
     step=w*(.5 if headers and i%5==3 else 1.)
     x0=start+(i%2)*.5*w
     k=math.ceil((l+.037-x0)/step)
     left=l
     while left<m-.012:
        right=x0+step*k
        if right>m-.045 or right<=left+.028:right=m
        p=r.choice(palette)
        head=r.uniform(.011,.019)
        wall(left+.0041,right-.0041,d-th,d+head,a+.0041,b-.0041,p,name)
        left=right;k+=1
def solid(x,X,z,Z,d,pal=A,holes=(),bond=False,inside=.31,n='Brickwork'):
 # Lay the backing in separate bands around uncut openings, then add
 # individual slightly proud faces with a recessed mortar joint.
 rows=sorted(set([z,Z]+[q for u,v,a,b in holes for q in (a,b)if z<q<Z]))
 for a,b in zip(rows,rows[1:]):
    for u,v in merge([(l,m)for l,m,h,H in holes if h<(a+b)/2<H],x,X):
        wall(u,v,d-inside,d,a,b,'tuck',n+' • bedding')
 brickwork(x,X,z,Z,d,pal,holes,n,headers=bond)
def flat_arch(x,w,z,y=.0,h=.242,flare=.101,pal=('kiln','yell','patch','straw')):
 n=max(7,int(w/.101)//2*2+1)
 for i in range(n):
  a=(i+.028)/n-.5;b=(i+.972)/n-.5
  extrude([(x+a*w,z),(x+b*w,z),(x+b*(w+2*flare),z+h),(x+a*(w+2*flare),z+h)],y-.107,y+.032,r.choice(pal),'Gauged arch')
def glazing(x,a,b,w,d,k,j,t=.042,m='win',glass='gl1',label='Steel casement',border=.071):
 # Flat pane reveals, single or paired, with a projected meeting stile
 # and half-rails at a different depth to the perimeter frame.
 h=b-a;z=(a+b)/2;u=x-w*.5;inner=w-2*border
 box(x,d-.112,z,w,.04,h,'deep','Back of reveal')
 box(x,d-.045,z,w-.016,.014,h-.016,glass,label+' • glass')
 aperture(x,a,b,w,d,border,m,label+' • frame',.11)
 for q in range(1,k):
  bar=u+border+q*inner/k
  box(bar,d-.016,z,t,.046,h-2*border,m,'Muntin')
  if q==k/2:box(bar,d+.008,z,t*.94,.051,h-2*border,m,'Meeting stile')
 for q in range(1,j):
  box(x,d-.007,a+border+q*(h-2*border)/j,inner,.055,t,m,'Transom')
 if w>.75:
  z=a+border+(h-2*border)*.428
  box(x,d+.047,z,.029,.024,.117,'bronze','Turn catch')
  line((x,d+.072,z),(x+.073,d+.073,z-.016),.009,'gilt','Latch',7)
def tag(x,d,z,w,h,head,label=None):
 box(x,d,z,w,.038,h,'forest','Enamelled directory',.007)
 for t in (-1,1):
  for u in (-1,1):line((x+t*(w/2-.039),d+.018,z+u*(h/2-.042)),(x+t*(w/2-.039),d+.023,z+u*(h/2-.042)),.009,'bronze','Fixing',7)
 titling.cast(x,d+.021,z+.009,head,min(w/(len(head)*.745),.105),.025,.003,'cream',False)
 if label:titling.cast(x,d+.021,z-h*.215,label,min(w/(len(label)*.91),.071),.045,.003,'win',False)
def boxlamp(x,d,z):
 box(x,d,z,.141,.112,.166,'graphite','Bracket')
 line((x,d,z),(x,d+.357,z+.149),.029,'iron')
 pier(x,d+.345,z+.091,z+.159,.093,'graphite')
 pier(x,d+.345,z+.155,z+.321,.081,'lamp',N=10)
 pier(x,d+.345,z+.321,z+.363,.105,'lead',.083,N=12)
 for i in range(4):pier(x+.082*cos(i*pi/2),d+.345+.082*sin(i*pi/2),z+.15,z+.322,.007,'iron',N=6)
def lattice(w,top,a,d):
 # Two opposing leaves of perforated lozenge brick just below the
 # middle sill. A dark well, an independent bed and a real open lattice.
 h=top-a
 box(0,d-.084,(a+top)/2,w,.025,h,'deep','Vent void')
 for z in [a,top]:box(0,d,z,w,.112,.039,'cill','String')
 for j in (-1,1):
  for i in range(-17,18):
   p=i*.197
   l=max(-w/2+.025,p-h/2);q=min(w/2-.025,p+h/2)
   if q<=l+.009:continue
   z=(a+top)/2+j*((l+q)/2-p);x=(l+q)/2
   g.box('Diamond screen',loc(x,d+.012*j,z),((q-l)*sqrt(2),.031,.028),r.choice(B),rot=(0,-j*pi/4,0))
def steelwork():
 # Each bay is an individually editable assembly, including its openings.
 for u in range(3):
  with g.prototype('Block U • windows '+str(u+1)):
   for j,(z,h)in enumerate(((1.378,2.306),(5.068,2.374),(8.978,2.227))):
    w=2.876 if not j else 1.59
    if j==0:
     for s in (-1,1):
        glazing(s*.715,z,z+h*.663,1.424,-.029,4,3,.02,'win',('gl1','gl0','gl2')[u],'Warehouse light',.053)
        glazing(s*.715,z+h*.663,z+h,1.424,-.023,4,2,.019,'win',('gl1','gl2','gl0')[u],'Pivot light',.042)
     box(0,.022,z+h/2,.061,.114,h,'win','Joining bar')
     for s in (-1,1):
      for q in (-1,1):
       box(s*.717+q*.462,.026,z+h*.663,.151,.021,.031,'lead','Hinge')
     for i in range(7):
      m=['yell','straw','pale','lond'][i%4]
      box(-1.263+i*.421,.042,.291,.403,.166,.031,m,'Basement sill')
    else:
     a=1.277 if j==1 else 1.185
     for b,c,k in ((z,z+a,3),(z+a,z+h,2)):
        glazing(0,b,c,w,-.031,4,k,.022,'win' if j==1 else 'cream',('gl3','gl4','gl2')[u],'Four over four',.054)
     box(0,.022,z+a,w+.026,.145,.067,'cream','Projecting rail')
    for s in (-1,1):
     wall(s*w/2-.029,s*w/2+.029,-.155,.084,z,z+h,'cill','Quoin')
    wall(-1.68,1.68,-.118,.308,z-.127,z,'cill','Weathered Portland sill',.004)
    wall(-1.63,1.63,.189,.277,z-.164,z-.122,'deep','Drip')
    wall(-1.63,1.63,-.126,.189,z+h,z+h+.18,'stucco','Concrete lintel',.006)
    wall(-1.656,1.656,.141,.259,z+h+.149,z+h+.201,'cream','Band')
   lattice(3.12,4.871,4.131,.075)
def steel_bay(i,x,width):
 g.group('01  Block U / 02  Recessed bays / %02d   Warehouse'%(i+1))
 l=x-width/2;rgt=x+width/2
 # Cut the three multi-pane windows through a bonded wall.
 holes=[(x-1.439,x+1.439,1.372,3.699),(x-.795,x+.795,5.051,7.445),(x-.795,x+.795,8.977,11.219)]
 holes+= [(x-1.602,x+1.602,4.106,4.892)]
 solid(l,rgt,.714,8.137,-.009,A,holes,False,n='Old stock')
 top=[p for p in holes if p[3]>8.137]
 solid(l,rgt,8.129,12.09,-.009,B,top,n='New brick, 2006')
 solid(l,rgt,.018,.729,.019,DADO,(),False,inside=.294,n='Engineering brick')
 run(l,rgt,.659,[(.067,.165,'cill'),(.061,.138,'limestone2'),(.054,.143,'win')],'Bed mould')
 for xx in (x-1.425,x,x+1.425):
    box(xx,.061,.987,.135,.215,.396,'cill','Decorative key')
 for z,h,depth in ((3.921,.12,.221),(7.912,.213,.367),(11.69,.219,.285)):
    wall(l,rgt,-.163,depth,z,z+h,'tuck','String course')
    brickwork(l,rgt,z,z+h,depth,A if z<10 else B,name='Fascia',course=.069,headers=True)
    wall(l,rgt,.108,depth+.026,z+h,z+h+.033,'cill','Nosing')
 for xx in (l+.372,rgt-.372):
    for a,b in ((.73,4.01),(4.01,8.1),(8.133,11.895)):
      box(xx,.013,(a+b)/2,.188,.332,b-a,'tuck','Internal return')
      for t in (-1,1):
        wall(xx-.043+t*.091,xx+.043+t*.091,-.022,.217,a,b,'straw','Brick recess')
 g.instance('Block U • windows '+str(i%3+1),(x,0,0))
def pilaster(x,t=.599,from_z=.075,to_z=12.103,d=.318):
 g.group('01  Block U / 03  Projecting brickwork')
 solid(x-t/2,x+t/2,from_z,to_z,d,A,(),True,.469,n='Buttresses')
 for a,h,dd,m in ((.015,.128,.013,'lead'),(.661,.105,.034,'limestone2'),(7.841,.073,.011,'drip'),
                    (8.031,.056,.017,'cill'),(11.986,.11,.039,'limestone2')):
    wall(x-t/2-.024,x+t/2+.024,d-.212,d+dd,a,a+h,m,'Pilaster trim')
def door():
 g.group('01  Block U / 04  Former factory door')
 x=1.777
 solid(.044,3.511,.016,12.163,.219,A,
   [(x-1.004,x+1.004,.698,3.795),(x-.729,x+.729,5.157,7.399),(x-.729,x+.729,9.178,11.301)],True,.532,'Stair tower')
 for a,b in ((5.157,7.399),(9.178,11.301)):
   glazing(x,a,b,1.456,.202,4,5,.024,'win','gl2','Stair light')
   for z in (a-.134,b):
    wall(.421,3.148,.057,.497,z,z+.134,'limestone2','Stair sill')
 for s in (-1,1):
   x0=x+.498*s
   glazing(x0,.717,3.177,.987,.196,1,1,.05,'graphite','gl2','Door light',.091)
   box(x0,.222,1.007,.803,.079,.491,'graphite','Kick rail')
   box(x0,.241,2.239,.842,.036,.091,'graphite','Rail')
   pier(x+.164*s,.332,1.508,2.031,.021,'gilt',N=10)
   for z in (1.562,1.979):line((x+.164*s,.252,z),(x+.164*s,.332,z),.022,'bronze')
 glazing(x,3.177,3.787,2.01,.193,3,1,.029,'graphite','gl2','Transom',.067)
 wall(.457,3.121,.16,.872,3.829,3.983,'lead','Hood')
 for n in range(6):wall(.484,3.093,.19,1.112+n*.219,.017,.722-.117*n,'cill','Granite',.005)
 for s in (-1,1):
    p=x+1.252*s
    line((p,1.006,1.635),(p,2.197,1.022),.029,'fog','Stair rail',10)
    line((p,.258,1.635),(p,1.021,1.635),.029,'fog','Stair rail',10)
    for j in (0,2,4):
      pier(p,1.061+.219*j,.697-.117*j,1.611-.112*j,.024,'fog',N=10)
 wall(2.987,4.251,.228,1.993,.018,.153,'graphite','Platform casing')
 box(3.597,1.107,.182,1.177,1.691,.052,'fog','Deck')
 for s in (-1,1):
    p=3.592+s*.592
    for d in (.366,1.16,1.894):pier(p,d,.131,1.276,.028,'fog',N=10)
    for h in (.26,.721,1.276):line((p,.366,h),(p,1.894,h),.029,'fog','Safety rail',9)
    box(p,1.136,.77,.025,1.43,.904,'gl5','Translucent panel')
 box(3.61,.413,.84,1.148,.173,1.272,'matte','Gate surround')
 for j in range(8):box(3.213+j*.111,.519,1.073,.042,.041,.537,'fog','Vertical bar')
 box(.392,.567,2.151,.381,.107,.426,'ceramic','Side box')
 boxlamp(.528,.41,3.276)
 tag(3.428,.422,2.494,.618,.729,'1–4','Malet Place')
 for z,h,d in ((4.095,.238,.467),(8.025,.193,.496),(11.728,.26,.474),(12.09,.209,.598)):
    wall(.011,3.56,.044,d,z,z+h,'cill'if z>11 else 'yell','Stair tower')
def wire(x,d,lo,hi,s=1):
 pier(x,d,lo,hi,.052,'lead',N=14)
 for z in [lo+.121,lo+.275,lo+2.88,lo+3.11,lo+5.949,lo+7.466,lo+9.225,hi-.14]:
    pier(x,d,z-.026,z+.026,.069,'graphite',N=12)
    box(x,d-.067,z,.16,.126,.045,'lead','Socket')
 line((x,d,lo),(x+.033*s,d+.079,lo-.115),.049,'lead','Shoe',12)
 box(x,d+.078,lo-.127,.247,.318,.035,'graphite','Gully')
def stock_shell():
 g.group('01  Block U / 01  Warehouse volume')
 for x,X,d in ((.022,21.722,8.619),(21.727,W,11.347)):
    wall(x,X,-d,-.302,-.139,.197,'ashlar','Ground slab')
    for z in (4.311,8.113,11.703):
        wall(x,X,-d,-.28,z-.246,z,'slate','Floor slab')
    wall(x,X,-d,-d+.312,.171,11.781,'khaki','Brick back')
    wall(x,X,-d,-d+.127,11.768,12.061,'pale','Parapet')
    wall(x,X,-d-.023,-d+.176,12.045,12.117,'ash','Coping')
    for j in range(13 if x<10 else 5):
        u=x+.94+j*1.593
        for a in (1.52,5.146,9.154):
            if x>20 and j==4:continue
            box(u,-d-.013,a+.95,1.091,.107,1.916,'gl2','Rear light')
            for y in (-.544,0,.544):box(u+y,-d-.062,a+.95,.052,.062,1.979,'win','Frame')
            for y in (0.,.953,1.934):box(u,-d-.067,a+y,1.155,.073,.064,'win','Frame')
 for xx,d,h in ((.041,8.623,11.871),(21.812,11.358,12.013),(W-.11,11.346,11.897)):
    wall(xx-.03,xx+.086,-d,-.112,.041,h,'khaki','Return')
 for x in (3.535,12.221,20.954,25.129):
    wall(x-.056,x+.076,-8.637,-.209,.211,11.728,'shadow','Structural crosswall')
 # A portion of this end wall is visible above the glazed link.
 for i in range(3):
    z=4.251+i*2.562
    for j in range(3):
        y=2.582+3.3*j
        g.box('Return recess',(W-.017,y,z+1.279),(.094,2.795,2.228),'shadow')
        g.box('Old end panel',(W+.023,y,z+1.279),(.044,2.717,2.138),'lond')
 # The short roof follows the stepped rear outline. No invented rooms.
 for j in range(34):
    u=.324+j*.851;d=8.403 if u<=21.703 else 11.231
    wall(u,u+.831,-d,-.055,11.694,11.768+r.uniform(-.004,.004),'lead','Flat seam')
    wall(u,u+.042,-d,-.055,11.75,11.812,'ashlar','Standing seam')
 wall(.041,W,-.312,.183,11.802,12.091,'tuck','Parapet')
 for i in range(38):
    x=i*(W/38)
    wall(x,x+W/38-.006,-.272,.344,12.078,12.204,'cill'if i%3 else 'ash','Coping',.004)
 for u in (1.133,21.04):
   wall(u-.47,u+.47,-3.221,-2.135,11.703,13.39,'lond','Vent stack')
   solid(u-.467,u+.464,11.725,13.407,-2.127,C,n='Stack brick')
   wall(u-.531,u+.531,-3.282,-2.091,13.373,13.528,'ash','Crown',.012)
   for x in (-.251,.237):pier(u+x,-2.578,13.468,13.788,.12,'clay',.098,'Pot',10)
def tub(x,d,h,rho):
 g.group('01  Block U / 05  Street planting')
 pier(x,d,.054,h,rho*.82,'londonred',rho,'Weathering steel',25)
 pier(x,d,h-.007,h+.012,rho*.954,'deep',N=25)
 for i in range(11):
    a=i*2.403+.12;b=r.uniform(.08,.599);f=r.uniform(.817,1.463)
    c=(x+b*rho*cos(a),d+b*rho*sin(a),h)
    p=(c[0]+rho*.45*cos(a),c[1]+rho*.45*sin(a),h+rho*f*2.401)
    line(c,p,.009,'khaki','Twig',6,.003)
    for j in range(7):
       ang=a+j*.919;t=.31+j*.11
       s=tuple(l+(m-l)*t for l,m in zip(c,p));end=(s[0]+.118*cos(ang),s[1]+.118*sin(ang),s[2]+r.uniform(.014,.12))
       mid=tuple((q+v)*.5 for q,v in zip(s,end));e=.026
       g.mesh('Winter leaves',[loc(*s),loc(mid[0]+e*sin(ang),mid[1]-e*cos(ang),mid[2]-.021),loc(*end),loc(mid[0]-e*sin(ang),mid[1]+e*cos(ang),mid[2]-.021)],[(0,1,2),(0,2,3)],r.choice(['ivy2','ivy','ivy','moss']))
def mid():
 g.group('02  Infill / 01  Low link')
 width=T-W
 wall(W,T,-Y+.019,-.194,-.209,.203,'ashlar','Infill slab')
 wall(W+.054,T-.015,-10.717,-2.118,.18,3.861,'slate','Recessed core')
 wall(W+.055,T-.015,-11.331,-.151,3.654,3.931,'lead','Terrace')
 wall(W+.085,T-.023,-7.23,-.34,3.921,5.644,'khaki','Low raised return')
 for j in range(5):
    u=W+(j+.5)*width/5
    for z,h,col in ((.949,1.566,'slate'),(2.608,1.432,'gl1'),(3.556,.37,'matte')):
        box(u,-11.317,z,width/5-.05,.072,h,col,'Garden link')
    box(u-width/10,-11.327,1.883,.061,.052,3.604,'iron','External post')
    glazing(u,.287,3.538,width/5-.064,-.098,2,2,.029,'graphite','gl3'if j%3 else 'gl1','Link screen')
    glazing(u,4.033,5.407,width/5-.151,-.252,1,1,.043,'graphite','gl2','High-level glazing')
    box(u-width/10,-.078,2.,.138,.282,3.688,'graphite','Support')
 for z in (.213,3.444,3.667):wall(W,T,-.329,.124,z,z+.108,'graphite','Lintel')
 wall(W,T,-7.358,-.036,5.566,5.801,'lead','Trim')
 for x in (W+.087,T-.159):
    wall(x-.086,x+.103,-Y+.051,.076,.056,5.596,'khaki','Party wall')
 # An independent, recessed lantern over the link, slight falls on roof.
 for j in range(7):
    x=W+.294+j*.916
    wall(x,x+.911,-6.237,-3.097,5.79,5.868,'gl3','Roof strip')
    for y in (3.093,6.249):wall(x,x+.934,-y-.039,-y+.032,5.784,5.956,'graphite','Header')
    wall(x,x+.047,-6.237,-3.097,5.783,5.915,'graphite','Seam')
def fence(start,end,d,z,high,dense=.123,style=False):
 c=max(3,round((end-start)/dense))
 for i in range(c+1):
   a=start+(end-start)*i/c
   post=i%12==0 or i==c
   r0=.021 if post else .0095
   pier(a,d,z,z+high+.028,r0,'iron',N=7)
   if post:
    pier(a,d,z+high-.043,z+high+.04,.027,'graphite',N=8)
    dot(a,d,z+high+.073,.037,'iron','Finial',8,4)
   elif not style:
    pier(a,d,z+high+.027,z+high+.108,.026,'iron',.002,'Point',5)
   if style and i<c and i%3==1:
    mid=a+(end-start)/c*.47;h=high*.59
    for s in (-1,1):
     for j in (-1,1):
      line((mid+s*.091,d,z+h),(mid,d,z+h+j*.180),.007,'iron','Lozenge',5)
 for h in (.082,high-.133,high):box((start+end)*.5,d,z+h,end-start+.034,.043,.027,'iron','Handrail')
def cornice(x,X):
 run(x,X,3.828,[(.064,.121,'shadow'),(.163,.192,'cill'),(.065,.244,'cream'),(.033,.254,'ash'),(.069,.216,'win')])
 run(x,X,10.621,[(.033,.124,'ash'),(.069,.163,'cill'),(.071,.195,'limestone'),(.207,.234,'stucco'),(.052,.268,'cream'),(.026,.326,'shadow'),(.114,.383,'win'),(.041,.4,'cream'),(.035,.264,'lead')])
 wall(x,X,-.269,.105,13.341,13.455,'cill','Parapet')
 wall(x,X,-.294,.132,13.446,13.496,'lead','Capping')
def fan(u,d,w,z,blank=False):
 a=u-w*.5;b=u+w*.5
 for s in (-1,1):
    wall(u+s*w*.5-.121,u+s*w*.5+.121,d-.187,d+.101,.49,z,'win','Architrave')
    wall(u+s*w*.5-.146,u+s*w*.5+.146,d-.187,d+.141,z-.147,z+.042,'cream','Springing')
 arch(u,d+.101,z,w/2-.124,w/2+.125,.184,'win',count=24)
 arch(u,d+.14,z,w/2+.077,w/2+.135,.071,'cill',count=24)
 arch(u,d+.034,z,.0,w/2-.071,.067,'gl0' if not blank else 'shadow',count=19)
 if blank:return
 arch(u,d+.053,z,.105,.133,.034,'gilt',count=21)
 for i in range(9):
    a=(i+.5)*pi/9
    line((u+.132*cos(a),d+.069,z+.132*sin(a)),(u+(w/2-.096)*cos(a),d+.068,z+(w/2-.096)*sin(a)),.009,'win','Fanlight',6)
 box(u,d,z-.049,w-.041,.172,.103,'cream','Meeting rail')
def joinery(u,w,d,top,colour='forest'):
 a=.566
 box(u,d,(top+a)/2,w,.127,top-a,colour,'Painted door')
 for j in [0,1,2]:
    for s in (-1,1):
     x=u+s*w*.218
     lower=a+.164+(top-a-.21)*j/3;upper=lower+(top-a-.399)/3-.04
     aperture(x,lower,upper,w*.308,d+.086,.031,colour,'Panel edges',.021)
     box(x,d+.067,(lower+upper)*.5,w*.296,.025,upper-lower-.02,'matte','Inset panel')
 box(u,d+.083,1.384,w*.331,.035,.067,'bronze','Letter plate',.006)
 dot(u-w*.364,d+.112,1.61,.042,'bronze','Knob')
def stucco(W0,windows,doors,face):
 cuts=[(x-.577,x+.577,.989,3.003)for x in windows]+[(x-.68,x+.68,.398,3.104)for x in doors]
 for a,b in zip([-.113,.398,.989,3.003,3.104],[.398,.989,3.003,3.104,3.851]):
    for l,m in merge([(u,v)for u,v,c,d in cuts if c<(a+b)/2<d],.002,W0-.002):
     wall(l,m,-.321,.041,a,b,'stucco','Rendered masonry')
 for i,x in enumerate(windows):
    glazing(x,.989,3.003,1.154,-.078,2,4,.033,'cream','gl1'if i%3 else'gl5','Ground casements',.069)
    wall(x-.682,x+.682,-.116,.147,.895,.991,'cill','Stucco sill')
    for u in (-.606,.606):box(x+u,.064,1.993,.079,.072,2.169,'win','Render return')
    # The basement area, part visible at street level.
    glazing(x,-1.593,.461,1.449,.024,3,3,.037,'win','gl2','Area window',.066)
 for x in doors:
    if face=='east':
     fan(x,.071,1.323,2.752,x==doors[1])
     box(x,-.089,2.004,1.427,.119,2.959,'shadow','Return')
     if x==doors[0]:
        joinery(x,1.026,.085,2.687)
        steps(x-.771,x+.771,.031,.582,4,.101,.056,.233)
        tag(x-.998,.093,1.913,.435,.483,'35')
    else:
     joinery(x,1.019,.046,3.014,'matte')
     for s in (-1,1):
       box(x+s*.638,.059,1.794,.205,.228,2.747,'cream','Square architrave',.006)
       box(x+s*.638,.079,.666,.253,.251,.447,'cill','Foot')
     wall(x-.822,x+.822,-.126,.194,3.,3.257,'win','Door head',.007)
     wall(x-.891,x+.89,-.122,.274,3.247,3.333,'cill','Cornice')
     steps(x-.779,x+.779,.031,.582,4,.101,.056,.248)
     tag(x+.987,.086,1.894,.479,.583,'33–35','Torrington')
def base_return(w,windows):
 # Full depth in the stand-alone asset. In the campus the original
 # pavement conceals below-grade areas.
 wall(.009,w-.011,-.316,-.021,-2.292,.144,'ashlar','Basement')
 wall(.011,w-.011,.036,.096,.525,.615,'cill','Dado')
 wall(.007,w-.009,-.221,.117,-2.315,-2.204,'ashlar','Footing')
 spans=sorted((x-.732,x+.732) for x in windows)
 for u,v in merge(spans,.026,w-.024):
    wall(u,v,-.085,.027,-1.86,.096,'lond','Area piers')
 for x in windows:
    wall(x-.776,x+.776,-.109,.134,-1.686,-1.564,'cill','Area sill')
    for s in (-1,1):
        box(x+s*.752,.041,-.603,.076,.047,1.874,'cill','Plastered return')
def house(side):
 w=Y if side in ('south','north') else Z-T
 positions=[w*(2*i+1)/8 for i in range(4)]if side in ('south','north')else[w*.217,w*.753]
 if side=='south':win=positions;doors=[]
 if side=='west':win=[w*.211,w*.722];doors=[w*.472]
 if side=='east':win=[w*.795];doors=[w*.232,w*.473]
 if side=='north':win=positions;doors=[]
 base_return(w,win)
 stucco(w,win,doors,side)
 if side=='south':
    box(w*.5,.402,4.121,w+.092,.917,.153,'lead','Continuous balcony')
    fence(0,w,.829,4.185,.997,.114,True)
    for x in (0,w):
        for h in (.037,.718,.997):line((x,.037,4.185+h),(x,.839,4.185+h),.018,'iron','Return rail')
        for j in range(6):pier(x,.13+.107*j,4.17,5.072,.011,'iron',N=7)
    fence(.032,w-.034,1.079,.113,1.062)
    wall(.003,w-.007,.909,1.192,.021,.129,'ash','Basement curb')
 elif side in ('west','east'):
    lim=0
    for x in sorted(doors)+[w+.84]:
      if x-.838>lim+.15:
        # The existing Malet gate returns into this wall at u=9.05.
        ranges=[(lim,x-.839)]
        if side=='west' and x>w:ranges=[(lim,8.821),(9.426,w-.023)]
        for l,u in ranges:
            wall(l,u,.879,1.112,.021,.127,'ash','Basement curb')
            fence(l,u,1.003,.109,1.054)
      lim=x+.839
 faces=[]
 for k,(a,b,d)in enumerate(((4.214,6.894,1.013),(7.851,9.695,1.053),(11.396,12.635,.956))):
    for i,x in enumerate(positions):
      faces.append((x-d/2,x+d/2,a,b))
      glazing(x,a,b,d,-.057,2 if not k else 3,5 if not k else 4 if k==1 else 3,.021,
              'win' if i%3 else 'cream',('gl1','gl4','gl2','gl0')[(k+i)%4],'Georgian lights',.067)
      wall(x-d/2-.071,x+d/2+.071,-.094,.157,a-.101,a,'stucco','Sill')
      flat_arch(x,d+.096,b,-.006,.213)
 solid(.001,w-.001,4.079,13.393,.002,C,faces,True,.311,'Weathered stocks')
 cornice(-.023,w+.023)
 if side in ('east','west'):
   wire(.301,.178,.173,13.407)
   wire(w-.287,.154,.17,13.311,-1)
def roof():
 g.group('03  Torrington Place / 05  Roofscape')
 # Shallow slate slopes, coping and a common party stack.
 for i in range(2):
    y=Y*(i+.5)/2
    for side in (-1,1):
      a=Y/4-.191
      for j in range(19):
        t0,t1=a*j/19,a*(j+1)/19
        h=1.513/a
        t=(t0+t1)/2;z=14.699-h*t
        g.box('Slate courses',((Z+T)/2,y+side*t,z),(Z-T-.405,(t1-t0)*sqrt(1+h*h)+.022,.047),'slate' if j%4 else'lead',rot=(-side*math.atan(h),0,0))
      box((T+Z)/2,-(y+side*(a+.054)),13.201,Z-T-.182,.179,.049,'lead','Box gutter')
    line((T+.124,-y,14.682),(Z-.113,-y,14.682),.081,'lead','Ridge cap',12)
    for x in (T+.209,Z-.192):
     extrude0=[(x,y-a,13.173),(x,y+a,13.173),(x,y,14.671)]
     g.mesh('Party end',extrude0+[(xx+.072,b,c)for xx,b,c in extrude0],g.ends(3),'khaki')
 for x in (39.016,44.953):
    wall(x-1.256,x+1.256,-Y*.5-.427,-Y*.5+.427,13.147,15.201,'lond','Chimney stack')
    brickwork(x-1.253,x+1.249,13.184,15.207,-Y*.5+.427,A,headers=True)
    for a,b,d in [(15.01,15.178,.468),(15.155,15.251,.499),(15.247,15.298,.529)]:
        wall(x-1.31,x+1.31,-Y*.5-d,-Y*.5+d,a,b,'khaki','Stack oversailing')
    for j in range(7):
        p=x+(j-3)*.355;u=-Y*.5;h=15.872+.073*(j%3)
        pier(p,u,15.278,h,.139,'clay',.107,'Chimney pot',12)
        pier(p,u,h-.064,h,.135,'londonred',N=12);pier(p,u,h,h+.002,.091,'deep',N=12)
 for z in (-2.247,.253,4.083,7.353,10.691,13.183):
    wall(T+.149,Z-.154,-Y+.144,-.143,z-.263,z,'ashlar','Party slab')
 wall(T+.243,Z-.266,-Y/2-.132,-Y/2+.117,.222,13.297,'khaki','Party wall')
def build():
 r.seed(18941906)
 stock_shell();steelwork()
 door()
 left=3.536;span=(W-left)/6
 for k in range(6):
    l=left+span*k;x=l+span*.5
    steel_bay(k,x,span)
    pilaster(l,.603)
    if k%2==0:wire(l+.196,.442,.184,12.118,(-1)**k)
    if k in (1,3,4):boxlamp(l-.119,.335,4.098)
 pilaster(.328,.52,d=.436);pilaster(W-.291,.539)
 wire(W-.149,.472,.209,12.056,-1)
 tag(left+span,.367,2.589,.757,.972,'UCL','Malet Place')
 for u,d,h,rho in ((7.643,.769,.694,.446),(11.09,.539,.497,.302),(16.266,.824,.776,.39),(28.29,.703,.524,.356)):
    tub(u,d,h,rho)
 mid()
 for k,(side,xy,rot)in enumerate([('south',(Z,0,0),pi/2),('west',(T,0,0),0.),('east',(Z,Y,0),pi),('north',(T,Y,0),-pi/2)]):
    label='Cubitt • '+side.title()
    with g.prototype(label):house(side)
    g.group('03  Torrington Place / %02d  '%(k+1)+side.title())
    g.instance(label,xy,rot)
 roof()
def cameras():
 return [(2140,'Into Malet Place',(33.463,-6.103,1.538),(16.605,-.067,4.784),22.2),
         (2141,'Block U • towards Foster Court',(14.779,-6.123,1.565),(4.182,-.221,5.31),21.9),
         (2142,'Warehouse lights',(8.137,-4.571,1.717),(7.915,.022,3.144),24.7),
         (2143,'Yellow stock and lozenge screen',(9.443,-1.733,3.901),(10.029,.031,4.35),46.),
         (2144,'The new storey',(23.713,-5.089,7.443),(12.721,.072,9.33),26.7),
         (2145,'At the old warehouse door',(6.417,-4.019,1.711),(1.871,.012,1.879),31.4),
         (2146,'Torrington Place',(55.503,-4.321,1.626),(47.814,5.101,5.087),21.4),
         (2147,'Numbers 33 and 35',(57.585,6.02,3.881),(47.778,5.757,6.033),21.6),
         (2148,'Between the two buildings',(43.077,-6.105,1.513),(34.62,.589,3.217),26.),
         (2149,'The return to Byng Place',(49.142,16.433,2.178),(43.396,11.208,2.754),27.),
         (2150,'Fanlight',(45.912,14.145,1.854),(45.195,11.33,2.612),38.1),
         (2151,'Cast iron',(54.592,-.591,4.697),(47.799,5.983,4.817),33.9)]
if __name__=='__main__':
 build();print(len(g.REFS),sum(len(x[2])for x in g.DATA.values()),len(g.DATA),flush=True)
 import study as su
 packets=su.packets(colors)
 choices=[
 ('A',(23.99,-63.918,22.284),(23.964,1.829,6.385),54.072,2.56,1314),
 ('B',(16.292,-8.886,4.229),(6.371,.329,5.51),24.,1.372,870),
 ('C',(68.861,-15.763,10.344),(42.522,4.911,6.224),26.51,1.72,881),
 ('D',(9.139,-4.453,1.65),(9.67,-.224,4.309),6.25,1.31,876),
 ('E',(49.158,21.21,4.915),(43.11,11.346,3.723),12.915,1.671,1004)]
 for t,eye,at,span,aspect,w in choices:
    if sys.argv[1:] and t not in sys.argv[1:]:continue
    stem='Ford'+t
    print(stem,su.render(packets,D/('tests/'+stem+'.png'),eye=eye,at=at,span=span,w=w,aspect=aspect,lights=8),flush=True)
    for ext in ['.tri','.ppm']:(su.T/(stem+ext)).unlink(missing_ok=True)
