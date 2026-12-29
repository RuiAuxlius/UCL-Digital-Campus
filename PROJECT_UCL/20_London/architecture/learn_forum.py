"""The Student Centre • forum stair in metres.

The entrance stair and six audience terraces share a section. See research/
Learn.md for the photo comparison, route checks and scale limitations.
The step rise, middle landing and garden datum are the existing campus model's.
"""
from math import sin,cos,pi,tau,sqrt,hypot,atan2,ceil
from random import Random
from learn_parts import Frame,filament,loft,replace_during,skip
import geo as g
import student_science as sc
from student_science import G,M,L
from campus_api import area
F=Frame()
PALETTE=dict(
 fcStone='BDB5A7',fcFossil='B6AE9F',fcDove='BBB4A8',fcIvory='C1BAAC',fcWall='BAB5A9',fcPaste='C9C6B7',
 fcPore='807B71',fcGrit='5F594F',fcShadow='29261F',fcLime='CEC8BA',fcVein='908878',fcGun='473D34',
 fcOak='AC7A4C',fcEdge='8F5F39',fcSeat='BA895E',fcEnd='A0704D',fcBoard='B58254',fcHand='AB7E51',
 fcNickel='A59C8B',fcDark='24221F',fcHandrail='45382E',fcSilver='A5A5A0',fcBrass='837055',
 fcMembrane='A8A292',fcShell='E1DAC8',fcFlax='E6E1D8',fcBar='FFF3D6',fcLED='FAE8CA',fcExit='399876',
 fcBlue='4A7886',fcStudio='B48154',fcCurry='D09C36',fcInk='252828',fcCut='BCB6A9',fcBanner='EDE5D4',
 fcWine='84253B',fcRusset='A9323C',fcRed='AA2726',fcBlack='2C2A29',fcMoss='56603E',fcSage='697445',
 fcGraphite='464447',fcFelt='545150',fcSilverGold='CEB983',fcGlint='A2ADA7',fcRib='716356')
MODULE='23 Student Centre / Forum / '
STONE=['fcIvory','fcDove','fcStone','fcFossil','fcDove','fcStone','fcStone']
SOCKET='Forum • double socket'
BOOK='Forum • open sketchbook'
LAPTOP='Forum • graph notes'
PENDANT='Forum • linen drum'
BOOTH='Forum • upholstered bench'
TOP=65.10;START=74.10;GAP=1.28;N=18;RISER=(M-G)/N;PITCH=(START-TOP-GAP)/N
CENTRE=36.23
WEST,SEAT,END=31.439,34.043,38.305
def group(s):g.group(MODULE+s)
def axis():
    return [(CENTRE,START,G),(CENTRE,START-PITCH*9,G+RISER*9),
            (CENTRE,TOP+PITCH*9,M-RISER*9),(CENTRE,TOP,M)]
def install():
    # Avoid duplicating the old directory, two sets of etched floor lines
    # and the red seating. Keep signage and illumination elsewhere intact.
    def signage(fn):
        def emit(t,x,y,*a,**kw):
            if 39.601<x<39.62 and abs(y-74.295)<.001:return
            return fn(t,x,y,*a,**kw)
        return emit
    replace_during(sc,'build',b=skip('Directory','Directory plinth','Set out joint'),sign=signage)
    def buried(fn):
        def emit(n,x,y,z,w,d,h,m='concreteFine',*a,**kw):
            # Return the basement lining into the slab, off its finished face.
            if n=='Tanking':h-=.05;z-=.025
            return fn(n,x,y,z,w,d,h,m,*a,**kw)
        return emit
    replace_during(sc,'student_below',b=buried)
    def pendant(fn):
        def emit(x,y,*a,**kw):
            if abs(y-79.1)<.001 and x>31:return
            return fn(x,y,*a,**kw)
        return emit
    def booth(fn):
        def emit(x,y,z,*a,**kw):
            if z==G and x>33:return
            return fn(x,y,z,*a,**kw)
        return emit
    def lighting(fn):
        def emit(name,x,y,z,watts,*a,**kw):
            adjusted={'Forum light':712.,'Welcome point':263.,'Garden entrance':696.}
            return fn(name,x,y,z,adjusted.get(name,watts),*a,**kw)
        return emit
    replace_during(sc,'student_ground',seating_tiers=lambda fn:lambda:None,
                   area=lighting,booth=booth,pendant=pendant)
def tile(name,x,X,y,Y,z,m,d=.026,arrise=.0014):
    # Geometry has real, narrow shadow joints, also in the GLB.
    if min(X-x,Y-y)<.022:return
    V=[];Q=[]
    for h,k in ((z-d,0.),(z-arrise,.0),(z,arrise)):
        V.extend(((x+k,y+k,h),(X-k,y+k,h),(X-k,Y-k,h),(x+k,Y-k,h)))
    for j in (0,4):
        for i in range(4):
            a=j+i;b=j+(i+1)%4;Q.append((a,b,b+4,a+4))
    Q.extend(((0,3,2,1),(8,9,10,11)))
    g.mesh(name,V,Q,m)
