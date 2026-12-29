"""Malet Place. A typological study of the two Egyptian and Sudanese galleries.
Cases, levels and collections are a visual interpretation. See Petrie.md."""
from campus_api import excavate,area,camera,route
from geo import sphere,group,box as b,cyl,beam,mesh,prototype,instance,label,torus
from math import sin,cos,pi,tau
from random import Random
P='30 Petrie Museum / '
BASE='10 Central Campus / Petrie Museum'
PALETTE=dict(pIron='2B2725',pFloor='965B42',pFloor2='A36549',pDark='442E23',pVen='835939',pTrim='BF9756',pBoard='8F2333',pCard='F3E6CA',pSand='D5BD98',pLime='B4A287',pRed='97472B',pOchre='BC8458',pOchre2='DFB690',pBlue='487175',pJade='5F9692',pBrown='723F2E',pChalk='EDECE4',pRed2='B45A3E',pSlate='383936',pWine='641E20',pGlass='91BDB6')
F=3.32;H=4.12;X=131.221;R=Random(178531)
def prepare():
    excavate(BASE,(119.04,-41.91,3.09,135.53,-12.12,7.54))
    excavate(BASE,(130.29,-19.65,.015,132.15,-11.98,4.8))
    excavate(BASE,(130.33,-12.65,.012,132.15,-11.01,2.79))
def omit(group,name,mat,center,size):
    x,y,z=center
    if group=='10 Central Campus / Public realm' and name in ('Street standard','Luminaire') and 130.6<x<132 and -11.28<y<-10.16:return True
    if group.startswith(BASE) and 129.64<x<132.2 and z<3.01 and y>-12:return True
    if group.startswith('10 Central Campus / Malet Place') and name.startswith('Tilia') and abs(x-130.87)<.2 and y<-10:return True
    return False
def sign(txt,x,y,z,h,col='pCard',rot=0):
    label('Engraved legend',txt,(x,y,z),h,col,(pi/2,0,pi+rot),extrude=.0015,bevel=.00017)
def staircase():
    group(P+'01 • Passage and landing')
    cyl('Street standard',(127.39,-10.713,2.985),.07,6.11,'iron',8,.042)
    sphere('Luminaire',(127.39,-10.713,6.066),(.247,.175,.074),'glow',8,5)
    b('Entry mat',(X,-12.15,.049),(1.76,1.33,.062),'pSlate')
    for s in [-1,1]:
        x=X+s*.87
        b('Rebated lining',(x,-11.596,1.39),(.138,.326,2.776),'pDark',bevel=.006)
        b('Painted stair wall',(x,-15.59,2.763),(.095,7.01,5.61),'wallIvory')
        b('Lamp rail',(x-s*.06,-15.59,4.89),(.05,6.2,.078),'opalWarm')
    b('Transom',(X,-11.38,2.93),(2.743,.16,.622),'pBoard',bevel=.013)
    sign('PETRIE MUSEUM',X,-11.291,2.997,.228)
    sign('EGYPTIAN AND SUDANESE ARCHAEOLOGY',X,-11.29,2.785,.067)
    b('Visitor board',(X+1.525,-11.55,1.581),(.74,.16,1.047),'pBoard')
    for i,t in enumerate(['UCL','THE PETRIE','MUSEUM','↑     1']):sign(t,X+1.525,-11.462,1.943-.229*i,.154 if i==0 else .092)
    for x in (X-.54,X+.54):area('Door light',(x,-12.3,2.583),28,.49)
    path=[(X,-8.28,1.63),(X,-11.61,1.68),(X,-12.77,1.7)]
    for j in range(2):
        ya=-12.82-j*3.523;z=.08+1.62*j
        for s in (-1,1):
            x=X+s*.717
            beam('Beech handrail',(x,ya+.1,z+1.02),(x,ya-2.65,z+2.64),.041,'oakDark',16)
            for i in [0,3,6,9]:
                beam('Bracket',(x+s*.12,ya-.271*i,z+1+i*.162),(x,ya-.271*i,z+1+i*.162),.018,'brass')
        area('Stair glow',(X,ya-1.389,z+3.59),65,1.25)
        b('Bulkhead',(X,ya-1.42,z+3.82),(1.674,2.923,.185),'wallIvory')
        for i in range(10):
            y=ya-.271*(i+.5);top=z+(i+1)*.162
            b('Stair',(X,y,top-.109),(1.734,.274,.218),'pSlate')
            b('Nosing',(X,y+.11,top+.001),(1.727,.047,.006),'pTrim')
        path.extend([(X,ya-.137,z+1.782),(X,ya-2.604,z+3.24)])
        if not j:
            b('Rest',(X,ya-3.117,z+1.55),(1.735,.823,.14),'pSlate')
            path.append((X,ya-3.47,z+3.24))
    for x in (X-.91,X+.91):
        b('Parapet',(x,-15.6,F+.537),(.091,6.12,1.074),'wallIvory')
        b('Oak capping',(x,-15.6,F+1.106),(.139,6.22,.08),'oakDark',bevel=.005)
    return path
