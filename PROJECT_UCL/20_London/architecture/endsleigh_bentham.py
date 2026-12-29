"""Bentham House and Gideon Schreier Wing, Faculty of Laws.
Coordinate frame along Endsleigh Gardens. +y is inward. Front and west return are built
bay by bay. The five paired bays and flanking towers follow Survey of London 194, 202.
"""
from north_parts import *
B=Frame(-70.64,260.46,atan2(-33.98,-1.9))
G=.716
S='nCast'
R='nAshlar'
IRON='nIron'
O=Frame()
T=pi/2
def sect(f,u,U,v,z,Z,holes,m=S,d=.4,n='Limestone panels'):
    for x,w,b,t in sorted(holes):
        X=x-w/2
        f.slab(n,u,X,v,v+d,z,Z,m)
        f.slab(n,X,X+w,v,v+d,z,b,m)
        f.slab(n,X,X+w,v,v+d,t,Z,m)
        u=X+w
    f.slab(n,u,U,v,v+d,z,Z,m)

def podium(f,x,X,y,z,Z,m=R):
    m0=Random(round((x+3*y)*762))
    h=(Z-z)/max(1,round((Z-z)/.515))
    for i in range(round((Z-z)/h)):
        a,b=z+i*h,z+(i+1)*h
        f.slab('V-joint backing',x,X,y+.036,y+.434,a,b,'nMantel')
        k=max(1,round((X-x)/(1.3 if i%2 else 1.08)))
        for j in range(k):
            f.slab('Rustication',x+(X-x)*j/k+.006,x+(X-x)*(j+1)/k-.006,y,y+.047,a+.008,b-.008,m if m0.random()<.81 else S,.005)

def flute():
    with g.prototype('Law • no-cap Greek Doric'):
        pts=[((.22-.021*sin(pi*i/4))*cos(tau*(4*k+i)/80),(.22-.021*sin(pi*i/4))*sin(tau*(4*k+i)/80)) for k in range(20) for i in range(4)]
        g.mesh('Fluted shaft',[(x*r,y*r,z) for z,r in ((0,1.051),(1.062,1.042),(3.517,.937))for x,y in pts],
               [tuple(range(79,-1,-1)),tuple(range(160,240))]+[(u+i,u+(i+1)%80,u+80+(i+1)%80,u+80+i)for u in(0,80)for i in range(80)],S)
        for z,r,h,m in ((.025,.254,.055,R),(.073,.233,.054,S),(3.514,.222,.032,R),(3.561,.251,.072,S),(3.613,.275,.056,S)):
            O.col('Necking',0,0,z,r,h,m,32)
    with g.prototype('Law • square light'):
        screen(O,0,.216,0,1.314,2.003,3,4,'sash','darkglass',.027)
        for x in (-1,1):O.b('Reflecting blind',.486*x,.231,.375,.106,.027,1.232,'nAttic')
        frame(O,0,.012,0,1.502,.111,2.18,.096,S,.007)
        O.b('Drip',0,-.025,-1.035,1.49,.271,.084,'nMantel',.004)
        O.b('Pivot',0,.184,-.235,1.299,.037,.056,'sash')
    with g.prototype('Law • spandrel'):
        O.b('Fluted relief',0,0,0,1.427,.062,.688,S)
        for j in range(13):O.b('Reeded spandrel',(j-6)*.106,-.042,.013,.068,.049,.592,S,.008)
        for s in (-1,1):O.b('Moulded spandrel',0,-.037,s*.32,1.421,.053,.043,S,.003)
    with g.prototype('Law • roof window'):
        O.b('Zinc cheeks',0,.47,.863,1.442,1.62,1.732,'nMantel')
        screen(O,0,-.357,.855,1.277,1.591,3,3,'sash','glass')
        O.b('Dormer cap',0,.352,1.77,1.583,1.761,.12,'patina',.014)
        O.b('Lead sill',0,-.312,.074,1.465,.421,.154,'lead',.008)

def rail(f,w,z,H=.833,step=.706):
    n=max(1,round(w/step))
    for k in range(n+1):
        x=w*(k/n-.5)
        f.b('Square bronze picket',x,0,z+H/2,.035,.036,H,IRON,.003)
        if k==n:continue
        h=w/n*.5
        for c in (0,1,2):
            a=z+H*(.309*c+.298)
            f.path('Zigzag balustrade',[(x,0,a),(x+h,0,a-H*.238),(x+2*h,0,a)],.0135,IRON,5)
    for a in (z+.037,z+H):f.b('Cap rail',0,0,a,w+.056,.069,.052,IRON,.003)

