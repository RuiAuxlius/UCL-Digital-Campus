"""UCL East Marshgate. Ground floor promenade, public rooms and first floor galleries."""
from mg import *
from mg_atrium import stairpts
ZONE='43 Marshgate / '
F0=floor(0);F1=floor(1)
def walls():
    g.group(ZONE+'01 Sidings Street / Entrance and reception')
    f=F0
    # The reception is immediately right of the two pairs of glass doors.
    p=f.at(69.645,45.413)
    p.b('Dais',0,.681,.017,13.611,3.924,.034,'uWalnut')
    p.b('Rear',.0,3.241,2.223,14.461,.226,4.447,M)
    screenwall(p.at(1.389,3.076),10.761,4.377,.024,'uMilk',1.272,False)
    p.b('Portal',-5.199,3.057,1.384,2.126,.441,2.757,'uSmoke')
    p.b('Door',-5.167,2.811,1.313,1.888,.112,2.603,'uBurnt')
    for j in range(6):p.b('Panel joint',-3.367+1.142*j,3.018,2.213,.019,.035,4.407,'uSawn')
    p.txt('UCL',3.996,2.984,2.723,.984,B,.017)
    p.txt('Welcome to UCL East',-.789,2.98,2.323,.318,B,.009)
    p.txt('Marshgate',-.843,2.98,1.936,.143,B,.008)
    p.b('Reception counter',-.78,-.112,.519,9.308,1.196,1.015,M,.014)
    p.b('Toe',-.78,-.704,.111,9.163,.154,.201,'uBurnt')
    p.b('Granite',-.78,-.104,1.055,9.351,1.237,.081,'uSteelBlue',.007)
    p.b('Accessible return',4.718,-.128,.409,1.681,1.147,.766,M,.009)
    p.b('Stone',4.769,-.133,.805,1.788,1.183,.064,'uSteelBlue',.007)
    p.txt('Hello',2.211,-.733,.632,.417,B,.006)
    for x in(-3.683,-1.022,1.832):
        p.ins('Tutorial • desktop PC',x,.246,1.097,pi,s=.887)
        p.ins('Tutorial • chair tInk',x,1.265,.031)
        q=p.at(x+.772,-.418,z=1.098)
        q.b('Leaflet',0,0,.146,.208,.038,.293,P,.003)
        q.b('Header',0,-.023,.252,.214,.018,.069,I)
        for j in range(5):q.b('Body',-.021,-.023,.184-j*.021,.143,.012,.01,'uSawn')
    boarding(p.at(.0,.676),14.622,5.214,4.103)
    for j in range(-1,2):
        pendant(p.at(0,.837+1.429*j),12.736,3.966,.113)
        p.light('Marshgate | welcome',4.393*j,-.446,3.659,122.,3.886,3.919)
    f.slab('Corner pier',61.983,63.235,45.163,46.316,.0,9.469,C)
    f.slab('Return',62.224,77.401,45.151,45.445,4.168,9.483,C)
    F0.light('Marshgate | stair wash',46.479,31.663,5.583,144.,3.982,2.212,(43.322,32.122,2.433))
    F0.light('Marshgate | stair top',40.417,32.023,8.744,138.,4.107,2.441,(40.063,32.32,4.765))
    # Ground-floor east-west passage and exposed beam/lining above it.
    for j in range(3):
        y=37.433+3.644*j
        f.b('Beam',69.491,y,8.48,14.799,.597,1.773,C)
        f.b('Trim',69.491,y,7.582,14.799,.614,.061,'uJoint')
    for j in range(4):
        p=f.at(64.317+3.212*j,40.882)
        p.b('Service tray',0,0,8.118,.164,7.391,.088,B)
        for i in range(-2,3):p.col('Spot',0,1.423*i,8.03,.081,.051,'uLED',10)
        if j%2:p.light('Marshgate | east foyer',0,0,7.267,296.,4.846,6.191,c=(.917,.946,1.))
    f.b('Reveal',69.573,48.776,2.319,14.741,.226,4.631,'uCast')
    f.slab('Service core',62.613,76.811,48.812,63.876,.006,8.906,'uCast')
    # Concrete lift fronts and directly applied dark lettering.
    for i in range(2):
        p=floor(i).at(62.526,56.878,-T)
        p.b('Wall',0,.183,2.227,16.371,.239,4.442,M)
        p.b('Deep reveal',.0,-.043,1.408,5.142,.151,2.819,'uSteel')
        for s in(-1,1):
            elevator(p.at(s*1.131,-.204),'',i or 'G')
        p.txt('C',4.776,-.038,2.164,.785,I)
        p.txt('Lifts',4.713,-.038,1.468,.241,I)
        notice(p.at(-5.771,-.056),'UCL East',2.324,5,'uBaltic')
    p=f.at(57.751,56.034)
    boarding(p,8.527,14.432,4.236)
    for k in range(-2,3):
        p.b('Strip',0,2.788*k,4.166,7.642,.11,.059,'uOpal')
        if k%2==0:p.light('Marshgate | Community Classroom',0,2.788*k,3.979,141.,4.607,4.42)
    f.slab('Rear screen',54.876,62.034,66.161,66.348,0,4.413,'uBirch')
    wall=f.at(51.866,60.511,T)
    screenwall(wall,10.161,4.508,.0,'uMaple',1.196,False)
    wall.txt('Culture Lab',1.033,-.084,2.433,.41,I)
    wall.txt('Community Classroom',.626,-.083,1.989,.146,I)
    q=f.at(56.126,66.104)
    q.txt('Community Classroom',1.464,-.061,2.611,.349,I)
    q.txt('Ground   /   UCL East',1.184,-.061,2.162,.145,I)
    # Lift lobby on the southern service core and Institute of Making.
    for i in (0,1):
        p=floor(i)
        p.slab('South-east core',62.318,76.598,3.318,23.394,.0,4.558,C)
        r=p.at(62.271,14.631,-T)
        for s in(-1,1):elevator(r.at(s*1.206,-.151),'',i or 'G')
        r.txt('D',4.76,-.088,2.192,.934,B)
        q=p.at(55.896,13.516,T)
        shopfront(q,20.718,4.393,(),B,1.489)
        q.b('Base',0,.0,.467,20.778,.442,.938,C)
        p.b('Soffit',59.156,13.964,4.274,6.524,20.476,.181,C)
        for j in range(4):
            u=p.at(59.138,6.224+j*5.037)
            pendant(u,3.929,4.037,.186)
            u.light('Marshgate | south arcade',0,0,3.799,98.,4.131,4.431)
    q=f.at(43.111,23.606,pi)
    shopfront(q,25.43,4.339,(),B,1.597)
    q.b('Lettering',0,-.05,3.281,25.621,.322,1.109,'uMalt')
    q.txt('Institute of Making',-4.967,-.234,3.23,.529,P)
    q.b('Plinth',0,0,.448,25.466,.351,.911,C)
    for i in range(4):
        x=33.463+i*6.073
        p=f.at(x,18.377)
        utilities(p,6.028,9.262,4.311)
        p.light('Marshgate | making',0,0,3.428,115.,4.121,4.303,c=(.824,.909,1.))
        for k in range(3):
            p.b('Workbench',0,2.481*(k-1),.928,4.775,1.169,.086,'uWarm')
            for side in(-1,1):p.b('Carcass',1.654*side,2.481*(k-1),.482,1.087,1.081,.913,'uPowder')
            for j in range(4):p.b('Tray',1.039*(j-1.5),2.481*(k-1),1.054,.561,.411,.164,('uVivid','uSaffron','uSteelBlue')[k],.012)
    f.b('Services',43.427,12.892,2.16,25.121,.218,4.337,C)
    f.slab('Service',15.592,31.177,2.688,23.57,0,4.483,C)
    # Angled west entrance follows ground-level plan rather than the stepped
    # central gallery grid above. The double doors open into the public arcade.
    p=f.at(15.104,33.56,DEG-T)
    for s in(-1,1):
        r=p.at(8.527,s*3.758,0 if s>0 else pi)
        screenwall(r,17.217,4.434,.0,M,1.257,False)
        r.b('Skirt',0,-.036,.069,17.136,.086,.134,B)
        r.txt('Marshgate',1.751,-.058,2.361,.428,B)
        notice(r.at(-3.346,-.069),'Community events',2.818,7+s,'uCoal')
    boarding(p.at(10.117,0),13.472,7.45,4.102)
    for j in range(4):
        q=p.at(4.693+3.642*j,0,T)
        pendant(q,6.317,4.082,.233)
        q.light('Marshgate | west foyer',0,0,3.671,122.,5.256,3.608)
    f.poly('Workshop',[(west(38.73)+.3,38.73),(29.517,33.123),(33.564,43.711),(19.083,49.331)],0,4.267,C)
    # Public directions, on broad dark bronze fascia.
    p=f.at(62.526,40.974,T)
    for s in(-1,1):
        p.b('Column',s*3.682,0,2.494,.516,.522,5.047,C)
        p.b('Casing',s*3.682,-.125,1.39,.573,.341,2.819,'uMalt')
    p.b('Lintel',0,0,4.437,7.583,.517,.617,C)
    p.b('Letter rail',0,-.059,4.018,7.631,.498,.511,'uBurnt')
    p.txt('UCL East                            Marshgate',0,-.327,4.033,.287,P)
    q=f.at(61.567,44.313,-T)
    q.b('Post',0,.048,2.214,1.492,.118,4.426,M)
    plate(q,'Reception',1.481,.149,I,P,.365,1.487)
