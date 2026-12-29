"""Jeremy Bentham Room and the entrance sequence from the Octagon.
The conference room occupies the eastern end of the upper refectory.
Open stage and 110-seat lecture configuration are exhibition assumptions.
"""
from gallery_common import *
from gallery_ground import entrance
from gallery_timeline import portico
ZONE='62 Wilkins / 11 Upper refectory / '
XB=6.878
END=38.465
def lobby():
    g.group(ZONE+'Approach and Whistler Room')
    # Dadoed walls follow the narrower former servery approach on fig 59.
    for s in(-1,1):
        O.b('Soffit',s*6.563,25.537,4.862,10.146,1.706,.177,'glCove')
        p=Room(1.823*s,31.753,-T*s,B)
        opens=[(-2.231*s,1.522,2.437)]
        if s>0:opens.append((2.236,1.377,2.213))
        p.wall(-6.961,6.961,0,0,3.957,'glCove',opens,.227)
        for xx,w,h in opens:
            if s>0 and xx>0:entrance(p.at(xx),w,h,'Whistler Room','glAsh',True)
            else:entrance(p.at(xx),w,h,'Service','glWax',False,True)
        for a,b in ((-6.783,-3.135),(-1.343,1.376),(3.153,6.774)):
            p.b('Dado',.5*(a+b),-.113,.397,b-a,.092,.782,'glBone')
            p.b('Cap',.5*(a+b),-.163,.827,b-a,.078,.071,'glLatex')
            p.b('Skirting',.5*(a+b),-.173,.106,b-a,.076,.211,'glWarmTimber')
        q=p.at(.036,-.168)
        q.b('Frame',0,0,1.812,2.377,.104,1.481,'glAsh')
        portico(q.at(0,-.07,z=1.826),2.211,1.336)
        O.slab('Door return',s*6.91-.146,s*6.91+.146,27.293,38.612,B,5.989,'glCove')
    q=Room(0,25.147,z=B)
    q.wall(-11.53,11.53,0,0,3.993,'glCove',[(0,2.827,2.798)])
    entrance(q,2.788,2.798,'Jeremy Bentham Room','glAsh')
    q.b('Lobby ceiling',0,7.321,3.631,4.236,13.721,.196,'glCove')
    q.b('Ceiling edge',0,1.23,3.751,3.907,1.214,.106,'glCove')
    for j in range(5):
        p=q.at(0,1.141+2.631*j)
        p.col('Ceiling rose',0,0,3.532,.208,.069,'glRelief',18)
        p.col('Diffuser',0,0,3.471,.171,.053,'glStrip',18)
        p.light('JBR | lobby',0,0,3.336,42.,2.336,2.182)
    r=Room(0,END,z=B)
    r.wall(-11.56,6.857,0,0,4.911,'glCove',[(0,2.697,2.891)])
    entrance(r,2.667,2.861,'Jeremy Bentham Room','glWalnut',True)
    for s in(-1,1):
        board(r,s*1.632,-.163,1.614,.382,.658,'G09',.096,'glBlue')
        placard(r,s*1.619,.163,1.611,.571,.636)
    # The small octagonal room was decorated with seven trompe-l'oeil murals.
    p=Room(4.326,29.54,z=B)
    p.b('Ceiling',0,0,3.401,5.638,5.27,.177,'glCove')
    p.col('Rose',0,0,3.216,.693,.214,'glBone',28)
    p.col('Diffuser',0,0,3.064,.529,.102,'glStrip',28)
    p.light('Whistler | ceiling',0,0,2.913,109.,2.834,2.866)
    for j in range(8):
        q=p.at(0,0,j*pi/4).at(0,2.254)
        q.b('Skirting',0,-.076,.124,1.879,.162,.241,'glAsh') if j!=2 else None
        if j==2:continue
        q.b('Wall',0,.038,1.78,1.947,.114,3.558,'glLatex')
        q.b('Panel',0,-.061,1.793,1.676,.089,2.582,'glLake')
        frame(q,0,-.123,1.791,1.714,.083,2.563,.093,'glGilt',.005)
        for k in range(5):
            q.b('Landscape',0,-.126,1.289+.239*k+.033*sin(j+k),1.544,.043,.324,('glBottle','glGrey','glStone','glBone','glLake')[k])
        for k in(-1,1):
            q.col('Urn stem',k*.561,-.181,1.412,.044,.915,'glLatex',10)
            q.col('Urn',k*.561,-.181,1.917,.064,.192,'glBone',12,.146)
        q.rod('Medallion',(0,-.127,2.247),(0,-.197,2.247),.328,'glParchment',22)
        q.rod('Portrait',(0,-.198,2.248),(0,-.218,2.248),.203,'glFawn',20)
    p.col('Table',.29,0,.751,.872,.056,'glWax',28)
    p.col('Base',.29,0,.361,.113,.723,J,14)
    for j in range(5):
        a=tau*j/5
        p.ins('W · chair 0',.29+1.214*cos(a),1.214*sin(a),0,T+a)
