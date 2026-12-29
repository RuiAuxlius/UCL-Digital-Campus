"""Two London University institutes. Native, walkable geometry in metres.
Gordon Square • 40205772. Bedford Way • 51517608 + 868884091 + 789265602.
Fitted to the UCL local grid. Detail and provenance in IOE_Archaeology.md.
"""
from math import pi,cos,sin,atan2,dist,tau
from pathlib import Path
import json,random
import geo as g
from campus_api import camera,area,route
HERE=Path(__file__).resolve().parent
EXCLUDE={40205772,51517608,789265602,868884091,557814876,
         557159358,557159359,557159360,557159361,557159362,557159363,
         557159366,557159367,557159368,557159369,557159370,557495166,557495167,
         557495171,557495172,557495173,557495174,557495175,557495176,557495177,557495178,
         557495179,557495180,557495182,557495183,557495184,557495188,557495189,
         557495190,557495191,557495192,557495193,557495194,557495195,
         868884092,868884093,868884097,868884098,868884100,868884101,868884102,
         868884103,868884104}
def omit(group,name,mat,center,size):
    return group.startswith('09 Bloomsbury / UCL Institute of Archaeology')
PALETTE=dict(archiveWine='8D4447',archiveBlue='344F80',archiveOchre='AB803F',archivePlum='563148',
             archiveBottle='234545',archiveGreen='4D735E',archiveGrey='7B8791',archiveIndigo='1D334A',
             archiveRed='8B302C',archivePaper='E4D9B9',archiveCoral='BE6750',archiveCarpet='813E36',carpetArchive='813E36',carpetArchive2='853F39',carpetArchive3='7D3B36',carpetArchive4='833B35',
             archiveSpine='E9DBB9',archiveSmoke='3C403F',archiveSlate='474D59',archiveYellow='D6A81D',
             ioeGunmetal='463F39',ioeBronze='594739',ioeBrushed='937D61',ioeCopper='A0543B',
             ioeClay='995D4B',ioeClay2='834E40',ioeClay3='905745',ioeClay4='A56850',
             ioeStone='C8C5BC',ioeRecess='615D57',ioeInk='26272B',ioeVelvet='B34235',
             ioeAmber='D89440',ioeMist='A3A59C',ioeLake='126673',ioeSteel='A4AAAB',ioeLilac='786285',
             archiveBlueSoffit='596C89',archivePorcelain='D9D8BD',archivePapyrus='C7B48D')
R=random.Random(57575)
IA='25 Gordon Square • Institute of Archaeology'
IE='26 Bedford Way • Institute of Education'
L4=3.91
L5=17.96
def b(n,x,y,z,w,d,h,m,e=0,r=0): g.box(n,(x,y,z),(w,d,h),m,r,e)
def beam(n,a,c,r,m,N=8):g.beam(n,a,c,r,m,N)
def sign(txt,p,size,mat='inkwhite',r=0):
    g.label('Lettering • '+txt,txt,p,size,mat,(pi/2,0,r),extrude=.0016,bevel=.00014)
def group(s):g.group(IA+' / '+s)
def edu(s):g.group(IE+' / '+s)
def flat(n,a,b0,c,d,z,t,m):
    b(n,(a+c)*.5,(b0+d)*.5,z-t*.5,c-a,d-b0,t,m)
def disc(n,x,y,z,r,h,m,N=20):g.cyl(n,(x,y,z),r,h,m,N)
def spherical(n,p,s,m):g.sphere(n,p,s,m,10,6)
def rail(a,c,height=.97,m='iron',spacing=1.25,balusters=False):
    x,y,z=a;X,Y,Z=c
    n=max(1,round(dist(a,c)/spacing))
    for i in range(n+1):
        q=i/n
        b('Baluster',x+(X-x)*q,y+(Y-y)*q,z+(Z-z)*q+height/2,.038,.038,height,m)
    for h in (height,.12):beam('Shaft',(x,y,z+h),(X,Y,Z+h),.029 if h==height else .018,m,10)
    if balusters:
        q=max(1,int(dist(a,c)/.128))
        for i in range(1,q):
            k=i/q;b('Bar',x+(X-x)*k,y+(Y-y)*k,z+(Z-z)*k+(height+.1)/2,.015,.015,height-.1,m)
def book_modules():
    """Paired bookcases. Shelf and spines have real thickness. Four binding palettes."""
    for j,spec in enumerate([('archiveIndigo','archiveBlue','archiveBottle','archiveGreen','archiveGrey'),
                             ('archiveWine','archiveBottle','archiveRed','archiveIndigo','archiveOchre'),
                             ('archiveGrey','archivePaper','archiveSpine','archivePlum','archiveIndigo'),
                             ('archiveGreen','archiveBottle','archiveIndigo','archiveBlue','archiveCoral')]):
        with g.prototype('IoA • binding run %d'%j):
            b('Rebate',0,0,1.13,.942,.018,2.16,'oakDark')
            for u in (-.467,.467):
                b('Oak cheeks',u,0,1.135,.027,.538,2.23,'oakMid')
            b('Recessed foot',0,0,.049,.922,.464,.098,'oakDark')
            for k in range(7):
                base=.11+k*.352
                b('Adjustable shelf',0,0,base,.929,.53,.028,'oakLight')
                if k==6:break
                for side in (-1,1):
                    u=-.445; tone=R.choice(spec)
                    while u<.398:
                        width=min(.448-u,R.uniform(.025,.063));h=R.uniform(.206,.313)
                        if R.random()<.29:tone=R.choice(spec)
                        if k==4 and j==2:h=.287
                        x=u+width*.5;u+=width+.0021
                        y=side*R.uniform(.208,.249)
                        b('Cloth binding',x,(y+side*.015)*.5,base+.014+h/2,width,abs(y)-.015,h,tone)
                        if R.random()<.69:
                            b('Classification slip',x,y+side*.0007,base+.056,width*.8,.002,.036,'archivePaper')
                        if R.random()<.58:
                            b('Blocked gilt',x,y+side*.0008,base+h*.78,width*.7,.002,.009,'gold')
                        if R.random()<.18:
                            b('Paper edges',x,y*.48,base+h+.014,width*.88,abs(y)*.77,.0014,'archiveSpine')
    with g.prototype('IoA • curved study chair'):
        b('Seat',0,0,.45,.434,.416,.058,'fabricTeal',.017)
        b('Shell',0,.187,.713,.442,.054,.323,'oakMid',.018,(-.107,0,0))
        for s in (-1,1):
            for f in (-1,1):beam('Bent tube',(s*.216,f*.204,.021),(s*.177,f*.166,.441),.015,'iron')
            beam('Backrest tube',(s*.177,.166,.441),(s*.177,.209,.834),.013,'iron')
            beam('Rail',(s*.177,-.166,.415),(s*.177,.166,.415),.014,'iron')
    with g.prototype('IOE • shell chair'):
        b('Moulded seat',0,0,.442,.45,.439,.056,'ioeVelvet',.018)
        b('Moulded back',0,.197,.669,.455,.067,.37,'ioeVelvet',.024,(-.16,0,0))
        for z in (.531,.641,.751):b('Horizontal grip',0,.232+(z-.654)*.17,z,.378,.008,.006,'ioeCopper')
        for s in (-1,1):
            for f in (-1,1):beam('Chrome legs',(s*.219,.20*f,.018),(s*.157,.157*f,.42),.015,'steel')
            beam('Seat rail',(s*.157,-.16,.42),(s*.157,.16,.42),.015,'steel')
    with g.prototype('Institute • trailing ivy'):
        g.cyl('Earthenware planter',(0,0,.096),.093,.19,'terracotta',14,.132)
        disc('Earth',0,0,.19,.124,.015,'oakDark',12)
        disc('Pot rim',0,0,.177,.139,.037,'terracotta',14)
        for j in range(10):
            a=tau*j/10;span=R.uniform(.17,.42);high=R.uniform(.12,.4);trail=j%3==0
            p=(0,0,.194)
            for l in range(1,6):
                t=l/5
                end=(span*cos(a)*t,span*sin(a)*t,.194+high*sin(t*1.99)-(.48 if trail else .06)*t*t)
                beam('Stem',p,end,.0031,'leaf3',4)
                p=end
                if l<2:continue
                ph=a+(-1 if l%2 else 1)*.84
                tip=(p[0]+.128*cos(ph),p[1]+.128*sin(ph),p[2]+.055-.088*t)
                cen=tuple((p[d]+tip[d])*.5 for d in range(3))
                verts=[p,(cen[0]-.043*sin(ph),cen[1]+.043*cos(ph),cen[2]),tip,(cen[0]+.043*sin(ph),cen[1]-.043*cos(ph),cen[2]),(cen[0],cen[1],cen[2]+.027)]
                g.mesh('Ivy leaves',verts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'leaf%d'%R.randint(1,4))
    with g.prototype('Institute • desk still life'):
        for i,turn in enumerate((.12,-.026,.08)):
            z=.023+i*.045
            b('Bound volume',.07,0,z,.225,.281,.042,['archiveBottle','archiveWine','archiveBlue'][i],.001,turn)
            b('Printed leaves',.064,0,z,.228,.279,.029,'archivePaper',0,turn)
        b('Study notes',-.237,-.01,.006,.22,.289,.009,'inkwhite',0,-.056)
        for j in range(11):b('Rules',-.239,-.103+j*.016,.011,.15 if j%4 else .124,.0017,.0007,'archiveGrey')
        beam('Pencil',(-.209,-.12,.017),(-.289,.076,.017),.005,'ochre',6)
    with g.prototype('Institute • library catalogue terminal'):
        b('Screen base',0,0,.015,.298,.19,.03,'ioeInk',.003)
        b('VESA arm',0,.038,.172,.057,.044,.298,'ioeInk')
        b('Monitor',0,0,.334,.521,.048,.316,'archiveSmoke',.005)
        b('Active area',0,-.025,.336,.497,.006,.282,'screenBlue')
        b('Catalogue bar',0,-.029,.36,.361,.002,.03,'inkwhite')
        b('Search mark',.156,-.031,.36,.034,.002,.025,'teal')
        b('Keyboard',0,-.213,.019,.362,.126,.038,'ioeInk',.006)
        for j in range(4):b('Keys',0,-.259+j*.029,.04,.327,.015,.004,'lead')
        spherical('Mouse',(.246,-.20,.027),(.036,.061,.025),'iron')
    with g.prototype('IoA • dome fitting'):
        disc('Bronze collar',0,0,-.038,.201,.076,'brass')
        spherical('Diffuser',(0,0,-.068),(.192,.192,.077),'opalWarm')
        disc('Finial',0,0,-.146,.018,.016,'brass')
    with g.prototype('IOE • suspended trough'):
        for x in (-.83,.83):disc('Suspended cable',x,0,-.17,.004,.34,'iron',6)
        b('Housing',0,0,-.382,1.96,.154,.087,'brushedMetal',.009)
        b('Luminous strip',0,0,-.43,1.924,.127,.012,'opalGlow')
    with g.prototype('IoA • treaded kick stool'):
        for x in (-.195,.195):
            for d in (-.18,.18):beam('Yellow frame',(x,d,.038),(x,.048,1.42),.019,'archiveYellow')
        for k in range(4):b('Non-slip treads',0,-.086+.033*k,.205+k*.206,.438,.166,.031,'archiveSmoke')
        beam('Handle',(-.195,.048,1.414),(.195,.048,1.414),.019,'archiveYellow')
        for x in (-.195,.195):
            for d in (-.18,.18):spherical('Rubber foot',(x,d,.031),(.04,.04,.031),'archiveYellow')
