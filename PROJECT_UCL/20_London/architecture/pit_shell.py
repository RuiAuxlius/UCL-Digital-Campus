"""Bloomsbury Theatre • forestage and double floor.
Venue Rev K, pages 6–7, licensing plan 713 / upper ground, sheets below.
Metres in the Wilkins model's XY axes. +Y points upstage, +X house right.
Only the published profile and stage aperture are treated as dimensional.
See research/Pit.md for the inferred stops, finishes, stairs and construction.
"""
from math import pi,tau,hypot,sqrt,sin,cos,atan2,atan,dist
import geo,campus_api as api
from geo import group,box,prism,cyl,beam,mesh,sphere,instance,prototype
from westend_parts import Face,X,H,A,K,staircase,line,route,points,block
BAY=K+'31 Orchestra pit / '
L1=BAY+'03 Lift 1 • upper apron'
L2=BAY+'05 Lift 2 • curved platform'
ROW=BAY+'06 Front two rows • seats A and B'
E1=2.565
E2=3.085
# 1:100 NHA vector trace. Round radii within the tolerance of the drawing.
R1=20.;R2=23.;HALF=6.384
SET=75.392
BACK=SET-E1
EDGE=BACK-E2
LOW=H-(28.389-26.344)
BASE=H-(28.389-23.289)
STAIR=71.697
STEPS=8;GO=.231
MOUTH=1.142
SIDE=HALF+STEPS*GO
MAXU=10.711
P={'orBaffle':'29242b','orLino':'45434a','orDado':'53474c','orPocket':'1b1a20','orGrip':'aaa393',
   'orStrip':'d6ac65','orScrim':'302c32','orFrame':'3b404c','orRolled':'54575c','orTape':'ddac47',
   'orDeck':'484449','orOak':'684e3e','orShadow':'1c1921','orInner':'675455','orFace':'403d46',
   'orPlate':'898281','orLamp':'ffe5b7','orBraid':'2b2936','orPin':'dbe0e6','orCable':'242027'}
def crown(x,r):return r-sqrt(r*r-x*x)
def arc1(x):return BACK+crown(x,R1)
def arc2(x):return EDGE+crown(x,R2)
def cheek(x):
    # The short flats at both ends of the curved seam allow a plan tolerance.
    return SET-max(0.,abs(x)-4.565)*1.36/(HALF-4.565)
def linearc(fn,a=-HALF,b=HALF,n=72):
    return [(X+(u:=a+(b-a)*i/n),fn(u)) for i in range(n+1)]
def strip(name,fn,a,b,z0,z1,m,start=-HALF,stop=HALF,n=72):
    if min(b-a,z1-z0,stop-start)<1e-5:return
    q=linearc(fn,start,stop,n)
    prism(name,[(x,y+a) for x,y in q]+[(x,y+b)for x,y in q[::-1]],z0,z1,m)
def sweep(name,x0,x1,y0,y1,z0,z1,m,n=38):
    if min(x1-x0,z1-z0)<1e-6:return
    a=linearc(y0,x0,x1,n);b=linearc(y1,x0,x1,n)
    assert all(q[1]-p[1]>-.0003 for p,q in zip(a,b)),(name,x0,x1,a[0],b[0],a[-1],b[-1])
    prism(name,a+b[::-1],z0,z1,m)
def upright(name,x0,x1,y0,y1,z0,z1,m):
    block(name,X+x0,X+x1,y0,y1,z0,z1,m)
def line3(q,z,r,m,n=8):
    for a,b in zip(q,q[1:]):beam('Bent bar',(*a,z),(*b,z),r,m,n)
def side(s,x0,x1,y0,y1,z0,z1,m,name):
    a,b=sorted((s*x0,s*x1));upright(name,a,b,y0,y1,z0,z1,m)
