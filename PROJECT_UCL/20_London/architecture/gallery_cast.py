"""A small plaster workshop. Shape studies only, no scans or texture reprojections.
Construct bodies along curved axes, with elliptical sections and a separate drape.
The principal plaster group is viewed from the east toward the portico.
"""
from gallery_common import *
from math import sqrt
M='glCast'
def cross(p,q):return p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]
def unit(p):
    h=sqrt(sum(x*x for x in p)) or 1.
    return tuple(x/h for x in p)
def cord(f,pts,m=M,n=10,reference=(0,1,0),name='Plaster'):
    # Elliptical rings perpendicular to the centre-line, with a consistent normal.
    V=[];F=[]
    for j,p in enumerate(pts):
        u=pts[min(j+1,len(pts)-1)];v=pts[max(0,j-1)]
        tangent=unit([u[i]-v[i]for i in range(3)])
        a=unit(cross(tangent,reference))
        if a==(0.,0.,0.):a=unit(cross(tangent,(1.,0.,0.)))
        b=cross(tangent,a)
        for i in range(n):
            theta=tau*i/n
            V.append(f.p(*(p[k]+a[k]*p[3]*cos(theta)+b[k]*p[-1]*sin(theta) for k in range(3))))
            if j:F.append(((j-1)*n+i,(j-1)*n+(i+1)%n,j*n+(i+1)%n,j*n+i))
    F.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(len(pts)-1),n*len(pts)))])
    g.mesh(name,V,F,m,True)
def face(q,s=1,m=M,locks=True):
    def k(seq):return [tuple(s*t for t in p)for p in seq]
    cord(q,k([(0,-.045,-.166,.037,.032),(0,-.043,-.141,.073,.061),(0,-.018,-.101,.099,.092),(0,-.006,-.037,.112,.108),(0,0,.029,.116,.112),(0,.015,.082,.111,.112),(0,.022,.134,.084,.077),(0,.024,.154,.041,.036)]),m,16)
    cord(q,k([(0,-.133,-.068,.018,.009),(0,-.131,-.054,.027,.021),(0,-.126,-.031,.017,.023),(0,-.108,.019,.012,.005)]),m,8)
    for a in(-1,1):
        q.ball('Eye',a*.044*s,-.105*s,-.009*s,(.021*s,.009*s,.011*s),m,8,4)
        q.ball('Eye socket',a*.048*s,-.105*s,.011*s,(.044*s,.011*s,.012*s),m,8,4)
        q.ball('Ear',a*.115*s,.008*s,-.031*s,(.014*s,.023*s,.041*s),m,8,5)
        q.ball('Zygoma',a*.056*s,-.083*s,-.051*s,(.043*s,.019*s,.037*s),m,8,4)
    q.ball('Lip',0,-.111*s,-.091*s,(.039*s,.013*s,.008*s),m,8,4)
    q.ball('Lip',0,-.112*s,-.106*s,(.034*s,.011*s,.009*s),m,8,4)
    if locks:
        for i in range(17):
            a=tau*i/17
            x=.128*cos(a);y=.116*sin(a)
            chord=[]
            for j in range(8):
                u=a+.321*j/8;r=.017+.104*sin(j*.278)
                chord.append(k([(r*cos(u),r*sin(u)+.016,.157-.241*j/8-.122*min(0,sin(a)),.031 if j<7 else .018)])[0])
            cord(q,chord,m,6)
        for i in range(13):
            a=tau*i/13
            q.ball('Lock',.121*s*cos(a),.117*s*sin(a)+.027*s,(.021-.037*sin(a))*s,(.037*s,.036*s,.039*s),m,8,5)
def hand(q,s=1,m=M,high=False):
    q.ball('Palm',0,0,0,(.054,.036,.077),m,9,6)
    for i in range(4):
        a=i*.026-.039
        q.path('Fingers',[(a,.0,.031*s),(a-.008,-.017,.078*s),(a-.018,-.046,(.127-.006*abs(1-i))*s)],.011,m,6)
    q.path('Thumb',[(-.032,0,-.012*s),(-.073,-.026,.031*s),(-.066,-.057,.068*s)],.016,m,6)