def relief():
    # Shallow relief protected in a stone niche. Profiles are an interpretation of the labour panels.
    for k in range(3):
        with g.prototype('Law • Burton '+str(k)):
            O.b('Shadow ground',0,.015,0,.868,.144,1.983,'nMantel')
            frame(O,0,-.046,0,.891,.093,2.021,.071,R,.006)
            for z,w,h in ((-1.037,.785,.149),(-.906,.809,.074),(-1.143,.687,.067)):
                O.b('Corbel',0,-.112,z,w,.284,h,S,.009)
            O.ball('Head',-.049 if k else .03,-.177,.592,(.158,.139,.194),R,10,7)
            O.ball('Cap',-.009,-.143,.736,(.175,.146,.09),S,10,5)
            O.rod('Collar',(0,-.165,.477),(0,-.147,.327),.12,R,7)
            O.shape('Overalls',[(-.181,-.219),(-.207,.249),(-.137,.427),(.11,.416),(.197,.237),(.135,-.108),(.23,-.611),(-.038,-.478)],-.235,-.058,S,.014)
            for s in (-1,1):
                x=.116*s
                O.rod('Work boots',(x,-.179,-.864),(x,-.171,-.29),.088,R,7,.128)
                O.ball('Shoe',x,-.213,-.826,(.119,.123,.057),S,8,5)
                A=(s*.141,-.176,.343);C=(s*.289,-.199,.005)
                D=(s*.126,-.318,.035+.128*s)
                if s==1 and k>0:C=(.273,-.17,.48);D=(.207,-.183,.827)
                if s==-1 and k==2:C=(-.256,-.154,.614);D=(-.186,-.177,.809)
                O.rod('Sleeve',A,C,.108,S,8,.078);O.rod('Forearm',C,D,.081,S,8,.067)
                O.ball('Fist',*D,.078,R,8,5)
            for i in (-1,0,1):O.rod('Folds',(.032+i*.054,-.232,.037),(.065+i*.065,-.239,-.39),.016,R,6)
            if k:O.b('Lintel',0,-.155,.899,.787,.221,.119,S)
            else:O.rod('Tool',(-.331,-.297,-.3),(.303,-.283,.383),.031,R,8)
def pier(f,x,y):
    f.col('Engaged arris',x,y,13.15,.193,16.88,S,10)
    for z,h,r,R0 in ((21.372,.292,.245,.273),(21.763,.467,.171,.269),(22.026,.093,.288,.24),(22.174,.248,.179,.029)):
        f.col('Urn',x,y,z,r,h,R,10,R0)
    for k in (-1,0,1):f.rod('Flame',(x+.059*k,y,22.082),(x+.119*k,y,22.31+.112*(k==0)),.05,S,7,.011)

def belt(f,w,main=True):
    items=[(4.297,.099,.215,S),(4.584,.527,.119,R),(4.887,.126,.227,'nMantel')]
    if main:items.extend(((15.017,.065,.051,S),(15.327,.047,.117,R),(15.541,.167,.177,S),(15.667,.103,.214,'nMantel')))
    else:items.extend(((21.028,.063,.09,R),(21.237,.216,.171,S),(21.417,.156,.237,'nMantel')))
    for z,h,d,m in items:f.b('Cyma and fascia',0,.002,z,w+.038,d*2,h,m,.006)

