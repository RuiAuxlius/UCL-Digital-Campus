"""J R Brandon's church at Byng Place, with the adjoining Cloisters.
The silhouette comes from the EA height raster and the list description.
Church interior is out of scope here. The leaded glazing has a dark back.
"""
from squares_core import *
K='66 London squares / Church of Christ the King / '
EXCLUDE={40205768,557821196}
T=Frame(196.426,18.189,0,-.007)
M='sqBath';S='sqBathLight';D='sqBathOld';G='sqLapis';R='qsLead'
def mould(f,points,w,m,n='Moulding'):
    for a,b in zip(points,points[1:]):f.rod(a,b,w,m,n,7)
def ring(f,x,y,z,r,w,m,n=24):
    mould(f,[(x+r*sin(a*tau/n),y,z+r*cos(a*tau/n))for a in range(n+1)],w,m,'Stone ring' if m!=G else 'Leads')
def arch(r,h,c):
    # Two circular arcs meeting at an apex. Width 2 r, rise h.
    from math import sqrt
    d=(h*h-r*r)/(2*r)
    parts=[(max(0.,sqrt(max((r+d)**2-(h*i/c)**2,0))-d),h*i/c)for i in range(c+1)]
    return [(-x,z)for x,z in parts[:-1]]+parts[::-1]
def pointed(f,x,y,z,r,h,up,m=G,w=.136,n=8):
    pts=[(-r,0.)]+[(u,v+h)for u,v in arch(r,up,n)]+[(r,0.)]
    f.sub(x,y,z).section(pts,-.061,.015,m,'Recess')
    for offs,t,a,k in[(w*.04,-.119,w*.62,S),(w*1.073,-.079,w*.53,M)]:
        mould(f,[(x+u*(r+offs)/r,y+t,z+v*(h+up+offs)/(h+up))for u,v in pts],a,k)
    f.b(x,y-.085,z,2*r+w*3,.244,.109,S,'Sill')
    for j in(-1,1):
        f.c(x+j*(r+w*.567),y-.156,z+h,w*1.238,.143,D,'Springer',8,w*1.332)
        f.c(x+j*(r+w*.567),y-.128,z+.104,w*1.182,.169,D,'Base',8,w*.82)
def light(f,x,y,z,r,h,up,w=.147):
    pointed(f,x,y,z,r,h,up,w=w)
    for j in range(1,5):
        q=r*(j/2.5-1)
        f.b(x+q,y-.067,z+h*.512,.023,.016,h*1.024,'qsSteel','Lead')
    for j in range(1,11):
        f.b(x,y-.073,z+j*h/10,2*r,.021,.031,'qsSteel','Saddle bar')
def circle(f,x,y,z,r,m='sqLapis',rim=True):
    f.rod((x,y,z),(x,y-.089,z),r,m,'Oculus',32)
    if rim:
        ring(f,x,y-.106,z,r,.075,M)
        ring(f,x,y-.132,z,r*1.074,.067,S)
def wheel(f):
    circle(f,0,0,0,3.474)
    for r,w,m in[(3.71,.163,S),(3.483,.123,M),(3.211,.085,D),(.509,.093,S),(.318,.039,M),(2.842,.017,'qsGold')]:
        ring(f,0,-.193,0,r,w,m,52 if r>2 else 18)
    for i in range(12):
        a=i*pi/6;b=a+pi/12
        def p(x,z,y=-.214):return (x*cos(a)+z*sin(a),y,-x*sin(a)+z*cos(a))
        for k in (-1,1):
            mould(f,[p(k*u,z)for u,z in ((0,.531),(.18,.871),(.37,1.256),(.491,1.863),(.381,2.248),(.181,2.453),(0,2.516))],.058,S)
            f.rod(p(.07*k,.516),p(.022*k,2.448),.015,'qsGold','Lead',5)
        x,y,z=p(0,2.874)
        ring(f,x,y,z,.316,.065,M,12)
        f.rod((x,y+.067,z),(x,y+.012,z),.252,'sqWineGlass'if i%2 else'qsBlue','Colour',10)
        x,z=2.363*sin(b),2.363*cos(b)
        ring(f,x,-.224,z,.391,.074,S,12)
        for j in range(3):
            t=b+j*tau/3
            ring(f,x+.161*sin(t),-.211,z+.161*cos(t),.162,.024,'qsGold',8)
        f.rod((x*.983,-.187,z*.983),(x*1.354,-.187,z*1.354),.063,M,'Ray',6)
