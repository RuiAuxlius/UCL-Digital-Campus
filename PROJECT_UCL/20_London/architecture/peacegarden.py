"""The Japanese Garden, University College London.

Layer after learn. Source maps, survey limits and the two changes of datum are
in research/PeaceGarden.md. The public part of the garden has four steps and a
second route on the level ramp. The ten steps at the very end reconcile our
flat city base and the Student Centre mezzanine. They are a model adaptation.
"""
from pathlib import Path
from math import sin,cos,sqrt,pi,tau,atan2,hypot,floor,ceil,dist,radians
from random import Random
import json
import geo as g
from bartlett_parts import Frame
from learn_parts import filament,loft,replace_during
import campus_api as api

EXCLUDE=set()
ROOT=Path(__file__).resolve().parents[2]
P='86 Japanese Garden / '
OLD='10 Central Campus / Japanese Garden • ACBE roof'
LOW=.704
HIGH=1.364
SC_LEVEL=3.08
RAMP_START=34.812
RAMP_END=48.092
STEPS_START=46.587
STEPS_END=48.112
WEST=20.623
EAST=43.421
RIGHT=47.381
PX,PY=42.239,41.95
Q=Frame()
PALETTE=dict(
    pgBond='A17B53',pgClay='BC915F',pgBrown='8C694D',pgPale='C59C71',
    pgLime='968976',pgLimestone='B5A991',pgStone='C0B199',pgBuff='C8B999',pgBlond='CEBFA6',
    pgHoney='B9A57F',pgSalt='DBD2C3',pgDeck='DED7C7',pgWet='A3957B',
    pgGranite='B7B1A4',pgSpeckle='716957',pgCharcoal='383532',pgIron='3B3029',
    pgTape='D8AC37',pgBronze='755435',pgZinc='797769',pgLamp='F1D19A',pgPanel='394046',
    pgAsh='8A7967',pgSmoked='74675A',pgSilver='9F9182',pgCedar='716352',
    pgKnot='4F4136',pgSteel='66665C',pgCrack='382E25',pgVeneer='72665A',
    pgSchist='2D2A28',pgRock='45423E',pgGrey='BDB6A6',pgFlake='E2D9C7',
    pgGilt='E4B969',pgChisel='CBBE9B',pgLetter='EFDEB2',pgSide='EBE0B7',
    pgWhite='E6E8E6',pgInk='172029',pgPorcelain='E4E8E5',pgMarble='D4D2CB',
    pgFrit='99948D',pgShadow='242320',pgSteelDoor='4B3D34',pgDisc='216592',
    pgLoam='463B28',pgBark='574437',pgLichen='8B836B',pgTwig='6E5543',pgStalk='ADB072',
    pgBamboo='B69D74',pgFibre='87765A',pgDuplex='332D22',
    pgChlor='526B2B',pgApple='759443',pgSap='89A44F',pgSage='778762',pgFern='344E2A',pgHolly='32462C',
    pgBlue='526D50',pgBox='46603B',pgYew='243922',pgBud='A6B47B',pgJade='759280',
    pgSeed='BD9A5A',pgFlower='A33C60',pgPink='CC7B93',pgPetal='EEC7D0',
    pgPollen='D49555',pgBloom='FBDFDE',pgSnow='F2ECE6',pgAnther='8D3C46')
PAVERS=('pgLimestone','pgStone','pgStone','pgBlond','pgBuff','pgStone','pgHoney','pgBlond')
WOOD=('pgSmoked','pgSilver','pgAsh','pgCedar','pgAsh')
STOCK=('pgClay','pgPale','pgBond','pgBrown','pgClay','pgClay')
LEAF=('pgChlor','pgApple','pgSap','pgBox','pgFern')
def layer(name):g.group(P+name)

def omit(group,name,mat,center,size):
    # Keep the public bridge, including rails. Omit both meshes and the
    # original limes that were collection instances atop the old beds.
    return group==OLD and name not in ('South Cloister bridge','Handrail','Baluster')

def prepare():
    import student_science as sc
    def change(fn):
        def emit(x,w,a,b,z,Z,*args,**kw):
            if (abs(x-35.239)<.002 and abs(a-49.45)<.003 and abs(b-53.81)<.003):
                # The old CAD stair was one straight 14-riser run. Return
                # corresponding centreline points for the two shorter flights.
                return [(x,STEPS_START,LOW),(x,STEPS_END,HIGH),(x,49.237,HIGH),
                        (x,50.641,HIGH),(x,52.232,2.222),(x,53.81,SC_LEVEL)]
            return fn(x,w,a,b,z,Z,*args,**kw)
        return emit
    replace_during(sc,'student_ground',flight=change)

def height(y):
    return LOW+(HIGH-LOW)*max(0.,min(1.,(y-RAMP_START)/(RAMP_END-RAMP_START)))

def slabgrade(name,x,X,y,Y,base,h,H,m):
    assert min(X-x,Y-y,h-base,H-base)>0
    g.mesh(name,[(x,y,base),(X,y,base),(X,Y,base),(x,Y,base),
                 (x,y,h),(X,y,h),(X,Y,H),(x,Y,H)],g.CUBE,m)

def apron(x,X,y,Y,h,H=None,sx=.914,sy=.461,shades=PAVERS,ashlar=True):
    """A continuous subdeck, with individual raised slabs and open table joints."""
    if H is None:H=h
    slabgrade('Expansion field',x,X,y,Y,-.167,h-.013,H-.013,'pgLime')
    count=max(1,round((Y-y)/sy))
    n=max(1,round((X-x)/sx))
    rng=Random(int(x*73+y*371));dx=(X-x)/n;dy=(Y-y)/count
    for j in range(count):
        u=y+j*dy+.0027;v=u+dy-.0054
        a=h+(H-h)*(u-y)/(Y-y);b=h+(H-h)*(v-y)/(Y-y)
        shift=.5 if ashlar and j%2 else 0
        for i in range(n+int(shift>0)):
            start=max(x,x+(i-shift)*dx)+.0027
            end=min(X,x+(i+1-shift)*dx)-.0027
            d=rng.uniform(-.0011,.00045)
            m=rng.choice(shades)
            if rng.random()<.022 and shades is PAVERS:m='pgWet'
            slabgrade('Buff sandstone',start,end,u,v,min(a,b)-.031,a+d,b+d,m)

def guard(x,y,X,Y,z,h=1.09):
    l=hypot(X-x,Y-y)
    f=Frame(x,y,z,atan2(Y-y,X-x))
    f.b(l/2,0,h-.074,l+.071,.045,.039,'pgIron','Parapet cap')
    f.b(l/2,0,.117,l,.024,.041,'pgIron','Foot')
    posts=max(1,ceil(l/1.719))
    for j in range(posts+1):
        a=l*j/posts
        f.b(a,0,.019,.108,.109,.037,'pgIron','Socket')
        f.b(a,0,(h-.07)/2,.044,.041,h-.069,'pgIron','Stile')
    n=max(1,round(l/.115))
    for j in range(1,n):f.b(l*j/n,0,h*.522,.014,.018,h-.172,'pgIron','Picket')

def paved():
    layer('01 ACBE roof and approach to South Cloisters')
    # The sunken perimeter is left open to the refectory layer. The two
    # south thresholds are at y=29.18 and y=30.18 respectively.
    apron(18.225,RIGHT,29.046,31.703,LOW)
    apron(18.225,24.081,31.703,RAMP_START,LOW)
    apron(24.081,33.461,31.703,RAMP_START,LOW,sx=.214,sy=.211,shades=('pgGranite','pgDeck','pgSalt'),ashlar=False)
    apron(33.461,RIGHT,31.703,RAMP_START,LOW)
    # Parapet kick parallel to the garden bridge. The masonry wall and
    # handrails sit on the garden side of y=29.046.
    for a,b in ((18.225,29.698),(32.973,RIGHT)):
        Q.b((a+b)/2,29.088,.042,b-a,.112,1.195,'pgBond','Roof edge')
    # Build a gently sloping western path between the two central planter rims.
    layer('02 West ramp and refectory landing')
    apron(18.225,23.728,RAMP_START,43.859,LOW,height(43.859),.689,.443)
    apron(16.327,23.728,43.859,RAMP_END,height(43.859),HIGH,.675,.443)
    apron(WEST,23.728,RAMP_END,55.123,HIGH,.622,.441)
    for x in (21.074,23.471):
        Q.bar((x,RAMP_START+.222,LOW+.012),(x,RAMP_END-.183,HIGH-.008),.051,.008,'pgGranite','Inset strip')
    # The stair cut extends to (20.623, 49.48, 1.364). No floor is added
    # anywhere within the opening reserved for the refectory.
    Q.b(18.474,48.032,.569,4.302,.117,1.461,'pgClay','Opening edge')
    layer('03 Lower terrace and the four steps')
    apron(23.728,26.931,RAMP_START,STEPS_START,LOW,sx=.651,sy=.462)
    apron(26.931,41.104,RAMP_START,STEPS_START,LOW)
    apron(41.104,RIGHT,RAMP_START,STEPS_START,LOW)
    apron(EAST,RIGHT,STEPS_START,55.123,LOW,.704,sx=.779)
    # Solid end cheeks. One end houses the grille and a bridge over the
    # planter. The opposite cheek carries the shorter eastern planter.
    for a,b in ((23.728,26.931),(41.104,EAST)):
        Q.b((a+b)/2,(STEPS_START+STEPS_END)/2,.533,b-a,STEPS_END-STEPS_START,1.604,'pgBond','Cheek wall')
        Q.b((a+b)/2,(STEPS_START+STEPS_END)/2,HIGH-.017,b-a,STEPS_END-STEPS_START,.034,'pgBuff','Cheek paving')
    # The exposed end of the step apron returns under the narrow coping.
    brick(Frame(41.107,STEPS_START-.014),2.147,LOW-.008,HIGH-.031,.134,.061)
    # Wide stair with visible return, contrast inlay and a single central rail.
    stairs(26.931,41.104,STEPS_START,STEPS_END,LOW,HIGH,4,True)
    # White corduroy paving above and below the change in level.
    for y in(STEPS_START-.465,STEPS_END+.453):
        Q.b(34.018,y,LOW-.003 if y<47 else HIGH-.003,14.081,.726,.012,'pgSalt','Warning strip')
        for j in range(13):Q.b(34.018,y+(j-6)*.054,(LOW if y<47 else HIGH)+.005,14.077,.022,.006,'pgGranite','Raised cord')
    # On the eastern edge the lower pavement continues past the planter.
    layer('04 Student Centre entrance and upper walk')
    apron(23.728,EAST,STEPS_END,55.123,HIGH)
    # 20 mm strip joins the slightly shorter ramp at a continuous height.
    Q.b(25.33,48.102,HIGH-.034,3.204,.021,.068,'pgBuff','Joint')
    stairs(33.507,36.966,50.641,53.81,HIGH,SC_LEVEL,10,False)
    for x in(33.506,36.967):
        Q.b(x,54.501,2.211,.187,1.382,1.694,'pgLimestone','String return')
        for i in range(10):
            y=50.641+.3169*(i+.5);h=.1716*(i+1)
            Q.b(x,y,HIGH+h*.5,.113,.318,h+.097,'pgGranite','Recessed string')
    Q.b(35.239,54.592,2.144,3.286,1.544,1.559,'pgBond','Entry support')
    for x in (24.865,30.795,39.596):
        Q.b(x,54.916,HIGH+.084,3.484,.273,.166,'pgGranite','Drip trough')
        for j in range(5):Q.b(x,54.816+j*.051,HIGH+.17,3.458,.021,.011,'pgIron','Grate')
    # The plant beds hide most of the low outer parapet.
    for a,b in ((18.311,29.645),(33.034,RIGHT-.17)):
        Q.b((a+b)*.5,29.162,LOW+.262,b-a,.221,.53,'pgBond','Parapet')
        Q.b((a+b)*.5,29.161,LOW+.556,b-a,.259,.074,'pgGranite','Parapet cap')
    # In the London assembly, dining_land and refectory already furnish
    # the two sides of this parapet with iron railings.
    if not any(d.__module__=='refectory' for d in api.OMIT):
        for a,b in ((16.37,29.667),(33.042,45.127)):
            guard(a,29.227,b,29.227,LOW,1.069)
        guard(16.282,29.222,16.282,48.216,LOW)
    # Narrow maintenance strip between the ACBE roof and the garden edge.
    # OSM limits of the structure are roughly 1.9 m beyond the planting.
    apron(16.327,18.225,29.046,43.859,LOW,sx=.474,sy=.446,
          shades=('pgGranite','pgSpeckle','pgGranite'),ashlar=False)
    side=Frame(16.449,29.233,0,.5*pi)
    side.b(7.341,0,LOW+.047,14.651,.162,.092,'pgGranite','Roof edge')
    for j in range(28):
        v=.282+.518*j
        side.b(v,-.208,LOW+.011,.504,.129,.022,'pgIron','Area drain')
        for k in range(8):side.b(v-.221+k*.063,-.208,LOW+.024,.016,.098,.006,'pgZinc','Drain slat')
    side.b(7.341,-1.637,.362,14.617,.201,.662,'pgBond','Strip foundation')

