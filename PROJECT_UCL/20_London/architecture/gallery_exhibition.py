"""G17, G18, G06 and G07. Recess-to-recess depths follow the August 2026
UCL Estates dimensions. Exhibition graphics are original illustrative studies.
"""
from gallery_common import *
from gallery_timeline import portico,folio
from gallery_ground import entrance
from math import exp
ZONE='62 Wilkins / 09 Flexible rooms / '
DOOR=14.744
ROOMS=(('G17','Yellow Room',-21.35,14.21,'glMaple'),('G18','Haldane Room',-39.876,13.879,'glWarmTimber'),
       ('G06','Rajani Room',21.352,13.907,'glBlue'),('G07','Blue Room',39.786,14.091,'glLake'))
def poster(f,k,w,title):
    rng=Random(5316+k)
    m=('glInk','glUCL','glInk','glCoffin')[k%4]
    f.b('Gallery panel',0,-.071,2.111,w,.224,2.314,m,.013)
    f.b('Hanging rail',0,-.044,.884,w-.142,.178,.128,'glCoffin')
    f.b('Shadow edge',0,-.185,.893,w,.049,.032,'glBone')
    f.b('Header',0,-.162,3.309,w,.084,.119,'glInk')
    f.b('White LED',0,-.214,3.234,w-.064,.068,.024,'glStrip')
    n=max(2,round(w/1.571));d=(w-.257)/n
    for i in range(n):
        p=f.at((i+.5-n*.5)*d,-.211)
        t=(k+i)%4
        year=(1826,1849,1878,1893,1907,1946,1954,1961,1971,1995,2012,2019,2026)[(k*2+i)%13]
        if i==0:
            p.b('History',0,-.011,2.232,d*.886,.036,1.765,'glUCL')
            p.txt('UCL',.151*d,-.04,2.854,.128,'glLatex')
            p.txt(str(year),0,-.044,2.439,.363,'glPaper')
            p.txt(title,0,-.046,2.107,.087,'glPaper')
            for j in range(9):
                a=rng.uniform(.413,.766)*d
                p.b('Printed text',-.371*d+a*.5,-.036,1.956-.05*j,a,.007,.014,'glPaper')
        else:
            p.b('Section',0,0,2.07,d-.016,.018,1.945,('glBone','glWine','glGrey','glPaper')[t])
            col='glInk' if t in(0,3) else 'glPaper'
            p.txt(str(year),0,-.022,2.821,.171,col)
            for j in range(8):
                a=rng.uniform(.391,.823)*d
                p.b('Text',-.403*d+a*.5,-.017,1.591-j*.042,a,.011,.013,col)
            if not t:portico(p.at(0,-.016,z=2.194),d*.881,.753)
            elif t==1:folio(p.at(0,-.037,z=2.171),d*.758,.744,k+i)
            elif t==2:
                for j in range(7):
                    q=p.at(d*(j-3)*.111,-.061,z=2.057)
                    h=.127*sin(j*.93)
                    q.b('Group portrait',0,0,h,.125,.038,.51,'glCoffin'if j%2 else'glWalnut')
                    q.rod('Face',(0,-.016,h+.33),(0,-.052,h+.33),.073,'glParchment',9)
                    q.b('Band',0,-.063,h+.423,.154,.027,.044,'glCoffin')
            else:
                for j in range(8):
                    p.b('Band',.012*sin(j),-.027,1.811+.111*j,d*(.487+.168*sin(j*1.723)),.023,.089,'glBlue' if j%2 else 'glLake')
    f.light('Timeline | wash',0,-.93,2.986,23.,w-.437,.489,(0,-.11,1.807))
def colourfield(q):
    # Point artwork at the turn to the end hall. Three coplanar inks use
    # disjoint triangles, leaving the main body as a single geometry batch.
    q.b('Frame',0,-.103,2.145,4.439,.299,3.145,'glCoffin',.017)
    q.b('Digital artwork',0,-.268,2.151,4.216,.027,2.911,'glBlue')
    rng=Random(1851)
    for j,m in enumerate(('glGilt','glBone','glAsh','glPaper','glStone','glMaple','glStrip','glLavender')):
        vs=[];fs=[]
        for i in range(294):
            x=rng.uniform(-2.081,2.081);z=rng.gauss(.312*x+.39*sin(2.61*x+j*.377),.448)
            if abs(z)>1.394:continue
            r=rng.uniform(.006,.035)
            h=len(vs);fs.append((h,h+1,h+2))
            for a in range(3):
                b=a*tau/3+i
                vs.append(q.p(x+r*cos(b),-.283-.0008*j,2.151+z+r*sin(b)))
        g.mesh('Exhibition pixels',vs,fs,m)
