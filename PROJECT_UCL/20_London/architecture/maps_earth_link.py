"""Branch from the North Hall. The ramp with two steps on each side precedes
the covered link. The bridge spans an offset between the two buildings.
"""
from maps_earth import *
def wooddoor(q,z,w,h=2.42,mat=WO):
    doorway(q,z,w,h,mat,True,True,mat)
    for i in(-1,1):
        q.b('Door kick',i*w*.5,.25,z+.118,.041,.423,.136,'mpRail')
    q.b('Threshold',0,0,z+.002,w+.01,.26,.022,IRON)
def vestibule():
    group(LINK)
    q=O.at(-55.143,15.546,T)
    wooddoor(q,G,1.882,2.589)
    signs(q.at(0,-.307),'Housman Room',0,2.277,G+3.016,BLUE,.158)
    q.b('Recess',0,.026,G+2.811,2.357,.526,.421,W)
    for v in(-1,1):q.b('Jamb',v*1.121,0,G+1.367,.258,.577,2.772,W)
    # The replaced direction sign now lies above the spur to Physics.
    a=O.at(-53.769,19.738)
    signs(a,'Physics & Astronomy     /     KLB   >',0,2.193,G+2.985,'navy',.105)
    a.b('Trim',0,.023,G+2.813,2.227,.111,.031,ASH)
    # An additional sign faces the returning route, set off to one side.
    q=O.at(-52.48,25.911,-T)
    q.b('Panel',0,-.019,3.321,2.324,.049,1.381,BLUE)
    q.txt('UCL',.784,-.05,3.769,.217)
    q.txt('North Junction',-.311,-.052,3.536,.159)
    q.b('Rule',0,-.054,3.343,2.129,.009,.026,BR)
    for i,t in enumerate(('<   Physics & Astronomy','Wilkins Building    >','Housman Room    >')):
        q.txt(t,-.061,-.053,3.193-.181*i,.122)
def ramp():
    q=B;z=physics.G;u=1.852
    q.slab('Approach',-.212,1.247,-1.734,1.681,z-.221,z,S)
    q.slab('Upper floor',3.981,5.729,-1.781,1.663,u-.237,u,S)
    q.slab('Ceiling',-.109,5.81,-1.789,1.678,5.182,5.368,W)
    q.slab('Header',-.146,.256,-1.574,1.579,4.429,5.268,W)
    q.tilt('Green terrazzo ramp',(1.154,z-.099),(3.994,u-.099),0,1.122,.203,'nLino')
    for i in(-1,1):
        y=i*1.132
        q.b('Step',1.412,y,z-.031,1.317,1.163,.369,'nFlor')
        q.b('Landing',2.892,y,u-.23,2.447,1.164,.46,'nLino')
        for j in range(2):
            q.b('Edge',1.221+.45*j,y,z+.132+.154*j,.063,1.152,.043,'nSand')
        q.b('Lining',2.933,i*1.697,3.427,5.803,.161,3.982,'wallIvory')
        q.b('Facing',2.913,i*1.596,3.099,5.827,.054,.807,'erPaper')
        for x,X in ((.245,1.143),(3.988,5.589)):
            q.b('Cove',(x+X)/2,i*1.591,u+.101,X-x,.071,.189,W)
        # Central 1 m clear opening between the round black tubular rails.
        p=i*.531
        for x,H0 in ((1.056,z),(2.509,(u+z)*.5),(4.117,u)):
            q.rod('Baluster',(x,p,H0-.117),(x,p,H0+.921),.026,INK)
            q.col('Shoe',x,p,H0+.015,.058,.026,INK,9)
        q.path('Rail',[(1.082,p,z+.784),(.952,p,z+.798),(.89,p,z+.859),(.915,p,z+.906),(1.16,p,z+.922),(3.956,p,u+.921),(4.292,p,u+.931),(4.344,p,u+.892),(4.334,p,u+.802),(4.132,p,u+.785)],.03,INK,9)
        q.path('Return',[(1.044,p,z+.819),(1.978,1.417*i,u+.829),(2.05,1.513*i,u+.862)],.026,INK)
        q.path('Wall handrail',[(.871,1.539*i,z+.923),(1.171,1.539*i,z+.923),(1.719,1.539*i,u+.95),(4.308,1.539*i,u+.95)],.029,INK)
        # Open side turns from the Physics door.
        q.b('Close',.057,i*1.599,3.141,.267,.484,3.346,W)
    for x in(1.131,4.43):
        q.b('Lamp',x,.0,5.097,.224,1.407,.137,GLOW)
        q.light('KLB | link ramp',x,0,4.986,49.,1.156,1.642)
    a=q.at(5.517,0,-T)
    a.wall(-1.836,1.826,0,1.713,5.213,'wallIvory',[(0,1.234,2.427)])
    # Single clear opening of 1.18 m between the leaves when held open.
    wooddoor(a,u,1.276,2.288)
    signs(a.at(y=-.189),'Kathleen Lonsdale Building',0,2.18,u+2.816,BLUE,.127)
    a.b('Trim',0,0,u+2.332,1.323,.233,.152,WO)