def spire(f,h,r):
    f.c(0,0,h*.5,r,h,M,'Octagonal pier',8)
    for v in(.131,.331,.89,1.):f.c(0,0,h*v,r*1.121,.143,D,'String',8,r*1.074)
    for j in range(8):
        q=f.sub(a=(j+.5)*pi/4)
        q.b(0,-r*.921,h+r*.763,.373*r,r*.035,1.131*r,D,'Blind niche')
        q.section([(-r*.409,h+r*.652),(0,h+r*1.661),(r*.409,h+r*.652)],-r*1.004,-r*.771,S,'Niche gable')
        q.c(.34*r,-.869*r,h+r*1.034,.138*r,2.084*r,S,'Spur',7,.009)
    f.c(0,0,h+r*.573,r*.932,r*1.146,M,'Spire base',8,r*.86)
    f.c(0,0,h+r*2.851,r*.942,r*4.212,S,'Pinnacle',8,.017)
    f.c(0,0,h+r*1.479,r*.856,.113,D,'Band',8)
    f.c(0,0,h+r*3.132,r*.472,.124,D,'Band',8)
    f.bulb(0.,0,h+r*4.968,r*.148,D,'Finial',8)
    f.c(.0,.0,h+5.228*r,.042,.56*r,'qsSteel','Ironwork',7)
def cross(f,x,z,r=.72):
    f.c(x,0,z+r*.52,.052,r*1.978,'qsLead','Cross',7);f.b(x,0,z+r*.832,1.237*r,.095,.113,'qsLead','Cross')
    for a,b in((-.64,.832),(.64,.832),(0,1.534)):f.bulb(x+a*r,0,z+b*r,.091,'qsSteel','Trefoil',6)
def window():
    with g.prototype('SQ | coupled'):
        q=Frame()
        pointed(q,0,0,.0,1.82,4.25,2.209,'sqDeepBath',.167)
        for k in(-1,1):light(q,.747*k,-.062,.137,.603,3.955,.976,.079)
        circle(q,0,-.061,5.367,.497)
        q.c(0,-.257,2.056,.088,4.17,S,'Colonnette',10)
    with g.prototype('SQ | lancet'):
        light(Frame(),0,0,0,.827,5.171,1.293)
    with g.prototype('SQ | rose'):
        wheel(Frame())
    with g.prototype('SQ | turret'):
        spire(Frame(),24.31,.998)
    with g.prototype('SQ | pier'):
        q=Frame()
        q.b(0,-.421,5.409,.847,1.016,10.761,M,'Buttress')
        q.section([(-.44,10.481),(.0,11.107),(.44,10.481)],-1.091,-.042,S,'Coping')
        q.b(0,-.171,11.321,.714,.443,2.332,S,'Corbel')
        q.b(0,-.234,7.287,.536,1.596,.118,S,'Weathering')
        q.b(0,-.529,5.031,.906,1.047,.144,D,'Band')
        q.b(0,-.567,1.549,.936,1.121,.117,S,'Band')
        q.b(0,-.569,.816,.93,1.127,1.533,D,'Plinth')
        spire(q.sub(0,-.319,11.423),1.1,.469)
    with g.prototype('SQ | high pier'):
        q=Frame()
        q.b(0,-.301,2.576,.753,.971,5.266,M,'Buttress')
        q.b(0,-.463,2.438,.831,.931,.114,S,'Band')
        pointed(q,.0,-.792,2.631,.194,1.761,.527,'sqDeepBath',.065,5)
        spire(q.sub(0,-.349,5.14),.21,.477)