def bond(x,X,y,Y,z,d=.452,w=.904):
    rng=Random(round(x*363+y*749))
    rz=z+.0024
    F.b((x+X)*.5,(y+Y)*.5,z-.001,X-x,Y-y,.0044,'fcVein','Filled joint')
    for row in range(ceil((Y-y)/d)):
        v=y+row*d;q=min(Y,v+d)
        u=x
        while u<X-.001:
            r=u+w*(.5 if u==x and row%2 else 1.)
            if r>X-.133:r=X
            tile('Handset limestone',u+.0014,r-.0014,v+.0015,q-.0015,rz+rng.uniform(-.00022,.00021),
                 rng.choice(STONE),.005,.00072)
            u=r
def floor():
    group('01 / Running bond and hand-finished margins')
    bond(26.354,46.588,START,87.992,G)
    bond(31.323,44.139,59.206,TOP,M)
    # Half landing at the base of the upper nine steps is unobstructed
    # across both sides of the forum. Bench widths use the same joints.
    v=START-9*PITCH;h=G+RISER*9
    F.b((WEST+END)/2,v-GAP*.5,h-.129,END-WEST,GAP,.214,'fcWall','Half-landing')
    bond(WEST,END,v-GAP,v,h,.42666667,.8435)
    for u in (31.339,38.32,44.18):
        F.b(u,81.047,G+.0026,.011,13.893,.0016,'fcBrass','Movement trim')
    for v in (74.138,81.638,87.317):
        F.b(36.476,v,G+.0031,20.211,.008,.0017,'fcNickel','Metal joint strip')
def power():
    with g.prototype(SOCKET):
        F.b(0,0,0,.157,.013,.086,'fcShell','Moulded outlet',r=.004)
        for x in (-.036,.036):
            F.b(x,-.0082,0,.069,.004,.071,'fcFlax','Faceplate',r=.002)
            for s in (-1,1):
                F.b(x+s*.0115,-.0107,-.008,.007,.0018,.004,'fcGrit','Opening')
            F.b(x,-.0107,.014,.004,.0018,.008,'fcGrit','Opening')
            F.b(x+.021,-.011,.017,.012,.003,.018,'fcPaste','Rocker',r=.001)
            F.b(x+.021,-.013,.013,.008,.0007,.002,'fcRed','Indicator')
        for s in (-1,1):F.rod((s*.072,-.0043,0),(s*.072,-.0084,0),.00231,'fcNickel','Screw',8)
def reading_banks():
    group('02 / Six oak reading terraces')
    power();rng=Random(381)
    for j in range(6):
        y=START-j*3*PITCH-(GAP if j>=3 else 0)
        Y=y-3*PITCH;z=G+(j+1)*3*RISER
        t=z-.0387
        F.b((WEST+SEAT)*.5,(y+Y)*.5,(t+G)*.5,SEAT-WEST-.006,y-Y-.006,t-G,'fcWall','Precast audience tier')
        # Stone-faced riser, side returns and cantilevered timber nose.
        for k in range(3):
            x=WEST+k*(SEAT-WEST)/3
            d=(SEAT-WEST)/3
            F.b(x+d*.5,y-.001,t-.232,d-.003,.017,.459,rng.choice(STONE),'Jointed riser')
        F.b(SEAT-.0047,(y+Y)*.5,t-.213,.017,y-Y-.01,.419,'fcCut','Edge facing')
        F.b((WEST+SEAT)*.5,y+.004,t-.003,SEAT-WEST,.023,.012,'fcShadow','Recess under oak')
        for k in range(9):
            a=y+.022-k*(y+.022-Y)/9;b=a-(y+.022-Y)/9
            tile('Oak seating plank',WEST+.003,SEAT-.001,b+.00065,a-.00065,z+.0024,
                 rng.choice(('fcSeat','fcBoard','fcSeat','fcStudio')),d=.0411,arrise=.00091)
            F.b(SEAT-.0013,(a+b)*.5,z-.0168,.0012,a-b-.003,.034,'fcEnd','Exposed end grain')
        F.b((WEST+SEAT)*.5,y+.021,z-.026,SEAT-WEST,.009,.014,'fcEdge','Rounded lip',r=.002)
        F.place(SOCKET,31.906,y+.013,z-.161,pi)
        # Side and front contact shadow at a stone/wood interface.
        F.b(WEST+.009,(Y+y)/2,z+.003,.012,y-Y-.004,.003,'fcGun','Edge gap')
        for u in (WEST+.056,SEAT-.056):
            for v in (y-.054,Y+.044):F.c(u,v,z+.00231,.0048,.00092,'fcEdge','Timber plug',10)
