"""Cruciform façade at walking distance. Details after UCL and AccessAble street photos."""
from cruciform_parts import *
def bicycle():
    # Small step-through cycle, like the one in the March 2025 AccessAble entrance photograph.
    f=A.offset(-3.136,2.026,.029)
    base=.011
    for s in (-1,1):
        x=.535*s
        ring(f,x,0,.348,.324,.019,'ironInk',36);ring(f,x,0,.348,.305,.009,'cuSilver',32)
        for j in range(26):
            a=j*tau/26
            f.rod((x,.024*(-1)**j,.348),(x+.302*cos(a+.161),0,.348+.302*sin(a+.161)),.0024,'cuSilver',4)
        boss(f,x,.051,.348,.033,.101,'cuSilver',8)
        boss(f,x,.063,.348,.019,.028,'cuQuarry',6)
        for i in range(11):
            a=(i*.067+.064)*pi
            f.rod((x+.352*cos(a),0,.348+.352*sin(a)),(x+.352*cos(a+.211),0,.348+.352*sin(a+.211)),.017,'cuSilver',7)
        for i in (0,1):f.rod((x,0,.348),(x+s*.226*i,0,.693-.087*i),.007,'cuSlate',5)
    f.rod((-.198,0,.912),(.021,0,.293),.019,'cuDenim',9)
    pts=[(.021,0,.293),(.121,0,.344),(.232,0,.458),(.334,0,.692)]
    for u,v in zip(pts,pts[1:]):f.rod(u,v,.028,'cuDenim',10)
    f.rod((-.086,0,.492),(.306,0,.64),.012,'cuSilver',7)
    for s in (-1,1):
        f.rod((-.535,s*.033,.348),(.024,s*.049,.299),.012,'cuDenim',7)
        f.rod((-.535,s*.039,.348),(-.157,s*.007,.792),.013,'cuDenim',7)
        f.rod((.535,s*.039,.348),(.355,s*.009,.656),.014,'cuDenim',8)
        f.rod((-.533,s*.046,.349),(-.636,s*.071,.771),.007,'cuSilver',5)
        f.rod((-.559,s*.04,.346),(-.379,s*.066,.767),.007,'cuSilver',5)
        f.b(-.509,s*.072,.766,.437,.014,.021,'cuSilver','Carrier')
        f.rod((-.176,.064*s,.782),(-.631,.065*s,.782),.008,'cuSilver',5)
        f.rod((.023,s*.062,.294),(.119*s,s*.078,.293+.142*s),.014,'cuSilver',8)
        f.b(.112*s,s*.153,.295+.142*s,.073,.113,.023,'cuSlate','Pedal')
    ring(f,.023,.069,.296,.099,.011,'cuSilver',19)
    for s in (-1,1):f.rod((-.541,.062,.352+.044*s),(.023,.068,.295+s*.094),.006,'cuQuarry',5)
    for j in range(5):f.b(-.341-j*.087,0,.773,.009,.143,.016,'cuSilver','Carrier')
    for s in (-1,1):
        f.rod((-.11,0,.878),(-.27,s*.062,.898),.031,'cuBlack',9,.044)
        f.rod((.281,.005*s,.937),(.341,.201*s,.98),.013,'cuSilver',8)
        f.rod((.341,.201*s,.98),(.239,.288*s,1.041),.018,'cuBlack',9)
    f.rod((.352,0,.661),(.283,0,.958),.017,'cuSilver',9)
    f.b(-.714,0,.738,.023,.082,.063,'cuScarlet','Reflector')
    # D-lock at the rail, front light, independent cables and rear bell.
    f.rod((-.156,.014,.725),(-.176,-.244,.778),.018,'ironInk',7)
    f.rod((-.046,.014,.684),(-.064,-.244,.758),.018,'ironInk',7)
    f.rod((-.175,-.244,.778),(-.064,-.244,.758),.016,'cuSlate',7)
    for s in (-1,1):
        pts=[(.245,.274*s,1.047),(.438,.168*s,.848),(.419,.041*s,.717),(.348,.019*s,.656)]
        for u,v in zip(pts,pts[1:]):f.rod(u,v,.004,'ironInk',4)
    sphere('Lamp',f.p(.385,0,.827),(.065,.043,.039),'cuSilver',10,6)
    sphere('Bell',f.p(.316,.199,1.017),(.029,.027,.021),'cuSilver',10,5)