def stairs(x,X,y,Y,z,Z,n,main):
    step=(Y-y)/n;rise=(Z-z)/n
    for i in range(n):
        v=y+i*step;h=z+(i+1)*rise
        Q.b((x+X)*.5,v+step*.5,(h-.052-.145)*.5,X-x,step+.002,h-.052+.145,'pgGranite','Stone riser')
        count=12 if main else 3
        for j in range(count):
            w=(X-x)/count
            Q.b(x+(j+.5)*w,v+step*.5-.013,h-.031,w-.003,step+.026,.062,'pgBuff' if j%3 else 'pgStone','Tread')
        Q.b((x+X)*.5,v-.026,h-.057,X-x-.022,.013,.017,'pgCharcoal','Recessed nose')
        Q.b((x+X)*.5,v+.022,h+.0008,X-x-.019,.048,.003,'pgTape' if main else 'pgIron','Contrast')
    for u in ([34.016] if main else [x+.08,X-.08]):
        # Fold the handrail back at either end. The long opaque supports
        # at the Student Centre are a transition from the flat older site.
        a=y-.178;b=Y+.208
        pts=[(u,a,z+.84),(u,a,z+.962),(u,a+.029,z+.993),(u,y,z+.993),
             (u,Y,Z+.993),(u,b-.036,Z+.993),(u,b,Z+.963),(u,b,Z+.807)]
        filament(Q,pts,.024,'pgIron','Returned iron rail',10)
        count=2 if main else 4
        for i in range(count+1):
            t=i/count;v=y+t*(Y-y);h=z+t*(Z-z)
            Q.c(u,v,h+.484,.022,1.004,'pgIron','Upright',10)
            Q.c(u,v,h+.052,.048,.029,'pgBronze','Drilled collar',10)
        if not main:
            Q.rod((u,y,z+.09),(u,Y,Z+.09),.016,'pgIron','Bottom chord')
            for i in range(1,30):
                t=i/30
                Q.b(u,y+t*(Y-y),z+t*(Z-z)+.553,.017,.018,.866,'pgIron','Picket')

# BEGIN LETTERS
EN63=(('KAORU INOUE','HIROBUMI ITO','YOZO YAMAO'),
      ('MASARU INOUE','','KINSUKE ENDO'))
EN65=(('HISANOBU NIIRO','MUNENORI TERASHIMA','TOMOATSU GODAI'),
      ('HISANARI MACHIDA','YOSHINARI HATAKEYAMA','NAONOBU SAMESHIMA'),
      ('JUNZO MATSUMURA','ARINORI MORI','KIYONARI YOSHIDA'),
      ('KANAE NAGASAWA','HISANARI MURAHASHI','TOKINARI NAGOYA'),
      ('YAICHI TAKAMI','AINOSHIN TOGO','SHINSHIRO MACHIDA'),
      ('SEIZO MACHIDA','MORIAKI ASAKURA','TAKAYUKI HORI'),
      ('','HAKUAI NAKAMURA',''))
JP63=(('伊藤博文','井上 勝'),('井上 馨','遠藤謹助'),('山尾庸三',''))
JP65=(('新納久脩','村橋久成'),('寺島宗則','名越時成'),('五代友厚','高見弥一'),
      ('町田久成','東郷愛之進'),('畠山義成','町田申四郎'),('鮫島尚信','町田清蔵'),
      ('松村淳蔵','朝倉盛明'),('森 有礼','中村博愛'),('吉田清成','堀孝之'),('長沢 鼎',''))
DATES=('一八六三年文久三年','一八六五年慶應元年')
FRONT=('一八六三年','一八六五年','留学生')
ENDS=('はるばると','はなさかる')
# END LETTERS

def names(f):
    """Flush inlays on both faces. Exact legibility at full scale, no font substitution."""
    import peacegarden_inlay as baked
    shapes=baked.outlines()
    def put(a,c,x,y,z,w,h,m):
        if not c.strip():return
        width,vertices,faces=shapes[c]
        # Baseline of Japanese glyphs lies below centre by about 0.38em.
        p=[a.p(x+w*(u-width*.5)/1000,y,z+h*(v-367)/1000) for u,v in vertices]
        g.mesh('Stone lettering',p,faces,m)
    def horizontal(a,word,x,z,h=.0222,max_width=.52,tracking=.17,y=-.179,m='pgLetter'):
        def adv(c):return (shapes[c][0]*.001+tracking if c!=' ' else .492)
        length=sum(adv(c) for c in word)
        if not length:return
        w=min(h*.984,max_width/length)
        u=x-length*w*.5
        for c in word:
            l=adv(c)*w
            if c!=' ':put(a,c,u+l*.5,y,z,w,h,m)
            u+=l
    def down(a,word,x,z,Z,size,m='pgGilt',offset=-.179):
        for i,c in enumerate(word):
            h=z+(Z-z)*i/max(1,len(word)-1)
            put(a,c,x,offset,h,size,size,m)
    # The English face looks at the Bernard Katz range, positive local X.
    # The names follow the three columns and two year groups on the stone.
    a=f.sub(0,0,0,pi*.5)
    for k,(title,rows) in enumerate((('1863',EN63),('1865',EN65))):
        h=(1.856,1.523)[k]
        horizontal(a,title,0,h,.074,.371,.571)
        for j,row in enumerate(rows):
            for i,name in enumerate(row):
                horizontal(a,name,(i-1)*.576,h-.112-j*.066,.0332,.539,.119)
    horizontal(a,'UNIVERSITY COLLEGE LONDON',0,.856,.0223,1.123,.388)
    horizontal(a,'CHOSHU     1863                    SATSUMA     1865',0,.798,.0176,.972,.168)
    # Kanji read downwards, starting at the right. The modern reconstruction
    # abbreviates the longer dedication and the side calligraphy.
    a=f.sub(0,0,0,-pi*.5)
    for j,t in enumerate(FRONT):down(a,t,.825-.063*j,1.781,1.186,.0413)
    for k,rows in enumerate((JP63,JP65)):
        x=(.536,.123)[k]
        down(a,DATES[k],x,1.828,1.077,.052)
        for i,row in enumerate(rows):
            u=x-(i+1)*.0898
            down(a,row[0],u,1.821,1.424,.059)
            down(a,row[1],u,1.215,.816,.059)
    a=f.sub(0,-.937)
    for i,t in enumerate(ENDS):
        down(a,t,.046-i*.092,1.791-.421*i,1.326-.421*i,.066,'pgSide',-.002)
    # A weathered secondary plaque on the wall. The date is legible from
    # the path. The microtype is represented by engraved leader lines.
    a=Frame(47.341,34.965,LOW+1.572,-pi*.5)
    a.b(0,0,0,.373,.043,.613,'pgBronze','Bronze plaque')
    a.b(0,-.023,0,.336,.023,.585,'pgRock','Plate')
    for x in(-.149,.149):
        for z in(-.271,.271):a.rod((x,-.034,z),(x,-.041,z),.006,'pgBronze','Pin',8)
    horizontal(a,'UCL',0,.229,.04,.128,.21,-.036,'pgChisel')
    horizontal(a,'2 SEPTEMBER 1993',0,-.221,.014,.246,.121,-.036,'pgChisel')
    for i in range(12):
        a.b(0,-.036,.166-.029*i,.243-.047*((i*7)%5)/3,.003,.003,'pgSteel','Engraved rule')