def stair():
    group('03 / Stair stone and inset edges')
    rng=Random(2955)
    for k,(a,b) in enumerate(zip(axis(),axis()[1:])):
        if k==1:continue
        _,v,h=a;_,V,H=b
        sc.wedge('Inclined waist',SEAT,END,v,V,h-.046,H-.046,.186,'fcWall')
    for i in range(N):
        y=START-i*PITCH-(GAP if i>=9 else .0)
        Y=y-PITCH;z=G+RISER*(i+1)
        F.b((SEAT+END)*.5,(y+Y)*.5,z-.125,END-SEAT,PITCH-.001,.189,'fcVein','Riser bed')
        w=(END-SEAT)/6
        for j in range(6):
            x=SEAT+j*w;X=x+w
            # The inset is flush. Split each stone at the inlay, including
            # the dark strip continued between adjacent sections.
            finish=rng.choice(STONE)
            tile('Stair tread',x+.001,X-.001,Y+.001,y-.058,z+.0026,finish,d=.0346)
            tile('Tread nose',x+.001,X-.001,y-.018,y+.005,z+.0026,finish,d=.0346,arrise=.001)
            F.b(x+w*.5,y-.038,z+.0011,w-.002,.041,.0034,'fcGrit','Inlaid nosing')
            F.b(x+w*.5,y-.002,z-.0996,w-.002,.009,.136,'fcStone'if i%2 else'fcFossil','Facing')
            F.b(x+w*.5,y+.005,z-.029,w-.006,.0028,.003,'fcShadow','Arris')
        for x in (SEAT+.043,CENTRE-.135,CENTRE+.135,END-.044):
            F.c(x,y-.038,z+.003,.0023,.0007,'fcSilver','Pin',8)
def center_rail():
    group('04 / Paired timber handrails')
    # Twin continuous bent rails, each with two rounded horizontal returns.
    x=CENTRE;r=.082
    for index,(a,b)in enumerate(zip(axis(),axis()[1:])):
        if index==1:continue
        _,y,z=a;_,Y,Z=b
        slope=(Z-z)/(y-Y)
        def h(v):return z+(y-v)*slope+.972
        path=[]
        for k in range(9):path.append((x+r,y+(Y-y)*k/8,h(y+(Y-y)*k/8)))
        for i in range(1,19):
            t=pi*i/18;v=Y-r*sin(t)
            path.append((x+r*cos(t),v,h(v)))
        for k in range(1,9):
            v=Y+(y-Y)*k/8;path.append((x-r,v,h(v)))
        for i in range(1,19):
            t=pi*i/18;v=y+r*sin(t)
            path.append((x-r*cos(t),v,h(v)))
        filament(F,path,.0264,'fcHand','Bent oak rail',14)
        filament(F,[(u,v,z0-.027)for u,v,z0 in path],.0155,'fcGun','Bronze carrier',10)
        # A raised, dark flat tops the balusters between the two oak rails
        # (NHA pp. 5,10,20); the landing gap is open across both runs.
        F.bar((x,y,h(y)+.184),(x,Y,h(Y)+.184),.033,.022,'fcDark','Flat steel crest')
        for j in (.012,.344,.659,.988):
            v=y+j*(Y-y);zi=h(v)-.045
            foot=z+(1+int(j*9))*RISER+.0026
            F.b(x,v,zi+.111,.026,.039,.229,'fcDark','Standard above oak')
            F.b(x,v,(foot+zi)*.5,.023,.036,zi-foot,'fcDark','Rectangular standard',r=.002)
            F.b(x,v,foot+.004,.073,.071,.008,'fcHandrail','Base shoe',r=.001)
            F.b(x,v,zi-.013,.191,.024,.027,'fcHandrail','Cradle')
            for s in (-1,1):
                F.rod((x+s*r,v,zi-.021),(x+s*r,v,zi+.029),.0125,'fcGun','Saddle post',9)
                F.c(x+s*.025,v,foot+.0087,.004,.0018,'fcNickel','Countersunk fixing',8)


