"""Housman Room, interpreted in accordance with the 2023 Wilkins plan.
The high portion of the room has a bow overlooking the Slade yard.
"""
from maps_earth import *
from maps_earth_link import wooddoor
D=H.at(z=G);A=H.at(z=U)
FELT='erHemp'
def skin():
    # Lounge: furniture may change with events, the columns and the step
    # between the old and extended rooms follow the survey's figure 59.
    f=D
    f.slab('Felt',-.234,12.344,.151,16.172,-.064,0,FELT)
    f.slab('Ceiling',-.027,12.456,.009,16.208,4.808,4.936,PAPER)
    f.wall(-.049,12.427,16.062,-.011,4.841,PAPER)
    f.dado(.055,12.276,15.972,WO,.228)
    q=f.at(.066,0,T)
    q.wall(.071,16.152,0,0,4.844,PAPER,[(7.464,2.284,3.154)])
    q.dado(.096,6.346,-.09,WO,.227);q.dado(8.613,16.131,-.09,WO,.227)
    q=f.at(12.234,0,-T)
    q.wall(-16.15,-.079,0,0,4.843,PAPER,[(-7.481,3.533,3.969)])
    q.dado(-16.061,-9.271,-.096,WO,.217);q.dado(-5.734,-.122,-.09,WO,.217)
    f.b('Wall',3.381,.214,2.418,6.671,.316,4.827,PAPER)
    f.dado(.114,12.226,.393,WO,.224)
    # Fixed windows in the older room, looking towards Physics.
    f.b('Sill',9.461,.222,.535,5.774,.337,1.07,PAPER)
    f.b('Over windows',9.461,.229,4.572,5.774,.347,.67,PAPER)
    for j in range(3):
        x=7.656+j*1.842
        screen(f,x,.184,2.643,1.508,3.206,3,5,W,PANE,.032)
        for side in(-1,1):
            f.b('Window pier',x+side*.837,.212,2.637,.206,.352,3.266,PAPER)
        f.b('Stool',x,.467,1.019,1.761,.416,.109,W)
        f.b('Valance',x,.388,4.144,1.819,.258,.163,W)
        f.light('ASCR | borrowed light',x,.569,2.682,123.,1.331,2.749,(x,5.16,1.087),(.83,.936,1.))
    radiator(f.at(9.488,.571,pi),0,4.41,.565)
    # Coffered ceiling over four pairs of posts.
    for x in(.262,2.884,9.887,12.149):
        for h,w,z in((.251,.534,4.615),(.102,.619,4.712),(.08,.683,4.756)):
            f.b('Spine',x,8.12,z,w,15.86,h,W)
    for y in(.342,2.737,4.529,11.258,13.261,15.871):
        f.b('Rib',6.158,y,4.633,12.204,.434,.289,W)
        f.b('Bead',6.159,y,4.743,12.269,.571,.079,W)
    with g.prototype('ASCR | plaster column'):
        for z,w,h in((.127,.473,.251),(.289,.431,.075),(2.318,.369,4.013),(4.249,.471,.081),(4.323,.51,.076),(4.416,.559,.128),(4.532,.62,.125)):
            O.b('Pier',0,0,z,w,w,h,W)
        for i in range(4):
            q=O.at(a=i*T)
            frame(q,0,-.189,2.486,.293,.031,3.201,.019,'erPaper')
            q.b('Collar',0,-.233,.152,.435,.047,.299,WO)
    for x in(2.884,9.887):
        for y in(2.737,4.529,11.258,13.261):f.ins('ASCR | plaster column',x,y)
    # Transition to the dining room. Riser count fitted to the bridge datum.
    f.b('Header',12.208,7.491,4.263,.493,3.671,.664,W)
    f.b('Cap',12.155,7.491,3.916,.597,3.837,.113,W)
    for y in(5.684,9.274):
        f.b('Jamb',12.203,y,1.943,.466,.213,3.891,W)
    for j in range(8):
        z=(j+1)*(U-G)/8
        f.b('Tread',11.482+j*.273,7.488,z-.188,.276,3.045,.376,'erOrt')
        f.b('Edge',11.361+j*.273,7.488,z-.018,.069,3.045,.047,'erGrain')
    for i in(-1,1):
        y=7.482+i*1.448
        f.b('Landing wall',12.969,7.479+i*1.637,.634,1.779,.342,1.284,W)
        for j in(0,3,7):
            x=11.471+.272*j
            z=(j+1)*(U-G)/8
            f.rod('Support',(x,y,z-.127),(x,y,z+.949),.029,BR)
        f.path('Timber handrail',[(11.159,y,.953),(11.415,y,1.066),(13.428,y,U-G+.981),(13.875,y,U-G+.981)],.039,WO)
    extension()
