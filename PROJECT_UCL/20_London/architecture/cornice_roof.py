"""Post-war light roofs. Two low copper vaults, a sunken centre, opening
lights and tapered struts. The front projects from the actual edge of the
ponded lead apron. Both glazed bands are three groups of small cross lights.
"""
from cornice import *
X='wcMint';GREEN='wcMalachite';P='wcTab';FOLD='wcSeam';WASH='wcApron'
DARK='wcOxide';GREY='wcRoofLead';EDGE='wcGutter'
BASE=13.714
HEAD=14.292
CAP=14.572
# Preserve the visible clerestory datum. The two vaults peak inside
# their spans at 15.172 m, within the raised bands in the EA composite.
RISE=.60
SPAN=4.57
PLANE=8.48
B=3.58
def lights(f):
    # The lower lights are slightly taller than the upper lights. Window
    # grids and the oxide-coloured structural mullions sit on separate planes.
    l=-B*.5+.288;r=-l;unit=(r-l+.143)/3;opening=unit-.143
    block(f,l-.031,r+.031,BASE-.089,HEAD+.076,-.139,-.097,'wcOpen','Lantern back')
    for k in range(3):
        a=l+k*unit;b=a+opening;c=(a+b)*.5
        for j,(d,e)in enumerate(((a,c),(c,b))):
            for i,(z,Z)in enumerate(((BASE,14.034),(14.034,HEAD))):
                v=.0026*sin(k*34.+i*1.54+j*.87)
                g.mesh('Drawn sheet',[f.p(x,t,h) for x,t,h in
                   ((d,v,z),(e,-v,z),(e,-v+.002,Z),(d,v+.002,Z))],[(0,1,2,3)],'wcSheet')
        for x in (a,b,c):
            f.b(x,.019,(BASE+HEAD)*.5,.029,.054,HEAD-BASE+.034,INK,'Steel bars')
        for z in (BASE,14.034,HEAD):
            f.b(c,.024,z,opening+.018,.055,.037 if z==14.034 else .024,INK,'Transom')
        if k==2:break
        p=f.offset(b+.0715)
        p.b(0,.029,14.004,.149,.144,.625,GREEN,'Copper mullion')
        p.b(0,.096,14.014,.125,.092,.608,X,'Folded face',.004)
        for x in (-.058,.058):
            p.b(x,.147,14.004,.009,.019,.578,P,'Standing joint')
        p.b(0,.08,13.755,.142,.154,.059,P,'Shoe')
    block(f,l-.015,r+.015,13.664,BASE,-.049,.123,FOLD,'Apron sill')
    block(f,l-.023,r+.023,BASE-.026,BASE-.009,-.059,.182,X,'Fold')
def spur(f):
    # Set-back braces visible in projection as a row of light rectangular
    # spandrels. The sloping face is the return of a full 1.4 metre rib.
    block(f,-.306,.306,13.643,HEAD+.075,-.153,.097,GREEN,'Lapped upright')
    block(f,-.191,.191,13.747,HEAD+.057,.062,.141,X,'Web')
    block(f,-.171,.171,14.179,14.235,.09,.152,DARK,'Upper hem')
    block(f,-.169,.169,14.176,14.206,.093,.165,P,'Nose')
    for s in (-1,1):
        x=s*.227
        f.b(x,.116,14.001,.122,.162,.668,X,'Folded cheeks',.005)
        f.b(x-s*.051,.193,14.012,.013,.034,.63,P,'Standing seam')
        f.b(x+s*.058,.172,13.998,.019,.034,.634,GREEN,'Corner return')
    shape=[(.096,13.666),(1.518,13.276),(1.518,13.381),(1.085,13.472),(.676,13.618),
           (.34,13.862),(.211,14.059),(.149,14.133),(.096,14.143)]
    mould(f,-.169,.169,shape,GREEN,'Curved buttress')
    # Tapered, folded cover and turned cheeks. Top edge catches west light.
    guide=[(1.53,13.399,.172),(1.081,13.502,.178),(.678,13.648,.159),
           (.348,13.895,.146),(.209,14.079,.149),(.137,14.167,.157)]
    panel(f,'Folded splash plate',[[(a*w,t,z+.012*(1-a*a))for a in(-1.,0.,1.)]for t,z,w in guide],X)
    for s in (-1,1):
        tube(f,[(s*.986*w,t,z+.006)for t,z,w in guide],.009,X,6,'Raised seam')
        f.b(.133*s,1.51,13.377,.083,.15,.041,EDGE,'Foot')