def classroom():
    g.group(ZONE+'02 Community Classroom')
    # Sited in the north-east corner, as shown on the architect's plan.
    p=F0.at(69.62,69.411)
    q=p.at(-7.191,-1.038,-T)
    shopfront(q,8.786,4.357,[(2.936,1.933,2.394)],B,1.461)
    door(q.at(2.936),1.933,2.394)
    plate(q.at(-1.756,-.143),'Community Classroom',2.237,.145)
    p.b('South',0,-5.334,2.186,14.484,.167,4.387,M)
    p.b('Lining',6.831,0,2.197,.147,8.517,4.396,C)
    q=p.at(6.642,0,-T)
    q.b('Projection',0,0,1.832,3.911,.164,2.116,B,.014)
    q.b('Display',0,-.092,1.833,3.812,.035,2.031,'uBaltic')
    q.txt('UCL East',0,-.119,2.231,.338,P)
    q.txt('Community Classroom',0,-.119,1.891,.171,P)
    for i in range(21):
        q.b('Pattern',.172*(i-10),-.131,1.287,.127,.022,.337+.207*sin(.767*i),'uSaffron'if i%4 else 'uVivid')
    podium(q.at(2.938,-1.011,pi),0,0,m='uPaper')
    for row in range(4):
        for side in(-1,1):
            q=p.at(-3.626+row*2.119,side*2.196,T)
            desk(q,2.807,.809)
            for j in range(3):q.ins('Tutorial • chair '+('tSage','tAqua','tInk')[(row+j)%3],(j-1)*.891,.79)
            if side<0 and row%2:q.ins('East | book',.692,.093,.761)
    for i in range(3):
        q=p.at(-4.732+i*4.724,0,T)
        utilities(q,8.43,4.731,4.342)
        q.light('Marshgate | community teaching',0,0,3.218,206.,6.483,3.876)
    notice(p.at(-.173,-5.191,pi),'Community projects',2.669,8,'uViolet')
