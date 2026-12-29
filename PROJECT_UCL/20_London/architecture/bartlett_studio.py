"""Working objects. The displays are invented student projects, not replicas.
The paired desks follow published post-occupancy photographs of 22 Gordon St.
A small family of reusable assets limits RAM even with real three-dimensional models.
"""
from bartlett_parts import *

def chair(f,m):
    for j in (-1,1):
        f.bar((.2*j,-.218,.019),(.182*j,-.149,.451),.029,.036,m,'Powder coated frame')
        f.bar((.2*j,.222,.019),(.182*j,.148,.447),.029,.036,m,'Powder coated frame')
        f.bar((.184*j,.138,.428),(.182*j,.239,.804),.031,.028,m,'Bent back')
        f.b(.2*j,0,.016,.031,.466,.032,m,'Sled',r=.005)
    f.b(0,0,.451,.436,.407,.037,m,'Stacking chair seat',r=.006)
    f.b(0,.231,.746,.422,.028,.188,m,'Pressed back',r=.006)
    for j in (-1,1):f.b(0,.213,.746,.41,.018,.015,m,'Stiffened rim')

def atelier(f,light=False):
    # Repeating 1.48 m module. Desks run down Y either side of the work wall.
    for j in (-1,1):
        f.b(.393*j,0,.744,.774,1.478,.037,'btPly','Birch ply worktop',r=.003)
        f.b(.783*j,0,.738,.006,1.477,.012,'oakMid','Exposed ply edge')
        f.b(.393*j,-.715,.023,.741,.042,.041,'btMill','Sledge foot')
        for k in (0.13,0.717):
            f.bar((j*k,-.715,.045),(j*(k-.048),-.715,.73),.045,.04,'btMill','Blackened trestle')
        for k in (.018,.742):f.b(j*k,0,.685,.039,1.478,.075,'btMill','Bearer')
        f.b(.022*j,0,1.18,.035,1.398,.708,'btCork','Working pinboard')
        f.b(.14*j,0,1.551,.278,1.478,.036,'btPly','Materials shelf')
        f.b(.14*j,0,2.049,.278,1.478,.033,'btPly','Project shelf')
        for x in (.012,.276):
            f.c(j*x,-.713,1.802 if x>.25 else 1.539,.014,1.038 if x>.25 else 1.542,'brushedMetal','Upright',8)
            for k in (1.529,2.028,2.316):
                f.rod((j*x,-.74,k),(j*x,.74,k),.013,'brushedMetal','Scaffold tube')
                if not light:f.c(j*x,-.713,k,.023,.049,'brushedMetal','Coupling',8)
    for k in [1.53,2.028,2.316]:f.rod((-.285,-.713,k),(.285,-.713,k),.016,'brushedMetal','Rung')
    if not light:
        for j in (-1,1):
            f.b(.206*j,0,1.502,.047,1.249,.029,'opalWarm','Task lighting')
            f.b(.123*j,.615,.823,.04,.198,.072,'btDull','Power socket')
            for p in (-1,1):
                f.rod((j*.139,.615+.041*p,.824),(j*.152,.615+.041*p,.824),.014,'black','Outlet',8)
def booklet(f,m,x,y,z,w=.192,d=.258,h=.027,a=0):
    q=f.sub(x,y,z,a)
    for i in (0,h):q.b(0,0,i+.001,w,d,.0022,m,'Board cover')
    q.b(0,0,.001+h/2,w-.007,d-.007,h-.002,'btSnow','Paper')
    q.b(-w/2+.001,0,.001+h/2,.004,d,h,m,'Spine')
    q.b(.016,0,h+.0024,w*.38,d*.21,.00052,'btCream','Title')

def drawing(f,n=0):
    # Drawn in the XZ plane, facing out. A1 prints at 1:1, sketches at 1:2.
    r=Random(6173+n)
    f.b(0,0,0,.56,.003,.397,'btSnow','A2 sheet')
    f.b(.181,-.0022,-.168,.154,.001,.007,'btMill','Title block')
    for j in (-1,1):f.b(.237*j,-.003,.183,.043,.001,.011,'btTape','Drafting tape',a=j*.03)
    for j in range(11):
        x=r.uniform(-.217,.218);z=r.uniform(-.112,.118)
        if n%3==0:
            f.b(x,-.0023,z,r.uniform(.018,.085),.0013,r.uniform(.032,.079),r.choice(['btMill','btGBand','btSand','btMarble']),'Site massing')
        elif n%3==1:
            f.bar((x,-.0025,z),(x+.035,-.0026,z+.029),.001,.002,'btGlaze','Axonometric')
            f.b(x+.035,-.0027,z+.048,.0018,.001,.036,'btDull','Axonometric')
            f.b(x+.008,-.0027,z+.066,.056,.0012,.0018,'btDull','Axonometric')
        else:
            f.b(x,-.0025,z,.003,.001,.079,'btDull','Plan')
            f.b(x+.031,-.0025,z-.039,.065,.001,.0026,'btDull','Plan')
    for j in range(5):
        f.b(-.195,-.0023,-.154-.004*j,.112-r.random()*.022,.001,.0015,'btDull','Annotation')