def extension():
    f=A
    # Envelope follows the measured ends of the Slade yard bow, joining the
    # original wall at the narrow south-west return.
    curve=[(14.138+6.927*j/9,13.432+1.73*sin(pi*j/9)) for j in range(10)]
    outer=[(12.177,-.156),(21.254,-.156),(21.168,13.432)]+curve[::-1]+[(12.178,13.432)]
    # Leave the stair well open through both the substrate and the floor.
    plan=outer+[(12.177,9.031),(13.527,9.031),(13.527,5.935),(12.177,5.935)]
    f.poly('Bar extension',plan,-1.361,-.029,'stock')
    f.poly('Parquet',plan,-.061,.0,'erOrt')
    f.poly('Upper ceiling',outer,3.621,3.813,W)
    f.poly('Flat roof',outer,3.81,3.914,'lead')
    f.b('Side wall',21.061,6.706,1.851,.294,13.882,3.871,PAPER)
    f.b('Base',20.884,6.715,.104,.071,13.625,.209,WO)
    f.b('Closed return',13.144,13.408,1.866,2.014,.229,3.77,PAPER)
    f.b('Closed return',12.343,14.654,1.848,.182,2.628,3.778,'stock')
    f.b('Entrance return',12.876,-.073,1.851,1.337,.271,3.812,W)
    f.b('Bar return',18.267,-.073,1.851,5.98,.271,3.812,W)
    f.b('Door head',14.55,-.073,3.028,2.079,.273,1.351,W)
    signs(f.at(14.559,.062,pi),'KLB     /     Wilkins',0,1.828,2.753,BLUE,.137)
    f.b('Reveal',14.536,.025,2.321,1.909,.202,.119,WO)
    for x in(13.709,15.343):f.b('Reveal',x,.025,1.175,.164,.21,2.351,WO)
    f.b('Side return',12.346,2.876,1.866,.147,5.787,3.826,W)
    f.b('Side return',12.346,11.219,1.866,.147,4.162,3.826,W)
    # Nine individually glazed planes of the bow window.
    for j,(p,q) in enumerate(zip(curve,curve[1:])):
        a,w=edge(f,p,q)
        for z,h,d,m in((-.176,1.571,.219,'stock'),(.753,.289,.268,PAPER),(.946,.119,.367,ASH),(3.385,.548,.313,W),(3.771,.181,.387,'nStone')):
            a.b('Bow window',0,0,z,w+.063,d,h,m)
        screen(a,0,0,2.051,w+.034,2.241,1,2,W,PANE,.044)
        a.b('Top rail',0,-.07,2.853,w,.086,.064,W)
        if j%3==1:a.light('ASCR | bow',0,-.318,2.247,102.,2.103,2.23,(0,-4.853,.732),(.84,.909,1.))
def tables():
    f=O
    with g.prototype('ASCR | Jeffery octagonal table'):
        for h,r,t,m in((.627,.628,.068,WO),(.692,.694,.071,WO),(.733,.671,.016,BR),(.744,.658,.014,WO),(.752,.532,.011,'erOrt')):
            f.col('Octagon',0,0,h,r,t,m,8)
        for i in range(8):
            a=f.at(a=i*pi*.25+pi/8)
            a.b('Fillet',.562,0,.752,.009,.449,.006,BR)
            a.b('Apron',.532,0,.598,.087,.437,.079,WO)
            if i%2:continue
            for h,r,t,R in ((.054,.058,.102,.049),(.157,.061,.102,.071),(.346,.05,.298,.072),(.562,.073,.133,.079)):
                a.col('Turned leg',.475,0,h,r,t,WO,10,R)
            a.b('Stretcher',.228,0,.179,.523,.063,.047,WO)
        f.col('Boss',0,0,.216,.128,.121,WO,8)
    with g.prototype('ASCR | soft chair'):
        for s in(-1,1):
            for i in(-1,1):O.col('Foot',s*.331,i*.311,.089,.042,.179,WO,8,.058)
            cushion(f,s*.346,.003,.443,.153,.754,.377,.064,RED)
        cushion(f,0,0,.218,.805,.795,.201,.077,RED)
        cushion(f,0,-.067,.368,.574,.616,.19,.069,RED)
        cushion(f,0,.278,.601,.796,.191,.559,.074,RED,True)
        cushion(f,0,.168,.608,.537,.136,.382,.053,RED,True)
    with g.prototype('ASCR | newspaper'):
        f.b('Paper',0,.0,.007,.357,.439,.013,PAPER)
        f.b('Masthead',0,.156,.016,.329,.063,.003,'erPetrol')
        for j in range(8):f.b('Print',-.107,.087-j*.023,.016,.098,.009,.003,INK)
        f.b('Picture',.071,.009,.016,.182,.162,.003,MOSS)
        for j in range(4):f.b('Print',0,-.124-j*.021,.016,.31,.006,.003,INK)
    with g.prototype('ASCR | dining chair'):
        for i in(-1,1):
            for a in(-1,1):f.rod('Leg',(.229*i,.22*a,.015),(.185*i,.18*a,.432),.019,WO,7,.025)
            f.rod('Back rail',(.17*i,.174,.419),(.196*i,.248,.828),.015,WO)
        cushion(f,0,0,.457,.447,.416,.071,.032,MOSS)
        f.b('Back panel',0,.217,.729,.416,.049,.165,WO)
        f.b('Back',0,.192,.729,.354,.023,.137,MOSS)
    with g.prototype('ASCR | coffee'):
        f.col('Cup',0,0,.052,.033,.099,W,11,.046)
        f.col('Coffee',0,0,.101,.039,.006,WO,10)
        f.rod('Handle',(.033,0,.051),(.065,0,.051),.018,W,8)
        f.col('Saucer',0,0,.008,.081,.011,W,14)
