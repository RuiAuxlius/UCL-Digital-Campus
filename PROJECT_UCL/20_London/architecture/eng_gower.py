"""Gower Street: Simpson's Anatomy and Corfiato's joined Darwin/Roberts ranges.
Survey of London Monograph 19 figures 112, 116, 117, 122, 123, 146. See eng_sources.md.
"""
from eng_lib import *
A=ZONE+'Anatomy / '
D=ZONE+'Darwin / '
L=ZONE+'Roberts west wing / '
R=Random(1923)
AX=97.87
AN=Face(AX,-65.503,-.00636)
AS=3.332
def cornice(f,w,z,t=.016):
    for h,d,c,m in [(-.328,.214,.085,'stoneDoll'),(-.202,.229,.155,'stone'),(-.093,.317,.057,'trim'),(0,.385,.107,'pale'),(.109,.469,.101,'stoneDoll'),(.188,.559,.049,'trim')]:
        f.b(0,t+d*.473,z+h,w+d*.65,d,c,m,'Cornice',.005)
def corinthian():
    with kit('Anatomy capital'):
        f=Face(0,0)
        for z,d,w,h,m in ((0,.165,.508,.071,'stone'),(.086,.191,.534,.064,'trim'),(.297,.228,.534,.401,'stoneDoll'),(.515,.286,.707,.084,'pale'),(.601,.364,.797,.082,'trim')):
            f.b(0,d*.42,z,w,d,h,m,'Capital')
        for j in range(7):
            x=(j-3)*.082
            f.poly([(x-.03,.107),(x+.023,.116),(x+.036,.252),(x+.063,.36),(x,.291),(x-.056,.34)],.183,.262,'trim','Acanthus')
            f.rod((x,.267,.139),(x,.274,.311),.011,'stoneDoll')
        for s in (-1,1):
            boss(f,s*.244,.289,.415,.109,.122,'pale',11)
            ring(f,s*.244,.302,.415,.077,.014,'stoneDamp',12)
            boss(f,s*.244,.316,.415,.036,.028,'stone',8)
        boss(f,0,.307,.443,.047,.041,'trim')
    with kit('Console'):
        f=Face(0,0)
        f.b(0,.188,0,.178,.326,.251,'trim','Bracket')
        for z,r in ((-.102,.066),(.102,.104)):
            boss(f,0,.354,z,r,.17,'stoneDoll')
            ring(f,0,.376,z,r*.729,.012,'pale')
            boss(f,0,.389,z,r*.333,.024,'stone')
    with kit('Rosette'):
        f=Face(0,0)
        for j in range(7):
            a=tau*j/7
            f.poly([(0,0),(.091*cos(a-.28),.091*sin(a-.28)),(.127*cos(a),.127*sin(a)),(.09*cos(a+.28),.09*sin(a+.28))],0,.033,'trim','Petal')
        boss(f,0,.063,0,.041,.042,'stoneDoll',8)
    with kit('Railing panel'):
        f=Face(0,0)
        for s in (-1,1):
            f.b(0,0,.623+s*.357,1.558,.044,.042,'iron','Rail')
            f.rod((s*.777,0,.265),(s*.777,0,.99),.021,'iron',7)
            for k in (-1,1):f.rod((s*.725,0,.636+k*.327),(0,0,.636-k*.015),.014,'iron')
        ring(f,0,0,.628,.146,.017,'iron',13)
        boss(f,0,.039,.633,.044,.079,'lead')
        for x in (-.551,.551):boss(f,x,.032,.626,.03,.063,'iron')
def pediment(f,z,w,h,t=.314,m='stone'):
    f.poly([(-w*.5,z),(w*.5,z),(0,z+h)],0,t,m,'Tympanum')
    for s in (-1,1):
        for Z,T,b,H,M in [(0,t,.074,.149,'stoneDoll'),(.108,t+.044,.164,.102,'trim'),(.191,t+.083,.231,.067,'pale')]:
            f.poly([(0,z+h+Z),(0,z+h+Z+H),(s*(w*.5+b),z+Z+H),(s*(w*.5+b),z+Z)],T-.15,T,M,'Raking cornice')
def anatomy_light(f,w,z,h,first=False,vent=False,quality=1):
    # Recessed sash. The masonry is built in pieces on all four sides of the opening.
    g=R.choices(('windowGrey','windowAmber','darkglass','glowCurtain'),(6,4,7,1))[0]
    f.b(0,-.154,z,w,.062,h,g,'Dark pane')
    relief(f,0,-.077,z,w,h,'sash',.072,.091,'Sash')
    f.b(0,-.047,z,.089,.067,h-.072,'sash','Central stile')
    if h>1.93:
        f.b(0,-.054,z+h*.167,w-.099,.059,.096,'sash','Meeting rail')
        if first:
            for s in (-1,1):f.b(0,-.039,z+.509+s*.514,w-.151,.049,.025,'trim','Sash bar')
        if vent:
            f.b(0,-.028,z+h*.323,w-.12,.071,h*.287,'lead','Vent')
            for j in range(8):f.b(0,.019,z+h*.207+j*.081,w-.102,.082,.028,'steel','Louvre')
    if quality:
        relief(f,0,.063,z,w+.144,h+.162,'stoneDoll',.083,.213,'Internal reveal')
        relief(f,0,.121,z,w+.293,h+.293,'trim',.076,.132,'Moulded architrave')
        relief(f,0,.134,z,w+.334,h+.346,'stone',.034,.045,'Outer moulding')
        f.b(0,.129,z-h*.5-.105,w+.491,.434,.111,'trim','Canted sill',.005)
    if first:
        for s in (-1,1):snap(f,'Console',s*(w*.5+.082),.041,z+h*.5+.192,.813)
        f.b(0,.214,z+h*.5+.464,w+.599,.465,.136,'stoneDoll','Hood')
        f.b(0,.221,z+h*.5+.581,w+.731,.522,.079,'trim','Cap')