def prepare():
    with g.prototype(LANTERN):lights(ORIGIN)
    with g.prototype(FLASH):spur(ORIGIN)

def level(v):
    return CAP+RISE*(1-(2*v-1)**2)
def pane(f,l,r,k,end,m):
    # f outward projection decreases towards the back of the vault.
    guide=[(-SPAN*i/12,level(i/12))for i in range(k,end+1)]
    mould(f,l,r,guide+[(t,z-.068)for t,z in reversed(guide)],m,'Copper sheet')
def rim(f,x,k,end,m=FOLD,w=.020):
    guide=[(-SPAN*i/12,level(i/12)+.031)for i in range(k,end+1)]
    mould(f,x-w/2,x+w/2,guide+[(t,z-.048)for t,z in reversed(guide)],m,'Standing roll')
def vent(f,l,r,forward):
    # The sloping sheet ends at a real rectangular aperture. End cheeks,
    # aperture reveal and raised lid have independent edges.
    i,j=(2,6) if forward else (6,10)
    guide=[(-SPAN*k/12,level(k/12))for k in range(i,j+1)]
    a=guide[0][0];b=guide[-1][0]
    h=CAP+RISE+.053
    c0=h+.182 if forward else h-.021
    c1=h-.021 if forward else h+.182
    for x in (l,r):
        mould(f,x-.018,x+.018,guide+[(b,c1),(a,c0)],GREEN,'Open light · cheek')
    block(f,l,r,CAP-.07,CAP-.016,b,a,'wcOpen','Opening under vent')
    # A small gap below the lid is visible at the leading edge.
    flap=[(a+.054,c0),(b-.053,c1),(b-.053,c1+.066),(a+.054,c0+.066)]
    mould(f,l-.037,r+.037,flap,'wcCopper','Raised copper light')
    for x in (l+.02,r-.02):
        mould(f,x-.01,x+.01,[(t,z+.023)for t,z in flap],FOLD,'Turned edge')
    y=a if forward else b;low=guide[0][1] if forward else guide[-1][1];u=c0 if forward else c1
    block(f,l+.03,r-.03,low-.01,u-.032,y-.034,y+.009,'wcFrame','Roof vent')
    for n in range(4):
        k=(n+1)*(u-low)/5.
        f.b((r+l)/2,y+.018,low+k,r-l-.06,.078,.015,'wcSlate','Vent blade')
    f.b((r+l)/2,y+.041,low+.032,r-l,.08,.052,FOLD,'Raised kerb')
