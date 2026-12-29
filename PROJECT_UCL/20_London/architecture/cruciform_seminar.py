"""Two returning flights and the Foyers seminar suites."""
from cruciform_parts import *
from cruciform_tiles import paneldoor, paneltext, radiator
J=6.846

def shell():
    group(D+'09 • Foyer stair')
    # Deck and rear wall each cut to the return flights and stacking risers.
    for h,H_,m in [(I,.198,'cuCarpet'),(J,.126,'hubSlateCarpet')]:
        for x,X,y,Y in [(-4.723,1.822,-91.908,-84.283),(1.822,4.135,-88.699,-84.275),(3.925,4.134,-91.886,-88.631)]:
            block('Foyer slab',x,X,y,Y,h-H_,h-.023,'wallIvory')
            block('Felt',x,X,y,Y,h-.023,h,m)
    block('Floor over the link',-3.482,3.101,-100.176,-91.897,I-.187,I,'hubSlateCarpet')
    block('Ceiling over the link',-3.442,3.121,-100.184,-91.9,6.748,6.979,'wallIvory')
    block('Lobby party',.511,3.971,-87.445,-87.314,I,J,'wallIvory')
    block('Wall head',.671,3.853,-87.442,-87.332,J,8.925,'wallIvory')
    block('Foyer ends',1.791,4.111,-92.078,-91.825,G,8.921,'stockGower')
    block('Foyer lining',1.792,3.993,-91.834,-91.777,G,8.93,'wallIvory')
    block('Attic lining',-4.119,1.838,-91.633,-91.479,J,8.929,'wallIvory')
    block('Attic cheek',-4.209,-3.927,-91.729,-84.693,J,8.923,'wallIvory')
    block('Attic cheek',3.911,4.045,-91.842,-84.696,J,8.921,'wallIvory')
    f=Face(1.798,-89.538,-H)
    panel(f,4.257,G,3.819,[(-1.462,1.102,G,G+2.16)],.096,-.017,'wallIvory')
    paneldoor(f.offset(-1.463),G,1.034,2.143)
    paneltext(f,-.527,.063,G+1.571,.721,.279,['Foyers','Seminar Rooms 1, 2 & 3'])
    block('Stair wall',1.737,1.854,-91.902,-88.707,I,8.913,'wallIvory')
    for h,z,n,tag,base in [(G,I,10,1,-88.639),(I,J,8,2,-88.676)]:
        r=(z-h)/(2*n);d=(base+90.805)/n
        u=2.322;v=3.379
        for step_id in range(2):
            s=1 if step_id else -1
            q=Face(u,base,pi)if not step_id else Face(v,-90.805)
            pos=h+step_id*r*n
            for i in range(n):
                level=pos+r*(i+1)
                q.b(0,-d*(i+.5),level-.134,1.039,d+.001,.268,'wallIvory','Step')
                q.b(0,-d*(i+.5),level-.018,1.029,d+.001,.036,'cuGreige','Tread')
                q.b(0,-d*i-.032,level-.009,1.043,.061,.019,'cuSilver','Edge')
                for j in (0,1):
                    q.b(0,-d*i-.014-j*.019,level-.001,1.03,.009,.006,'cuMist','Anti-slip')
                a=-.486
                for j in (-.08,-.03):
                    q.b(a,-d*i+j,level+.396,.018,.024,.857,'cuQuarry','Spindle')
                x=i*d
                b=q.offset(a,-x,pi/2)
                for v1 in (.284,.612):
                    ring(b,.087,.008,level+v1,.067,.011,'cuBlack',14)
                    boss(b,.085,.021,level+v1,.015,.058,'cuQuarry')
                    b.rod((.019,.013,level+v1-.022),(.142,.013,level+v1+.086),.008,'cuBlack',6)
            for p,h1,m in ((.765,.018,'cuBlack'),(.847,.039,'oakMid'),(.106,.021,'cuQuarry')):
                q.rod((-.485,0,pos+r+p),(-.485,-d*n,pos+r*n+p),h1,m,10)
            for j in (0,1):
                v1=pos+r*(1+j*(n-1))
                q.rod((-.486,-d*n*j,v1-.02),(-.486,-d*n*j,v1+.891),.029,'cuQuarry',8)
                sphere('Wreathed rail',q.p(-.486,-d*n*j,v1+.856),.055,'oakMid',10,6)
        block('Half-landing',1.792,3.983,-91.785,-90.791,h+r*n-.161,h+r*n,'cuGreige')
        f=Face(2.851,-91.776,pi)
        ucl(f,0,.02,h+r*n+1.27,1.148,'Floor '+str(tag),.312,cap='Foyers • seminar rooms')
        for x in (2.823,):
            area('Foyer stair',(x,-91.231,h+r*n+2.337),47,1.203,1.105)
    block('Foyer passage',1.827,3.943,-88.631,-87.454,G-.034,G,'cuCarpet')
    block('Stair side',3.906,4.017,-91.71,-88.628,G,5.004,'wallIvory')
    g=Face(3.906,-90.624,-H)
    grid(g,1.144,.896,G+2.646,.026,4,2,'sash','windowSmoke',.046,.021)
    reveal(g,1.19,.932,G+2.646,.029,'wallIvory',.058,True)
    area('Stair reflected daylight',(3.666,-90.681,G+2.749),21,.958,.849,target=(1.844,-90.174,G+1.931),color=(.76,.839,1))
    # Let the closing wall wrap behind the narrow bridge on its return.
    f=Face(-.282,-91.909,pi)
    panel(f,4.128,I,6.821,[(-1.427,1.062,I,I+2.116)],.147,-.076,'wallIvory')
    paneldoor(f.offset(-1.427),I,1.034,2.103,True)
    paneltext(f,-.521,.022,I+1.554,.597,.217,['Foyer 101','Seminar Room 1'])
    for h,k in ((I,102),(J,201)):
        f=Face(.522,-88.295,H)
        panel(f,7.203 if k==102 else 6.897,h,6.794 if h==I else 8.981,[(.173,1.018,h,h+(2.121 if k==102 else 2.019))],.135,-.043,'wallIvory')
        paneldoor(f.offset(.173,0,pi),h,1.004,2.096 if h==I else 1.994,True)
        paneltext(f,-.641,.036,h+1.419,.552,.193,['Foyer '+str(k),'Seminar Room '+('2' if h==I else '3')])
    for x,y,z,p in [(2.909,-88.067,6.644,57),(1.028,-90.634,6.674,53),(2.535,-88.047,8.826,44),(2.454,-90.734,8.829,63)]:
        spot(Face(x,y),0,0,z,1.291,1.714,p,.119)
        