def wing(q,s):
    # Kept close to the back. Each outer vane turns around a separate midrib.
    for i in range(13):
        t=i/12
        a=.121+.317*t
        pts=[]
        for j in range(7):
            u=j/6
            x=s*(.142+.057*t+u*(.22+.106*t)+.046*sin(pi*u))
            y=.118+u*(.371+.094*t)
            z=1.883+.113*t+u*(.511*t-.731)+.214*sin(pi*u)
            pts.append((x,y,z,(.029+.038*sin(pi*u))*(1-.988*u**5),.013+.012*sin(pi*u)))
        cord(q,pts,M,7,(1,0,0),'Feather')
        q.path('Vane',[(x+.011*s,y-.027,z+.014)for x,y,z,_,_ in pts],.006,M,4)
def figure():
    g.group('62 Wilkins / 02 Flaxman / Cast group')
    # World-facing west wall is seen beyond the figure in Survey of London, figure 39.
    q=Room(0,Y,pi+.755,F+.804)
    for z,r,h,c in ((.002,.597,.127,'glBone'),(.079,.573,.046,M),(.113,.557,.031,M)):
        q.col('Plaster socle',0,0,z,r,h,c,48)
    # Folded reclining base, modelled in the round beneath the main draped figure.
    cord(q,[(-.496,.017,.231,.041),(-.363,.009,.233,.158,.176),(-.206,-.014,.181,.187,.188),(.078,-.024,.241,.121,.127),(.286,-.014,.278,.187,.179),(.429,.021,.295,.171,.169),(.484,.054,.33,.081,.068)],M,14)
    face(q.at(.538,-.003,1.306,.357),.912)
    for s in(-1,1):
        cord(q,[(-.317,.122*s,.248,.112),(-.497,.18*s,.323,.113),(-.653,.244*s,.453,.082),(-.734,.228*s,.487,.076),(-.807,.239*s,.418,.073),(-.91,.198*s,.232,.046),(-.95,.216*s,.206,.043)],M,9)
        cord(q,[(.331,.146*s,.337,.103),(.152,.246*s,.433,.081),(-.048,.226*s,.435,.062),(-.06,.219*s,.568,.054),(-.151,.202*s,.764,.036)],M,9)
        q.ball('Foot',-.943,.214*s,.173,(.103,.052,.051),M,8,5)
    for j in range(11):
        a=(j-5)*.109
        cord(q,[(-.478,.072,.342+a*.08,.032),(-.458+a*.17,-.119,.409,.045),(-.337+a*.279,-.225,.283,.019),(-.497+a*.452,-.291,.156,.029)],M,6)
    # Two weight-bearing feet, knee and calf sections with taper at the ankle.
    for s in(-1,1):
        x=s*.284;y=-.103*s;h=.47 if s<0 else .496
        q.ball('Ankle',x,y,h+.061,(.069,.066,.082),M,8,5)
        q.ball('Foot',x+.027*s,y-.061,h,(.083,.143,.052),M,11,6)
        for i in range(5):q.ball('Toe',x+(i-1)*.024*s,y-.187,h-.008,(.016,.035,.017),M,6,4)
        k=(-.241 if s<0 else .206)
        cord(q,[(x,y,h+.039,.042),(x,y,.698,.062),(x-.041*s,y-.031,.822,.097,.106),(k,-.188,.942,.088,.096),(k,-.216,1.017,.099,.105),(k*.97,-.133,1.129,.137,.119),(.136*s,-.056,1.363,.163,.151),(.069*s,0,1.464,.119)],M,13)
    cord(q,[(0,0,1.21,.16,.14),(.023,0,1.354,.205,.166),(.052,.002,1.499,.171,.131),(.074,-.007,1.665,.189,.144),(.055,-.027,1.809,.243,.155),(.061,-.039,1.892,.225,.145),(.066,-.026,1.942,.107,.088),(.09,-.018,2.083,.081)],M,16)
    face(q.at(.113,-.041,.229,2.139),1.123)
    for s in(-1,1):wing(q,s)
    # Raised left arm and the sweeping return of the other hand.
    cord(q,[(-.107,-.029,1.838,.118),(-.195,-.041,1.944,.104),(-.246,-.092,2.106,.094),(-.281,-.083,2.274,.063),(-.316,-.059,2.366,.071),(-.331,-.066,2.531,.051),(-.371,-.051,2.68,.044)],M,12)
    hand(q.at(-.372,-.046,.614,2.698),1)
    cord(q,[(.218,-.038,1.842,.122),(.31,-.087,1.763,.096),(.366,-.158,1.645,.086),(.418,-.217,1.57,.073),(.341,-.234,1.664,.071),(.139,-.243,1.85,.041)],M,12)
    hand(q.at(.104,-.243,1.278,1.873),1)
    # A cinched tunic with different vertical pleat profiles and layered hem.
    n=80;V=[];F0=[]
    for j,(h,x,w,d,t) in enumerate(((1.028,.061,.338,.274,.081),(1.071,.079,.372,.265,.061),(1.22,.058,.301,.253,.039),(1.371,.013,.226,.177,.017),(1.498,.063,.199,.154,.0),(1.555,.069,.195,.147,.021),(1.771,.068,.241,.171,.011),(1.878,.049,.253,.158,.056))):
        for i in range(n):
            a=tau*i/n
            b=a-(1.87-h)*.33
            r=.018*sin(13*a+.44*h)+.009*cos(6*a+.16)
            V.append(q.p(x+(w+r)*cos(b),-.048+(d+r)*sin(b),h+t*(sin(3*a)+.416*cos(6*a))))
            if j:F0.append(((j-1)*n+i,(j-1)*n+(i+1)%n,j*n+(i+1)%n,j*n+i))
    g.mesh('Draped tunic',V,F0,'glCast',True)
    for j in range(6):
        cord(q,[(.251,-.102,1.924-.044*j,.022),(.183,-.174,1.871-.047*j,.029),(-.016,-.213,1.78-.034*j,.029),(-.149,-.163,1.721-.031*j,.023)],M,6)
    # Fine continuous line of the plaster study; no detachable elements.
    q.rod('Composition',(-.381,-.073,2.733),(.476,-.249,.481),.012,M,8)