def anatomy_frame():
    group(A+'Ribbed stone and recessed lights')
    p=WAYS[27702997]['xy']
    upper=[(x,max(y,-65.025)) for x,y in p]
    prism('Upper Anatomy',upper,4.643,17.544,'stockUmber')
    # Leave the South Gate corridor untouched below 4.64 m. The principal hall follows the documented east-west axis.
    block('North rooms',80.578,95.638,-65.186,-27.835,-.092,4.644,'stockUmber')
    block('Teaching rooms',99.541,120.576,-65.212,-57.064,-.092,4.647,'stockUmber')
    block('Hall return',95.311,120.616,-49.834,-48.524,-.092,4.651,'stockUmber')
    block('End range',106.739,120.576,-57.347,-49.779,-.092,4.661,'stockUmber')
    block('Lower wing',110.43,121.533,-49.289,-46.559,-.092,4.66,'stockUmber')
    block('Hall side',95.171,96.343,-65.263,-57.249,-.226,4.648,'stockUmber')
    p=AN
    # Seven central bays including the entrance, rusticated base, plain rhythm above.
    for i in range(-6,7):
        f=p.offset(i*AS)
        emphasised=abs(i)<=1
        if emphasised:f=f.offset(0,.293)
        left=-AS/2;right=AS/2
        if i==-5:left=-.599
        if i==6:right=2.659
        for j,(bot,top,h,w,z) in enumerate(((0,4.778,2.332,1.628,2.353),(4.778,9.444,2.942,1.577,6.889),(9.444,13.877,2.12,1.539,11.214),(13.877,17.611,1.384,1.644,15.395))):
            if i==-6 and j==0:continue
            if i==0 and j==0:continue
            if i==-5 and j>0:left=-AS/2
            if i==0 and j in (1,2):w=1.811
            q=f if (j<3 or not emphasised) else p.offset(i*AS)
            # Course offsets leave the glazing line some 17cm behind the main façade.
            def stone(lo,hi,a,b):
                if hi<=lo:return
                t=.027
                if j==0:
                    n0=floor(a/.398);n1=ceil(b/.398)
                    for k in range(n0,n1):
                        d=max(a,k*.398+.009);e=min(b,(k+1)*.398-.009)
                        q.l((lo+hi)/2,-.373,d,e,hi-lo,.844,'stone','Rusticated course')
                else:
                    q.l((lo+hi)/2,-.387,a,b,hi-lo,.817,'stone','Portland stone')
            stone(left,-w*.5,bot,top);stone(w*.5,right,bot,top)
            stone(-w*.5,w*.5,bot,z-h/2);stone(-w*.5,w*.5,z+h/2,top)
            anatomy_light(q,w,z,h,j==1,j==0 and i==5)
            if j==1 and abs(i) in (1,6):pediment(q,z+h/2+.593,2.214,.384,.45)
            if j==1 and abs(i) in (1,6):
                for side in (-1,1):
                    for k in range(10):
                        q.b(side*1.256,.096,5.217+.403*k,.487,.153,.382,'stone','Quoin')
        if i<6 and i!=-2:
            u=(i+.5)*AS
            for z,h,w,m in ((9.259,8.072,.413,'stone'),(5.327,.164,.598,'trim'),(5.213,.155,.689,'stoneDoll')):
                p.b(u,.124,z,w,.241,h,m,'Pilaster')
            snap(p,'Anatomy capital',u,.086,13.033,.893)
        if i<6:
            p.b((i+.5)*AS,.124,15.943,.228,.178,3.308,'pale','Attic pilaster')
    p.b(-18.01,.057,4.733,4.126,.525,.41,'stone','South Gate bridge')
    for z,w,t in [(4.816,44.52,.105),(13.748,44.52,.069),(17.327,44.47,.029)]:cornice(p.offset(.403),w,z,t)
    for s in (-1,1):
        q=p.offset(s*5.126,.261)
        q.l(0,0,4.888,13.164,.633,.554,'trim','End pier')
        snap(q,'Anatomy capital',0,.186,12.967,1.264)
        q.b(0,.062,5.048,.867,.793,.433,'stone','Base block')
    group(A+'Central pediment and balcony')
    for s in (-1,1):
        q=p.offset(s*1.735,.556)
        q.l(0,0,5.193,12.904,.744,.698,'trim','Corinthian pier')
        for j in range(7):
            q.b((j-3)*.093,.349,9.114,.027,.031,7.407,'stoneDoll','Fluting')
        snap(q,'Anatomy capital',0,.291,12.861,1.359)
        for k in range(3):q.b(0,.077,5.18+k*.128,.921-k*.051,.997-k*.066,.112,'stone','Base moulding')
    p.b(0,.434,14.056,10.945,1.117,.914,'stone','Inscribed frieze')
    for z in (13.672,14.523):
        p.b(0,.608,z,11.074,1.063,.112,'trim','Cornice')
    for i in range(64):p.b((i-31.5)*.168,1.013,14.365,.094,.224,.137,'pale','Dentil')
    for i in range(15):
        snap(p,'Rosette',(i-7)*.661,.996,13.981,1.176)
    pediment(p,14.541,11.164,2.259,1.049)
    for i in range(2):
        z=15.249+i*.109
        ring(p,0,1.075,z,.323+i*.079,.043,'trim',23)
    for s in (-1,1):
        q=p.offset(s*5.029)
        for i in range(7):
            a=.101+.135*i
            q.rod((0,1.077,14.735),(s*.316*cos(a),1.077,14.735+.88*sin(a)),.052,'trim',5,.008)
    p.b(0,.728,4.986,3.651,1.381,.168,'trim','Balcony deck')
    for s in (-1,1):p.b(1.514*s,1.237,5.501,.308,.366,.964,'stone','Balcony end')
    p.b(0,1.284,5.934,3.223,.279,.136,'trim','Balustrade coping')
    for i in range(7):
        x=(i-3)*.371
        for z,r,h,r2 in ((5.146,.124,.106,.128),(5.261,.085,.131,.11),(5.442,.124,.211,.061),(5.638,.071,.191,.092),(5.793,.114,.11,.119)):
            cyl('Turned stone',p.p(x,1.282,z),r,h,'trim',11,r2)