def fitted_table(x,y,z,w,d,finish='oakLight',ivory=False):
    b('Work surface',x,y,z+.742,w,d,.052,finish,.008)
    for i in (-1,1):
        u=x+i*(w*.5-.097)
        for j in (-1,1):b('Square legs',u,y+j*(d*.5-.087),z+.358,.049,.049,.716,'ioeMist' if ivory else 'oakDark')
        b('Cable support',u,y,z+.675,.062,d-.123,.088,'ioeSteel' if ivory else 'oakMid')
    b('Apron',x,y,z+.663,w-.125,.064,.112,'ioeSteel' if ivory else 'oakMid')
def stack(x,y,z,num,idx,axis=False,label=None):
    for i in range(num):
        pos=(x if axis else x+(i-(num-1)/2)*.961,y+(i-(num-1)/2)*.961 if axis else y,z)
        g.instance('IoA • binding run %d'%((i+idx)%4),pos,pi/2 if axis else 0)
    if label:
        s=1 if label[0]=='+' else -1
        c=x if axis else x+s*num*.961/2
        d=y+s*num*.961/2 if axis else y
        b('Shelf index',c if axis else c+s*.018,d+s*.018 if axis else d,z+1.592,.326 if axis else .029,.029 if axis else .326,.431,'archiveIndigo',.004)
        sign(label[1:],(c if axis else c+s*.037,d+s*.037 if axis else d,z+1.615),.078,'inkwhite',pi*(s+1)/2 if axis else s*pi/2)
        b('Shelf code',c if axis else c+s*.035,d+s*.035 if axis else d,z+1.74,.289 if axis else .004,.004 if axis else .289,.021,'gold')
def entrance_y(x,y,z,w,h,gap,name,face=1,cap=True):
    # Double-leaf door parked to either side with a physically open centre.
    for s in (-1,1):
        for d in (gap/2,w/2):b('Aluminium jamb',x+s*d,y,z+h*.5,.082,.134,h,'ioeGunmetal')
        b('Glazed leaf',x+s*(w+gap)/4,y,z+(h-.56)/2,(w-gap)/2-.069,.018,h-.56,'clearPane')
        b('Kick plate',x+s*(w+gap)/4,y,z+.15,(w-gap)/2,.126,.29,'ioeBronze')
        beam('Door pull',(x+s*(gap/2+.143),y+.1,z+.71),(x+s*(gap/2+.143),y+.1,z+1.47),.02,'brushedMetal')
        for h0 in (1.03,1.39):b('Visual band',x+s*(w+gap)/4,y+.012,z+h0,(w-gap)/2-.08,.002,.032,'white')
    b('Door header',x,y,z+h-.545,w,.164,.116,'ioeGunmetal')
    b('Upper light',x,y,z+h-.258,w,.031,.491,'clearPane')
    if cap:
        b('Entrance fascia',x,y+.13*face,z+h-.28,w+.13,.204,.46,'ioeInk')
        sign(name,(x,y+.238*face,z+h-.278),.183,'inkwhite',pi if face==1 else 0)
def shelf_light(x,y,z):
    g.instance('IoA • dome fitting',(x,y,z))
def desk_light(x,y,z):
    disc('Base',x,y,z+.018,.082,.036,'brass',12)
    beam('Lamp standard',(x,y,z+.019),(x,y,z+.368),.011,'brass')
    b('Reading hood',x,y,z+.369,.146,.227,.066,'archiveBottle',.016)
    b('Frosted light',x,y,z+.335,.126,.204,.012,'opalWarm')
def front_window(x,y,z,width,h,clear=False,back=False,dual=False):
    s=-1 if back else 1
    b('Glazing',x,y,z,.018,width-.045,h-.065,'clearPane' if clear else R.choice(('glass','darkglass','glass','glass')))
    for j in (-1,1):
        b('Painted frame',x+s*.018,y+j*(width/2-.026),z,.097,.054,h,'sash')
        b('Painted frame',x+s*.018,y,z+j*(h/2-.027),.097,width,.054,'sash')
    b('Meeting rail',x+s*.03,y,z+(-.36 if dual else -.044),.084,width,.052,'sash')
    if dual:b('Mullion',x+s*.03,y,z,.081,.067,h,'sash')
    b('Drained sill',x+s*.088,y,z-h*.5-.026,.384,width+.088,.061,'trim')