def telephone(q):
    # Interactive oral history station, two handsets with coiled leads.
    q.b('Foot',0,0,.059,1.174,.489,.122,'glInk',.017)
    q.b('Post',0,0,1.22,1.108,.148,2.322,'glUCL')
    q.txt('Time Telephone',0,-.082,2.127,.134)
    q.txt('UCL   /   200',0,-.085,1.918,.069)
    q.b('Stripe',0,-.082,.571,1.097,.022,.063,'glGilt')
    for s in(-1,1):
        f=q.at(s*.292,-.128)
        f.b('Console',0,.0,1.341,.479,.083,.83,'glPaper')
        f.b('Keypad',.064,-.081,1.244,.21,.052,.397,'glBlue')
        for i in range(3):
            for j in range(4):f.b('Button',.064+(i-1)*.059,-.117,1.13+j*.079,.042,.017,.061,'glParchment',.003)
        f.b('Handset',-.117,-.136,1.342,.047,.05,.384,'glInk',.009)
        for j in(-1,1):f.rod('Receiver',(-.117,-.176,1.34+j*.182),(-.117,-.066,1.34+j*.182),.068,'glInk',9)
        f.path('Coiled cord',[(-.117+.188*i/39+.009*cos(3.11*i),-.126+.014*sin(i*2.616),1.14-.366*sin(i*pi/39))for i in range(40)],.009,'glInk',5)
def room(code,name,x,w,m):
    g.group(ZONE+code+' • '+name)
    f=Room(x,DOOR,pi,G)
    u=w*.5;d=7.622
    f.wall(-u,u,0,0,4.313,'glCove',[(0,1.893,3.416)],.238)
    entrance(f,1.887,2.417,'','glWalnut')
    f.b('Head',0,0,2.904,1.926,.131,.953,'glWalnut')
    for i in(-.387,.387):screen(f,i,-.069,2.911,.758,.383,3,1,'glWax','glass')
    for s in(-1,1):
        q=f.at(s*u,d*.5,-s*T)
        q.b('Side',0,0,2.163,d,.191,4.331,'glCove')
        q.b('Skirting',0,-.114,.112,d,.081,.229,'glStone')
        q.b('Panelling',0,-.121,1.773,d*.913,.152,3.097,m)
        for j in range(21):q.b('Vertical seam',(j-10)*.306,-.202,1.768,.011,.013,3.036,'glWalnut')
        if s<0:
            q.b('Display',0,-.241,1.946,2.541,.193,1.489,'glInk',.019)
            q.b('Welcome',0,-.346,1.946,2.417,.049,1.356,'glUCL')
            q.txt('UCL',.713,-.378,2.298,.234)
            q.txt(name,0,-.382,1.863,.163,'glLatex')
            q.txt('WILKINS    /    '+code,0,-.381,1.608,.091,'glParchment')
            podium(q,1.972,-1.212,.0,'glInk')
        elif code=='G06':poster(q.at(0,-.203),1,6.119,'UCL   200')
        else:portico(q.at(0,-.257,z=1.833),3.726,1.633)
        f.b('Vault',s*(u-.169),.5*d,3.896,.247,d,.783,'glCove')
    f.b('Rear wall',0,d,2.151,w,.206,4.308,'glCove')
    f.b('Skirting',0,d-.128,.09,w,.09,.176,'glStone')
    for i in range(4):
        xx=(i-1.5)*w/4
        q=f.at(xx,d-.227)
        old.glazing(angle(q),1.853,G+.417,G+2.546,.926,'glCove',True)
        radiator(q.at(0,-.129),0,1.84,.286)
        for s in(-1,1):
            for j in range(6):
                q.col('Drape',s*(1.107+j*.068),-.198+.034*cos(j*3.04),1.916,.054,3.514,m,7)
        f.b('Baffle',xx,3.879,4.131,3.192,6.682,.206,'glLatex',.024)
        for s in(-1,1):strip(f,xx+s*.904,3.879,4.035,.058,5.846,'glStrip')
        f.light('Event room | baffle',xx,3.896,3.911,64.,2.983,4.411)
        q.light('Event room | window',0,-.459,2.411,107.,1.989,2.48,(0,-3.38,.872),(.778,.864,1.))
    for s in(-1,1):
        f.b('Dado',s*(u+1.12)*.5,-.147,.221,u-1.207,.151,.454,'glBone')
        f.b('Dado',s*(u+1.12)*.5,.143,.221,u-1.207,.136,.454,'glBone')
        p=f.at(s*(u+1.288)*.5,-.123)
        k=int(code[1:])+int(s)
        poster(p,k,u-1.706,'Two Centuries Here')
    old.arch(angle(f),1.047,G+2.586,G,.173,'glCoffin',.319,.162,rise=.851)
    board(f,0,-.184,3.657,2.273,.224,code+'    '+name,.119,'glInk')
    if code=='G18':
        # Chairs face the screen at the end of the room.
        for i in range(8):
            for j in range(8):
                if i in(3,4)and j<2:continue
                f.ins('W · chair 2',(i-3.5)*1.149,.923+j*.692+(1.073 if j>3 else 0),.014,T)
    elif code=='G06':
        for i in range(3):
            x=(i-1)*3.861
            f.ins('W · seminar table',x,5.369)
            for s in(-1,1):f.ins('W · chair 2',x+s*.461,6.111,.014,pi)
        for s in(-1,1):
            f.ins('W · seminar table',s*3.972,3.25,.014,T)
            f.ins('W · chair 2',s*4.698,3.349,.014,s*T)
        telephone(f.at(2.644,.479,pi))
    elif code=='G17':
        for x in (-3.657,0,3.697):
            for y in ((2.14,5.519) if x!=0 else (4.553,)):
                f.col('Base',x,y,.079,.317,.066,'glGrey',16)
                f.col('Post',x,y,.576,.049,.997,J,9)
                f.col('Round table',x,y,1.095,.51,.07,'glPaper',28)
                for s in(-1,1):f.col('Glass',x+s*.149,y,1.212,.034,.151,'clearPane',9)
    else:
        for x in(-3.577,3.577):
            for j in range(2):
                f.ins('W · seminar table',x,3.669+j*.829)
                for s in(-1,1):f.ins('W · chair 2',x+s*.429,2.929+2.301*j,.014,pi*j)