def anatomy_portal():
    group(A+'Inscribed entrance')
    f=AN.offset(0,.324)
    # Three low granite treads and a return facing Gower Street.
    for i in range(3):
        h=.151*(i+1)
        f.b(0,1.662-.315*i,h/2,2.288,.325,h,'step','Threshold')
    f.b(0,-.11,.346,1.997,.438,.214,'step','Entrance saddle')
    f.b(0,.427,.219,2.776,1.024,.467,'step','Landing')
    for s in (-1,1):
        f.b(1.236*s,1.132,.593,.364,1.364,1.184,'stone','Cheek')
        f.b(1.236*s,1.169,1.211,.412,1.509,.099,'stoneDoll','Coping')
        f.b(1.354*s,-.218,2.271,.737,1.013,4.606,'stone','Entrance pier')
        for i in range(3):
            f.b(s*(.954+.096*i),.162+i*.058,2.291,.089,.312,3.786,'trim','Moulded jamb')
            f.b(0,.178+i*.058,3.992+i*.082,1.97+.199*i,.364,.083,'trim','Moulded lintel')
        for j in range(19):snap(f,'Rosette',s*1.109,.427,.618+.172*j,.578)
        q=f.offset(1.328*s,.364)
        q.b(0,.191,4.112,.278,.449,.968,'stone','Carved corbel')
        for z,r in ((3.692,.123),(4.482,.212)):
            boss(q,0,.507,z,r,.259,'trim')
            for k in range(19):
                a=k*.526;b=a+.536;A0=r*.82*(1-k*.042);B0=r*.82*(1-(k+1)*.042)
                q.rod((A0*cos(a),.519,z+A0*sin(a)),(B0*cos(b),.519,z+B0*sin(b)),.012,'stoneDamp',5)
        q.rod((0,.402,3.734),(0,.544,4.302),.036,'trim')
    f.b(0,-.149,4.446,2.101,.991,.783,'stoneDoll','Frieze')
    f.b(0,.29,4.717,3.308,.816,.162,'trim','Hood')
    for j in range(29):f.b((j-14)*.086,.451,4.589,.054,.192,.091,'trim','Dentil')
    tone(f,'ANATOMY',0,.365,4.366,.29,'soot')
    for s in (-1,1):snap(f,'Rosette',s*.934,.359,4.36,1.218)
    f.b(0,-.053,3.427,1.891,.092,1.09,'darkglass','Fanlight')
    relief(f,0,.021,3.436,1.964,1.125,'oakDark',.098,.151)
    for j in range(8):
        x=(j-3.5)*.216
        f.rod((x,.076,2.964),(x,.076,3.891),.014,'brass')
        for k in range(2):
            ring(f,x,.093,3.193+k*.445,.089,.016,'bronze')
            snap(f,'Rosette',x,.109,3.192+k*.445,.541)
    for s in (-1,1):
        q=f.offset(.886*s,-.061,-s*pi/2)
        for a in (-.413,.413):q.b(-s*.431+a,0,1.668,.071,.083,2.438,'oakDark','Door')
        for z,h in ((.532,.153),(1.421,.121),(2.806,.151)):
            q.b(-s*.433,0,z,.852,.107,h,'oakMid','Door rail')
        q.b(-s*.436,0,.972,.799,.073,.811,'oakMid','Panel')
        q.b(-s*.436,0,2.109,.798,.025,1.317,'clearPane','Light')
        barrel(q,-s*.733,-.042,1.516,-.087,.575,'brass')
    q=f.offset(-1.968,.177)
    q.b(0,0,2.286,1.032,.093,.398,'navy','Plaque')
    tone(q,'Anatomy',-.118,.053,2.289,.118,'inkwhite')
    tone(q,'UCL',.347,.053,2.242,.109,'inkwhite')
    # Decorative cross and circle railings, separated from the stone by a narrow walk.
    for lo,hi in ((-17.093,-1.351),(1.351,22.428)):
        w=hi-lo;n=round(w/1.562)
        for i in range(n):snap(AN,'Railing panel',lo+(i+.5)*w/n,1.616,.081,(w/n/1.55,1,1))
        for z,r in ((.256,.033),(1.134,.041)):AN.rod((lo,1.616,z),(hi,1.616,z),r,'iron',9)
        AN.b((hi+lo)/2,1.616,.115,w,.254,.173,'stoneDamp','Sill')
        for i in range(n+1):
            x=lo+w*i/n
            AN.b(x,1.618,.668,.052,.052,.952,'iron','Post')
            boss(AN,x,1.679,1.055,.063,.117,'lead')
        AN.b((lo+hi)*.5,.795,.033,w,1.399,.065,'lead','Mesh walk')
        for i in range(ceil(w/.244)):AN.b(lo+i*.244,.781,.066,.019,1.293,.021,'aluminiumPewter','Drain')
    for a in (2.645,5.472,8.254,9.044,12.762,17.661):
        for s in (-1,1):
            if s<0 and a>15:continue
            AN.rod((a*s,.621,.361),(a*s,.621,1.052),.019,'brushedMetal')
    for lo,hi in ((-16.921,-2.08),(2.08,22.306)):AN.rod((lo,.621,1.043),(hi,.621,1.043),.024,'brushedMetal')
