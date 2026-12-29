"""Institute of the Americas. Nineteenth-century interiors interpreted from public evidence.
The two houses have a transverse link. The seminar fit-out is representative only.
"""
from squares_houses import *
A,W51=axes(N51);B,W50=axes(N50)
D=12.617
Y=7.161
RISE=H[1]-H[0]
def lounge(f,x,y,a=0):
    f=f.sub(x,y,0,a)
    for i in(-1,1):
        for j in(-1,1):f.b(.282*i,.236*j,.152,.061,.062,.303,'oakDark','Leg')
        f.b(.314*i,.014,.493,.107,.612,.411,'qsFelt','Arm',r=.029)
    f.b(0,0,.351,.613,.626,.218,'qsFelt','Cushion',r=.05)
    f.b(0,.246,.593,.554,.144,.548,'qsFelt','Backrest',r=.043)
def fireplace(q):
    q.b(0,.094,1.899,1.809,.374,3.816,'qsWarm','Breast')
    q.b(0,-.128,.574,1.413,.124,1.149,'sqSlate','Fireback')
    q.b(0,-.246,.04,1.739,.638,.084,'qsLead','Hearth')
    for k in(-1,1):
        q.b(.664*k,-.252,.631,.253,.281,1.253,'qsLime','Jamb')
        for j in range(5):q.b(.664*k+(j-2)*.036,-.398,.567,.024,.023,1.059,'qsSand','Fluting')
    for z,w in((1.11,1.507),(1.23,1.648),(1.305,1.741)):
        q.b(0,-.251,z,w,.329,.108,'qsLight'if z<1.3 else 'qsLime','Mantel')
    for j in range(5):q.b(0,-.251,.134+j*.083,.914,.047,.026,'qsInk','Grate')
    poster(q,0,-.128,2.216,1.317,1.078,'qsGrape','',seed=4)
def cornice(q,x,X,y,v,h):
    for k,(u,z,s,m)in enumerate(((.144,h-.047,.094,'qsLight'),(.117,h-.124,.076,'qsLight'),(.065,h-.216,.087,'qsBook'),
                                   (.044,h-.286,.064,'qsLight'),(.026,2.36,.051,'qsLight'),(.034,.089,.178,'qsWhite'))):
        for a in(x,X):q.b(a,(y+v)/2,z,2*u,v-y,s,m,'Moulding')
        for b in(y,v):q.b((x+X)/2,b,z,X-x,2*u,s,m,'Moulding')
def pendant(f,x,y,h,r=.31):
    f.c(x,y,h-.035,.418,.074,'qsWhite','Ceiling rose',24)
    f.c(x,y,h-.11,.263,.078,'qsLight','Plasterwork',20)
    f.c(x,y,h-.435,.021,.746,'qsGold','Stem',8)
    f.c(x,y,h-.759,.13,.101,'qsGold','Head',10)
    f.c(x,y,h-.91,r,.231,'opalWarm','Opal globe',20,r*.517)
    f.c(x,y,h-1.076,r*.466,.093,'opalWarm','Lower light',20,r)
    f.light('Opal pendant',(x,y,h-1.197),94.,1.428,1.428)
def open_door(q,x,y,w,flipped=False):
    p=q.sub(x,y)
    for i in(-1,1):p.b(i*(w*.5+.044),0,1.132,.11,.251,2.271,'qsLight','Architrave')
    p.b(0.,0,2.248,w+.193,.254,.132,'qsLight','Head')
    a=p.sub(-.5*w,0.,0.,-pi/2 if flipped else pi/2)
    panel(a,w*.5,0,.024,w-.023,2.162,'oakMid','Door')
