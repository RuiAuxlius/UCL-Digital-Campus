"""Ramsay Hall. +u towards Whitfield Street, +v inwards from Maple Street."""
from medical_lib import *
from medical_quad import green,cycle_row
import campus_api
PRE='74 Fitzrovia / '
P=Face(31.672,-390.323,pi/2-.015402)
G=.938;F=4.215;B=-2.81
H=pi/2
def pos(u,v,h=0):return P.p(u,-v,h)
def face(u,v=0,a=0):return P.offset(u,-v,a)
def sl(u,U,v,V,z,Z,m='wallIvory',n='Partition',b=0):
    if u<U and v<V and z<Z:P.b((u+U)/2,-(v+V)/2,(z+Z)/2,U-u,V-v,Z-z,m,n,b)
def pts(q):return [fxy(P,x,-y,z) for x,y,z in q]
def shot(i,n,p,q,f=22):camera(i,n,pos(*p),pos(*q),f)
def lamp(u,v,z,p,w,d=None,aim=None,c=(1,.906,.792)):
    area('Ramsay • ceiling',pos(u,v,z),p,w,d,pos(*aim)if aim else None,c)
def lights(u,U,v,V,z,n,k,x=.613,y=.613,power=205):
    for i in range(n):
        a=u+(i+.5)*(U-u)/n
        for j in range(k):
            b=v+(j+.5)*(V-v)/k
            P.b(a,-b,z-.031,x,y,.052,'aluminiumPewter','Lamp body')
            P.b(a,-b,z-.067,x-.048,y-.048,.025,'opalFlax','Lens')
        lamp(a,(v+V)/2,z-.137,power,min((U-u)/n,2.76),max(.21,V-v-.487))
def tread(f,w,rise,z,n,d=.295,nose='iron',finish='stoneWindow'):
    """Lower edge at t=0, ascends inward."""
    for i in range(n):
        h=z+(i+1)*rise/n
        f.l(0,-d*(i+.5),z-.056,h,w,d+.002,finish,'Step')
        f.b(0,-d*i-.018,h-.014,w+.011,.064,.043,nose,'Nosing',.003)
def rails(f,w,rise,z,n,d=.295,hand='brushedMetal',k=(-1,1)):
    for s in k:
        x=s*(w/2-.071)
        for j in range(4):
            a=j/3;v=z+a*rise
            f.rod((x,-a*d*n,v-.053),(x,-a*d*n,v+1.015),.021,'iron',7)
        for h in (.177,.541,1.015):f.rod((x,.041,z+h),(x,-n*d-.041,z+rise+h),.026 if h==1.015 else .015,hand,8)
