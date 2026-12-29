"""Rain pause · original low-impact, independently hideable architectural entourage.
Coordinates are authored for the current return flights and court furniture.
Intended scale is the mid-ground. These static figures are not character rigs.
"""
from math import cos,sin,pi,hypot
from random import Random
from geo import group,box,beam,mesh,sphere,cyl,instance,prototype
from portico import path_tube,rings_mesh
T=pi*2
PALETTE=dict(
    wool='303443',bluejean='3d4a5a',washed='626f80',cream='dfd5c4',raspberry='812848',
    auburn='6d3928',oat='c3aa85',london='20262b',umber='302421',ebony='19181b',
    mustard='b07d42',olive='535e4e',forest='294443',oxblood='682a31',cotton='a6a7a5',
    terra='a9533d',slipper='d4cbb9',felt='846960',hairGold='a88254',parka='374564',
    warm01='d69d78',warm02='a96e51',warm03='704535',warm04='dfad90',lashes='312829',
    sole='343336',rainlining='3c424b',blush='945d4e',puffer='454a58',satchel='6c4c39')

def loft(n,m,rows,res=14,crinkle=0,phase=0):
    rings=[]
    for j,(x,y,z,w,d) in enumerate(rows):
        row=[]
        for k in range(res):
            a=T*k/res
            t=1+crinkle*(.58*cos(7*a+.7*j+phase)+.26*sin(5*a-.63*j-.1*phase)+.36*sin(3*a+1.07*phase))
            row.append((x+w*t*cos(a),y+d*t*sin(a),z))
        rings.append(row)
    rings_mesh(n,rings,m)

def oval(p,r,m,n=10,st=6):sphere('Contour',p,r,m,n,st)
def tube(name,m,data,n=9):path_tube(name,[p[:3] for p in data],[p[3] for p in data],m,n)
def lerp(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))
def stripe(a,b,m,r=.006):beam('Binding',a,b,r,m,6)
def footwear(x,y,z,shoe,rng):
    foot=[(x,y-.051,z,.057,.127),(x,y-.052,z+.008,.059,.13),(x,y-.056,z+.027,.060,.131),(x,y-.051,z+.038,.056,.124)]
    loft('Rubber sole','slipper' if shoe!='cream' else 'sole',foot,14)
    loft('Sneaker',shoe,[(x,y-.052,z+.026,.057,.129),(x,y-.063,z+.049,.057,.12),(x,y-.03,z+.077,.052,.09),(x,y+.002,z+.109,.044,.066),(x,y+.011,z+.126,.044,.055)],14,.02)
    for j in range(3):
        stripe((x-.032,y-.111+.012*j,z+.066+.006*j),(x+.032,y-.103+.011*j,z+.069+.006*j),'slipper',.002)

def umbrella():
    x=.216;y=-.233;z=2.116
    tube('Bent grip','satchel',[(x-.058,y,1.127,.013),(x-.057,y,1.097,.013),(x-.044,y,1.081,.013),(x-.018,y,1.081,.013),(x,y,1.102,.013),(x,y,1.211,.013)])
    stripe((x,y,1.18),(x,y,z+.046),'sole',.006)
    for j in range(10):
        ps=[];fs=[]
        for k in range(7):
            u=.016+.984*k/6
            for i in range(6):
                a=T*(j+i/5)/10
                r=u*.551*(1-.042*sin(i*pi/5)*u)
                ps.append((x+r*cos(a),y+r*sin(a),z-.247*u**1.7+.033*u*sin(i*pi/5)))
                if i*k:
                    a0=k*6+i
                    fs.append((a0-7,a0-1,a0,a0-6))
            if k:stripe(ps[-12],ps[-6],'rainlining',.0033)
        mesh('Canopy',ps,fs,'wool' if j%3 else 'parka',True)
    cyl('Umbrella ferrule',(x,y,z+.022),.017,.043,'london',10)