def monument():
    layer('05 Japan Monument / Black stone and tapered granite plinth')
    f=Frame(PX,PY,LOW)
    # Sloping flanks, isolated setting joint, honed broad faces. OSM n698447418
    # is the centre of the stone. On plan it is parallel to the Y axis.
    u,v=.304,1.014
    V=[]
    for z,w,d in ((.019,u,v),(.659,.212,.957)):
        V.extend(f.p(w*i,d*j,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)))
    g.mesh('Tapered plinth',V,g.CUBE,'pgGrey',False,.003)
    f.b(0,0,.661,.424,1.914,.009,'pgLime','Bedding joint')
    f.b(0,0,1.304,.356,1.874,1.281,'pgSchist','Polished stone',r=.003)
    f.b(0,0,1.946,.351,1.867,.004,'pgRock','Honed top')
    for y in(-.937,.937):f.b(0,y,1.309,.352,.002,1.267,'pgRock','Dressed end')
    # Fan paving radiates outwards, following the circular kerb in the UCL view.
    f.c(0,0,.003,1.332,.011,'pgSpeckle','Mortar bed',72)
    r=Random(7921)
    for k in range(11):
        ra=.191+.103*k;rb=ra+.0985
        n=round((ra+rb)*pi/(.184 if k==10 else .127))
        for i in range(n):
            t=(i+.5*(k%2))*tau/n;a=t+.0026/rb;b=t+tau/n-.0026/rb
            m='pgHoney' if k==10 else r.choice(('pgGrey','pgGranite','pgLime','pgGranite','pgSteel'))
            pts=[(s*cos(q),s*sin(q))for s,q in((ra,a),(rb,a),(rb,b),(ra,b))]
            f.slab(pts,.005,.016+r.uniform(-.001,.001),m,'Radiating sett')
    layer('05 Japan Monument / Chōshū and Satsuma')
    names(f)

def edge(a,b,z=0):
    x,y=a;X,Y=b
    return Frame(x,y,z,atan2(Y-y,X-x)),hypot(X-x,Y-y)

def brick(f,w,z,Z,m=.19,cap=.069,lights=False,mitres=(0.,0.)):
    """Open mortar joints, running bond with half-bats and continuous coping."""
    R=Random(int(f.x*517+f.y*316))
    h=Z-z-cap
    if h<.013:return
    f.b(w*.5,m*.54,z+h*.5,w+.002,m*.94,h,'pgLime','Raked joints')
    rows=max(1,round(h/.075));a=h/rows
    n=max(1,round(w/.225));d=w/n
    for j in range(rows):
        s=(j%2)*.5
        for i in range(n+j%2):
            b=max(0,d*(i-s));e=min(w,d*(i+1-s))
            f.b((b+e)*.5,.023+R.uniform(-.002,.002),z+(j+.5)*a,e-b-.009,.051,a-.009,
                R.choice(STOCK),'London stock')
    n=max(1,round(w/1.06));d=w/n
    for i in range(n):
        # Cut the two exposed corners on the angle bisectors. Avoid
        # coplanar overlapping caps where the border turns back on itself.
        v0=-.0395;v1=m+.0215
        def side(v):
            left=max(-1.3,min(1.3,mitres[0]))*v if not i else 0.
            right=max(-1.3,min(1.3,mitres[1]))*v if i==n-1 else 0.
            if left+right>d-.026:
                factor=(d-.026)/(left+right)
                left*=factor;right*=factor
            return [(i*d+.002+left,v),((i+1)*d-.002-right,v)]
        f.slab(side(v0)+side(v1)[::-1],Z-cap,Z,'pgGranite','Coping')
        f.b((i+.5)*d,-.013,Z-cap-.008,d-.011,.063,.014,'pgCharcoal','Throat')
    if lights and w>.64:
        count=max(1,round(w/1.839))
        for j in range(count):
            x=(j+.5)*w/count
            f.b(x,-.009,Z-cap-.115,.258,.039,.088,'pgIron','Weatherproof light')
            f.b(x,-.031,Z-cap-.111,.203,.016,.046,'pgLamp','Recessed lamp')
            f.b(x,-.047,Z-cap-.085,.261,.041,.026,'pgZinc','Drip')
            for a in(-.118,.118):
                f.rod((x+a,-.031,Z-cap-.117),(x+a,-.041,Z-cap-.117),.0045,'pgSteel','Screw',6)

def board(f,w,z,h,r,m,texture=True):
    """Grey sawn sleeper with checking, slightly offset courses and fixings."""
    f.b(w*.5,.092,z+h*.5,w-.003,.189,h-.004,m,'Weathered sleeper')
    for x in (.071,w-.073):
        for a in(.29,.718):f.rod((x,-.003,z+a*h),(x,-.006,z+a*h),.006,'pgIron','Coach screw',7)
    if not texture:return
    for j in range(2):
        x=r.uniform(.042,.208)*w;v=z+h*r.uniform(.16,.84);d=r.uniform(.17,.53)*w
        pts=[(x+t*d,-.0036,v+r.uniform(-.008,.008)) for t in(0.,.222,.561,.78,1.)]
        g.mesh('End split',[f.p(*p)for p in pts]+[f.p(x,y,z+.0022)for x,y,z in pts],
            [(k,k+1,k+6,k+5)for k in range(4)],'pgCrack')
    for j in range(2):
        x=r.uniform(.13,.869)*w;v=z+h*r.uniform(.234,.716)
        for k in range(2):
            pts=[]
            for i in range(10):
                t=tau*i/9
                u=x+(.026+.012*k)*cos(t);a=v+(.008+.006*k)*sin(t)
                pts.extend((f.p(u,-.004,a),f.p(u,-.004,a+.0021)))
            g.mesh('Wood knot',pts,[(j,j+2,j+3,j+1)for j in range(0,18,2)],'pgKnot')

def sleeper(f,w,top):
    r=Random(int(f.x*2761+f.y*1372))
    for j in range(3):
        z=top-.452+.139*j
        n=max(1,round(w/2.134))
        for k in range(n):
            board(f.sub(k*w/n,0),w/n,z,.139,r,r.choice(WOOD))
    for j in range(3):
        v=.023+.069*j
        n=max(1,round(w/1.783))
        for k in range(n):
            x=(k+.5)*w/n
            f.b(x,v,top-.019,w/n-.007,.066,.037,r.choice(('pgAsh','pgSilver','pgAsh')),'Seat board')
            for s in (-1,1):
                f.c(x+s*(.5*w/n-.067),v,top,.005,.003,'pgSteel','Seat pin',6)
    f.b(w*.5,.046,top-.49,w-.012,.095,.08,'pgCharcoal','Foot batten')
    f.b(w*.5,-.049,top-.505,w,.134,.012,'pgGranite','Pea gravel strip')
    for k in range(round(w*15.7)):
        x=r.uniform(.026,w-.026);y=r.uniform(-.092,-.018)
        f.b(x,y,top-.489,r.uniform(.019,.047),r.uniform(.022,.055),r.uniform(.021,.034),
            r.choice(('pgSalt','pgBuff','pgGranite','pgAsh')),'Pebble',r.random()*tau)

def border(shape,top,kind):
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    b=orient(Polygon(shape),1.);pts=list(b.exterior.coords)
    Q.slab(pts[:-1],LOW-.021,top-.094,'pgLoam','Planting soil')
    for j,(p,q) in enumerate(zip(pts,pts[1:])):
        f,w=edge(p,q)
        if kind=='wood':sleeper(f,w,top)
        if kind=='brick':
            def halfturn(i):
                u,v,t=(pts[(i+k)%(len(pts)-1)] for k in(-1,0,1))
                a,b=atan2(v[1]-u[1],v[0]-u[0]),atan2(t[1]-v[1],t[0]-v[0])
                return sin(b-a)/max(1e-6,1.+cos(b-a))
            brick(f,w,LOW-.009,top,.271,.073,w>1.6,(halfturn(j),halfturn(j+1)))

# Actual OSM bed centrelines and vertices. The corner by the Bernard Katz
# lobby is adjusted from the drone view around the existing model threshold.
FLOWERS=(845163809,845163810,845163811,845163812,845163813,845163814,845163815)
def beds():
    layer('06 Sawn timber seating / Raised beds')
    data=json.loads((ROOT/'19_Campus'/'geo'/'ways.json').read_text())
    shapes={d['id']:d['xy'] for d in data if d['id'] in FLOWERS}
    assert len(shapes)==len(FLOWERS)
    for k in(845163810,845163814,845163815):border(shapes[k],LOW+.507,'wood')
    # Dark slotted intake below the L-shaped stone cap to the left of the stair.
    f=Frame(25.821,45.815)
    f.b(-.434,.661,1.279,3.047,1.672,.997,'pgBond','Air intake')
    f.b(-.434,.584,1.833,3.129,1.633,.112,'pgDeck','Vent cover')
    f.b(1.417,.313,1.378,.751,2.249,.943,'pgBond','End return')
    f.b(1.417,.307,1.833,.829,2.256,.112,'pgDeck','End cover')
    f.b(-.415,-.194,1.442,2.855,.041,.584,'pgShadow','Vent opening')
    for j in range(8):
        f.b(-.414,-.238,1.206+j*.069,2.793,.066,.026,'pgZinc','Vent blades')
    for x in(-1.826,-.427,.986):f.b(x,-.242,1.449,.039,.067,.556,'pgIron','Mullion')
    f.b(1.866,.483,1.319,.331,2.241,1.162,'pgBond','Pier')
    f.b(1.795,.378,1.939,.456,2.39,.084,'pgGranite','Jamb cap')
    # Stock-brick jowls, laid in alternate half courses, wrap the far
    # side of the air intake and both open ends of the stone return.
    brick(f.sub(2.049,-.646,0,pi*.5),2.254,LOW,1.981,.16,.084,True)
    brick(f.sub(1.677,-.65),.373,LOW,1.981,.154,.084)
    brick(f.sub(1.023,-.827),.699,LOW,1.889,.169,.112)
    brick(f.sub(1.997,1.619,0,pi),.323,1.328,1.981,.136,.084)
    brick(f.sub(1.067,1.517,0,pi),3.046,1.34,1.889,.163,.112)
    brick(f.sub(1.81,1.455,0,pi),.769,1.34,1.889,.157,.112)
    brick(f.sub(-1.973,1.521,0,-pi*.5),1.702,1.155,1.889,.169,.112)
    # Retain the raised level behind the pressure-treated oak.
    Q.b(23.717,41.122,.856,.113,10.518,.676,'pgBrown','Retaining wall')
    Q.bar((23.646,36.835,height(36.835)+.077),(23.646,46.949,height(46.949)+.077),.167,.149,'pgGranite','Ramp return')
    layer('07 Capped stock brick / Octagons and roof edge')
    # Octagonal parapet and its companion at the near corner.
    border(shapes[845163811],LOW+.647,'brick')
    corner=[(38.453,31.757),(38.928,30.646),(41.118,30.646),(42.192,31.297),(42.173,32.12),
            (41.103,33.158),(39.691,33.194),(38.476,32.397)]
    border(corner,LOW+.655,'brick')
    # West long planter, stepped at the corner. Its lower limit is a section
    # through the roof garden, not the road datum under the cloister.
    border(shapes[845163812],HIGH+.342,'brick')
    border(shapes[845163813],HIGH+.471,'brick')
    # Stone strip between path and colonnade, beside the Refectory stair.
    strip=[(20.658,50.651),(20.992,50.345),(21.982,51.876),(21.99,55.039),(20.664,55.039)]
    border(strip,HIGH+.761,'brick')
    # Planter next to the lower walk against Bernard Katz.
    border(shapes[845163809],HIGH+.443,'brick')
    Q.b(EAST-.06,47.395,1.097,.171,2.136,.846,'pgLime','Cheek')
    # Running bond wraps the stair cheek, visible beyond the names on the stone.
    r=Random(583)
    for j in range(11):
        rise=.815/11;shift=.5*(j%2)
        for i in range(10+j%2):
            a=max(i-shift,0)*.216;b=min(i+1-shift,10)*.216
            Q.b(EAST-.06,46.315+(a+b)*.5,LOW+(j+.5)*rise,.196,b-a-.009,
                rise-.009,r.choice(STOCK),'Fired return')
    Q.b(EAST-.06,47.414,1.555,.249,2.178,.074,'pgGranite','Coping')
    # Brick on the near parapet, cap interrupted only by the existing bridge.
    for a,b in ((18.332,20.841),(24.498,29.641),(33.049,38.507),(42.102,44.763)):
        f=Frame(b,31.519,0,pi)
        brick(f,b-a,LOW,LOW+.565,.273,.069,True)
        Q.b((a+b)/2,30.337,LOW+.204,b-a,1.932,.492,'pgLoam','Planting soil')
    # Partitions between planting and the direct way into the Garden Room.
    brick(Frame(44.753,29.152,0,pi*.5),2.381,LOW,LOW+.565)
    return shapes