def cheeks():
    # Outside edges only. The seating meets the stair directly, with no
    # intervening parapet. Both side rails turn continuously across the landing.
    group('05 / Side returns, cast joints and recessed light')
    # Alongside the split-level seating the low wall gives way to a
    # glass guard over the lower study stairs, with a square dark capping.
    x=WEST-.054
    for a,b in zip(axis(),axis()[1:]):
        _,v,h=a;_,V,H=b
        n=1 if h==H else 3
        sc.wedge('Edge beam',x-.043,x+.042,v,V,h+.015,H+.015,.21,'fcWall')
        F.bar((x,v,h+.059),(x,V,H+.059),.071,.092,'fcHandrail','Glazing shoe')
        F.bar((x,v,h+1.12),(x,V,H+1.12),.039,.027,'fcDark','Glass cap')
        rail=x+.089
        F.bar((rail,v,h+.931),(rail,V,H+.931),.039,.039,'fcHand','Timber rail')
        for j in range(n):
            y=v+(V-v)*j/n;z=h+(H-h)*j/n
            Y=y+(V-v)/n;Z=z+(H-h)/n
            sc.wedge('Laminated glass',x-.009,x+.009,y-.008,Y+.008,z+1.113,Z+1.113,1.041,'clearPane')
            F.b(x,y,z+.557,.034,.028,1.117,'fcDark','Glazing mullion')
            F.rod((x+.011,y,z+.93),(rail,y,z+.93),.009,'fcGun','Timber cleat',10)
    F.b(x,TOP,M+.559,.034,.028,1.117,'fcDark','Glazing mullion')
    side,x=1,END+.067
    f=x-side*.071
    q=f-side*.107
    path=[]
    for a,b in zip(axis(),axis()[1:]):
        _,v,h=a;_,V,H=b
        sc.wedge('Precast parapet',x-.071,x+.071,v,V,h+1.09,H+1.09,1.277,'fcWall')
        F.bar((x,v,h+1.097),(x,V,H+1.097),.148,.014,'fcPaste','Eased coping')
        for offset,w,d,t,m in ((.018,.023,.043,1.023,'fcGun'),(.031,.007,.016,1.026,'fcLED')):
            u=f-side*offset
            F.bar((u,v,h+t),(u,V,H+t),w,d,m,'Recessed handrail light')
        for j in range(1 if H==h else 3):
            step=(j+.366)/(1 if H==h else 3)
            y=v+(V-v)*step;z=h+(H-h)*step
            F.rod((f+side*.005,y,z+.778),(f-side*.026,y,z+.778),.039,'fcGun','Circular bracket plate',18)
            filament(F,[(f-side*.01,y,z+.778),(f-side*.083,y,z+.778),(q+side*.008,y,z+.79),
                      (q,y,z+.81),(q,y,z+.891)],.0095,'fcNickel','Standoff',8)
            F.b(q,y,z+.892,.037,.053,.019,'fcGun','Saddle')
        for j in range(3 if H!=h else 1):
            s=j/(3 if H!=h else 1);p=v+(V-v)*s;z=h+(H-h)*s
            F.b(f-side*.0004,p,z+.618,.0015,.004,.892,'fcVein','Formwork line')
            for r in (.243,.936):
                F.rod((f+side*.003,p-.087,z+r),(f-side*.0011,p-.087,z+r),.012,'fcPore','Form tie',10)
                F.rod((f-side*.0013,p-.087,z+r),(f-side*.0019,p-.087,z+r),.008,'fcWall','Recessed plug',10)
        if not path:path.append((q,v,h+.918))
        path.append((q,V,H+.918))
    sweep=[]
    for idx,(v,h,s) in enumerate(((START,G,1.),(TOP,M,-1.))):
        radius=.043
        bend=[(q+side*radius*(1-cos(k*pi/16)),v+s*radius*sin(k*pi/16),h+.918)for k in range(9)]
        bend.append((f,v+s*radius,h+.918))
        if idx==0:sweep.extend(bend[::-1])
        else:sweep.extend(path[1:-1]+bend)
    filament(F,sweep,.0253,'fcHand','Wall rail',16)
    filament(F,[(u,v,z-.026)for u,v,z in sweep],.011,'fcGun','Black steel carrier',8)
    # Close the edge at the return to the half landing.
    for v,z in ((START,G),(TOP,M)):
        F.b(x,v,z+.548,.142,.015,1.079,'fcWall','End plate')
def cushion(f,x,y,z,w,d,h,m,name='Fabric cushion',r=.034):
    r=min(w*.24,d*.33,h*.435,r)
    steps=(0,.114,.36,.61,1)
    shape=[]
    for k in (0,1):
        for u in (steps if k==0 else steps[::-1]):
            a=u*pi/2
            shape.append((z+(-1 if k==0 else 1)*(h*.5-r+r*cos(a)),x,y,w*.5-r+r*sin(a),d*.5-r+r*sin(a)))
    def warp(i,t,x0,y0,z0):
        a,b=shape[i][-2:]
        def power(v):return (-1 if v<0 else 1)*abs(v)**.224
        return x+power(sin(t))*a,y-power(cos(t))*b,z0
    loft(f,name,m,shape,36,warp)
def bench(f):
    # Thin black tubular sleds projected in the opening beneath the stacked flights.
    for u in (-1.281,-.042,1.21):
        for v in (-.256,.233):
            f.b(u,v,.219,.031,.031,.413,'fcDark','Leg',r=.003)
        f.b(u,-.011,.02,.029,.513,.026,'fcGun','Edge frame')
        f.b(u,-.011,.383,.038,.589,.042,'fcDark','Bearer')
    for v in (-.264,.248):f.b(0,v,.371,2.772,.034,.036,'fcDark','Front rail')
    cushion(f,0,-.016,.435,2.898,.684,.111,'fcBlack','Black bench')
    cushion(f,-.666,.181,.621,1.556,.255,.266,'fcRed','Loose red bolster',.057)
    filament(f,[(-1.376+i*.196,.046,.621)for i in range(8)],.0032,'fcWine','Bolster welt')