def arch_envelope():
    group('01 • Coal-brown stock and Portland stone')
    # The upper window order changes to four broad paired bays at the north-east end.
    e=64.345
    for k in range(5):
        z=4.68+k*3.32
        b('Brick sill course',e-.16,137.005,z+.371,.32,55.63,.742,'stock')
        b('Brick apron',e-.16,137.005,z+2.986,.32,55.63,.668,'stock')
        for a,d,n,wid in [(110.57,148.12,20,1.059),(148.12,164.365,4,3.152)]:
            step=(d-a)/n
            for j in range(n):
                y=a+(j+.5)*step
                if n==4 and k==4:
                    b('Blank brick face',e-.16,y,z+1.696,.32,step,1.912,'stock')
                    b('Vent',e+.001,y,z+1.682,.014,.149,.18,'ioeRecess')
                    continue
                for side in (-1,1):
                    b('Brick reveal',e-.16,y+side*(step+wid)/4,z+1.697,.32,(step-wid)/2,1.914,'stock')
                front_window(e-.157,y,z+1.698,wid,1.908,k==4,dual=n==4)
        for a,d in [(109.19,110.57),(164.365,164.82)]:b('Brick end stop',e-.16,(a+d)/2,z+1.695,.32,d-a,1.914,'stock')
    for a,d,x in [(109.19,121.37,51.2),(121.37,150.22,51.56),(150.22,164.82,53.95)]:
        b('Yard wall',x+.145,(a+d)/2,8.98,.29,d-a,17.96,'stock')
        span=d-a;cells=round(span/2.05);pitch=span/cells
        for j in range(cells):
            y=a+(j+.5)*pitch
            for k in range(1,5):front_window(x-.027,y,4.68+(k-1)*3.32+1.66,1.16,1.84,back=True)
            for s in (-1,1):b('Study recess',x+.14,y+s*(pitch+1.295)*.25,L5+1.68,.28,(pitch-1.295)/2,1.94,'stock')
            front_window(x+.14,y,L5+1.68,1.295,1.94,True,True)
        b('Study window plinth',x+.14,(a+d)/2,L5+.355,.28,d-a,.71,'stock')
        b('Study head',x+.14,(a+d)/2,L5+2.975,.28,d-a,.65,'stock')
    b('Party line return',52.885,150.21,10.63,2.72,.304,21.26,'stock')
    for y,left in [(109.28,51.15),(164.68,53.95)]:b('Flank', (left+64.34)/2,y,10.64,64.34-left,.265,21.28,'stock')
    b('Parapet band',58.16,137.0,21.34,12.69,55.74,.16,'step')
    b('West cheek',51.56,126.0,21.34,.55,33.6,.16,'step')
    b('Archive inner return',55.42,157.24,21.28,3.11,15.2,.44,'granite')
    # Recessed upper storey with an open pergola at the far corner.
    b('Penthouse',57.866,136.96,22.86,7.61,55.12,2.864,'concreteFine')
    for j in range(17):
        y=109.54+(j+.5)*3.224
        b('Set-back offices',61.732,y,22.92,.11,3.128,2.256,'glass')
        for q in (-.75,0,.75):b('Frame',61.835,y+q,22.92,.085,.051,2.26,'sash')
        b('Revealed pier',64.0,y-1.592,22.887,.529,.389,2.98,'concreteFine')
        if j<13:b('Top lights',63.81,y,22.94,.022,2.83,2.469,'glass')
    b('Roof deck',57.93,137.0,24.407,8.53,55.87,.283,'concreteFine')
    flat('Penthouse shade',61.71,109.1,64.47,151.52,24.544,.294,'concreteFine')
    b('Roof fascia',64.249,136.995,24.458,.336,55.81,.479,'granite')
    for i in range(7):b('Pergola',63.095,151.7+i*2.166,24.417,2.513,.15,.24,'trim')
    # Split at the stair, so every flight and turn is open all the way to the fifth floor.
    for k,h in enumerate((.5,4.68,8.,11.32,14.64,L5)):
        m='archiveCarpet' if k==5 else 'terrazzo'
        flat('Landing plate',51.29,109.32,64.137,111.375,h,.22,m)
        flat('Return landing',51.29,111.375,53.487,115.94,h,.22,m)
        flat('Return landing',60.255,111.375,64.137,115.94,h,.22,m)
        flat('Main floor deck',51.29,115.94,64.137,150.21,h,.22,m)
        flat('East return',54.1,150.21,64.137,164.685,h,.22,m)
        if k not in (0,5):
            b('Studio wall',57.03,124.52,h+1.568,11.0,.146,3.138,'wallIvory')
            b('Studio wall',57.54,144.7,h+1.568,11.941,.147,3.138,'wallIvory')
        if k:
            rail((53.51,111.38,h),(60.22,111.38,h),1.,balusters=True)
            rail((53.51,115.906,h),(60.22,115.906,h),1.,balusters=True)
    # The lower arcade is recessed, leaving the masonry piers in front of the glass.
    group('02 • Covered entrance and gallery')
    b('Lintel',64.046,137,4.606,.7,55.6,.304,'trim')
    for a,d in [(109.35,119.026),(121.526,148.5),(148.5,164.57)]:
        n=round((d-a)/3.46)
        for j in range(n):
            p=(d-a)/n;y=a+(j+.5)*p
            b('Arcade pier',63.922,y-p/2,2.295,.81,.414,4.47,'granite')
            b('Shadow head',63.51,y,3.982,.18,p,.946,'archiveSmoke')
            b('Spandrel',63.56,y,.728,.24,p,1.456,'archiveSmoke')
            b('Silver frames',63.578,y,2.458,.126,.077,2.212,'sash')
            b('Arcade glass',63.521,y,2.461,.029,p-.143,2.128,'clearPane' if y<137 else 'darkglass')
    b('Glass threshold',63.657,120.276,4.075,.449,2.547,.85,'archiveSmoke')
    for s in (-1,1):
        b('Shadow post',63.736,120.276+s*1.155,2.318,.449,.18,3.8,'iron')
        b('Central door',63.53,120.276+s*1.754,1.895,.036,1.198,2.817,'clearPane')
    b('Fanlight',63.64,120.276,3.481,.037,2.286,.53,'clearPane')
    b('Sliding gear',63.586,120.276,3.211,.25,2.33,.124,'black')
    b('Canopy',65.143,120.277,3.948,3.352,5.51,.354,'concreteFine')
    b('Blue soffit',65.152,120.277,3.744,3.342,5.45,.067,'archiveBlueSoffit')
    b('Fascia',66.838,120.275,3.949,.059,5.581,.422,'archiveSmoke')
    sign('UCL Institute of Archaeology',(66.87,119.876,3.952),.193,'inkwhite',pi/2)
    for i in (-.627,.65):
        for j in (-1.617,0,1.617):disc('Canopy luminaire',65.051+i,120.278+j,3.687,.155,.058,'opalWarm')
    flat('Threshold',63.746,117.51,65.808,123.055,.5,.55,'step')
    for i in range(3):
        x=65.808+.316*i
        flat('Three risers',x,118.173,x+.316,122.361,.5-.149*i,.218+i*.082,'step')
    for s in (-1,1):
        y=120.27+s*2.087
        rail((65.775,y,.5),(66.795,y,.042),.87,'steel',.83)
        b('Landing cheek',65.019,y,.227,1.84,.224,.55,'granite')
    # A side return at 1:18 for visual continuity. Field slope not surveyed.
    for i in range(32):
        y=122.28+i*.271
        flat('Ramp landing',64.312,y,65.745,y+.272,.5-.0141*i,.552-.014*i,'step')
    rail((65.742,122.515,.5),(65.742,130.862,.046),.935,'iron')
    for v,t in [(109.503,117.725),(130.9,164.515)]:rail((65.144,v,.064),(65.144,t,.064),1.063,'iron',1.68,True)
    for y in (116.7,123.66):
        b('Stone reveal',64.211,y,2.306,.353,.656,4.18,'granite')
    b('Blade',64.429,122.91,2.36,.124,.786,.957,'archiveSmoke')
    sign('31 – 34',(64.498,122.91,2.542),.113,'inkwhite',pi/2)
    sign('Gordon Square',(64.498,122.91,2.315),.089,'inkwhite',pi/2)