def cornice(f,w,z,base=True):
    for h,t,d,m in [(z,.383,.423,S),(z-.231,.097,.474,D),(z+.236,.102,.471,S)]:
        f.b(0,-.087,h,w,d,t,m,'Cornice')
    for i in range(round(w/.59)):f.b(-w/2+.313+.59*i,-.097,z-.434,.265,.331,.353,M,'Corbel')
    if base:
        for h,t,d,m in [(.221,.437,.459,D),(.536,.184,.519,S),(2.758,.243,.338,D),(2.936,.091,.464,S)]:
            f.b(0,-.059,h,w,d,t,m,'Plinth')
def gable(f,w,h,b,ornate=True):
    f.section([(-w/2,h-.184),(0,h+b),(w/2,h-.184)],-.186,.294,M,'Gable')
    for k in(-1,1):
        f.bar((k*(w/2+.192),-.217,h-.129),(0,-.217,h+b+.199),.453,.266,S,'Coping')
        if ornate:
            for j in range(9):
                t=.103*j+.06
                f.bulb(k*w*.5*t,-.243,h+(1-t)*b+.343,.137,D,'Crocket',8)
    cross(f,0,h+b+.339)
def transept():
    g.group(K+'01 · crossing tower and transepts')
    t=T.sub(y=28.641)
    t.b(-1.378,0,11.253,24.21,11.381,22.908,M,'Transept')
    t.sub(a=pi/2).section([(-5.828,22.49),(0,28.689),(5.828,22.49)],-10.821,13.602,R,'Transept roof')
    t.b(0,0,15.418,10.613,10.631,31.056,M,'Crossing')
    t.b(0,0,31.079,10.817,10.824,.374,'qsLead','Flat cap')
    for j in range(4):
        q=t.sub(a=j*pi/2).sub(y=-5.347)
        q.c(5.152,.239,27.45,.457,7.89,M,'Turret',8);q.c(5.152,.239,31.394,.519,.192,'qsLead','Cap',8)
        for x in range(-4,5,2):q.place('SQ | lancet',x,0,25.198,scale=(.815,.93,.796))
        q.b(0,-.093,30.976,10.714,.329,.173,S,'String')
    for side,lim in[(1,10.727),(-1,13.483)]:
        q=t.sub(x=side*lim,a=side*pi/2)
        cornice(q,11.521,11.738)
        gable(q,11.627,22.411,6.376)
        for k in(-1,1):q.place('SQ | turret',k*5.137,-.238,0,scale=(.951,.951,1.009))
        for z in(3.279,12.164):
            for j in(-1,0,1):
                q.place('SQ | lancet',j*2.327,-.026,z,scale=(1.084,1.021,1.127))
        q.b(0,-.151,19.942,10.226,.489,.219,S,'String')
        q.place('SQ | rose',0,-.239,23.794,scale=(.934,.937,.934))
        for x,z in[(-1.02,27.449),(1.02,27.449),(0,28.043)]:circle(q,x,-.195,z,.251,D)
