"""True Gordon Street arcade, the hotel elevations, ironwork and roof profiles."""
from maths14_parts import *
from shapely import box as slab,Polygon,constrained_delaunay_triangles
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
HALF=13.900260
ORI=12.24226
ARCH=(-8.337,-4.063,0.,4.063,8.337)
# The central springing line abuts the top of the open doors.
SPR=2.375
R=.879
SILL=.848
HEAD=3.561

def sheet(f,area,d,D,m,n='Coursed wall'):
    """Closed skin with shared returns. Holes, lintels and sills are three
    dimensional through the wall depth. Winding follows the street normal."""
    if area.is_empty or area.area<.000001:return
    if area.geom_type!='Polygon':
        for a in getattr(area,'geoms',()):sheet(f,a,d,D,m,n)
        return
    area=orient(area,sign=1)
    lut={};faces=[];vs=[]
    def idx(k,a):
        if(k,a)not in lut:
            lut[k,a]=len(vs)
            vs.append(f.p(k[0],a,k[1]))
        return lut[k,a]
    for a in constrained_delaunay_triangles(area).geoms:
        pts=list(orient(a,sign=1).exterior.coords)[:-1]
        faces.extend([tuple(idx(p,d) for p in reversed(pts)),tuple(idx(p,D)for p in pts)])
    for a in [area.exterior]+list(area.interiors):
        pts=list(a.coords)
        for p,q in zip(pts,pts[1:]):faces.append((idx(p,d),idx(q,d),idx(q,D),idx(p,D)))
    g.mesh(n,vs,faces,k(m))

def head(u,r,z=SPR,a=SILL):
    return Polygon([(u-r,a),(u+r,a)]+[(u+r*cos(pi*i/24),z+r*sin(pi*i/24))for i in range(25)])

def coursed(f,l,h,holes,side=False):
    skin=slab(l,-.182,h,4.063).difference(unary_union(holes))
    sheet(f,skin,-.232 if not side else -.185,.016,'Red','Bonded brickwork')
    if not side:sheet(f,skin,-.269,-.229,'White','Plaster soffit')
    # Deep grey-cream bands are blocks with individual keyed joints and
    # slightly varying stone. Between them the bond stays legible.
    for z in (.188,.780,1.372,1.964,2.556,3.148,3.740):
        x=l
        while x<h-.001:
            X=min(h,x+RNG.uniform(.914,1.556))
            if h-X<.35:X=h
            sheet(f,slab(x+.004,z-.151,X-.004,z+.151).intersection(skin),
                  .011,.047+RNG.uniform(-.004,.004),RNG.choice(STONES),'Repaired ashlar band')
            x=X
    sheet(f,slab(l,.025,h,.129).intersection(skin),.017,.077,'Brown','Base damp course')