def arch_stair():
    group('03 • Dog-leg stair to 5')
    walk=[(69.19,120.276,1.63),(67.089,120.276,1.65),(65.81,120.276,2.106),
          (64.17,120.276,2.106),(61.26,120.276,2.106),(61.26,114.768,2.106)]
    levels=(.50,4.68,8.,11.32,14.64,L5)
    for k,(low,hi) in enumerate(zip(levels,levels[1:])):
        dz=(hi-low)/2;mid=low+dz
        start=58.684;end=55.026;N=12 if k==0 else 10
        flat('Entrance landing',start,111.375,60.255,115.94,low,.22,'terrazzo')
        flat('Half landing',53.487,111.375,end,115.94,mid,.211,'terrazzo')
        rail((53.524,111.57,mid),(53.524,115.792,mid),.99,'iron',1.24,True)
        for j,(x1,x2,y) in enumerate(((start,end,114.768),(end,start,112.536))):
            lower=low+j*dz;pitch=(x2-x1)/N
            for i in range(N):
                x=x1+pitch*(i+.5);z=lower+(i+1)*dz/N
                b('Concrete tread',x,y,z-.141,abs(pitch)+.001,2.096,.282,'step',.003)
                b('Anti-slip nosing',x-pitch*.413,y,z+.001,.037,2.091,.005,'iron')
            for s in (-1,1):
                v=y+s*.985
                rail((x1,v,lower+.067),(x2,v,lower+dz+.067),.934,'iron',.77)
                beam('Teak cap',(x1,v,lower+1.028),(x2,v,lower+dz+1.028),.036,'oakDark')
            walk.extend([(x1,y,lower+1.676),(x2,y,lower+dz+1.625)])
            if j==0:walk.extend([(54.345,y,mid+1.624),(54.345,112.536,mid+1.624)])
        walk.extend([(61.255,112.536,hi+1.624),(61.255,114.768,hi+1.624)])
        sign('%02d'%k,(51.51,113.53,low+2.43),1.206,'archiveIndigo',pi/2)
        b('Fluorescent housing',52.578,113.66,hi-.36,.28,2.209,.13,'opalGlow')
        area('IoA • stair %d'%k,(53.873,113.6,hi-.445),159,2.2,3.62)
    flat('Library landing',58.684,111.375,60.255,115.94,L5,.22,'archiveCarpet')
    rail((58.697,113.638,L5),(58.697,115.868,L5),.99,'iron',.86,True)
    # The upper side of the stair has no continuation beyond the reading room.
    walk.extend([(61.255,117.821,L5+1.624),(58.504,117.821,L5+1.624),
                 (58.504,121.114,L5+1.624),(58.504,130.48,L5+1.624),
                 (58.504,139.16,L5+1.624),(58.504,149.806,L5+1.624),(58.504,159.444,L5+1.624)])
    route('Gordon Square • street to archaeology library by stair',walk)
    # Entrance desk, gallery frieze and a small ceramics display.
    group('04 • Archaeology reception and collections')
    b('Reception fascia',55.396,119.771,1.047,.672,4.735,1.101,'oakMid')
    b('Counter',55.381,119.771,1.646,.898,4.92,.101,'oakLight',.013)
    g.instance('Institute • library catalogue terminal',(55.313,120.083,1.697),pi/2)
    g.instance('Institute • trailing ivy',(55.317,121.518,1.697))
    b('Reception board',51.63,119.93,2.51,.174,4.662,2.85,'archiveIndigo')
    sign('UCL',(51.725,119.88,2.935),.577,'inkwhite',pi/2)
    sign('Institute of Archaeology',(51.725,119.88,2.304),.286,'inkwhite',pi/2)
    b('Directory panel',61.603,123.694,2.014,3.964,.166,2.647,'oakDark')
    for j,t in enumerate(('05    Library','04    Research','01    Collections','G      Reception')):
        sign(t,(61.53,123.602,2.808-.481*j),.233,'inkwhite')
    for i in range(3):
        y=125.32+3.587*i
        b('Display case',56.608,y,.927,1.058,2.726,.854,'oakDark')
        b('Case interior',56.608,y,1.375,.983,2.66,.054,'archivePaper')
        for s in (-1,1):
            b('Case side',56.609+s*.505,y,1.928,.015,2.646,1.106,'clearPane')
            b('Case end',56.609,y+s*1.335,1.928,1.021,.015,1.106,'clearPane')
        b('Case hood',56.608,y,2.515,1.087,2.739,.097,'oakDark')
        b('Case light',56.608,y,2.453,.692,2.417,.018,'opalGlow')
        for j in range(3):
            py=y+(j-1)*.736
            artifact(56.609,py,1.405,.84+.18*((i+j)%3))
            b('Display label',56.972,py,1.411,.164,.214,.012,'inkwhite')
    for j in range(5):
        y=119.717+j*3.786
        for x in (55.888,60.524):shelf_light(x,y,4.45)
    area('IoA • foyer',(59.406,120.31,4.16),540,6,6)
    area('IoA • study gallery',(59.001,129.02,4.16),510,5,8)
def artifact(x,y,z,s):
    for i,(lo,hi,a,c) in enumerate(((0,.059,.104,.095),(.059,.23,.095,.171),(.23,.302,.171,.155),(.302,.397,.155,.068),(.397,.478,.068,.074),(.478,.508,.074,.101))):
        g.cyl('Slipware',(x,y,z+(lo+hi)*.5*s),a*s,(hi-lo)*s,'terracotta' if i%3!=2 else 'archiveSmoke',18,c*s)
    disc('Vessel mouth',x,y,z+.508*s,.079*s,.005,'archiveSmoke')
    for d in (-1,1):
        for a,c in zip([(.059,.449),(.169,.433),(.198,.358)],[(.169,.433),(.198,.358),(.153,.248)]):
            beam('Thrown handle',(x,y+d*a[0]*s,z+a[1]*s),(x,y+d*c[0]*s,z+c[1]*s),.016*s,'terracotta')
def arch_library():
    group('05 • Teak carrels and collections')
    z=L5;top=21.249
    # Fitted glass screen. Door and gap coincide with the circulation spine.
    for i in range(11):
        for j in range(45):
            if j>=31 and i<2:continue
            x=51.803+i*1.106;y0=120.048+j*.983
            if x>63.83:continue
            b('Carpet tile',x+.548,y0+.487,z+.002,1.105,.982,.004,('carpetArchive','carpetArchive2','carpetArchive3','carpetArchive4')[(i*73+j*31+i*j*19)%4])
    flat('Plastered ceiling',51.789,109.5,64.028,150.15,21.257,.031,'wallIvory')
    flat('Plastered ceiling',54.169,150.15,64.01,164.544,21.257,.031,'wallIvory')
    for x0,x1 in [(51.866,63.992)]:
        for j in range(19):b('Soffit rail',(x0+x1)/2,120.0+1.582*j,21.205,x1-x0,.088,.044,'plasterWhite')
    for j in range(19):
        y0=121.38+(j+.5)*(150.218-121.38)/14
        if y0>150:continue
        b('Oak window board',51.835,y0,z+.756,.483,1.453,.056,'oakMid',.003)
    g.instance('Institute • trailing ivy',(52.108,124.962,z+.77),.25,.78)
    b('Carrel index',51.909,123.739,z+1.212,.043,.233,.262,'archiveIndigo')
    sign('05',(51.942,123.739,z+1.224),.095,'inkwhite',pi/2)
    y=119.245
    for x1,x2 in [(51.46,56.671),(60.34,64.016)]:
        b('Library screen',(x1+x2)/2,y,z+1.635,x2-x1,.128,3.27,'wallIvory')
    entrance_y(58.505,y,z,3.67,3.126,2.092,'Institute of Archaeology Library',-1)
    b('Issue desk',54.017,120.611,z+.472,4.086,.742,.944,'oakMid')
    b('Issue desk crown',54.017,120.609,z+.979,4.22,.851,.071,'oakLight',.008)
    g.instance('Institute • library catalogue terminal',(54.44,120.594,z+1.015),-.082)
    g.instance('Institute • trailing ivy',(55.606,120.617,z+1.015))
    sign('ISSUE  DESK',(56.07,120.616,z+.615),.107,'inkwhite',pi/2)
    b('Felt board',62.264,119.361,z+1.674,2.665,.13,1.281,'archiveIndigo')
    sign('Quiet study',(62.248,119.436,z+1.948),.224,'inkwhite',pi)
    for j in range(4):
        b('Notice',61.423+.54*j,119.441,z+1.505,.39,.018,.469,'archivePaper' if j!=2 else 'archiveOchre')
    for i in range(8):
        y=123.411+i*2.098
        stack(55.702,y,z,3,i,label='+%03d'%(100+i*9))
        fitted_table(52.263,y+1.046,z,.733,1.692)
        g.instance('IoA • curved study chair',(52.958,y+1.02,z),-pi/2)
        if i%2==0:g.instance('Institute • desk still life',(52.263,y+1.007,z+.769),pi/2)
        if i in (0,1,4,6):desk_light(52.132,y+.532,z+.772)
    # Facing teak desks separated by dividers and a shared planted shelf.
    for bank,y0 in enumerate((121.5,127.28,133.065)):
        x=61.424
        for j in range(4):
            y=y0+1.19*j
            fitted_table(x,y,z,1.753,1.172,'oakMid')
            for s in (-1,1):
                g.instance('IoA • curved study chair',(x+s*1.197,y,z),s*(-pi/2)+R.uniform(-.06,.06))
                if (j+s+bank)%3==0:g.instance('Institute • desk still life',(x+s*.414,y+.028,z+.768),-s*pi/2)
                if (j+s*2+bank)%5==0:desk_light(x+s*.211,y-.363,z+.769)
            b('Divider',x,y-.588,z+.941,1.8,.036,.388,'oakMid',.005)
        b('Divider',x,y0+4.157,z+.941,1.8,.036,.388,'oakMid',.005)
        b('Centre riser',x,y0+1.785,z+1.044,.045,4.75,.552,'oakDark')
        b('Plant shelf',x,y0+1.785,z+1.348,.311,4.826,.064,'oakLight',.004)
        for j in (0,2,3):g.instance('Institute • trailing ivy',(x,y0+1.185*j,z+1.382),j)
    for j in range(10):
        y=140.18+j*2.152
        count=4 if y<149.54 else 3
        stack(57.28-count*.4805,y,z,count,j+1,label='+%03d'%(310+j*12))
        stack(61.529,y,z,4,j+3,label='-%03d'%(656+j*14))
        if j%3==0:
            for x in (57.95,59.052):
                b('Ceiling beam',x,y,top-.149,.094,.264,.263,'wallIvory')
    g.instance('IoA • treaded kick stool',(59.437,143.31,z),.18)
    g.instance('IoA • treaded kick stool',(56.282,131.089,z),-.54)
    # Quiet reading end and collections vignette.
    for x in (56.115,61.617):
        fitted_table(x,162.664,z,2.216,.83,'oakMid')
        for s in (-1,1):g.instance('IoA • curved study chair',(x+s*.511,161.894,z),pi)
        g.instance('Institute • desk still life',(x,162.614,z+.768))
    b('Collections end panel',58.513,164.429,z+1.688,3.56,.213,2.44,'oakDark')
    b('Papyrus',58.513,164.314,z+1.689,3.298,.023,2.175,'archivePapyrus')
    for j in range(13):
        b('Fieldwork engraving',57.17+j*.222,164.289,z+1.671,.14,.031,.61+.442*cos(j/4.2),'archiveOchre')
    b('Plinth',58.512,163.206,z+.633,.735,.675,1.266,'wallIvory')
    artifact(58.512,163.206,z+1.267,1.466)
    for x in (57.824,59.252):g.instance('Institute • trailing ivy',(x,163.448,z),0,1.96)
    for i in range(16):
        y=118.903+i*2.827
        for x in (55.016,58.462,61.673):
            shelf_light(x,y,top)
            if i%2==0:b('Ceiling sensor',x+.467,y-.417,top-.059,.104,.103,.111,'white')
    for i in range(9):
        y=116.058+i*5.438
        if i<5:
            for x in (55.03,61.397):area('Archaeology • reading %s'%i,(x,y,top-.19),292,4.9,4.166,color=(1,.861,.726))
        else:area('Archaeology • stacks %s'%i,(58.539,y,top-.212),372,5.872,4.35,color=(1,.847,.736))
    camera(60,'Archaeology • Gordon Square',(81.024,109.402,3.51),(64.29,127.882,10.265),16.5)
    camera(61,'Archaeology • entrance',(71.542,116.005,1.812),(63.47,120.289,2.56),22)
    camera(62,'Teak carrels • fifth floor',(58.616,120.253,z+1.535),(61.08,129.464,z+1.206),26)
    camera(63,'Books and brass • reading aisle',(58.482,138.387,z+1.549),(58.416,153.228,z+1.488),33)
    camera(69,'Archaeology • a window desk',(53.968,123.865,z+1.437),(52.205,124.432,z+.943),34)