def head(cx,cy,z,pose,rng,skin,hair,style):
    # Face and coiffure share a local orientation. Downward pitch on phone users.
    yaw=(.16 if pose=='chat' else -.18 if pose=='listen' else .03)+rng.uniform(-.09,.09)
    pitch=-.31 if pose in ('phone','reading') else -.08
    def p(x,y,w):
        d=y*cos(pitch)+w*sin(pitch)
        return (cx+cos(yaw)*x-sin(yaw)*d,cy+sin(yaw)*x+cos(yaw)*d,z+w*cos(pitch)-y*sin(pitch))
    def headrow(a,b,c,d,e): return (*p(a,b,c),d,e)
    loft('Head',skin,[headrow(0,y,k,w,d) for k,y,w,d in ((-.114,-.045,.023,.037),(-.098,-.032,.044,.056),(-.072,-.021,.061,.069),(-.039,-.002,.071,.084),(-.019,.001,.076,.088),(.029,.004,.079,.086),(.067,.011,.073,.082),(.099,.015,.061,.065),(.116,.011,.025,.041))],14)
    for r in (-1,1):
        oval(p(r*.074,.002,-.022),(.012,.012,.022),skin,8,5)
        stripe(p(r*.014,-.083,.003),p(r*.05,-.071,.007),'lashes',.0032)
        oval(p(r*.03,-.078,-.009),(.011,.005,.004),'lashes',7,4)
        if style in (1,4):oval(p(r*.078,-.001,-.047),.005,'brass',7,4)
    oval(p(0,-.086,-.029),(.012,.017,.015),skin,8,5)
    stripe(p(-.016,-.087,-.065),p(.016,-.087,-.064),'blush',.0028)
    # Cap follows hairline in the front and extends to collar behind the ears.
    rs=[]
    for j in range(8):
        row=[]
        for i in range(18):
            a=T*i/18
            t=.031+j/7*(1.74+.73*sin(a)+.13*sin(3*a+.3))
            w=.096*(1+.035*sin(a*4+j/3))
            row.append(p(w*sin(t)*cos(a),.009+.108*sin(t)*sin(a),.139*cos(t)))
        rs.append(row[::-1])
    rings_mesh('Crown',rs,hair,True)
    if style==1:
        oval(p(.005,.099,.075),(.065,.061,.054),hair)
        for s in (-1,1): tube('Fringe',hair,[(*p(s*.059,-.049,.095),.015),(*p(s*.073,-.053,.031),.011),(*p(s*.069,-.05,-.081),.003)],6)
    if style in (2,4):
        for j in range(21):
            a=pi*(j-2.9)/14
            ex=.089*cos(a);ey=.083*sin(a)
            w=rng.uniform(.016,.029)
            tube('Tresses',hair,[(*p(ex*.75,ey*.7,.074),w),(*p(ex,ey,-.012),w),(*p(ex*1.032,ey+.011,-.101),w*.94),(*p(ex*1.21+.017*sin(j),ey-.006,-.156),w*.73),(*p(ex*1.36+.019*cos(j),ey-.041,-rng.uniform(.21,.315)),.006)],7)
    elif style==3:
        for j in range(25):
            a=j*T/25;h=rng.uniform(.008,.093)
            oval(p(.077*cos(a),.075*sin(a)+.02,h),(.025,.029,.032),hair,7,5)
    else:
        for j in range(6):
            oval(p(.021*j-.052,-.052,.079+rng.uniform(-.011,.016)),(.025,.033,.029),hair,7,4)

