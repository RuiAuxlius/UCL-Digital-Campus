"""One Pool Street upper garden and residences.
Transfer storeys are open on both sides of the landscape. One floor of
Tower 1 is studied in section with illustrative unoccupied room and shared kitchen.
"""
from ops import *
from ops_hall import directories,rotating,climb
from mg_public import exhibit
from mg_atrium import stair
DECK='54 One Pool Street / '
ROOM='55 One Pool Street / '
E3=E.at(z=R);W3=W.at(z=R);W4=W.at(z=S);Q3=Q.at(z=R)
HX=-26.126;HY=6.894
def sapling():
    # Five leaders with downward-curving sprays and folded leaves.
    r=Random(5603)
    with g.prototype('OPS | multi-stem birch'):
        for k in range(5):
            a=k*2.399
            d=r.uniform(.39,.67) if k else .061
            h=r.uniform(1.842,2.616) if k else 2.773
            p=(.036*cos(a),.039*sin(a),.0)
            for j in range(5):
                t=(j+1)/5
                u,v,w=d*cos(a)*t**.75+r.uniform(-.037,.037),d*sin(a)*t**.753+r.uniform(-.022,.034),h*t
                O.rod('Pale bark',p,(u,v,w),.039-.006*j,'uDry',6,.032-.006*j)
                p=(u,v,w)
                if not j:continue
                for m in range(3):
                    b=r.random()*3.6-1.8+a
                    q=O.at(u,v,b,w)
                    length=r.uniform(.215,.515)
                    q.rod('Shoot',(0,0,0),(length,.0,.283),.014,'uToast',5,.005)
                    for n in range(4):
                        dx=length*(.38+.195*n)
                        y=(-1)**n*r.uniform(.135,.282)
                        z=.283*dx/length
                        q.rod('Twig',(dx,0,z),(dx+.131,y,z+.108),.007,'uToast',4,.003)
                        for l in range(9):
                            v=(l+1)/9
                            leaf=q.at(dx+.131*v,y*v,r.random()*tau,z+.108*v)
                            L=r.uniform(.084,.172)
                            d=r.uniform(-.011,.105)
                            pts=((.0,.0,.0),(L*.51,L*.243,d*.52),(L,.0,d),(L*.45,-L*.215,d*.41),(L*.47,.0,d*.55-.021))
                            g.mesh('Birch leaf',[leaf.p(*pt) for pt in pts],[(0,3,2,4),(0,4,2,1)],r.choice(('leaf2','leaf3','leaf4','uKelp','opSage')))
def planter(f,w,d,j=1,tree=True):
    # Timber seats, weathering steel shell and a planted centre.
    f.poly('Bed',old.roundrect(w,d,.196),.0,.569,'uToast',.006)
    f.poly('Soil',old.roundrect(w-.139,d-.136,.193),.559,.599,'uBurnt')
    count=max(1,int(w/.693))
    rng=Random(73+j)
    for i in range(count):
        q=f.at(((i+.5)/count-.5)*(w-.116),rng.uniform(-.291,.291)*d)
        for k in range(4):
            r=rng.uniform(.208,.367)
            q.ball('Foxtail',rng.uniform(-.18,.18),rng.uniform(-.11,.11),.676,(r,.295,r*1.227),rng.choice(['leaf2','leaf3','leaf4','uKelp']),9,4)
        if tree and i%4==1:
            q.ins('OPS | multi-stem birch',0,0,.583,i*2.399,.785+.172*(j%3))
        for t in range(9):
            a=rng.random()*tau; u=cos(a)*.234;v=sin(a)*.219; z=rng.uniform(.987,1.323)
            q.rod('Stem',(u*.33,v*.36,.581),(u,v,z),.015,'uKelp',5,.007)
            if t%3==0:q.rod('Blossom',(u,v,z-.064),(u,v,z+.047),.031,'uOyster'if i%2 else 'uOchre',6,.017)
    if j%2:
        for i in (-1,1):
            q=f.at(w*i*.382,-d*.5-.211)
            q.b('Foot',0,0,.221,.16,.321,.427,'uSmoke')
        for j0 in range(6):
            f.b('Timber seat',0,-d*.5-.071-j0*.074,.461,w-.318,.069,.076,'uWarm',.005)
