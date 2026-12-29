"""London reception, games lounge, lower refectory and connected stair."""
from ramsay_parts import *
D=PRE+'02 London rooms / '
def library(f,w,z,h=2.09):
    r=Random(1991)
    f.b(0,-.142,z+h*.5,w,.292,h,'oakMid','Cabinet back')
    for k in (-1,1):f.b(k*(w-.041)/2,.118,z+h*.5,.049,.283,h,'oakLight','Bookcase')
    for j in range(6):
        b=z+.053+j*(h-.114)/5
        f.b(0,.113,b,w,.286,.044,'oakLight','Shelf')
        if j>=5:break
        u=-w/2+.066
        while u<w/2-.113:
            d=r.uniform(.018,.056);m=r.choice(('rhBottle','gCanvas','gOxford','rhDark','rhOcean','gIvory','rhCoral','rhAmber','stockGold'))
            H0=r.uniform(.207,.326);t=r.uniform(.18,.277)
            f.b(u+d/2,t-.094,b+.022+H0/2,d,.197,H0,m,'Binding')
            if r.random()<.668:f.b(u+d/2,t+.006,b+.157,d*.832,.008,.022,'gCanvas','Shelfmark')
            u+=d+.003
def booth(f,w,z,back='rhDusk',seat='rhLime',high=1.342):
    f.b(0,0,z+.178,w,.711,.327,back,'Sofa',.072)
    f.b(0,.069,z+.394,w-.052,.623,.169,seat,'Seat',.077)
    f.b(0,-.281,z+high/2,w,.174,high,back,'Upholstery',.053)
    for j in (-1,1):
        f.b(j*(w-.087)/2,.037,z+high/2,.162,.708,high,back,'Side',.072)
        f.b(j*(w-.185)/2,.238,z+.708,.064,.095,.343,'ironInk','Table')
        cyl('Swivel table',f.p(j*(w-.147)/2,.348,z+.892),.152,.037,'wallIvory',13)
def doors(f,w,z,h,caption,m='rhGrit',ink='oakEspresso'):
    for i in (-1,1):
        f.b(i*(w/2+.031),0,z+h*.5,.069,.169,h+.038,ink,'Frame')
        g=f.offset(i*(w/2-.053),-.081,i*H)
        a=-i*w*.232
        g.b(a,0,z+h*.5,w*.464,.059,h-.043,m,'Door')
        grid(g.offset(a),.236,1.167,z+1.347,.062,1,1,ink,'windowDorm',.028,.025,.023)
        barrel(g,a*1.822,.057,z+1.056,.063,.324)
        g.b(a,.037,z+.113,w*.449,.021,.183,'brushedMetal','Kick plate')
    f.b(0,0,z+h+.042,w+.144,.164,.087,ink,'Frame')
    plaque(f,0,.037,z+h+.193,w-.018,.224,caption,.102,'sash','rhInk')
