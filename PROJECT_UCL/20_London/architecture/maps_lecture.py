"""A1/3 and A13 on level A. Similar room numbers, different purposes.
Hinged oak panels and lecture theatre furniture follow the photographic survey.
"""
from maps_physics import *
def lecture():
    g.group(AREA[4]+' / 02 Physics A1 and A3')
    a=floor(4)
    a.slab('End wall',16.992,17.214,.368,7.636,0,3.412,'mpWhite')
    f=a.at(26.723,3.992,T)
    f.dado(-3.41,3.436,.087,'nIron',.09)
    f.b('Board',0,.117,1.687,4.859,.062,1.741,'mpWhite')
    frame(f,0,.15,1.677,4.982,.132,1.819,.056,METAL,.004)
    f.b('Tray',0,.256,.786,4.908,.159,.042,METAL,.004)
    for i,col in enumerate((INK,'mpBell',NAVY,'mpDuck')):f.b('Marker',-.811+i*.137,.239,.832,.108,.021,.029,col)
    f.b('Raised screen',-.476,.256,2.783,4.136,.142,.122,'mpRail')
    f.b('Case',-2.588,.294,2.673,.059,.023,.319,'mpGrey')
    # The signs and data on the board are geometry, including projection rails.
    q=f.at(0,.176,pi)
    q.txt('Light and matter',-1.116,-.014,2.273,.223,'mpOxford')
    q.txt('E  =  hf',-1.373,-.017,1.906,.209,'mpOxford')
    q.txt('p  =  h / λ',-1.317,-.019,1.581,.176,'mpBell')
    q.txt('λ  =  c / f',-1.296,-.015,1.243,.184,'mpOxford')
    for i in range(3):
        q.path('Wave packet',[(.016+2.093*k/82,-.019,1.699+(1-i)*.44+.164*sin(.39*k+i*.17)*exp(-.0031*(k-41)**2))for k in range(83)],.006,('mpBell','mpHague','mpSlate')[i],5)
    for s in(-1,1):
        x=s*2.667
        f.b('Equipment speaker',x,.116,2.361,.246,.257,.367,INK,.014)
        f.b('Grille',x,.248,2.361,.206,.049,.334,'mpFelt')
    f.b('Lectern',-2.292,1.446,.538,1.67,.756,.899,INK,.026)
    for j in range(9):f.b('Grille',-2.71,1.052,.341+j*.048,.431,.047,.023,'mpFelt')
    f.b('Worktop',-2.291,1.436,1.017,1.776,.812,.076,'mpWhite',.012)
    f.b('Foot',-2.291,1.417,.074,1.698,.686,.112,METAL)
    f.ins('Tutorial • desktop PC',-2.121,1.521,1.062)
    f.path('Gooseneck',[(-2.971,1.436,1.045),(-2.966,1.406,1.427),(-2.912,1.216,1.474)],.009,INK,6)
    f.rod('Mic',(-2.91,1.209,1.47),(-2.885,1.136,1.472),.024,INK)
    taskchair(f,-2.262,.652,pi)
    f.b('Cable conduit',-3.217,.831,.118,.397,1.617,.204,WHITE)
    f.b('Carpet',0,1.736,.029,6.916,3.278,.068,'mpFelt')
    f.b('Threshold',2.619,2.899,.028,1.209,1.837,.081,'mpFelt')
    # Six long banks, inset blue pads and small self-coloured aisle plates.
    with g.prototype('A1 | blue bench pad'):
        cushion(O,0,.0,.366,.446,.398,.084,.037,'mpOxford')
        cushion(O,0,.179,.489,.448,.107,.448,.046,'mpDusk',True)
        O.b('Oak seat frame',0,.009,.344,.477,.391,.061,'mpHazel',.006)
        O.b('Seat support',0,-.008,.185,.061,.321,.354,'mpHazel')
        O.b('Back plate',0,.247,.684,.47,.031,.486,'mpHazel',.004)
        for s in(-1,1):
            O.b('Bracket',s*.194,.168,.511,.038,.083,.386,'mpSmoke')
            O.rod('Screw',(s*.164,.249,.834),(s*.164,.272,.834),.009,METAL,7)
    for j in range(6):
        z=.067+.155*j;y=3.261+.902*j
        f.b('Rostrum',0,y+.451,z*.5,6.51,.904,z,'mpFelt')
        f.b('Nosing',0,y+.031,z-.012,6.47,.065,.031,'mpLine')
        for s in(-1,1):
            f.b('Side trim',s*2.411,y+.511,z+.473,.092,.217,1.026,'mpHazel',.005)
            f.b('Seat number',s*2.465,y+.511,z+.816,.02,.131,.131,'mpIvory')
            f.at(s*2.484,y+.509,s*T).txt(str(j+1),0,-.01,z+.816,.091,INK)
        f.b('Desk return',0,y+.127,z+.391,4.869,.074,.761,'mpHazel',.005)
        f.b('Oak face',0,y+.163,z+.391,4.788,.054,.691,'mpHoney')
        f.b('Oak writing slope',0,y+.284,z+.782,4.891,.369,.053,'mpHazel',.007)
        f.b('Pen rest',0,y+.103,z+.817,4.917,.031,.048,'mpHoney')
        f.b('Pencil stop',0,y+.464,z+.813,4.909,.012,.014,'mpHoney')
        for k in range(9):
            if j==0 and k==8:continue
            x=(k-4)*.524
            f.ins('A1 | blue bench pad',x,y+.662,z)
            if not(k+j)%8:
                f.b('Paper',x,y+.291,z+.813,.317,.213,.006,'mpParchment',r=-.119)
                f.b('Pen',x-.044,y+.212,z+.824,.106,.016,.012,INK,r=.457)
    f.b('Rear step',0,8.994,.421,6.612,.965,.841,'mpFelt')
    f.b('Back panelling',0,8.712,1.223,4.907,.107,.817,'mpHazel')
    f.b('Back rail',0,8.704,1.684,4.964,.139,.067,'mpHoney')
    clock(f.at(.985,9.458),2.341,.208)
    for s in(-1,1):
        q=f.at(3.272*s,5.813,-s*T)
        if s<0:q.b('Wall dado',0,0,.713,6.288,.044,.117,'mpIvory')
    # Doorway to rear aisle is on the wall at positive local X.
    q=f.at(3.482,7.016,-T)
    q.rod('Conduit',(-2.769,-.021,1.456),(2.153,-.021,1.456),.022,'mpRail')
    q.rod('Conduit',(-.543,-.024,1.442),(-.543,-.024,3.271),.023,'mpRail')
    switch(q,-.991,1.374)
    f.b('Projector',.0,4.939,2.853,.411,.497,.146,WHITE,.011)
    f.rod('Bar',(0,4.945,2.907),(0,4.945,3.347),.061,METAL)
    f.rod('Lens',(.087,4.672,2.867),(.087,4.717,2.867),.051,INK,12)
    f.col('Detector',-1.166,3.419,3.312,.122,.103,WHITE,16)
    f.light('A1 | board light',0,1.602,2.847,55,3.177,.799,(0,.151,1.802),(.931,.967,1.))
    cam(f,1428,'Physics A1/3 | double doors',(2.776,2.168,1.728),(-1.477,5.884,1.596),21.344,-.014,-.396)
    cam(f,1429,'Physics A1/3 | from the back',(-1.741,8.253,2.406),(-.147,.102,1.469),18.309,-.028,-.518)
    cam(f,1430,'Physics A1/3 | lecture from the aisle',(2.978,6.763,2.287),(-.562,1.231,1.523),18.047,.0,-.482)
    cam(f,1431,'Physics A1/3 | lecturer at the board',(.052,.672,1.61),(.112,6.473,1.538),17.135,.049,-.432)
    cam(f,1432,'Physics A1/3 | frequencies',(.058,2.763,1.619),(.0,.124,1.661),18.473,.011,-.493)
    f.walk('Physics A1/3 | oak benches',[(2.441,2.9,.066),(2.803,3.153,.064),(2.812,3.848,.069),(2.816,4.463,.257),(2.827,7.761,.843),(2.816,8.473,.844),(2.718,8.913,.841),(2.207,9.041,.841),(.027,9.037,.841)])
    f.walk('Physics A1/3 | from door to lecturer',[(2.441,2.9,.066),(2.298,2.442,.065),(1.624,2.091,.066),(.681,1.958,.068),(.294,1.297,.064),(.151,.921,.066)])