def alcove():
    group('06 / Seats beneath the suspended flight')
    # Single red bolster on a recessed bench. See NHA p. 4.
    p=F.sub(40.031,73.574,G,pi)
    p.b(0,.372,.585,3.266,.137,1.161,'fcWall','Bench return')
    p.b(-1.598,.006,.585,.149,.871,1.161,'fcWall','Bench side')
    p.b(0,.361,1.171,3.303,.154,.025,'fcPaste','Coping')
    bench(p.sub(0,-.073,.004))
    bench(F.sub(40.057,64.648,M+.004))
    # A backpack left by the end of the bench. Derive the volume from a
    # sequence of actual sections instead of a scaled ellipsoid.
    a=p.sub(.73,-.024,.494,-.221)
    levels=[(.0,0,0,.129,.072),(.016,0,0,.154,.097),(.068,0,.003,.174,.099),
            (.197,.003,.015,.169,.105),(.297,.017,.032,.145,.087),(.364,.024,.049,.118,.065),
            (.391,.019,.057,.064,.044),(.403,.027,.061,.04,.027)]
    loft(a,'Canvas backpack','fcGraphite',levels,24)
    cushion(a,.006,-.078,.133,.264,.126,.177,'fcBlack','Pouch',.029)
    for s in (-1,1):
        filament(a,[(.063*s,.048,.028),(.15*s,-.013,.071),(.13*s,-.077,.267),(.114*s,-.031,.338),
                    (.073*s,.043,.382)],.009,'fcBlack','Webbing',6)
    filament(a,[(-.047,.047,.339),(-.053,.042,.415),(-.038,.049,.451),(.004,.052,.456),(.069,.065,.445),(.086,.059,.368)],.008,'fcBlack','Loop',6)
    a.b(.014,-.145,.194,.153,.003,.004,'fcNickel','Fastener')
    a.b(-.053,-.148,.181,.005,.006,.031,'fcSilver','Tab')
def directory(f,level):
    # Physical floor stack and current-floor highlight. The words denote
    # modelled destinations. Exact typography and indices are interpretive.
    f.b(0,0,0,.468,.038,1.234,'fcInk','Directory panel',r=.004)
    f.b(0,-.021,-.582,.432,.004,.006,'fcBanner','Rule')
    f.text('Student Centre',-.044,-.023,.54,.035,'fcBanner')
    f.text(level,.162,-.023,.536,.055,'fcBanner')
    f.text('UCL',.131,-.023,-.546,.049,'fcBanner')
    labels=['4','3','2','1','M','G','B1','B2']
    for i,k in enumerate(labels):
        z=.376-i*.116
        m='fcCurry' if level==k else 'fcShell'
        for s in (-1,1):
            x=-.073+s*.07
            f.section([(x-.056,z+.014),(x,z+.037),(x+.058,z+.012),(x,z-.013)],-.0241,-.0229,m,'Gallery diagram')
            f.section([(x-.056,z+.014),(x,z-.013),(x,z-.021),(x-.056,z+.006)],-.0241,-.0229,'fcVein','Gallery diagram')
        f.section([(-.088,z-.001),(-.046,z-.01),(-.091,z-.09),(-.124,z-.076)],-.026,-.0247,'fcCurry','Vertical circulation')
        f.text(k,.114,-.027,z,.025,m)
        f.b(.168,-.026,z,.051,.002,.003,m,'Rule')
def maps():
    group('07 / Auditorium directories')
    F.b(42.103,73.969,1.423,.567,.273,2.767,'fcWall','Kiosk pillar')
    directory(F.sub(42.103,74.126,1.613,pi),'G')
    directory(F.sub(31.924,64.698,M+1.569,pi/2),'M')
    # An inset access plate is visible beside the lecture steps.
    for x in (34.817,37.583):
        a=F.sub(x,75.389,G)
        a.b(0,0,.0041,.267,.269,.0026,'fcNickel','Flush trim')
        a.b(0,0,.006,.254,.254,.002,'fcFossil','Lid')
        for s in (-1,1):
            a.b(s*.095,-.097,.007,.029,.006,.0016,'fcShadow','Finger slot')
def booth():
    with g.prototype(BOOTH):
        f=F
        for x in (-.778,.778):
            for y in (-.238,.264):
                f.c(x,y,.102,.019,.184,'fcDark','Foot',9)
                f.c(x,y,.011,.022,.021,'fcGraphite','Glide',10)
            for v in (-.276,.253):f.b(x*.5,v,.189,.849,.026,.041,'fcGun','Underside rail')
        cushion(f,0,.023,.294,1.806,.742,.221,'fcWine','Dark frame',.043)
        for s in (-1,1):
            cushion(f,s*.835,0,.594,.139,.769,.681,'fcRusset','Arm',.046)
            cushion(f,s*.389,-.064,.446,.754,.587,.143,'fcRusset','Cushion')
            cushion(f,s*.391,.187,.703,.766,.155,.356,'fcRed','Lumbar roll')
            for t in (-1,1):f.rod((s*.391+.164*t,.102,.719),(s*.391+.164*t,.12,.719),.014,'fcWine','Button',9)
        cushion(f,0,.302,.831,1.779,.181,1.062,'fcWine','Upholstered back',.051)
        for z in (1.322,.418):
            filament(f,[(-.83+i*.166,.395,z+.0012*sin(i))for i in range(11)],.0026,'fcRed','Back welt')
        for s in (-1,1):
            f.bar((s*.839,-.008,.151),(s*.839,-.003,.217),.028,.029,'fcDark','Foot')