def reception():
    group(D+'Foyer and reception')
    # A single continuous floor around a dog-leg stairwell.
    sl(-23.474,-16.535,-.004,10.367,G-.248,G,'rhMist')
    sl(-13.078,-11.682,-.006,10.367,G-.248,G,'rhMist')
    sl(-16.541,-13.063,-.017,5.699,G-.244,G,'rhMist')
    sl(-11.687,-6.672,5.417,10.414,G-.211,G,'rhMist')
    sl(-11.719,-6.678,0,5.437,G-.217,G,'rhMist')
    sl(-23.454,-6.529,-.003,10.409,3.914,F-.144,'wallIvory','Acoustic ceiling')
    sl(-23.475,-6.53,.005,.334,-.29,G-.213,'stoneMaple','Foundation')
    sl(-23.019,-2.673,10.348,14.216,G-.387,G,'rhSand','Raised court edge')
    # The lower void itself must remain open through the raised foundation.
    f=face(-8.204,10.397,pi)
    glazed(f,1.714,2.229,G,True,'sash')
    for i in (-1,1):
        g=f.offset(i*1.193)
        grid(g,.558,2.271,G+1.139,.031,1,2,'sash','clearPane',.078)
    grid(f,2.948,.522,G+2.557,.063,3,1,'sash','clearPane')
    sl(-9.849,-6.658,10.217,10.488,3.72,4.243)
    sl(-11.983,-9.658,10.169,10.387,G,3.997,'stockMaple')
    sl(-6.815,-6.657,0,10.436,G,4.084)
    sl(-12.091,-11.739,.116,5.646,G,3.963)
    # Pass door between the lounge and reception.
    sl(-12.069,-11.788,5.548,6.804,G,3.959)
    sl(-12.057,-11.809,8.408,10.373,G,3.927)
    sl(-12.042,-11.713,6.712,8.458,G+2.196,3.978)
    doors(face(-11.748,7.604,H),1.602,G,2.178,'Common Room')
    # Traditional varnished service counter to the right of the foyer.
    p=face(-9.742,5.683,pi)
    p.b(0,0,G+.435,3.534,.163,.857,'wallIvory','Service wall')
    p.b(0,.138,G+.954,3.544,.451,.198,'oakEspresso','Timber counter',.009)
    p.b(0,.166,G+1.079,3.565,.478,.062,'oakMid','Top',.006)
    grid(p,3.372,1.398,G+1.771,.028,4,1,'oakCoffee','clearPane',.082,.087,.096)
    for s in (-1,1):p.b(1.756*s,.001,G+1.481,.169,.248,2.932,'oakEspresso','Post')
    p.b(0,0,G+2.731,3.652,.172,.563,'oakMid','Head')
    plaque(p,.013,.138,G+2.693,1.711,.243,'Reception',.12,'gCanvas','rhBlue')
    for x,m in [(-1.172,'rhCoral'),(-.641,'rhAmber'),(1.183,'rhOcean')]:
        p.b(x,.157,G+2.012,.277,.015,.408,'wallIvory','Poster')
        p.b(x,.168,G+2.073,.228,.012,.197,m,'Graphic')
        for j in range(4):p.b(x,.179,G+1.947-j*.024,.23,.006,.005,'rhDark','Type')
    monitor(p,.514,-.343,G+.879,.434)
    p.b(0,-.503,G+.864,3.693,.881,.083,'engBirch','Counter')
    # Low return separating the reception booth from the stairwell.
    sl(-11.697,-8.139,4.493,4.728,G,G+.889,'rhWhite')
    sl(-11.686,-8.122,4.485,4.752,G+.87,G+.954,'oakMid')
    p=face(-7.351,3.076,-H)
    booth(p,2.317,G)
    booth(face(-7.474,1.253,pi),1.208,G)
    f=face(-11.269,9.813)
    plaque_board(f,.181,.021,G+1.535,1.115,.969)
    f.b(.12,.161,G+.413,.958,.392,.817,'rhMagenta','Display stand')
    tone(f,'UCL',.134,.363,G+.585,.154,'gCanvas')
    for j in range(5):
        f.b(j*.157-.192,.152,G+.834,.112,.253,.046,'gCanvas','Leaflet')
    # Retractable queue posts by the reception.
    for i in range(2):
        q=(-9.31,6.28+1.391*i)
        cyl('Base',pos(*q,G+.031),.187,.044,'ironInk',11)
        cyl('Post',pos(*q,G+.478),.029,.869,'ironInk',8)
        cyl('Cap',pos(*q,G+.947),.046,.118,'ironInk',9)
    sl(-9.321,-9.299,6.282,7.658,G+.916,G+.959,'rhDark')
    lights(-11.753,-6.738,5.738,10.318,3.915,2,3,.431,.441,148)
    lamp(-7.586,2.642,3.75,84,1.035,3.022)
    shot(745,'Ramsay Hall • reception',(-7.307,9.874,2.561),(-9.602,5.716,2.408),18.4)