def coffeebar(f,w=7.217):
    f.b('Counter',0,0,.551,w,.876,1.094,'uBronze')
    f.b('Top',0,0,1.129,w+.093,.963,.071,'uOyster',.008)
    n=round(w/.121)
    for i in range(n):f.b('Slat',(i-(n-1)*.5)*(w-.094)/n,-.483,.574,.065,.082,.911,'uMaple')
    f.b('Kitchen',0,2.224,1.91,w+.32,.248,3.816,'uBurnt')
    f.b('Shelf',0,1.926,1.102,w,.669,.177,M)
    f.b('Unit',0,1.911,.551,w,.651,1.102,'uSteel')
    for i in range(6):
        p=f.at((i-2.5)*(w-.246)/6,1.612)
        p.b('Shaker',0,0,.559,(w-.631)/6,.083,.911,'uChrome')
        p.b('Handle',0,-.066,.956,.446,.064,.061,B)
    for j,title in enumerate(('Coffee','Tea','Seasonal','Food')):
        p=f.at((j-1.5)*(w-.716)/4,2.017,z=2.521)
        p.b('Menu',0,0,0,1.367,.087,1.027,P,.009)
        p.txt(title,0,-.071,.319,.146,B)
        for i in range(5):
            p.b('List',-.159+.06*(i%3),-.066,.13-.111*i,.668+.088*(i%4),.015,.016,'uCoal')
            p.b('Cost',.496,-.072,.13-.111*i,.118,.015,.016,'uCoal')
    p=f.at(-1.012,-.004,z=1.162)
    p.b('Espresso',0,0,.302,1.267,.541,.577,J,.023)
    p.b('Vent',0,-.301,.267,1.046,.079,.371,B)
    for j in range(-4,5):p.b('Rib',.111*j,-.354,.268,.043,.027,.363,J)
    for j in range(5):p.ins('East | cafe cup',.193*(j-2),.073,.592)
    for i in range(2):
        q=f.at(-2.224-.342*i,.0,z=1.159)
        q.col('Grinder',0,0,.273,.139,.529,'uSteel')
        q.col('Beans',0,0,.611,.113,.224,'uEbony',14,.171)
        q.col('Cap',0,0,.735,.171,.033,B)
    q=f.at(1.308,0,z=1.164)
    q.b('Case',0,.0,.423,2.044,.737,.834,GL,.008)
    for s in(-1,1):
        q.b('Frame',s*1.01,-.349,.418,.043,.047,.838,J)
        q.b('Frame',s*1.01,.349,.418,.043,.047,.838,J)
    for j in range(3):
        q.b('Shelf',0,0,j*.249+.11,1.993,.704,.041,J)
        for k in range(7):q.ball('Roll',.263*(k-3),.0,j*.249+.209,(.128,.179,.082),('uWarm','uToast','uOchre')[j],8,4)
    q.b('Lens',0,-.301,.802,1.956,.062,.056,'uLED')
    f.light('Coffee | counter',0,.316,3.081,141.,5.446,1.148)