def shaft(f,w,rows=5,pairs=True):
    step=w/rows
    for i in range(rows):
        mid=(i-(rows-1)/2)*step
        for z in (6.291,9.588,12.892):
            for u in ((-.86,.86) if pairs else (0,)):
                x=mid+u
                f.ins('Law • square light',x,0,z)
                if pairs and z>8:f.ins('Law • spandrel',x,0,z-1.624)
                if not pairs and (i==1 or rows==1)and z<7:
                    frame(f,x,-.016,z,1.885,.097,2.537,.184,S,.009)
                    f.shape('Key',[(x-.135,z+.969),(x-.23,z+1.532),(x+.23,z+1.532),(x+.135,z+.969)],-.142,.074,R,.008)
            if i and pairs:
                frame(f,mid-step/2,-.008,9.657,.991,.055,9.833,.029,S,n='Incised divider')
        if not pairs:
            f.ins('Law • square light',mid,0,16.18)
            f.b('Stringcourse',mid,-.114,15.07,1.841 if rows==1 else step,.316,.216,S,.008)
            if rows==1:
                for t in (-1,0,1):f.ins('Law • Burton '+str(t+1),.469*t,-.033,19.061,s=.874)
                arch(f,0,.071,.108,19.674,1.991,.714,.017,R)
            else:f.ins('Law • Burton '+str(i%3),mid,-.033,19.087)
    Z=15.614 if pairs else 21.459
    f.slab('Recessed backing',-w/2,w/2,.325,.766,4.371,Z,R)
    locations=[(step*(i-(rows-1)/2)+dx,1.31) for i in range(rows) for dx in ((-.86,.86) if pairs else (0,))]
    z=4.315
    for mid in ([6.291,9.588,12.892] if pairs else [6.291,9.588,12.892,16.18]):
        sect(f,-w/2,w/2,0,z,mid+1.18,[(x,a,mid-.994,mid+.994)for x,a in locations],R,.335)
        z=mid+1.18
    f.slab('Parapet',-w/2,w/2,0,.347,z,Z,R)
    belt(f,w,pairs)
def plinth(f,x,X,Z,paired=True,clear=True):
    xs=[]
    for i in range(Z):
        for dx in ((-.86,.86) if paired else (0,)):xs.append(x+(X-x)*(i+.5)/Z+dx)
    u=x
    for c in xs:
        podium(f,u,c-.671,0,.706,4.264)
        screen(f,c,.263,2.49,1.34,3.31,3,6,'bronze','clearPane' if clear else 'darkglass',.034)
        f.b('Lower sill',c,.218,.764,1.346,.491,.153,'nMantel',.006)
        f.b('Head',c,.211,4.189,1.347,.429,.156,R)
        u=c+.671
    podium(f,u,X,0,.706,4.264)
    if paired:
        for i in range(Z):f.ins('Law • no-cap Greek Doric',x+(X-x)*(i+.5)/Z,0,G)
    f.slab('Dark podium',x,X,-.024,.48,-.151,.71,'nThreshold')

def doorway_law(f):
    for x,X in ((-2.612,-1.069),(1.069,2.564)):
        podium(f,x,X,0,G,4.256)
    for k in range(9):
        x=(k-4)*.322
        f.shape('Voussoir',[(x-.157,4.29),(x*.704-.103,3.448),(x*.704+.103,3.448),(x+.157,4.29)],-.013,.472,R,.007)
    doorway(f.at(0,.265),G,1.881,2.551,'nEbon',False,True,'eChestnut')
    frame(f,0,.415,2.056,2.155,.156,2.749,.098,'nEbon',.005,bottom=False)
    f.b('Draught mat',0,.583,G+.007,1.861,1.549,.014,'nGlaze')
    screen(f,0,.482,3.398,1.902,.214,3,1,'nEbon','clearPane')
    f.b('Lintel lamp',0,-.459,4.275,.372,.431,.087,'nEbon',.006)
    f.b('Light',0,-.459,4.228,.305,.368,.01,'opalWarm')
    for s in (-1,1):
        f.b('Brass pull',s*1.19,-.035,1.824,.126,.078,.206,'nIron',.006)
        f.b('Bronze boss',s*1.19,-.082,1.823,.089,.031,.168,'brass',.006)