def lounge():
    group(D+'Maple Street • common room')
    sl(-23.542,-23.19,.073,10.342,G,3.944)
    sl(-23.524,-12.057,10.219,10.381,G,1.856,'stockMaple')
    sl(-23.512,-12.057,10.228,10.383,3.54,4.012,'stockMaple')
    for j in range(4):
        u=-21.912+j*2.793
        grid(face(u,10.312,pi),2.829,1.732,2.686,.018,3,2,'sash','windowGrey' if j in (2,3) else 'clearPane')
    # Richly coloured sofas and tables. Geometric wall print.
    p=face(-22.859,5.219,H)
    p.b(0,0,2.491,5.066,.096,2.054,'rhDusk','Mural')
    for i in range(14):
        x=(i-6.5)*.343
        p.poly([(x-.171,1.489),(x-.171,2.127+.381*sin(i)),(x+.169,2.297+.531*cos(i)),(x+.169,1.484)],.051,.074,('rhMagenta','rhLime','rhAmber','rhSky')[i%4],'Print')
    p.b(0,.176,2.454,1.953,.112,1.137,'ironInk','Screen')
    p.b(0,.241,2.454,1.887,.032,1.068,'windowTeal','TV')
    for j in range(2):
        u=-19.501+j*4.006
        booth(face(u,.922,pi),2.613,G,'rhDusk' if not j else 'rhCoral','rhLime' if not j else 'rhOcean',1.126)
        booth(face(u,3.723),2.618,G,'rhBottle','rhMist',1.069)
        cyl('Table base',pos(u,2.325,G+.087),.293,.076,'ironInk',13)
        cyl('Pedestal',pos(u,2.325,G+.247),.026,.443,'iron',8)
        cyl('Round table',pos(u,2.325,G+.473),.481,.053,'oakLight',22)
        for i in range(3):P.b(u-.124,-2.42,G+.513+.011*i,.26,.196,.012,('gSun','gCanvas','gFern')[i],'Magazine')
    for u,v in ((-22.389,.981),(-12.912,1.086),(-22.117,9.275)):
        snap(face(u,v),'RH • barrel',0,0,G)
    # Billiard table, four cushions, pockets, cues, and a rack of balls.
    q=face(-18.924,7.546)
    for s in (-1,1):
        for t in (-1,1):
            q.b(s*.966,t*.431,G+.352,.164,.156,.69,'oakEspresso','Leg')
            cyl('Brass ferrule',q.p(s*.966,t*.431,G+.069),.116,.123,'brass',12)
    q.b(0,0,G+.63,2.479,1.373,.346,'oakCoffee','Carcase',.032)
    q.b(0,0,G+.808,2.282,1.154,.027,'rhTeal','Baize')
    for s in (-1,1):
        q.b(s*1.178,0,G+.849,.143,1.338,.101,'oakBoardA','Cushion')
        q.b(0,s*.621,G+.849,2.416,.125,.101,'oakBoardA','Cushion')
        for x in (-1.113,0,1.113):cyl('Pocket',q.p(x,s*.563,G+.889),.061,.043,'ironInk',11)
    for j in range(5):
        for i in range(j+1):
            sphere('Ball',q.p(.309+j*.053,(i-j/2)*.064,G+.853),.031,('gSun','gScarlet','rhBlue','gCanvas','ironInk')[(j+i)%5],7,4)
    sphere('Cue ball',q.p(-.484,.129,G+.853),.031,'sash',8,5)
    for i in (0,1):q.rod((-1.09,-.648+i*.041,G+.91),(.418,-.616+i*.041,G+.91),.014,'oakLight',7,.008)
    # Upright games console.
    f=face(-12.518,9.727)
    f.b(0,0,G+.887,.796,.756,1.756,'rhBlue','Console')
    f.b(0,.381,G+1.267,.684,.072,.627,'ironInk','Bezel')
    f.b(0,.421,G+1.281,.631,.028,.541,'screenBlue','Display')
    for i in range(6):
        f.b(.087*i-.221,.446,G+1.184+.098*sin(i),.053,.018,.059,('gSun','rhCoral')[i%2],'Graphic')
    f.b(0,.449,G+.816,.792,.344,.151,'rhAmber','Control shelf')
    for j in (-1,1):sphere('Stock',f.p(.178*j,.49,G+.958),.047,'rhCoral',8,5)
    tone(f,'PLAY',0,.413,G+1.669,.102,'gCanvas')
    lights(-22.639,-12.297,.218,9.969,3.917,3,4,.791,.277,224)
    lamp(-17.34,.51,2.732,243,7.541,1.127,(-18.444,3.16,1.439),(.811,.92,1))
    shot(746,'London • the games room',(-12.994,4.648,2.544),(-19.193,5.054,2.006),17.9)