def cafe_room():
    g.group(ZONE+'03 Marshgate Café')
    p=F0.at(72.901,30.991)
    # Double-height cafe at the river edge. Keep a view back to the atrium
    # across the entrance and through to the map in the first-floor gallery.
    p.b('Servery wall',-1.311,-7.251,2.21,16.483,.213,4.427,M)
    q=p.at(-1.614,-4.772,pi)
    coffeebar(q,8.28)
    q.b('Beam',0,-.662,3.356,8.413,.464,.583,'uMilk')
    q.txt('Marshgate Café',0,-.901,3.354,.352,B)
    for j in range(2):
        for i in range(5):
            x=-6.302+i*3.341;y=-1.273+j*4.236
            if (x<1 and x>-1.5 and j==0)or (i==0 and j==1):continue
            cafe(p.at(x,y),i+j*5)
    for j in range(3):
        q=p.at(-6.987+6.391*j,.67,T)
        utilities(q,10.372,6.291,8.961)
        q.light('Marshgate | café',0,0,6.673,418.,7.117,5.398)
        for i in range(3):
            r=q.at(2.806*(i-1),0)
            r.col('Cable',0,0,5.541,.011,5.964,B,6)
            r.col('Shade',0,0,2.861,.269,.247,'uBurnt',20,.105)
            r.col('Lens',0,0,2.737,.241,.046,'uOpal',20)
    shopfront(p.at(0,6.126,pi),19.692,8.706,[(3.983,2.691,2.963)],B,1.477)
    door(p.at(-3.983,6.126,pi),2.691,2.963,True,True,B)
    p.b('Head',0,6.126,8.82,19.621,.179,.548,'mgSun')
    # Window ledge and stools, facing the east approach to the river.
    q=p.at(9.412,0,T)
    q.b('Bar',0,0,1.012,9.244,.594,.081,'uMaple',.009)
    for k in range(-4,5):
        q.col('Stool',k*.953,.691,.742,.209,.074,'uOlive',14)
        q.col('Stand',k*.953,.691,.359,.039,.69,B,7)
        q.col('Base',k*.953,.691,.047,.207,.039,B,8)
        if k%2:q.ins('East | cafe cup',k*.916,.066,1.053)