def anatomy_roof():
    group(A+'Attic and rear additions')
    f=AN.offset(.387)
    f.b(0,-1.609,18.394,44.627,3.779,1.537,'stone','Veranda parapet')
    for j in range(15):
        f.b((j-7)*3.158,-.052,19.827,.332,.457,1.979,'stone','Veranda column')
    f.b(0,-2.093,19.536,44.018,.291,3.841,'darkglass','Recessed range')
    for j in range(36):f.b((j-17.5)*1.222,-1.903,19.834,.039,.096,1.822,'lead','Casement')
    f.b(0,-1.084,20.649,44.811,3.289,.202,'stoneDamp','Veranda roof')
    f.b(0,-8.799,19.501,43.817,13.237,3.976,'stockSoot','Upper rooms')
    f.b(0,-9.283,21.497,43.972,13.182,.171,'lead','Lead roof')
    plant(84.136,-54.716,21.585,10.041,5.22,1.683)
    plant(104.188,-54.998,21.585,18.619,5.17,1.735)
    plant(85.74,-38.014,17.535,10.471,11.186,3.152)
    # The curved screen on the east face. Apertures are a geometric approximation.
    for j in range(12):
        a=(j-5.5)*.214
        f=Face(85.414,-30.987,pi+a).offset(0,3.721)
        f.b(0,.135,13.326,.812,.136,5.372,'brass','Screen')
        for k in range(5):f.b((k-2)*.155,.217,13.326,.031,.041,5.281,'metalOld','Flute')
    for i in range(18):
        x=77.224+i*2.421
        for j in range(4):
            z=3.183+j*4.174
            if x<95:f=Face(x,-27.796,pi)
            elif x>110.5:f=Face(x,-46.523,pi)
            else:continue
            if x<80.6 and j==0:continue
            if z>10.415 and x<90:continue
            f.b(0,.069,z,1.563,.165,2.194,'glass','Rear sash')
            relief(f,0,.141,z,1.612,2.247,'sash')
            f.b(0,.181,z,.065,.111,2.149,'sash','Stile')
            f.b(0,.181,z+.286,1.523,.072,.072,'sash','Rail')