def roof():
    g.group(DECK+'01 Atrium head and revolving door')
    q=Q3.at(HX,HY)
    q.b('Slab',.0,5.653,3.411,8.843,11.767,.267,C)
    q.b('Capping',.0,5.653,3.553,8.889,11.832,.071,'uSteel')
    for x in(-4.363,4.363):q.b('Parapet',x,5.649,3.693,.145,11.743,.29,'uPowder')
    for y in(-.142,11.458):q.b('Lip',0,y,3.723,8.883,.123,.213,'uPowder')
    for j in range(7):
        q.b('Drain',.0,.447+j*1.792,3.594,8.624,.106,.042,'uChrome')
    q.b('Westerly wall',-4.195,5.578,1.657,.131,11.27,3.312,'uMilk')
    q.b('Soffit',.0,11.165,1.657,8.412,.162,3.312,'uMilk')
    q.b('Rear liner',4.122,7.487,1.654,.126,7.376,3.308,'uMilk')
    q.b('Nib',4.122,.481,1.656,.126,.947,3.307,'uMilk')
    q.b('Fanlight',4.122,2.258,2.934,.126,2.867,.677,'uMilk')
    p=q.at(4.119,2.249,-T)
    rotating(p.at(0,0),1.251)
    # The open side door also gives a continuous step-free threshold in the model.
    shopfront(q,8.346,3.278,[(.0,1.819,2.339)],J,1.276,.103,.147)
    door(q,1.819,2.339,True,True,J)
    plate(q.at(.0,-.113),'One Pool Street',1.797,.183,B,z=2.816)
    plate(q.at(0,.189,pi),'Access to Towers 1 and 2',2.681,.17,B,z=2.779)
    directories(q.at(-4.036,2.267,T),3)
    for j in range(3):
        pendant(q.at(-.038,1.092+j*3.761),7.522,2.89,.327)
    q.light('OPS | roof foyer',0,2.159,2.624,161.,6.589,3.931)
    g.group(DECK+'02 Research terrace')
    # The void beside the terrace admits zenith light into the atrium.
    for k in(-1,1):
        guard(Q3.at(-17.04,5.018+k*5.326),9.061,1.093,'uPowder',True)
        guard(Q3.at(-17.04+4.578*k,5.018,T),10.782,1.091,'uPowder',True)
    # Stone flags follow the two separate grids, stopping at the tower recess.
    for f,x,X,y,Y in((Q3,-31.867,-12.502,18.429,34.96),(Q3,-30.443,-21.912,-2.402,6.856),(Q3,-21.829,-12.342,10.427,18.387),(E3,-21.068,18.916,-13.81,-5.61)):
        for i in range(1,ceil(X-x)):f.b('Flag joint',x+i,(y+Y)*.5,.002,.007,Y-y,.006,'uJoint')
        for j in range(1,ceil(Y-y)):f.b('Flag joint',(x+X)*.5,y+j,.002,X-x,.007,.006,'uJoint')
    for i,(x,y,w,d) in enumerate(((-28.373,21.474,6.158,2.252),(-19.084,24.387,6.611,1.962),(-25.732,27.161,8.377,2.194),
                                  (-19.188,15.441,4.229,1.819),(-25.477,32.607,9.353,2.911),(-15.442,29.975,3.319,2.517))):
        planter(Q3.at(x,y),w,d,1+i)
    for i,(x,y,w,d) in enumerate(((-14.481,-12.407,7.082,1.963),(-4.693,-11.836,6.151,2.409),(6.832,-11.924,6.561,2.614),(15.116,-12.369,6.231,1.687))):
        planter(E3.at(x,y),w,d,1+i)
    for x,y in ((-28.125,24.027),(-21.358,21.991),(-17.693,27.291),(-23.943,30.048)):
        cafe(Q3.at(x,y),round(x+y),('uSaffron','uHeather','uOlive'))
    # Small research planting quadrats and a weather station.
    q=Q3.at(-28.921,26.817)
    q.col('Mast',0,0,2.171,.037,4.344,J)
    for j in range(3):
        p=q.at(a=tau*j/3)
        p.rod('Arm',(.0,.0,4.237),(.372,0,4.251),.011,J)
        p.ball('Cup',.367,.019,4.251,(.083,.064,.083),P,8,6)
        p.rod('Stay',(.0,.0,2.241),(.662,.0,.622),.006,J,6)
    q.b('Shield',.0,.0,2.761,.341,.323,.361,'uDry')
    for j in range(6):q.b('Louvre',0,0,2.614+j*.051,.38,.362,.028,P)
    # Garden terraces: shelter facing Tower 2 and timber ledges at the two entrances.
    for x in(-.011,2.147,12.054):
        cafe(E3.at(x,-8.617),int(x*2.134),('uOlive','uMaple','uSangria'))
    for x,y in ((-11.691,-11.392),(12.822,-11.538),(-9.894,-12.513)):
        q=E3.at(x,y)
        for i in range(11):q.b('Deck',0,0+.105*i,.073,2.917,.097,.144,'uMilk')
    q=Q3.at(-30.06,7.26,-T)
    q.b('Panel',0,0,1.708,1.158,.159,.626,B)
    q.txt('Roof terrace',0,-.091,1.801,.127)
    q.txt('Towers 1 and 2',0,-.091,1.598,.082)