def threshold(f):
    group(D+'05 • Threshold / street fittings')
    bicycle()
    # Wet-floor sign tucked against the left inner door jamb.
    q=f.offset(-.768,.361,.036)
    for s in (-1,1):
        q.poly([(-.153,G+.027),(.153,G+.027),(.119,G+.525),(-.119,G+.525)],
               s*.093-.013,s*.093+.013,'cuGold','Folding caution sign')
        for t in (-1,1):
            q.rod((t*.106,s*.093,G+.521),(t*.099,.001,G+.604),.019,'cuGold',6)
            q.b(t*.124,s*.093,G+.023,.051,.045,.046,'cuGold','Foot')
    q.b(0,0,G+.605,.193,.03,.026,'cuGold','Carry handle')
    q.b(0,.114,G+.422,.187,.014,.044,'cuInk','Band')
    tone(q,'CAUTION',0,.124,G+.425,.033,'cuTile')
    tone(q,'WET FLOOR',0,.112,G+.126,.033,'cuInk')
    q.poly([(-.068,G+.221),(.068,G+.221),(0,G+.352)],.108,.119,'cuInk','Triangle')
    tone(q,'!',0,.12,G+.272,.093,'cuGold')
    # Fixings, spotting and the light over the transom.
    for s in (-1,1):
        for x in (.396,.919):
            boss(f,s*x,1.875,3.992,.006,.012,'cuQuarry',8)
        for x in (1.223,1.746):
            for z in (.661,1.005):boss(f,s*x,1.981,z,.014,.047,'cuSilt',7)
    cyl('Reflector',f.p(0,1.462,3.57),.136,.034,'cuQuarry',19)
    cyl('Porch lens',f.p(0,1.462,3.546),.111,.019,'opalWarm',18)
    # Photographed mast is usually bare. The eye and two lines are separate.
    cyl('Lodge flagstaff',f.p(0,1.789,8.664),.056,8.178,'cuSilver',14,.024)
    for z,r in ((4.564,.084),(4.626,.104),(4.732,.064),(5.491,.063),(12.744,.056)):
        cyl('Collar',f.p(0,1.789,z),r,.053,'cuQuarry' if z<5 else 'cuSilver',12)
    sphere('Truck',f.p(0,1.789,12.819),.053,'cuGold',12,6)
    for s in (-1,1):f.rod((.044*s,1.798,12.707),(.087*s,1.815,4.725),.004,'cuGreige',4)
    f.b(0,1.71,4.543,.27,.262,.083,'cuMarl','Shoe')
    for i in range(4):
        a=i*pi*.5
        cyl('Fixing',f.p(.127*cos(a),1.71+.114*sin(a),4.591),.016,.03,'cuQuarry',6)
    # Moulded granite capitals and a third concentric bead in each volute.
    for s in (-1,1):
        q=f.offset(s*1.516,1.581)
        for j in range(18):
            a=(j-8.5)*pi/17
            q.rod((.153*sin(a),.161+.152*cos(a),1.609),(.153*sin(a),.161+.152*cos(a),3.286),.003,'cuMarl',4)
        for x in (-.141,.141):
            for j in range(32):
                def pt(i):
                    a=.38*i;r=.069-.0018*i
                    return (x+r*cos(a),.423,3.491+r*sin(a))
                q.rod(pt(j),pt(j+1),.0058,'cuRusset',5)
        for j in range(5):
            x=(j-2)*.048
            q.b(x,.339,3.55,.021,.058,.066,'cuOchre','Egg and dart')
            sphere('Drop',q.p(x,.348,3.526),(.017,.016,.024),'cuBole',7,4)
    # Drainage scars directly below the stone coping and ledge.
    rng=Random(1905)
    for s in (-1,1):
        for i in range(18):
            x=s*rng.uniform(1.891,3.301);z=rng.choice((2.481,2.781,3.036))
            h=rng.uniform(.027,.081)
            f.b(x,.089,z-h*.5,.009+(.019*rng.random()),.009,h,'cuSilt','Rain trace')
        for j in range(14):
            x=s*(.12+.109*j);z=4.407+.158*(x/1.663)**2
            f.b(x,1.883,z,.016,.009,.059,'cuRusset','Joint shadow')
    # On the ledge, made separately from the tall street candelabra.
    for u in (-16.236,-9.173,-4.717,5.619,12.112,18.455):
        q=f.offset(u,.116)
        q.b(0,.183,1.997,.338,.168,.092,'cuSlate','Linear luminaire')
        q.b(0,.189,2.044,.313,.136,.016,'opalWarm','Lens')
def night(f):
    group(D+'06 • Terracotta / evening')
    # Separate architectural washers. Powers approximate the warm UCL dusk photographs.
    for s in (-1,1):
        area('Lodge uplight',f.p(s*1.524,1.441,4.799),38,.703,.282,target=f.p(s*2.3,-.123,6.021),color=(1,.672,.414))
        area('Portal reveal',f.p(s*1.861,2.471,.539),11,.437,.254,target=f.p(s*1.43,1.658,3.505),color=(1,.621,.361))
    for p,t in [((5.635,-90.755),(7.971,-94.911)),((-8.478,-90.202),(-10.842,-94.805)),
            ((11.483,-87.345),(12.739,-93.251)),((-14.639,-87.141),(-16.129,-93.113)),
            ((16.459,-89.004),(18.628,-94.015)),((-19.583,-88.714),(-21.914,-93.891)),
            ((21.144,-85.761),(22.716,-89.636)),((-24.617,-85.01),(-25.928,-88.695))]:
        xyz=(*p,3.411);goal=(*t,13.182)
        area('Waterhouse • ward wash',xyz,321,1.967,.711,target=goal,color=(1,.689,.452))
        cyl('Fitting',(*p,3.171),.139,.271,'cuSlate',12)
        cyl('Lens',(*p,3.312),.104,.022,'opalWarm',12)
        cyl('Post',(*p,2.368),.037,1.529,'cuQuarry',8)
    for x in (-5.381,2.462):
        area('Belfry roof wash',(x,-111.013,25.694),251,2.347,1.566,target=(-1.621,-117.997,32.177),color=(1,.673,.392))
    area('East stair lantern',(-1.66,-101.318,12.212),431,3.004,1.953,target=(-1.664,-108.52,20.021),color=(1,.744,.484))
def views():
    camera(896,'Cruciform • the gate cycle',A.p(-3.542,4.312,1.21),A.p(-2.915,1.721,.858),23.6)
    camera(897,'Cruciform • portico in the rain',A.p(-2.669,6.873,1.544),A.p(.129,1.222,3.283),24.)
    camera(898,'Cruciform • lantern and terracotta',A.p(.287,8.357,3.504),A.p(1.691,.198,5.961),31.3)
    camera(899,'Gower Street • the ward lights',A.p(-15.508,15.746,2.699),A.p(-.627,-11.721,11.423),21.3)
def build():
    threshold(A);night(A);views()