def subfloor():
    # Under the rake there must be a real negative volume, not a painted hatch.
    group(BAY+'01 Concrete well and orchestra store')
    upright('House undercroft',-MAXU,MAXU,56.567,69.235,1.728,A-.175,'weMask')
    sweep('House floor trim',-HALF,HALF,lambda u:69.234,lambda u:arc2(u)-.038,1.728,A-.15,'weMask')
    c=lambda u:69.542+.0212*u*u
    sweep('Toe of C',-HALF,HALF,c,lambda u:arc2(u)-.012,A-.215,A,'weWear')
    end0=STAIR-MOUTH*.5;end1=STAIR+MOUTH*.5
    for s in (-1,1):
        # Complete the fixed landing around the two flat sides of the lift.
        a,b=sorted((s*HALF,s*MAXU))
        if s<0:
            sweep('Fixed stalls margin',a,b,c,lambda u:SET+.011,A-.287,A,'weWear')
        else:
            # The right margin contains the open stair to the band.
            sweep('Landing at C',HALF,SIDE,c,lambda u:end0,A-.239,A,'weWear')
            sweep('Lateral aisle',SIDE,MAXU,c,lambda u:SET+.01,A-.259,A,'weWear')
            upright('Side floor',HALF,SIDE,end1,SET+.012,A-.253,A,'weWear')
        side(s,HALF,MAXU,69.235,70.436,1.731,A-.16,'weMask','Side sleeper')
        # Remnant of the proscenium over the tapered shoulders.
        aa,bb=sorted((s*4.565,s*HALF))
        sweep('Apron flashing',aa,bb,lambda u:cheek(u)-.057,lambda u:cheek(u)+.001,H-.044,H-.009,'orShadow',9)
        sweep('Cheek return',aa,bb,cheek,lambda u:SET+.002,H-.233,H-.004,'weDance',6)
    # Lower level from the drawing below the lift. The lower slab is deliberately
    # one separate plate. Wall colour and machinery are interpretations.
    sweep('Well bed',-HALF-.132,HALF+.132,lambda u:arc2(u)-.189,lambda u:SET+.16,BASE-.213,BASE,'orBaffle')
    strip('Curved foundation',arc2,-.176,-.044,BASE,A-.031,'orFrame')
    strip('Absorbent front wall',arc2,-.044,-.019,LOW-.235,A-.023,'orBaffle')
    for i in range(40):
        a=(i-19.5)*.316
        strip('Vertical rear absorption',arc2,-.023,-.005,LOW+.095,A-.118,
          ('orScrim','orPocket','orBaffle','orScrim')[i%4],a-.154,a+.154,3)
    strip('Guard bottom channel',arc2,-.095,-.012,A-.118,A+.052,'orDado')
    for s in (-1,1):
        if s<0:
            side(s,HALF,HALF+.113,arc2(HALF)-.083,SET,BASE,A-.031,'orPocket','Return')
        else:
            for a,b in [(arc2(HALF)-.083,end0),(end1,SET)]:
                side(s,HALF,HALF+.113,a,b,BASE,A-.006,'orPocket','Jamb')
            upright('Stair base',HALF,SIDE,end0,end1,BASE-.005,LOW,'orBaffle')
    for s in (-1,1):
        a,b=sorted((s*4.565,s*HALF))
        strip('Chamfered lining',cheek,.007,.148,BASE,H-.142,'orPocket',a,b,4)
    # Backstage doorway at the centre, no public route through the service wall.
    for side0,side1 in [(-4.583,-.506),(.506,4.583)]:
        upright('Upstage lining',side0,side1,SET+.014,SET+.16,BASE,H-.157,'orFrame')
    upright('Under the corridor',-.509,.509,SET+.01,SET+.155,BASE,LOW,'orFrame')
    upright('Backstage leaf',-.502,.502,SET+.003,SET+.065,LOW+.012,H-.162,'orShadow')
    upright('Door plate',-.496,.496,SET-.001,SET+.004,LOW+.03,LOW+.247,'orRolled')
    for x in (-.514,.514):upright('Steel jamb',x-.036,x+.036,SET-.011,SET+.045,LOW,H-.142,'orRolled')
    upright('Pull',-.433,-.409,SET-.073,SET-.05,LOW+.895,LOW+1.174,'orPlate')
    for z in (.923,1.14):upright('Pull return',-.436,-.405,SET-.07,SET+.01,LOW+z-.014,LOW+z+.014,'orPlate')
    # Retain an opening at the back even when the floor is extended.
    upright('Back landing',-.77,.77,SET-.003,SET+.4,LOW-.157,LOW,'orLino')