def vessel_prototypes():
    shapes=[
        [(0,.02),(.30,.02),(.42,.29),(.48,.68),(.41,.87),(.28,.94),(.31,1),(.26,1),(.22,.94),(.34,.86),(.41,.7),(.30,.26),(.0,.11)],
        [(0,0),(.19,0),(.26,.04),(.35,.52),(.31,.73),(.16,.84),(.14,.94),(.19,.96),(.19,1),(.108,1),(.1,.846),(.19,.78),(.0,.68)],
        [(0,0),(.35,0),(.59,.11),(.83,.388),(.86,.516),(.79,.519),(.756,.409),(.55,.164),(.34,.09),(0,.073)],
        [(0,0),(.17,0),(.3,.4),(.31,.8),(.26,.97),(.29,1),(.21,.996),(.224,.754),(.0,.61)]]
    for i in range(20):
        with prototype('Petrie • shape %d'%i):
            p=shapes[i%4];n=14;mat=['pRed','pSand','pOchre','pJade','pBrown','pOchre2','pRed2','pSlate','pLime','pRed2'][i//2]
            for j,((r,z),(s,h)) in enumerate(zip(p,p[1:])):
                v=[(m*cos(tau*k/n),m*sin(tau*k/n),a) for m,a in ((max(.002,r),z),(max(.002,s),h)) for k in range(n)]
                mesh('Earthenware',v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],'pIron' if i in (0,4,5,8) and j in (4,5) else mat,True)
            if i%4==1:
                for z in [.47,.5,.65]:torus('Painted band',(0,0,z),.342-(z-.5)*.185,.013,'pDark' if i!=13 else 'pBlue',14,4)