def library():
    with kit('Cruciform • skid-base'):
        f=Face(0,0)
        f.b(0,0,.453,.445,.431,.061,'cuBlack','Woven seat',.021)
        # Black-canvas cantilever chair with exposed chromed tubing.
        for s in (-1,1):
            x=s*.214
            p=[(x,-.204,.017),(x,.163,.017),(x,.193,.03),(x,.193,.387),(x,.164,.429),(x,-.148,.429),(x,-.205,.489),(x,-.249,.781)]
            for a,b in zip(p,p[1:]):f.rod(a,b,.012,'brushedMetal',7)
        f.rod((-.215,-.204,.017),(.215,-.204,.017),.012,'brushedMetal',7)
        f.b(0,-.219,.689,.425,.061,.293,'cuBlack','Seat back',.023)
        for j in range(10):
            f.b(0,-.183,.577+j*.023,.372,.011,.006,'cuQuarry','Woven fibre')
    with kit('Cruciform • luminaire'):
        f=Face(0,0)
        f.b(0,0,0,1.237,.296,.051,'cuSilver','Luminaire')
        for s in (-1,1):f.rod((-.572,s*.082,-.036),(.572,s*.082,-.036),.017,'opalGlow',8)
        for i in range(16):f.b((i-7.5)*.078,0,-.039,.009,.293,.046,'cuMist','Louvre')
        for i in (-1,1):f.b(0,i*.14,-.027,1.234,.026,.085,'cuMist','Reflector')