def refectory():
    group(D+'Stairs to the lower ground')
    a=-13.927;b=-15.655;v=5.711;d=.299;n=11;t=v+d*n
    z=(G+B)/2
    p=face(a,t,pi)
    q=face(b,v)
    for f,h in ((p,z),(q,B)):
        tread(f,1.658,1.874,h,n,d,'lead','rhSand')
        rails(f,1.641,1.874,h,n,d)
    sl(-16.558,-13.035,t-.006,10.297,z-.26,z,'rhSand')
    sl(-16.589,-13.021,10.143,10.336,B-.161,G+1.022,'wallIvory')
    sl(-16.667,-16.511,5.592,10.211,B,G+.87)
    sl(-13.121,-12.926,5.702,10.242,B,G+.88)
    sl(-16.487,-15.002,5.631,5.728,B+2.986,G+.862)
    for u in (-16.629,-13.046):
        P.b(u,-7.968,G+.938,.188,4.594,.118,'oakMid','Stair cap')
    P.b(-15.766,-5.703,G+.925,1.658,.167,.129,'oakMid','Cap')
    rail(face(-14.829,7.428,H),3.356,0,1.925,0,'rhGalv')
    # The mid-strip is filled to block views underneath either flight.
    sl(-14.834,-14.763,5.718,8.968,B,G-.117)
    plaque(face(-15.779,5.588),0,0,G+.551,1.113,.396,'Dining Room',.111,'rhDark','gCanvas','Lower ground')
    lamp(-14.717,8.511,2.966,51,1.792,1.917)
    walllight(face(-16.467,8.413,H),0,.036,.011)
    lamp(-15.58,7.079,.423,48,1.112,1.969)
    group(D+'Refectory • lower ground')
    sl(-23.546,-7.633,.472,10.414,B-.21,B,'rhSand')
    sl(-23.549,-23.37,.401,10.419,B,.841)
    sl(-7.779,-7.608,.408,10.393,B,.883)
    sl(-23.467,-7.731,.407,.585,B,.856)
    sl(-23.478,-7.724,10.219,10.376,B,.79)
    sl(-23.44,-16.591,.544,10.301,.313,.469)
    sl(-12.996,-7.73,.547,10.311,.313,.469)
    sl(-16.685,-12.934,.548,5.679,.314,.488)
    for f,w in ((face(-15.557,.624,pi),15.621),(face(-23.27,5.312,H),9.422),(face(-7.876,5.312,-H),9.534)):
        f.b(0,.03,B+.541,w,.094,1.08,'oakMid','Wainscot')
        for j in range(round(w/.151)):f.b(w*((j+.5)/round(w/.151)-.5),.086,B+.537,.011,.011,1.071,'oakCoffee','Joint')
        f.b(0,.109,B+1.107,w,.12,.048,'oakLight','Chair rail')
    for j in range(6):
        p=face(-22.073+2.578*j,.687,pi)
        grid(p,2.171,.676,B+2.481,.088,4,1,'rhWhite','glowKitchen')
        p.b(0,.161,B+2.087,2.278,.314,.111,'oakLight','Sill')
    for x in (-18.122,-11.111):
        for v0 in (3.987,8.502):
            cyl('Exposed column',pos(x,v0,B+1.593),.184,3.197,'wallIvory',14)
            cyl('Kick plate',pos(x,v0,B+.086),.193,.16,'rhSteel',14)
    for j,(u,y,m) in enumerate([(-19.467,2.095,'rhAmber'),(-19.467,4.346,'rhOcean'),(-19.467,6.928,'rhCoral'),(-19.467,8.992,'rhBottle'),(-13.732,2.176,'rhOcean'),(-10.432,2.176,'rhAmber'),(-11.008,5.116,'rhBottle')]):
        p=face(u,y)
        for s in (-1,1):
            snap(p,'RH • desk',s*.668,0,B)
            for i in (-1,1):
                q=p.offset(s*.668,s*.608 if i<0 else -s*.608,pi if (s>0)==(i<0) else 0)
                for a in (-1,1):snap(q,'RH • chair '+m,a*.326,0,B)
            cyl('Glass jug',p.p(s*.871,0,B+.846),.044,.166,'rhSteel',11)
            for i in (-1,1):cyl('Napkin ring',p.p(s*.66,i*.207,B+.794),.114,.021,'wallIvory',13)
    # Hot plates, service counter and tray shelf.
    p=face(-8.729,7.864,-H)
    for j in range(3):
        q=p.offset((j-1)*1.28)
        q.b(0,0,B+.466,1.274,.883,.931,'oakMid','Serving island')
        q.b(0,0,B+.967,1.28,.952,.076,'rhGalv','Inset worktop')
        q.b(0,.381,B+1.321,1.274,.028,.709,'clearPane','Glass screen')
        q.b(.608,.37,B+1.322,.057,.059,.762,'rhSteel','Upright')
        q.b(0,0,B+1.721,1.28,.836,.093,'brushedMetal','Canopy')
        q.b(0,.132,B+1.658,1.196,.068,.013,'opalWarm','Warmer')
        for a in (-1,0,1):
            q.b(a*.39,0,B+1.042,.357,.657,.074,'rhDark','Pan')
            q.b(a*.39,0,B+1.086,.314,.573,.039,('rhAmber','rhMoss','gScarlet')[a+1],'Fill')
    lights(-22.879,-16.817,.832,9.913,.311,2,4,1.214,.212,172)
    lights(-12.738,-7.909,.738,9.914,.311,2,3,1.216,.227,191)
    lights(-16.259,-13.017,.732,5.287,.31,1,2,1.241,.239,119)
    p=face(-16.713,8.052,-H)
    plaque(p,0,.031,B+1.978,2.349,.414,'THE   REFECTORY',.174,'rhBottle')
    shot(747,'Ramsay Hall • refectory',(-16.962,2.431,B+1.697),(-20.172,5.932,B+1.233),17.1)
    shot(748,'Ramsay Hall • lower ground',(-12.482,7.821,B+1.682),(-10.418,4.943,B+1.309),18.01)