def pendants():
    with g.prototype(PENDANT):
        F.c(0,0,.139,.022,.174,'fcNickel','Lanyard ferrule',10)
        V=[];Q=[]
        for j in range(2):
            for i in range(40):
                a=tau*i/40;r=.309-.043*j
                V.append((r*cos(a),r*sin(a),-.138+j*.299))
                if j:Q.append((i,(i+1)%40,(i+1)%40+40,i+40))
        g.mesh('Open drum',V,Q,'fcFlax',True)
        F.c(0,0,-.133,.297,.008,'fcBar','Diffuser',40)
        for z,r in ((-.134,.309),(.161,.266)):
            filament(F,[(r*cos(i*tau/32),r*sin(i*tau/32),z)for i in range(33)],.003,'fcSilverGold','Binding',5)
        for j in range(3):
            t=j*tau/3
            F.rod((.024*cos(t),.024*sin(t),.103),(.265*cos(t),.265*sin(t),.152),.003,'fcNickel','Wire',5)
    def hang(x,y,z,h,k):
        F.place(PENDANT,x,y,z,0,k)
        F.c(x,y,(h+z)*.5,.0063,h-z,'fcDark','Cable',7)
        F.c(x,y,h-.019,.06,.034,'fcGun','Ceiling rose',12)
        F.light('Student Centre | pendant',(x,y,z-.174*k),7*k,.249,.249,colour=(1.,.873,.66))
    for x in (33.617,37.782,41.97):hang(x,79.1,4.288,6.642,1.14)
    for y in (78.477,82.999):hang(40.148,y,2.131,6.642,.812)


def sketchbook():
    # Original drawings built from strips adhering to the curved pages.
    # No scanned logos or third-party lettering.
    with g.prototype(BOOK):
        f=F
        f.b(0,0,.0025,.337,.206,.005,'fcInk','Sketchbook cover')
        for s in (-1,1):
            f.b(s*.084,.0,.0097,.161,.198,.01,'fcBanner','Leaves')
            def sheet(x,y):
                h=sin(pi*x/.17)
                return (s*(.003+x),y,.0156+.0079*h+.00152*sin(y*18)*h)
            V=[];Q=[]
            for i in range(18):
                for j in range(3):
                    V.append(sheet(.00948*i,(j-1)*.098))
                    if j and i:
                        n=i*3+j
                        q=(n-4,n-1,n,n-3)
                        Q.append(q if s==1 else q[::-1])
            g.mesh('Rolled paper',V,Q,'fcShell',True)
            def ink(x,y,X,Y,m='fcGun',d=.00043):
                n=max(1,int(abs(X-x)/.018))
                points=[]
                for i in range(n+1):
                    u,v,w=sheet(x+(X-x)*i/n,y+(Y-y)*i/n)
                    points.append((u,v,w+.0012))
                for a,b in zip(points,points[1:]):f.rod(a,b,d,m,'Drawn line',4)
            if s==-1:
                for k in range(12):ink(.02,.066-.011*k,.117+.015*sin(6*k),.066-.011*k,'fcGraphite',.00035)
                ink(.024,.079,.089,.079,'fcWine',.001)
            else:
                for k in range(8):
                    x=.022+k*.016
                    for t in (-1,1):ink(x+t*.002,-.013,x+t*.002,.039)
                for z in (-.017,-.014,.042,.046):ink(.015,z,.139,z)
                for i in range(3):ink(.014-i*.003,-.019-.003*i,.14+i*.003,-.019-.003*i)
                ink(.015,.047,.077,.076);ink(.077,.076,.139,.047)
                for z in (-.061,-.067,-.073):ink(.012,z,.109,z,'fcGraphite',.00037)
        f.rod((.004,-.085,.016),(.004,.085,.016),.0014,'fcVein','Binding')
        f.rod((.179,-.087,.004),(.182,.067,.004),.004,'fcCurry','Pencil',6)
        f.rod((.182,.067,.004),(.182,.076,.004),.0038,'fcPore','Tip',7,.0004)
def laptop():
    # A little analytical plot and a front elevation echo the open sketchbook.
    # Keep this insert exclusive to the forum, not the generic campus study kit.
    with g.prototype(LAPTOP):
        F.place('SC • laptop',0,0,0)
        for i in range(6):
            for j in range(15):
                if not i and j in (5,6,7,8,9):continue
                F.b((j-7)*.0201,i*.0192-.035,.0232,.0177,.016,.0025,'fcGun','Keycap',r=.0004)
        F.b(0,-.035,.0232,.097,.016,.0025,'fcGun','Space bar')
        F.rod((-.136,.106,.022),(.136,.106,.022),.008,'fcNickel','Hinge',12)
        def p(x,y):return x,.123+.1878*y-.0034,.122+.982*y
        def line(x,y,u,v,m='fcInk',w=.0011):
            F.rod(p(x,y),p(u,v),w,m,'Screen stroke',5)
        for j in range(7):
            a=.072-j*.021
            line(-.14,a,-.087+.012*cos(j*4.),a,'fcShell',.0013)
        for i in range(5):line(-.045,.062-.028*i,.136,.062-.028*i,'fcGlint',.00047)
        line(-.046,-.061,.139,-.061)
        line(-.046,-.061,-.046,.073)
        for i in range(30):
            x=-.046+.0061*i;z=.007+.034*sin(i*.416)+.014*sin(i*.848)
            if i:line(*last,x,z,'fcWine',.0017)
            last=x,z
        for i in range(3):line(.068+i*.026,.081,.079+i*.026,.081,'fcFlax')