def painting(q,i,w,h):
    # Original landscape studies made from separately extruded colour fields.
    frame(q,0,0,0,w+.147,.093,h+.147,.102,WO)
    frame(q,0,-.049,0,w+.063,.032,h+.063,.032,BR)
    q.b('Ground',0,-.047,0,w,.023,h,'erGrain'if i%2 else 'erFrost')
    x=.293*w*(-1)**i
    q.rod('Moon',(x,-.057,h*.236),(x,-.062,h*.236),.139*h,'erMustard',22)
    r=Random(1924+i)
    c=['erMineral','erSodalite',GREEN,'erSienna',S,'erOrt',MOSS,BLUE]
    for j in range(4):
        y=-.069-j*.004
        a=[(-w*.5,-.496*h),(.5*w,-.496*h)]
        a += [(w*(.5-k/23),h*(.103-.151*j+.087*sin(k*.369+i-j*3)+.077*cos(k*.247+i*3)+r.uniform(-.048,.048)))for k in range(24)]
        q.shape('Colour field',a,y,y+.004,c[(i+j)%len(c)])
    q.b('Plaque',0,-.042,-h*.5-.141,.316,.036,.113,BR)
def lounge():
    f=D
    for j in (0,1):
        y=3.663+8.476*j
        q=f.at(6.116,y)
        q.ins('ASCR | Jeffery octagonal table',0,0)
        for k in range(6):
            a=q.at(a=k*tau/6+.099*j)
            a.ins('ASCR | soft chair',0,1.14,.0,.128*sin(4*k+3*j))
        q.ins('ASCR | newspaper',.172,.021,.759,.418)
        for k in (-1,1):q.ins('ASCR | coffee',.412*k,-.157,.757)
    # The backgammon board and the long table are separate objects.
    q=f.at(1.006,3.052,T)
    q.b('Rectangular table',0,0,.766,3.821,1.081,.079,WO)
    for j in(-1,1):
        q.b('Inlay',0,j*.477,.808,3.744,.011,.009,BR)
        for i in(-1,1):q.b('Leg',i*1.602,j*.361,.374,.101,.109,.744,WO)
    for i in range(5):q.ins('ASCR | newspaper',.643*(i-2),-.128,.811,.11*sin(i))
    q.b('Publication rail',0,.194,.941,3.399,.059,.111,WO)
    for j in range(12):q.b('Publication',(j-5.5)*.272,.294,.954,.248,.061,.313,('erMineral',PAPER,'erGrain',RED,BLUE)[(j*2)%5])
    q.b('Lower shelf',0,0,.25,3.443,.927,.069,WO)
    q.b('Game board',0,-.124,.301,.637,.407,.044,GREEN)
    for j in range(12):
        x=(j-5.5)*.052
        q.b('Token',x,.027,.327,.028,.059,.012,W if j%2 else WO)
    q=f.at(.186,3.089,T)
    painting(q.at(z=2.412),5,2.794,1.891)
    for j,x in enumerate((2.389,6.139,9.838)):painting(f.at(x,15.976,z=2.528),j,2.507,2.139)
    painting(f.at(.199,12.498,T,2.584),2,3.408,2.409)
    painting(f.at(12.142,2.887,-T,2.456),4,3.06,2.027)
    painting(f.at(12.129,12.711,-T,2.574),1,3.277,2.274)
    for j in range(3):
        # Pair of deep three-seat settees at right angles to the windows.
        q=f.at((1.109,10.936,6.347)[j],(12.356,12.658,15.301)[j],(T,-T,0)[j])
        cushion(q,0,0,.29,2.497,.856,.361,.12,RED)
        cushion(q,0,.337,.629,2.539,.223,.653,.101,RED,True)
        for i in(-1,0,1):
            cushion(q,i*.731,-.104,.437,.709,.631,.156,.057,RED)
            cushion(q,i*.731,.172,.668,.706,.146,.492,.052,RED,True)
        for i in(-1,1):cushion(q,i*1.167,-.053,.552,.171,.791,.337,.071,RED)
        q.b('Table top',0,-1.108,.432,1.526,.556,.079,WO)
        for i in(-1,1):q.b('Leg',i*.683,-1.108,.209,.076,.469,.414,WO)
        q.ins('ASCR | coffee',.527,-1.064,.473)
        q.ins('ASCR | newspaper',-.247,-1.074,.475,-.169)
    q=f.at(3.554,.451,pi)
    q.b('Panel',0,-.016,2.173,3.532,.124,1.849,GREEN)
    q.txt('ASCR',0,-.08,2.581,.562)
    q.txt('Housman Room',0,-.081,2.091,.227)
    q.txt('UNIVERSITY COLLEGE LONDON',0,-.081,1.751,.1,'erGrain')
    for x,y in((6.229,3.841),(6.124,11.761),(3.198,8.111),(9.699,7.51)):
        f.light('ASCR | lounge',x,y,4.211,151.,4.222,4.017)
        f.col('Stem',x,y,4.566,.017,.533,BR,8)
        f.col('Saucer',x,y,4.332,.333,.089,WO,17,.381)
        f.col('Opal glass',x,y,4.276,.281,.107,GLOW,21,.33)