def suite(k,z,x,y,X,Y,rows,seats,light):
    group(D+str(k)+' • Seminar Room '+{101:'1',102:'2',201:'3'}[k])
    u=(x+X)/2;v=(y+Y)/2
    f=Face(u,y+.027,pi)
    # Room axis runs along the length. The teaching wall remains continuous.
    depth=(Y-y-2.997)
    if k==201:depth-=.117
    cap=light-z
    for j in range(rows):
        w=1.622 if k!=201 else 1.314
        y0=y+1.558+(j+.5)*depth/rows;d=depth/rows-.011
        box('Drywipe top',(u,y0,z+.735),(w,d,.049),'wallIvory',bevel=.008)
        box('Fascia',(u,y0,z+.683),(w-.044,d-.058,.067),'cuMist')
        for s in (-1,1):
            for a in (-1,1):
                box('Leg',(u+s*.437*w,y0+a*.431*d,z+.344),(.048,.048,.684),'cuSilver')
        for t in (-1,1):
            box('Lid',(u+t*.179,y0,z+.762),(.184,.091,.007),'cuSilver')
            box('Brush',(u+t*.179,y0+.031,z+.766),(.157,.018,.007),'cuQuarry')
    rng=Random(k)
    for side in (-1,1):
        for j in range(seats):
            a=side*(-H)+rng.uniform(-.071,.071)
            y0=y+1.566+(j+.5)*depth/seats
            put('Cruciform • skid-base',u+side*(w/2+.344),y0,z,a)
            if j%3==0:
                box('Worksheet',(u+side*.479,y0,z+.764),(.279,.217,.008),'cuSnow',rot=.069*side)
                for t in range(6):box('Lines',(u+side*.503-.026*t,y0,z+.768),(.006,.147,.002),'cuMist')
                beam('Pen',(u+side*.352,y0+.137,z+.767),(u+side*.482,y0+.174,z+.767),.007,'cuBlue',6)
    if k!=201:
        for j in range(5):
            y0=v+(j-2)*.544
            put('Cruciform • skid-base',x+.354,y0,z,H)
    for j in (-1,1):
        put('Cruciform • skid-base',u+j*.287,Y-.975,z,pi)
    # Dual screen and its whiteboard. Centre of 102 is behind solid wall.
    f.b(0,.044,z+1.42,3.451,.083,1.394 if k!=201 else .936,'cuSilver','Board')
    f.b(0,.096,z+1.42,3.391,.025,1.343 if k!=201 else .883,'cuSnow','Whiteboard')
    f.b(0,.119,z+.774,3.449,.098,.041,'cuMist','Pen tray')
    q=f.offset(-.58,.129)
    q.b(0,0,z+1.457,1.567,.073,.905,'cuInk','Screen',.016)
    q.b(0,.043,z+1.456,1.507,.021,.848,'cuDenim','Presentation')
    q.b(0,.067,z+1.759,1.391,.017,.14,'cuTeal','Course ribbon')
    tone(q,'UCL   |   Medical Sciences',0,.081,z+1.765,.078,'inkwhite')
    tone(q,'Seminar Room '+{101:'1',102:'2',201:'3'}[k],-.215,.068,z+1.497,.071,'cuSnow')
    for i in range(5):
        q.b(-.203,.071,z+1.384-.038*i,.563+(i%4)*.037,.008,.01,'cuMist','Slide text')
    for i in range(12):
        a=i*.32;u1=.461+.102*cos(a);v1=.42-.102*cos(a)
        q.rod((u1,.076,z+1.18+.034*i),(v1,.076,z+1.18+.034*i),.005,'cuTeal')
        for x1,m in ((u1,'cuLime'),(v1,'cuMist')):boss(q,x1,.086,z+1.18+.034*i,.013,.016,m)
    q.b(0,.023,z+1.952,.236,.108,.057,'cuBlack','Camera')
    boss(q,0,.098,z+1.952,.026,.039,'cuInk',12)
    boss(f,1.523,.167,z+1.759,.149,.089,'cuInk',22)
    boss(f,1.523,.178,z+1.759,.139,.014,'cuSnow',22)
    for i in range(12):boss(f,1.523+.123*cos(i*pi/6),.181,z+1.759+.123*sin(i*pi/6),.006,.01,'cuBlack',7)
    for a,r in ((2.796,.092),(.871,.061)):f.rod((1.523,.186,z+1.759),(1.523+r*cos(a),.186,z+1.759+r*sin(a)),.006,'cuInk',6)
    f.b(0,.304,z+.372,2.541,.45,.688,'oakLight','AV cabinet')
    for j in range(4):
        f.b((j-1.5)*.622,.532,z+.383,.613,.037,.612,'oakLight','Panel')
        f.b((j-1.5)*.622+.174,.561,z+.574,.082,.023,.021,'cuSilver','Pull')
    for y0 in (v-1.622,v+1.398):
        for a in (-1,1):
            put('Cruciform • luminaire',u+a*.894,y0,light-.066,H)
            area('Seminar rail',(u+a*.894,y0,light-.168),78 if k!=201 else 53,1.641,2.368,color=(.91,.938,1))
    for s in (-1,1):f.b(s*1.88,.083,z+1.624,.194,.212,.472,'cuQuarry','Speaker')
    for i in range(9):f.b(1.206,.128,z+1.184+i*.058,.244+(i%4)*.046,.007,.007,'cuBlue','Annotations')