def hall():
    g.group(ZONE+'Concert and lecture hall')
    p=Room(0,0,z=B)
    p.slab('Oak floor',-11.411,11.414,END,54.758,0,.014,'glReaders')
    for i in range(120):
        x=(i-59.5)*.188
        p.b('Joint',x,46.584,.013, .003,16.102,.004,'glAsh')
        for j in range(8):
            y=38.767+j*1.976+(i%3)*.57
            p.b('Butt joint',x+.094,y,.014,.188,.003,.003,'glAsh')
    for j in range(5):
        y=39.359+3.684*j
        for s in(-1,1):
            q=p.at(s*XB,y)
            q.b('Pier',0,0,2.42,.672,.831,4.868,'glCove')
            q.b('Plinth',0,.0,.329,.788,.926,.658,'glBone')
            q.b('Base',0,.0,.114,.829,.962,.204,'glAsh')
            q.b('Cap',0,.0,4.497,.856,.972,.338,'glLatex')
            q.b('Abacus',0,.0,4.722,1.029,1.29,.159,'glBone')
        p.b('Beam',0,y,4.654,22.828,.353,.415,'glCove')
    for v in(-1,1):
        p.b('Stringer',v*XB,46.228,4.571,.454,17.111,.458,'glCove')
        for j in range(4):
            y=39.43+(j+.5)*31.83/8
            if v<0 and abs(y-old.T)<.31:continue
            q=p.at(v*11.382,y,-v*T)
            old.glazing(angle(q),2.453,B+.473,B+3.094,.952,'glWax',True)
            for s in(-1,1):
                q.b('Reveal',s*1.273,-.132,2.177,.222,.314,4.388,'glCove')
                for k in range(5):
                    q.col('Curtain',s*(1.166+k*.084),-.356+.068*sin(k*2.34),2.247,.085,4.151,'glLake' if k%3 else 'glBlue',8)
            radiator(q.at(0,-.165),0,2.17,.351)
            q.light('JBR | windows',0,-.667,2.529,152.,2.302,2.615,(0,-6.332,1.738),(.774,.881,1.))
        for j in range(3):
            y=40.801+j*3.688
            x=8.717*v
            p.col('Stand',x,y,.579,.059,1.112,J,10)
            p.col('High table',x,y,1.146,.518,.069,'glWax',24)
            p.col('Foot',x,y,.046,.267,.092,'glGrey',12)
            for i in range(3):p.col('Glass',x+.19*cos(i*2.1),y+.19*sin(i*2.1),1.266,.039,.164,'clearPane',9)
        notice(p.at(4.083*v,END+.173,pi),'UCL Events',3.513,4,'glBlue')
    p.b('Lift enclosure',9.236,52.724,2.413,4.459,3.758,4.831,'glLatex')
    p.b('Lobby',9.317,50.826,1.316,2.411,.177,2.643,'glStone')
    for i in(-1,1):p.b('Door',9.317+.497*i,50.708,1.256,.977,.098,2.499,J)
    board(p,9.317,50.717,2.862,2.348,.253,'Wilkins   /   G',.136)
    # Four coffers across by four along. Fittings hang below the beams.
    p.b('Ceiling',0,46.481,4.831,22.872,16.786,.136,'glLatex')
    for i in range(4):
        y=41.196+i*3.677
        for x in(-4.893,-1.678,1.678,4.893):
            q=p.at(x,y)
            for s in(-1,1):
                q.col('Suspension',s*.624,0,4.56,.009,.425,'glGrey',6)
                q.b('Reed',s*1.47,0,4.717,.049,3.328,.046,'glBone')
            q.b('Housing',0,0,4.314,1.723,.257,.091,'glGilt',.014)
            q.b('Diffuser',0,0,4.245,1.687,.241,.063,'glStrip',.011)
        for x in(-3.37,3.37):p.light('JBR | coffer',x,y,4.044,152.,5.271,3.159)
    # 110 places, as used in the Students' Union meeting room allocation.
    for row in range(11):
        y=39.662+row*.924+(.567 if row>=6 else 0)
        for s in(-1,1):
            for j in range(5):
                p.ins('W · chair 2',s*(1.326+j*.873),y,.018,.027*sin(row*7+j*11))
    p.b('Projector',0,48.811,4.167,.093,.113,1.277,J)
    p.b('Projector',0,48.811,3.567,.484,.399,.174,'glLatex',.019)
    p.rod('Lens',(.113,48.994,3.582),(.113,49.066,3.582),.054,'glLit',10)