def model(f,n=0):
    """A 480 × 330 mm display model. Massing, folds, canopy or stepped housing."""
    r=Random(2167+n);f.b(0,0,.009,.482,.334,.018,'btSnow','Foamboard site',r=.002)
    if n==0:
        for i in range(5):
            f.b(-.129+i*.018,.015,.022+i*.007,.21+.013*i,.281-i*.019,.007,'btCard','Terrain')
        for i in range(5):
            for j in range(3):
                x=.041+.039*i;y=-.092+.093*j
                h=r.uniform(.028,.096)
                f.b(x,y,.018+h/2,.036,.058,h,r.choice(('btSnow','btSnow','btPly')),'Mews')
        f.b(-.089,.004,.112,.176,.118,.008,'btMarble','Slab')
        for j in (-1,1):
            f.b(-.091+.066*j,0,.092,.013,.11,.083,'btSnow','Pier')
        for j in range(6):
            f.b(-.157+.026*j,.004,.161,.004,.116,.088,'btSnow','Veil',a=.24)
        f.b(-.089,.004,.209,.169,.118,.008,'btMarble','Canopy')
    elif n==1:
        for i in range(13):
            a=-.19+i*.0315;b=.026*sin(i*.41)
            f.bar((a,-.112,.022),(a+b,-.027,.209+b),.006,.005,'btSienna','Glulam')
            f.bar((a+b,-.027,.209+b),(a,.112,.022),.006,.005,'btSienna','Glulam')
            if i%3==0:f.bar((a,-.089,.067),(a,.08,.067),.003,.003,'btMill','Tie')
        for v in (-1,1):f.b(0,v*.124,.033,.419,.019,.026,'btCard','Seat wall')
    elif n==2:
        for i in range(9):
            q=f.sub(.039*sin(i*.7),0,.051+i*.022,i*.153)
            q.b(0,0,0,.202,.132,.004,'btSnow','Tapered tower')
            q.b(0,0,-.014,.061,.077,.023,'btCard','Lift core')
            for j in (-1,1):q.b(.063*j,.04,-.012,.004,.004,.023,'btMill','Post')
        f.b(-.155,.021,.043,.104,.239,.051,'btCard','Neighbouring block')
    else:
        for i in range(8):
            x=i*.047-.166;z=.035+.115*(cos(i*.52))**2
            f.b(x,.061,.018+z*.5,.046,.149,z,'btSnow','Terrace')
            for j in range(2):
                f.b(x,-.015,.028+j*.014,.026,.003,.007,'btMill','Window')
            f.b(x,-.09,.025,.039,.081,.012,'btCork','Urban garden')