def halls():
    group(D+'10 • Sashes and reveals')
    f=Face(-.182,-84.519)
    panel(f,7.192,I,6.823,[(x,.955,4.289,6.231)for x in (-2.66,-.882,.882,2.58)],.079,-.021,'wallIvory')
    for x in (-2.66,-.882,.882,2.58):
        f.b(x,.03,4.317,1.147,.295,.063,'wallIvory','Sill')
        f.b(x,.056,6.291,1.129,.108,.115,'cuMist','Roller cassette')
        v=5.381 if x>0 else 6.099 if x>-1 else 5.832
        f.l(x,.044,v,6.244,1.097,.018,'cuSnow','Blind')
        f.b(x,.04,v,1.112,.031,.025,'cuSilver','Bar')
    f=Face(-4.139,-88.535,H)
    panel(f,6.927,I,6.822,[(x,1.252,4.292,6.328)for x in (-2.093,0,2.083)],.123,-.072,'wallIvory')
    for x in (-2.093,0,2.083):
        f.b(x,.039,4.317,1.214,.332,.074,'wallIvory','Cill')
        f.b(x,.081,6.102,1.229,.037,.452,'cuSnow','Blind')
    block('West partition',-4.27,-2.163,-91.983,-91.788,I,J,'wallIvory')
    block('Study end',-3.48,3.224,-100.177,-99.998,I,6.979,'wallIvory')
    for i,x in [(-1,-3.378),(1,2.985)]:
        f=Face(x,-95.982,-i*H)
        panel(f,8.161,I,6.978,[(u,1.456,4.843,6.406)for u in (-2.501,0,2.501)],.157,-.086,'stockGlaze')
        panel(f,8.161,I,6.764,[(u,1.427,4.889,6.361)for u in (-2.501,0,2.501)],.074,.016,'wallIvory')
        for u in (-2.501,0,2.501):
            grid(f.offset(u),1.441,1.569,5.627,-.076,3,3,'sash','clearPane',.056,.028)
            f.b(u,.066,4.877,1.603,.311,.057,'wallIvory','Rebated sill')
            radiator(f,u,1.257,I,.093)
            f.b(u,-.21,4.774,1.837,.347,.101,'cuMarl','String')
            f.b(u,-.241,6.473,1.714,.274,.137,'cuCookie','Lintel')
    suite(102,I,-4.072,-91.795,.422,-84.735,3,6,6.695)
    suite(101,I,-3.234,-99.942,2.845,-92.078,4,7,6.746)
    suite(201,J,-3.821,-91.39,.409,-85.128,2,4,8.829)
    # 102 north-side door in the cross wall.
    for z in (I,J):area('Foyer landing',(2.836,-86.199,6.429 if z==I else 8.694),73,1.987,1.963)
def build():
    library();shell();halls()
    p=[at(x,y,z)for x,y,z in ((-.19,-87.2,G),(.181,-87.961,G),(1.443,-88.064,G),(2.303,-88.119,G),(2.312,-88.646,G+.077),(2.303,-90.823,(G+I)/2+.073),(2.385,-91.173,(G+I)/2+.073),(3.273,-91.174,(G+I)/2+.073),(3.359,-90.789,(G+I)/2+.073),(3.344,-88.651,I+.047),(3.299,-88.014,I))]
    route('Cruciform • Foyer stair to 102',p+[at(x,y,I)for x,y in [(2.41,-87.985),(1.341,-88.091),(.162,-88.12),(-.029,-88.195),(-.038,-90.346),(-.631,-90.807)]])
    route('Cruciform • seminar room 101',[at(x,y,I)for x,y in [(2.41,-87.985),(1.282,-88.105),(1.153,-89.361),(1.145,-92.873),(1.707,-93.237),(1.786,-97.908)]])
    route('Cruciform • second return to room 201',[at(x,y,z) for x,y,z in ((3.299,-88.014,I),(2.323,-88.06,I),(2.31,-88.698,I+.063),(2.316,-90.807,(J+I)/2),(2.422,-91.177,(J+I)/2),(3.289,-91.174,(J+I)/2),(3.379,-90.803,(J+I)/2),(3.364,-88.685,J),(3.237,-88.014,J),(1.713,-88.05,J),(-.011,-88.124,J),(-.011,-89.523,J))])
    for i,title,p,q,l in [
        (863,'Cruciform • returning flight',(2.34,-88.133,G+1.565),(2.772,-90.869,G+2.396),18),
        (864,'Foyer 102 • seminar room 2',(-.307,-85.273,I+1.557),(-1.763,-89.713,I+1.187),19),
        (865,'Foyer 102 • Gower-facing sashes',(-3.442,-90.949,I+1.489),(-1.872,-86.563,I+1.109),22),
        (866,'Foyer 101 • seminar room 1',(1.895,-93.113,I+1.567),(-.254,-97.253,I+1.109),21),
        (867,'Cruciform • under the mansard',(-.269,-90.47,J+1.454),(-1.794,-86.55,J+1.194),20)]:
        camera(i,title,p,q,l)