def figure(variant,pose,coat,pants,skin,hair,style,pack=True):
    rng=Random(713+variant)
    seat=pose in ('reading','steps','discuss')
    female=style in (1,2,4)
    fit=.9 if female else 1
    shift=-.853 if seat else 0
    torso=-.056 if seat else 0
    shoe=rng.choice(('cream','slipper','wool','london'))
    for r in (-1,1):
        x=.105*r
        if seat:
            ankle=.174*r
            y=-.479-.011*r
            z=-.33
            knee=(.151*r,-.409,.121)
            hip=(x,.01,.097)
        else:
            y=r*rng.uniform(.086,.153) if pose in ('cross','umbrella') else .037*r
            z=.0
            ankle=x+r*(.04 if pose=='listen' else .026)
            knee=(x+r*.016,y*.48-.03,.498)
            hip=(x*.83,.006,.914)
        footwear(ankle,y,z,shoe,rng)
        foot=(ankle,y,z+.088)
        jj=[(*lerp(foot,knee,t),rad*fit) for t,rad in ((-.012,.052),(.03,.057),(.058,.055),(.080,.063),(.112,.057),(.21,.064),(.38,.070),(.54,.074),(.70,.070),(.78,.073),(.85,.065),(.93,.074),(1,.072))]
        jj += [(*lerp(knee,hip,t),rad*fit) for t,rad in ((.076,.074),(.12,.082),(.148,.078),(.30,.083),(.63,.083),(.91,.081),(1.065,.077))]
        tube('Relaxed trousers',pants,jj,12)
        if seat:oval((x,.012,.116),(.094,.139,.117),pants)
        else:
            knee2=(knee[0],knee[1]-.048,knee[2]+.04)
            stripe((knee2[0]-.027,knee2[1],knee2[2]),(knee2[0]+.027,knee2[1]+.009,knee2[2]-.020),pants,.007)
    # Jacket volume and lightly irregular folds, shoulder slope, storm flap, cuffs.
    def upper(x,y,z):return (x*fit,y+torso*(z-.90)/.56,z+shift)
    r0=.914 if seat else .83 if coat not in ('olive','cream') else .708
    rows=[(r0,.224,.182),(r0+.032,.221,.18),(.956,.217,.155),(.98,.205,.139),(1.012,.202,.134),(1.04,.186,.126),(1.14,.172,.112),(1.211,.187,.125),(1.27,.192,.137),(1.341,.205,.139),(1.409,.223,.114),(1.439,.209,.107),(1.476,.134,.086),(1.485,.072,.068)]
    loft('Weatherproof jacket',coat,[(*upper(0,.004,z),rx*fit,ry) for z,rx,ry in rows],20,.053,variant)
    for (z1,rx,ry),(z2,v,w) in zip(rows,rows[1:]):
        stripe(upper(.006,-ry-.002,z1),upper(.006,-w-.002,z2),'wool',.004)
    for r in (-1,1):
        stripe(upper(.133*r,-.087,1.154),upper(.095*r,-.116,1.05),'london',.004)
    loft('Neck',skin,[(*upper(0,0,1.427),.052,.05),(*upper(0,-.008,1.568),.051,.051)],12)
    if variant%3!=1:
        scarf=['oat','oxblood','cotton','cream','parka','london'][variant%6]
        loft('Folded scarf',scarf,[(*upper(0,-.004,z),w,d) for z,w,d in ((1.395,.072,.10),(1.443,.097,.111),(1.47,.114,.121),(1.513,.098,.094),(1.538,.078,.079))],18,.085,variant)
        if variant%2==0:
            tube('Scarf fringe',scarf,[(*upper(-.046,-.082,1.477),.042),(*upper(-.052,-.124,1.387),.04),(*upper(-.055,-.147,1.276),.035),(*upper(-.079,-.131,1.174),.033)],7)
    else:oval(upper(0,.101,1.386),(.168,.089,.123),coat)
    head(*upper(0,-.046 if seat or pose=='phone' else -.014,1.64),pose,rng,skin,hair,style)
    for r in (-1,1):
        shoulder=upper(.194*r,.005,1.391)
        elbow=upper(.257*r,.012,1.118)
        wrist=upper(.256*r,-.054,.887)
        if pose in ('chat','discuss') and r==1:
            elbow=upper(.261*r,-.096,1.155);wrist=upper(.372*r,-.313,1.261)
        elif pose in ('phone','reading'):
            elbow=upper(.206*r,-.146,1.141);wrist=upper(.072*r,-.341,1.231)
        elif seat:
            elbow=upper(.247*r,-.186,1.136);wrist=upper(.139*r,-.414,1.083)
        elif pose=='umbrella' and r==1:
            elbow=(.293,-.043,1.119);wrist=(.212,-.208,1.204)
        elif pose=='listen' or (pose=='chat' and r<0):
            elbow=upper(.245*r,.033,1.149);wrist=upper(.157*r,-.083,1.016)
        elif pose=='cross':
            elbow=upper(.238*r,-.08*r,1.149);wrist=upper(.246*r,-.14*r-.064,.897)
        aa=[(*lerp(shoulder,elbow,t),rr*fit) for t,rr in ((-.11,.039),(-.042,.068),(.093,.079),(.365,.073),(.641,.064),(.767,.069),(.839,.061),(.921,.068),(1,.062))]
        aa+=[(*lerp(elbow,wrist,t),rr*fit) for t,rr in ((.113,.066),(.178,.058),(.292,.061),(.65,.055),(.803,.05),(.842,.053),(.89,.047),(.94,.044),(1,.043))]
        tube('Jacket sleeves',coat,aa,11)
        tip=lerp(elbow,wrist,1.181)
        tube('Hands',skin,[(*lerp(elbow,wrist,.969),.025),(*tip,.032),(*lerp(elbow,wrist,1.335),.021)],9)
        oval((tip[0]-r*.019,tip[1]-.015,tip[2]),(.014,.019,.026),skin,7,4)
    if pose in ('phone','reading'):
        box('Phone',upper(0,-.387,1.261),(.086,.014,.157),'ebony',rot=(.56,0,0),bevel=.004)
    if pack and not seat:
        m=('satchel','london','forest','wool')[variant%4]
        loft('Backpack',m,[(0,.175,z,w,d) for z,w,d in ((.889,.10,.04),(.911,.137,.079),(.974,.157,.093),(1.204,.163,.091),(1.315,.135,.075),(1.36,.091,.048),(1.369,.066,.038))],14,.035)
        loft('Pocket',m,[(0,.25,.939,.103,.03),(0,.254,1.028,.127,.047),(0,.25,1.123,.125,.039),(0,.237,1.164,.095,.027)],12)
        for r in (-1,1):
            tube('Shoulder sling',m,[(r*.085,.196,1.335,.021),(*upper(r*.139,.045,1.461),.022),(*upper(r*.139,-.049,1.461),.022),(*upper(r*.144,-.107,1.349),.021),(*upper(r*.147,-.099,1.218),.02),(*upper(r*.190,-.043,1.104),.018),(*upper(r*.206,.057,1.043),.017),(r*.134,.152,.923,.017)],7)
        stripe((-.119,.288,1.11),(.119,.288,1.11),'sole',.004)
        box('Luggage tab',(0,.291,1.044),(.049,.009,.032),'oat')
    if pose=='umbrella':umbrella()

