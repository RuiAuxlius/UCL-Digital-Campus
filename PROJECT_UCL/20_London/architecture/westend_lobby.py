"""The theatre entrance from the ticket hall, split-level stalls foyer and circle bar."""
from westend_parts import *
def bar(f,w,z,title='ST A L L S',upper=False):
    # Backlit bank, projecting dark mirror cornice and curved slatted ends.
    f.l(0,.014,z,z+2.553,w,.117,'weCream','Bar back')
    f.b(0,.131,z+1.576,w-.111,.089,1.208,'weMirror','Back bar')
    f.b(0,.502,z+2.437,w+.146,1.013,.283,'weNearBlack','Bar canopy')
    f.b(0,1.018,z+2.436,w+.118,.018,.197,'weGlass','Reflective fascia')
    f.b(0,1.028,z+2.309,w+.118,.014,.017,'weBrass','Fascia trim')
    tone(f,title+'    /    B A R',0,1.03,z+2.448,.117,'weLetter')
    for i in range(3):
        h=z+1.013+.427*i
        f.b(0,.287,h,w-.044,.349,.049,'weBronze','Shelves')
        f.b(0,.461,h-.016,w-.061,.019,.017,'weGlow','Shelf strip')
        bottles(f,.077,.309,h+.026,w-.281,round(w/.151),i+(353 if upper else 62))
    for s in (-1,1):
        f.l(s*(w*.5-.035),.281,z+.793,z+2.388,.054,.505,'weWalnut','Upright')
    f.l(0,.463,z+.011,z+.957,w-.046,.717,'weWalnut','Cupboards')
    r=.213;t=1.285
    f.l(0,t,z+.032,z+.975,w-.323,.547,'weNearBlack','Counter')
    slats(f.offset(0,t+.305),w-.464,z+.094,z+.968,0,.059,'weWalnut','weCedar',.04)
    f.b(0,t+.06,z+.983,w-.412,.689,.05,'weCharcoal','Bar top')
    for s in (-1,1):
        cyl('Radius',f.p(s*(.5*w-r-.022),t+.081,z+.519),r+.044,.929,'weEspresso',20)
        cyl('Radius',f.p(s*(.5*w-r-.022),t+.051,z+.983),r+.103,.05,'weCharcoal',20)
        for i in range(13):
            a=pi*i/12
            g=f.offset(s*(.5*w-r-.022+(r+.057)*sin(a)),t+.081+(r+.057)*cos(a),s*a)
            g.l(0,0,z+.09,z+.966,.04,.048,'weCedar','Turned batten')
    monitor(f,w*.265,t+.129,z+1.009,.363)
    cup(f,-w*.28,t+.133,z+1.008)
    for v in (-.092,.07):
        f.rod((v,t+.12,z+1.002),(v,t+.12,z+1.35),.031,'weBrass',9)
        f.rod((v,t+.12,z+1.343),(v,t+.239,z+1.31),.027,'weBrass',9)
        boss(f,v,t+.219,z+1.364,.064,.047,'weCream',14)
        boss(f,v,t+.226,z+1.364,.048,.011,'weRuby',14)
    for u in (-.738,0,.738):overhead(*f.p(u,.856,z+2.294),.056)
    area('Counter glow',f.p(0,1.16,z+2.21),44,w,.482,target=f.p(0,.379,z+1.15))