def rail():
    group(BAY+'07 Removable orchestra rail')
    # Bulbous padded cap, perforated lining and thin, wire-like retainers.
    arc=lambda u:arc2(u)-.062
    strip('Front rail foot',arc,-.052,.043,A,A+.114,'orDado')
    strip('Orchestra drape',arc,-.024,.015,A+.096,A+.59,'orPocket')
    strip('Padded inner edge',arc,-.052,.052,A+.573,A+.644,'orShadow')
    q=linearc(arc)
    line3([(x,y-.025)for x,y in q],A+.649,.025,'orDado',10)
    line3([(x,y+.031)for x,y in q],A+.626,.022,'orBaffle',10)
    line3([(x,y+.053)for x,y in q],A+.566,.006,'orStrip',6)
    for j in range(17):
        u=(j-8)*.79;y=arc(u);r=atan2(u,sqrt(R2*R2-u*u))
        f=Face(X+u,y,r)
        f.l(0,0,A+.021,A+.614,.047,.068,'orFrame','Slip post')
        f.b(0,0,A+.021,.121,.127,.038,'orRolled','Foot',.004)
        for z in (.121,.509):
            f.rod((0,-.039,A+z),(0,.04,A+z),.008,'orPlate',8)
    for s in (-1,1):
        end=STAIR-MOUTH*.5
        for lo,hi in [(arc2(HALF)-.058,end),(STAIR+MOUTH*.5,cheek(HALF))]if s>0 else[(arc2(HALF)-.058,cheek(HALF))]:
            x=X+s*(HALF+.057)
            box('Lateral baffle',(x,(lo+hi)/2,A+.274),(.065,hi-lo,.538),'orPocket')
            beam('Lateral cushion',(x,lo,A+.544),(x,hi,A+.544),.044,'orDado',10)
            for y in (lo+.041,hi-.041):
                box('Return post',(x,y,A+.284),(.075,.068,.565),'orRolled')
def band_stair():
    group(BAY+'02 Pit stair and step lights')
    # From the stalls landing to the musicians' level on house right.
    z0=LOW;x0=X+HALF
    staircase(x0,STAIR,pi/2,z0,A,MOUTH,GO,STEPS,
      (-MOUTH*.5+.062,MOUTH*.5-.062),'orBaffle','orGrip','Pit step','orRolled',base=LOW-.059)
    for s in (-1,1):
        y=STAIR+s*(MOUTH*.5-.023)
        for j in range(STEPS):
            u=HALF+GO*(j+.5);z=LOW+(A-LOW)*(j+1)/STEPS
            box('Angled lower string',(X+u,y,z+.089),(GO+.002,.047,.178),'orDado')
            if not j%2:box('Stair light',(X+u,y-.024*s,z+.123),(.075,.007,.018),'orLamp')

def structure():
    group(BAY+'04 Lift 1 • lower deck and columns')
    a,b=-HALF+.022,HALF-.022
    def outline(xoff=.0):
        side=HALF-.019-xoff
        v=linearc(lambda u:arc1(u)+.012+xoff,-side,side)
        return v+[(X+side,cheek(side)-.012-xoff),(X+4.565-xoff,SET-.012-xoff),
                  (X-4.565+xoff,SET-.012-xoff),(X-side,cheek(side)-.012-xoff)]
    prism('First lift • orchestra deck',outline(),LOW-.228,LOW-.016,'orFrame')
    prism('Lift carpet',outline(.002),LOW-.016,LOW,'orLino')
    strip('Joint strip',arc1,.011,.044,LOW-.005,LOW+.0007,'orRolled',a,b)
    # Two linked decks. The front is open. Six recessed steel supports at the rear.
    for x in (-4.196,-2.419,-.644,.644,2.419,4.196):
        for y in (SET-.071,SET-.174):
            box('Beam flange',(X+x,y,(H+LOW)/2-.04),(.172,.015,H-LOW-.104),'orBaffle')
        box('Beam web',(X+x,SET-.124,(H+LOW)/2-.04),(.014,.104,H-LOW-.104),'orFrame')
        for z in (LOW+.016,H-.155):
            box('Deck shoe',(X+x,SET-.133,z),(.209,.173,.032),'orRolled')
            for j in (-1,1):cyl('M12',(X+x+.069*j,SET-.17,z+.019),.014,.012,'orPlate',6)
    # A curved, ribbed face remains visible above the players' heads.
    group(L1)
    prism('First lift • apron',outline(),H-.123,H,'weDance')
    strip('Face rail',arc1,.004,.047,H-.14,H-.012,'orShadow',a,b)
    strip('Rolled coping',arc1,.002,.04,H-.012,H-.001,'orBaffle',a,b)
    strip('Buff edge',arc1,.029,.038,H-.0003,H+.0007,'orGrip',a,b)
    strip('Cable trough',arc1,.033,.11,H-.16,H-.129,'orFrame',a,b)
    for i in range(-20,21):
        u=i*.3075;y=arc1(u)+.008
        f=Face(X+u,y,atan2(u,sqrt(R1**2-u*u)))
        f.b(0,.006,H-.084,.018,.012,.098,'orRolled','Lip plate')
        for v in (-.056,.056):f.rod((v,.003,H-.083),(v,.008,H-.083),.005,'orPlate',7)
        if i%4==0:f.b(0,-.168,H-.139,.134,.032,.014,'orLamp','Low lamp')
    for i in range(71):
        u=(i-35)*.179
        y=arc1(u)+.059;end=cheek(u)-.031
        if end>y:box('End grain gap',(X+u,(y+end)/2,H+.0006),(.0023,end-y,.0013),'orFace')
    # Two low-profile service panels, grip points, and edge scribe marks.
    for s in (-1,1):
        f=Face(X+s*4.011,74.341,s*.13)
        f.b(0,0,H+.001,.248,.178,.002,'orDeck','Panel')
        f.b(0,.037,H+.0025,.077,.021,.002,'orPocket','Recess')
        for u in (-.086,.086):
            for v in (-.061,.061):cyl('Screw',f.p(u,v,H+.003),.005,.002,'orPin',7)