def link(f,level):
    h=H[level+1]-H[level]-.277;w=W50
    q=f.sub(z=H[level])
    q.b(w/2,D/2,-.138,w,D,.276,'qsFelt'if level else'qsRug','Floor')
    q.b(w/2,D/2,h+.033,w,D,.066,'qsLight','Ceiling')
    q.b(.106,D/2,h/2,.212,D,h,'qsWarm','Party wall')
    q.b(w/2,D-.111,h/2,w,.222,h,'qsWarm','Back wall')
    for p,X in[(.022,4.964),(6.082,w)]:block(q,p,X,5.631,5.786,0,h,'qsWarm','Partition')
    block(q,4.964,6.082,5.631,5.786,2.21,h,'qsWarm','Head')
    q.b(w/2,7.718,h/2,w,.212,h,'qsWarm','Partition')
    open_door(q,5.521,5.698,1.112,True)
    cornice(q,.211,w-.116,.329,5.653,h)
    for x in (1.651,4.501):pendant(q,x,2.816,h)
    for y in (.721,3.849):
        q.place('QS | stack 1',.414,y+.56,0,pi/2)
    for x in (1.116,2.179,3.242,4.305):
        q.place('QS | stack 3',x,5.392)
    table(q,3.141,2.629,3,0,2,False,True,'oakLight',.891,False,True)
    lounge(q,6.7,1.39,-.87)
    fireplace(q.sub(.323,2.807,0,pi/2))
    q.light('Link',(4.326,6.842,h-.241),113,4.48,1.27)
    poster(q,4.917,7.591,1.642,1.642,.883,'qsTeal','UCL',seed=21)
    directory(q,6.761,7.574,1.471,1.117,'GORDON SQUARE',['50     /     51','First floor' if level else 'Ground floor'])
    return q
def floors():
    g.group(K+'Gordon Square 50–51 / 01 · linked interiors')
    for i in range(2):
        link(B,i)
        t=A.sub(z=H[i]);h=H[i+1]-H[i]-.277
        pg=box(-.018,.001,W51,D)
        hole=box(.163,Y,2.695,Y+14*.248+1.747)
        if i:pg=pg.difference(hole)
        extrude(t,'Floor',pg,-.277,.0,'qsFelt' if i else 'oakMid')
        extrude(t,'Plaster ceiling',pg if i else pg.difference(hole),h,h+.036,'qsLight')
        if i:t.b(1.441,9.671,h+.017,2.607,5.272,.072,'qsWhite','Ceiling')
        t.b(W51-.107,D/2,h/2,.214,D,h,'qsWarm','Party wall')
        for y,v in[(0,6.108),(7.414,D)]:block(t,-.115,.164,y,v,0.,h,'qsWarm','Link wall')
        block(t,-.115,.164,6.108,7.414,2.374,h,'qsLight','Lintel')
        t.b(0,6.75,2.374,.351,1.46,.123,'qsLight','Head')
        for y in(6.113,7.414):t.b(0.,y,1.188,.349,.086,2.377,'qsWhite','Jamb')
        t.b(W51/2,D-.084,h/2,W51,.168,h,'qsWarm','Rear')
        t.b(2.749,9.937,h/2,.112,5.213,h,'qsLight','Stringer wall')
        t.b(4.899,7.409,h/2,4.349,.149,h,'qsWarm','Partition')
        panel(t,5.368,7.239,.03,1.018,2.12,'oakDark')
        t.b(5.367,7.184,1.591,.464,.024,.117,'qsNavy','Name')
        t.text('Institute of the Americas',5.367,7.163,1.592,.031,'qsLight')
        t.light('Cross passage',(2.573,6.675,h-.081),68.,4.675,1.171)
        if i:t.light('Stairwell',(1.378,9.573,h-.168),126.,1.633,3.82)
        for j in (0,2):
            x=W51*(j+.5)/3
            if not i and not j:continue
            t.b(x,.463,.384,1.559,.159,.454,'qsLight','Radiator')
            for k in range(17):t.b(x+(k-8)*.083,.559,.384,.049,.037,.423,'qsWhite','Fin')
    q=A.sub(1.428,Y,H[0])
    rise=stairs(q,RISE,14,1.263,.248,'oakMid','qsInk',False)
    for y in(0.,3.481):
        for x in(-1.203,.0,1.203):
            h=(0 if x<0 else RISE)if not y else RISE/2
            q.b(x,y,h+.509,.094,.094,1.037,'oakDark','Newel')
            q.bulb(x,y,h+1.097,.087,'oakMid','Ball',7)
    t=q.sub(z=RISE/2)
    for j in(-1,1):t.place('SQ | sash 1',j*.487,5.268,.771,scale=(.563,1.,1.092))
    t.b(0,5.177,1.311,.561,.052,.236,'qsNavy','Landing sign')
    t.text('1',0,5.141,1.312,.161,'qsWhite')
    q.text('107',1.176,4.278,RISE/2+1.339,.097,'qsInk',-pi/2)
    return [q.p(*a)for a in rise]