def sashwork(f,u,x,z,w,h,cols=3,rows=4,m='Pane1',trim='Egg',inside=False):
    # Each sash has an independent frame, glazing plane and parting bead.
    lo=z-h/2
    f.beadframe(u,x,z,w,h,.123,.051,trim,'Box sash')
    for i in range(2):
        c=lo+h*(.25+.5*i);d=x-.011+.034*i
        f.b(u,d-.026,c,w-.106,.013,h/2-.071,m,'Glass')
        f.beadframe(u,d,c,w-.095,h/2-.046,.07,.028,trim,'Sliding light')
        for j in range(1,cols):
            f.b(u+(w-.138)*(j/cols-.5),d+.019,c,.022,.034,h/2-.082,trim,'Vertical glazing bars')
        for j in range(1,rows//2):
            f.b(u,d+.012,c+(h/2-.092)*(j/(rows//2)-.5),w-.154,.043,.022,trim,'Horizontal glazing bars')
    f.b(u,x+.017,z,w-.056,.122,.051,trim,'Meeting rail')
    if w>1.12:f.b(u,x+.016,z,.048,.083,h-.091,trim,'Mullion')
    if inside:
        f.b(u,x-.089,z,w*.147,.057,.023,'Bronze','Fastener')
        f.b(u,x-.189,lo-.031,w+.183,.276,.063,'Skirt','Window board')
    f.b(u,.114,lo-.041,w+.13,.302,.104,'Brown','Stone sill')
    f.b(u,.163,lo+.013,w+.094,.228,.022,'Lead','Lead flashing')
    f.b(u,.232,lo-.077,w+.113,.062,.033,'Soot','Drip groove')

def fan(f,c,word,door,side=False):
    # Alternating radial sign panels and central clear half-disc on the
    # Students' Union shop and cafe. Letters follow each fan's rays.
    q=f.at(c)
    outer=R-.041
    trim='Blacktrim' if door else 'Egg'
    a=-.048 if not door else -.005
    if not door:
        sashwork(q,0,-.104,(SPR+SILL)/2,2*R,SPR-SILL,4,4,'Warmglass' if not side else 'Pane2',inside=True)
        if not side:
            for u in(-.545,-.212,.218,.54):
                q.b(u,-.106,SILL+.141,.252,.023,.168,'Marine','Kick vinyl')
                q.b(u,-.096,SILL+.189,.172,.017,.018,'Egg','Counter tag')
        q.b(0,.064,SILL-.116,2*R+.21,.461,.107,'Portland','Window sill')
        q.b(0,.101,SILL-.182,2*R+.11,.258,.031,'Drip','Sill shadow')
    # Arch frame, fan and central radial stays
    q.arc(0,SPR,outer,R+.012,a-.076,a+.022,trim,'Arched sash',N=24)
    q.arc(0,SPR,0,outer-.018,a-.081,a-.065,'Clear' if door else ('FanMist' if side else 'Warmglass'),'Fanlight',N=20)
    q.b(0,a-.012,SPR,2*R,.145,.074,trim,'Spring bar')
    r=.392
    q.arc(0,SPR,r-.014,r+.022,a-.018,a+.019,trim,'Fan central ring',N=16)
    q.b(0,a-.019,SPR+r/2,.034,.053,r,trim,'Centre ray')
    for j in range(5):
        t=j*pi/4
        q.tube((r*cos(t),a,SPR+r*sin(t)),(outer*cos(t),a,SPR+outer*sin(t)),.018,trim,'Radial bar',6)
        if not j or j==4 or not door:continue
        q.tube((0,a-.051,SPR),(r*cos(t),a-.051,SPR+r*sin(t)),.013,trim,'Inner ray')
    if not word:return
    for j,ch in enumerate(word):
        t=pi-(j+.5)*pi/4
        q.arc(0,SPR,r+.021,outer-.018,a-.054,a-.034,
              'FanHoney'if word[0]=='C' else 'FanMist','Fan tile',pi-(j+1)*pi/4+.024,pi-j*pi/4-.024,5)
        q.label(.492*cos(t),a-.019,SPR+.492*sin(t),ch,.259,'Print',.01,.007,t-pi/2)
    # The sign is also readable as a silhouette from inside.
    q.arc(0,SPR,outer-.026,outer,a-.082,a+.014,trim,'Inner arch bead',N=20)

def portal(f,u,door=False):
    q=f.at(u)
    for j in range(13):
        a=j*pi/13+.003;b=(j+1)*pi/13-.003
        high=R+(.345 if j==6 else .286 if j%2==0 else .23)
        q.arc(0,SPR,R+.012,high,-.031,.224 if j%2==0 else .135,
              RNG.choice(STONES),'Splayed voussoir',a,b,2)
    q.arc(0,SPR,R-.012,R+.026,-.096,.163,'Sand','Soffit line',N=26)
    q.arc(0,SPR,R+.031,R+.057,.151,.186,'Cream','Arch bead',N=26)
    q.shape([(-.096,SPR+.803),(.096,SPR+.803),(.17,SPR+1.214),(-.17,SPR+1.214)],
            .172,.281,'Portland','Projecting keystone')
    for s in (-1,1):
        base=-.008 if door else SILL-.151
        q.b(s*(R+.087),.057,(base+SPR)/2,.196,.284,SPR-base,'Sand','Revealed jamb')
        q.b(s*(R+.029),.171,(base+SPR)/2,.044,.063,SPR-base,'Portland','Internal arris')
        for z in (.188,.780,1.372,1.964):
            if z<base-.1:continue
            q.b(s*(R+.217),.144,z,.43,.216,.299,RNG.choice(STONES),'Quoin block')
            q.b(s*(R+.228),.241,z-.137,.439,.04,.023,'Drip','Weather line')
        q.b(s*(R+.167),.129,SPR-.022,.364,.197,.145,'Brown','Springer')
        q.b(s*(R+.177),.173,SPR+.042,.403,.224,.049,'Portland','Spring cap')
        if door:
            q.b(s*1.316,.063,1.699,.176,.231,3.305,'Sand','Stone dress')
            for z,w in((.223,.336),(2.658,.259),(2.737,.291),(2.781,.324)):
                q.b(s*1.312,.182,z,w,.251,.046,'Portland','Impost collar')

def arcade():
    section('01 Five stone arches • Gordon Street')
    l=HALF
    holes=[head(x,R,SPR,SILL if x else -.29)for x in ARCH]
    for s in(-1,1):holes.append(slab(s*ORI-1.23,-.07,s*ORI+1.23,3.421))
    coursed(FR,-l,l,holes)
    for i,c in enumerate(ARCH):
        portal(FR,c,not c)
        fan(FR,c,('SHOP' if c<0 else 'CAFÉ' if c>0 else None),not c)
    # GF mass behind the preserved upper floors, plaster deeper in the L.
    section('02 Gower Place • masonry returns')
    for i in range(1,8):
        f,w=edge(outline[i],outline[(i+1)%8])
        if i in (1,3):
            places=(3.985,6.976,11.976)if i==1 else (2.154,4.978,8.907)
            arcs=[head(x,R)for x in places]
            coursed(f,0,w,arcs,True)
            for j,u in enumerate(places):
                portal(f,u)
                fan(f,u,None,False,True)
            f.wall(.0,w,-.18,.0,4.061 if i==3 else 10.684,14.974,'Red','Return backing')
            f.wall(0,w,-.265,-.214,-.14,3.557,'White','Ground lining')
            for z,t,h,m in ((3.583,.156,.062,'Soot'),(3.678,.226,.137,'Brown'),
                            (3.912,.224,.328,'Sand'),(4.095,.278,.066,'Lathe'),(4.174,.312,.036,'Lead')):
                f.b(w*.5,t/2,z,w+.078,t,h,m,'Gower Place string')
            for u in places:
                f.b(u,.059,SILL-.376,1.638,.103,.41,'Cast','Vent panel')
                f.b(u,.124,SILL-.384,.178,.044,.119,'Iron','Air brick')
                for j in range(3):f.b(u,.147,SILL-.418+j*.031,.162,.021,.012,'Brown','Vent blade')
            for z in(5.51,9.78):
                f.b(1.889,.063,z,.278,.084,.341,'Soot','Brick vent')
                for j in range(6):f.b(1.889,.117,z-.123+j*.047,.262,.049,.023,'Bronze','Vent fin')
        else:
            f.wall(-.006,w+.006,-.18,.0,-.221,14.974,'Stock'if i>=5 else 'Red','Enclosure')
            f.wall(0,w,-.268,-.185,-.07,3.553,'White','Internal plaster')
    # The 1st-2nd floor side of Advice is already perforated in section 712.
    # Do not plug it with new masonry. Wrap the exposed return of the recess.
    f,w=edge(outline[2],outline[3])
    for z in(.188,.780,1.372,1.964,2.556,3.148,3.74):
        f.b(w/2,.026,z,w+.014,.067,.298,RNG.choice(STONES),'Return course')

def rubbed(f,x,w,z,amount=11):
    # Radial rubbed headers above a flat opening. Joints grow very slightly
    # towards the outer arris and the bed shows through between the bricks.
    pitch=(w+.043)/amount
    for i in range(amount):
        a=(i-.5*amount)*pitch+.003;b=a+pitch-.006
        f.shape([(x+a,z),(x+b,z),(x+b*1.166,z+.228),(x+a*1.166,z+.228)],.063,.104,
                RNG.choice(RED),'Gauged brick')
    f.b(x,.069,z-.007,w+.052,.069,.021,'Soot','Lintel edge')

def tower():
    section('03 Six bays • white sliding sashes')
    for floor in range(1,7):
        z=levels[floor]+(1.958 if floor<4 else 1.64)
        lo=(4.062,7.168,10.684,14.974,18.459,21.901)[floor-1]
        hi=(7.168,10.684,14.974,18.459,21.901,25.435)[floor-1]
        h=2.026 if floor<4 else 2.022
        w=1.312 if floor<4 else 1.346
        holes=[slab(x-w/2,z-h/2,x+w/2,z+h/2)for x in bays]
        holes.extend(slab(s*ORI-1.222,lo-.02,s*ORI+1.222,hi+.01)for s in(-1,1))
        skin=slab(-HALF,lo,HALF,hi).difference(unary_union(holes))
        if floor<4:
            back=skin if floor==3 else skin.intersection(slab(-14.,lo-.01,4.221,hi+.01))
            sheet(FR,back,-.183,.0,'Red','Front backing')
        sheet(FR,skin,-.004 if floor<=3 else .006,.068,'Red','Red facing brick')
        for j,x in enumerate(bays):
            if floor<4 and not (floor==2 and x>4.221):
                # The Phineas lining and student advice partitions are
                # preserved. The window shader is reflective in those bays.
                sashwork(FR,x,.048 if floor==1 and x>4.221 else -.019,z,w,h,4 if floor==3 else 3,4,
                         ('Pane1','Skyroom','Pane2','Pane3')[(j+2*floor)%4])
            if floor==2 and x>4.221 or floor>=4:
                FR.b(x,.195,z-h/2-.032,w+.139,.116,.045,'Lead','Rolled apron')
            rubbed(FR,x,w,z+h/2+.007)
    for z,h,d,m in((18.402,.042,.127,'Drip'),(18.529,.217,.136,'Sand'),
                    (18.656,.039,.167,'Portland'),(18.694,.039,.181,'Lead')):
        FR.b(0,d/2,z,HALF*2+.035,d,h,m,'Fifth floor sill course')
    # Slender, dark rainwater pipes photographed between the window axes.
    for x,r in ((-9.61,.03),(-6.174,.018),(2.88,.016),(6.408,.029),(13.661,.063)):
        FR.tube((x,.132,4.112),(x,.132,25.397),r,'Iron','Rain head',8)
        for j in range(9):
            a=4.721+2.384*j
            FR.tube((x,.132,a),(x,.132,a+.064),r+.012,'Lead','Socket',8)
            FR.b(x,.085,a+.028,.047,.096,.043,'Iron','Pipe clip')

def bayshape():
    section('04 Canted bays • keyed corner bands')
    for s in(-1,1):
        u=s*ORI
        pts=[(u-1.297,0),(u-.711,-.769),(u+.711,-.769),(u+1.297,0)]
        polygon(pts,-.132,.096,'Concrete','Bay seat')
        for a,b in ((3.407,3.599),(10.634,10.816),(14.903,15.069)):
            polygon(pts,a,b,'Sand','Bay head')
        for j in range(3):
            t,w=edge(pts[j],pts[j+1])
            f=t.at(w/2)
            width=.707*w if j!=1 else w-.334
            for n in range(7):
                h=(1.974 if n<4 else 1.992) if n else 1.817
                z=(levels[n]+(1.911 if n<4 else 1.644)) if n else 1.778
                bottom=z-h/2;top=z+h/2
                included=(n>=4 or s>0 and n in(1,2))
                lo=(-.118,3.599,7.168,10.684,14.974,18.459,21.901)[n]
                hi=(3.599,7.168,10.684,14.974,18.459,21.901,25.823)[n]
                shape=slab(-w/2-.013,lo,w/2+.013,hi).difference(slab(-width/2,bottom,width/2,top))
                sheet(f,shape,.012 if included else -.178,.073,'Red','Bay return')
                if not included:
                    sashwork(f,0,-.022,z,width,h,2 if j==1 else 1,4,
                            'Warmglass' if not n else ('Pane2'if(n+j)%3 else'Pane3'),inside=not n)
                # Ashlar belts step around all three facets. Each is splayed
                # into a short alternating corner bond. Separate keystones
                # project over the headers, even on the narrow side windows.
                sheet(f,slab(-w/2-.039,top+.008,w/2+.039,min(top+.298,hi)).intersection(shape),
                      .069,.128,'Sand','Bay lintel')
                f.shape([(-.084,top-.002),(.084,top-.002),(.136,top+.406),(-.136,top+.406)],
                        .103,.195,'Portland','Wedge')
                if n:
                    f.b(0,.098,bottom-.153,w+.079,.128,.239,'Sand','Bay apron')
                    f.b(0,.119,bottom-.281,w+.107,.12,.051,'Drip','Bay apron drip')
                    f.b(0,.168,bottom-.061,w+.174,.171,.055,'Lead','Bay string')
                for u in(-1,1):
                    jx=u*(w+width)/4
                    for c in range(3):
                        z0=bottom+.278+.595*c
                        f.b(jx+u*.011,.104,z0,(w-width)/2+.038,.091,.293,
                              RNG.choice(STONES),'Alternating quoin')
                if n==0:
                    for z0 in(.188,.78,3.148,3.740):
                        f.b(0,.101,z0,w+.053,.092,.261,'Brown','Lower quoin')
            for z0,h,t,m in((3.584,.061,.157,'Lathe'),(3.654,.063,.187,'Soot'),(3.829,.291,.194,'Brown'),
                             (4.013,.076,.218,'Drip'),(4.096,.086,.266,'Lead')):
                f.b(0,t/2,z0,w+t*.716,t,h,m,'Bay entablature')

def corbel(x,detail=True):
    # View from one side. The casting comprises a serpentine solid core
    # plus two raised fillets, curled ends, anthemion bosses and egg moulding.
    f=Face(x,0,-pi/2)
    outline=[(.125,3.522),(1.386,3.522),(1.457,3.412),(1.388,3.301),
             (1.209,3.316),(1.119,3.391),(.951,3.355),(.729,3.205),
             (.482,3.047),(.283,2.986),(.139,3.019),(.071,3.156),(.111,3.348)]
    f.shape(outline,-.105,.105,'Cast','Scroll core')
    f.b(.773,.0,3.533,1.519,.312,.056,'Sand','Abacus')
    f.b(.782,.0,3.593,1.582,.423,.073,'Portland','Cornice')
    for side in(-1,1):
        if not detail and side<0:continue
        d=side*.114
        route=[(.165,d,3.057),(.292,d,3.028),(.484,d,3.091),(.726,d,3.254),
               (.946,d,3.389),(1.144,d,3.437),(1.272,d,3.428)]
        f.path(route,.021,'Portland','Raking bead')
        for a,z,r,sgn in((.277,3.211,.175,1),(1.287,3.379,.102,-1)):
            f.tube((a,side*.087,z),(a,side*.135,z),r*.82,'Sand','Scroll drum',12)
            spiral=[]
            for j in range(21):
                phase=(-1.9 if sgn==1 else .901)-sgn*j*pi/7.6
                dist=r*(1.-j*.044)
                spiral.append((a+dist*cos(phase),side*(.131+j*.001),z+dist*sin(phase)))
            f.path(spiral,.022,'Portland','Scroll bead',5)
        for i in range(14):
            f.b(.09+i*.105,.138*side,3.521,.062,.063,.081,'Brown','Dentil')
        if detail:
            for i in range(9):
                z=3.575
                f.tube((.118+i*.163,.184*side,z),(.118+i*.163,.222*side,z),.048,
                        'Sand','Egg mould',6,.031)
            for k in range(6):
                t=k*pi/3+.087
                f.tube((.533,d,3.348),(.533+.094*cos(t),d*1.21,3.348+.081*sin(t)),.028,'Portland','Petal',5,.008)
            f.tube((.533,d,3.348),(.533,d*1.396,3.348),.033,'Brown','Rosette',8)
    for j in range(7):
        p=.355+.11*j
        f.tube((p,-.079,3.034+.545*(p-.355)),(p,.094,3.034+.545*(p-.355)),.031,'Sand','Leaf ribs',6)

def canopy():
    section('05 Stone balcony • cast scrolls and steel outriggers')
    lo=-11.063;hi=11.063
    for z,h,b,m in((3.611,.063,1.49,'Plate'),(3.704,.129,1.514,'Drip'),
                     (3.893,.269,1.518,'Brown'),(4.034,.039,1.57,'Sand'),
                     (4.091,.078,1.621,'Lead'),(4.144,.025,1.578,'Lathe')):
        FR.b(0,b/2,z,hi-lo,b,h,m,'Sheltering cornice')
    for i in range(24):
        x=lo+(i+.5)*(hi-lo)/24
        FR.b(x,1.539,3.887,(hi-lo)/24-.011,.055,.241,
             RNG.choice(('Sand','Cast','Brown','Cast')),'Balcony facing')
        FR.b(x,.756,3.568,(hi-lo)/24-.006,1.384,.036,'Plate','Metal soffit')
        if i%2:
            FR.b(x,.904,3.538,.142,.162,.031,'Lead','Soffit plate')
            rod(x,-.904,3.518,.032,.021,'Steel','Fixing',6)
    FR.b(0,.771,3.522,.763,.542,.052,'Lead','Door light housing')
    FR.b(0,.771,3.495,.717,.508,.018,'Opal','Globe diffuser')
    for s in (-1,1):
        for x in (1.502,2.017,10.116,10.499):corbel(x*s,x<2.5)
        for x in(3.044,4.975,5.475,7.253,8.002,9.375):
            q=Face(s*x,0,-pi/2)
            q.shape([(.007,3.213),(.114,3.208),(1.443,3.432),(1.45,3.57),(.007,3.57)],
                    -.029,.029,'Plate','Tapering web')
            q.shape([(.058,3.188),(1.482,3.424),(1.482,3.463),(.058,3.225)],
                    -.093,.093,'Zinc','Lower flange')
            FR.b(s*x,.756,3.579,.242,1.47,.054,'Steel','Anchor plate')
            FR.tube((s*x,.23,4.989),(s*x,1.41,4.013),.042,'Steel','Raking steel tie')
            FR.b(s*x,.137,4.991,.138,.261,.123,'Nickel','Anchor cleat')
        for x in (1.753,9.746):
            q=FR.at(x*s)
            q.tube((0,.157,.088),(0,.157,3.093),.046,'Iron','Fall pipe',9)
            q.path([(0,.157,3.091),(0,.214,3.231),(0,.479,3.432),(0,.477,3.581)],.052,'Iron','Dog leg')
            for z in(.231,1.476,2.874):
                q.tube((0,.157,z),(0,.157,z+.049),.064,'Black','Joint')
                q.b(0,.081,z+.016,.057,.135,.043,'Steel','Band')
    # Two independent cloth flags, small bow and gravity fold modelled with
    # ruled mesh (no flat cut-out sprites or texture billboards).
    for s in(-1,1):
        x=s*2.19
        FR.tube((x,1.173,4.044),(x,3.108,6.269),.035,'Nickel','Flagpole',10)
        ball(x,-3.112,6.274,.057,'Bronze','Top finial')
        v=[];a=[]
        for i in range(9):
            t=i/8
            for j in range(7):
                r=j/6
                v.append((x+s*(.186*sin(5.21*r+1.813*t)+.112)*r,-3.02+.921*t-.189*r,
                          6.159-1.057*t-r*(1.055+.092*cos(5.82*t))))
                if i*j:
                    ix=i*7+j
                    a.append((ix-8,ix-7,ix,ix-1))
        g.mesh('Union flag • folds',v,a,k('Flag'if s<0 else'CreamFlag'),True)

def rail(a,b,y,base,sill=True):
    span=b-a;count=ceil(span/1.66)
    if sill:rect((a+b)/2,y,base-.074,span+.041,.171,.151,'Brown','Rail kerb')
    for z in (.111,.977):
        rect((a+b)/2,y,base+z,span,.031,.043,'Iron','Flat lower bar')
    rect((a+b)/2,y,base+1.038,span,.052,.038,'Iron','Top rail')
    for j in range(count+1):
        x=a+j*span/count
        rect(x,y,base+.537,.047,.052,1.079,'Iron','Cast standard')
        rect(x,y,base+.031,.084,.097,.101,'Black','Shoe')
        if j<count:
            n=ceil((span/count)/.132)
            for i in range(1,n):
                u=x+i*span/count/n
                rect(u,y,base+.514,.021,.021,1.008,'Iron','Picket')
    for x in(a+.101,b-.101):
        Face(x,y).arc(0,base+1.063,.1,.136,-.023,.023,'Iron','Crook',N=13)
        for u in(-.118,.118):
            rect(x+u,y,base+1.035,.037,.042,.081,'Iron','Loop tang')
            rod(x+u,y,base+1.034,.046,.026,'Black','Collar')
        for i in(-1,1):ball(x+i*.118,y,base+.983,.032,'Iron','Pendant')

def approach():
    section('06 Footbridge • cranked handrails and areaway')
    # Retain the shared 81 mm indoor datum of the older campus; the three
    # transverse stair noses therefore have a deliberately compressed rise.
    block(-1.131,1.155,-1.918,-.082,.044,.107,'Concrete','Stone threshold')
    for x in (-.621,.651):rect(x,-1.167,.108,.008,1.235,.004,'Joint','Setting joint')
    for i in range(3):
        x=-2.04+i*.304
        rect(x+.152,-1.112,.026+i*.013,.306,1.502,.107,'Portland','Stone step')
        rect(x+.069,-1.112,.079+i*.013,.031,1.453,.006,'Steel','Step strip')
    for j in (-1,1):
        x=-1.61
        if j<0:continue
        rect(x,-1.894,.132,1.782,.227,.185,'Portland','Parapet base')
        rect(x,-1.898,.409,1.764,.168,.415,'Sand','Parapet')
        rect(x,-1.904,.637,1.862,.229,.071,'Repair','Coping')
        rect(x,-1.908,.861,1.787,.019,.399,'Toughened','Glass stop')
        for u in(-.879,.886):
            rect(x+u,-1.907,.868,.036,.071,.437,'Iron','U channel')
        rect(x,-1.906,1.087,1.865,.096,.048,'Iron','Grip')
    q=Face(-1.61,-1.929)
    q.b(0,0,.777,1.739,.022,.295,'BlueSign','Blue screen')
    q.label(0,.015,.731,'STUDENTS’ UNION UCL',.111,'Ivory',.017,.002,limit=1.63)
    Face(-1.61,-1.884,pi).label(0,.013,.778,'see you',.151,'Print',.017,0)
    # Lateral ramp to the right of the main doorway. Thin ribs leave the
    # top surface walkable in the game, the rail back is held off the wall.
    x,X=1.148,10.589;z,Z=.107,.064
    a=atan2(z-Z,X-x)
    rect((x+X)/2,-1.056,(z+Z)/2-.037,X-x,1.124,.074,'Steel','Ramp tray',(0,a,0))
    for i in range(167):
        t=(i+.5)/167
        rect(x+t*(X-x),-1.057,z+(Z-z)*t+.002,.016,1.109,.011,'Lathe','Non-slip rib')
    for y in(-.499,-1.613):
        wire((x,y,z+.98),(X,y,Z+.98),.027,'Steel','Brushed handrail',10)
        for i in range(9):
            t=i/8;u=x+t*(X-x)
            rod(u,y,z+(Z-z)*t+.486,.02,.964,'Iron','Ramp post',7)
            wire((u,y,z+(Z-z)*t+.874),(u,y+.121,z+(Z-z)*t+.874),.013,'Steel','Bracket')
    for a,b in ((-13.82,-2.572),(1.146,10.579),(10.637,12.376)):rail(a,b,-1.913,.121)
    # The measured crossing rounds this corner. Keep the inherited 1092
    # route clear with a splayed end rather than a projecting rectangular end.
    f,w=edge((12.376,-1.913),(13.684,-.641))
    for i in range(15):f.b((i+1)*w/15,0,.642,.022,.025,1.051,'Iron','Splayed ironwork')
    for z in(.237,1.112,1.159):f.b(w/2,0,z,w,.042,.031,'Iron','Splayed rail')
    f.b(w/2,0,.058,w,.169,.141,'Brown','Splayed plinth')
    for i in range(5):rect(13.684,-.641+.12*i,.642,.022,.025,1.051,'Iron','End railing')
    for z in(.237,1.112,1.159):rect(13.684,-.373,z,.041,.584,.032,'Iron','Return')
    for x in(-13.811,):
        for i in range(9):rect(x,-.965+i*.112,.618,.023,.025,1.077,'Iron','Return bar')
        for z in(.212,1.139):rect(x,-1.395,z,.042,1.061,.034,'Iron','Return')
    for x,w in((-12.256,2.418),(11.543,1.536)):
        rect(x,-1.322,.055,w,.889,.034,'Iron','Grating')
        for i in range(24):rect(x-w/2+(i+.5)*w/24,-1.332,.078,.019,.813,.018,'Lathe','Grid')
    # Original blue historic plaque and two dark Students' Union plates.
    section('07 Entrances • lettering and street plates')
    for s in(-1,1):
        f=FR.at(s*1.423,.261)
        f.b(0,.014,1.849,.543,.082,.709,'Sand','Plaque support')
        f.b(0,.067,1.859,.509,.038,.663,'Marine','Acrylic entrance sign')
        f.label(0,.092,2.004,'25 Gordon Street',.041,'Ivory',.003,0,limit=.456)
        f.label(0,.092,1.905,'University College',.046,'Ivory',.002,0,limit=.456)
        f.label(0,.092,1.829,'London Union',.047,'Ivory',.002,0)
        f.label(.122,.093,1.562,'UCL',.071,'Ivory',.007,.001)
        for u in(-.219,.219):
            for z in(1.576,2.134):f.disk(u,.101,z,.012,.021,'Nickel','Fixing',8)
        f=FR.at(s*2.328)
        f.b(0,.107,2.104,.086,.147,.244,'Black','Wall light')
        f.b(0,.123,1.979,.073,.098,.022,'Opal','Lens')
    # Footpath sandwich board, placed to leave the call pad accessible.
    q=Face(1.261,-.331,.057)
    q.b(0,0,.551,.504,.105,.84,'Seat','Chalk board')
    q.b(0,.061,.565,.454,.035,.777,'Black','Slate')
    for u in(-.206,.206):q.b(u,.034,.172,.05,.204,.126,'Seat','Feet')
    for t,z,s in (('OPEN',.717,.129),('TO ALL',.564,.10),('COME',.417,.114),('IN!',.282,.149)):
        q.label(0,.086,z,t,s,'Ivory',.045,.002,limit=.411)
    f=FR.at(6.124)
    f.disk(0,.094,2.591,.233,.075,'Ivory','Plaque edge',28)
    f.disk(0,.102,2.591,.218,.041,'Blue','Blue plaque',28)
    for i in range(6):
        f.b(0,.112,2.503+.039*i,.269-.032*abs(i-3),.011,.012,'Ivory','Inscription')
    # The street corner is specifically labelled on both bearings.
    for f,txt,u,w,z,d in ((FR,'GORDON STREET',12.235,1.336,3.855,.989),
                          (Face(HALF,0,pi/2),'GOWER PLACE',.851,1.117,3.248,.104)):
        q=f.at(u,d)
        q.b(0,0,z,w,.047,.271,'Ivory','Street plate')
        q.beadframe(0,.027,z,w+.012,.284,.021,.012,'Black','Street frame')
        q.label(0,.036,z-.041,txt,.109,'Print',.039,.002,limit=w-.053)
    q=Face(ORI-1.297,0,atan2(-.769,.586))
    q.b(.467,.218,3.854,.593,.046,.26,'Ivory','Borough')
    q.label(.467,.256,3.823,'CAMDEN',.091,'Print',.024,.002)

def skyline():
    section('08 Dentil cornice • iron balustrade')
    for z,h,d,m in((25.18,.073,.135,'Cast'),(25.249,.061,.211,'Soot'),
                     (25.442,.305,.275,'Brown'),(25.613,.059,.462,'Cast'),
                     (25.682,.079,.544,'Drip'),(25.781,.122,.647,'Lathe'),
                     (25.859,.048,.701,'Lead')):
        FR.b(0,d*.5,z,2*HALF+d,d,h,m,'Stringcourse')
    for i in range(83):
        x=(i-41)*.332
        FR.b(x,.337,25.492,.161,.202,.208,'Cast','Dentil')
    for i in range(19):
        x=(i-9)*1.418
        for s in(-1,1):
            f=Face(x+s*.111,0,-pi/2)
            f.shape([(.058,25.029),(.194,25.038),(.292,25.328),(.601,25.514),
                     (.64,25.688),(.063,25.688)],-.069,.069,'Drip','Modillion')
            f.tube((.494,-.091,25.555),(.494,.093,25.555),.084,'Brown','Scroll',9)
        FR.b(x,.391,25.675,.479,.592,.069,'Cast','Paired cushion')
    for s in(-1,1):
        u=s*ORI
        pts=[(u-1.449,-.223),(u-.828,-1.021),(u+.828,-1.021),(u+1.449,-.223)]
        polygon(pts,25.61,25.815,'Drip','Bay cornice')
        polygon([(u+(x-u)*1.05,y-.051)for x,y in pts],25.81,25.913,'Lead','Bay capping')
        for j in range(3):
            f,w=edge(pts[j],pts[j+1])
            f.b(w/2,.0,26.621,w+.027,.041,.047,'Iron','Corner rail')
            for i in range(7):f.b(i*w/7,0,26.257,.024,.025,.737,'Iron','Railing')
    for j in range(12):
        x=-13.126+j*2.384
        FR.b(x,.224,26.282,.034,.036,.841,'Iron','Standard')
        FR.arc(x,26.645,.116,.146,.205,.244,'Iron','Loop',N=10)
    # Reuse the submerged pitch and existing aperture geometry of the attic.
    # Add the missing brick pediment, cappings and lead mouldings.
    section('09 Pediment and alternating dormer heads')
    left,right=-9.452,-3.112;c=-6.282
    FR.shape([(left,31.282),(right,31.282),(c,33.026)],-2.281,.04,'Red','Pediment')
    FR.shape([(left+.274,31.411),(right-.274,31.411),(c,32.882)],.022,.075,'Red2','Tympanum')
    for z,h,d,m in ((31.202,.094,.217,'Drip'),(31.328,.173,.312,'Brown'),(31.439,.074,.361,'Lead')):
        FR.b(c,.037,z,right-left+.116,d,h,m,'Pediment cornice')
    for s in(-1,1):
        x=left if s<0 else right
        for o,d,m in ((-.116,.159,'Brown'),(-.042,.22,'Drip'),(.036,.273,'Lead')):
            FR.shape([(x,31.311+o),(c,33.033+o),(c,33.117+o),(x,31.395+o)],
                     -.109,d,m,'Raking moulding')
            FR.shape([(x,31.309+o),(c,33.031+o),(c,33.076+o),(x,31.354+o)],
                     -2.335,-.09,m,'Cap flashing')
    for i,x in enumerate((-10.544,-1.573,1.573,4.721,7.868,10.544)):
        # The pitched cheek begins behind the visible moulded front surface.
        q=FR.at(x,-.699)
        z=30.917
        if i in (0,2,4):
            q.shape([(-.843,z),(.843,z),(0,z+.369)],-.446,.156,'Skirt','Pedimented dormer')
            for s in(-1,1):
                for o,d,m in ((.0,.23,'Cream'),(.073,.262,'Lead')):
                    q.shape([(s*.88,z-.019+o),(.0,z+.348+o),(.0,z+.405+o),(s*.88,z+.043+o)],
                            -.31,d,m,'Lead rake')
        else:
            profile=[(-.851,z-.011)]+[(.851*cos(pi-k*pi/16),z+.311*sin(pi*k/16))for k in range(17)]+[(.851,z-.011)]
            q.shape(profile,-.352,.17,'Egg','Segmental head')
            for y,r,m in((.0,.19,'Cream'),(.049,.243,'Lead')):
                for k in range(14):
                    a=k*pi/14;b=(k+1)*pi/14
                    q.shape([(.863*cos(t),z+.308*sin(t)+o+y)for t,o in((a,0),(a,.059),(b,.059),(b,0))],
                            -.223,r,m,'Swept moulding')
        q.b(0,.168,z-.017,1.766,.199,.081,'Portland','Architrave')
        for s in(-1,1):
            q.b(s*.724,.044,29.88,.068,.106,1.931,'Lead','Lead bead')
    # Capping seams align with the retained slate pitch, between the dormers.
    for x in(-11.873,-2.911,-.082,3.066,6.246,9.24,11.784):
        FR.tube((x,-.049,25.954),(x,-1.28,30.784),.014,'Lead','Standing seam')
    for s in(-1,1):
        x=13.179*s
        rect(x,1.518,32.392,.879,3.142,.078,'Lathe','Stack coping')
        rect(x,1.518,32.447,.937,3.211,.037,'Lead','Chimney flashing')
        for z in(27.862,31.773):rect(x,1.518,z,.685,2.813,.089,'Darkred','Repaired chimney bed')
def build():
    arcade()
    tower()
    bayshape()
    canopy()
    approach()
    skyline()