def common():
    f=floor(4)
    g.group(AREA[4]+' / 03 Common table and reading alcove')
    f.slab('Common room partition',14.862,15.033,.362,7.685,0,3.41,WHITE)
    f.b('Closed office',15.996,3.942,1.621,1.961,7.132,3.327,'mpIvory')
    wall=f.at(14.821,3.839,-T)
    wall.b('Blue wall',0,0,1.543,6.224,.081,3.104,'mpHague')
    wall.txt('Physics & Astronomy',0,-.092,2.431,.313)
    wall.txt('U C L     /     C O M M O N   R O O M',0,-.087,2.036,.121,'mpIce')
    for i in range(41):
        r=.411+.303*sin(i*.441)
        wall.rod('Standing wave',((i-20)*.114,-.09,1.424-.236*r),((i-20)*.114,-.09,1.441+.352*r),.018,'mpGold')
    a=f.at(11.936,6.924,0)
    a.b('Base units',.0,.0,.447,3.564,.703,.891,'mpSlate')
    a.b('Worktop',.0,-.007,.927,3.637,.766,.074,'mpIvory',.013)
    for k in range(6):
        x=(k-2.5)*.585
        a.b('Doors',x,-.364,.489,.574,.027,.769,'mpHazel' if k%2 else 'mpHoney')
        a.b('Pull',x,-.384,.758,.146,.051,.032,METAL)
        a.b('Wall units',x,.335,2.037,.574,.469,.813,'mpWhite')
    for i in range(3):
        x=.443+i*.301
        a.col('Coffee pot',x,-.111,1.143,.091,.376,METAL,16,.099)
        a.col('Lid',x,-.111,1.349,.097,.043,INK,16)
        a.rod('Handle',(x+.115,-.106,1.299),(x+.115,-.111,1.09),.018,INK)
    a.b('Counter appliance',-.438,-.071,1.184,.352,.446,.443,INK,.013)
    a.b('Dial',-.439,-.294,1.342,.292,.029,.071,'mpSlate')
    a.b('Kick',-.438,-.311,1.052,.315,.142,.057,METAL)
    a.col('Cup',-.438,-.337,1.122,.051,.095,'mpWhite',11,.054)
    a.b('Sink',-1.217,-.034,.965,.634,.408,.011,METAL)
    a.path('Tap',[(-1.22,.23,.939),(-1.221,.23,1.241),(-1.224,.186,1.302),(-1.224,-.053,1.298),(-1.22,-.057,1.213)],.021,METAL)
    for i,x in enumerate((8.482,8.427,9.697,10.786)):
        taskchair(f,x,1.673+i*.686,pi*.55,'tAqua')
    q=f.at(12.723,3.024)
    q.b('Table',0,0,.751,1.356,2.773,.058,'mpHoney',.011)
    for i in(-1,1):
        for j in(-1,1):q.b('Support',.54*i,1.196*j,.376,.117,.108,.733,INK)
        for k in range(3):
            q.ins('Physics • chair '+str((k+i)%3),i*1.032,(k-1)*.89,0,-i*T)
            q.col('Coffee',i*.413,(k-1)*.881,.844,.045,.123,'mpIvory',9,.05)
    q.ins('Tutorial • stack of books',0,.823,.781,-.034)
    for j in range(2):
        q.b('Journal',0,.427-j*.447,.792,.283,.314,.026,'mpDusk'if j else'mpIvory',r=.231-j*.219)
    notice(f.at(7.498,3.611,T),'RESEARCH STUDENTS',2.816,7,'mpOxford')
    cam(f,1433,'Physics A13 | common room',(9.722,6.559,1.662),(13.644,2.415,1.466),17.642,.019,-.142)
    cam(f,1434,'Physics A13 | common table',(10.946,1.292,1.622),(12.821,6.679,1.154),22.488,.016,-.176)
    f.walk('Physics | A13 common room',[(7.467,9.083,0),(8.863,8.907,0),(9.324,8.565,0),(9.367,7.739,0),(9.35,6.454,0),(9.596,5.737,0),(10.381,5.274,0),(11.779,5.177,0)])
def build():
    lecture();common()
