"""North-West Wing, formerly Pearson Building.
Survey of London, ch. 2, and University of London/UCL teaching room guides.
"""
from teaching_west import *
D='58 North-West Wing / '
class NWW(West):
    def __init__(self):
        super().__init__(True)
        # Last window bay at the Slade junction is the nearest to node 2451932117.
        self.cx=-19.35-.95*(50.84-19.35)
        self.quad=Room(self.cx,self.gy,pi)
    def ready(self):
        import wings
        super().ready()
        # Change one internal door bay only when this teaching module is active.
        old= wings.classical;rail=wings.rail;door=wings.door
        def affected(f):return abs(f.y-self.gy)<.011 and abs(f.x+35.095)<.018
        def bays(f,w,n,kind,doors=(),text=None,drains=(),pilasters=True):
            if affected(f):doors=[9]
            return old(f,w,n,kind,doors,text,drains,pilasters)
        def steps(f,u,width=1.72,base=.71,top=4.05,text=None,stairs=True):
            q=f.offset(u)
            if abs(q.y-self.gy)<.014 and abs(q.x-self.cx)<.026:stairs=False
            return door(f,u,width,base,top,text,stairs)
        def return_rail(f,x0,x1,t=1.93,h=1.06):
            if affected(f):
                if x0>-.4*(50.84-19.35):return
                x1=12.327
            if abs(f.x+50.84)<.016 and f.y< -33 and abs(t-1.84)<.005:x0=-43.799-f.y
            return rail(f,x0,x1,t,h)
        wings.classical=bays;wings.rail=return_rail;wings.door=steps
C=NWW()
ST=(-54.843,-54.969)
HOLE=box(-56.483,-54.978,-53.206,-49.454)
THEATRE=Room(-69.731,-61.105,-T,G)
SEMINAR=Room(-69.802,-52.172,-T,G)
TUTOR=Room(-77.161,-57.487,pi,G+.716)
COMMON=Room(-32.649,-57.513,pi,Z[1])
CART=Room(-45.213,-57.537,pi,Z[1])
ASTRO=Room(-62.628,-57.574,pi,Z[2])
def ramp():
    g.group(D+'03 North-west corner / ramp')
    f=C.quad
    f.slab('Landing',-1.612,1.258,-4.169,.009,-.08,G,'nStone')
    a,b=-12.214,-1.601;y=-3.348
    f.shape('Incline',[(a,-.042),(b,-.042),(b,G),(a,.027)],y-.813,y+.813,'nCast')
    for j in range(17):
        t=(j+.33)/17
        f.b('Band',a+(b-a)*t,y,.032+t*(G-.027),.019,1.615,.012,'nThreshold')
    for s in(-1,1):
        v=y+.789*s
        f.rod('Lower rail',(a,v,.203),(b,v,.804),.029,I)
        f.rod('Upper rail',(a,v,1.024),(b,v,G+.994),.03,I)
        for j in range(12):
            t=j/11
            f.col('Standard',a+t*(b-a),v,.546+t*(G-.027),.029,1.025,I,7)
    for v in(-4.129,-2.556):
        f.rod('Horizontal',(-1.625,v,G+.994),((-1.414 if v> -3 else 1.181),v,G+.994),.028,I)
    for x in (-1.467,1.171):
        v=-4.135 if x>0 else -2.556
        f.rod('Top',(x,v,G+.994),(x,-.257,G+.994),.029,I)
        for i in range(5):f.col('Standard',x,v-(v+.283)*i/4,G+.505,.031,1.043,I,7)
    f.b('Nameplate',-1.273,-.148,2.297,.639,.146,.669,'tDeep',.008)
    f.txt('UCL',-1.268,-.231,2.424,.168)
    f.txt('Geography',-1.269,-.231,2.212,.092)
    f.txt('Astrophysics',-1.27,-.231,2.08,.081)
def tuscan(q,h):
    q.col('Terrazzo base',0,0,.359,.231,.728,'nGrout',18)
    q.b('Plinth',0,0,.12,.631,.641,.245,'nSoot')
    q.col('Shaft',0,0,(h-.261+.566)/2,.247,h-.83,'nWash',24,.204)
    for z,r,a,m in((.51,.306,.191,'nStone'),(.63,.282,.11,'nSoot'),(.721,.264,.074,'nMantel'),
                      (h-.427,.242,.052,'nCast'),(h-.258,.257,.105,'nWash'),(h-.169,.341,.101,'nCast')):
        q.col('Collar',0,0,z,r,a,m,24)
    q.b('Abacus',0,0,h-.067,.73,.731,.157,W,.004)