def platform():
    g.group(ZONE+'Projection, piano and lectern')
    p=Room(0,0,z=B)
    p.slab('Stage',-6.324,6.324,51.614,54.811,.012,.293,'glWax',.006)
    p.slab('Step',-5.872,5.872,51.275,51.638,.014,.153,'glReaders')
    p.slab('Backdrop',-11.716,11.719,54.702,55.04,.0,4.876,'glCove')
    for j in range(15):
        x=(j-7)*.839
        p.b('Panelling',x,54.598,2.274,.83,.137,4.573,'glReaders')
        frame(p,x,54.511,2.279,.751,.073,4.014,.066,'glWax',.006)
    p.b('Screen casing',0,54.167,4.297,6.874,.189,.148,'glGrey')
    p.b('Projection',0,54.024,2.568,6.161,.127,3.424,'glCoffin')
    p.b('Screen',0,53.954,2.573,5.944,.043,3.281,'glUCL')
    p.b('Graphic',0,53.904,3.928,5.968,.064,.482,'glInk')
    p.txt('UCL',2.282,53.857,3.926,.347)
    p.txt('Two Centuries Here',0,53.906,2.996,.402,'glPaper')
    p.txt('Bloomsbury    /    1826 – 2026',0,53.91,2.511,.164,'glBone')
    for i in range(39):
        x=(i-19)*.151
        for j in range(3):
            z=1.461+.221*sin(3.012*x+j*.446)+.077*j
            p.b('Line',x,53.903,z,.145,.023,.063,('glRose','glLake','glParchment')[j])
    for s in(-1,1):
        x=s*5.161
        p.b('PA',x,53.45,1.691,.591,.481,1.131,'glInk',.017)
        for j in(-1,1):p.rod('Speaker',(x,53.226,1.693+j*.247),(x,53.169,1.693+j*.247),.194,'glCoffin',18)
        p.col('Stand',x,53.447,.733,.041,.865,'glGrey')
        p.light('JBR | stage',s*2.863,51.438,4.221,121.,3.849,1.566,(s*3.281,53.268,1.193))
    old.lectern(3.997,52.211,B+.291)
    p.ins('Tutorial • desktop PC',3.827,52.142,1.411,pi,s=.772)
    p.ins('W · seminar table',-2.722,52.846,.298)
    for i in(-1,1):p.ins('W · chair 2',-2.722+i*.458,53.571,.304,pi)
def terrace():
    g.group(ZONE+'Terrace threshold')
    old.doorway(old.A(-12.005,old.T,-T),1.903,3.058,.794)
    for j in range(3):
        x=-13.24+j*.359
        old.slab('Terrace entrance step',x,x+.36,old.T-1.201,old.T+1.201,.754,.794+.14*(j+1),'step')
    old.slab('JBR sill',-12.169,-11.412,old.T-.958,old.T+.958,1.022,B,'step')
    old.sign(old.A(-12.412,old.T,-T),'Jeremy Bentham Room',4.176,2.439,'wCharcoal',.142)
    p=Room(-11.226,old.T,T,B)
    board(p,0,-.093,3.231,2.383,.301,'Wilkins Terrace',.149,'glBlue')
def room():
    lobby();hall();platform();terrace()
def adapt():
    name='Jeremy Bentham Room · from Octagon'
    pts=[(0,15.52,G),(0,22.431,G),(0,23.659,G),(0,24.621,B),(0,26.788,B),(0,36.331,B),(0,41.733,B),(0,49.873,B+.014),(-.451,50.291,B+.014),(-1.371,50.439,B+.014),(-5.16,50.451,B+.014),(-5.691,50.213,B+.014),(-5.842,49.628,B+.014),(-6.063,49.349,B+.014),(-6.691,49.236,B+.014),(-7.942,49.289,B+.014),(-8.884,49.279,B+.014),(-11.583,old.T,B),(-12.163,old.T,B),(-13.293,old.T,.794),(-17.981,old.T,.794)]
    cap.ROUTES[name]=[[x,y,z+1.62]for x,y,z in pts]
    cap.CAMERAS[45].update(eye=(0,39.073,B+1.673),target=(0,52.364,B+2.093),lens=22.88)
def views():
    O.cam(713,'Jeremy Bentham Room · the stage',(-5.804,42.721,B+1.749),(.71,53.231,B+1.972),22.788)
    O.cam(714,'Jeremy Bentham Room · terrace windows',(-.773,52.133,B+1.959),(-3.164,41.392,B+1.465),22.121)
    O.cam(821,'Jeremy Bentham Room · vestibule',(0,26.663,B+1.641),(.024,37.437,B+1.589),21.883)
    O.cam(822,'Whistler Room · medallions',(2.237,29.593,B+1.648),(4.291,29.603,B+1.487),18.779)
    O.cam(823,'Jeremy Bentham Room · high tables',(-9.189,39.675,B+1.691),(-9.528,46.429,B+1.436),24.361)
    path('Wilkins • the Whistler Room',[(0,26.448,B),(.039,28.617,B),(.363,29.146,B),(.974,29.485,B),(1.761,29.508,B),(2.862,29.531,B)])
    path('Jeremy Bentham Room • the lectern',[(0,47.292,B+.016),(0,50.661,B+.016),(0,51.173,B+.016),(0,51.749,B+.291),(.224,52.111,B+.291),(1.204,52.388,B+.291),(2.671,52.431,B+.291),(3.514,52.677,B+.291)])
