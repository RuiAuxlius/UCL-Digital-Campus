"""The illuminated display outside Teaching Lab 1.

Six named models use the silhouettes from the Department's own inventory.
Ten technical objects on the lower shelves suggest the scale of the rotating
collection. They are deliberately not assigned accession numbers.
"""
from maps_physics import *
BR='brass';EB='nEbon';Z='mpCeramic';CO='nCopper';LAC='nFossil'
def foot(q,x=.0,y=.0,r=.078):
    q.col('Cast foot',x,y,.008,r,.016,EB,22,r*.978)
    q.col('Ring',x,y,.024,r*.917,.016,BR,22,r*.873)
    q.col('Shoe',x,y,.037,r*.792,.016,EB,22,r*.676)
def electro(q):
    foot(q,-.039)
    q.rod('Insulating handle',(-.039,0,.04),(-.058,0,.241),.013,LAC,10,.016)
    q.rod('Ferrule',(-.058,0,.151),(-.063,0,.241),.016,BR,10,.019)
    q.ball('Rounded end',-.108,0,.241,.077,BR,20,10)
    q.rod('Conductor',(-.102,0,.241),(.169,0,.251),.077,BR,20,.013)
    q.ball('Point',.169,0,.251,.013,BR)
def paschen(q):
    q.col('Ebony foot',0,0,.018,.119,.031,EB,24)
    for z,r,h in ((.042,.117,.025),(.061,.088,.019),(.136,.074,.148),(.215,.081,.012),(.238,.041,.041),(.261,.036,.018),(.29,.015,.058)):
        q.col('Brass tube',0,0,z,r,h,BR,24)
    for i in range(7):
        x=.094*cos(i*tau/7);y=.094*sin(i*tau/7)
        q.col('Post',x,y,.068,.007,.037,CO,8)
        q.col('Brass terminal',x,y,.087,.011,.012,BR,9)
    q.tor('Bead',.0,0,.197,.075,.003,BR,24,5)
    q.b('Mirror',0,-.075,.104,.089,.031,.042,BR,.007)
    q.b('Slot',0,-.091,.104,.071,.006,.024,EB,.004)
    q.b('Glass',0,-.096,.104,.063,.004,.019,'glass')
def induction(q):
    foot(q)
    q.col('Upright',0,0,.067,.024,.085,LAC,9,.018)
    # A broad annular former, rounded copper windings along the outer edge.
    for j in range(32):
        a=j*tau/32;b=a+tau/32
        q.shape('Wooden ring',[(r*cos(t),.203+r*sin(t)) for r,t in ((.076,a),(.132,a),(.132,b),(.076,b))],-.038,.038,LAC)
        q.rod('Wire',(.127*cos(a),0,.203+.127*sin(a)),(.127*cos(b),0,.203+.127*sin(b)),.022,CO,7)
def mano(q):
    foot(q)
    q.col('Painted case',0,0,.125,.056,.168,'mpSlate',17)
    q.rod('Collar',(0,.049,.209),(0,-.049,.209),.084,EB,22)
    q.rod('Brass insert',(0,-.047,.209),(0,-.066,.209),.07,BR,22,.06)
    q.rod('Glass',(0,-.061,.209),(0,-.074,.209),.037,'glass',18)
    q.rod('Pointer',(0,-.077,.209),(.018,-.077,.231),.002,BR,6)
    for j in(-1,1):
        q.rod('Tube',(.023*j,.021,.197),(.089*j,.021,.146),.019,BR,9)
        q.rod('Tube',(.089*j,.021,.146),(.089*j,-.037,.146),.03,EB,9)
        q.rod('Screw',(.089*j,-.034,.146),(.089*j,-.044,.146),.021,BR,9)
    q.col('Top',0,0,.289,.018,.041,BR,9)
def ring(q):
    for j in range(3):
        p=q.at(.051,.031,j*tau/3+T)
        p.rod('Bracket',(0,0,.039),(.112,0,.016),.022,EB,8,.013)
        p.col('Foot',.113,0,.014,.023,.027,EB,9)
    q.col('Vertical post',.051,.031,.175,.009,.319,BR,9)
    q.col('Flange',.051,.031,.044,.028,.046,EB,11,.013)
    q.rod('Support',(.073,.031,.146),(-.074,.031,.144),.008,EB,6)
    q.rod('Suspension',(.057,.031,.315),(-.127,.031,.315),.007,BR,7)
    q.tor('Ring',-.124,.031,.144,.047,.006,BR,23,6)
    q.ball('Ball',-.124,.031,.165,.046,BR,13,8)
    q.rod('Hanger',(-.124,.031,.192),(-.124,.031,.319),.003,EB,5)
    for i in range(9):q.tor('Link',-.124,.031,.219+.011*i,.005,.0015,BR,7,4)
def switchboard(q):
    q.b('Base',0,0,.029,.283,.212,.058,OAK,.006)
    q.b('Mahogany',0,0,.061,.251,.196,.021,'mpHazel',.004)
    for j in(-1,1):
        for k in(-1,1):
            x=.099*j;y=.072*k
            q.col('Socket',x,y,.078,.016,.022,BR,11)
            q.col('Terminal',x,y,.097,.008,.026,EB,7)
            q.col('Cap',x,y,.118,.011,.021,BR,9)
    q.rod('Balance bar',(0,-.112,.113),(0,.105,.113),.009,BR,8)
    q.rod('Knob',(0,-.107,.113),(0,-.129,.113),.016,EB,8)
    q.b('Switch',0,0,.138,.219,.132,.024,EB,.004)