def anatomy_hall():
    group(A+'Oak lobby and hall')
    z=.453
    tiles(96.216,99.731,-65.657,-57.031,z,'terrazzo',.421)
    tiles(95.26,106.831,-57.07,-49.77,z,'terrazzo',.469)
    # Public hallway off Gower, then the transverse corridor. Plan after Survey fig 117.
    for x,s in ((96.338,1),(99.528,-1)):
        q=Face(x,-61.473,s*pi/2)
        q.b(0,0,2.536,8.388,.14,4.291,'wallIvory','Inner plaster')
        q.b(0,.094,1.376,8.382,.126,1.876,'oakDark','Dado')
        for j in range(11):
            u=(j-5)*.748
            for h,v in ((.434,.768),(1.121,1.639)):
                q.b(u,.178,v,.663,.062,h,'oakMid','Raised panel')
                relief(q,u,.213,v,.656,h,'oakDark',.031,.045,'Panel bead')
        for v in (.537,.972,2.304):q.b(0,.179,v,8.39,.101,.087,'oakDark','Rail')
        for j in (-2.239,1.371):
            q.b(j,.085,3.166,1.121,.032,1.149,'oakMid','Frame')
            q.b(j,.114,3.16,1.019,.035,1.052,'gCanvas','Ground')
            for k in range(11):
                u=k*.076-.39
                q.rod((j+u,.134,2.731),(j+u*.199,.134,3.575),.005,'teal')
            tone(q,'UNIVERSITY COLLEGE LONDON',j,.144,2.663,.031,'engSlate')
    for lo,hi in ((96.293,96.942),(98.769,99.608)):
        block('Inner reveals',lo,hi,-65.774,-65.277,.437,4.754,'oakDark')
    block('Door head',96.342,99.571,-65.624,-65.326,2.831,4.699,'oakMid')
    block('Ceiling',96.344,99.596,-65.643,-57.072,4.515,4.662,'plasterWhite')
    for y in (-64.112,-61.261,-58.291):
        box('Cross rib',(97.933,y,4.427),(3.221,.143,.204),'oakDark')
        beam('Pendant',(97.973,y,4.433),(97.973,y,3.724),.018,'brass')
        cyl('Collar',(97.973,y,3.726),.089,.104,'brass',10)
        sphere('Globe',(97.973,y,3.442),.239,'opalWarm',12,7)
        area('Entrance hall',(97.973,y,3.142),44,1.286,1.731)
    # Transverse corridor, partial open well with half landing. Upper floors remain closed.
    for x,y,a,w in ((95.71,-53.321,pi/2,7.395),(101.327,-49.862,0,10.78),(106.652,-53.451,-pi/2,7.478),(103.121,-57.122,pi,7.059)):
        q=Face(x,y,a)
        q.b(0,0,2.519,w,.121,4.457,'wallIvory','Hall')
        q.b(0,.071,1.114,w,.089,1.411,'oakMid','Panelling')
        for j in range(round(w/.635)):
            u=-w/2+.31+j*.635
            relief(q,u,.128,1.198,.579,1.174,'oakDark',.047,.028,'Panel bead')
        q.b(0,.106,1.858,w,.151,.073,'oakDark','Cap rail')
    f=Face(97.971,-49.982)
    f.b(0,.076,2.937,3.101,.115,1.172,'oakDark','Wall inscription')
    tone(f,'ANATOMY',0,.144,3.073,.333,'brass')
    tone(f,'UNIVERSITY   COLLEGE   LONDON',0,.146,2.646,.087,'gIvory')
    for i in range(12):
        x=100.717+i*.294;h=z+(i+1)*.156
        box('Stair',(x,-55.57,h-.124),(.299,1.551,.244),'step')
        box('Nose',(x-.133,-55.57,h+.003),(.039,1.55,.006),'brass')
        for s in (-1,1):cyl('Baluster',(x,-55.57+s*.762,h+.471),.022,.922,'oakDark',8)
    block('Half landing',104.094,106.766,-56.41,-50.208,2.136,2.329,'step')
    for s in (-1,1):
        beam('Rail',(100.613,-55.57+s*.762,z+1.036),(104.191,-55.57+s*.762,z+2.898),.056,'oakDark',9)
    for i in range(12):
        x=104.102-i*.293;h=2.328+(i+1)*.169
        box('Return',(x,-51.124,h-.124),(.303,1.67,.26),'step')
        for s in (-1,1):cyl('Baluster',(x,-51.124+s*.811,h+.481),.019,min(.987,4.668-h),'oakDark',7)
    for i in range(9):cyl('Landing rail',(104.152,-54.697+i*.329,2.808),.022,.958,'oakDark',7)
    beam('Handrail',(104.152,-54.697,3.272),(104.152,-52.047,3.272),.051,'oakDark')
    block('Closed stair top',100.399,104.264,-56.357,-54.792,z,1.092,'step')
    block('Soffit',95.682,106.726,-57.168,-49.625,4.593,4.731,'plasterWhite')
    for x in (97.951,102.394,105.613):
        sinklamp(x,-53.232,4.591,.186)
        area('Hall',(x,-53.46,4.442),92,2.751,3.392)
    # Step-free width is not implied in the virtual route.
    route('Anatomy • oak-panelled entrance hall',[(97.859,-69.276,1.637),(97.86,-67.845,1.637),(97.859,-66.957,2.082),(97.859,-64.785,2.082),(97.957,-59.118,2.082),(98.12,-54.707,2.082),(98.929,-53.436,2.082),(101.903,-53.274,2.082)])
def build():
    corinthian();anatomy_frame();anatomy_portal();anatomy_roof();anatomy_hall();darwin_shell();darwin_rear()
    camera(415,'Anatomy • oak lobby',(97.937,-64.189,2.091),(98.077,-56.878,2.138),20)
    camera(217,'Darwin • along Gower Street',(117.834,-81.421,1.883),(148.495,-65.908,8.79),26)
    camera(218,'Darwin • the former porch',(175.332,-73.998,1.883),(171.063,-67.469,2.613),24)
    camera(219,'Roberts • corner of Torrington Place',(249.627,-78.767,2.359),(229.506,-63.344,9.226),20)
    camera(215,'Anatomy • Gower Street',(112.703,-81.915,1.749),(96.832,-65.577,8.229),21)
    camera(216,'Simpson • the carved doorcase',(95.471,-71.766,2.139),(97.985,-65.717,2.987),23)