def public_art():
    """Turned shell with an irregular open bronze edge and a dark second surface.
    Model the two-metre Arita-derived bottle, without reproducing a cast mesh.
    """
    layer('08 Upper terrace / Fragments of Memory study')
    # Centre inferred from the UCL aerial. The disc serves as a seat.
    f=Frame(26.472,52.451,HIGH,.093)
    loft(f,'Cast seat','pgDeck',[(.003,0,0,1.186,.902),(.019,0,0,1.219,.928),
         (.322,0,0,1.219,.928),(.335,0,0,1.206,.919),(.343,0,0,1.163,.881)],46)
    for t in (1.941,4.873):
        f.rod((0,0,.343),(1.164*cos(t),.869*sin(t),.343),.003,'pgLime','Seat joint',6)
    q=f.sub(.213,.07,.343)
    loft(q,'Marble drum','pgMarble',[(0,0,0,.496,.496),(.008,0,0,.509,.509),
         (.443,0,0,.509,.509),(.451,0,0,.498,.498)],42)
    q.c(0,0,.454,.362,.008,'pgRock','Lead bed',48)
    f=q.sub(z=.457,a=-.486)
    profile=[(0,.301),(.026,.338),(.083,.353),(.164,.39),(.271,.438),
      (.378,.468),(.495,.493),(.638,.5),(.754,.486),(.862,.455),(.97,.413),
      (1.115,.346),(1.214,.278),(1.298,.223),(1.394,.177),(1.517,.134),
      (1.66,.103),(1.787,.092),(1.833,.096),(1.879,.113),(1.899,.111),
      (1.922,.095),(1.953,.095),(1.971,.11),(1.992,.108),(2.,.098)]
    def radius(h):
        for (z,r),(Z,R) in zip(profile,profile[1:]):
            if h<Z:return r+(R-r)*(h-z)/(Z-z)
        return profile[-1][1]
    def surface(t,z,offset=0):
        # The surviving edge folds back on itself twice. A tangential
        # displacement dependent on height preserves the circular section.
        u=(z-.754)/.496
        twist=(.171*sin(3.37*u)+.114*cos(6.614*u))*max(0.,1-u*u)**2
        r=radius(z)+offset
        return f.p(r*sin(t+twist),-r*cos(t+twist),z)
    def seam(t,s):
        # Dip and rise through the shoulder of the vessel. Rendered from
        # either side, these are actual perforations with a bronze reveal.
        z=.752+.287*sin(2*t-.777)+.177*cos(3*t+.572)+.089*sin(t-.54)+.042*cos(7*t)
        z+=.021*sin(11*t+.311)+.011*cos(21*t-.133)
        gap=(.023+.049*(.5+.5*cos(3*t+1.193))**.88+.011*sin(t*8))
        return z+gap*s
    n=93
    for s in(-1,1):
        step=14 if s<0 else 22
        vs=[];fs=[];inner=[];rim=[]
        for j in range(step+1):
            a=j/step
            for k in range(n):
                t=tau*k/n;h=seam(t,s)
                z=a*h if s<0 else h+(1.899-h)*a
                vs.extend((surface(t,z),surface(t,z,-.021)))
                if j:
                    k0=((j-1)*n+k)*2;k1=((j-1)*n+(k+1)%n)*2
                    q=(k0,k1,k1+2*n,k0+2*n)
                    fs.append(q);inner.append(tuple(i+1 for i in q[::-1]))
        for a in (0,step):
            for k in range(n):
                x=(a*n+k)*2;y=(a*n+(k+1)%n)*2
                q=(x,x+1,y+1,y)
                rim.append(q if a==step else q[::-1])
        g.mesh('Patinated bronze',vs,fs,'pgPorcelain',True)
        g.mesh('Visible inside',vs,inner,'pgInk',True)
        g.mesh('Exposed bronze edge',vs,rim,'pgGilt')
    # A second turned neck with a genuinely open top.
    vs=[];fs=[]
    for j,(z,r) in enumerate(profile[-6:]+[(2.,.073),(1.979,.069),(1.899,.069)]):
        for k in range(36):
            vs.append(f.p(r*sin(tau*k/36),-r*cos(tau*k/36),z))
            if j:
                a=(j-1)*36+k;b=(j-1)*36+(k+1)%36
                fs.append((a,b,b+36,a+36))
    g.mesh('Turned lip',vs,fs,'pgPorcelain',True)
    # Exposed ties and a sequence of detached bronze slivers within the seam.
    for k in range(9):
        t=tau*(k+.273)/9
        a=seam(t,-1);b=seam(t,1)
        g.beam('Armature',surface(t,a,-.011),surface(t,b,-.011),.0043,'pgBronze',6)
    for t,w in ((.73,.453),(1.663,.624),(2.392,.313),(3.967,.361),(4.743,.427),(5.091,.183)):
        a=[];b=[]
        for j in range(14):
            angle=t+j*w/13;z=seam(angle,0)
            dr=(.062 if 1.4<t<2. else .031)+.018*sin(j*.683)
            dz=(.071 if 1.4<t<2. else .021)*sin(pi*(j+.5)/14)*(1+.188*cos(j*4.051))
            a.extend((surface(angle,z-dz,dr),surface(angle,z+dz,dr)))
            if j:b.append((2*j-2,2*j,2*j+1,2*j-1))
        g.mesh('Suspended shard',a,b,'pgPorcelain',True)
        for i in (0,1):
            for j in range(13):g.beam('Gilt line',a[2*j+i],a[2*j+i+2],.0021,'pgGilt',5)
        g.beam('Support',a[12],surface(t+w*.5,seam(t+w*.5,-1),-.006),.0032,'pgBronze',5)

def returns():
    layer('09 Pale colonnade / Student Centre courtyard face')
    # Carry the stock-brick reveals down to the adjusted external datum.
    for x in (23.82,25.135,26.45,27.765,29.08,30.395,31.71,33.025,37.36,42.015,47.285):
        z=.704 if x>43.4 else HIGH
        Q.b(x,55.197,(3.092+z)*.5,.191,.738,3.092-z,'pgDeck','Colonnade toe')
        Q.b(x,55.191,z+.06,.216,.741,.12,'pgGranite','Column shoe')
        Q.b(x,54.817,3.061,.169,.023,.015,'pgGrey','Joint')
    for x,X,h in ((23.884,33.429,HIGH),(37.028,43.421,HIGH),(43.421,47.266,LOW)):
        n=round((X-x)/1.319)
        for i in range(n):
            a=x+(X-x)*(i+.5)/n;w=(X-x)/n
            Q.b(a,55.116,(3.05+h)*.5,w-.028,.059,3.05-h,'pgRock','Dark spandrel')
            Q.b(a,55.078,(3.153+h)*.5,w-.067,.021,2.902-h,'pgPanel','Vitreous face')
            Q.b(a+w*.5,55.042,(3.092+h)*.5,.036,.165,3.092-h,'pgZinc','Bronze post')
            Q.b(a,55.061,h+.143,w,.069,.078,'pgSteel','Lower weather bead')
        Q.b((x+X)/2,55.117,3.054,X-x,.178,.089,'pgRock','Edge')
    f=Frame(22.844,55.096,HIGH)
    f.b(0,.012,1.859,1.908,.094,3.753,'pgDeck','Recess')
    # Continue a light stone rain screen above the return. Folded bronze
    # closes the cavity above the door frame.
    f.b(0,-.062,2.331,1.588,.086,.044,'pgIron','Head frame')
    f.b(0,-.078,2.357,1.599,.151,.014,'pgBronze','Folded drip')
    for j in range(4):
        for i in range(2):
            f.b((i-.5)*.932,-.036,2.533+j*.34,.926,.024,.333,
                 ('pgStone','pgBuff','pgBlond')[(j+i)%3],'Stone closure')
    for s in(-1,1):
        f.b(s*.366,-.056,1.153,.711,.087,2.283,'pgSteelDoor','Service door')
        f.b(s*.754,-.061,1.141,.043,.114,2.289,'pgIron','Jamb')
        f.rod((s*.289,-.102,1.705),(s*.289,-.112,1.705),.071,'pgDisc','Blue disc',14)
        f.rod((s*.057,-.134,.317),(s*.057,-.134,1.909),.012,'pgSteel','Handle',9)
        for v in(.362,1.877):f.rod((s*.058,-.147,v),(s*.058,-.092,v),.012,'pgZinc','Bracket',6)
    # Course joints in the cream fin above the rear entrance.
    for x in (22.32,25.14,27.78,30.393,33.182,37.238,39.939,42.026,44.613):
        Q.b(x,54.877,6.696,.011,.026,.422,'pgLime','Lintel joint')
    for a,b in ((21.727,33.418),(37.083,47.306)):
        for j in range(round((b-a)*2.07)):
            Q.b(a+.226+.481*j,55.016,7.147,.451,.092,.017,'pgGranite','Drip line')
    layer('10 Bernard Katz / Signs and window reveals')
    f=Frame(47.337,45.907,.713,-pi*.5)
    for j in range(4):
        q=f.sub(-j*2.58)
        q.b(0,.068,1.606,2.541,.116,3.239,'pgBond','Stock brick')
        q.b(0,-.022,1.566,2.191,.074,2.642,'pgIron','Recess')
        q.b(0,-.069,1.56,2.091,.032,2.498,'pgPanel','Bronze glazing')
        q.b(0,-.081,.246,2.279,.168,.075,'pgZinc','Sill')
        for s in(-1,1):
            q.b(s*.683,-.099,1.557,.051,.058,2.549,'pgZinc','Glazing bar')
            q.b(s*1.187,-.082,1.597,.196,.313,3.197,'pgDeck','Concrete reveal')
        q.b(0,-.111,2.314,2.189,.073,.061,'pgSteel','Transom')
        q.b(0,-.07,3.106,2.58,.162,.331,'pgDeck','Facade beam')
    f=Frame(47.291,41.008,LOW,-pi*.5)
    f.b(0,-.011,1.391,.27,.066,.342,'pgIron','Gallery notice')
    f.b(0,-.055,1.395,.238,.029,.316,'pgDeck','Card')
    f.text('UCL',-.061,-.073,1.512,.037,'pgInk')
    for i in range(6):
        f.b(-.023+.011*(i%3),-.072,1.434-i*.024,.163-.009*i,.006,.005,'pgZinc','Lines')