def sample(q,n):
    if n in(0,1):
        q.ins('Physics | resistance box',0,.0,0,.211 if n==1 else-.13,.626)
    elif n in(2,3,4):
        foot(q)
        q.col('Support',0,0,.111,.011,.162,BR)
        if n==4:
            q.rod('Telescope',(-.151,.0,.158),(.152,0,.243),.03,BR,13,.068)
            q.rod('Eyepiece',(-.183,.0,.15),(-.131,.0,.163),.022,EB,9)
        else:
            q.rod('Instrument',(0,.04,.214),(0,-.053,.214),.106,EB,23)
            q.rod('Bezel',(0,-.05,.214),(0,-.062,.214),.097,BR,23)
            q.rod('Meter face',(0,-.059,.214),(0,-.066,.214),.089,PAPER,23)
            for j in range(15):
                a=.397+.168*j
                q.rod('Scale',(.064*cos(a),-.069,.197+.064*sin(a)),(.079*cos(a),-.069,.197+.079*sin(a)),.002,EB,4)
            q.rod('Index',(0,-.071,.191),(-.024+.089*(n-2),-.071,.263),.0023,'mpBell',5)
    else:
        q.b('Stand',0,0,.016,.248,.172,.032,LAC,.004)
        if n in(5,6):
            for j in(-1,1):
                q.col('Condenser',.056*j,.0,.139,.051,.214,'mpBottle'if n==5 else CO,14)
                for z in(.068,.226):q.col('Cap',.056*j,.0,z,.054,.033,BR,15)
                q.col('Terminal',.056*j,.0,.267,.013,.057,EB,9)
        else:
            q.col('Brass stem',.0,0,.155,.009,.247,BR,9)
            for i in range(n-4):
                p=q.at(a=i*tau/(n-4)+.286)
                p.rod('Spoke',(0,0,.244),(.106,.0,.244),.004,BR,6)
                p.ball('Ball',.107,0,.244,.021,CO,9,5)
def build():
    g.group(AREA[1]+' / 04 Early laboratory equipment')
    f=floor(1);q=f.at(25.166,10.417)
    q.b('Plinth',0,-.257,.255,2.512,.498,.506,'mpOxford',.008)
    q.b('Lining',0,-.053,1.375,2.522,.083,1.862,'mpHague')
    q.b('Glass front',0,-.489,1.375,2.457,.006,1.779,'clearPane')
    for j in(-1,1):
        q.b('Side',1.244*j,-.264,1.375,.011,.421,1.811,'clearPane')
        for y in(-.486,-.062):q.b('Aluminium post',1.249*j,y,1.377,.037,.043,1.844,METAL)
    for i in range(5):
        z=.512+.434*i
        q.b('Shelf',.0,-.262,z,2.537,.486,.019,'clearPane' if 0<i<4 else 'mpCeramic')
        q.b('Rail',0,-.49,z,2.537,.043,.044,METAL)
        if i>0:
            q.b('LED',0,-.444,z-.024,2.395,.024,.015,'mpGlow')
            q.light('Physics | exhibition strip',0,-.389,z-.044,2.36,2.31,.086,(.0,-.24,z-.352),(.998,.906,.774))
    q.b('Header',.0,-.268,2.376,2.565,.507,.229,INK,.004)
    q.txt('EARLY LABORATORY EQUIPMENT',-.226,-.526,2.391,.116)
    q.txt('UCL',1.01,-.527,2.387,.143,'mpCorn')
    q.txt('TEACHING COLLECTIONS',-.271,-.512,.343,.094)
    q.txt('P H Y S I C S   &   A S T R O N O M Y',-.253,-.512,.173,.047,'mpIce')
    named=((electro,'Conductor'),(paschen,'Galvanometer'),(induction,'Induction coil'),(mano,'Manometer'),(ring,'Ball and ring'),(switchboard,'Reversing switch'))
    for i,(method,name)in enumerate(named):
        x=(i-2.5)*.406
        method(q.at(x,-.252,.172*sin(i*3.41),1.824))
        q.b('Name card',x,-.398,1.861,.307,.017,.072,'mpIvory')
        q.txt(name,x,-.41,1.861,min(.033,.456/len(name)),INK)
    for i in range(10):
        x=(i%5-2)*.481;z=.522+.434*((i//5) if i<8 else 2)
        if 5<=i<8:x=(i-6)*.664
        if i>=8:x=.859 if i==9 else -.879
        sample(q.at(x,-.248,.063*cos(i),z),i)
    # Leave the eye-level centre of the case free for interpretation, rather
    # than inventing catalogue details for the other ten pieces.
    q.txt('Instruments of physics',-.036,-.106,1.666,.121,'mpIce')
    q.txt('NINETEENTH  AND  TWENTIETH  CENTURY',-.017,-.104,1.521,.048,GOLD)
    cam(f,1418,'Physics D | collection outside Lab 1',(23.691,8.332,1.514),(25.189,10.137,1.314),15.151,.029,-.281)
    cam(f,1419,'Physics D | induction and the Paschen instrument',(24.726,9.202,1.984),(24.572,10.157,1.987),23.721,.013,-.287)
    f.walk('Physics | teaching collection outside Lab 1',[(7.466,9.081,0),(15.933,9.062,0),(22.616,9.117,0),(24.152,9.179,0),(25.036,9.264,0)])
    f.walk('Physics | lab from the D display',[(25.036,9.264,0),(24.247,9.04,0),(24.082,8.631,0),(24.099,7.391,0),(24.073,6.517,0),(24.531,5.827,0),(24.706,3.391,0)])
