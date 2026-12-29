"""The Prints & Drawings Room is G17 South Wing (not G17 Wilkins).
A study of the 2026 architectural exhibition with original drawing details,
cases, reading table and a small free-standing model of the Wilkins front.
"""
from gallery_common import *
from gallery_timeline import portico,folio
from gallery_ground import entrance
ZONE='62 Wilkins / 12 South Wing / '
X=54.487
S=-19.283
def install():
    cap.excavate('03 Wilkins / South Junction',(52.37,3.763,.575,56.784,7.187,4.489))
    cap.excavate('04 Quadrangle / South Wing',(52.371,-19.584,.575,56.784,4.691,4.489))
    cap.excavate('04 Quadrangle / South Wing',(52.371,-30.076,.575,66.271,-19.131,4.489))
def prints(q,w,h,seed):
    f=q.at(z=1.781)
    f.b('Backing',0,-.036,0,w,.082,h,'glPaper')
    frame(f,0,-.076,0,w+.044,.087,h+.044,.047,'glWalnut',.005)
    if seed%3==0:portico(f.at(0,-.082),w*.834,h*.653)
    elif seed%3==1:
        p=f.at(0,-.086)
        for s in(-1,1):
            p.b('Return',s*.281*w,0,0,.292*w,.013,.501*h,'glBone')
            for j in range(7):
                x=s*(.126+j*.049)*w
                p.b('Pier',x,-.018,.013*h,.01,.012,.391*h,'glInk')
                p.b('Cornice',x,-.021,.241*h,.018,.017,.059*h,'glWalnut')
        for a in(0,1):
            r=.103+.013*a
            p.path('Drum',[(r*w*cos(j*pi/21),-.033,.113*h+.281*h*sin(j*pi/21))for j in range(22)],.007,'glAsh',5)
        for i in range(5):p.b('Ruling',0,-.036,(i-16)*.022*h,w*.829,.009,.008,'glInk')
        p.b('Panel',0,-.011,-.066*h,w*.212,.016,h*.363,'glStone')
    else:
        p=f.at(0,-.086)
        for k in range(4):
            a=p.at((k%2-.5)*w*.429,-.017,z=(k//2-.5)*h*.358)
            frame(a,0,0,0,w*.392,.016,h*.318,.013,'glInk')
            a.b('Gallery plan',0,-.012,0,w*.3,.021,h*.105,'glGrey')
            for j in range(6):a.b('Column',(j-2.5)*.052*w,-.027,-.091*h,.024,.014,.041,'glInk')
            a.rod('Drum plan',(0,-.031,0),(0,-.036,0),h*.082,'glWalnut',20)
            a.rod('Oculus',(0,-.041,0),(0,-.052,0),h*.06,'glParchment',20)
    f.b('Glazing',0,-.183,0,w-.121,.009,h-.092,'clearPane')
    placard(q,w*.254,-.12,1.676-h*.5,.333,.146,'glPaper','glInk','UCL',.023,seed)
def model(p):
    p.b('Site',0,0,.015,2.334,1.178,.063,'glPaper',.014)
    p.b('College',0,.318,.177,2.16,.291,.322,'glBone')
    p.b('Dome base',0,.367,.376,.387,.253,.174,'glCove')
    p.ball('Dome',0,.238,.476,(.173,.178,.188),'glGrey',24,12)
    p.col('Lantern',0,.238,.678,.036,.082,'glBone',10)
    p.col('Drum',0,.238,.431,.217,.139,'glCove',24)
    for j in range(10):
        y=.111-.029*j
        p.b('Step',0,y,.049+.006*(9-j),.666,.037,.102-.012*j+.013,'glLatex')
        p.col('Shaft',(j-4.5)*.062,.072,.264,.019,.253,'glRelief',10)
        p.col('Capital',(j-4.5)*.062,.072,.391,.027,.023,'glRelief',10)
    p.b('Entablature',0,.145,.409,.631,.191,.041,'glLatex')
    p.b('Cornice',0,.034,.428,.648,.031,.023,'glBone')
    p.b('Plinth',0,.236,.328,2.196,.369,.031,'glLatex')
    for j in range(12):
        a=tau*j/12
        p.path('Seam',[(.174*cos(a)*cos(T*i/8),.238+.179*sin(a)*cos(T*i/8),.476+.186*sin(T*i/8)) for i in range(9)],.004,'glStone',4)
    p.b('Door',0,.136,.224,.069,.04,.141,'glGrey')
    p.shape('Pediment',[(-.318,.429),(.318,.429),(0,.497)],.021,.248,'glRelief')
    p.shape('Field',[(-.23,.441),(.23,.441),(0,.483)],.013,.026,'glBone')
    for s in(-1,1):p.rod('Rake',(0,.017,.499),(s*.326,.017,.427),.009,'glLatex',6)
    for i in(-1,1):
        p.b('Wing',1.031*i,-.114,.161,.249,.872,.286,'glBone')
        for j in range(10):
            for k in range(3):
                p.b('Opening',i*(.34+.057*j),.169,.098+.093*k,.034,.023,.041,'glGrey')
        p.b('Lodge',i*.841,-.49,.131,.183,.184,.161,'glLatex')
        for j in range(4):
            for k in(-1,1):
                p.ball('Canopy',i*(.397+j*.144),k*.09-.333,.101,(.073,.064,.063),'glBottle',8,5)
def south():
    g.group(ZONE+'Corridor past the South Junction')
    f=Room(X,7.236,pi,G)
    f.slab('Floor',-2.232,2.096,0,26.52,-.113,0,'glTerrazzo')
    f.slab('Ceiling',-2.23,2.089,.0,26.554,3.604,3.746,'glLatex')
    for s in(-1,1):
        for i in range(6):
            q=f.at(s*2.011,2.296+4.33*i,-s*T)
            q.b('Corridor',0,0,1.86,4.349,.166,3.727,'glCove')
            q.b('Skirt',0,-.118,.109,4.356,.071,.219,'glAsh')
            q.b('Picture rail',0,-.119,2.696,4.349,.091,.109,'glBone')
            if (i+(s>0))%3==0:hall_door(q.at(0,-.138),1.03,'South Wing','G',colour='glAsh',open=False,single=True)
            else:prints(q,2.231,1.239,i+int(s))
            if s<0:
                strip(f,0,2.367+4.33*i,3.593,.117,2.832,'glStrip')
                f.light('South Wing | aisle',0,2.367+4.33*i,3.319,72.,3.226,3.689)
    board(f.at(0,.334),0,0,2.824,3.841,.381,'South Wing    /    UCL Art Museum',.171,'glBlue')
    for x in(-1.691,1.691):f.col('Post',x,.334,3.229,.019,.631,J)
    g.group(ZONE+'G17 • Prints and Drawings')
    f=Room(X,S,pi,G)
    f.wall(-11.712,2.017,0,0,3.666,'glLatex',[(0,1.898,2.543)])
    entrance(f,1.878,2.502,'G17    UCL Art Museum','glAsh')
    f.b('Floor',-4.827,5.311,-.042,13.83,10.889,.083,'glReaders')
    f.b('Ceiling',-4.827,5.311,3.646,13.868,10.889,.118,'glCove')
    f.b('End wall',-4.872,10.521,1.836,13.744,.244,3.702,'glBone')
    f.b('Side',-11.618,5.285,1.838,.194,10.59,3.694,'glCove')
    f.b('Side',1.978,5.285,1.838,.194,10.59,3.694,'glCove')
    f.b('Entrance panel',1.736,3.771,1.771,.239,5.913,3.349,'glBlue')
    q=f.at(1.58,3.683,-T)
    q.txt('UCL   ART   MUSEUM',0,0,2.677,.185)
    q.txt('From Concept to Icon',0,0,2.229,.339,'glPaper')
    q.txt('Wilkins Building     /     Survey of London',0,0,1.899,.161,'glParchment')
    portico(q.at(0,0,z=1.086),2.687,1.188)
    for j in range(4):
        x=-.341-j*3.094
        q=f.at(x,10.396)
        prints(q,2.04,1.414,j)
        q.b('Skirting',0,-.024,.149,3.241,.121,.298,'glAsh')
        for y in(1.395,5.483,9.193):
            f.b('Track',x,y,3.471,2.951,.072,.092,'glInk')
            for s in(-1,1):
                f.rod('Spot',(x+.916*s,y,3.441),(x+.95*s,y+.081,3.257),.064,'glGrey',11)
                f.col('Lamp',x+.95*s,y+.081,3.243,.067,.051,'glStrip',11)
            f.light('Art Museum | spot',x,y,3.211,47.,2.37,2.008,(x,y+.73,1.191))
    for j in range(3):
        q=f.at(-11.368,1.921+3.247*j,T)
        daylight(q,0,0,2.014,1.826,2.238,2,True)
        radiator(q,0,1.876)
        q.light('Art Museum | window',0,-.611,2.226,52.,1.718,1.84,(0,-3.53,.948),(.776,.886,1.))
    for j in range(5):
        p=f.at(-10.107+1.804*j,.832)
        p.b('Print chest',0,.0,.617,1.707,1.044,1.234,'glWax')
        for k in range(12):
            p.b('Drawer',0,.569,.138+.091*k,1.647,.139,.084,'glReaders')
            for s in(-1,1):p.b('Pull',.57*s,.656,.141+.091*k,.117,.03,.021,'glGilt')
        prints(p.at(0,-.641,pi,z=.539),1.346,1.021,j+1)
    for i in range(2):
        p=f.at(-2.899,3.666+3.534*i)
        p.b('Case',0,0,.442,2.677,1.438,.884,'glCove',.011)
        p.b('Case plinth',0,0,.097,2.771,1.509,.184,'glGrey')
        p.b('Lining',0,0,.897,2.628,1.371,.036,'glPacifica')
        for s in(-1,1):
            p.b('Long pane',0,.701*s,1.348,2.681,.009,.931,'clearPane')
            p.b('End pane',1.339*s,0,1.348,.008,1.409,.931,'clearPane')
            p.b('Bronze',0,.701*s,1.814,2.709,.022,.026,'glGilt')
        p.b('Cover glass',0,0,1.814,2.677,1.415,.016,'clearPane')
        if i==0:model(p.at(z=.919))
        else:
            folio(p.at(-.531,.061,z=1.319),1.097,.716,2)
            portico(p.at(.614,.061,pi,z=1.294),1.003,.649)
            placard(p,-.531,.132,1.393,.863,.447,'glPaper','glInk','Survey of London',.054)
        placard(p,0,-.737,.667,.914,.292,'glPaper','glInk','UCL   Collection',.064)
    for y in(4.207,7.664):
        q=f.at(-7.572,y)
        q.ins('W · reading table',0,0)
        for s in(-1,1):
            for b in(-1,1):q.ins('W · chair 1',s*1.194,b*.766,0,s*T)
def views():
    path('UCL Art Museum • from South Junction to G17',[(50.14,8.516,G),(50.174,9.717,G),(50.427,10.278,G),(51.461,10.726,G),(53.497,10.723,G),(54.07,10.441,G),(X,9.796,G),(X,6.208,G),(X,-7.669,G),(X,-17.505,G),(X,-20.754,G),(X,-23.261,G),(54.967,-24.175,G),(56.341,-24.616,G),(58.051,-24.621,G),(59.352,-24.911,G),(59.713,-25.677,G),(59.765,-27.267,G),(59.409,-27.994,G),(58.184,-28.542,G)])
    O.cam(726,'South Wing · approach to G17',(X,-11.438,G+1.616),(X,-19.892,G+1.611),24.517)
    O.cam(727,'Prints & Drawings Room · from the entrance',(54.168,-20.619,G+1.681),(59.985,-25.138,G+1.271),19.871)
    O.cam(728,'Prints & Drawings Room · the Wilkins model',(56.499,-21.43,G+1.643),(57.378,-22.932,G+1.114),29.276)
    O.cam(729,'Prints & Drawings Room · open cases',(59.73,-27.683,G+1.573),(56.172,-23.755,G+1.75),21.219)
    O.cam(824,'Prints & Drawings Room · reading places',(64.738,-21.247,G+1.679),(62.249,-26.475,G+1.32),21.129)