def transfer(west=True):
    g.group(DECK+('03 Tower 1 • reception' if west else '04 Tower 2 • communal level'))
    f=W3 if west else E3
    half=(43.49 if west else 40.207)*.5-.633
    for s in(-1,1):
        p=f.at(.0,s*5.448,pi if s>0 else 0)
        gate=(west and s==1)or(not west and s==-1)
        xx=0. if west else -10.713
        shopfront(p,(half-.426)*2,2.832,[(xx,1.672,2.301)]if gate else [],'psAlum',1.271,.076,.139,False)
        if gate:
            q=p.at(xx,0)
            door(q,1.672,2.298,True,True,'psAlum')
            plate(q.at(0,-.121),'Tower '+('1' if west else '2'),1.184,.169,B,h=.293,z=2.673)
            for j in(-1,1):
                q.col('Post',1.348*j,-.883,.478,.064,.944,'uSteel')
                q.col('Top',1.348*j,-.883,.96,.059,.051,J)
            q.b('Mat',0,1.022,.009,2.916,1.938,.018,'uSmoke')
        p=f.at(half*s,.0,-s*T)
        shopfront(p,9.634,2.833,(),J,1.471,.067,.133,False)
        for j in(-1,1):
            a=f.at(s*(half-.316),j*5.127,-s*j*pi/4)
            a.b('Corner glass',0,0,1.412,.909,.036,2.811,GL)
            a.b('Sole',0,0,.074,.944,.107,.154,J)
    for j in range(6):
        p=f.at((j-2.5)*6.397,.0)
        for s in(-1,1):
            if west and s==-1 and abs(j-2.5)<.66:continue
            a=p.at(0,2.551*s)
            a.b('Service ceiling',.0,0,2.759,6.441,5.106,.149,D)
            for i in(-1,1):a.col('Light',1.688*i,0,2.679,.099,.042,'uLED')
            a.light('OPS | hall',0,0,2.501,148.,5.462,4.241)
    # Lift pair, service wall and washer fronts.
    p=f.at(6.119 if west else 10.171,-1.822 if west else 1.421,pi if west else .0)
    p.slab('Ancillary room',-3.388,3.381,.0,3.349,.0,2.917,'uMilk')
    for s in(-1,1):
        elevator(p.at(s*1.412,-.156),('A'if s<0 else'B'),3)
    plate(p.at(.0,-.131),'Accommodation',2.019,.133,B,z=2.683)
    q=f.at(-7.181 if west else -1.773,-1.725 if west else 1.487,pi if west else 0)
    q.slab('Laundry',-3.789,3.787,.0,3.213,0,2.916,'uMilk')
    for i in range(6):
        a=q.at((i-2.5)*.938,-.189)
        a.b('White goods',0,0,.681,.884,.636,1.343,'uDry',.011)
        a.rod('Drum',(0,-.331,.639),(0,-.38,.639),.315,'uSteel',18)
        a.rod('Glass',(0,-.38,.639),(0,-.408,.639),.246,'opInk',18)
        a.b('Panel',0,-.324,1.139,.723,.023,.156,J)
        a.b('Indicator',.203,-.349,1.139,.192,.032,.086,'uSteel')
    plate(q.at(.0,-.121),'Laundry',1.653,.167,B,h=.384,z=2.177)
    if west:
        q=f.at(13.832,.172,-T)
        q.b('Desk',0,.0,.489,5.648,.761,.978,'uOyster')
        q.b('Worktop',0,0,.991,5.818,.844,.052,'uDry')
        q.b('Front',0,-.346,.621,5.812,.22,.921,'uHeather')
        q.b('End',2.69,.0,.686,.418,1.124,1.377,B)
        for j in(-1,1):
            q.ins('Tutorial • desktop PC',1.314*j,.172,1.015)
            q.ins('Tutorial • chair tInk',j*1.316,1.01)
        q.b('Office',0,3.518,1.384,8.659,.191,2.768,'uSawn')
        q.txt('Accommodation Office',0,3.391,2.018,.309,B)
        q.txt('UCL East',.0,3.389,1.448,.17,B)
        q.col('Post',-.513,-1.027,.558,.032,1.112,J)
        q.col('Foot',-.513,-1.028,.019,.184,.037,J)
        q.b('Tablet',-.513,-1.031,1.121,.37,.159,.307,'uDry',.017)
        q.b('Panel',-.513,-1.121,1.141,.271,.01,.169,'uSteelBlue')
        for j in range(5):
            q.ins('East | chair uMaple',2.574,-3.043-.637*j,.0,-T)
        notice(f.at(8.021,4.963),'Hall activities',2.801,22,'opPew')
        f.b('Return',8.038,5.12,1.388,5.576,.217,2.775,M)
        # Enclosed side of the public hall and sample waiting lounge.
        for j in range(3):
            cafe(f.at(-13.839,3.048-j*3.139),j)
        q=f.at(-18.704,-.172,T)
        q.b('Screen',0,0,1.391,8.711,.213,2.782,M)
        for j in(-1,1):exhibit(q.at(j*1.866,-.171,z=1.521),2.684,1.337,1+j)
    else:common(f)