def arrival():
    return [(-4.784,-3.334,.017),(-4.832,-1.921,.023),(-4.899,-1.668,.101),(-4.865,-.075,G),(-4.829,1.058,G),(-4.811,9.643,G),(-4.933,10.897,G),(-5.399,11.549,G),(-6.411,11.953,G)]
def paths():
    st=arrival()+[(-7.574,11.968,G),(-8.013,11.913,G),(-8.179,11.604,G),(-8.189,10.362,G),(-8.173,8.666,G),(-8.311,8.166,G)]
    route('20 Maple Street • steps to the reception desk',pts(st+[(-8.491,7.066,G)]))
    g=st+[(-8.584,7.98,G),(-8.769,8.175,G),(-9.127,8.362,G),(-9.647,8.306,G),(-10.381,7.771,G),(-11.316,7.608,G),(-12.328,7.59,G),(-12.483,7.285,G),(-12.497,6.462,G),(-12.516,5.282,G),(-13.147,4.943,G)]
    route('London Block • reception to the games room',pts(g+[(-14.789,4.845,G),(-19.931,4.83,G),(-20.627,5.152,G)]))
    z=(B+G)/2
    route('Ramsay Hall • down to the dining hall',pts([(-8.181,8.377,G)]+g[len(st):]+[(-13.553,4.877,G),(-13.846,5.054,G),(-13.941,5.696,G),(-13.932,8.997,z),(-14.029,9.442,z),(-14.311,9.553,z),(-15.357,9.563,z),(-15.543,9.418,z),(-15.659,8.993,z),(-15.651,5.703,B),(-15.862,4.716,B),(-16.431,4.512,B),(-17.154,4.314,B)]))
def build():reception();lounge();refectory();paths()