def nave():
    g.group(K+'02 · nave, sanctuary and aisles')
    T.b(0,26.917,11.103,10.654,53.813,22.761,M,'Principal volume')
    T.section([(-5.516,22.371),(0,28.34),(5.516,22.371)],.011,53.856,R,'Lead roof')
    for j in range(59):
        for k in(-1,1):T.bar((0,j*.931,28.34),(5.514*k,j*.931,22.424),.037,.066,'qsSilver','Standing seam')
    for y,w,n in[(0,22.974,5),(34.256,19.567,3)]:
        d=w/n
        for sign in(1,-1):
            face=10.666 if sign>0 else 7.961
            q=T.sub(sign*face,y+w/2,0,sign*pi/2)
            q.b(0,(face-4.913)/2,5.59,w,face-4.913,11.521,M,'Aisle')
            q.sub(a=-pi/2).section([(-face+4.914,15.012),(0.,11.391),(-face+4.914,11.391)],-w/2,w/2,R,'Pent roof')
            # q.sub(-pi/2) local +x points outwards, while inward is -x.
            cornice(q,w,11.334)
            h=q.sub(y=face-5.326)
            cornice(h,w,22.548,False)
            for j in range(n):
                x=d*(j+.5)-w/2
                q.place('SQ | coupled',x,-.021,3.323,scale=(min(1.143,d/5.896),1.,1.075))
                h.place('SQ | lancet',x,-.046,15.462,scale=(1.237,1.,.979))
            for j in range(n+1):
                x=d*j-w/2
                if abs((y+w/2+sign*x)-28.641)<5.84:continue
                q.place('SQ | pier',x,.0,.0)
                h.place('SQ | high pier',x,.0,16.867)
                h.b(x,-.161,15.961,.725,.76,2.297,M,'Springing')
                if j and j<n:
                    q.c(x-.691,-.132,5.839,.047,11.686,'qsSteel','Drainpipe',7)
                    for k in range(4):q.b(x-.691,-.141,1.652+2.811*k,.171,.198,.058,'qsLead','Clip')
    for end,a in[(53.827,pi),(0.,0.)]:
        side=T.sub(7.941,end,0,a)
        gable(side,5.629,11.079,4.484,False)
        for k in(-1,1):side.place('SQ | turret',2.461*k,-.148,0,scale=(.491,.491,.535))
        side.b(0,-.118,2.833,5.54,.286,.097,S,'Band')
        q=T.sub(0,end,0,a)
        gable(q,10.728,22.451,6.131)
        for k in(-1,1):q.place('SQ | turret',k*5.057,-.017,0,scale=(.941,.941,.959))
        for k in(-1,0,1):q.place('SQ | lancet',k*2.699,-.039,11.828,scale=(1.307,1.,1.46-.131*abs(k)))
        for k in range(-2,3):q.place('SQ | lancet',k*1.705,-.228,21.692,scale=(.774,.794,.837-.197*abs(k)))
        q.b(0,-.219,21.382,9.941,.429,.231,S,'String')
        if not end:
            pointed(q,.0,-.039,.0,1.949,4.349,2.474,'oakDark')
            for i in(-1,1):
                q.b(i*.091,-.181,2.716,.058,.146,5.398,'qsSteel','Wrought iron')
                q.bulb(i*.193,-.257,1.627,.112,'qsGold','Handle',8)
        for x in(-7.949,7.949):
            if (x<0 if end else x>0):
                q.place('SQ | coupled',x,-.056,3.327,scale=(1.043,1.016,1.071))