def cabinet(x,y,z,w,angle,code,stones=False,low=False):
    def pos(dx,dy,dz):return (x+dx*cos(angle)-dy*sin(angle),y+dx*sin(angle)+dy*cos(angle),z+dz)
    def bx(name,u,v,h,a,d,c,m,bv=0):b(name,pos(u,v,h),(a,d,c),m,angle,bv)
    h=1.18 if low else 2.39;num=2 if low else 5;deep=.60 if low else .50
    bx('Drawers',0,0,.212,w,deep,.424,'pDark',.009)
    bx('Back',0,-deep/2+.021,h*.5,w,.04,h,'pSand' if not stones else 'pLime')
    bx('Shadow box',0,0,h-.079,w+.027,deep+.039,.15,'pIron',.006)
    bx('Lighting channel',0,.154,h-.165,w-.07,.065,.026,'opalWarm')
    bx('Case glass',0,deep/2,h/2+.137,w-.051,.005,h-.505,'clearPane')
    for i in (-1,1):
        for d in (-1,1):bx('Sash',i*(w/2-.022),d*deep/2,h*.5,.039,.046,h,'pIron',.002)
        bx('End pane',i*(w/2-.024),0,h*.5,.007,deep,h-.045,'clearPane')
        bx('Drawer',i*w/4,deep*.5,.23,w/2-.05,.03,.275,'pVen',.004)
        bx('Pull',i*w/4,deep*.5+.03,.257,.117,.04,.019,'pTrim')
    sign(code,*pos(0,deep/2+.028,h-.077),.079,'pCard',angle)
    for j in range(num):
        dh=(h-.603)/num;d=.428+j*dh
        bx('Glass shelf',0,0,d,w-.051,deep-.03,.014,'pCard' if low else 'clearPane')
        bx('Rim',0,deep/2-.011,d,w,.015,.021,'pTrim')
        count=R.randint(3,5) if stones else R.randint(4,6)
        for i in range(count):
            u=(i+.5-count*.5)*(w-.12)/count
            sc=R.uniform(.13,min(dh*.899,(w-.16)/count*.942))
            k=R.randrange(20)
            if k%4==2:sc*=.61
            if not stones and (j+i)%3==0:sc*=.884
            if stones:
                a=R.uniform(-.04,.04);wid=(w-.17)/count*.82
                bx('Carved fragment',u,-.041,d+sc*.49,wid,.113,sc,'pSand' if (j+i)%2 else 'pCard',.015)
                for g in range(3):
                    bx('Register',u,.016,d+sc*(.21+.23*g),wid*.82,.003,.006,'pOchre')
                for g in range(6):
                    bx('Ink',u+wid*(g-2.5)*.126,.016,d+sc*(.34+a+.218*(g%2)),.012,.004,.021,'pBrown' if g%2 else 'pBlue')
            else:instance('Petrie • shape %d'%k,pos(u,-.04,d+.009),R.random(),(sc,sc,sc))
            bx('Catalogue card',u,.152,d+.027,.088,.008,.043,'pChalk')
            bx('Index',u,.157,d+.031,.049,.002,.004,'pSlate')