def common(f):
    g.group(DECK+'05 Tower 2 • common room')
    q=f.at(-10.709,-.486)
    for s in(-1,1):
        p=q.at(s*1.714,-1.881)
        p.b('Wall',0,0,1.448,.161,6.219,2.882,'uMilk')
        if s==1:
            p.b('Lining',.0,.0,1.407,.338,6.972,2.776,'uMilk')
            directories(p.at(-.229,.083,-T),3)
    boarding(q.at(0,-2.232),3.391,6.137,2.633)
    p=q.at(.0,1.287)
    shopfront(p,8.99,2.701,[(.0,1.711,2.276)],'uBirch')
    door(p,1.711,2.276,True,True,'uBirch')
    plate(p.at(1.918,-.038),'Common Room',1.426,.109,B,h=.306)
    t=f.at(-15.921,3.118)
    for j in range(2):
        p=t.at(1.824*j,-j*.465)
        p.ins('East | cafe round',0,0,0,.0,.855)
        for s in(-1,1):
            p.ins('OPS | chair '+('opSea' if s>0 else 'uSaffron'),.25*s,.871*s,0,.0 if s>0 else pi)
    p=f.at(-17.142,-2.711)
    p.b('Sofa base',0,.0,.212,3.741,.927,.351,'opSage',.051)
    p.b('Back',0,.356,.538,3.814,.225,.771,'opSage',.056)
    for j in range(-2,3):
        p.b('Seat',j*.736,-.096,.382,.698,.659,.177,'opSage',.044)
        p.b('Cushion',j*.736,.213,.711,.654,.221,.503,('uSaffron','uDry','opSea')[j%3],.087,.041*j)
    for j in range(2):
        p.ins('East | cafe round',.75-1.572*j,-1.32,0,0,.529+.044*j)
    p=f.at(-5.518,2.381,T)
    for j in range(3):
        a=p.at(0,j*2.071-2.034)
        a.b('Pod',0,0,.437,2.583,.613,.764,'opPew',.061)
        a.b('Pod back',0,.217,1.247,2.549,.196,1.417,'opPew',.067)
        for s in(-1,1):a.b('End',1.233*s,-.208,1.212,.151,1.036,2.362,M,.019)
        a.b('Top',0,-.21,2.363,2.524,1.094,.17,M,.026)
        desk(a.at(0,-.841),1.847,.581)
        a.ins('East | laptop',.147,-.822,.758,.145)
    # Common-room pool table, in the wide bay at the garden end.
    p=f.at(-15.997,.639,T)
    p.b('Base',0,.0,.62,1.34,2.349,.271,'uBirch',.033)
    p.b('Baize',0,.0,.758,1.193,2.224,.067,'uGreen')
    for s in(-1,1):
        p.b('Cushion',s*.604,0,.819,.113,2.317,.124,M,.016)
        p.b('Cushion',0,s*1.119,.819,1.271,.119,.124,M,.016)
        for j in(-1,0,1):
            p.col('Pocket',s*.553,1.077*j,.84,.064,.104,B)
            if j:p.b('Leg',s*.513,.921*j,.286,.168,.166,.566,'uBronze')
    for j in range(6):
        p.ball('Ball',.348*sin(j*4.154),.894*cos(j*.726),.827,(.037,.037,.037),('uPaper','opScarlet','uSaffron','opIndigo','uGreen',B)[j],11,6)
    p.rod('Cue',(-.474,-1.121,.91),(-.537,.38,.91),.017,'uWarm',9,.007)