def build(draft=False):
    if draft:return
    # Ground is z=0. Seated origins sit on a specific nosing 0.11m inside the tread.
    placements=[
        ('Upper flight',-3.88,-5.24+.28*8+.11,2.805+.165*9,.12,1.0,'steps','raspberry','wool','warm03','ebony',3,False),
        ('Upper flight',-3.16,-5.24+.28*8+.11,2.805+.165*9,-.14,1.00,'discuss','cream','bluejean','warm02','umber',1,False),
        ('Upper flight',-2.16,-5.24+.28*4+.11,2.805+.165*5,-.04,1.0,'reading','forest','washed','warm04','auburn',0,False),
        ('Peristyle',-5.58,1.47,5.445,.15,.975,'phone','mustard','london','warm01','umber',2,True),
        ('Peristyle',7.69,2.43,5.445,-.97,1.04,'listen','wool','cotton','warm03','ebony',3,True),
        ('Courtyard',-8.49,-15.92,.003,1.81,1.02,'chat','olive','london','warm02','ebony',0,True),
        ('Courtyard',-7.29,-15.27,.003,-1.16,.94,'listen','terra','bluejean','warm04','hairGold',4,False),
        ('Courtyard',-13.15,-18.23,.003,-1.46,1.01,'umbrella','wool','washed','warm03','ebony',1,True),
        ('Courtyard',15.81,-14.15,.003,.61,1.032,'cross','puffer','bluejean','warm01','umber',0,True),
        ('Courtyard',21.64,-26.47,.003,-2.57,.934,'cross','cream','wool','warm02','ebony',2,True),
        ('Courtyard',-18.27,-43.65,.003,-.63,.982,'phone','parka','wool','warm04','auburn',2,True),
        ('Courtyard',8.46,-44.69,.003,2.56,1.067,'cross','oxblood','london','warm02','ebony',3,True),
    ]
    for i,(where,x,y,z,rot,sc,*args) in enumerate(placements):
        group('10 Life / '+where)
        n='Figure %02d · %s'%(i+1,args[0])
        with prototype(n):figure(i,*args)
        instance(n,(x,y,z),rot,(sc,sc,sc))