def loggia():
    """Secondary glazing frames and classically spaced bronze ventilation panels."""
    layer('09 Pale colonnade / Bronze screens, casing and service bay')
    with g.prototype('PG • perforated return'):
        # Recessed bronze ventilation strip at one side of a tall casement.
        f=Frame()
        f.b(0,.011,0,.345,.032,2.275,'pgShadow','Vent recess')
        for s in(-1,1):
            f.b(s*.173,0,0,.022,.121,2.304,'pgBronze','Folded side')
            f.b(0,0,s*1.14,.354,.124,.035,'pgBronze','Face')
        for j in range(66):
            f.b(0,-.027,(j-32.5)*.0341,.331,.031,.012,'pgZinc','Perforated grill')
        for i in range(8):
            f.b((i-3.5)*.039,-.044,0,.009,.024,2.282,'pgBronze','Wire')
        f.b(0,-.058,.068,.341,.046,.037,'pgBronze','Centre rib')
        f.b(.354,-.064,-1.176,1.132,.16,.041,'pgBronze','Drip')
        for j in range(3):f.b(.365+j*.122,-.14,-1.166,.083,.023,.009,'pgShadow','Weep')
    for z in (7.22,11.09):
        for j in range(12):
            x=14.15+(j+.5)*33.361/12.
            Q.place('PG • perforated return',x-.663,55.312,z+1.991)
            Q.b(x+.821,55.364,z+1.988,.049,.144,2.384,'pgBronze','Vent jamb')
            Q.b(x,55.464,z+2.61,1.713,.083,.038,'pgBronze','Casing')
            Q.b(x,54.99,z+.681,1.796,.018,.021,'pgFrit','Sill groove')
    # Deep ceiling within the lower arcade. The portal is set back behind
    # a line of slender pale fins with small downlights between them.
    Q.b(35.511,55.106,6.774,23.729,.667,.041,'pgDeck','Arcade soffit')
    for j in range(13):
        x=24.479+j*1.315 if j<7 else 34.156+(j-7)*2.306
        Q.c(x,55.099,6.756,.081,.016,'pgShadow','Seat',11)
        Q.c(x,55.099,6.745,.058,.014,'pgLamp','Arcade downlight',11)
    for s in(-1,1):
        f=Frame(35.239+s*1.582,55.267,SC_LEVEL)
        f.b(0,0,1.352,.052,.098,2.698,'pgBronze','Frame')
        f.b(-.009,-.011,.111,.101,.101,.217,'pgSteel','Kick strip')
        f.b(s*.089,-.124,1.313,.132,.137,.566,'pgZinc','Faceplate')
        f.b(s*.089,-.195,1.397,.079,.013,.093,'pgInk','Window')
        for i in range(2):
            z=1.148+.109*i
            f.rod((s*.089,-.185,z),(s*.089,-.201,z),.033,'pgInk','Socket',10)
            f.rod((s*.089,-.197,z),(s*.089,-.206,z),.025,'pgSteel','Button',10)
    Q.b(35.239,54.879,SC_LEVEL+.006,3.018,.814,.012,'pgIron','Ribbed mat')
    for j in range(24):
        Q.b(35.239,54.506+.0324*j,SC_LEVEL+.012,3.006,.012,.009,'pgZinc','Scraper')
    Q.b(35.239,55.251,5.84,3.171,.103,.073,'pgZinc','Track')
    Q.b(35.239,55.183,5.855,.334,.061,.086,'pgShadow','Overdoor light')
    Q.b(35.239,55.149,5.853,.217,.012,.04,'pgLamp','Diffuser')
    # A slim reveal and recessed metal fittings give the edited ten-riser
    # approach to the legacy entrance a quieter return to the lower ground.
    for s in(-1,1):
        x=35.239+s*1.798
        for j in range(10):
            y=50.641+.3169*(j+.5);h=.1716*(j+1)
            Q.b(x,y,HIGH+h*.5+.014,.04,.311,h+.016,'pgLimestone','Stone flank')
            if not j%3:
                Q.b(x+s*.022,y,HIGH+h-.065,.012,.148,.065,'pgZinc','Recess')
                Q.b(x+s*.029,y,HIGH+h-.069,.008,.104,.022,'pgLamp','Riser marker')
    # Retain the full-height glazed window into the Garden Room. Apply the
    # exposed piers and narrow joints to the outside of the legacy reveal.
    layer('10 Bernard Katz / Garden Room window surrounds')
    with g.prototype('PG • Katz return'):
        f=Frame()
        for s in(-1,1):
            f.b(s*1.201,0,1.463,.053,.206,2.872,'pgZinc','Double jamb')
            f.b(s*1.25,-.076,1.464,.062,.188,2.896,'pgDeck','Pale reveal')
            f.b(s*1.243,-.086,2.845,.103,.216,.071,'pgGranite','Bearing block')
        f.b(0,-.007,.041,2.444,.30,.068,'pgGranite','Lower sill')
        f.b(0,-.087,2.711,2.575,.226,.156,'pgDeck','Lintel')
        f.b(0,-.093,2.635,2.561,.15,.024,'pgInk','Head groove')
        f.b(0,-.072,3.125,2.972,.322,.319,'pgDeck','Concrete beam')
        f.b(0,-.217,2.973,2.952,.037,.029,'pgFrit','Groove')
        for i in range(12):f.b(-1.178+i*.213,-.136,2.866,.207,.072,.147,
            STOCK[(i*7+2)%len(STOCK)],'Soldier course')
    for i in range(4):
        y=33.51+i*2.981
        Q.place('PG • Katz return',47.463,y,.743,-pi*.5)
        if i==3:continue
        f=Frame(47.37,y+1.49,.741,-pi*.5)
        for j in range(39):
            n=2+j%2
            for k in range(n):
                x=-.201+k*.201-(.101 if n==3 else 0)
                x=max(x,-.198);X=min(.198,x+.201-(.101 if n==3 and k==0 else 0))
                f.b((x+X)*.5,-.002,.043+j*.075,X-x-.008,.047,.068,STOCK[(i*11+j*17+k)%len(STOCK)],'Stock pier')
        f.b(0,-.007,2.938,.446,.218,.069,'pgGrey','Pier cap')
    # Sill and overhead sign on the short link to the Garden Room.
    f=Frame(47.292,30.237,LOW,-pi*.5)
    f.b(0,-.017,2.921,2.084,.137,.346,'pgPanel','Entrance sign')
    f.b(0,-.086,3.091,2.089,.019,.016,'pgZinc','Weather strip')
    f.text('Garden Room',0,-.088,2.912,.133,'pgWhite')
    for x in(-1.193,1.191):
        f.b(x,.081,1.497,.172,.229,2.994,'pgDeck','Jamb')
        f.b(x,.081,.078,.193,.247,.156,'pgGranite','Shoe')
    f.b(0,.041,.009,2.002,.374,.018,'pgGranite','Door sill')

def point(p,a,d,h=0):return p[0]+d*cos(a),p[1]+d*sin(a),p[2]+h
def between(p,q,t):return tuple(a+(b-a)*t for a,b in zip(p,q))

def leaf(p,a,r,m,size=.118,angle=.18,broad=False):
    """A folded blade with tip droop, twisted edge and a lit central ridge."""
    b=a+pi*.5
    pitch=angle+r.uniform(-.39,.36)
    u=size*cos(pitch);v=size*sin(pitch);w=size*r.uniform(.177,.255)* (1.36 if broad else 1)
    tilt=w*r.uniform(-.67,.67)
    def xyz(t,s,z):
        return point(point(p,a,t*u,t*v+size*z),b,s*w,s*tilt)
    # Both halves spring from an arched rib. Use a pointed transition near
    # the leaf stalk and narrower shoulders at the far end.
    vs=[p];fs=[]
    for j,(t,d,z) in enumerate(((.119,.537,.032),(.303,.902,.067),(.513,.947,.072),
                               (.706,.779,.036),(.851,.421,-.027))):
        vs.extend((xyz(t,-d,z-.012),xyz(t,0,z+.036),xyz(t,d*.954,z)))
        if j:
            i=j*3-2
            fs.extend(((i,i+3,i+4,i+1),(i+1,i+4,i+5,i+2)))
    vs.append(xyz(1.,0.,-.122))
    fs.extend(((0,1,2),(0,2,3),(13,16,14),(14,16,15)))
    g.mesh('Folded leaf',vs,fs,m,True)