def stairs():
    g.group(ROOM+'01 Tower 1 • stair to sample level')
    dz=(S-R)/2;u=2.726
    stair(W3.at(1.145,.131,pi),1.819,u,dz,10,True)
    stair(W3.at(-1.145,-2.595,0,dz),1.819,u,dz,10,True)
    W3.slab('Landing',-2.206,2.206,-4.781,-2.591,dz-.219,dz,'uCast')
    W3.slab('Stringer',-2.211,2.216,-4.801,-4.682,.0,4.112,'uCast')
    W3.slab('Wall',-2.513,-2.254,-5.401,.114,0,2.83,'uMilk')
    W3.slab('Wall',2.231,2.491,-5.409,.114,0,2.83,'uMilk')
    W3.b('Central screen',.0,-1.249,dz,.321,2.762,2*dz,'uSawn')
    for x in(-1.134,1.134):
        W3.light('OPS | Tower stair',x,-2.673,dz+1.637,76.,1.343,2.588)
    for x in(-2.223,2.223):slot(W4,(x,-4.761),(x,.144))
    slot(W4,(-2.222,-4.761),(2.222,-4.761))
    slot(W4,(-.106,.142),(2.222,.142))
    W4.slab('Lifts',-3.076,3.07,2.477,5.769,.0,2.388,'uMilk')
    for x in(-1.577,1.577):elevator(W4.at(x,2.388),'A'if x<0 else'B',4)
    W4.b('Direction',-.0,2.266,2.027,.469,.047,.566,'uCoal')
    W4.txt('4',.0,2.241,2.033,.361,'uSaffron')
    for i in range(-7,8):
        p=W4.at(i*2.614,.0)
        if abs(i)<7:
            p.b('Hall ceiling',0,.0,2.349,2.616,1.971,.095,D)
            p.col('Recess',0,0,2.289,.112,.028,'uSteel')
            p.col('Downlight',0,0,2.272,.074,.011,'uLED')
        if not i%2:p.light('OPS | corridor',0,0,2.199,67.,3.813,1.345)
    slab(W4,rect(-16.872,-.863,16.872,.863),[CORE],.0,.056,'uSmoke','Carpet')
def leaf(f,w=.903,open=False):
    frame(f,0,0,1.082,w+.111,.15,2.17,.072,'uPaper',.004,bottom=False)
    a=f.at(w*.5,0,-1.518 if open else .0)
    x=-w/2
    a.b('Door',x,0,1.056,w-.027,.062,2.088,'uDry',.012)
    a.b('Door bottom',x,0,.137,w-.027,.068,.167,'uSawn')
    a.b('Hardware',x-w*.312,-.046,1.163,.057,.055,.179,'uPowder')
    a.b('Lever',x-w*.252,-.094,1.197,.154,.051,.032,J,.004)
    a.b('Hinge',-.016,-.033,1.875,.043,.031,.106,J)
    a.b('Hinge',-.016,-.033,.367,.043,.031,.106,J)
    a.rod('Door pin',(x,-.032,1.714),(x,-.041,1.714),.017,J,7)
    f.rod('Plate',(-.681,-.089,1.59),(-.681,-.124,1.59),.074,'uDarkBlue',14)