def entrance():
    group(K+'11 Reception / doors')
    f=Face(11.761,82.612,pi)
    # Paired doors in the theatre / sports reception dividing screen.
    f.b(0,.022,5.435,4.263,.236,1.333,'weWalnut','Frieze')
    slats(f,4.247,4.559,6.107,.118,.071,'weWalnut','weTeak',.044)
    f.b(0,.224,5.041,3.066,.105,.568,'weWalnut','Theatre lettering')
    tone(f,'T H E A T R E',0,.282,5.056,.324,'weLetter')
    for i in (-1,1):
        glazed(f.offset(i*1.006),1.711,2.643,G,True,'weTeak')
        f.l(i*2.032,0,G,4.58,.163,.228,'weWalnut','Door side')
    f.b(0,.032,G+2.755,4.022,.15,.125,'weTeak','Head')
    f.b(0,-.681,G+.002,3.968,1.224,.004,'weCharcoal','Mat')
    for i in range(17):f.b(0,-1.221+i*.066,G+.006,3.911,.011,.003,'weWear','Scraper')
    group(K+'12 Stalls / curved gallery')
    # A stepped access sequence, after AccessAble. Each flight has its own finish.
    block('Reception',9.573,13.966,75.638,84.981,G-.223,G,'weStone')
    block('Arcade',8.712,13.966,75.631,75.724,G-.182,G,'weStone')
    block('Understage wall',9.559,9.705,75.497,84.965,G-.182,6.193,'lodgebrick')
    block('Lobby outer wall',13.828,13.969,56.515,82.704,G-.217,10.619,'weCream')
    block('Lobby ceiling',9.655,13.984,75.467,84.914,6.021,6.243,'weCream')
    block('Gallery soffit',8.733,13.838,62.633,75.517,U-.335,U-.171,'weCream')
    for j in range(7):
        y=75.534+j*1.154
        for x in (10.212,13.39):overhead(x,y,6.003,.069)
    for s in (-1,1):
        a=[];b=[]
        for i in range(13):
            y=75.615+i*.569
            x=(13.744-.0068*(y-79.218)**2 if s==1 else 9.723+.018*(y-78.883)**2)
            b.append((x,y))
            if i%2==1:a.append((x,y))
        for j,p in enumerate(zip(b,b[1:])):
            q,d=line(*p[::(-s)])
            q.l(0,0,G,6.038,d+.006,.096,'lodgebrick' if s<0 else 'weCream','Arcaded wall')
            q.b(0,.067,G+.059,d+.006,.057,.118,'weBronze','Trim')
            if s<0:
                q.b(0,.115,5.763,d+.009,.177,.163,'weTeak','Washing cove')
                q.b(0,.164,5.854,d+.009,.042,.014,'weGlow','Light strip')
            else:
                q.b(0,.132,G+1.144,d+.008,.21,.056,'weWalnut','Shelf')
                slats(q,d,G+.132,G+1.102,.055,.057,width=.036)
        for j,(x,y)in enumerate(a):
            q=Face(x,y,-s*pi/2)
            flyer(q,G+1.832,j+6*(s>0),.748,1.078,.117)
            if s>0 and j in (0,1,3,4):barstool(x-.446,y-.047,G)
        f=Face(13.777 if s>0 else 9.706,79,-s*pi/2)
        f.b(0,.456,5.888,6.756,.036,.049,'weCharcoal','Track')
        for i in range(6):
            u=(i-2.5)*1.126
            f.rod((u,.452,5.888),(u,.451,5.732),.018,'weWear')
            f.rod((u,.451,5.748),(u,.352,5.604),.054,'weNearBlack',10)
            f.rod((u,.352,5.604),(u,.348,5.596),.046,'weDay',10)
    # 7 × .14 m from the foyer. Central rail runs all the way to the first landing.
    staircase(11.245,75.647,0,G,S,5.065,.285,7,(-2.296,.188,2.286),'weCarpet','weBrass',base=G-.17)
    block('Stalls A–F',8.711,13.872,68.513,73.654,S-.242,S,'weCarpet')
    staircase(11.249,68.513,0,S,B,5.08,.28,3,(-2.277,.233),'weCarpet','weBrass',base=S-.24)
    block('Stalls G–J',8.715,13.859,65.475,67.674,B-.242,B,'weCarpet')
    staircase(11.239,65.482,0,B,M,5.061,.275,6,(-2.256,.218,2.397),'weCarpet','weBrass',base=B-.246)
    block('Stalls K–N',8.701,13.865,56.543,63.834,M-.242,M,'weCarpet')
    # Cover transition at the door thresholds.
    for y,z,cap in [(69.521,S,'A  –  F'),(66.965,B,'G  –  J'),(62.162,M,'K  –  N'),(68.854,U,'SLIPS')]:
        f=Face(8.799,y,pi/2)
        f.b(0,.052,z+.002,1.361,.355,.008,'weBrass','Threshold')
        plaque(f,0,.014,z+2.462,1.278,.214,'S T A L L S    /    '+cap if cap!='SLIPS' else 'C I R C L E',.092,'weWalnut','weLetter')
        for k in (-1,1):
            f.b(k*.762,.041,z+1.144,.087,.111,2.315,'weTeak','Door lining')
        area('Exit side fill',f.p(.011,.858,z+2.104),34,1.051,.769,target=f.p(0,-.582,z+.924))
    group(K+'13 Stalls / bar and interval')
    bar(Face(13.759,70.402,-pi/2),3.47,S,'STALLS')
    roundtable(13.203,72.936,S,1.027,.386)
    for y in (72.392,73.455):barstool(12.979,y,S)
    # Second stalls counter for snacks on the middle landing, with glass blocks.
    q=Face(13.784,66.579,-pi/2)
    for i in range(7):
        for j in range(6):
            q.b((i-3)*.295,.053,B+1.387+j*.238,.277,.094,.221,'weGlass','Glass brick')
            q.b((i-3)*.295,.109,B+1.417+j*.238,.186,.01,.116,'weFog','Diffuse reflection')
    q.b(0,.102,B+2.569,2.041,.083,.264,'weEspresso','Counter head')
    tone(q,'S I D E   B A R',0,.149,B+2.575,.121,'weLetter')
    q.b(0,.778,B+.493,1.818,.448,.974,'weWalnut','Side counter')
    q.b(0,.792,B+.985,1.883,.532,.049,'weCharcoal','Side counter')
    slats(q,1.822,B+.056,B+.961,1.022,.055,'weWalnut','weCedar',.036)
    monitor(q,.496,.802,B+1.014,.316)
    bottles(q,-.377,.707,B+1.011,.792,7)
    for j in range(7):
        u= -.739+j*.132
        q.b(u,.951,B+1.057,.121,.103,.084,('weRuby','weGolden','weIndigo')[j%3],'Packets')
        q.b(u,1.009,B+1.058,.08,.008,.019,'weCream','Snacks')
    area('Side bar',(12.633,66.621,6.39),37,1.877,.729)
    for y in (65.79,68.619,73.936):
        for x in (9.859,12.805):overhead(x,y,U-.338)
    for x,y,z,p in ((11.931,79.992,5.845,201),(11.411,76.681,5.746,185),(11.101,71.53,6.457,217),(11.32,66.224,6.402,131),(11.623,63.443,6.398,89)):
        area('Stalls • brass and timber',(x,y,z),p,3.055,3.452,color=(1,.875,.794))