def key_border(q,z,height=.124,width=.193,m='tGilt'):
    q.path('Greek key',[(u*width,0,z+v*height)for u,v in ((0,0),(.809,0),(.809,.681),(.441,.681),(.441,.343),(.181,.343),(.181,1),(1,1),(1,0))],.009,m,5)
def mezzanine(f):
    # Copy only the upper return of the computer room. The ceiling recess leaves the
    # working area at full height, as in the historical description of the 2005 fit-out.
    q=f.at(-49.331,-57.512,pi)
    q.b('Mezzanine',0,5.989,2.252,10.952,2.02,.184,'nRock')
    for x in(-4.783,-1.6,1.59,4.781):q.b('Support',x,5.159,1.156,.156,.154,2.224,'nRock')
    for z in(2.477,3.32):q.rod('Rail',(-5.43,4.986,z),(5.468,4.986,z),.026,I)
    for j in range(81):q.col('Baluster',(j-40)*.135,4.988,2.891,.011,.904,I,6)
    for x in(-3.911,-1.097,1.943,4.677):
        desk(q,x,3.077,2.156,.867,m='nWash')
        for i in (-1,1):
            q.ins('Tutorial • desktop PC',x+i*.55,3.242,.768,s=.916)
            taskchair(q,x+i*.574,2.443,pi,'tCivic')
    q.light('Geography | digital cartography',0,2.196,3.621,272.,8.593,2.744)
    for x in(-3.861,-.559,2.782):strip(q,x,2.679,4.396,.427,3.442)