def build():
    path=staircase();vessel_prototypes()
    group(P+'02 • Lamps and galleries')
    def floor(x,u,y,v,z):
        b('Floor structure',((x+u)/2,(v+y)/2,z-.123),(u-x,v-y,.239),'pFloor')
        n=round((u-x)/.152)
        for i in range(n):
            b('Teak strip',(x+(u-x)*(i+.5)/n,(v+y)/2,z-.006),((u-x)/n-.002,v-y,.012),R.choice(['pFloor','pFloor','pFloor2']))
    floor(119.04,126.96,-41.91,-12.12,H)
    floor(126.96,130.302,-41.91,-12.12,F)
    floor(132.14,135.53,-41.91,-12.12,F)
    floor(130.302,132.14,-41.91,-19.046,F)
    for x in (119.1,135.456):
        b('Outer lining',(x,-27.016,5.341),(.117,29.756,4.392),'wallIvory')
    for y,d in [(-12.187,.13),(-41.834,.141)]:
        b('Return',(127.282,y,5.341),(16.49,d,4.392),'wallIvory')
    for y,d in [(-16.673,9.041),(-33.246,17.26)]:
        b('Spine',(127.,y,5.368),(.177,d,4.328),'wallIvory')
    b('Ceiling',(127.29,-27,7.476),(16.46,29.76,.123),'plasterWhite')
    for j in range(8):
        y=-14.-3.69*j
        b('Beam',(127.29,y,7.253),(16.425,.176,.327),'plasterWhite')
        for x in [121.307,124.535,129.61,133.4]:
            for dy in [-.52,.52]:cyl('Drop',(x,y+dy,7.098),.008,.606,'pSlate',6)
            b('Reflector',(x,y,6.782),(.241,2.656,.098),'plasterWhite',bevel=.008)
            b('Fluorescent',(x,y,6.717),(.174,2.56,.036),'opalGlow')
            area('Archive',(x,y,6.693),154 if x<127 else 181,1.12,2.7,color=(1,.928,.85))
    for i in range(5):
        b('Half flight',(128.2-.273*(i+.5),-22.906,F+.16*i+.08),(.274,3.425,.16),'pDark')
        b('Brass strip',(128.176-.273*i,-22.906,F+.16*(i+1)+.002),(.04,3.425,.004),'pTrim')
    for y in (-21.29,-24.49):
        beam('Rail',(128.34,y,4.32),(126.795,y,5.18),.04,'pTrim',16)
        for i in [0,2,4]:cyl('Stanchion',(128.04-.273*i,y,F+.16*(i+1)+.5),.023,1.,'pIron')
    group(P+'03 • Museum shop')
    b('Shop counter',(133.654,-21.362,F+.479),(3.183,.598,.936),'pBoard',bevel=.014)
    b('Countertop',(133.654,-21.362,F+.973),(3.314,.68,.077),'oakDark',bevel=.012)
    sign('THE PETRIE MUSEUM',133.654,-21.054,F+.626,.173)
    sign('UNIVERSITY COLLEGE LONDON',133.654,-21.054,F+.303,.074)
    b('Display',(134.407,-21.341,F+1.26),(.63,.09,.427),'pIron',bevel=.009)
    for i in range(3):
        for j in range(5):
            b('Catalogue',(132.368+i*.292,-21.332,F+1.025+j*.022),(.247,.27,.019),'pCard' if j%2 else ('pRed','pBlue','pJade')[i],R.random()*.084)
    for i in range(5):
        y=-13.537-i*1.331
        cabinet(135.14,y,F,1.289,pi/2,'M   %02d'%(i+1))
    group(P+'04 • Pottery')
    for j in range(11):
        y=-25.132-j*1.497
        for i,x in enumerate([127.384,135.122]):
            cabinet(x,y,F,1.477,(-1+2*i)*pi/2,'P C    %02d'%(j+2+11*i))
    for j in range(6):
        for s in [-1,1]:
            cabinet(131.229+.317*s,-28.126-j*1.695,F,1.682,-pi/2*s,'P C    %02d'%(24+j+(s+1)*3),low=True)
    group(P+'05 • Inscriptions')
    for j in range(16):
        y=-13.35-j*1.752
        cabinet(119.48,y,H,1.732,-pi/2,'I C     %02d'%(j+1),stones=True)
        if j not in [4,5,6]:
            cabinet(126.627,y,H,1.732,pi/2,('W E C    %02d'%j if j>6 else 'Q     %02d'%(j+1)))
    for j in range(8):
        for s in [-1,1]:
            cabinet(122.93+.304*s,-26.4-1.752*j,H,1.712,-s*pi/2,'CASE    '+chr(65+j+(s+1)*4),stones=(j%4==0))
    for i in range(3):cabinet(120.42+1.683*i,-41.48,H,1.65,0,'I C     %02d'%(i+17),True)
    for x,z,t in [(131.28,F,'P O T T E R Y'),(123.085,H,'I N S C R I P T I O N S')]:
        b('Panel',(x,-41.738,z+2.65),(5.86,.072,.561),'pBoard')
        sign(t,x,-41.688,z+2.657,.175)
    camera(33,'Petrie • from Malet Place',(128.736,-5.629,1.648),(131.22,-11.765,2.122),29)
    camera(34,'Petrie • the long cases',(129.57,-24.776,5.034),(129.681,-33.266,4.765),24)
    camera(35,'Petrie • inscriptions',(124.24,-22.6,5.756),(121.42,-31.91,5.323),26)
    camera(36,'Petrie • earthenware',(129.212,-27.37,4.802),(127.25,-29.022,4.592),42)
    path.extend([(X,-19.25,F+1.62),(X,-22.03,F+1.62),(130.67,-23.85,F+1.62),(129.66,-25.75,F+1.62),(129.121,-36.08,F+1.62)])
    route('Petrie • Malet Place to pottery cases',path)
    route('Petrie • pottery to inscriptions',[(129.221,-32,F+1.62),(129.221,-23.7,F+1.62),(128.62,-22.9,F+1.62),(128.21,-22.9,F+1.65),(126.864,-22.9,H+1.62),(124.51,-22.9,H+1.62),(121.835,-23.446,H+1.62),(121.08,-24.827,H+1.62),(121.08,-32.257,H+1.62)])