def reception():
    g.group(K+'Gordon Square 51 / 02 · reception')
    t=A.sub(z=H[0]);h=RISE-.277
    for a,b in[(.332,3.623),(4.671,5.759)]:block(t,2.197,2.324,a,b,0.,h,'qsWarm','Passage')
    block(t,2.197,2.324,3.623,4.671,2.265,h,'qsWarm','Lintel')
    open_door(t.sub(2.268,4.137,0,-pi/2),0.,0.,.985)
    t.b(4.654,5.723,h/2,4.893,.161,h,'qsWarm','Office wall')
    cornice(t,2.317,W51-.216,.339,5.643,h)
    cornice(t,.154,2.193,.341,5.625,h)
    pendant(t,1.277,2.133,h,.231)
    pendant(t,4.73,2.479,h)
    pendant(t,4.91,4.601,h,.237)
    t.b(1.205,1.566,.009,1.406,1.942,.012,'qsInk','Entrance mat')
    for i in range(23):t.b(1.208,.717+i*.078,.019,1.358,.027,.007,'qsLead','Mat rib')
    t.b(1.287,4.728,.008,1.441,4.329,.013,'qsGrape','Carpet')
    q=t.sub(.191,.341,0,pi/2)
    directory(q,1.417,0.,1.614,1.503,'51   GORDON SQUARE',['UCL Institute of the Americas','Reception     /     Ground floor','Seminars     /     First floor'])
    for i in range(3):poster(q,3.239+i*.781,0,1.538,.598,.879,('qsRug','qsWine','qsTeal')[i],('AMERICAS','SEMINARS','UCL')[i],'qsOrange',i)
    t.b(4.726,3.548,.496,.741,2.668,.991,'oakMid','Reception counter')
    t.b(4.742,3.573,1.012,.894,2.811,.074,'qsWhite','Work surface')
    t.b(4.429,3.491,1.636,.024,2.308,.972,'clearPane','Screen')
    for y in(2.342,4.638):t.b(4.43,y,1.602,.056,.054,1.067,'qsSilver','Frame')
    t.place('QS | terminal',4.866,3.863,1.047,pi/2);t.place('QS | seat 1',5.581,3.862,.0,-pi/2)
    for x in(2.947,3.832):lounge(t,x,1.217,pi)
    for x in(5.554,6.513):t.place('QS | stack 3',x,5.467)
    plant(t,6.338,1.237,.0,1.523)
    poster(t,3.316,5.631,1.684,1.244,1.182,'qsSky','AMERICAS',seed=12)
    t.shot(673,'Institute of the Americas • entrance hall',(1.32,1.157,1.596),(1.883,5.611,1.541),17)
    t.shot(674,'Gordon Square • reception',(3.107,4.206,1.587),(5.381,2.817,1.318),20)