def section(f,i,h):
    g.group(D+'0'+str(4+i)+' Hall and stair • floor '+str(i))
    basic_corridor(f,-73.498,-20.818,-57.426,-54.965,h)
    if i<2:
        q=f.at(*ST)
        staircase(q,h,wall='nStone',wood=True)
        q.txt(str(i+1),-.398,5.31,h*.5+1.738,.713,'tInk')
        q.txt('NORTH-WEST WING',-.398,5.307,h*.5+1.156,.145,'tInk')
        for lane in (0,1):
            for j in range(17):
                x=.098*(1 if lane else -1)
                y=.015+.222*j
                a=q.at(x,y,T)
                key_border(a,.633+h*(lane+(.5-lane)*y/3.846),.194,.219,'nIron')
        for x in(-56.842,-52.859):
            tuscan(f.at(x,-55.243),h-.266)
    else:
        f.rod('Guard',(-56.491,-54.958,1.045),(-54.718,-54.958,1.045),.034,I)
        for j in range(17):f.col('Guard',-56.463+j*.106,-54.958,.513,.014,1.055,I,6)
    for x in (-56.587,-53.118):f.b('Stair wall',x,-52.203,h/2,.186,5.503,h,W)
    # Long T-junction, the other end of the building reached through the former Statistics offices.
    if i==0:
        f.wall(C.x,-56.549,-54.977,0,h,W,[(-68.116,1.553,2.446)])
        f.wall(-53.122,C.X,-54.977,0,h,W,[(-49.266,2.643,3.067),(-26.436,1.637,2.216),(-22.34,1.613,2.223)])
        f.wall(C.x,C.X,-57.418,0,h,W,[(-77.161,1.128,2.934),(C.gx,2.368,3.055),(-67.891,1.731,2.469),
                                       (-50.244,1.723,2.207),(-35.981,1.744,2.226),(-25.681,1.826,2.228)])
        for x in(-73.896,-71.286,-69.941,-58.051,-54.945,-43.616,-39.242,-30.112):
            f.b('Division',x,-61.058,2.209,.162,7.193,4.425,W)
        for x in (-69.958,-57.472,-50.838,-47.614,-38.69,-28.531):
            f.b('Division',x,-52.191,2.22,.193,5.469,4.457,W)
        for x,y in ((-70.634,-55.239),(-70.634,-57.193),(-58.494,-57.169)):tuscan(f.at(x,y),4.447)
        for x in (-61.894,-34.324):f.b('Terrazzo dado',x,-55.073,.481,7.036,.085,.946,'terrazzo')
        for x in(-71.58,-73.582):f.b('Portal return',x,-61.108,1.617,.133,7.171,3.267,'nCast')
        for j,(x,y) in enumerate(((C.gx,-61.249),(-49.276,-52.086))):
            strip(f,x,y,3.267,.313,3.957)
            f.b('Soffit',x,y,3.397,1.976 if j==0 else 3.098,7.147 if not j else 5.412,.202,W)
            f.light('North-West Wing | porch',x,y,3.013,196.,1.731,3.828)
        # Five risers lead to classroom G26. The upper return is level with the room.
        f.at(-73.731,0,T).wall(-57.403,-55.013,0,0,h,W,[(-56.171,1.879,2.678)])
        for j in range(5):
            x=-73.948-.303*j
            f.b('Riser',x,-56.185,(j+1)*.0716,.317,2.156,(j+1)*.1432,'nRock')
            f.b('Nosing',x+.126,-56.185,(j+1)*.1432+.006,.047,2.138,.014,'nWash')
        f.slab('Upper landing',C.x,-75.284,-57.51,-54.988,.0,.716,'nRock')
        for y in(-57.182,-55.137):f.rod('Rail',(-73.716,y,.929),(-75.411,y,1.674),.029,'nWash')
        hall_door(TUTOR.at(0,-.076),1.128,'Classroom','G26','nWash',small=True,single=True)
        hall_door(f.at(-50.244,-57.419,pi),1.723,'Geography','Computing','oakMid',glazed=True)
        hall_door(f.at(-68.116,-54.969),1.553,'Seminar','G23','oakMid',glazed=True)
        for x,w in ((-26.436,1.637),(-22.34,1.613)):
            hall_door(f.at(x,-54.977),w,'Geography','UCL','oakMid',glazed=True)
        for x,w,num in ((-35.981,1.744,'G03'),(-25.681,1.826,'G02')):
            hall_door(f.at(x,-57.414,pi),w,'Geography',num,'oakMid',glazed=True)
        # Office screens with a framed side-light and a glazed strip above the door.
        for j in range(3):
            u=-45.983+j*2.786
            q=f.at(u,-55.064)
            q.panel(0,-.018,1.773,2.465,2.483,'glass','nSand')
            screen(q,0,-.134,1.773,2.431,2.441,2,3,'oakMid','clearPane',.043)
        notice(f.at(-33.643,-55.157),'Geography',3.663,113,'tSage')
        notice(f.at(-62.838,-55.159),'North-West Wing',3.01,41,'tDeep')
        f.b('Locator',-51.477,-55.114,1.579,2.158,.078,.563,I)
        f.txt('Astrophysics    /    2',-51.477,-55.168,1.577,.178)
        strip(f,-77.511,-56.264,3.479,.433,1.876)
        f.light('North-West Wing | G26 stair',-77.137,-56.041,3.48,111.,2.847,1.72)
        mezzanine(f)
    else:
        f.wall(C.x,-56.59,-54.977,0,h,W)
        f.wall(-53.098,C.X,-54.977,0,h,W)
        holes=[(-50.589,1.743,2.222),(-36.117,1.72,2.216)] if i==1 else [(-57.443,1.808,2.279)]
        f.wall(C.x,C.X,-57.418,0,h,W,holes)
        for x in ((-52.244,-38.201,-26.912) if i==1 else(-69.031,-56.126)):
            f.b('Divider',x,-61.114,1.971,.167,7.219,4.051,W)
        for j,x in enumerate((-71.777,-65.621,-60.738,-46.773,-38.726,-32.919,-24.115)):
            closed(f.at(x,-55.049),str(i*100+29-j),'oakMid')
        if i==1:
            hall_door(f.at(-50.589,-57.418,pi),1.743,'Cartography','Drawing Office','oakMid',glazed=True)
            hall_door(f.at(-36.117,-57.421,pi),1.72,'Common room','Geography','oakMid',glazed=True)
            notice(f.at(-50.315,-55.053),'UCL   /   Geography',2.632,47,'tSage')
        else:
            hall_door(f.at(-57.443,-57.425,pi),1.808,'Astrophysics','226','tDeep',glazed=True)
            notice(f.at(-58.356,-55.063),'Astrophysics',2.762,73,'tDeep')
            f.b('Panel',-53.781,-57.29,1.624,3.967,.072,1.189,'tDeep')
            q=f.at(-53.781,-57.233,pi)
            q.txt('UCL',0,-.024,1.836,.284)
            q.txt('Astrophysics Research Group',0,-.023,1.423,.226)