def east():
    g.group(K+'03 · Lady Chapel, porch and attached walls')
    t=T.sub(-.28,53.792)
    t.b(0,6.302,4.138,4.988,12.586,8.586,M,'Chapel wall')
    t.section([(-2.613,8.227),(.0,13.176),(2.613,8.227)],-.071,12.73,R,'Chapel roof')
    for k in range(16):
        for s in(-1,1):
            t.bar((0,k*.801,13.209),(s*2.613,k*.801,8.271),.037,.051,'qsSilver','Seam')
    for j in (-1,1):
        q=t.sub(x=2.495*j,y=6.281,a=j*pi/2)
        cornice(q,12.673,8.354)
        for i in(-1,0,1):
            for k in(-1,1):q.place('SQ | lancet',i*4.204+k*.841,-.029,3.326,scale=(.782,.848,.616))
            q.place('SQ | pier',i*4.204+2.006,0.,scale=(.65,.483,.647))
    t.c(.0,4.491,13.247,.633,2.306,'qsLead','Flèche',8);t.c(.0,4.491,14.978,.786,1.227,R,'Spire',8,.034)
    cross(t.sub(y=4.491),.0,15.606,.419)
    for i in (2.361,5.238):
        q=t.sub(1.778,i,10.143,pi/2)
        q.b(0.,0,.0,.822,1.658,1.041,R,'Dormer');q.b(0,-.862,0.,.743,.092,.903,G,'Louvre')
        q.b(0,-.914,0.,.071,.089,1.011,S,'Divider')
        q.section([(-.666,.51),(0.,.866),(.666,.51)],-.979,.942,'qsSilver','Cap')
    q=t.sub(0.,12.638,0,pi)
    gable(q,5.013,8.349,4.811,False)
    for k in(-1,1):q.place('SQ | turret',2.249*k,-.023,0,scale=(.548,.548,.46))
    for i in(-1,0,1):q.place('SQ | lancet',i*1.352,-.076,2.391,scale=(.581,.647,.85))
    circle(q,.0,-.251,9.828,1.21)
    ring(q,0.,-.366,9.828,.424,.071,S)
    for j in range(6):ring(q,.784*sin(j*pi/3),-.353,9.828+.784*cos(j*pi/3),.319,.054,M,11)
    t.b(-7.111,6.016,2.784,9.396,11.997,5.972,M,'Cloister walk')
    t.b(-7.141,6.478,5.83,9.374,12.089,.319,R,'Walk roof')
    for k in range(2):
        q=t.sub(-3.516-2.514*k,12.184,0,pi)
        q.place('SQ | lancet',0,-.031,1.478,scale=(.867,.991,.527))
        q.b(-1.08,-.141,2.716,.239,.343,5.417,S,'Buttress')
    q=Frame(184.218,88.703,0,pi-.006)
    q.b(0,3.116,5.198,4.072,6.151,10.684,M,'Porch')
    q.section([(-2.146,10.379),(0.,14.316),(2.146,10.379)],.008,8.992,R,'Porch roof')
    gable(q,4.218,10.421,3.914)
    pointed(q,0,-.19,.527,1.337,2.872,1.911,'oakDark',.21)
    for i in range(-8,9):
        h=2.994+1.358*(1-abs(i)/9)
        q.b(.148*i,-.239,.537+h/2,.138,.118,h,'oakMid' if i%4 else 'oakDark','Board')
    for i in(-1,1):
        q.b(i*.094,-.317,2.678,.106,.114,4.402,'oakDark','Meeting stile')
        q.bulb(i*.197,-.413,1.626,.066,'qsGold','Boss',7)
        for z in(1.186,2.64,3.207):q.b(.714*i,-.329,z,.919,.059,.069,'qsInk','Hinge strap')
        q.place('SQ | pier',1.948*i,-.147,0,scale=(.654,.663,.953))
    q.place('SQ | coupled',0,-.167,5.788,scale=(.747,.841,.864))
    for j in range(4):q.b(0,-.312-.298*j,.069*(4-j),3.765-j*.074,.796,.137*(4-j),'qsSand','Step')
    for side in(-1,1):
        plane=q.sub(x=side*2.048,y=2.873,a=side*pi/2)
        cornice(plane,5.563,8.647,False)
        plane.place('SQ | lancet',.73,-.028,2.839,scale=(.691,.787,.611))
        for u in(-2.597,2.587):plane.place('SQ | pier',u,0,scale=(.757,.383,.678))
        plane.b(0,-.091,2.243,5.274,.219,.223,S,'Plinth')
    q.text('CHRIST THE KING',-.0,-.292,5.571,.18,'qsInk')
    # Wall and rail type changes between the narrower Byng Place pavement and lawn.
    for a,b in [((209.427,41.19),(209.704,73.974)),((209.704,73.974),(201.368,73.944)),
           ((201.368,73.944),(201.411,87.782)),((201.411,87.782),(187.441,87.794))]:
        f,w=edge(a,b)
        f.b(w/2,0,.352,w,.351,.764,'qsBrown','Boundary')
        f.b(w/2,0,.785,w,.388,.138,'qsSand','Coping')
        if abs(a[1]-41.19)<.01:fence(f,0.,0,w,0,.813)
    for x,y in((208.747,70.764),(208.808,64.491),(203.892,72.961),(199.646,82.121),(200.292,85.442)):
        F.place('SQ | briar',x,y,.031,1.519,(1.411,1.483,1.624))