def grass(r,blue=False):
    """Interlacing arching leaves of the tufted borders. Half-metre module."""
    palette=('pgJade','pgSage','pgBlue','pgBlue','pgBox') if blue else ('pgHolly','pgFern','pgChlor','pgBox','pgSage')
    for j in range(5):
        root=point((0,0,-.025),2.4*j+r.random()*.43,.216 if j else 0)
        for k in range(47):
            a=k*2.398+r.random()*.56
            tip=r.uniform(.188,.429)
            h=r.uniform(.24,.462)*(1.16-.616*tip)
            d=r.uniform(.009,.019)
            lean=r.uniform(-.084,.066)
            droop=r.uniform(.41,.95)
            v=[]
            for l in range(6):
                t=l/5
                p=point(root,a,tip*t**1.6,h*(2*t-(.87+droop*.653)*t*t))
                p=point(p,a+pi*.5,lean*t*t)
                b=a+1.161+.69*t
                w=d*(1-t*.669)
                dz=w*r.uniform(-.56,.56)
                if l<5:v.extend([point(p,b,-w,-dz),point(p,b,w,dz)])
                else:v.append(p)
            g.mesh('Arched sedge',v,[(i,i+2,i+3,i+1)for i in (0,2,4,6)]+[(8,10,9)],r.choice(palette),True)

def herbage(r):
    for j in range(7):
        a=j*2.4+r.random()
        p=point((0,0,.004),a,r.uniform(.04,.287))
        v=point(p,a+.372,r.uniform(.019,.055),.078)
        g.beam('Leaf stock',p,v,.009,'pgHolly',5,.005)
        for k in range(12):
            h=k*2.4+a;d=r.uniform(.143,.268)
            leaf(v,h,r,r.choice(('pgSage','pgBox','pgHolly','pgFern','pgChlor')),d,r.uniform(.3,1.39),True)
        if j%2:continue
        e=point(v,a+.221,.107,r.uniform(.214,.349))
        g.beam('Calyx',v,e,.0037,'pgBox',5,.0021)
        for k in range(6):
            t=2.4*k;r0=r.uniform(.026,.061)
            q=point(e,t,r0,r.uniform(-.03,.03))
            g.beam('Calyx',e,q,.0017,'pgBox',4)
            blossom(q,r,.0185,k,False)

def seedheads(r):
    for j in range(34):
        a=j*2.4+r.random();p=point((0,0,-.022),a,r.uniform(.011,.31))
        d=r.uniform(.122,.29);h=r.uniform(.376,.884)
        v=point(p,a,d*.352,h*.634);e=point(p,a,d,h)
        g.beam('Grass stem',p,v,.0018,'pgChlor',4)
        g.beam('Grass tip',v,e,.0016,'pgStalk',4,.0008)
        for k in range(5):
            q=between(v,e,.388+k*.116)
            tip=point(q,a+2.4*k,r.uniform(.019,.066),.053)
            g.beam('Seed head',q,tip,.0053,'pgSeed' if j%3 else 'pgStalk',4,.001)

def blossom(p,r,size,k,cherry=True):
    # Bowl-shaped five-lobed flowers with an indentation on the exposed rim.
    # A local inclined tangent frame keeps adjacent petals from lying coplanar.
    t0=r.random()*tau;turn=r.uniform(.07,1.996);bearing=t0+k
    c=cos(bearing);s=sin(bearing);t=cos(turn);u=sin(turn)
    def sample(x,y,z):
        return (p[0]+size*(x*c-y*t*s+z*u*s),p[1]+size*(x*s+y*t*c-z*u*c),p[2]+size*(y*u+z*t))
    m=r.choice(('pgBloom','pgPetal','pgSnow','pgBloom')) if cherry else r.choice(('pgFlower','pgPink'))
    for j in range(5):
        a=t0+j*tau/5;ca=cos(a);sa=sin(a)
        def petal(x,y,h):return sample(x*ca-y*sa,x*sa+y*ca,h)
        vs=[p,petal(.604,-.373,.127),petal(.968,-.276,.279),petal(.889,0,.266),
            petal(.964,.251,.281),petal(.571,.371,.178),petal(.565,.017,.062)]
        g.mesh('Sakura petal',vs,[(0,1,6,5),(6,1,2,3),(6,3,4,5)],m,True)
    v=[sample(0,0,.227)]+[sample(.224*cos(j*tau/6),.224*sin(j*tau/6),.106)for j in range(6)]
    g.mesh('Stamens',v,[(0,i+1,(i+1)%6+1)for i in range(6)],'pgPollen'if cherry else 'pgSnow',True)

def feather(r,kind):
    """A quarter-to-half metre spray. Every leaf lands on a petiole."""
    origin=(0.,0.,0.);end=(.457,.015,.185)
    fork=(.24,-.031,.109)
    g.beam('New shoot',origin,fork,.0084,'pgTwig',5,.005)
    g.beam('New shoot',fork,end,.005,'pgTwig',5,.002)
    for i in range(7):
        t=(i+.56)/7
        p=between(origin,fork,2*t) if t<.5 else between(fork,end,(t-.5)*2)
        a=(1 if i%2 else -1)*r.uniform(.294,1.442)
        q=point(p,a,r.uniform(.137,.259),r.uniform(-.117,.224))
        g.beam('Leaf spur',p,q,.0031,'pgTwig',4,.0011)
        for j in range(6 if kind!=2 else 3):
            u=between(p,q,.336+.128*j);b=a+(-1)**j*r.uniform(.681,1.177)
            m=r.choice(LEAF if kind!=1 else ('pgHolly','pgBox','pgFern','pgChlor','pgChlor'))
            leaf(u,b,r,m,r.uniform(.088,.151),r.uniform(-.531,.78))
        if kind!=2:continue
        for j in range(6):
            b=a+tau*j/6
            v=point(q,b,r.uniform(.022,.058),r.uniform(-.058,.036))
            g.beam('Pedicel',q,v,.0011,'pgAnther',4,.0007)
            blossom(v,r,r.uniform(.017,.026),j)
    if kind==2:
        for j in range(6):
            a=tau*j/6
            p=point(end,a,.027,.023)
            g.beam('Petal stem',end,p,.0014,'pgTwig',4,.0007)
            g.beam('Bud',p,point(p,a,.011,.016),.007,'pgPink',5,.003)

def ties(f):
    """Tied bamboo A frame, with hollow ends and two necklace rails."""
    for j in range(3):
        t=.446+j*tau/3
        u=point((0,0,0),t,.412);v=point((0,0,1.671),t,.141)
        f.rod(u,v,.032,'pgBamboo','Bamboo stake',9,.026)
        for a in(.219,.46,.67,.78,.946):
            f.rod(between(u,v,a),between(u,v,a+.009),.033,'pgFibre','Node',8)
        for h in(.252,1.451,1.519):
            # Crosspieces touch the adjacent stakes as in the designer's view.
            a=point((0,0,h),t,.356 if h<.6 else .183)
            b=point((0,0,h),t+tau/3,.356 if h<.6 else .183)
            u0=between(a,b,-.228);u1=between(a,b,1.228)
            f.rod(u0,u1,.024,'pgBamboo','Brace',8)
            f.rod(u0,between(a,b,-.232),.017,'pgKnot','Hollow',8)
            for k in range(3):
                p=between(a,b,.046+k*.012)
                f.rod(p,between(a,b,.056+k*.012),.028,'pgDuplex','Binding',8)

def tree(r,kind):
    """Branch structure for a retained tree, a young cherry and a multi-stem tree."""
    f=Frame()
    cherry=kind==1
    stem=(0,0,-.114)
    h=(4.17,3.117,3.631)[kind]
    w=(.088,.034,.054)[kind]
    f.c(0,0,-.014,.178,.054,'pgLoam','Mulch',9)
    spine=[stem,(-.021,.016,.113),(.013,-.017,.741),(.002,.018,1.354),(.034,-.016,1.741)]
    radii=[w*1.48,w*1.17,w,w*.889,w*.751]
    for j in range(4):
        spine.append((r.uniform(-.103,.126),r.uniform(-.089,.111),1.741+(h-1.741)*(j+1)/4))
        radii.append(w*(.614-.162*j))
    filament(f,spine,radii,'pgBark','Crown leader',10)
    for i in range(6):
        a=tau*i/6
        f.rod((0,0,.113),point((0,0,0),a,w*2.664,.005),.343*w,'pgBark','Basal flare',6,.173*w)
    if kind==0:ties(f)
    for j in range(14 if not cherry else 11):
        a=2.399*j+r.uniform(-.427,.294);ratio=j/(13 if not cherry else 10)
        i=3+int(4*ratio)
        p=between(spine[i],spine[i+1],r.random()*.86)
        d=r.uniform(.77,1.476)*(1.-ratio*.516)*(1. if not cherry else .822)
        dz=r.uniform(.414,.989)*(1.-.673*ratio)
        if kind==2 and j<3:
            p=(.01,.021,.196)
            dz+=1.26
        b=point(p,a,d*.385,dz*.691)
        c=point(p,a+.253,d*.831,dz*.768)
        e=point(p,a-.039,d,dz)
        filament(f,[p,b,c,e],[w*.461,w*.292,w*.169,.0047],'pgBark','Branch',7)
        for k in range(5):
            t=k*.25;u=between(b,c,t*2) if k<3 else between(c,e,(t-.5)*2)
            az=a+(-1)**k*r.uniform(.487,1.696)
            tip=point(u,az,r.uniform(.113,.453)*(1.-.23*ratio),r.uniform(-.042,.21))
            f.rod(u,tip,.009,'pgTwig','Twig',5,.0032)
            idx=(2 if cherry and (j+k)%3 else (k+j)%2)
            sc=r.uniform(.84,1.277)
            f.place('PG • spray '+str(idx),*tip,az+r.uniform(-.584,.528),
                 (sc,sc,r.uniform(.668,1.712)))
        # Reach up towards an airy centre, away from the pedestrian edge.
        if j%3==1:
            q=point(b,a-.631,.092,.33)
            f.rod(b,q,.009,'pgTwig','High shoot',6,.0023)
            f.place('PG • spray '+str(2 if cherry else 0),*q,a+.351,1.043)