def main():
    flute();relief()
    g.group('46 Bentham House / 01 Paired bays • Endsleigh Gardens')
    a,b=-28.78,-5.09
    main=B.at((a+b)/2,-.097)
    shaft(main,b-a)
    plinth(B.at(0,-.099),a,b,5)
    # Recessed top-storey and dormers. The paired bays stop below the first setback.
    for x in (a+.137,b-.137):
        B.col('Rainwater pipe',x,-.239,10.091,.053,10.945,'lead',12)
        for k in range(6):B.b('Bracket',x,-.232,5.311+1.916*k,.146,.236,.071,'lead')
        B.col('Hopper',x,-.246,15.356,.142,.297,'bronze',10,.219)
    B.slab('Parapet walk',a,b,.03,1.325,15.011,15.162,'lead')
    B.slab('Attic backing',a,b,1.178,12.26,15.142,17.821,'stock')
    for j in range(10):
        x=a+(b-a)*(j+.5)/10
        screen(B,x,1.122,16.461,1.11,1.682,3,4,'sash','glass')
        B.ins('Law • roof window',x,2.052,17.795)
    # Hip edges terminate inside the taller lift towers.
    r=B.at(a,0,-T)
    r.shape('Slate mansard',[(-1.079,17.739),(-2.36,19.963),(-10.276,19.963),(-12.349,17.739)],-.016,b-a+.016,'slate')
    B.slab('Roof deck',a,b,2.31,10.358,19.961,20.068,'nSoot')
    B.slab('Roof apron',a,b,.957,1.351,17.685,17.901,'lead')
    g.group('46 Bentham House / 02 West and east stair towers')
    shaft(B.at(-2.548,.457),5.11,1,False)
    shaft(B.at(-31.395,.459),5.257,1,False)
    shaft(B.at(2.533,7.986,T),10.371,3,False)
    # Diagonal corner, executed in separate courses to carry the plaque at the entrance.
    diag,w=edge(B,(-.017,.443),(2.538,2.826))
    diag.b('Canted pier',0,.417,13.01,w,.844,17.011,R)
    belt(diag,w,False)
    for x,y in ((-.011,.473),(2.515,2.815),(2.532,13.113),(-33.913,.464)):
        pier(B,x,y)
    podium(diag,-w/2,w/2,0,.681,4.319,S)
    diag.b('UCL plaque',.147,-.037,2.147,1.133,.076,.37,'black',.008)
    diag.txt('Faculty of Laws',-.044,-.083,2.169,.072)
    diag.txt('UCL',.523,-.083,2.072,.125)
    for k in (-1,1):
        pts=[(.135+k*(.286+.176*cos(tau*i/24)),-.106,1.411+.248*sin(tau*i/24))for i in range(25)]
        diag.path('Wreath',pts,.047,'nMantel')
        for j in range(0,24,2):
            x,y,z=pts[j];diag.ball('Stone laurel',x,y-.014,z,(.068,.079,.059),S,6,4)
    diag.rod('Keel',(.14,-.107,1.109),(.14,-.11,1.812),.069,'nMantel',7,.115)
    diag.b('Capstone',.135,-.075,1.825,.621,.279,.117,S,.009)
    doorway_law(B.at(-2.534,.457))
    podium(B,-34.053,-32.639,.458,.663,4.281)
    podium(B,-30.142,-28.757,.458,.663,4.281)
    B.slab('Closed east doors',-32.641,-30.136,.647,.893,.583,4.296,'nIron')
    for j in range(4):
        B.b('East steps',-31.411,.215-.327*j,G-.153*j-.081,3.56,.984,.164,'granite',.007)
    B.slab('Tower footing',-34.027,-28.715,.412,1.08,-.167,.712,'nMantel')
    plinth(B.at(2.529,0,T),2.826,13.177,3,False)
    # Balcony is a continuous return across the chamfer, supported on five round columns.
    g.group('46 Bentham House / 03 Bronze balconette and porch')
    porch=[(-5.12,-1.273),(.798,-1.273),(4.263,2.047),(4.263,13.226),(2.181,13.226),(2.211,3.119),(-.319,.821),(-5.11,.857)]
    for z,Z,m in ((4.306,4.371,S),(4.371,4.868,R),(4.868,4.948,'nMantel')):
        B.poly('Cantilevered balcony',porch,z,Z,m,.007)
    for x,y in ((-4.313,-.954),(-.805,-.954),(3.893,3.019),(3.893,6.221),(3.893,9.706),(3.893,12.887)):
        B.ins('Law • no-cap Greek Doric',x,y,G)
    for P,Q in zip(porch,porch[1:5]):
        f,w=edge(B,P,Q)
        rail(f,w,4.942)
        f.b('Cornice drip',0,0,4.898,w,.096,.095,'nMantel',.004)
    ret,w=edge(B,porch[1],porch[2])
    ret.b('Street name plaque',.663,-.047,4.612,.833,.102,.449,'nCast',.008)
    for z,t in ((4.692,'ENDSLEIGH'),(4.535,'STREET')):ret.txt(t,.663,-.103,z,.135,'nIron')
    rail(B.at(-31.427,-.627),5.23,4.877)
    B.b('East balcony',-31.438,.013,4.612,5.218,1.378,.566,R,.008)
    # Three visible faces extend into the interior plenum and rear elevation.
    B.slab('Tower east return',-34.049,-33.697,.48,12.44,0,21.366,R)
    B.slab('Tower east cap',-33.99,-28.736,.564,12.297,20.233,21.306,'nAshlar')
    B.slab('Tower west cap',-5.11,-.085,.586,12.832,20.496,21.283,'nAshlar')
    B.slab('West cap return',-.194,2.408,3.054,12.984,20.496,21.283,'nAshlar')
    B.slab('Roof edge',-5.208,-4.855,.483,12.782,4.319,21.382,S)
    B.slab('Roof edge',-29.139,-28.752,.489,12.441,4.319,21.394,S)
    B.slab('Rear parapet',-5.161,2.523,12.843,13.175,4.224,21.377,R)
    B.poly('Roof patch',[(-.427,1.183),(2.378,3.133),(2.391,3.798),(-.427,3.798)],20.761,21.111,R)
    podium(B.at(0,13.158,pi),-2.538,.299,.086,.014,4.31)
    B.slab('Corner return',-1.023,-.271,11.798,14.213,4.26,15.636,'stock')
    # Fine horizontal tool joints stay shallow like the original Portland stone.
    for q,w0,count in ((diag,w,3),(B.at(-2.549,.459),5.087,4),(B.at(2.533,7.986,T),10.371,7)):
        for j in range(31):
            z=4.991+j*.517
            if q==diag:
                q.b('Bed joint',0,-.003,z,w0,.009,.009,'nStone')
                for k in range(count):
                    q.b('Perpend',(k+( .25 if j%2 else .75)-count*.5)*w0/count,-.003,z+.258,w0*.002,.008,.51,'nStone')
            elif j>25 or all(abs(z-u)>1.016 for u in (6.291,9.588,12.892,16.18)):
                q.b('Bed joint',0,-.003,z,w0,.009,.009,'nStone')
    # Canted strip to the corner and flaming finial.
    diag.b('Central arris',0,-.031,13.266,.682,.114,16.814,S,.023)
    for z,h,r,v in ((21.17,.616,.326,.397),(21.529,.176,.452,.425),(21.753,.289,.187,.281),(21.976,.124,.319,.23)):
        diag.col('Flame bowl',0,-.084,z,r,h,R,8,v)
    for k in (-1,0,1):diag.rod('Flame',(.059*k,-.031,21.985),(.119*k,-.031,22.331+.119*(k==0)),.066,S,7,.014)
    for j in range(4):B.poly('Landing',[(-33.855,.712),(-.283,.712),(2.24,3.161),(2.211,12.295),(-33.855,12.295)],4.235+3.296*j,4.558+3.296*j,'nStone')