def samples():
    if not any(k[0]=='Eng · SQ • planter'for k in geo.DATA):
        from medical_quad import public_kits
        public_kits()
    f=Face(0,0)
    # Ten subtly different light wells and curtains within metal reveals.
    for i in range(9):
        with kit('RH • dormer '+str(i)):
            pane=('windowGrey','windowDorm','windowTeal','windowBed','glowRoom','windowDorm','windowBed','windowGrey','glowKitchen')[i]
            f.b(0,.034,0,1.224,.063,1.361,pane,'Bedroom glazing')
            for s in (-1,1):
                f.b(.586*s,.096,0,.076,.157,1.381,'sash','Recess')
                f.b(0,.101,.653*s,1.251,.146,.064,'rhWhite','Recess')
            f.b(0,.145,-.732,1.35,.276,.076,'stoneMaple','Sill',.003)
            f.b(-.147,.117,0,.041,.087,1.352,'sash','Casement divider')
            if i in (1,3,5,6,8):
                for j in range((i+1)%4+2):
                    x=.512-j*.073
                    f.b(x,.079,0,.078,.018,1.235,'gCanvas' if i<5 else 'rhSand','Drapery')
            if i in (0,4):
                p=f.offset(-.548,.181,-.368)
                p.b(.198,0,0,.373,.021,1.282,'windowGrey','Open light')
                relief(p,.192,.008,0,.409,1.298,'sash',.031,.035)
            elif i in (2,5,7):
                f.b(0,.129,.286,1.182,.071,.035,'sash','Meeting rail')
    with kit('RH • mesh'):
        # Fine woven screens cast shadows and preserve views through the lattice.
        for j in range(25):f.b((j-12)*.092,.008,0,.027,.012,2.699,'rhMesh','Expanded metal')
        for j in range(22):f.b(0,0,(j-10.5)*.125,2.293,.019,.026,'rhMesh','Expanded metal')
        for j in (-1,1):
            f.b(j*1.129,.029,0,.042,.069,2.723,'rhSteel','Edge')
            f.b(0,.034,j*1.328,2.282,.072,.069,'rhSteel','Rail')
    with kit('RH • barrel'):
        cyl('Planter',(0,0,.297),.412,.57,'rhGrit',16,.498)
        cyl('Earth',(0,0,.585),.472,.021,'oakEspresso',15)
        for a in (0,1,2):geo.torus('Rim',(0,0,.555+.018*a),.489,.014,'rhKerb',17,4)
        from botanic import leaf
        r=Random(831)
        for j in range(74):
            a=j*2.399;d=r.random()*.386
            leaf((d*cos(a),d*sin(a),.59),a,r.uniform(.51,1.461),r.uniform(.246,.563),.424,'leaf'+str(j%4+1),1)
    for m in ('rhLime','rhBottle','rhCoral','rhDusk','rhOcean','rhAmber','oakLight'):
        with kit('RH • chair '+m):
            for i in (-1,1):
                for j in (-1,1):f.rod((i*.182,j*.193,.032),(i*.162,j*.148,.471),.015,'brushedMetal',6)
                f.rod((i*.159,-.149,.358),(i*.158,-.226,.797),.018,'ironInk',6)
            f.b(0,0,.451,.451,.412,.048,m,'Seat',.011)
            f.b(0,-.221,.714,.446,.062,.289,m,'Back',.019)
    with kit('RH • desk'):
        for x in (-.579,.579):
            for t in (-.302,.302):f.b(x,t,.358,.054,.054,.715,'rhSteel','Tube')
        f.b(0,0,.736,1.327,.776,.048,'engBirch','Table',.011)
        f.b(0,-.309,.621,1.134,.054,.123,'rhSteel','Rail')
def windows(f,w,n,i,z,h=1.323,d=1.209,scale=1.,excepts=()):
    for j in range(n):
        if j in excepts:continue
        snap(f,'RH • dormer '+str((i*67+j*13+i*j*2)%9),w*((j+.5)/n-.5),0,z,(d/1.217,scale,h/1.356))
def rail(f,w,z,h=1.053,t=0,m='ironInk',th=.014):
    n=max(3,round(w/.125))
    for j in range(n+1):
        x=w*(j/n-.5)
        f.b(x,t,z+h*.5,th*2,.036,h,m,'Picket')
    for u in (z+.13,z+h):f.b(0,t,u,w+.024,.076,.061,m,'Rail',.004)
def roof(f,w,d,z,raised=True):
    f.b(0,-d*.5,z,w,d,.242,'lead','Felt roof')
    for s in (-1,1):
        s0=f.offset(0,-d/2+s*(d/2-.036))
        s0.b(0,0,z+.178,w,.178,.291,'stoneMaple','Parapet')
        for j in range(1+int(w/2.3)):
            u=w*(j/max(1,int(w/2.3))-.5)
            s0.rod((u,0,z),(u,0,z+1.248),.017,'rhSteel',6)
        for v in (.673,1.239):s0.b(0,0,z+v,w,.046,.043,'rhSteel','Roof rail')
    if raised:
        f.b(0,-d/2,z+1.231,w*.352,d*.634,2.437,'stockMaple','Lift housing')
        f.b(0,-d/2,z+2.266,w*.352+.167,d*.634+.174,.497,'sash','Crown')
        for i in range(3):cyl('Vent',f.p((i-1)*1.081,-d/2,z+2.703),.331,.576,'rhGalv',11)
        f.rod((-1.623,-d/2,z+1.873),(-1.623,-d/2,z+4.726),.064,'rhGalv',7)
        f.b(-1.659,-d/2,z+4.173,.294,.167,1.317,'wallIvory','Housing')