def assets():
    for i,fn in enumerate((lambda r:grass(r),lambda r:grass(r,True),herbage,seedheads)):
        with g.prototype('PG • border '+str(i)):
            fn(Random(1981+i))
    for i in range(3):
        with g.prototype('PG • spray '+str(i)):feather(Random(688+i),i)
    for i in range(3):
        with g.prototype('PG • specimen '+str(i)):tree(Random(876+i),i)

def planting(shapes):
    from shapely.geometry import Point,Polygon
    layer('11 The Sakura Project / Spring canopy and timber cradles')
    assets()
    f=Frame()
    r=Random(9859)
    # Brush out with the original mapped outline, leaving the seat rims usable.
    def scatter(pts,z,blue=0,frequency=.662):
        b=Polygon(pts).buffer(-.253)
        if b.is_empty:return
        x,y,X,Y=b.bounds
        n=max(1,round((X-x)/frequency));m=max(1,round((Y-y)/frequency))
        for j in range(m+1):
            for i in range(n+1):
                xx=x+(.187+i+[.0,.284][j%2])*(X-x)/(n+.74)+r.uniform(-.073,.071)
                yy=y+(.21+j)*(Y-y)/(m+.414)+r.uniform(-.089,.078)
                if not b.contains(Point(xx,yy)):continue
                idx=r.choices((0,1,2),weights=(.68-.26*blue,.142+.262*blue,.178))[0]
                f.place('PG • border '+str(idx),xx,yy,z,r.random()*tau,r.uniform(.862,1.168))
                if r.random()<.101:f.place('PG • border 3',xx+.012,yy-.029,z,r.random()*tau,r.uniform(.727,1.191))
    # Border heights correspond to the actual soil, just below the coping.
    for k in(845163810,845163814,845163815):
        scatter(shapes[k],LOW+.412,k==845163810,.652)
    for k,Z in ((845163809,HIGH+.443),(845163811,LOW+.647),(845163812,HIGH+.342),(845163813,HIGH+.471)):
        scatter(shapes[k],Z-.094,k==845163809,.752)
    for x,X in ((18.332,20.812),(24.497,29.644),(33.067,38.431),(42.113,44.701)):
        scatter(((x,29.339),(X,29.339),(X,31.227),(x,31.227)),LOW+.451,False,.783)
    scatter(((39,30.788),(41.076,30.771),(42.044,31.823),(41.124,32.925),(39.547,32.927)),LOW+.56,False,.645)
    scatter(((20.699,51.098),(21.842,52.216),(21.891,55.01),(20.702,55.01)),HIGH+.662,False,.617)
    # Cherry crowns flank the memorial lawn. The larger retained tree has a
    # three-post cradle. Rotations and scales avoid axial repetition.
    specimens=((22.578,31.263,LOW+.551,0,1.024),(40.383,31.721,LOW+.559,0,.963),
      (19.363,44.361,HIGH+.377,0,.977),(19.571,36.412,HIGH+.248,2,.869),
      (19.039,39.871,HIGH+.248,2,.69),(25.215,38.958,LOW+.413,0,1.117),
      (25.188,42.656,LOW+.413,2,.986),(29.523,42.612,LOW+.413,1,.939),
      (29.224,39.622,LOW+.413,1,1.212),(39.536,36.911,LOW+.413,1,.86),
      (42.492,36.756,LOW+.413,1,1.038),(42.112,49.637,HIGH+.349,2,.883),
      (42.266,52.457,HIGH+.349,1,1.018),(21.236,53.929,HIGH+.667,2,.583))
    for x,y,z,k,s in specimens:f.place('PG • specimen '+str(k),x,y,z,r.uniform(0,tau),s)
    # First windfall. Each petal is a small non-planar fan lit from the side.
    for j in range(223):
        x,y=r.choice(((29.16,39.6),(29.52,42.662),(39.532,36.883),(42.575,36.765)))
        a=r.uniform(-pi,pi);d=r.uniform(1.156,3.561)
        x+=.476+d*cos(a);y+=d*sin(a)
        if x<27.12 or 28.19<x<30.81 and 38.499<y<43.852 or 37.488<x<44.279 and 35.409<y<38.083:continue
        t=r.random()*tau;l=r.uniform(.008,.022);f=Frame(x,y,LOW+.0027,t)
        g.mesh('Windfall',[f.p(v*l,w*l,h*l) for v,w,h in ((0,0,0),(.71,-.32,.031),(.994,-.18,.123),
          (.883,0,.098),(.937,.269,.128),(.641,.34,.009),(.636,0,.069))],
          [(0,1,6,5),(6,1,2,3),(6,3,4,5)],r.choice(('pgSnow','pgPetal','pgBloom')),True)

def tours():
    layer('12 Walks and stations')
    # Shared feet at the South Cloisters bridge, the east door to the
    # Garden Room and the turn to the refectory. Coordinates are metres.
    def walk(title,ps):
        api.route('Japanese Garden • '+title,[(x,y,z+1.62)for x,y,z in ps])
    p=[(31.34,29.183,LOW),(31.329,31.76,LOW),(30.992,33.158,LOW),
       (30.295,33.918,LOW),(28.711,34.154,LOW),(24.738,34.171,LOW),
       (23.653,34.164,LOW),(22.798,34.391,LOW)]
    p.extend((x,y,height(y))for x,y in ((22.337,34.937),(22.27,36.221),
        (22.243,40.478),(22.267,44.782),(22.284,47.309),(22.229,48.366)))
    p.extend(((22.119,48.817,HIGH),(21.874,49.223,HIGH),(21.37,49.468,HIGH),(20.795,49.48,HIGH)))
    walk('South Cloisters to the Lower Refectory turn',p)
    walk('Japan Monument and the Garden Room',[(x,y,LOW) for x,y in(
       (35.239,46.453),(35.472,45.202),(36.256,44.177),(37.351,43.21),
       (38.909,42.279),(39.865,41.469),(40.364,40.507),(41.019,39.753),
       (41.82,39.514),(42.992,39.551),(43.839,40.054),(44.387,41.551),
       (44.436,42.952),(44.443,43.75),(44.649,44.213),(45.343,44.394),
       (45.909,44.118),(46.176,43.441),(46.225,40.001),(46.172,36.446),
       (45.997,33.274),(45.925,30.185))])
    walk('Upper terrace, the four steps and cherry seats',[
        (20.795,49.48,HIGH),(22.189,49.482,HIGH),(23.875,49.794,HIGH),
        (26.73,50.279,HIGH),(29.026,50.323,HIGH),(32.294,50.067,HIGH),
        (34.096,49.901,HIGH),(35.038,49.509,HIGH),(35.389,48.872,HIGH),
        (35.396,STEPS_END,HIGH),(35.388,STEPS_START,LOW),(35.331,45.343,LOW),
        (34.664,44.358,LOW),(32.827,43.067,LOW),(31.958,41.521,LOW),
        (31.834,39.377,LOW),(31.597,37.79,LOW),(30.612,36.891,LOW),
        (28.226,35.668,LOW),(26.239,34.359,LOW),(24.738,34.171,LOW)])
    # A walk can be tested in isolation with the same geometry as the
    # production passage. When Student Centre is present its old camera ID
    # remains unchanged and the new flight was already sampled in prepare().
    for i,name,eye,target,l in (
      (1660,'South Cloisters approach',(31.292,28.387,2.368),(33.143,44.923,4.342),24),
      (1661,'The dome across the cherry seats',(39.316,49.909,3.049),(20.258,33.082,6.508),22.63),
      (1662,'The four broad steps',(34.919,40.085,2.218),(31.392,51.871,3.366),22),
      (1663,'Towards the Student Centre',(34.913,34.436,2.342),(32.631,53.139,7.424),20),
      (1664,'Bronze rail and spring planting',(36.837,45.774,1.699),(26.163,48.215,2.231),32),
      (1665,'Japan Monument • the kanji face',(38.263,39.497,2.171),(42.239,41.95,1.581),30.85),
      (1666,'Japan Monument • names and dates',(45.604,39.357,2.176),(42.239,41.949,1.565),27.86),
      (1667,'A name cut in stone',(40.902,41.137,2.421),(42.061,41.533,2.308),42.37),
      (1668,'Sakura against old stock',(31.306,38.943,2.377),(28.983,40.035,3.027),31),
      (1669,'A place to sit',(31.637,36.016,2.097),(26.903,41.988,1.679),32),
      (1670,'The gently rising walk',(22.346,35.257,2.316),(22.331,47.357,2.786),26),
      (1671,'Refectory turn',(22.753,47.426,2.954),(19.061,49.916,2.358),25),
      (1672,'Student Centre • upper threshold',(29.326,48.999,3.088),(35.411,54.492,4.279),19),
      (1673,'Fragments of Memory • courtyard study',(31.47,54.161,2.49),(26.479,51.536,3.154),18.213),
      (1674,'Across the canopy',(27.937,49.686,3.06),(31.713,35.185,2.765),28),
      (1675,'Bernard Katz • Garden Room',(43.831,39.328,2.348),(45.954,30.373,2.52),23),
      (1676,'The seven mapped beds',(31.869,42.102,32.462),(31.869,42.159,1.106),19.261),
      (1677,'After rain • the sleepers',(32.231,40.847,1.647),(30.68,40.264,1.367),40),
      (1678,'Three tied poles',(27.465,39.261,2.197),(25.216,38.914,2.388),23.56),
      (1679,'Early cherry flowers',(40.168,38.444,2.394),(39.743,37.787,2.852),42.59),
      (1680,'From the Student Centre landing',(35.251,54.278,4.681),(27.029,35.115,4.369),21),
      (1681,'Entering from the refectory',(21.486,49.386,2.98),(32.872,50.828,3.273),24),
      (1682,'Japan Monument • reading from the side',(43.857,39.409,2.891),(42.309,41.472,2.175),34.6),
      (1683,'The cupola between two cherries',(34.931,42.8,2.342),(-.361,15.319,23.919),48.),
      (1684,'Bronze at the fracture',(28.472,53.405,3.357),(26.687,52.561,2.895),33.5),
      (1685,'Embankment of grasses',(40.916,33.936,1.936),(20.712,45.93,4.171),26.7),
      (1686,'Spring • the attic arcade',(34.931,45.52,2.342),(-.361,15.319,23.919),56.71),
      (1687,'The vase and the sky',(29.764,53.784,2.697),(26.217,51.716,2.79),19.54),
      (1688,'Reading the year of arrival',(44.982,41.59,2.058),(42.421,41.947,2.012),36.41),
      (1689,'A bronze return above the treads',(33.691,49.628,2.157),(34.088,47.724,2.006),31.38)):
        Q.shot(i,'Japanese Garden • '+name,eye,target,l)
    for i,ev in ((1665,.18),(1666,.44),(1667,.137),(1682,.31),(1688,.52)):
        api.CAMERAS[i]['ev']=ev
    for i,d in ((1661,.059),(1663,.067),(1680,.074),(1685,.044)):api.CAMERAS[i]['shift']=d
    for i,d,t in ((1665,4.66,7.3),(1666,4.22,7.1),(1667,1.203,5.6),(1673,4.625,6.2),
                  (1677,1.587,5.3),(1678,2.07,5.4),(1679,.887,8.2),(1682,2.256,7.1),
                  (1684,1.475,4.7),(1687,3.176,6.7),(1688,2.575,5.7),(1689,1.463,5.6)):
        api.CAMERAS[i].update(focus=d,aperture=t)