def build():
    R.seed(57575)
    book_modules()
    arch_envelope()
    arch_stair()
    arch_library()
    if 'ioe_build' in globals():ioe_build()

def strips(a,d,y,z,level_count=5,face=1,pitch=1.365,depth=.16,vert=False):
    """Lapped bronze infill panels, narrow glazing bars, concrete strata. May run along either axis."""
    def panel(n,u,v,h,w,t,mh,m):
        if vert:b(n,y+v*face,u,h,t,w,mh,m)
        else:b(n,u,y+v*face,h,w,t,mh,m)
    length=d-a;num=max(1,round(length/pitch));du=length/num
    for k in range(level_count):
        h=z+3.633*k
        panel('Recessed ribbon',(a+d)/2,-.056,h+1.856,length,.13,2.402,'glass' if k%3!=2 else 'darkglass')
        panel('Bronze cap',(a+d)/2,.032,h+3.578,length,.21,.148,'ioeGunmetal')
        panel('Gasket',(a+d)/2,.044,h+2.302,length,.112,.052,'ioeInk')
        panel('Mullion seat',(a+d)/2,.074,h+.698,length,.252,.084,'ioeGunmetal')
        for i in range(num):
            u=a+(i+.5)*du
            tone=('ioeGunmetal','ioeBronze','ioeGunmetal','ioeGunmetal','ioeBronze','ioeInk')[((i*7+k*3)%6)]
            panel('Folded spandrel',u,.068,h+.326,du-.015,.117,.665,tone)
            panel('High spandrel',u,.056,h+3.262,du-.013,.124,.634,tone)
            panel('Anodised bar',u-du*.5,.105,h+1.816,.064,.118,3.632,'ioeInk')
            if i%6==k%3:panel('Half-lowered blind',u,.025,h+2.667,du-.094,.024,.599,'ioeMist')
    panel('Roof nib',(a+d)/2,.059,z+level_count*3.633+.101,length,.27,.23,'ioeGunmetal')
def ioe_spine(ways):
    edu('01 • Lasdun spine and tower joints')
    cores=[(247.29,258.82,215.44,232.05),(295.05,306.72,215.39,231.51),
           (343.19,354.70,215.165,231.463),(390.85,402.137,214.98,231.17)]
    # Cast cores have a vertical shadow joint and high-level cutback to the inner face.
    for k,(a,d,l,h) in enumerate(cores):
        x=(a+d)/2;H=33.56
        for j,s in enumerate((-1,1)):
            w=(d-a)*.5-.303
            c=x+s*(w/2+.303)
            b('Concrete stair core',c,(l+h)/2,H/2,w,h-l,H,'concreteFine',.031)
            b('Raised vertical rib',c,h+.107,H/2,w,.212,H,'concreteFine')
            for i in range(1,10):
                z=.52+i*3.262
                for face in (-1,1):b('Horizontal lift joint',c,(l-.008 if face<0 else h+.22),z,w,.017,.021,'ioeRecess')
            for j1 in (-1,0,1):
                b('Shuttering joint',c+j1*w/4,h+.218,H/2,.013,.013,H,'ioeRecess')
        b('Deep recessed glass slot',x,(l+h)/2,H/2,.65,h-l-.426,H-.26,'ioeInk')
        for i in range(8):b('Stair landing',x,h-.189,2.12+i*3.63,.58,.14,.128,'ioeSteel')
        b('Parapet seat',x,(l+h)/2,H+.048,d-a,h-l,.112,'granite')
        b('Roof intake',x,l+6.154,H+.487,4.481,3.214,.783,'lead')
        for i in range(8):b('Air louvre',x,l+4.513,H+.158+i*.089,4.32,.135,.044,'ioeInk')
        # Angled plinth at street side. The two blades above are deliberately separate.
        for s in (-1,1):
            c=x+2.751*s
            b('Outrigger',c,234.018,5.126,1.127,5.221,10.252,'concreteFine')
            b('Splayed concrete toe',c,237.52,2.663,1.125,5.82,1.242,'concreteFine',.01,(-1.009,0,0))
        for i in range(11):b('Bronze screen',x-4.713+i*.9426,236.469,4.964,.171,.225,9.81,'ioeGunmetal')
        b('Screen backing',x,236.275,5.07,10.173,.18,10.14,'darkglass')
        b('Street upstand',x,237.325,.531,10.389,3.73,1.05,'concreteFine')
    edu('02 • Bronze teaching bays')
    for i,(a,d) in enumerate(((233.581,247.29),(258.82,295.05),(306.72,343.19),(354.70,390.85),(402.137,420.34))):
        y1=218.12 if i<3 else 217.78
        y2=233.72 if i<3 else 233.43
        t=y2-y1;w=d-a;cx=(a+d)/2;cy=(y1+y2)/2
        if i!=3:
            b('Recessed foyer',cx,cy,3.87,w,t,7.74,'ioeGunmetal')
            for s in (-1,1):
                y=y2 if s>0 else y1
                for j in range(2):
                    b('Lower screen',cx,y+s*.016,1.85+j*3.66,w,.086,2.98,'darkglass')
                    n=round(w/1.414)
                    for q in range(n+1):b('Bronze plate',a+w*q/n,y+s*.104,1.85+j*3.66,.079,.16,3.056,'ioeGunmetal')
            if i==0:
                b('Secondary canopy',243.811,235.242,3.413,6.339,3.23,.386,'concreteFine')
                sign('26   BEDFORD WAY',(243.812,236.877,3.402),.213,'navy',pi)
                for step in range(5):flat('Stoop',241.738,233.88+step*.329,245.959,234.21+step*.329,.732-step*.139,.821-step*.14,'step')
        topbase=7.749
        b('Teaching floor stack',cx,cy,topbase+9.0825,w-.207,t-.3,18.165,'darkglass')
        b('Upper bridge',cx,y2+1.145,13.12,w,2.359,10.641,'ioeInk')
        for k in range(3):b('Expressed soffit',cx,y2+1.252,7.28-k*.139,w,2.631-k*.254,.136,'concreteFine')
        strips(a,d,y2+2.509,topbase,3)
        strips(a,d,y2,topbase+10.899,2)
        strips(a,d,y1,topbase,5,-1)
        for end,sign0 in [(a,-1),(d,1)]:
            if (i==0 and sign0<0) or (i==4 and sign0>0):strips(y1,y2,end,topbase,5,sign0,vert=True)
        b('High roof',cx,cy,26.094,w,t,.329,'concreteFine')
        for k in range(1,4):
            h=topbase+3.633*k
            b('Perimeter rail',cx,y2+2.509,h,w,.264,.138,'ioeGunmetal')
        n=max(2,int(w/4.4))
        for k in range(n+1):
            x=a+.487+(w-.974)*k/n
            if (368.3<x<376.222) or (241.469<x<246.3):continue
            b('Columns • smooth cast',x,y2+2.047,3.479,.717,.94,6.956,'concreteFine',.019)
            b('Shallow capital',x,y2+1.944,6.788,1.39,1.413,.52,'concreteFine')
        for v in (a+.251,d-.251):
            b('Deep fin',v,y2+.894,13.19,.334,3.23,12.047,'concreteFine')
        for s in (-1,1):
            x=cx+s*w*.261
            b('Roof plant',x,cy,27.086,3.701,3.86,1.62,'lead')
            for t1 in (-1,1):disc('Fans',x+t1*.79,cy,27.931,.608,.173,'ioeInk',14)
    # Southern displacement wing. Use building:part perimeters and level attributes verbatim for this stepped mass.
    edu('03 • Stepped wing and exterior flight')
    for i in (557159358,557159359,557159360,557159361,557159362,557159363,557159368,557159369,557159370):
        p=ways[i]['xy'];level=float(ways[i]['building:levels'])
        height=level*3.359
        g.prism('Surveyed wing • '+str(i),p,-.16,height,'ioeGunmetal' if level>2 else 'concreteFine')
        g.prism('Terrace cap',p,height,height+.096,'concreteFine')
        for v,w in zip(p,p[1:]+p[:1]):
            x,y=v;X,Y=w
            length=dist(v,w)
            if length<2.21 or level<2:continue
            a=atan2(Y-y,X-x);sx,sy=sin(a),-cos(a)
            def patch(n,t,h,l,tr,ht,m,off):
                b(n,x+(X-x)*t+sx*off,y+(Y-y)*t+sy*off,h,l,tr,ht,m,0,a)
            for j in range(int(level)):
                H=3.359*j
                patch('Ribbon glazing',.5,H+1.703,length-.083,.084,2.134,'glass',.029)
                patch('Bronze deep apron',.5,H+.354,length,.143,.759,'ioeGunmetal',.052)
                patch('Fine split',.5,H+1.916,length,.122,.044,'ioeInk',.083)
                cells=max(1,round(length/1.335))
                for u in range(cells):patch('Transom',(u+.5)/cells,H+1.634,.062,.151,3.267,'ioeInk',.079)
            patch('Terrace rail',.5,height+.97,length,.069,.064,'iron',0)
            for u in range(round(length/1.95)+1):patch('Roof rail post',u/round(length/1.95),height+.529,.039,.037,.936,'iron',0)
    for i in range(7):
        # Sawtooth concrete staircase, with a dark void below each projecting landing.
        y0=161.022+6.413*i;z0=.494+3.359*i
        y1=y0+4.855;z1=z0+3.359
        x=394.69 if i<3 else 391.72
        b('Stair tower blade',x+1.725,y0+2.431,z1/2,1.039,6.442,z1,'concreteFine')
        for j in range(19):
            b('Emergency tread',x,y0+(j+.5)*4.855/19,z0+(j+1)*3.359/19-.101,2.932,4.855/19+.006,.219,'step')
        b('Projecting landing',x,y1+.779,z1-.209,3.583,1.624,.421,'concreteFine')
        for side in (-1,1):
            b('Folded parapet',x+side*1.533,y0+2.427,z0+2.057,.361,5.976,1.336,'concreteFine',.012,(atan2(3.359,4.855),0,0))
            b('Landing cheek',x+side*1.532,y1+.756,z1+.304,.362,1.866,1.478,'concreteFine')
        b('Outer landing wall',x,y1+1.418,z1+.294,3.388,.314,1.449,'concreteFine')
    for j in range(11):
        b('Raking lightwell cap',405.393+j*1.42,162.646,1.732,1.401,4.412,.171,'concreteFine',0,(.615,0,0))