def sash_kits():
    for kind in ('D','R'):
        for j,m in enumerate(('darkglass','windowGrey','glowCurtain','windowAmber','glass')):
            with kit('Corfiato '+kind+m):
                f=Face(0,0);w=1.98 if kind=='D' else 2.319
                f.b(0,-.169,0,w,.043,2.137,m,'Recessed light')
                for s in (-1,1):
                    f.b(s*(w/2+.033),-.073,0,.095,.227,2.166,'stoneDamp','Reveal')
                    f.b(0,-.082,s*1.077,w+.166,.221,.066,'stoneDamp','Soffit')
                    f.b(s*(w*.5+.062),.059,0,.091,.103,2.344,'stoneDoll','Raised architrave')
                    f.b(0,.059,s*1.126,w+.215,.096,.094,'stoneDoll','Raised architrave')
                f.b(0,.044,-1.112,w+.263,.326,.063,'stoneDoll','Sill')
                relief(f,0,-.089,0,w,2.071,'steel',.053,.097,'Galvanized frame')
                for s in (-1,1):
                    f.b(w*s/6,-.074,.013,.047,.069,2.017,'brushedMetal','Mullion')
                    f.b(w*s/6+.037,-.053,-.038,.027,.069,2.009,'lead','Shadow')
                f.b(0,-.062,-.664,w,.073,.049,'brushedMetal','Ventilator rail')
                f.b(0,-.094,-.853,w*.939,.069,.312,'aluminiumPewter','Opaque panel')
                for i in range([0,4,7,12,18][j]):
                    f.b(0,-.129,.956-i*.082,w-.064,.022,.026,'sash' if j==2 else 'lead','Venetian blind')
                if j in (1,2):
                    for k in range(3):f.b((k-1)*w/3,-.077,.867,.281,.023,.029,'opalGlow' if j==2 else 'steel','Reflected light')
    with kit('Typical low light'):
        q=Face(0,0)
        q.b(0,-.091,.538,1.814,.096,.819,'darkglass','Low light')
        for k in range(8):q.b(0,-.016,.171+k*.091,1.738,.11,.036,'iron','Louvre')
        relief(q,0,.063,.536,1.917,.858,'granite',.071,.186)
def front_run(f,n,W,kind='D',start=0):
    # West elevation follows fig 122 (three exposed upper rows above the coursed base).
    w=1.98 if kind=='D' else 2.319
    for i in range(n):
        x=((i+.5)/n-.5)*W
        q=f.offset(x)
        porch=kind=='D' and i in (13,14) and start==0
        if porch:q=q.offset(0,1.203)
        if kind=='R' and start==0 and i<3:q=q.offset(0,.244)
        H=W/n
        if not porch:
            q.b(0,-.326,2.573,H,.093,5.179,'stoneDamp','Inner sill wall')
            snap(q,'Typical low light',0,.001,0)
            for k in range(13):
                a=k*.386+.011;b=(k+1)*.386-.011
                for s in (-1,1):
                    q.l(s*(H+w)*.25,-.222,a,b,(H-w)*.5-.008,.546,'stone','Rusticated ashlar')
                if 5<=k<=9 or k<=2:continue
                q.l(0,-.222,a,b,w+.012,.546,'stone','Rusticated ashlar')
            m=R.choice(('windowGrey','windowGrey','glass','glowCurtain','darkglass'))
            snap(q,'Corfiato '+kind+m,0,-.027,2.895,(1,1,.911))
            for z,d,h,m in ((4.708,.165,.104,'trim'),(4.792,.212,.059,'stoneDoll'),(4.869,.236,.091,'stone')):
                q.b(0,d*.5,z,H,d,h,m,'Band')
            q.b(0,-.196,1.112,w,.466,.243,'stone','Low head')
            if kind=='D' and i in range(4,13):
                q.b(-1.429,.079,1.982,.161,.261,.538,'step','Mounting block')
        for j in range(3):
            z=7.196+j*4.106
            for s in (-1,1):
                q.b(s*(H+w)*.25,-.232,z,(H-w)*.5-.008,.513,4.106,'stone','Pier')
                q.b(0,-.232,z+s*1.559,w+.01,.511,.989,'stone','Spandrel')
            m=R.choices(('darkglass','windowGrey','windowAmber','glass','glowCurtain'),(14,21,7,17,4))[0]
            snap(q,'Corfiato '+kind+m,0,-.022,z)
        q.b(0,-.224,5.027,H,.492,.312,'stone','Band')
        q.b(0,-.238,17.835,H-.005,.514,.761,'stone','Parapet')
        q.b(0,-.139,18.264,H,.519,.136,'stoneDoll','Coping')
        if i%4==1:q.b(-H*.5,.048,11.619,.034,.051,13.426,'stoneDamp','Movement joint')
        # Recessed attic and green copper coping, mechanical floor set further back.
        q.b(0,-1.234,19.077,H-.402,.187,2.197,'darkglass','Attic')
        for j in range(4):q.b((j-1.5)*H*.222,-1.109,19.181,.061,.091,1.942,'aluminiumPewter','Frame')
        q.b(-H*.5,-.818,19.143,.561,1.691,2.258,'stone','Veranda column')
        q.b(0,-.624,20.306,H,1.941,.158,'stoneDoll','Canopy')
        q.b(0,.336,20.332,H,.079,.176,'patina','Flashing')
        for s in (-1,1):
            q.b(H*.278*s,-.231,20.921,.033,.039,1.144,'steel','Roof guard')
        for z in (20.772,21.446):q.b(0,-.232,z,H,.04,.041,'steel','Rail')