def hall():
    g.group(ROOM+'02 Sample landing')
    dx=(43.49-5.571-9.88)/10
    sample=-2.7855-1.5*dx
    for s in(-1,1):
        for v in(-1,1):
            for i in range(5):
                x=(2.7855+dx*(i+.5))*v
                p=W4.at(x,.902*s,0 if s>0 else pi)
                if s==-1 and v==-1 and i==1:
                    continue
                p.slab('Dormitory',-dx*.5,dx*.5,0,4.889,0,2.396,'uDry')
                q=p.at(.559,-.043)
                leaf(q)
                p.b('Skirting',0,-.081,.111,dx-.009,.033,.134,'uSawn')
    g.group(ROOM+'03 Indicative study bedroom')
    f=W4.at(sample,-.902,pi)
    f.wall(-dx*.5,dx*.5,0,0,2.437,'uDry',[(.581,1.079,2.149)])
    leaf(f.at(.581),1.041,True)
    for s in(-1,1):
        f.b('Lining',s*(dx*.5-.053),2.516,1.213,.102,5.022,2.43,'uDry')
        f.b('Skirting',s*(dx*.5-.119),2.464,.083,.053,4.923,.149,'uPaper')
    f.b('Carpet',0,2.484,.018,dx-.139,4.996,.041,'opCork')
    f.b('Soffit',0,2.464,2.356,dx-.114,4.975,.077,'uDry')
    f.b('Light',0,2.537,2.298,.214,.774,.067,'uIce')
    f.b('Liner',.0,5.046,.228,dx-.136,.163,.456,'uDry')
    f.b('Cill',.0,4.921,.503,dx-.104,.375,.076,'uPaper',.008)
    for j in(-1,1):f.b('Reveal',1.243*j,4.936,1.34,.145,.184,1.678,'uPaper')
    # En-suite with raised shower tray, basin and sanitaryware.
    p=f.at(-.657,1.238)
    p.b('Wet floor',0,0,.057,1.306,2.189,.052,'uOyster')
    p.b('Wall',0,1.102,1.194,1.336,.12,2.386,'uPaper')
    q=p.at(.637,.0,T)
    q.wall(-1.089,1.136,0,0,2.381,'uDry',[(-.243,.802,2.093)])
    q.b('Sliding leaf',.583,.0,1.053,.876,.103,2.091,'uPaper')
    q.b('Handle',.269,-.065,.993,.046,.053,.234,'uSteel')
    p.b('Shower',0,.657,.163,1.124,.79,.159,'uPaper',.018)
    p.b('Drain',0,.588,.248,.086,.087,.013,'uSteel')
    p.b('Glass',-.291,.279,1.146,.548,.019,1.876,GL)
    p.col('Column',-.56,.277,1.182,.019,1.914,J,8)
    p.path('Mixer',[(-.53,.843,.814),(-.53,.843,1.884),(-.304,.843,1.884)],.017,J,8)
    p.col('Head',-.203,.841,1.831,.107,.027,J)
    p.b('Basin',-.422,-.096,.816,.448,.604,.155,'uPaper',.041)
    p.path('Tap',[(-.552,-.115,.857),(-.552,-.115,1.118),(-.419,-.115,1.118)],.021,J)
    p.ball('Bowl',.0,-.748,.328,(.22,.289,.176),P,14,8)
    p.b('Cistern',0,-.953,.558,.427,.19,.627,D,.021)
    # Flat-shipped single study bed and blue ticking.
    p=f.at(-.729,3.604)
    p.b('Divan',.0,.0,.265,1.034,2.091,.448,'uDry',.012)
    p.b('Mattress',.0,.0,.589,.931,2.037,.201,'opPew',.042)
    for i in range(25):
        p.b('Ticking',0,(i-12)*.079,.69,.873,.013,.004,'uPowder')
    for i in range(3):
        p.b('Drawer',.524,-.684+i*.678,.279,.019,.634,.343,'uPaper')
        p.b('Pull',.542,-.684+i*.678,.368,.033,.184,.033,'uChrome')
    p.b('Head',.0,1.067,.518,1.049,.068,.81,'uPaper')
    f.b('Desk',1.027,3.626,.774,.621,2.271,.077,'uPaper',.013)
    f.b('Drawer block',.97,4.411,.414,.567,.613,.662,'uDry')
    for i in range(3):
        f.b('Front',.691,4.424,.211+.188*i,.074,.545,.174,P)
        f.b('Pull',.644,4.421,.262+.187*i,.039,.167,.034,J)
    f.b('Return',1.019,2.538,.394,.58,.073,.768,'uPaper')
    f.b('Memo',1.242,3.53,1.238,.053,1.893,.704,'uOyster')
    for j in range(2):f.b('Shelf',1.145,3.601,1.699+j*.391,.357,2.059,.047,'uPaper')
    f.ins('Tutorial • chair tInk',.46,3.391,.062,T-.197,.961)
    f.b('Wardrobe',1.041,1.863,1.162,.569,1.003,2.217,'uPaper')
    for i in(-1,1):
        f.b('Shaker',.75,1.88+i*.238,1.142,.027,.453,2.178,'uDry')
        f.b('Pull',.708,1.863+i*.073,1.151,.044,.027,.181,J)
    for j in range(9):
        f.b('Pleated curtain',-1.212+.061*j,4.881+.037*(-1)**j,1.419,.082,.094,1.671,'uKelp'if j%2 else 'uOlive',.006)
    f.light('OPS | room',.093,2.518,2.137,61.,1.876,2.336)
    f.light('OPS | room window',0,4.726,1.585,84.,1.738,1.417,(0,2.234,1.121),(.844,.924,1.))
    f.light('OPS | ensuite',-.625,1.262,2.168,17.,.845,1.422)
    cam(f,84,'A sample bedroom',(.357,1.814,1.456),(.108,4.413,1.016),17.894,.0)
    return f