def rail_wood(a,c):
    x,y,z=a;X,Y,Z=c
    length=dist(a,c)
    N=max(1,int(length/1.272))
    for i in range(N+1):
        t=i/N
        b('Enamel post',x+t*(X-x),y+t*(Y-y),z+t*(Z-z)+.481,.04,.04,.96,'sash')
    for h in (.461,.94):
        beam('White square guard',(x,y,z+h),(X,Y,Z+h),.022,'sash')
    beam('Beech grip',(x,y,z+.994),(X,Y,Z+.994),.047,'oakLight',12)
def edu_steps(x1,y1,x2,y2,z,z1,width,run,steps,mat):
    a=atan2(y2-y1,x2-x1);length=dist((x1,y1),(x2,y2));dx=cos(a);dy=sin(a)
    pitch=(length-run)/steps;mid=steps//2
    for j in range(steps):
        t=pitch*(j+.5)+(run if j>=mid else 0)
        W=z+(z1-z)*(j+1)/steps
        b('Stair waist',x1+dx*t,y1+dy*t,W-.183,pitch+.004,width,.336,'concreteFine',0,a)
        b('Stair finish',x1+dx*t,y1+dy*t,W-.011,pitch+.004,width,.028,mat,0,a)
        b('Pale nosing',x1+dx*(t-pitch*.434),y1+dy*(t-pitch*.434),W+.003,.029,width,.007,'ioeMist',0,a)
    midz=(z+z1)/2
    b('Landing',x1+dx*length/2,y1+dy*length/2,midz-.15,run,width,.3,'concreteFine',0,a)
    for s in (-1,1):
        def at(t,h):return (x1+dx*t-s*dy*width*.502,y1+dy*t+s*dx*width*.502,h)
        for u,v,lo,hi in [(0,mid*pitch,z,midz),(mid*pitch,mid*pitch+run,midz,midz),(mid*pitch+run,length,midz,z1)]:
            rail_wood(at(u,lo+.04),at(v,hi+.04))
            px,py,pz=at((u+v)/2,(lo+hi)/2)
            rise=atan2(hi-lo,v-u)
            b('Stair edge',px,py,pz-.067,dist((u,lo),(v,hi))+.094,.135,.526,'concreteFine',.003,(0,-rise,a))
def clear_y(a,d,y,z,h,n):
    b('Daylight glazing',(a+d)/2,y,z+h*.5,d-a,.017,h,'clearPane')
    b('Glazing rail',(a+d)/2,y,z+.127,d-a,.103,.254,'ioeBronze')
    for k in range(n+1):b('Curtain-wall bar',a+(d-a)*k/n,y,z+h*.5,.072,.143,h,'ioeGunmetal')
    b('Transom',(a+d)/2,y,z+h*.798,d-a,.148,.082,'ioeGunmetal')