def darwin_case():
    group(D+'Former entrance and display')
    f=Face(171.096,-67.179,-.0056)
    for s in (-1,1):
        f.b(3.513*s,-1.332,11.606,.19,2.512,13.402,'stone','Return wall')
    f.b(0,-.55,4.822,7.433,2.916,.539,'stone','Projecting hood')
    for i in range(8):
        for j in range(3):
            f.b((i-3.5)*.897,-1.411+j*.911,4.518,.791,.792,.092,'stoneDamp','Coffer')
            f.b((i-3.5)*.897,-1.411+j*.911,4.468,.631,.636,.031,'pale','Soffit')
    f.b(0,.893,4.495,7.454,.427,.291,'stoneDoll','Drip mould')
    for s in (-1,1):
        f.b(s*3.29,-.125,2.231,.759,2.588,4.536,'stone','Porch pier')
        f.b(s*3.295,-.089,.239,.841,2.682,.539,'stoneDoll','Plinth')
        for j in range(11):f.b(s*3.29,1.182,.669+.344*j,.748,.066,.326,'stone','Squared ashlar')
        f.b(s*2.861,-.811,2.316,.079,1.34,4.39,'bronze','Return')
        f.b(s*2.756,-.831,2.292,.023,1.134,3.331,'clearPane','Side glazing')
    f.b(0,-1.912,2.424,6.313,.144,4.869,'stone','Former lobby')
    f.b(0,-.237,.343,6.256,2.394,.686,'stoneDamp','Hob')
    f.b(0,-.521,.794,5.782,1.639,.231,'oakEspresso','Display deck')
    f.b(0,-.283,4.004,5.812,.029,.678,'engSlate','Header')
    tone(f,'D A R W I N',0,-.251,4.011,.303,'inkwhite')
    for i in range(3):
        x=(i-1)*1.913
        f.b(x,-.144,2.321,1.901,.018,2.982,'clearPane','Case glass')
        relief(f,x,-.109,2.324,1.924,3.014,'bronze',.064,.087)
        sinklamp(*f.p(x,-.914,4.447),.131)
        area('Display case',f.p(x,-.834,3.656),22,1.215,.676,color=(1,.865,.713))
        f.b(x,-1.591,2.227,1.814,.173,2.947,'engLake' if i==1 else 'engSlate','Display field')
        f.b(x,-.764,1.134,1.313,.703,.453,'oakMid','Pedestal')
        f.b(x,-.762,1.397,1.367,.749,.082,'oakLight','Plinth')
        tone(f,('FORM','NATURAL HISTORY','VARIATION')[i],x,-.391,1.144,.114,'inkwhite')
        if not i:
            # A constructed spiral shell on a brass stand.
            for j in range(71):
                a=j*.236;u=.027*exp(.191*a)
                b=(j+1)*.236;v=.027*exp(.191*b)
                f.rod((x+u*cos(a),-.693,2.186+u*sin(a)),(x+v*cos(b),-.693,2.186+v*sin(b)),u*.456,'gIvory' if j%3 else 'gCoir',7,v*.456)
            f.rod((x,-.677,1.421),(x,-.677,2.135),.027,'brass')
        if i==1:
            # An abstract study on a plinth. Portrait likeness and exhibit text are intentionally omitted.
            cyl('Cast base',f.p(x,-.814,1.631),.25,.418,'stoneLime',12,.183)
            sphere('Cast',f.p(x,-.81,1.978),(.415,.215,.224),'stoneLime',10,6)
            sphere('Cast',f.p(x,-.851,2.279),(.199,.198,.306),'stoneLime',10,6)
        if i==2:
            for j in range(21):
                a=j*.311;v=.084+j*.024
                f.rod((x,-.76,1.419),(x+v*cos(a),-.736,2.173+v*sin(a)),.011,'brass')
                sphere('Seed',f.p(x+v*cos(a),-.744,2.173+v*sin(a)),(.066,.045,.131),'gApple' if j%2 else 'gSun',8,4)
    f=Face(159.958,-65.953,-.005)
    boss(f,0,.145,2.963,.294,.089,'engAzure',36)
    ring(f,0,.148,2.963,.279,.009,'white',32)
    for j,(t,h) in enumerate((('CHARLES',.055),('DARWIN',.076),('1809 – 1882',.044),('NATURALIST',.038))):
        tone(f,t,0,.156,3.051-.068*j,h,'inkwhite')