def foyer():
    group('08 / Social study and entrance')
    pendants();booth();sketchbook();laptop()
    for i,y in enumerate((78.477,82.999)):
        f=F.sub(40.148,y,G+.0025)
        for s in (-1,1):f.place(BOOTH,0,.879*s,0,0 if s>0 else pi)
        f.place('SC • cafe table',0,0)
        f.place(BOOK,-.109,.041,.741,-.108 if i==0 else .191)
    for k in (0,4):
        z=G+(k+1)*3*RISER
        y=START-k*PITCH*3-.427-(GAP if k>2 else 0.)
        F.place(BOOK,32.157 if not k else 33.472,y,z+.003,.191 if not k else -.099)
        F.place(LAPTOP,32.698 if not k else 32.836,y+.014,z+.003,-.061 if not k else .147)
        a=F.sub(33.159 if not k else 32.423,y-.091,z+.003)
        loft(a,'Vacuum flask','fcBlue',[(.0,0,0,.032,.032),(.011,0,0,.039,.039),(.172,0,0,.039,.039),
             (.179,0,0,.034,.034),(.208,0,0,.023,.023)],17)
        a.c(0,0,.218,.027,.032,'fcNickel','Knurled lid',16)
        a.c(0,0,.221,.028,.006,'fcDark','Seal',16)
    # Reverse face of the helpdesk and its flush service doors.
    a=F.sub(26.911,76.317,G)
    for i in range(19):
        x=-.809+i*.286
        a.b(x,0,1.419,.282,.035,2.812,'fcStudio' if i%3 else 'fcBoard','Veneer')
        a.b(x-.142,-.014,1.303,.003,.017,2.559,'fcEdge','Joint')
    for z in (.071,2.813):
        a.b(1.766,-.017,z,5.449,.027,.058,'fcGun','Recessed margin')
    for s in (-1,1):
        a.c(1.624+s*.089,-.064,1.084,.009,.427,'fcBrass','Pull',10)
        for z in (.937,1.231):
            a.rod((1.624+s*.089,-.064,z),(1.624+s*.089,-.011,z),.007,'fcDark','Connection')
    # Paired glazed entry. The retracted leaves and open path are retained.
    f=F.sub(35.182,86.428,G)
    for s in (-1,1):
        x=1.424*s
        f.b(x,0,1.724,.031,.061,3.374,'fcDark','Edge seal')
        f.b(2.37*s,0,.057,1.858,.087,.049,'fcNickel','Sleeve')
        for j in range(3):f.b(x,-.031,.43+1.269*j,.048,.08,.117,'fcGun','Guide')
        for y in (0,.082):
            f.b(x,y,3.479,.164,.091,.08,'fcDark','Runner')
    # Swing clear of the three metre entrance opening.
    f.b(0,.011,3.284,2.771,.197,.083,'fcDark','Top carrier')
    f.b(0,-.099,3.278,2.766,.016,.024,'fcSilver','Brushed trim')
    f.b(0,-.09,3.151,.328,.096,.119,'fcExit','Exit sign')
    f.text('EXIT',.034,-.144,3.151,.061,'fcFlax')
    f.b(-.102,-.142,3.151,.041,.011,.047,'fcFlax','Marker')
    for j in range(5):
        x=(j-2)*.047
        F.b(35.182+x,86.374,G+.015,.015,.102,.007,'fcSilver','Door track')
    for i in range(12):
        F.b(35.182,84.441+.155*i,G+.0218,4.298,.007,.0037,'fcBlack','Recessed mat strip')
    # A small track in the ground floor soffit, below the gallery.
    F.b(45.214,80.837,2.806,.051,11.67,.063,'fcDark','Lamp track')
    for i in range(9):
        y=75.463+i*1.287
        F.c(45.214,y,2.737,.029,.094,'fcNickel','Spigot',9)
        F.rod((45.214,y,2.734),(45.076,y,2.606),.062,'fcFlax','Gimbal',15)
        F.rod((45.07,y,2.604),(45.056,y,2.593),.045,'fcBar','Lens',14)
def cameras():
    for i,n,p,q,f in (
        (2000,'Timber loop',(35.35,63.182,4.671),(36.227,66.273,3.498),40),
        (2001,'Tiered seating',(34.94,80.513,1.667),(34.66,68.38,3.237),24),
        (2002,'Six banks',(37.676,75.938,1.315),(32.49,69.294,1.729),31),
        (2003,'At the landing',(36.903,69.883,3.061),(32.132,69.153,1.776),29),
        (2004,'Reading between lectures',(34.113,72.375,1.453),(32.568,73.654,.614),52),
        (2005,'Alcove and cantilever',(38.189,80.411,1.632),(39.279,73.549,1.724),25),
        (2006,'Towards Gordon Street',(33.829,63.197,4.739),(38.416,79.267,1.933),25),
        (2007,'Stacked balconies',(37.662,76.314,1.626),(36.973,68.604,10.19),17),
        (2008,'Risers and rails',(36.87,76.644,1.412),(36.16,72.838,1.371),36),
        (2009,'Gordon threshold',(35.267,82.127,1.607),(35.159,87.424,2.571),22),
        (2010,'Glazed arcade',(43.013,75.413,1.611),(44.591,81.79,1.142),26),
        (2011,'M and the exits',(35.657,61.686,4.735),(31.853,64.655,4.624),32),
        (2012,'Study lounge',(37.374,80.818,1.502),(40.204,78.531,1.074),30),
        (2013,'Cast and tied',(37.067,69.48,3.073),(38.228,69.625,2.336),42),
        (2014,'Forum • south elevation',(35.165,81.33,1.401),(35.531,68.994,2.466),22),
        (2015,'Forum • middle landing',(37.777,71.521,3.528),(32.311,69.149,1.664),26),
        (2016,'Alcove',(38.381,76.491,1.267),(40.11,73.731,.885),29)):
        F.shot(i,'Student Centre | '+n,p,q,f)