def edu_foyer():
    edu('04 • Bedford Way and split-level concourse')
    x=372.374
    flat('Pedestrian link',368.561,233.21,376.08,243.237,.081,.135,'sidewalk')
    flat('Foyer slab',354.695,209.039,390.85,233.428,.057,.219,'ioeClay')
    for i in range(56):
        y=209.099+i*.436
        b('Clay paving joint',372.71,y,.058,35.949,.008,.005,'ioeRecess')
    for i in range(64):
        u=354.757+i*.557
        b('Cross joint',u,221.15,.058,.009,24.203,.005,'ioeRecess')
    flat('Entrance grille',370.452,229.704,374.29,233.451,.073,.035,'ioeInk')
    for k in range(24):b('Entry mat fluting',x,229.781+k*.15,.074,3.709,.027,.005,'ioeRecess')
    entrance_y(x,233.408,.072,6.168,3.437,2.85,'20   BEDFORD WAY   /   UCL   IOE')
    for a,d in ((354.701,x-3.075),(x+3.075,390.831)):clear_y(a,d,233.411,.061,3.527,round((d-a)/1.545))
    clear_y(354.701,390.831,233.415,L4,3.534,22)
    b('Entrance beam',372.789,233.402,3.697,36.141,.389,.506,'concreteFine')
    b('Glazed canopy',x,234.84,3.481,8.712,3.391,.097,'clearPane')
    for j in range(7):b('Recess canopy',x+(j-3)*1.408,234.84,3.476,.093,3.433,.151,'ioeBronze')
    b('Bedford fascia',x,236.607,3.542,8.813,.191,.654,'ioeInk')
    sign('UCL     Institute of Education',(x,236.715,3.547),.349,'inkwhite',pi)
    # Level 4 clerestory and slit to the attached library. Surfaces do not cross the stairs.
    for a,d,u,v in [(354.679,390.84,209.024,219.277),(354.679,390.84,228.367,233.433),
                    (354.679,370.207,219.277,228.367),(374.528,390.84,219.277,228.367),
                    (351.664,354.679,209.037,215.14)]:
        flat('Upper concourse',a,u,d,v,L4,.294,'terrazzo')
    b('West plinth',372.769,209.145,1.935,36.153,.214,3.811,'concreteFine')
    b('Entry wing roof',372.285,213.475,7.81,37.272,9.014,.324,'concreteFine')
    b('Canopy strip',353.331,211.911,7.647,3.51,5.808,.223,'concreteFine')
    b('Wing cheek',390.62,213.506,3.851,.217,8.921,7.702,'concreteFine')
    b('Inner nib',354.54,213.638,1.899,.283,8.923,3.771,'concreteFine')
    b('West jamb',353.072,209.062,5.765,2.945,.226,3.731,'concreteFine')
    clear_y(354.514,361.355,209.041,L4,3.711,5)
    clear_y(368.626,390.69,209.041,L4,3.711,14)
    entrance_y(364.987,209.042,L4,7.284,3.612,2.966,'UCL   /   Institute of Education',-1)
    b('IOE • nameplate',365.207,208.94,7.608,9.512,.264,.893,'concreteFine')
    sign('IOE     UCL Faculty of Education and Society',(365.205,208.784,7.6),.308,'navy',0)
    edu_steps(x,228.333,x,219.317,.062,L4,4.048,1.642,24,'ioeClay')
    # Threshold spans the 40 mm gap between the upper return and last tread.
    flat('Flush edge strip',370.348,219.273,374.398,219.323,L4+.001,.094,'brushedMetal')
    for u in (370.254,374.482):rail_wood((u,219.281,L4),(u,228.325,L4))
    rail_wood((370.256,228.317,L4),(374.482,228.317,L4))
    # Colonnade and lift lobby, red bench, café and terminals against the re-entrant bay.
    for u in (357.156,363.412,368.615,376.346,382.557,388.584):
        for v in (218.712,226.579):disc('Cast column',u,v,3.814,.316,7.619,'concreteFine')
    for u in (355.103,390.349):
        for j in range(2):
            for k in range(3):
                y=220.4+k*3.454;z=.064+j*3.846
                b('Lift frame',u,y,z+1.317,.212,2.028,2.624,'ioeRecess')
                for s in (-1,1):
                    b('Lift car doors',u+(.114 if u<370 else -.114),y+s*.403,z+1.226,.179,.781,2.446,'brushedMetal')
    for j in range(3):
        x0=362.395+j*2.662
        fitted_table(x0,231.183,.065,1.935,1.015,'oakLight',True)
        for u in (-.53,.53):
            for s in (-1,1):g.instance('IOE • shell chair',(x0+u,231.183+s*.763,.067),0 if s==1 else pi)
    b('Reception',380.432,229.41,.61,6.581,1.31,1.09,'oakMid',.016)
    b('Reception top',380.432,229.41,1.195,6.765,1.41,.093,'oakLight',.012)
    for i in range(38):b('Reception flutes',377.31+i*.171,230.088,.651,.046,.056,.865,'oakDark')
    for u in (378.361,380.35,382.458):g.instance('Institute • library catalogue terminal',(u,229.565,1.242),0)
    b('Welcome wall',380.12,227.156,1.794,6.863,.457,3.527,'ioeLake')
    sign('UCL   |   IOE',(380.12,227.403,2.338),.602,'inkwhite',pi)
    sign('RECEPTION',(380.12,227.404,1.703),.258,'inkwhite',pi)
    for x0 in (375.466,385.22,359.737):
        g.instance('Institute • trailing ivy',(x0,230.065,.069),0,2.63)
    for i in (0,1,2):
        u=377.606+i*3.801
        b('Felt settee',u,214.698,L4+.273,3.276,.817,.53,'fabricRed',.06)
        b('Backrest',u,214.338,L4+.681,3.272,.171,.887,'fabricRed',.056)
        b('Ottoman',u,216.651,L4+.229,1.844,.776,.453,'fabricTeal',.041)
        for j in (-1,0,1):
            b('Seat',u+j*1.059,214.771,L4+.557,1.028,.648,.128,'ioeVelvet',.036)
    b('Suspended sign',358.744,212.159,L4+2.731,.193,4.263,.647,'ioeInk')
    sign('LIBRARY      /      LEVEL   4',(358.849,212.159,L4+2.731),.193,'inkwhite',pi/2)
    for i in (-1,1):disc('Hang wire',358.744,212.159+i*1.763,7.297,.009,.861,'ioeGunmetal',6)
    for z0 in (L4-.336,7.562):
        for u in (358.468,363.525,368.14,372.371,376.352,381.335,386.52):
            for y0 in (212.494,217.15,222.404,227.462,231.209):
                if u==372.371 and y0 in (222.404,227.462) and z0<4:continue
                g.instance('IOE • suspended trough',(u,y0,z0))
    for u,y0 in [(362.343,228.84),(372.193,230.586),(381.462,230.314),(366.476,221.141),(381.7,220.555)]:
        area('IOE • entrance',(u,y0,3.254),559,6.927,5.481,color=(1,.922,.849))
    for u,y0 in [(357.124,212.179),(365.476,213.621),(372.545,216.901),(372.301,223.967),(382.685,213.681),(381.206,226.107)]:
        area('IOE • concourse',(u,y0,7.062),626,6.824,5.925,color=(1,.935,.881))
    # Western plaza on a raised soffit. Ramp to the ground grid, with two stairs alongside.
    flat('Entrance terrace',354.41,205.264,389.648,209.136,L4,.381,'ioeClay')
    for a,d in ((354.365,359.271),(362.028,389.563)):
        b('Plaza plinth',(a+d)*.5,207.194,L4*.5,d-a,3.829,L4,'concreteFine')
    for i in range(25):
        y=197.471+i*.313
        flat('Plaza steps',359.24,y,362.053,y+.315,.117+(i+1)*.1517,.131+(i+1)*.1517,'step')
    for u in (359.31,362.008):rail((u,197.461,.092),(u,205.315,L4),.995,'ioeGunmetal')
    for i in range(67):
        y=179.842+i*.38
        flat('Inclined approach',363.119,y,367.376,y+.382,.074+(i+1)*(L4-.074)/67,.094+(i+1)*(L4-.074)/67,'ioeClay')
    for u in (363.144,367.342):rail((u,179.842,.085),(u,205.301,L4),1.,'ioeGunmetal')
    for a,d in [(354.482,359.216),(362.042,363.156),(367.375,389.612)]:rail((a,205.342,L4),(d,205.342,L4),.969,'ioeGunmetal',1.445,True)
    camera(64,'20 Bedford Way • evening entrance',(386.12,251.34,2.24),(368.047,233.712,8.191),23)
    camera(65,'Lasdun • split-level hall',(369.701,232.704,1.732),(373.19,223.046,2.691),22)
    camera(68,'Concrete stair • western spur',(365.046,162.678,3.665),(395.118,193.904,10.651),27)
    route('20 Bedford Way • reception, Level 4 and Newsam Library',
          [(x,242.886,1.678),(x,236.545,1.693),(x,231.507,1.682),(x,228.312,1.745),
           (x,224.645,3.632),(x,223.016,3.632),(x,219.351,5.533),(x,216.371,5.531),
           (367.41,212.173,5.531),(358.787,212.173,5.531),(351.703,212.173,5.531),
           (343.228,212.173,5.531),(333.425,212.173,5.531),(329.502,212.173,5.531)])