def seminar():
    g.group(K+'Gordon Square 51 / 03 · seminar 105')
    t=A.sub(z=H[1]);h=H[2]-H[1]-.277
    for a,b in[(.132,1.521),(2.651,W51-.1)]:block(t,a,b,5.641,5.787,0,h,'qsWarm','Seminar wall')
    block(t,1.521,2.651,5.641,5.787,2.236,h,'qsWarm','Head')
    open_door(t,2.086,5.711,1.092,True)
    cornice(t,.168,W51-.221,.323,5.649,h)
    # Pronounced nineteenth-century coving with a suspended projector below.
    t.b(.712,5.833,1.629,.624,.071,.354,'qsNavy','Number')
    t.text('105',.712,5.877,1.628,.22,'qsWhite',pi)
    for x in(1.811,5.781):
        for y in(1.612,4.11):pendant(t,x,y,h,.241)
    wall=t.sub(.218,2.749,0,pi/2)
    wall.b(0,0,1.842,3.43,.109,2.074,'qsDark','Screen housing')
    wall.b(0,-.063,1.837,3.244,.048,1.864,'qsGlow','Board')
    wall.b(0,-.112,1.803,3.135,.022,1.671,'qsNavy','Projection')
    wall.text('UCL',.989,-.131,2.349,.214,'qsWhite')
    wall.text('INSTITUTE OF THE AMERICAS',-.084,-.131,1.979,.131,'qsWhite')
    wall.text('RESEARCH   SEMINAR',-.356,-.132,1.481,.137,'qsSky')
    for j in range(5):wall.b(-.687,-.129,1.769-j*.036,1.563,.01,.009,'qsBlue','Rule')
    t.b(3.669,2.896,h-.491,.034,.031,.981,'qsZinc','Projector mount')
    t.b(3.669,2.896,h-1.025,.422,.426,.163,'qsLight','Projector')
    t.rod((3.465,2.876,h-1.014),(3.375,2.876,h-1.014),.052,'qsInk','Lens',10)
    t.b(.893,4.691,.568,.638,.716,1.141,'oakMid','Lectern')
    t.b(.91,4.713,1.161,.792,.79,.087,'oakLight','Top')
    t.place('QS | papers',.918,4.682,1.206)
    for x in(2.286,3.818,5.341):
        table(t,x,2.291,3,pi/2,3,False,False,'oakLight',.86,False,True)
    table(t,4.003,4.991,3,pi,3,False,False,'oakLight',.847)
    fireplace(t.sub(W51-.439,2.726,0,-pi/2))
    for j in (0,1):poster(t,4.041+j*1.491,5.627,1.963,.966,1.152,('qsTeal','qsRed')[j],'',seed=36+j)
    plant(t,6.529,4.912,0,1.273)
    t.shot(675,'Gordon Square • seminar 105',(6.024,4.213,1.653),(2.36,2.632,1.653),19)
    t.shot(676,'In the first-floor windows',(1.041,.891,1.57),(4.527,3.287,1.382),17)
def routes(rise):
    start=[(144.134,176.726,-.054),(157.144,176.941,-.023),(175.983,177.223,-.037),(186.439,178.192,-.041),
        (189.316,179.657,-.04),(192.846,181.901,.038),(193.289,183.399,.084)]
    d=W51/6
    for y,z in [(-3.771,.094),(-3.504,.238),(-3.192,.397),(-2.836,.556),(-1.381,.556),(.443,.556),(2.907,.556),(5.591,.556)]:start.append(A.p(d,y,z))
    walk('Institute of the Americas • Gordon Square to room 105',start+rise+[A.p(x,y,H[1])for x,y in((2.031,6.132),(2.031,4.726),(2.533,4.39),(3.973,4.219),(5.213,4.223))])
    walk('Gordon Square • link to number 50',[A.p(x,y,H[0])for x,y in((d,.484),(d,4.306),(1.171,6.049),(.753,6.623),(-1.336,6.688),(-1.933,6.447),
        (-1.959,5.992),(-1.958,4.497),(-1.941,2.811))])
    for i,n,a,b,l in[
     (667,'Gordon Square • the STS terrace',(78.233,94.989,1.644),(92.411,86.322,6.897),16),
     (668,'Gordon Square • Philosophy and History of Art',(113.217,98.709,1.687),(106.118,86.923,6.188),17),
     (669,'Thomas Cubitt’s terrace',(121.317,172.919,1.74),(145.169,188.247,7.561),21),
     (670,'Gordon Square • the Bloomsbury plaques',(182.477,176.61,1.736),(195.416,188.244,6.063),16),
     (671,'51 Gordon Square • red doors',(192.472,180.538,1.549),(194.367,188.189,2.434),23),
     (672,'Through the fanlight',(191.749,183.728,1.787),(193.678,188.252,2.619),27),
     (677,'Woburn Square • Georgian sashes',(287.304,161.389,1.702),(276.347,174.981,6.429),19),
     (678,'Woburn Square • IOE side',(297.357,135.087,1.619),(305.921,121.806,6.191),18)]:camera(i,n,a,b,l)
def build():
    if not any(k[0]=='QS | seat 1'for k in g.DATA):library()
    rise=floors();reception();seminar();routes(rise)