def elevator(raised=False):
    group(L2)
    z=A if raised else LOW
    a,b=-HALF+.018,HALF-.018
    fn=lambda u:arc2(u)+.015
    top=lambda u:arc1(u)-.013
    sweep('Orchestra lift • platform',a,b,fn,top,z-.247,z-.017,'orFrame',72)
    sweep('Grey marley',a,b,fn,top,z-.017,z,'orLino',72)
    for k in range(-8,9):
        x=.714*k
        box('Mat seam',(X+x,(top(x)+fn(x))/2,z+.0003),(.0025,top(x)-fn(x)-.02,.0007),'orBaffle')
    for f,offset in ((arc1,-.056),(arc2,.021)):
        strip('Threshold trim',f,offset,offset+.031,z-.006,z+.001,'orPlate',a,b)
    for s in (-1,1):
        x=s*(HALF-.055)
        box('Safety margin',(X+x,(top(x)+fn(x))*.5,z+.001),(.039,top(x)-fn(x)-.012,.002),'orTape')
        for i in range(14):
            cyl('Flush hinge screw',(X+x,fn(x)+.134+.219*i,z+.002),.008,.003,'orBaffle',8)
    for j in (-1,0,1):
        u=j*4.45;y=arc2(u)+1.53
        box('Structural table rail',(X+u,y,z-.349),(.144,2.595,.204),'orRolled')
        for t in (-.931,.931):
            cyl('Underslung column head',(X+u,y+t,z-.447),.138,.178,'orBaffle',14)
            cyl('Inner ram',(X+u,y+t,z-1.564),.067,2.226,'orPlate',14)
    if raised:strip('Toe of extended apron',arc1,.026,.062,LOW,H-.112,'weMask',a,b)
    group(BAY+'01 Concrete well and orchestra store')
    for x in (-4.45,0.,4.45):
        for y in (arc2(x)+.60,arc2(x)+2.46,74.63):
            h=1.687 if y<74.58 else 2.558
            cyl('Well support',(X+x,y,BASE+h*.5),.117,h,'orRolled',16)
            for k in (.148,h-.037):cyl('Band',(X+x,y,BASE+k),.152,.073,'orFrame',16)
            box('Pedestal pad',(X+x,y,BASE+.056),(.446,.493,.114),'orShadow')
            if y>74.58:cyl('Understage post',(X+x,y,(LOW-.22+BASE+h)*.5),.088,LOW-.22-BASE-h,'orPlate',14)
def scenery(raised=False):
    subfloor();structure();elevator(raised)
    if not raised:rail();band_stair()
def house_steps():
    group(K+'28 Stage / 9.13 metre proscenium')
    staircase(X+7.147,73.121,pi,A,H,1.135,.2327,6,(-.499,),'weSlate','weBrass',base=A-.123)
    upright('Upper step landing',HALF,7.764,74.517,75.388,A,H,'weDance')
    # Tapered stage extension to the top landing.
    prism('Shoulder of apron',[(X+x,y)for x,y in [(5.11,cheek(5.11)-.012),
          (HALF,cheek(HALF)),(6.573,74.519),(7.064,74.521),(7.064,75.293),(5.11,75.293)]],H-.215,H-.001,'weDance')