def build():
    paved()
    shapes=beds()
    monument()
    public_art()
    returns()
    loggia()
    planting(shapes)
    tours()

def is_sakura(name,material):
    """Keep unrelated ground-cover flowers that share the same white and pink."""
    if material in ('pgBloom','pgPetal','pgPollen','pgAnther'):return True
    if material=='pgSnow':return name in ('Sakura petal','Windfall')
    return material=='pgPink' and name=='Bud'

def set_blossom(show=False):
    """Run after compile_scene(). September is the default. True for a spring study."""
    import bpy
    count=0
    for ob in bpy.data.objects:
        if ob.type!='MESH':continue
        if not ob.get('PG blossom'):
            mat=ob.get('finish','')
            if not mat.startswith('pg') or not is_sakura(ob.data.name.split(' • ')[0],mat):continue
            ob['PG blossom']=True
        ob.hide_render=not bool(show)
        ob.hide_viewport=not bool(show)
        count+=1
    bpy.context.scene['Japanese Garden • cherry blossom']=bool(show)
    return count

def apply_materials():
    """Metric stone, timber and leaves, linked to the city wetness controller."""
    import bpy
    set_blossom(False)
    from masonry import Surface
    green=set(LEAF)|{'pgSage','pgHolly','pgBlue','pgYew','pgBud','pgJade','pgStalk'}
    petals={'pgBloom','pgSnow','pgFlower','pgPink','pgPetal','pgPollen','pgAnther'}
    for key in PALETTE:
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree or m.node_tree.nodes.get('PG · material'):continue
        a=Surface(m);a.out.name='PG · material'
        c=a.c
        if key in set(PAVERS)|{'pgWet','pgSalt'}:
            # Same sandstone, moisture pattern and rainfall controls as the rest
            # of campus. Deep joints and tactile strips are separate meshes.
            a.ground(key)
            continue
        if key in green|petals:
            n=a.noise(a.p,17.13 if key in green else 42.2,2.97,-2017,746,'Variation')
            d=a.map(n,.252,.729,.576,1.363,-1411,668,'Sun and shade')
            col=a.mix(.683,c,d,-451,624,'Leaf veins','MULTIPLY')
            w=a.knob('Surface water',.719,-368,188)
            coat=a.map(w,.001,1.,.023,.247,-73,162,'Rain sheen')
            normal=a.bump(n,.212,.00053,574,-221,'Fine leaf relief')
            a.set(Base_Color=col,Roughness=.662 if key in green else .516,Coat_Weight=coat,
                Coat_Roughness=.281,Specular_IOR_Level=.31,Normal=normal,Sheen_Weight=.084)
            # Thin leaves and petals transmit diffuse light from behind. Keep
            # leaves double-sided. Do not use an alpha cutout.
            through=a.n('BsdfTranslucent',1807,-183,'Backlit tissue')
            a.connect(through.inputs['Color'],col)
            blend=a.n('MixShader',2123,368,'Petal transmission')
            a.inputs(blend,.24 if key in green else .285,a.bsdf.outputs[0],through.outputs[0])
            a.out.location=(2424,497);a.connect(a.out.inputs['Surface'],blend.outputs[0])
            continue
        if key in ('pgBark','pgTwig','pgBamboo'):
            q=a.vector(a.p,(1.504,1.492,.887),-2288,921,'Bark mapping')
            grain=a.tex('trident_maple_bark_Diffuse',q,-1921,1208,False,True)
            h=a.tex('trident_maple_bark_Displacement',q,-1889,625,True,True)
            col=a.mix(.153 if key=='pgBamboo' else .569,c,grain,-736,567,'Bark pigment')
            normal=a.bump(h,.366,.012,361,31,'Lenticel relief')
            a.set(Base_Color=col,Roughness=.826,Normal=normal)
            continue
        if key in WOOD or key=='pgVeneer':
            # Longitudinal cuts on the running and return boards.
            x,y,z=a.xyz(a.normal,-2541,821)
            b=a.calc('ABSOLUTE',x,None,-2282,646)
            u=a.vector(a.p,(1.112,20.341,38.452),-2333,1347,'Flat cut')
            v=a.vector(a.p,(20.146,1.544,42.089),-2322,991,'Cross return')
            direction=a.mix(b,u,v,-2004,998,'Grain along boards')
            micro=a.noise(direction,3.87,4.261,-1743,792,'Annual bands',.718)
            light=a.map(micro,.306,.696,.291,1.976,-1267,788,'Tannin')
            dry=a.mix(.861,c,light,-893,879,'Cut fibres','MULTIPLY')
            soak=a.noise(a.p,1.857,3.53,-1499,77,'Leaching',.653)
            bare=a.map(soak,.216,.758,.039,.616,-955,286,'Grey weathering')
            pigment=a.mix(bare,dry,(.148,.139,.121,1.),-138,793,'Leached oak')
            water=a.knob('Surface water',.89,-981,-119)
            sheen=a.map(micro,.333,.721,.158,.461,-635,-264)
            film=a.calc('MULTIPLY',water,sheen,-411,-268,'Water trapped in grain')
            a.set(Base_Color=a.snow(pigment),Roughness=.626,Coat_Weight=film,Coat_Roughness=.264,
                 Normal=a.bump(micro,.334,.0027,261,214,'Open grain'))
            continue
        if key in ('pgSchist','pgRock','pgGrey','pgGranite','pgMarble','pgSpeckle'):
            polished=key=='pgSchist';pale=key=='pgMarble'
            n=a.noise(a.p,284 if not pale else 41.3,3.869,-2166,979,'Aggregate')
            d=a.map(n,.283,.698,.542,1.568,-1712,838,'Granite grain')
            n2=a.noise(a.p,9.225 if pale else 37.727,4.4,-2128,433,'Vein')
            streak=a.map(n2,.274,.701,.547,1.327,-1714,423,'Mottled surface')
            col=a.mix(.841,c,d,-1327,784,'Quartz','MULTIPLY')
            col=a.mix(.817 if pale else .281,col,streak,-898,812,'Feldspar','MULTIPLY')
            n3=a.noise(a.p,486.215,2.971,-2166,-171,'Mica flecks')
            speck=a.map(n3,.572,.783,.0,.22 if polished else .61,-1452,-76,'Flake edges')
            col=a.mix(speck,col,(.104,.105,.113,1.) if not polished else (.132,.112,.083,1),-408,715,'Individual minerals')
            if polished:
                a.set(Base_Color=col,Roughness=.178,Coat_Weight=.338,Coat_Roughness=.123,IOR=1.612,
                      Normal=a.bump(n,.212,.00014,238,126,'Honed polish'))
            else:
                water=a.knob('Surface water',.811,-915,133)
                film=a.map(water,.0,1.,.066,.314,-533,68,'Thin film')
                a.set(Base_Color=a.snow(col),Roughness=.399 if pale else .664,Coat_Weight=film,Coat_Roughness=.228,
                    Normal=a.bump(n,.366,.00049 if pale else .0016,268,87,'Dressed granite'))
            continue
        if key in ('pgGilt','pgLetter','pgChisel','pgSide'):
            # A little sulphide darkening on metal, not emissive lettering.
            n=a.noise(a.p,96.,2.135,-1691,596,'Worn edge')
            s=a.map(n,.18,.741,.559,1.239,-1183,426,'Patina')
            a.set(Base_Color=a.mix(.453,c,s,-532,652,'Gold leaf','MULTIPLY'),Metallic=.327 if key=='pgGilt' else .124,
                  Roughness=.452,Coat_Weight=.053)
            continue
        if key in ('pgPorcelain','pgWhite'):
            n=a.noise(a.p,51.3,3.25,-1529,796,'Clay patina')
            s=a.map(n,.21,.743,.876,1.084,-1047,421)
            col=a.mix(.821,c,s,-573,675,'Ceramic texture','MULTIPLY')
            a.set(Base_Color=col,Metallic=.063,Coat_Weight=.178,Roughness=.361,
                Coat_Roughness=.24,Normal=a.bump(n,.247,.00037,355,331,'Clay skin'))
            continue
        if key=='pgLamp':
            a.set(Base_Color=c,Emission_Color=c,Emission_Strength=.812,Roughness=.368)
            continue
        if key=='pgPanel':
            a.set(Base_Color=c,Metallic=.786,Roughness=.143,Coat_Weight=.227)
            continue
        if key in ('pgIron','pgSteel','pgZinc','pgBronze','pgSteelDoor'):
            n=a.noise(a.p,32.74,4.376,-1924,488,'Occluded weather')
            t=a.map(n,.318,.72,.0,.181,-1406,349,'Oxide')
            col=a.mix(t,c,(.134,.095,.052,1),-619,626,'Exposed steel')
            a.set(Base_Color=col,Roughness=.438 if key!='pgSteelDoor' else .392,
                Metallic=.773 if key!='pgSteelDoor' else .477,Normal=a.bump(n,.281,.00086,365,142,'Patina'))
            continue
        granular=key in STOCK or key in ('pgLoam','pgLime','pgDeck','pgBrown')
        n=a.noise(a.p,66.78 if granular else 24.7,3.68,-1805,619,'Pores')
        tint=a.map(n,.234,.74,.591,1.35,-1381,446,'Local tones')
        col=a.mix(.612 if granular else .417,c,tint,-778,687,'Weathered face','MULTIPLY')
        a.set(Base_Color=a.snow(col)if granular else col,Roughness=.787 if granular else .618,
              Normal=a.bump(n,.461,.0022 if granular else .00041,325,302,'Contact grain'))