def cloisters():
    g.group(K+'04 · The Cloisters')
    poly=shape(557821196)
    surface(poly,-.277,14.043,'sqDeepBath','Cloisters')
    surface(poly.buffer(.067),14.042,14.198,R,'Roof')
    f=Frame(173.425,86.438,0,-pi+.0142)
    f.section([(-8.511,14.19),(0,18.082),(8.511,14.19)],.091,12.821,R,'Slate roof')
    for j in range(-3,4):
        x=j*2.322
        if abs(x+1.587)<2.967:continue
        for i in range(3):
            q=f.sub(x,-.231,.776+i*4.307)
            q.place('SQ | lancet',0,-.042,0,scale=(.772,.971,.55))
            q.b(-.947,-.122,2.016,.274,.377,4.332,M,'Pilaster')
    for z in(.227,4.661,8.933,13.66):f.b(0,-.241,z,17.041,.335,.177,M,'String')
    q=f.sub(-1.587,-1.374)
    q.b(0,1.161,7.157,5.416,2.426,14.354,M,'Bay')
    gable(q,5.211,14.193,4.161)
    for j in range(3):
        for i in(-1,0,1):q.place('SQ | lancet',1.63*i,-.092,.897+4.279*j,scale=(.648,.816,.58))
    circle(q,0,-.228,15.084,.613)
def byng():
    g.group(K+'05 · Byng Place')
    surface(shape(405236559),-.163,.039,'qsSoft','Piazza')
    for x,y,a in ((212.015,50.33,-pi/2),(211.944,55.783,-pi/2),(211.87,66.44,-pi/2),(217.111,40.945,pi)):
        F.place('QS | bench',x,y,.053,a)
    for i in range(3):F.place('QS | lantern',211.661,48.087+i*12.859,.041)
    for y in(46.227,56.117,67.715):
        x=214.883;F.c(x,y,3.573,.078,7.192,'qsInk','Column',8,.044)
        F.rod((x,y,7.131),(x+.504,y,7.811),.046,'qsInk','Bracket',8)
        F.rod((x+.438,y,7.821),(x+1.011,y,7.829),.042,'qsInk','Bracket',8)
        F.rod((x+1.011,y,7.829),(x+1.443,y,7.586),.033,'qsInk','Bracket',8)
        F.c(x+1.442,y,7.482,.338,.237,'qsInk','Street light',12,.097)
        F.c(x+1.442,y,7.312,.161,.139,'opalWarm','Street light',10,.287)
    walk('Byng Place • the transept and Gordon Square',[(229.734,42.074),(225.327,44.946),(219.274,51.336),
        (215.836,58.242),(213.794,63.304),(213.183,69.734),(213.101,79.756),(211.25,88.761,.019),
        (205.112,92.107,.026),(196.423,92.937,.022),(184.104,93.05,.031),(169.764,93.527,.011),
        (154.523,93.762,.012),(149.722,94.936,-.021),(147.566,96.988,-.012),(147.294,100.897,.061)],.05)
    for i,n,a,b,l in [
      (660,'Byng Place • Christ the King',(237.812,46.812,1.667),(207.417,48.027,13.483),17),
      (661,'Gordon Square • east end',(231.112,97.128,1.661),(197.167,68.734,12.122),20),
      (662,'Christ the King • rose window',(218.729,48.111,21.371),(207.519,46.71,23.996),25),
      (663,'From the churchyard wall',(215.239,60.124,1.695),(207.513,54.612,6.331),19),
      (664,'Lady Chapel and entrance',(197.237,99.636,1.727),(191.534,85.038,6.363),17),
      (665,'The Cloisters and the porch',(167.221,99.861,1.731),(178.317,86.937,7.462),16),
      (666,'Spires and the crossing',(225.34,88.418,33.13),(196.518,48.53,17.834),25)]:
        camera(i,n,a,b,l)
def build():
    window();nave();transept();east();cloisters();byng()