def gideon():
    g.group('46 Bentham House / 04 Former carriage arch and Gideon Schreier Wing')
    # View from Endsleigh Street, looking into the courtyard on the left of the new entrance.
    f=B.at(-.296,13.183,T)
    shaft(f.at(5.042,0),10.105,2,True)
    plinth(f,0,4.323,1,True,False)
    podium(f,4.321,5.778,0,.055,4.263)
    podium(f,9.101,10.129,0,.055,4.263)
    f.slab('Drive lintel',5.761,9.117,0,.473,3.519,4.303,R)
    f.slab('Old drive gate',5.802,9.137,.373,.619,0,3.531,'nGlaze')
    for j in range(26):f.b('Carriage grille',5.861+j*.126,.316,1.737,.027,.091,3.418,'iron')
    for x in (5.043,7.456,9.59):
        for k in (-1,1):f.tilt('Joint',(x+.248*k,3.589),(x+.474*k,4.267),-.001,.011,.014,'nMantel')
    f.slab('West link roof',0,10.101,.083,10.386,15.118,15.421,'lead')
    f.slab('Link west backing',0,10.128,.588,1.139,.068,15.196,'nAshlar')
    f.slab('Link lightwell',2.415,6.295,2.077,5.727,15.359,15.765,'glass')
    for i in range(5):f.b('Rooflight bar',2.412+i*.974,3.902,15.805,.093,3.709,.109,'steel')
    f=B.at(-.291,23.281,T+.0085)
    w=13.553
    f.slab('Portland stone',0,w,.378,.741,.019,15.303,S)
    # Five narrow openings over three windows, a much larger study-room window and terrace.
    for k,z in enumerate((6.041,9.856,13.194)):
        xs=[1.727+i*2.571 for i in range(5)]
        row=[(x,1.385,z-1.097,z+.942)for x in xs]
        if not k:row=[(4.298,6.716,z-1.189,z+1.059)]+row[3:]
        sect(f,0,w,0,4.327 if not k else z-1.763,z+2.052 if not k else z+1.695,row,S,.396)
        for x,u,a,b in row:
            screen(f,x,.233,(a+b)/2,u,b-a,3 if u<2 else 4,1,'nIron','glass',.032)
            f.b('Fanlight',x,.226,b-.417,u,.083,.056,'nIron')
            f.b('Revealed cill',x,.131,a-.053,u+.066,.307,.093,'nMantel')
            if k==0 and u>2:frame(f,x,.023,(a+b)/2,u+.245,.284,b-a+.263,.124,'nMantel',.005)
    sect(f,0,w,0,.011,4.228,[(1.831+i*2.597,1.693,.695,3.653)for i in range(5)],R,.428)
    for i in range(5):
        x=1.831+i*2.597
        screen(f,x,.187,2.176,1.69,2.977,2,1,'nIron','darkglass')
        if i==4:
            f.b('Door post',x-.154,.052,2.058,.068,.13,2.786,'nIron')
            f.rod('Pull',(x-.313,-.019,1.496),(x-.313,-.019,2.184),.019,'brass')
            f.b('Manifestation',x+.293,-.011,2.121,.526,.03,.221,'nIron')
            f.txt('UCL',x+.297,-.032,2.113,.131)
    for z,h,d,m in ((.496,.359,.159,'nMantel'),(4.208,.387,.256,'nAshlar'),(15.027,.159,.107,'nSoot')):
        f.b('Band',w/2,.036,z,w+.022,d*2,h,m)
    for j in range(6):
        for z in (7.602,11.455):f.b('Quirk',1.821+2.107*j,-.004,z,2.088,.009,.011,'nMantel')
    for j in range(5):f.b('West steps',11.383,-.313-.293*j,G-.129*j-.095,3.692,.863,.189,'granite',.007)
    rail(f.at(4.837,-1.592),9.394,.167,1.042)
    for a in (9.541,13.228):
        f.b('Cheek',a,-.988,.422,.255,1.964,.73,'nCast')
        f.path('Stair rail',[(a,-1.963,.331),(a,-1.963,1.073),(a,-.492,1.658),(a,-.029,1.658)],.035,IRON)
    f.slab('Top-floor setback',0,13.501,1.276,15.313,15.111,18.936,'nMantel')
    for i in range(5):screen(f,1.742+i*2.541,1.201,16.985,1.626,2.125,2,2,'nIron','glass')
    f.slab('Coping',-.025,13.561,1.163,15.453,18.942,19.123,'lead')
    f.slab('Link roof',0,13.441,.144,16.568,14.899,15.146,'lead')
    f.slab('New masonry flank',13.373,13.614,0,16.654,0,15.143,'stock')
    f.slab('Upper court wing',.751,11.913,15.116,25.417,11.941,18.596,'greybrick')
    f.slab('Attic',.572,11.761,15.447,25.601,18.522,18.882,'lead')
    for i in range(3):
        f.b('Ventilation screen',8.046,14.327+i*1.111,19.855,7.013,1.273,1.983,'steel')
        for j in range(3):f.b('Louvres',8.033,13.619+i*1.111,19.332+j*.436,6.934,.248,.106,'nAttic')
    for a,q in ((11.916,24.771),(.781,25.431)):
        for i in range(4):f.b('Corner piers',a,q,2.318+4.095*i,.336,.352,4.131,'stock')
    # Ground foyer and 2018 seminar room details live in the connected interior module.
    rear=B.at(0,12.368,pi)
    rear.slab('Stair shaft',28.711,34.027,0,.389,.11,21.344,'stock')
    rear.slab('North wing courtyard wall',5.211,28.711,.013,.462,4.227,17.965,'stock')
    rear.slab('Corner stair wall',0,5.211,-.422,.166,4.312,21.32,'stock')
    for j in range(12):
        x=3.673+2.516*j
        for k in range(4):
            rear.ins('Law • rear sash',x,0,6.291+3.296*k)
    g.group('46 Bentham House / 05 Courtyard and studio enclosure')
    for a,Q,lo,hi,fl in [((-30.607,20.625),(-11.553,21.831),4.297,18.752,7),((-11.553,21.831),(-.321,23.291),.123,15.263,5),
              ((-.41,36.875),(-16.811,36.004),.083,15.066,7),((-16.811,36.004),(-26.031,34.246),.076,18.693,4),
              ((-26.031,34.246),(-30.675,28.743),.076,14.674,3),((-30.675,28.743),(-30.607,20.625),.084,16.332,3)]:
        facade,w=edge(B,a,Q)
        facade.slab('Rear masonry',-w/2,w/2,0,.416,lo,hi,'stock')
        fachada=facade.at(0,-.047)
        for i in range(fl):
            for z in (2.43,6.329,9.92,13.461,16.984):
                if lo<z<hi-1.002:fachada.ins('Law • rear sash',w*((i+.5)/fl-.5),0,z)
        facade.b('Coping',0,.116,hi,w+.03,.601,.132,'lead')
    B.poly('West wing', [(-30.617,20.625),(-11.551,21.831),(-.313,23.321),(-.41,36.875),(-16.811,36.004),(-26.031,34.246),(-30.675,28.743)],14.654,14.783,'lead')