def dining():
    f=A
    # Solid counter with a recessed toe, brass rail and alternating veneers.
    q=f.at(18.343,3.446,pi)
    q.b('Plinth',0,0,.129,4.814,.576,.221,INK)
    q.b('Counter',0,0,.593,4.834,.691,.917,WO)
    q.b('Countertop',0,0,1.071,4.947,.863,.081,ASH)
    for i in range(7):
        x=(i-3)*.654
        q.b('Inlay',x,-.35,.602,.589,.018,.711,'erOrt')
        frame(q,x,-.361,.602,.576,.016,.669,.034,WO)
        q.rod('Foot', (x,-.34,.223),(x,-.579,.223),.013,BR)
    q.rod('Rail',(-2.297,-.572,.222),(2.297,-.572,.222),.024,BR)
    q.b('Back',0,3.247,1.517,4.929,.214,3.078,WO)
    q.b('Shelving',0,3.118,1.95,4.517,.197,1.927,GREEN)
    q.txt('HOUSMAN',0,3.011,2.576,.249,PAPER)
    for j,t in enumerate((1.002,1.687,2.364,2.855)):
        q.b('Shelf',0,2.967,t,4.622,.529,.062,ASH)
        if j!=1:continue
        for i in range(22):
            a=q.at((i-10.5)*.198,2.875)
            a.col('Bottle',0,0,t+.182,.066,.313,(GREEN,BLUE,'erTerra')[i%3],8)
            a.col('Neck',0,0,t+.355,.027,.131,GREEN,8)
            a.col('Bottle label',0,0,t+.159,.067,.141,PAPER if i%2 else ASH,8)
    q.b('Machine',1.656,2.696,1.393,.663,.584,.765,IRON)
    q.b('Grille',1.656,2.337,1.512,.566,.219,.349,INK)
    q.b('Keys',1.656,2.216,1.575,.421,.021,.096,GLOW)
    for i in range(3):
        t=q.at(-.351+.278*i,-.106,0,1.119)
        t.col('Pump',0,0,.156,.047,.347,BR,10)
        t.rod('Handle',(0,0,.31),(0,.045,.439),.026,WO,7,.051)
        t.rod('Medallion',(0,.038,.238),(0,-.081,.238),.079,BR,11)
    for i in range(2):
        q.b('Tray',-1.653-i*.474,-.031,1.13,.359,.588,.033,W)
        for j in range(5):q.col('Bowl',-1.657-i*.474,.016,1.18+.041*j,.116,.087,PAPER,12,.146)
    for i in range(4):
        x=1.213+i*.184
        q.ins('ASCR | coffee',x,.032,1.121,pi)
    f.light('ASCR | counter',18.298,2.468,3.273,149.,3.739,1.679)
    for i,(x,y) in enumerate(((18.941,6.317),(19.113,9.432),(18.573,12.406),(14.562,11.792))):
        a=f.at(x,y,.074*i)
        a.col('Table',0,0,.762,.697,.073,ASH,22)
        a.col('Base',0,0,.036,.384,.066,WO,16)
        a.col('Pedestal',0,0,.394,.081,.784,WO,12,.137)
        for j in range(4):
            u=a.at(a=j*T+.712)
            u.ins('ASCR | dining chair',0,.943,.0,.041*(i-j))
            if j<2:u.ins('ASCR | coffee',.0,.426,.807)
        a.ins('ASCR | newspaper',0,0,.804,-.3)
        a.col('Wire',0,0,3.071,.011,1.19,BR,6)
        a.col('Shade',0,0,2.563,.233,.314,GREEN,16,.122)
        a.col('Glass',0,0,2.402,.213,.041,GLOW,16)
        a.light('ASCR | café',0,0,2.266,48.,1.233,1.426)
    for x,y in((15.389,5.109),(15.812,9.188),(19.574,10.664)):
        f.light('ASCR | dining',x,y,3.334,86.,3.769,3.003)
    for j in range(4):
        painting(f.at(20.909,5.026+2.353*j,-T,1.865),8+j,1.611,1.451)
    # Side section of wall carries an upright coffee unit.
    q=f.at(12.442,2.618,T)
    q.b('Machine',0,-.344,.914,.821,.659,1.817,S)
    q.b('Coffee',0,-.687,1.201,.749,.041,1.113,WO)
    q.b('Inset',0,-.719,.972,.413,.044,.426,INK)
    q.b('Screen',0,-.721,1.478,.466,.033,.204,'mpDisplay')
    q.txt('Coffee',0,-.744,1.481,.094,INK)