def build():
    floor();reading_banks();stair();center_rail();cheeks();alcove();maps();foyer();cameras()


def apply_materials():
    import bpy,finishes
    metal={'fcDark','fcNickel','fcGun','fcHandrail','fcBrass','fcSilver','fcSilverGold','fcGlint'}
    fabric={'fcBlack','fcWine','fcGraphite','fcRusset','fcRed','fcMoss','fcSage','fcFelt','fcFlax'}
    oak={'fcOak','fcEdge','fcSeat','fcEnd','fcBoard','fcHand','fcStudio'}
    grit=set(STONE)|{'fcPore','fcWall','fcLime','fcGrit','fcCut'}
    emit={'fcBar':4.83,'fcLED':5.6,'fcExit':1.36,'fcFlax':.137}
    for k,hexcolour in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.use_nodes:continue
        nt=m.node_tree
        bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if bs is None or nt.nodes.get('Forum • Coordinates'):continue
        def tone(f):return tuple(min(1.,f*x)for x in finishes.rgb(hexcolour)[:3])+(1.,)
        def node(typ,tag,x,y):
            a=nt.nodes.new('ShaderNode'+typ);a.location=x,y
            a.name='Forum • '+tag;a.label=tag
            return a
        def link(a,b):nt.links.new(a,b)
        def noise(q,scale,detail,tag,x,y):
            n=node('TexNoise',tag,x,y)
            link(q,n.inputs['Vector']);n.inputs['Scale'].default_value=scale
            n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.634
            return n.outputs[0]
        inp=bs.inputs
        if k in emit:
            inp['Emission Color'].default_value=tone(1.)
            inp['Emission Strength'].default_value=emit[k]
            if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        if k in metal:
            inp['Metallic'].default_value=.716 if k in ('fcSilver','fcNickel','fcGlint')else .531
            inp['Roughness'].default_value=.284 if k in ('fcSilver','fcHandrail','fcBrass')else .352
        if k=='fcBlue':inp['Coat Weight'].default_value=.6
        if k not in grit|oak|fabric|{'fcNickel','fcHandrail','fcGun'}:continue
        p=node('NewGeometry','Coordinates',-1358,234).outputs['Position']
        if k in oak:
            mult=node('VectorMath','Direction of cut',-1102,249);mult.operation='MULTIPLY'
            mult.inputs[1].default_value=(.89,.84,.114) if k=='fcStudio' else (.96,.062,.182)if k in ('fcHand','fcEnd')else(.083,.912,1.381)
            link(p,mult.inputs[0]);p=mult.outputs[0]
        base=noise(p,4.06 if k in grit else 36.,5.135,'Patina',-822,385)
        fine=noise(p,462.4 if k in fabric else 269.61 if k in grit else 173.28,3.34,'Grain',-813,-62)
        ramp=node('ValToRGB','Natural variation',-520,351);link(base,ramp.inputs[0])
        d=.338 if k in oak else .178 if k in grit else .158
        for e,l,f in zip(ramp.color_ramp.elements,(.246,.686),(1.-d,1.+d*.75)):
            e.position=l;e.color=tone(f)
        out=ramp.outputs[0]
        if k in grit:
            specks=node('MapRange','Small pores',-566,63);specks.clamp=True
            for i,v in enumerate((.33,.415,.47,1.)):specks.inputs[i+1].default_value=v
            link(fine,specks.inputs[0])
            dots=node('MixRGB','Natural aggregate',-214,327)
            dots.blend_type='MULTIPLY';dots.inputs[0].default_value=.348
            link(out,dots.inputs[1]);link(specks.outputs[0],dots.inputs[2]);out=dots.outputs[0]
        link(out,inp['Base Color'])
        bump=node('Bump','Finish',-238,-108);link(fine,bump.inputs['Height'])
        bump.inputs['Strength'].default_value=.236 if k in grit else .417 if k in fabric else .147
        bump.inputs['Distance'].default_value=.00076 if k in grit else .00032
        link(bump.outputs[0],inp['Normal'])
        if k in grit:
            inp['Roughness'].default_value=.619 if k in ('fcWall','fcGrit','fcCut') else .457
        if k in oak:
            inp['Roughness'].default_value=.286 if k=='fcHand'else .398
            inp['Coat Weight'].default_value=.34 if k=='fcHand'else .183
            inp['Coat Roughness'].default_value=.18 if k=='fcHand'else .277
        if k in fabric:
            inp['Sheen Weight'].default_value=.253
            inp['Roughness'].default_value=.735