def bridge():
    f=C
    # The axis changes slightly after the second landing. The cover extends
    # into the KLB masonry to avoid a crack at the oblique junction.
    f.tilt('Floor',(-.334,1.743),(CL+.016,LG-.104),0,2.632,.216,'nLino')
    f.tilt('Soffit',(-.353,5.075),(CL,5.143),0,2.742,.331,W)
    f.tilt('Cover',(-.233,5.315),(CL-1.092,5.379),0,2.921,.208,'lead')
    f.b('Shadow under link',(CL-1.871)*.5,0,1.557,CL-1.681,2.741,.22,'stock')
    cutx=9.119
    for i in(-1,1):
        m=i*1.251
        for x,X in (((-.119,cutx-.781),(cutx+.781,CL+.118)) if i==1 else ((-.199,CL+.143),)):
            f.b('Enclosure',.5*(x+X),m,3.106,X-x,.192,3.363,W)
            f.tilt('Skirting',(x,floor_at(x)+.081),(X,floor_at(X)+.081),i*1.14,.037,.161,'erSmoke')
            f.b('Protection',.5*(x+X),i*1.132,2.981,X-x,.053,.095,ASH)
            f.b('Rail',.5*(x+X),i*1.156,4.776,X-x,.062,.279,PAPER)
        f.b('Outer fascia',.5*(CL-1.422),i*1.314,4.91,CL-1.064,.174,.667,'stock')
    f.b('Lintel',cutx,1.251,4.467,1.609,.182,.707,W)
    # The upper ASCR door opens into the dining area.
    a=f.at(cutx,1.245)
    wooddoor(a,U,1.444,2.197)
    signs(a.at(y=-.136),'ASCR',0,1.304,4.651,BLUE,.146)
    for i in(-1,1):
        a.b('Door reveal',i*.793,.351,3.323,.13,.577,2.785,W)
    a.b('Return head',0,.331,4.427,1.653,.624,.511,W)
    a.b('Threshold',0,.364,U-.093,1.693,1.133,.201,S)
    # Restrained fittings along the covered way.
    for j in range(7):
        x=1.051+j*2.392
        f.b('Ceiling LED',x,0,4.866,.986,.141,.083,GLOW)
        f.light('KLB | crossing',x,0,4.724,47.3,1.99,1.52)
        if j in (1,4):
            p=f.at(x,-1.134,pi,floor_at(x))
            notice(p,'Earth Sciences',2.64,456+j,BLUE)
        if j in(1,5):
            p=f.at(x,1.142)
            for dx in(-1,0,1):
                q=p.at(dx*.951)
                q.b('Frame',0,.0,3.704,.796,.081,1.211,WO)
                q.b('Mount',0,-.042,3.704,.73,.016,1.142,W)
                q.b('Poster',0,-.056,3.731,.622,.011,.979,BLUE)
                for h in range(6):
                    q.rod('Strata',(-.31,-.069,3.593+.067*h),(.31,-.069,3.57+.086*h),.02,ASH if h%2 else W,5)
                q.txt(('Geology','Minerals','Fieldwork')[dx+1],0,-.071,4.123,.082)
    for x in (1.365,6.867,12.493):
        f.b('Expansion bead',x,.0,4.909,.134,2.436,.126,'erPaper')
        for j in(-1,1):f.b('Joint',x,j*1.107,3.471,.134,.073,3.007,'erPaper')
    # Second set of glazed timber doors. Used to enter from the corner.
    q=K.at(JOINT,17.966,pi)
    q.wall(-1.632,1.812,0,LG-.09,5.287,W,[(0,1.294,2.383)])
    wooddoor(q,LG,1.274,2.261)
    signs(q.at(y=-.158),'Earth Sciences',0,1.634,LG+2.725,BLUE,.137)
    q=q.at(0,.131,pi)
    signs(q,'Wilkins Building',0,1.687,LG+2.672,BLUE,.139)
def views():
    shot(O,1760,'North Junction | two branches',(-51.994,15.418,2.307),(-55.977,16.012,2.492),18.62)
    shot(B,1761,'Kathleen Lonsdale | central slope',(-.816,.026,3.208),(3.511,.151,2.954),19.671)
    shot(B,1762,'North Junction | return to Physics',(4.69,.451,3.469),(-1.129,-.123,2.766),20.271)
    shot(C,1763,'ASCR and the passage to Earth Sciences',(1.036,.082,3.518),(9.366,.308,3.371),24.567)
    shot(C,1764,'Upper ASCR entrance',(7.493,-.776,3.669),(9.434,1.503,3.678),18.754)
    shot(C,1765,'Earth Sciences | the end of the bridge',(13.652,.693,3.614),(17.286,.055,3.431),22.431)
    a=[(-53.769,24.479,physics.G),(-53.854,24.962,physics.G),(-54.103,25.394,physics.G),(-54.596,25.61,physics.G)]
    a+=[B.p(x,0,z)for x,z in ((.337,physics.G),(1.128,physics.G),(4.001,1.852),(5.622,1.852))]
    a+=[C.p(x,0,floor_at(x))for x in (.419,8.332,14.233,16.674)]
    a+=[K.p(JOINT,y,LG)for y in(17.66,16.165,13.176)]
    globalwalk('KLB | covered passage from Physics',a)
    a=[C.p(x,y,floor_at(x)) for x,y in ((6.131,.051),(7.819,.049),(8.498,.081),(8.855,.32),(9.051,.633),(9.112,1.429))]
    a+=[H.p(14.586,y,U)for y in(.345,1.239,3.783)]
    globalwalk('Housman Room | ASCR from the covered passage',a)
def build():
    vestibule();ramp();bridge();views()