def exhibit(f,w=1.261,h=1.676,k=0):
    # Original geometric study panels. Nothing is sampled off the gallery artworks.
    f.b('Frame',0,0,0,w,.082,h,B,.007)
    f.b('Mount',0,-.052,.0,w-.053,.039,h-.047,'uPaper')
    q=f.at(0,-.079)
    q.b('Colour field',0,0,0,w*.837,.016,h*.821,('uViolet','uDarkBlue','uKelp','uSangria')[k%4])
    for i in range(12):
        q.b('Print',.059*w*(i-5.5),-.017,.091*h*cos(i*.736+k),w*.046,.017,.317*h+.278*h*sin(i*.647),('uVivid','uWater','uSaffron','uGreen','uMalt')[(i+k)%5])
    for j in range(3):
        q.rod('Sun',(.04*w,-.031,.176*h),(.04*w,-.037-.005*j,.176*h),w*(.171-.044*j),('uPaper','uVivid','uSaffron')[j],24)
def first():
    g.group(ZONE+'04 First Floor Galleries')
    q=F1
    f=q.at(43.166,23.752,pi)
    screenwall(f,25.163,4.459,.0,'uDry',1.428,False)
    f.txt('First Floor Galleries',6.966,-.072,2.739,.361,I)
    for i in range(7):
        u=-9.688+i*3.273
        p=f.at(u,-.142,z=1.673)
        exhibit(p,2.416,1.591,i)
        p.b('Label',1.395,0,-.491,.213,.021,.18,'uPaper')
        p.light('Marshgate | exhibition',0,-1.389,2.292,25.,1.911,.497,(0,0,.0))
    f=q.at(62.681,39.554,-T)
    screenwall(f,9.423,4.528,.0,'uBirch',1.112,False)
    for k in(-1,0,1):exhibit(f.at(2.651*k,-.132,z=1.752),1.936,2.169,k+7)
    f=q.at(53.886,54.661)
    f.b('Beam',0,.0,4.092,16.,.314,.836,C)
    f.b('Concrete',0,.0,2.137,16.,.199,4.293,C)
    for j in range(4):
        exhibit(f.at(3.567*(j-1.5),-.181,z=1.814),2.963,1.966,j+12)
        q.light('Marshgate | mural',49.312+j*3.122,53.486,4.139,57.,2.433,1.311,(49.312+j*3.122,54.466,1.791))