def work(f,n):
    # Local origin is the pinboard, X+ towards chair. Avoid the shared centre-line.
    r=Random(17185+n)
    f.place('GS • drawing %d'%(n%3),.043,-.278,1.168,pi/2)
    f.place('GS • drawing %d'%((n+1)%3),.043,.217,1.199,pi/2,(.65,.72,.77))
    for i in range(3):
        f.b(.55,-.28,.7637+i*.00077,.32,.401,.001,'btSnow','Trace',a=r.uniform(-.165,.165))
    f.b(.534,-.286,.7664,.142,.23,.0007,'btFlagstone','Plate')
    f.b(.52,-.339,.767,.102,.1,.0008,'btMill','Ink')
    for i in range(3):
        f.rod((.621,-.184+i*.013,.772),(.673,-.022+i*.013,.772),.004,r.choice(('btSun','btRed','black')),'Pencil',6)
    if n%3==0:
        f.b(.396,.285,.772,.42,.49,.009,'btCut','Cutting mat')
        for i in range(12):f.b(.38,.081+.032*i,.777,.352,.0015,.0006,'btWillow','Cutting grid')
        f.place('GS • maquette %d'%(n%4),.35,.311,.779,-pi/2,(.82,.84,.84))
    if n%3==1:
        f.b(.46,.23,.777,.27,.359,.024,'btDull','Laptop',r=.004)
        f.b(.503,.23,.79,.116,.316,.006,'black','Keyboard')
        f.b(.592,.23,.79,.055,.113,.006,'brushedMetal','Trackpad')
        f.bar((.326,.23,.779),(.262,.23,.997),.353,.016,'btDull','Screen case')
        f.bar((.331,.23,.796),(.276,.23,.982),.318,.018,'screenBlue','Workspace')
        for i in range(4):f.b(.467+i*.023,.23,.794,.018,.295,.002,'btDull','Keyboard')
        f.c(.15,-.44,.83,.045,.126,'btSnow','Cup')
        f.c(.15,-.44,.893,.04,.002,'btCheck','Tea')
    if n%3==2:
        f.b(.417,.263,.779,.301,.464,.026,'btCard','Portfolio')
        for i in range(3):
            f.rod((.383+i*.043,.058,.816),(.38+i*.041,.482,.816),.023,'btSnow','Rolled plan',12)
            f.rod((.383+i*.043,.055,.816),(.383+i*.043,.057,.816),.018,'btTan','Hollow',12)
        f.b(.151,-.115,.85,.126,.124,.171,'btCork','Tools')
        for j in range(9):
            f.rod((.153,-.105,.903),(.169+r.uniform(-.063,.063),-.124+r.uniform(-.06,.06),r.uniform(1.,1.14)),.006,r.choice(('btMill','btSienna','btSun')),'Scale rules')
    for j in range(n%3+1):booklet(f,['btSalmon','btIndigo','btMaroon'][j],.148,-.433,1.57+j*.031,h=.028,a=.075*j)
    if n%2:f.place('GS • maquette %d'%((n+1)%4),.146,.238,1.571,pi/2,(.71,.64,.71))
    for j in range(n%4+2):f.b(.147,-.025-.038*j,2.164,.174,.034,.193,r.choice(('btCard','btCork','btSnow','btIndigo')),'Material box')

def table(f):
    # Public display trestles based on the entrance-gallery photograph.
    f.b(0,0,1.003,1.45,.578,.028,'btMill','Table')
    for i in (-1,1):
        for j in (-1,1):
            f.bar((i*.525,j*.309,.01),(i*.499,j*.13,.993),.024,.027,'btSmoke','Folding leg')
            f.bar((-i*.527,j*.285,.051),(i*.519,-j*.155,.927),.011,.015,'btSmoke','Trestle')
        f.b(.491*i,0,.974,.043,.504,.029,'btDull','Rail')

def prototypes():
    f=Frame()
    for i in range(4):
        with g.prototype('GS • maquette %d'%i):model(f,i)
    for i in range(3):
        with g.prototype('GS • drawing %d'%i):drawing(f,i)
    for i in range(6):
        with g.prototype('GS • work %d'%i):work(f,i)
    for i,m in enumerate(('btRed','btMill','btSeat','btCream')):
        with g.prototype('GS • chair %d'%i):chair(f,m)
    for light in (False,True):
        with g.prototype('GS • studio' if not light else 'GS • studio distant'):atelier(f,light)
    with g.prototype('GS • trestle'):table(f)
    with g.prototype('GS • downlight'):
        f.c(0,0,-.065,.055,.131,'btMill','Pendant fitting',12)
        f.c(0,0,-.187,.167,.126,'btMill','Shade',16,.053)
        f.c(0,0,-.252,.148,.008,'opalWarm','Shade reflector',16)
        f.c(0,0,-.149,.119,.019,'btGBand','Shade detail',16)
    with g.prototype('GS • meeting desk'):
        f.b(0,0,.744,1.486,.691,.041,'btPly','Table',r=.003)
        for j in (-1,1):
            for k in (-1,1):
                f.c(.65*j,.267*k,.357,.022,.716,'btMill','Tube leg',8)
            f.b(0,.267*j,.692,1.369,.029,.068,'btMill','Desk brace')

def desks(f,n=3,seed=0,fine=True,chairs=True):
    """Place a run of double desks along Y. Caller supplies a centre-line frame."""
    r=Random(1182+seed)
    for i in range(n):
        y=(i+.5-n/2)*1.48
        f.place('GS • studio' if fine else 'GS • studio distant',0,y)
        for j in (-1,1):
            if chairs and (fine or r.random()>.39):
                f.place('GS • chair %d'%r.choice((0,0,1,2,3)),j*r.uniform(.955,1.09),y+r.uniform(-.209,.208),0,-j*pi/2+r.uniform(-.26,.26))
            if fine and r.random()>.18:f.place('GS • work %s'%r.randrange(6),0,y,0,0 if j==1 else pi)
    for x in (-.28,.28):f.c(x,n*.74-.024,1.812,.016,1.016,'brushedMetal','Last post')
    for j in (-1,1):f.b(.405*j,n*.74-.033,.377,.064,.049,.71,'btMill','End leg')