def vault(q,y,reverse):
    f=Face((q.lo+q.hi)*.5,y)
    half=q.w*.5-.122;l=-half;r=half
    n=66;dx=(r-l)/n
    # Five pairs of flaps, tracking alternate ribs on the UCL aerial.
    openers={max(1,min(n-2,round((x-f.x-l)/dx)-1)) for x in q.edges[1:10:2]}
    # Near-neighbour hues differ less on the open roof than on vertical
    # faces. Use a local sequence to avoid alternating stripes in high views.
    tone=Random(6117+q.s+int(reverse)*31)
    for k in range(n):
        a=l+dx*k;b=a+dx
        m=tone.choice(('wcRoofLight','wcOldSheet','wcSage','wcSage','wcWashedSheet'))
        if k in openers or k-1 in openers:
            i,j=(2,6)if reverse else (6,10)
            pane(f,a,b,0,i,m);pane(f,a,b,j,12,m)
            if k in openers:
                vent(f,a,b+dx,reverse);rim(f,a,0,12)
            else:
                rim(f,a,0,i);rim(f,a,j,12)
        else:
            pane(f,a,b,0,12,m);rim(f,a,0,12)
    rim(f,r,0,12)
    # Vault closure at both ends, carried down to the retained structural deck.
    for s in (-1,1):
        x=s*half
        mould(f,x-.012,x+.012,[(.0,13.614),(-SPAN,13.614)]+
              [(-SPAN*i/12,level(i/12))for i in range(12,-1,-1)],GREEN,'Vault termination')
    # Back face includes grey louvred upstands and the low-set gutter.
    block(f,l,r,13.679,CAP-.029,-SPAN,-SPAN+.081,DARK,'Inner face')
    block(f,l-.012,r+.012,CAP-.171,CAP+.007,-SPAN-.043,-SPAN+.057,X,'Folded rear hem')
    width=(r-l)/33
    for i in range(33):
        x=l+(i+.5)*width
        block(f,x-width*.453,x+width*.453,13.803,14.29,-SPAN-.012,-SPAN+.027,'wcSlate','High lining')
        for k in range(3):
            f.b(x,-SPAN-.021,13.899+.138*k,width*.908,.044,.023,'wcIron','Vent')
    # Folded fascia, dark drip, bright copper on the outer faces.
    block(f,l,r,HEAD-.027,CAP-.024,-.146,.032,EDGE,'Shadow under the roof')
    block(f,l-.02,r+.02,HEAD-.006,HEAD+.088,-.091,.119,GREEN,'Soffit return')
    block(f,l-.023,r+.023,HEAD+.054,HEAD+.087,.048,.147,X,'Soffit edge')
    block(f,l-.019,r+.019,HEAD+.079,HEAD+.186,-.077,.134,EDGE,'Eaves gutter')
    block(f,l-.051,r+.051,HEAD+.147,CAP-.012,-.096,.214,DARK,'Copper fascia')
    block(f,l-.048,r+.048,CAP-.078,CAP+.009,-.036,.236,X,'Outer roll')
    block(f,l-.052,r+.052,CAP-.016,CAP+.014,.019,.253,P,'Weathering')
    for i in range(n):
        x=l+i*dx
        f.b(x,.222,CAP-.051,.022,.065,.109,FOLD,'Fascia seam')
    apron=1.61 if reverse else 1.55
    z0=13.817 if reverse else 13.278
    z1=13.857 if reverse else 13.701
    if reverse:
        # Set curb above the centre valley. Rear upstands end on the roof.
        block(f,l,r,13.641,13.924,-.147,.108,X,'Second curb')
        block(f,l,r,BASE-.018,13.818,.039,.093,GREEN,'Raised lower sill')
    for i in range(11):
        a,b=sorted((q.edges[i]-f.x,q.edges[i+1]-f.x))
        if a<-half:a=-half+.014
        if b>half:b=half-.014
        mid=(a+b)/2
        g.instance(LANTERN,f.p(mid,0,.117 if reverse else 0),0,((b-a)/B,1,1 if not reverse else .992))
        # One row of pale aprons and the seam at every other upright.
        form=[(.039,z1),(apron,z0),(apron,z0-.053),(.039,z1-.053)]
        mould(f,a,b,form,WASH,'Weathered apron')
        for k in (1,2,3):
            x=a+(b-a)*k/4
            mould(f,x-.007,x+.007,[(t,z+.011)for t,z in form],'wcRain','Apron seam')
    for x in q.edges[1:-1]:
        if not reverse:g.instance(FLASH,(x,y,0))
        else:
            p=Face(x,y)
            block(p,-.263,.263,13.809,HEAD+.069,-.119,.159,GREEN,'High upstand')
            mould(p,-.142,.142,[(.124,13.818),(1.529,13.778),(1.529,13.853),(.418,13.979),(.122,14.223)],
                  X,'Inner strut')
            p.b(0,.164,14.067,.331,.045,.087,P,'Standing joint')
            # Low vent boxes at the back of the central valley. Keep the
            # narrow dark-light rhythm of the upright plates above.
            for s in (-1,1):
                p.b(.396*s,1.39,13.948,.264,.277,.162,'wcRain','Low vent')
                p.b(.396*s,1.514,13.938,.23,.062,.144,'wcGutter','Slotted cheek')
                p.b(.396*s,1.391,14.038,.292,.341,.037,'wcRoofLead','Drip')
                for i in (0,1,2):
                    p.b(.396*s,1.556,13.897+i*.046,.213,.036,.022,'wcSteel','Louvre')
    for s in (-1,1):
        x=s*(half-.123)
        f.b(x,.015,14.008,.273,.252,.64,X,'End cover')
        for i in range(5):
            f.b(x,.156,13.84+i*.087,.274,.067,.027,EDGE,'End louvres')