def pyramid(cx,cy,z,w,d,h):
    # Four clear triangular slopes set into an actual opening in the roof slab.
    apex=(cx,cy,z+h)
    corners=[(cx+s*w/2,cy+t*d/2,z) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for a,c in zip(corners,corners[1:]+corners[:1]):
        g.mesh('Pyramid daylight',[a,c,apex],[(0,1,2)],'clearPane')
        beam('Hip rib',a,apex,.058,'ioeBronze')
        beam('Bronze curb',a,c,.103,'ioeGunmetal')
        for j in range(1,6):
            q=j/6
            def blend(v,v1,t):return tuple((1-t)*i+t*k for i,k in zip(v,v1))
            beam('Ridge',blend(a,c,q),apex,.024,'ioeGunmetal')
            if j%2==0:beam('Glazing bar',blend(a,apex,q),blend(c,apex,q),.028,'ioeBronze')
def library_floor(z,t,holes,mat):
    # Axis-aligned panels assembled around open wells, no hidden overhead face.
    last=297.092
    for x,y,X,Y in holes:
        flat('Slab',last,197.415,x,215.145,z,t,mat)
        flat('Slab',x,197.415,X,y,z,t,mat)
        flat('Slab',x,Y,X,215.145,z,t,mat)
        last=X
    flat('Slab',last,197.415,351.699,215.145,z,t,mat)
def ioe_library():
    edu('05 • Newsam • three-level library')
    floors=(.064,L4,7.696)
    # Unobstructed long gallery in the three-storey Newsam library.
    for j,z in enumerate(floors):
        void=[] if j==0 else [(319.344,201.331,330.134,210.722)]
        library_floor(z,.276,void,'carpetBlue' if j else 'carpetGrey')
        if j>0:
            for u in (319.344,330.134):
                for ya,yb in [(201.325,202.854),(205.475,206.959),(209.58,210.755)]:
                    rail_wood((u,ya,z),(u,yb,z))
            for v in (201.335,210.704):rail_wood((319.363,v,z),(330.132,v,z))
            for u in (319.344,330.134):
                for y0,y1 in ((201.334,202.85),(205.48,206.964),(209.58,210.744)):
                    b('Concrete gallery band',u,(y0+y1)/2,z-.314,.179,y1-y0,.629,'concreteFine')
            for v in (201.338,210.701):b('Concrete gallery band',324.747,v,z-.316,10.794,.189,.634,'concreteFine')
        # Interior colonnade, bookshelves, lamps, catalogue and work tables.
        for u in (299.871,306.126,312.351,318.508,330.881,337.112,343.345,349.624):
            for v in (200.392,210.712):
                disc('Circular library pier',u,v,z+1.876,.221,3.797,'concreteFine')
                disc('Column collar',u,v,z+3.425,.327,.156,'concreteFine')
        for i,x in enumerate((299.265,301.509,303.75,305.97,308.174,310.375,312.543,314.738,
                              334.739,336.982,339.19,341.402,343.638,345.864,348.127)):
            if j==1 and i in (0,3,7,8,9,13,14):continue
            if j==0 and i>8:continue
            if j==2 and i<5:continue
            stack(x,206.294,z,4,i+j,axis=True,label='+%03d'%(100*j+11*i+3))
        for x in (300.81,304.59,308.412,312.321,316.037,320.17,324.021,327.942,332.054,336.127,340.032,343.884,347.752):
            fitted_table(x,198.499,z,3.178,.861,'oakLight',True)
            for q in (-1,0,1):
                g.instance('IOE • shell chair',(x+q*1.052,199.305,z+.009),R.uniform(-.09,.089))
            if j!=2:g.instance('Institute • desk still life',(x+.904,198.501,z+.773),pi)
            if j==0:g.instance('Institute • library catalogue terminal',(x-.663,198.489,z+.773),pi)
        if j!=1:
            for i,x in enumerate((300.712,304.753,308.797,312.799,316.814,320.807,324.772,
                                  328.845,332.891,336.894,340.941,344.997,348.981)):
                fitted_table(x,213.906,z,2.886,.821,'oakLight',True)
                for q in (-1,1):g.instance('IoA • curved study chair',(x+q*.683,213.203,z+.009),pi)
                if i%2==0:g.instance('Institute • desk still life',(x,213.88,z+.769))
        for x in (299.45,302.69,305.946,309.136,312.448,315.768,318.965,322.149,325.411,328.579,331.813,335.008,338.195,341.407,344.626,347.888,350.286):
            for y in (199.306,202.384,205.579,208.75,212.631):
                if j<2 and 319<x<330.4 and 201<y<211:continue
                if j==2 and any(abs(x-k)<3.949 and abs(y-205.96)<3.72 for k in (306.53,324.721,342.88)):continue
                g.instance('IOE • suspended trough',(x,y,z+(3.544 if j!=0 else 3.571)))
    # Landings on opposite sides. The two flights are independent objects and share the intermediate slab.
    edu_steps(319.292,204.164,330.184,204.164,floors[0],floors[1],2.565,1.922,24,'carpetBlue')
    edu_steps(330.184,208.267,319.292,208.267,floors[1],floors[2],2.565,1.922,24,'carpetBlue')
    # The west side of the middle level and east side of the top level have no stair.
    for za,x0,ya in [(L4,319.345,204.164),(L4,319.345,208.267),(floors[2],330.128,204.164),(floors[2],330.128,208.267),(floors[2],319.345,204.164)]:
        rail_wood((x0,ya-1.304,za),(x0,ya+1.304,za))
    # Reception desk and historic index cabinets.
    b('Issue desk',345.978,209.565,L4+.484,6.043,1.096,.944,'oakLight')
    b('Desk edge',345.978,209.565,L4+.988,6.139,1.202,.095,'oakMid',.011)
    for x in (344.085,346.942):g.instance('Institute • library catalogue terminal',(x,209.736,L4+1.036))
    g.instance('Institute • trailing ivy',(348.29,209.657,L4+1.036))
    b('Library sign',345.867,210.127,L4+.568,4.761,.046,.49,'archiveIndigo')
    sign('IOE   Library      /      Help Point',(345.87,210.155,L4+.568),.196,'inkwhite',pi)
    for k in range(4):
        x=334.664+k*1.721
        b('Self-service desk',x,214.021,L4+.467,1.02,.766,.934,'plasterWhite')
        b('Self-service cover',x,214.001,L4+.972,1.085,.819,.083,'concreteFine')
        g.instance('Institute • library catalogue terminal',(x,214.025,L4+1.014))
    for iy in range(5):
        for ix in range(9):
            b('Card drawer',324.277+ix*.243,211.963,.359+iy*.166,.231,.506,.154,'oakMid')
            b('Card pull',324.277+ix*.243,211.703,.359+iy*.166,.124,.025,.042,'brass')
    b('Catalogue cabinet',325.248,212.035,.703,2.293,.592,1.114,'oakDark')
    g.instance('Institute • trailing ivy',(325.218,211.986,1.263))
    edu('06 • Light wells, bronze and glass')
    top=11.675
    holes=[(x-3.915,202.372,x+3.915,209.57) for x in (306.53,324.721,342.88)]
    library_floor(top,.325,holes,'plasterWhite')
    for u in (306.53,324.721,342.88):pyramid(u,205.969,top,7.83,7.198,2.509)
    for j in range(3):
        z=floors[j]
        clear_y(297.094,351.684,197.419,z,3.591,38)
        b('Library strip',(297.094+351.684)/2,197.342,z+.274,54.71,.32,.549,'concreteFine')
        b('Library strip',(297.094+351.684)/2,197.342,z+3.556,54.71,.32,.437,'ioeGunmetal')
    b('Upstand',324.434,215.219,5.898,54.733,.296,11.778,'wallIvory')
    b('Ninth return',297.101,206.26,5.886,.171,17.876,11.738,'wallIvory')
    b('Library east return',351.709,203.575,5.774,.173,12.353,11.528,'concreteFine')
    b('Library upper return',351.709,212.411,9.55,.143,5.467,4.031,'wallIvory')
    b('Library lower return',351.709,212.411,1.936,.143,5.467,3.871,'concreteFine')
    for s in (-1,1):
        y=212.178+1.306*s
        b('Library entrance',351.733,y,L4+1.55,.223,.149,3.1,'oakMid')
        b('Library side light',351.715,y+s*.778,L4+1.715,.032,1.429,3.453,'clearPane')
    b('Door fascia',351.736,212.178,L4+3.187,.252,5.793,.838,'ioeInk')
    sign('IOE   Library',(351.866,212.16,L4+3.13),.341,'inkwhite',pi/2)
    for j in range(3):
        for i,u in enumerate((302.14,311.858,320.975,328.921,337.892,347.161)):
            for v in (202.75,211.4):
                if j<2 and i in (2,3) and v<210:continue
                z=floors[j]+3.186
                area('Newsam • %s'%j,(u,v,z),493 if i not in (2,3) else 407,7.25,5.933,color=(.935,.954,1.0))
    for u in (316.495,327.64,336.557):
        b('Directional panel',u,214.977,L4+1.767,2.194,.176,1.003,'archiveIndigo')
        sign('Level 4',(u,214.88,L4+1.771),.321)
    # Isolated study booths and index stacks beside the main open stair.
    for j in range(4):
        x=334.628+j*2.773
        fitted_table(x,204.797,.065,2.542,.774,'oakLight',True)
        for q in (-1,1):
            g.instance('IoA • curved study chair',(x+q*.651,205.469,.073),0)
            g.instance('Institute • library catalogue terminal',(x+q*.651,204.804,.837),pi)
        for q in (-1,0,1):b('Yellow carrel wing',x+1.247*q,204.797,1.114,.036,.802,.574,'ioeAmber')
        b('Carrel back',x,204.397,1.12,2.549,.048,.594,'ioeAmber')
    camera(66,'Newsam • open stair',(331.945,209.243,5.574),(324.92,206.388,5.982),19.5)
    camera(67,'Newsam • glazed pyramids',(317.482,209.598,9.38),(325.15,205.674,9.528),19)
    route('Newsam • three-level study stair',
          [(315.803,202.558,1.685),(317.911,204.164,1.686),(319.299,204.164,1.779),
           (323.751,204.164,3.637),(325.712,204.164,3.637),(330.187,204.164,5.529),
           (331.643,204.164,5.534),(331.643,208.267,5.534),(330.18,208.267,5.626),
           (325.712,208.267,7.48),(323.751,208.267,7.488),(319.292,208.267,9.324),
           (317.67,208.267,9.324),(317.67,211.47,9.324),(323.752,211.74,9.324)])
def ioe_build():
    ways={w['id']:w for w in json.loads((HERE/'geo/ways.json').read_text()) if w['id'] in EXCLUDE}
    ioe_spine(ways)
    edu_foyer()
    ioe_library()