def relief(f,w,h,seed,mono=False):
    # Classical motifs in low relief. The compositions vary bay by bay.
    R=Random(seed)
    c=1 if mono else max(2,round(2.3*w/h))
    d=min(w/(c+.784),h*.391)
    for j in range(c):
        side=1 if j<(c-1)*.5 else -1
        p=f.at((j+.5-c*.5)*w*.853/c,-.064,z=-.34*h)
        leg=.303*h;head=.626*h;sh=(j%3-1)*.041*h
        x=R.uniform(-.104,.116)*d
        for s in(-1,1):
            xx=d*R.uniform(.082,.303)*s
            p.rod('Low relief',(xx,0,0),(d*.119*s,-.014,leg),d*.082,M,7,d*.136)
            p.rod('Arm',(x+d*.154*s,0,head-.138*h),(x+d*.328*s,-.037,head+R.uniform(-.247,.047)*h),d*.058,M,6,d*.047)
        p.ball('Head',x,-.028,head+sh,(d*.145,.058,d*.174),M,8,5)
        p.ball('Body',x,-.016,.445*h+sh,(d*.234,.064,h*.144),M,8,5)
        p.ball('Hair',x-.032*d,-.016,head+sh+d*.086,(d*.161,.06,d*.119),'glRelief',7,4)
        p.b('Nose',x+side*.099*d,-.091,head-.017*h+sh,.036,.053,.051,M,.006)
        for i in range(5):
            a=(i-2)*.081*d
            p.rod('Pleat',(x+a,-.041,.429*h),(x+a*1.514+.016,-.061,.131*h+.011*i),d*.031,M,5,d*.061)