def cupboards(f,n,top=True):
    w=n*.669
    f.b('Carcase',0,.0,.491,w,.598,.921,P)
    f.b('Worktop',0,.0,.982,w+.073,.693,.067,'uSawn',.005)
    for j in range(n):
        a=f.at((j-(n-1)*.5)*.669,-.339)
        a.b('Cabinet',0,.0,.477,.659,.077,.881,'uDry',.004)
        a.b('Pull',.249,-.061,.747,.019,.051,.181,'uSteel',.005)
        if top:
            a.b('Upper',0,.138,1.953,.651,.427,.749,'uPaper',.004)
            a.b('Upper handle',.251,-.092,1.744,.018,.041,.191,'uPowder')
def kitchen():
    g.group(ROOM+'04 Tower 1 • end kitchen')
    f=W4.at(-16.807,0,T)
    f.wall(-5.873,5.873,0,.0,2.372,P,[(0,1.412,2.151)])
    door(f,1.371,2.15,True,False,'uDry',True)
    plate(f.at(.0,.146,pi),'Kitchen',.577,.066,'uCoal',P,.192,z=2.291)
    f.b('Floor',0,2.373,.022,11.439,4.661,.044,'uSteel')
    f.b('Lining',.0,4.771,.417,10.419,.11,.836,'uPaper')
    f.b('Blind',0,4.653,2.216,10.427,.167,.27,'uDry')
    p=f.at(5.31,2.398,-T)
    cupboards(p,6)
    p.b('Splash',0,.204,1.306,4.068,.046,.548,'uSteel')
    for j in range(4):
        q=p.at((j-1.5)*.859,-.064)
        q.b('Hob',0,0,1.019,.561,.446,.037,B)
        for s in(-1,1):
            q.col('Ring',.116*s,.089*s,1.036,.101,.007,'uSteel',12)
    q=p.at(1.006,-.347)
    q.b('Oven',0,0,.513,.579,.089,.61,B,.005)
    q.b('Window',.0,-.041,.478,.491,.033,.369,'uSteel')
    q.b('Handle',.0,-.093,.713,.436,.055,.063,J)
    p=f.at(3.422,.403,pi)
    cupboards(p,4)
    p=f.at(2.687,2.316,-T)
    cupboards(p,4,False)
    for i in(-1,1):
        q=p.at(.609*i,0)
        q.b('Basin',0,.0,1.021,.621,.501,.017,'uChrome')
        q.b('Inset',0,.0,1.039,.536,.434,.026,'uSteelBlue')
        q.path('Mixer',[(0,.237,1.046),(0,.237,1.347),(0,.192,1.422),(0,.034,1.436),(0,0,1.344)],.023,J,10)
    p=f.at(-3.049,2.213,T)
    desk(p,3.397,1.271,'uBirch')
    for s in(-1,1):
        for j in range(4):
            p.ins('East | chair '+('uOlive'if j%3 else 'uSangria'),(j-1.5)*.808,.941*s,.047,.0 if s>0 else pi)
    p.ins('East | cafe cup',.113,-.209,.766)
    for x in (-3.916,-.0,3.079):
        p=f.at(x,2.398)
        p.col('Cord',0,0,2.166,.012,.37,'uSteel')
        p.col('Shade',0,0,2.041,.247,.284,'uPaper',20,.116)
        p.col('Bulb',0,0,1.916,.149,.053,'uLED')
        p.light('OPS | kitchen',0,0,1.837,92.,2.736,3.141)
    # South end is a different, smaller dining layout, seen through the corridor.
    p=W4.at(16.804,0,-T)
    shopfront(p,11.576,2.337,[(.0,1.758,2.093)],J,1.298)
    door(p,1.758,2.093,False,False,M)
    for x in(-3.386,-.112,3.16):
        cafe(p.at(x,2.636))
        p.light('OPS | end window',x,2.361,2.121,56.,2.861,3.316)
    cam(f,85,'Kitchen in a corner bay',(-.655,1.422,1.561),(3.498,2.833,1.319),18.813)