def centre(q,front,rear):
    a=front+SPAN;b=rear-1.595
    x0=q.lo+.022;x1=q.hi-.021
    block(ORIGIN,x0,x1,13.748,13.806,-b,-a,EDGE,'Roof valley')
    for side in (-1,1):
        v=(a+b)*.5+side*1.372
        f=Face(0,v)
        for j in range(2):
            f.b((x0+x1)/2,(j-.5)*.17,13.836,x1-x0,.157,.081,GREY,'Tread')
        for k in (-1,1):f.b((x0+x1)/2,k*.223,13.85,x1-x0,.096,.126,EDGE,'Gutter')
    for i in range(11):
        l,r=sorted((q.edges[i],q.edges[i+1]))
        l+=.151;r-=.151
        y=(a+b)*.5-.054
        f=Face((l+r)*.5,y)
        f.b(0,0,13.859,r-l,1.918,.142,'wcShale','Rooflight kerb')
        cross=[(-.97,13.927),(.97,13.927),(.97,13.963),(.04,14.065),(-.04,14.065),(-.97,13.963)]
        mould(f,(l-r)*.5,(r-l)*.5,cross,'wcHatch','Valley cover')
        for j in range(10):
            x=(r-l)*(j/9-.5)
            mould(f,x-.012,x+.012,[(u,z+.018)for u,z in cross],GREY,'Short roll')
        f.b(0,0,14.072,r-l+.021,.097,.039,EDGE,'Ridge')
        for k in(-1,1):
            f.b(0,k*.945,13.979,r-l+.02,.065,.052,'wcZinc','Tray')
            f.b(k*(r-l)/2,0,13.886,.059,1.991,.136,EDGE,'End stop')
            # Short metal returns and anchor plates at the centre apron.
            x=k*1.113
            f.b(x,0,14.098,.122,.168,.061,'wcRoofLead','Clip')
            f.rod((x,0,14.117),(x,0,14.142),.029,'wcZinc',6)
        if r+.298<q.hi:
            f.b(.5*(r-l)+.151,0,13.825,.294,1.903,.031,'wcSlate','Uncovered flashing')
    rear_edge=rear+SPAN
    stop=Y+q.depth-.18
    block(ORIGIN,x0,x1,13.771,13.822,-stop,-rear_edge,GREY,'Back gutter')
    for k in range(2):
        block(ORIGIN,x0,x1,13.817,13.937,-stop+k*.411,-stop+.053+k*.411,EDGE,'Upstand')
    for x in (x0+.072,x1-.072):
        block(ORIGIN,x-.086,x+.086,13.718,13.975,-stop,-7.933,FOLD,'Side upstand')
def build(q):
    q.group('20 · Reading room roofs')
    front=PLANE
    rear=17.88+(.093 if q.s>0 else 0.)
    # Front cap must stand just clear of the retained 13.216 m core.
    block(q.f,-q.w*.5,q.w*.5,13.184,13.246,-1.986,.41,GREY,'Gutter bed')
    block(q.f,-q.w*.5,q.w*.5,13.227,13.30,-.362,.395,'wcAsh','Weathered coping')
    block(q.f,-q.w*.5,q.w*.5,13.234,13.281,.391,.521,TRIM,'Edge')
    for i in range(39):
        u=(i-19)/39*q.w
        q.f.b(u,.016,13.298,.012,.736,.011,GAP,'Joint')
    vault(q,front,False);vault(q,rear,True);centre(q,front,rear)