def views():
    O.cam(548,'North-West Wing · the quadrangle ramp',(-41.818,-40.473,1.991),(-48.678,-47.237,2.851),18.171)
    O.cam(549,'North-West Wing · oak and terrazzo',(-55.892,-56.998,2.218),(-54.949,-51.517,3.397),18.363)
    THEATRE.cam(550,'North-West Wing · Lecture Theatre G22',(-2.224,2.162,1.825),(.141,7.079,1.355),17.228)
    THEATRE.cam(551,'G22 · cartography and visualisation',(2.903,9.611,2.496),(-.423,1.451,1.944),20.539)
    TUTOR.cam(552,'Geography · G26',(-1.829,.573,1.673),(.243,4.323,1.243),18.861)
    CART.cam(553,'Drawing Office · Bloomsbury model',(-1.819,1.815,2.022),(.039,3.392,.984),24.173)
    COMMON.cam(554,'Geography · common room',(3.311,.788,1.689),(-1.764,4.463,1.337),20.111)
    ASTRO.cam(555,'North-West Wing · Astrophysics',(-4.852,1.139,1.614),(-.156,3.613,1.264),17.601)
    def up(i):return flight(Room(*ST,z=Z[i]),Z[i+1]-Z[i])
    W=O.walk;z=Z[1];a=Z[2]
    path=[(-35.878,-45.402,.017),(-36.821,-45.417,.026),(-37.137,-45.421,.028),(-47.617,-45.411,G),(-48.698,-45.523,G),(-49.201,-46.042,G),(-49.265,-47.569,G),(-49.273,-49.038,G),(-49.276,-51.785,G),(-49.247,-54.268,G),(-49.472,-55.761,G),(-50.96,-56.145,G)]
    W('North-West Wing • from the Main Quad up the ramp',path+[(-54.55,-56.092,G),(-60.271,-56.153,G)])
    W('North-West Wing • G22 via Gower Street',C.front_path()+[(C.gx,-61.484,G),(C.gx,-57.542,G),(-72.24,-56.668,G),(-71.438,-56.316,G),(-69.34,-56.259,G),(-68.212,-56.47,G),(-67.897,-57.263,G),(-67.888,-58.612,G),(-67.547,-58.948,G),(-66.942,-59.051,G),(-66.882,-60.722,G)])
    W('North-West Wing • classroom G23',[(-60.064,-56.251,G),(-66.387,-56.213,G),(-67.788,-56.181,G),(-68.113,-55.671,G),(-68.106,-54.328,G),(-68.157,-52.403,G)])
    W('North-West Wing • five steps to G26',[(-69.661,-56.215,G),(-73.625,-56.134,G),(-73.959,-56.168,G+.143),(-75.174,-56.201,G+.716),(-76.481,-56.174,G+.716),(-77.027,-56.609,G+.716),(-77.161,-57.218,G+.716),(-77.161,-58.698,G+.716),(-77.167,-59.348,G+.716)])
    W('Geography • pavilion entrance to department',C.arc_path()+[(-22.143,-56.513,G),(-22.303,-55.829,G),(-22.334,-54.637,G),(-22.427,-53.592,G),(-23.858,-52.818,G)])
    W('Geography • teaching and fieldwork',[(-24.533,-56.172,G),(-25.396,-56.432,G),(-25.649,-57.241,G),(-25.667,-58.541,G),(-24.956,-59.211,G),(-24.916,-62.683,G)])
    W('Geography • stairs to the Drawing Office',[(-51.22,-56.121,G),(-54.413,-56.154,G),(-55.321,-56.07,G)]+up(0)+[(-53.783,-55.931,z),(-52.553,-56.173,z),(-51.169,-56.227,z),(-50.657,-56.531,z),(-50.593,-57.689,z),(-50.549,-58.582,z),(-49.407,-58.623,z),(-46.487,-59.157,z)])
    W('Geography • the common room',[(-50.219,-56.113,z),(-38.269,-56.163,z),(-36.668,-56.347,z),(-36.166,-56.812,z),(-36.121,-57.538,z),(-36.133,-58.192,z),(-35.57,-58.602,z),(-33.861,-58.427,z),(-32.783,-58.697,z),(-32.588,-61.137,z)])
    W('North-West Wing • second floor Astrophysics',[(-54.086,-55.676,z),(-54.419,-56.237,z),(-55.188,-56.221,z),(-55.58,-55.857,z)]+up(1)+[(-54.327,-55.881,a),(-54.917,-56.192,a),(-56.684,-56.216,a),(-57.328,-56.623,a),(-57.445,-57.438,a),(-57.447,-58.574,a),(-58.637,-59.071,a),(-60.736,-59.209,a),(-62.354,-59.298,a)])
def build():
    C.shell(D,HOLE,section)
    ramp()
    import teaching_geo_rooms as geo
    geo.theatre();geo.seminar();geo.geography();geo.office();geo.astrophysics()
    views()