def book_routes(frame):
    # Both transfer storeys are reached across the roof terrace.
    p=climb(2)[-1]
    head=[p,(-26.537,8.764,R),(-26.136,7.746,R),(HX,6.811,R),(HX,5.442,R)]
    # The corner between the headhouse and rooflights is narrow.
    # Use a continuous route around its south edge instead.
    deck=[(-27.811,5.229,R),(-29.627,5.738,R),(-30.979,6.745,R),(-31.387,8.396,R),(-31.366,16.838,R),(-30.996,18.206,R),(-29.443,18.778,R),(-24.126,19.062,R),(-19.161,19.113,R),(-15.292,19.592,R)]
    T1=[cv(W,Q,x,y,R)for x,y in ((-.457,6.475),(0,5.428),(.0,3.581),(.0,2.091))]
    path(Q,'One Pool Street | garden to Tower 1',head+deck+T1)
    path(W,'One Pool Street | Accommodation Office',[(0,2.091,R),(1.673,1.137,R),(4.981,.88,R),(9.363,.529,R),(12.276,.118,R)])
    path(Q,'One Pool Street | terrace to Tower 2 common room',head+[(-27.642,4.162,R),(-29.854,3.425,R)]+[cv(E,Q,x,y,R) for x,y in ((-21.283,-8.677),(-16.315,-8.337),(-12.272,-8.209),(-11.091,-7.623),(-10.711,-6.251),(-10.712,-5.448),(-10.725,-.248),(-10.714,.943),(-10.823,2.08),(-12.348,2.589),(-13.012,2.592))])
    h=(S+R)/2
    path(W,'One Pool Street | sample residential landing',[(0,2.091,R),(.938,1.207,R),(1.144,.132,R),(1.147,-2.599,h),(1.024,-3.296,h),(.477,-3.743,h),(-.491,-3.779,h),(-1.114,-3.162,h),(-1.147,-2.595,h),(-1.147,.126,S),(-1.383,.717,S),(-1.871,.767,S),(-2.518,.4,S),(-3.574,.122,S),(-4.391,.013,S)])
    path(W,'One Pool Street | student bedroom study',[(-4.391,.013,S),(-6.443,.033,S),(-7.329,-.089,S),(-7.586,-.451,S)]+[cv(frame,W,x,y,.041)for x,y in ((.579,-.062),(.537,.497),(.416,1.481),(.367,2.145))])
    path(W,'One Pool Street | shared kitchen',[(-4.391,.013,S),(-10.314,.033,S),(-16.391,-.021,S),(-17.714,-.028,S),(-19.28,.226,S),(-19.943,1.116,S)])
def views():
    for f,i,title,eye,tgt,l,sh in (
        (Q3,78,'Roof garden',(-15.454,18.723,1.883),(-26.617,27.415,1.872),22.651,.044),
        (Q3,79,'Garden lab',(-21.801,31.661,1.718),(-29.767,23.418,2.052),21.634,.057),
        (W3,80,'Tower 1 entrance',(-3.413,10.273,1.763),(.311,5.503,1.774),23.124,.017),
        (W3,81,'Accommodation Office',(9.421,-.716,1.591),(13.917,.328,1.494),20.836,.069),
        (E3,82,'Common room',(-11.668,1.633,1.682),(-15.726,1.774,1.372),17.611,.043),
        (W4,83,'Tower 1 • sample landing',(-3.313,-.037,1.621),(-14.363,.047,1.477),19.734,.027),
        (E3,86,'Tower 2 threshold',(-10.692,-4.447,1.579),(-10.794,1.957,1.503),18.311,.018),
        (E3,87,'Raised beds',(-1.917,-9.419,1.574),(-14.775,-10.489,1.723),24.718,.066),
        (Q3,88,'Crown of the atrium',(-19.829,5.618,3.868),(-17.181,5.726,-.388),20.675,.0),
        (W4,89,'Corner dining room',(-19.316,.635,1.522),(-19.704,-3.342,1.41),21.876,.0)):
        cam(f,i,title,eye,tgt,l,sh,ev=.847 if i in(78,79,80,87) else None)
def build():
    sapling();roof();transfer();transfer(False);stairs();f=hall();kitchen();book_routes(f);views()