def views():
    for i,title,p,q,l in (
        (1766,'From North Junction',(-.948,7.463,1.581),(6.259,7.653,1.873),23.2),
        (1767,'The staff lounge',(1.389,8.287,1.582),(6.471,4.501,1.481),21.51),
        (1768,'Jeffery octagonal table',(4.876,5.136,1.835),(6.159,3.661,.569),28.343),
        (1769,'Periodicals and papers',(2.396,5.366,1.577),(.863,2.386,1.112),22.9),
        (1770,'Leather and picture rails',(7.869,8.236,1.464),(6.312,13.358,1.383),20.8),
        (1771,'At the steps',(9.647,7.272,1.683),(14.527,7.591,2.141),20.66),
        (1772,'Upper landing',(14.389,7.441,2.903),(6.411,7.722,1.743),21.63),
        (1773,'Facing the bar',(15.726,7.043,2.904),(18.241,2.914,2.729),21.0),
        (1774,'The bow window',(16.288,7.179,2.796),(17.997,13.283,2.739),22.55),
        (1775,'Facing the steps',(16.274,13.184,2.822),(14.751,6.761,2.582),18.85)):
        shot(D,i,'Housman Room | '+title,p,q,l)
    H.walk('Housman Room | from the North Junction to the bar',[(x,7.487,G)for x in (-1.632,-.473,.881,7.613,11.278)]+[(13.592,7.484,U),(14.689,7.482,U),(15.621,7.363,U),(16.056,6.991,U),(16.316,6.354,U),(16.827,5.226,U),(17.265,4.889,U)])
    H.walk('Housman Room | periodicals and Jeffery tables',[(x,y,G)for x,y in ((.971,7.454),(1.977,7.144),(2.192,6.694),(2.139,5.668),(2.267,5.385),(2.637,5.304),(3.646,5.404),(4.331,5.491),(4.986,5.722),(5.776,6.012),(7.209,6.023),(8.356,5.815),(8.736,5.344),(8.859,4.461),(8.861,3.183))])
    H.walk('Housman Room | dining alcove',[(x,y,U)for x,y in ((14.587,3.774),(14.668,5.741),(15.109,6.473),(16.011,7.126),(16.465,8.301),(16.549,10.711),(16.533,12.492),(16.66,13.216),(16.998,13.599),(17.351,13.854))])
def build():
    group(HALL);skin();tables();lounge();dining();views()