def routes():
    g=K[0];g1=K[1]
    q=F
    east=[(78.524,41.202,.018),(77.834,41.241,.038),(76.489,41.251,.094),(74.178,41.269,.103),(72.781,41.189,g),(69.116,41.27,g),(66.297,41.112,g),(63.816,41.096,g),(61.184,41.137,g)]
    path(F,'Marshgate | into the atrium',east+[(58.811,40.55,g),(57.466,39.876,g),(56.953,39.346,g),(56.734,38.492,g)])
    path(F,'Marshgate | reception and the Community Classroom',east[:6]+[(68.016,41.717,g),(67.242,42.396,g),(66.414,42.871,g),(64.742,43.013,g),(62.194,42.927,g),(60.678,43.179,g),(59.486,44.333,g),(59.111,46.117,g),(59.122,62.913,g),(59.269,64.189,g),(59.779,64.935,g),(60.451,65.33,g),(61.359,65.384,g),(63.747,65.434,g),(64.211,65.744,g),(64.245,67.61,g),(64.378,68.472,g),(64.873,69.114,g),(65.478,69.438,g),(71.76,69.382,g)])
    path(F,'Marshgate | café',east[:5]+[(71.464,40.936,g),(69.808,40.327,g),(69.211,39.493,g),(68.982,38.481,g),(68.912,36.007,g),(68.692,34.42,g),(68.229,33.151,g),(67.463,32.632,g)])
    stairs=Room(STAIR_X,STAIR_Y,T,g)
    path(F,'Marshgate | to the First Floor Galleries',[(60.091,40.879,g),(59.544,37.324,g),(59.482,34.126,g),(58.727,32.907,g),(57.214,32.168,g),(49.426,32.05,g)]+stairpts(stairs,STAIR_L,K[1]-g,28,.982)+[(36.067,31.924,g1),(35.242,31.451,g1),(34.661,30.383,g1),(34.796,28.754,g1),(35.666,27.866,g1),(37.383,27.518,g1),(54.14,27.349,g1)])
    path(F,'Marshgate | lower escalators',[(58.521,40.377,g),(56.625,42.273,g),(56.158,44.294,g),(56.276,48.673,g),(55.689,50.439,g),(54.655,51.546,g),(53.172,51.998,g),(52.327,51.856,g)]+LOWER.walk()+[(43.741,30.682,K[2]),(42.568,29.578,K[2]),(40.364,29.143,K[2])])
    path(F,'Marshgate | from the rear entrance',[(59.218,.932,.021),(59.194,2.536,.041),(59.177,3.274,.091),(59.176,5.876,.104),(59.178,7.214,g),(59.113,23.226,g),(59.284,35.147,g),(58.536,37.661,g),(57.42,39.073,g)])
    path(F,'Marshgate | from the west entrance',[(11.468,34.959,.018),(13.929,34.033,.019),(15.491,33.428,.097),(17.877,32.466,.091),(19.781,31.665,g),(26.169,29.312,g),(30.536,27.342,g),(32.021,26.96,g),(34.218,26.867,g),(51.589,26.909,g),(55.899,27.226,g),(57.703,28.657,g),(58.607,32.048,g),(58.381,36.985,g)])
def views():
    for i,title,x,t,l,s in (
        (1,'Atrium and Gaia',(50.646,46.139,20.147),(54.844,38.163,18.647),17.127,-.033),
        (9,'Under the loggia',(94.248,38.811,1.772),(70.052,41.982,1.772),21.317,.167),
        (10,'The double doors',(80.369,41.867,1.731),(70.028,40.16,1.731),22.394,.058),
        (11,'Reception',(69.812,39.617,1.662),(68.899,45.76,1.662),18.847,.022),
        (12,'Public art in the concrete court',(60.907,43.609,1.652),(51.014,37.625,1.652),15.146,.153),
        (13,'Five bays of daylight',(56.105,39.681,1.949),(49.029,34.213,26.573),17.537,.0),
        (14,'Risers and columns',(57.218,45.366,1.724),(48.022,40.211,1.724),15.418,.126),
        (15,'Coffee by the river',(69.074,36.172,1.667),(72.39,26.419,1.667),19.988,.075),
        (16,'Community Classroom',(63.641,68.822,1.69),(75.486,69.128,1.69),22.746,.052),
        (17,'Institute of Making wall',(55.434,27.678,1.797),(46.203,23.817,1.797),18.747,.056),
        (18,'First Floor Galleries',(52.344,28.713,6.412),(38.572,25.583,6.412),22.294,.046),
        (19,'Under the lower flight',(51.237,31.959,1.732),(40.853,32.123,1.732),19.684,.161)):
        cam(F,i,'Marshgate • '+title,x,t,l,s)
def build():
    walls();classroom();cafe_room();first();routes();views()