def street():
    g.group('46 Bentham House / 06 Steps and wheelchair ramp')
    # Four nosed granite treads with diagonal returns. Ground datum is shared by nearby projects.
    for i in range(4):
        a=-1.631-.323*i
        B.poly('Splayed granite treads',[(-5.166,a),(.975+.137*i,a),(4.361+.348*i,1.638-.074*i),
                                        (4.361+.348*i,2.692),(2.361,2.692),(-.039,.553),(-5.166,.553)],
                                          G-.162*i-.174,G-.162*i,'granite',.009)
        B.b('Anti-slip inset',-2.029,a+.05,G-.162*i+.002,5.939,.029,.004,'step')
    B.slab('Substructure',-5.163,.014,-1.454,.633,.059,.694,'nSoot')
    B.poly('Level platform',[(1.644,3.062),(4.861,2.568),(4.861,13.186),(1.841,13.186)],.061,G,'granite')
    B.slab('Ramp landing',-6.738,-4.903,-1.662,.614,.069,G,'nThreshold')
    B.shape('Inclined approach',[(-16.333,.067),(-6.718,G),(-6.718,.073),(-16.333,.045)],-1.663,.026,'granite')
    for y in (-1.681,-.224):
        B.tilt('Ramp curb',(-16.336,.134),(-6.733,G+.067),y,.122,.133,R)
        for i in range(7):
            x=-16.328+1.599*i;z=.065+(.651*i)/6
            B.col('Stanchion',x,y,z+.493,.035,1.027,IRON,10)
        for d in (.72,.988):
            B.path('Grab rail',[(-16.72,y,d+.065),(-16.284,y,d+.065),(-6.763,y,G+d),(-6.407,y,G+d)],.027,IRON,8)
    rail(B.at(-22.692,-1.323),11.971,.597,.728)
    B.slab('Area coping',-28.691,-16.699,-1.471,-.124,.054,.589,'nThreshold')
    rail(B.at(4.882,8.004,T),10.421,.707,.793)
    B.slab('Stone cheek',-7.191,-5.039,-1.971,-1.544,.063,1.698,R,.007)
    B.slab('Dark foot',-7.193,-5.041,-2.017,-1.494,.055,.364,'nAttic',.006)
    B.b('Fascia',-6.337,-2.031,1.213,1.804,.105,.632,'nIron',.006)
    B.txt('UCL Faculty of Laws',-6.331,-2.092,1.285,.144)
    B.txt('BENTHAM HOUSE',-6.466,-2.093,1.101,.079)
    B.b('Directory',-7.573,-1.913,1.454,.739,.148,2.743,'black',.006)
    B.b('Directory map',-7.573,-1.999,1.146,.674,.048,.825,'nAqua')
    B.txt('UCL',-7.411,-2.011,2.612,.142);B.txt('Faculty of Laws',-7.573,-2.021,2.191,.079)
    B.txt('4   ENDSLEIGH GARDENS',-7.573,-2.022,2.041,.042)
    for j in range(7):B.b('Site plan',-7.562-.056*(j%3),-2.027,.872+.093*j,.479-.087*(j%4),.014,.051,'nCast',r=(j%3)*.161)
    g.group('46 Bentham House / 07 Endsleigh Street • kerbside')
    m=['paving%d'%i for i in (4,3,2,4,3,5,2)]
    tile(B,'Concrete flags',-34.39,5.701,-6.482,-.076,.065,.92,.686,m,.009,.062)
    tile(B,'Return flags',5.701,7.411,-4.771,-.076,.065,.914,.689,m,.009,.062)
    tile(B,'Corner flags',-.367,7.411,-.078,13.292,.065,.885,.684,m,.008,.062)
    tile(B,'West flags',-.477,4.466,13.293,37.127,.065,.914,.679,m,.008,.062)
    B.poly('Kerb return',[(5.702,-6.465),(7.404,-4.766),(5.702,-4.766)],-.017,.066,'paving4')
    for a,b in (((-34.461,-6.481),(5.704,-6.481)),((5.704,-6.481),(7.407,-4.758)),((7.407,-4.758),(7.407,13.293)),
                ((7.407,13.293),(4.462,13.293)),((4.462,13.293),(4.462,37.134))):
        f,w=edge(B,a,b);n=max(1,round(w/.925))
        for i in range(n):f.b('Kerb',w*((i+.5)/n-.5),-.073,.002,w/n-.005,.163,.137,'granite',.006)
    B.slab('Endsleigh Gardens',-42.041,16.898,-15.313,-5.943,-.054,.013,'asphalt')
    B.slab('Street corner',4.208,16.659,-5.943,37.091,-.062,.013,'asphalt')
    B.slab('Taper gap',5.671,8.25,-6.081,-4.632,.006,.018,'asphalt')
    for i in range(6):
        B.b('Give way',8.893+i*1.165,-9.464,.018,.68,.169,.009,'white')
        B.b('Give way',8.893+i*1.165,-9.836,.018,.68,.169,.009,'white')
    for i in range(5):B.b('Parking bay',8.112,15.19+i*4.754,.019,.113,.637,.008,'white')
    B.b('Edge line',-14.011,-7.048,.019,39.815,.076,.008,'ochre')
    B.b('Edge line',7.912,4.106,.018,.071,16.69,.009,'ochre')
    # Street standard with a jointed neck.
    for x,y,a in ((6.968,8.432,T),(-26.087,-5.841,0)):
        f=B.at(x,y,a)
        f.col('Lamp base',0,0,.693,.167,1.28,IRON,12,.127)
        f.col('Lamp standard',0,0,4.296,.093,6.172,IRON,12,.058)
        f.path('Crook',[(0,0,7.376),(0,-.112,7.638),(0,-.371,7.847),(0,-1.244,8.237)],.064,IRON,8)
        f.b('Light housing',0,-1.081,8.194,.26,.927,.148,IRON,.028)
        f.b('Lantern',0,-1.209,8.115,.186,.634,.059,'opalWarm')
        f.b('Plate',0,-.123,1.829,.172,.054,.269,'nCast')
    for i in range(4):
        f=B.at(3.638,16.251+i*1.411,T)
        f.path('Sheffield stand',[(-.384,0,.06),(-.384,0,.726),(-.31,0,.819),(.308,0,.819),(.384,0,.726),(.384,0,.06)],.029,'steel',8)
        for s in (-1,1):f.col('Socket',.384*s,0,.088,.079,.085,'nRock',10)
    # Diamond mesh to the basement well.
    rail(B.at(.874,15.573,T),4.474,.665,.824)
    B.slab('Well coping',-.311,.938,13.152,17.947,.052,.644,'nMantel')
def exterior():
    with g.prototype('Law • rear sash'):
        screen(O,0,0,0,1.389,1.979,3,4,'sash','glass',.022)
        O.b('Sill',0,-.032,-1.017,1.515,.249,.099,'nCast',.004)
    main();gideon();street()
def views():
    B.cam(237,'Bentham House · Endsleigh Gardens',(14.746,-14.331,2.736),(-5.443,3.153,9.777),15.742)
    B.cam(238,'Faculty of Laws · portico',(-9.27,-9.491,1.649),(-1.36,.377,2.827),22.1)
    B.cam(239,'Gideon Schreier Wing',(14.188,21.583,2.577),(-.121,24.116,6.491),15.73)
    B.cam(240,'Burton relief and balconette',(12.134,-3.482,15.132),(.821,5.226,17.318),22.81)
def build():
    exterior();views()
    import endsleigh_court
    endsleigh_court.build()