def rising():
    group(K+'14 Stair / return to circle')
    # Two straight flights and one continuous brass-rail well.
    mid=(M+U)*.5
    staircase(10.006,61.251,0,M,mid,2.312,.281,8,(-1.012,1.009),'weCarpet','weBrass',base=M-.124)
    block('Half landing',8.773,13.835,56.534,59.004,mid-.246,mid,'weCarpet')
    staircase(12.535,59.003,pi,mid,U,2.451,.281,8,(-1.05,1.081),'weCarpet','weBrass',base=mid-.124)
    block('Stair spine',11.173,11.308,59.013,61.254,M-.013,U+.69,'weTeak')
    block('Returning bulkhead',11.311,13.793,59.581,61.324,M-.038,mid+.176,'weEspresso')
    block('Stair wall',8.699,13.988,56.439,56.711,M-.149,10.711,'weCream')
    for j in range(4):flyer(Face(9.475+j*1.203,56.732,pi),mid+1.724,9-j,.765,1.133)
    for i in range(16):
        for j in range(6):
            box('Glass brick',(13.796,57.266+i*.316,mid+.258+j*.321),(.047,.302,.304),'weGlass')
    block('Upper landing',11.17,13.94,61.246,62.644,U-.195,U,'weCarpet')
    balustrade((11.182,61.293),(11.182,62.581),U,U,1.,'weBrass')
    balustrade((8.993,62.633),(11.191,62.633),U,U,1.,'weBrass')
    block('Circle level',8.717,13.957,62.631,75.431,U-.189,U,'weCarpet')
    block('Ceiling',8.721,13.948,56.532,75.495,10.533,10.731,'weCream')
    block('End wall',8.72,13.937,75.302,75.481,U,10.543,'weCream')
    group(K+'15 Circle / red banquette and art')
    bar(Face(13.751,65.277,-pi/2),3.651,U,'CIRCLE',True)
    f=Face(13.764,71.417,-pi/2)
    f.b(0,.292,U+.231,5.623,.557,.462,'weNearBlack','Plinth')
    f.b(0,.441,U+.461,5.665,.62,.161,'weCherry','Bench',.036)
    f.b(0,.159,U+1.056,5.694,.274,1.121,'weRuby','Tufted back',.059)
    for i in range(28):
        for j in range(5):
            u=(i-13.5)*.196+.092*(j%2);h=U+.633+.211*j
            boss(f,u,.299,h,.024,.013,'weBurgundy',8)
            for s in (-1,1):
                f.rod((u-.073,.296,h+s*.068),(u+.073,.296,h-s*.068),.004,'weRose',4)
    for j in range(6):flyer(f.offset((j-2.5)*.957),U+2.21,j+3,.578,.809)
    for j in range(5):flyer(Face(8.793,63.38+j*.934,pi/2),U+1.711,4-j,.657,.961)
    for j in range(3):
        y=69.676+1.731*j
        roundtable(12.494,y,U,.713,.386)
        cup(Face(12.494,y),.216,.063,U+.714)
    q=Face(11.335,75.274)
    q.b(0,.06,U+.067,5.074,.087,.134,'weBronze','Trim')
    for i in range(3):flyer(q.offset(-1.29+i*1.287),U+1.707,6-i,.932,1.369)
    for a in (-1,1):walllight(q,2.163*a,.021,U+1.766)
    for j in range(4):
        v=68.613+j*1.894
        for x,s in ((9.276,-1),(13.076,1)):
            beam('Gallery track',(x,v,U+3.476),(x,v+1.912,U+3.476),.011,'weWear')
            beam('Hanger',(x,v,U+3.476),(x,v,U+3.33),.013,'weBronze')
            beam('Projector',(x,v,U+3.33),(x+.092*s,v,U+3.179),.059,'weCharcoal',9)
            beam('Lens',(x+.092*s,v,U+3.179),(x+.096*s,v,U+3.172),.044,'weLetter',9)
    for x in (9.477,13.096):
        for i in range(9):overhead(x,57.869+i*1.995,10.511)
    for y in (58.681,62.25,66.185,69.885,73.831):
        area('Circle lounge',(11.352,y,10.407),204 if y>60 else 278,3.031,3.437,color=(1,.905,.843))