def darwin_shell():
    group(D+'Corfiato range')
    sash_kits()
    # The covered Darwin Walk lobby is built separately and connects down to B40.
    p=WAYS[27702973]['xy']
    q=[(min(233.934,x),max(y,-65.191) if x<220.652 else min(-51.572,max(y,-65.191))) for x,y in p]
    prism('Upper teaching blocks',q,5.024,18.154,'stone')
    prism('Roof base',q,18.152,18.24,'lead')
    block('Northern labs',120.651,164.733,-65.215,-52.602,.751,5.074,'stone')
    block('End lab',121.508,133.399,-52.712,-49.374,.127,5.31,'stone')
    block('Southern labs',176.219,203.678,-65.517,-50.019,.143,5.273,'stone')
    block('West wing ground',203.664,233.864,-65.703,-54.267,-.105,5.271,'stone')
    block('Return ground',220.665,233.898,-54.351,-51.638,-.109,5.26,'stone')
    a=(120.554,-65.678);b=(195.811,-66.074);c=(234.28,-66.377);d=(234.402,-51.242);e=(220.773,-51.153)
    f,w=line(a,b)
    front_run(f,21,w)
    group(L+'Torrington Place corner')
    for k,(p0,p1,n) in enumerate(((b,c,9),(c,d,4),(d,e,3))):
        f,w=line(p0,p1);front_run(f,n,w,'R',k)
        if not k:
            f.b(2.114*w/9-w/2,.206,.688,3.315,.268,1.273,'step','Base')
        # Keep low retaining walls outside the recessed basement vents.
        f.b(0,.874,.412,w,.336,.809,'stone','Basement parapet')
        for j in range(n*3):f.b((j/(n*3)-.5)*w,.877,.765,w/(n*3)-.015,.471,.134,'stoneDoll','Weathered coping')
        f.b(0,.471,.072,w,.693,.092,'iron','Drain bed')
    for a,b in (((120.583,-65.694),(167.358,-65.952)),((174.786,-66.085),(195.83,-66.165))):
        f,w=line(a,b)
        f.b(0,.874,.362,w,.281,.694,'stone','Lightwell wall')
        f.b(0,.467,.071,w,.669,.126,'iron','Drain')
        n=round(w/1.162)
        for j in range(n):f.b(((j+.5)/n-.5)*w,.877,.716,w/n-.013,.402,.109,'stoneDoll','Coping')
    for x,y in ((120.777,-65.858),(194.914,-66.251),(234.019,-66.451)):
        cyl('Pipe',(x,y,9.21),.063,18.463,'bronze',9)
        for j in range(12):cyl('Collar',(x,y,.699+j*1.531),.089,.068,'lead',8)
    group(D+'Set-back attic')
    block('Attic',120.758,232.614,-64.343,-53.139,17.966,20.466,'stockUmber')
    block('Penthouses',121.123,231.913,-62.982,-54.243,20.454,22.543,'stockSoot')
    for j in range(57):
        x=121.36+j*1.944
        box('Penthouse ribbon',(x,-63.014,21.561),(1.867,.126,1.761),'glass')
        box('Mullion',(x-.888,-63.077,21.567),(.083,.148,1.854),'aluminiumPewter')
    box('Deck',(176.392,-58.569,22.594),(111.928,9.293,.181),'lead')
    for x,y,w,d,h in [(127.454,-55.33,9.391,4.842,2.396),(139.471,-55.456,8.159,4.515,1.643),(174,-56.816,8.653,6.624,1.787),(190.538,-55.043,13.36,6.48,3.213),(211.932,-56.641,16.246,6.675,4.611),(227.286,-57.973,6.671,5.116,2.216)]:
        plant(x,y,22.686,w,d,h)
    for i in range(5):
        x=200.171+3.623*i
        cyl('Flue',(x,-55.421,27.703),.208,2.851,'brushedMetal',9)
        cyl('Cowl',(x,-55.421,29.113),.317,.417,'steel',9,.219)
    darwin_case()
def darwin_rear():
    group(D+'Darwin Walk rear elevation')
    for a,b,n in [((203.656,-50.013),(172.747,-49.868),9),((171.352,-53.502),(166.135,-53.496),2),((166.102,-52.552),(133.421,-52.364),10),((133.477,-49.387),(121.695,-49.287),4)]:
        f,w=line(a,b)
        for j in range(5):
            z=2.958+j*3.992
            f.b(0,.113,z,w,.173,4.014,'stockGold','Rear brick wall') if j and j<4 else None
            for i in range(n):
                x=((i+.5)/n-.5)*w
                if not j and (w<6 or 166.1<f.p(x,0,0)[0]<181.54):continue
                f.b(x,.237,z,1.917,.146,2.014,'windowGrey','Rear casement')
                relief(f,x,.327,z,2.044,2.147,'sash',.075,.104)
                f.b(x,.344,z,.066,.041,1.962,'sash','Stile')
                f.b(x,.342,z-.167,1.874,.04,.068,'sash','Rail')
            if j:f.b(0,.171,z-1.841,w,.341,.231,'stone','Band')