def suite(s):
    for code,name,x,w,m in ROOMS:
        if (x>0)==(s>0):room(code,name,x,w,m)
    g.group(ZONE+('North'if s<0 else 'South')+' • exhibition')
    f=Room(s*30.692,DOOR,pi,G)
    f.b('Link',0,0,2.157,4.927,.24,4.328,'glCove')
    poster(f,0,4.379,'UCL   /   200')
    f.b('Threshold',s*17.105,.0,2.135,1.578,.246,4.314,'glCove')
    t=Room(s*46.703,19.538,-s*T,G)
    # The end screen is flush against the hall partition. Leave a crossing
    # to Physics on the north side, to the Garden Room on the south.
    if s<0:
        t=Room(-47.194,20.291,T,G)
        colourfield(t)
    else:
        t=Room(47.229,20.197,-T,G)
        t.b('Exhibition end',0,.08,2.071,4.791,.163,4.184,'glCove')
        colourfield(t)
    f=Room(s*45.486,15.873,-s*T,G)
    f.b('Information stand',0,0,.077,1.333,.587,.128,'glGrey')
    f.b('Post',0,0,.947,.094,.121,1.81,'glInk')
    for i in(-1,1):
        q=f.at(i*.39,-.113,.213*i)
        q.b('Panel',0,0,1.636,.812,.057,1.324,'glUCL' if i<0 else 'glPaper')
        placard(q,0,-.057,1.629,.767,1.229,'glUCL'if i<0 else'glPaper','glPaper'if i<0 else'glInk','UCL',.116)
def views():
    for j,(code,title,x,w,m) in enumerate(ROOMS):
        q=Room(x,DOOR,pi,G)
        q.cam(707+j,title+' · '+code,(.093,1.224,1.612),(-4.333,4.176,1.367),21.323)
        dy=3.702 if j==1 else 2.107
        q.walk(title+' • from the Cloisters',[(.239,-3.941,0),(.017,-2.337,0),(0,-.697,0),(0,.786,0),(0,dy,0)])
    O.cam(814,'North Cloister · the exhibition',(-25.786,18.645,2.327),(-29.91,14.895,2.684),25.614)
    O.cam(815,'South Cloister · Japanese Garden approach',(31.187,16.726,2.261),(31.418,23.238,2.391),23.671)
    O.cam(816,'North Cloister · at the turn',(-40.172,18.174,2.347),(-46.803,19.499,2.653),23.48)
    O.cam(817,'North Cloister · terrace windows',(-32.627,16.013,2.211),(-38.291,22.523,2.342),26.029)