def views():
    approach=stallspath+[(9.944,69.806,S),(9.63,69.571,S),(9.041,69.521,S),(8.197,69.521,S),(7.584,69.426,S)]
    # House right. Stop on the landing shared by the lift stair and the stage.
    approach+=[(7.256,69.317,S),(7.097,69.441,S),(6.958,70.102,2.627),(6.933,70.981,2.477),
               (6.912,71.463,A),(6.874,71.696,A)]
    ROUTES['Bloomsbury Theatre · Gordon Street to stalls']=points(front+approach)
    tobar=stallspath+[(10.212,68.688,S),(10.213,68.376,S+.157),(10.218,67.776,B),
                     (10.205,65.628,B),(10.158,65.345,B+.149),(10.109,63.906,M),(10.084,62.785,M)]
    circle=tobar[2:]+[(10.076,61.415,M),(10.062,61.112,M+.174),(10.044,59.093,(M+U)*.5),
            (10.072,58.611,(M+U)*.5),(10.242,58.19,(M+U)*.5),(10.682,57.941,(M+U)*.5),
            (11.117,57.92,(M+U)*.5),(11.779,57.93,(M+U)*.5),(12.239,58.161,(M+U)*.5),
            (12.459,58.455,(M+U)*.5),(12.537,58.841,(M+U)*.5),(12.552,59.143,(M+U)*.5+.174),
            (12.552,61.111,U),(12.531,61.821,U),(12.436,62.469,U),(12.084,62.963,U),
            (11.426,63.421,U),(10.992,63.884,U),(10.766,64.762,U),(10.689,67.641,U),
            (10.477,68.237,U),(10.115,68.648,U),(9.746,68.803,U),(9.194,68.869,U),
            (8.416,68.885,U),(7.231,68.763,U),(7.046,68.461,U),(6.932,68.009,U),
            (6.87,67.21,U),(6.72,66.887,U),(6.515,66.672,U),(6.171,66.481,U)]
    circle+=[(X+u,64.737+.026*u*u,U)for u in (7.794,7.413,6.75,5.33,4.22,2.553,1.131,0)]
    ROUTES['Bloomsbury Theatre · Foyer to circle']=points(circle)
    camera(1310,'Interval • gallery of playbills',(11.753,81.763,G+1.613),(10.754,75.966,G+1.676),18.7)
    camera(1311,'Interval • stalls bar',(9.843,72.162,S+1.659),(13.193,69.936,S+1.393),19.3)
    camera(1312,'Interval • the rise to circle',(12.066,57.684,midlevel()),(12.567,61.511,U+1.071),17.7)
    camera(1313,'Interval • the circle lounge',(10.443,67.536,U+1.546),(12.627,71.346,U+1.294),21)
    camera(1314,'Interval • circle bar',(10.734,68.287,U+1.613),(12.942,65.219,U+1.449),20)
def midlevel():return (M+U)/2+1.672
def build():
    entrance();rising();views()
