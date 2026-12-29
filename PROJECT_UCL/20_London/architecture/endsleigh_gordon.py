"""29 Gordon Square. Former Joint Four premises with a central entrance on Gordon Street.
The first-floor plaster ceiling and joinery are an interpretation of the historical record.
"""
from north_parts import *
from endsleigh_bentham import sect
from north_physics import parquet,strip
import math
F=Frame(39.091,109.653,atan2(-.2,12.4))
O=Frame();T=pi/2
L=(.831,4.608,8.245,11.762)
S='nCast';R='nAshlar';I='nIron';W='plasterWhite';E='nEbon';K='oakDark';M='oakMid'
def lights():
    for tag,w,h,clear in [('Tall',1.847,2.452,True),('Short',1.711,1.953,False),('Study',1.714,1.752,True),('Small',1.413,1.751,False)]:
        with g.prototype('Gordon • '+tag):
            screen(O,0,.186,0,w,h,3,1,'sash','clearPane' if clear else 'darkglass',.039)
            O.b('Mullion',0,.169,h*.241,w,.067,.061,'nIron')
            for k in range(1,6):O.b('Fanlight',w*(k/6-.5),.17,h*.363,.018,.061,h*.233,'nIron')
            O.b('Sill',0,.015,-h*.5-.047,w+.174,.342,.103,S,.004)
            O.b('Lintel',0,.026,h*.5+.082,w+.23,.256,.163,S,.005)
            for s in(-1,1):O.b('Reveal',s*(w*.5-.016),.104,0,.042,.186,h,'nGlaze')
    with g.prototype('Gordon • dentil run'):
        for i in range(5):O.b('Tooth',.175*i,-.147,0,.113,.152,.156,S,.003)
    with g.prototype('Gordon • fence'):
        for j in range(12):
            x=.111*(j-5.5)
            O.b('Picket',x,0,.582,.024,.03,1.162,I)
            O.col('Spike',x,0,1.207,.034,.102,I,6,.004)
        for z in(.071,.966,1.081):O.b('Rail',0,0,z,1.337,.043,.033,I)
        O.b('Post',-.667,0,.578,.046,.058,1.184,I)
    with g.prototype('Gordon • rear casement'):
        screen(O,0,-.033,0,1.092,1.583,2,3,'sash','glass')
        O.b('Cement sill',0,-.027,-.815,1.212,.247,.079,R)
def front(f,a,b,pts,entry=False):
    z=.036
    for j,(t,h,w,tag) in enumerate(((2.466,2.452,1.847,'Tall'),(6.131,2.452,1.847,'Tall'),
                                   (9.807,1.953,1.711,'Short'),(13.219,1.752,1.714,'Study'))):
        holes=[]
        for x in pts:
            if entry and x==0 and j==0:
                holes.append((0,2.26,.79,3.611));continue
            holes.append((x,w,t-h*.5,t+h*.5))
            f.ins('Gordon • '+tag,x,0,t)
            if j==0:
                f.b('Skirt',x,.071,.589,w+.071,.443,1.124,'nCast')
                f.b('Bottom panel',x,.115,.616,w-.053,.096,.737,'nGlaze')
                for k in range(3):f.b('Pierced trim',x+w*(k-1)*.284,.039,.632,.018,.101,.681,I)
            if j==1:
                f.b('Black spandrel',x,-.019,4.274,w,.14,1.121,'nGlaze')
                frame(f,x,-.096,4.248,.661,.061,.739,.027,'nCast',.003)
        Z=(4.36,8.111,11.798,14.986)[j]
        sect(f,a,b,0,z,Z,holes,'nWash',.383,'Painted render')
        z=Z
    for z,w,h,m in ((7.773,.237,.087,S),(7.964,.39,.167,S),(8.078,.249,.059,'nMantel'),(11.724,.379,.136,S),
                    (11.961,.511,.123,S),(12.088,.762,.139,S),(12.183,.798,.089,R),(14.913,.328,.188,'nCast'),(15.041,.422,.077,'lead')):
        f.b('Classical moulding',.5*(a+b),.013,z,b-a+.047,w,h,m,.004)
    for j in range(int((b-a)/.877)):f.ins('Gordon • dentil run',a+.081+.875*j,-.009,11.84)
    f.slab('Roof rail',a,b,.229,.272,15.516,15.573,'nIron')
    for j in range(max(1,round((b-a)/1.879))):
        x=a+.148+1.878*j
        f.b('Post',x,.248,15.242,.031,.048,.592,'nIron')
def railing(f,w,z):
    n=max(1,round(w/1.332))
    for i in range(n):f.ins('Gordon • fence',w*((i+.5)/n-.5),0,z,s=(w/n/1.332,1.,1.))
def envelope():
    lights()
    g.group('48 Gordon House / 01 Gordon Street • north elevation')
    front(F,-10.673,1.711,[-9.044,-6.123,-3.193,0],True)
    front(F.at(0,-1.118),1.712,9.671,[3.196,5.684,8.157])
    front(F.at(0,-.529),9.667,13.18,[11.366])
    for a,b,y,Y in ((1.689,1.969,-1.119,.403),(9.42,9.667,-1.11,-.19),(12.902,13.181,-.531,.564)):
        F.slab('Return',a,b,y,Y,.081,15.025,'nWash')
    g.group('48 Gordon House / 02 Entrance and ramp')
    F.slab('Threshold',-1.284,1.232,-1.546,.471,.016,L[0],'nStone')
    doorway(F.at(0,.131),L[0],1.827,2.391,'nIron',False,True,'nIron')
    screen(F,0,.144,3.412,2.266,.389,4,1,I,'glass')
    for x in(-1.028,1.028):F.b('Stile',x,.118,2.225,.203,.312,2.729,I)
    F.b('Canopy',0,-.788,3.823,2.788,1.827,.226,'nGlaze',.012)
    for s in(-1,1):
        F.path('Bracket',[(1.251*s,-1.451,3.721),(1.251*s,.052,3.068),(1.251*s,0,3.746)],.053,I)
        F.col('Lamp',.863*s,-.831,3.697,.087,.037,'opalWarm',12)
    F.b('Nameplate',-1.694,-.105,2.466,.592,.059,.689,'nIron',.006)
    F.txt('UCL',-1.621,-.142,2.657,.131)
    F.txt('Gordon House',-1.703,-.141,2.406,.074)
    F.txt('29 Gordon Square',-1.689,-.14,2.292,.046)
    for j in range(5):
        z=L[0]-.153*j
        F.b('Granite step',.022,-1.716-.308*j,z-.081,2.349,.337,.164,'nStone',.007)
        F.b('Nosing',.022,-1.846-.308*j,z+.003,2.316,.042,.009,'nCast')
    for x in (-1.121,1.124):
        F.path('Steel rail',[(x,-3.25,.157),(x,-3.25,1.016),(x,-2.987,1.016),(x,-1.516,1.738),(x,-.436,1.738),(x,-.436,.894)],.029,'nIron')
        for j in range(9):
            y=-2.919+j*.164
            F.b('Stair bar',x,y,.671+j*.073,.021,.031,.842,I)
    F.slab('Landing',-2.245,-1.216,-1.602,.078,.089,L[0],'nStone')
    F.shape('Ramp',[(-10.762,.067),(-2.232,L[0]),(-2.232,.057),(-10.762,.051)],-1.593,-.024,'granite')
    for y in(-.159,-1.597):
        F.tilt('Ramp curb',(-10.758,.126),(-2.227,L[0]+.054),y,.126,.108,R)
        F.rod('Top rail',(-10.758,y,1.071),(-2.219,y,L[0]+1.006),.029,I)
        for k in range(68):
            F.b('Ramp picket',-10.726+.126*k,y,.596+.01128*k,.02,.024,.974,I)
        F.b('Landing rail',-1.672,y,1.841,1.212,.062,.059,I,.005)
    railing(F.at(7.19,-2.394),11.628,.194)
    railing(F.at(1.396,-1.717,T),1.276,.213)
    F.slab('Plinth',1.375,13.048,-2.481,-2.312,.053,.216,R)
    F.slab('Area',1.422,13.067,-2.301,-.461,.017,.111,'nSoot')
    for i in range(36):F.b('Grating',1.523+i*.315,-1.807,.124,.03,1.361,.042,'lead')
    for x in(-7.536,6.173):
        f=F.at(x,-1.642 if x<0 else -2.441)
        f.b('Rail banner',0,0,.995,1.964,.038,.604,'nPetrol' if x<0 else 'nAqua')
        f.txt('UCL   /   CLASSICS' if x<0 else 'UCL   URBAN   LABORATORY',0,-.026,1.032,.118)
    tile(F,'Threshold flags',-10.86,13.173,-4.742,.084,.066,.942,.694,['paving2','paving3','paving4','paving5'],.008,.046)
    g.group('48 Gordon House / 03 Roof and rear ranges')
    F.slab('Return',-10.674,-10.391,.126,16.181,.012,14.996,'stock')
    F.slab('Gable',11.538,11.754,.354,11.913,.094,14.967,'nWash')
    F.slab('Gable return',11.539,13.144,.163,1.321,.029,14.994,S)
    F.slab('Roof slab',-10.611,11.723,.094,10.737,14.69,14.886,'lead')
    F.slab('Stepped roof',1.749,13.118,-1.057,.453,14.742,14.928,'lead')
    F.slab('Rear roof',-10.596,3.384,10.697,16.131,12.069,12.253,'lead')
    F.slab('Stairhead',-2.223,2.262,10.666,11.892,12.157,14.76,'stock')
    for a,b,h,n in [((-10.676,16.152),(3.304,16.152),12.167,6),((3.323,16.149),(3.313,11.915),12.152,2),
                      ((3.297,11.931),(11.741,11.931),14.94,4),((-10.62,10.708),(3.312,10.698),14.837,5)]:
        f,w=edge(F,b,a)
        f.b('Rear wall',0,.186,h*.5,w,.349,h,'stock')
        f.b('Lead cap',0,.132,h,w+.035,.458,.107,'nMantel')
        for i in range(n):
            for z in (2.568,6.166,9.744,13.171):
                if z<h-.866:f.ins('Gordon • rear casement',w*((i+.5)/n-.5),-.124,z)
    for i in range(4):
        x=5.74+i*1.371
        F.b('Vents',x,8.348,15.393,1.131,2.643,.974,'nMantel')
        F.col('Fan',x,7.884,15.947,.483,.19,'nIron',14)
        F.col('Hub',x,7.884,16.058,.118,.034,S,10)
        for k in range(7):F.b('Guard',x+.127*(k-3),7.882,16.063,.012,.549,.015,'eChrome')
def stairs():
    g.group('48 Gordon House / 04 Open stair')
    for k,z in enumerate(L):
        Z=(L[k+1] if k<3 else 14.772)
        F.slab('Deck',-10.441,11.581,.326,4.331,z-.189,z-.043,'concreteFine')
        for a,b in ((-10.427,-1.894),(1.884,11.661)):
            F.slab('Rear deck',a,b,4.283,10.582,z-.159,z-.041,'concreteFine')
        tile(F,'Lobby',-2.166,2.162,.371,4.354,z,.622,.564,'nFlor')
        F.slab('Front wing',1.941,11.628,-.757,.424,z-.189,z-.043,'concreteFine')
        # Small landings beside a through stair, a tall rear window for each flight.
        for s in (-1,1):
            r=F.at(s*2.069,2.509,-s*T)
            active=(s<0 and k in (0,1))or(s>0 and k==3)
            if active:
                sect(r,-2.238,2.181,0,z,Z-.04,[(0,1.653,z,z+2.468)],'wallIvory',.223,'Landing')
                doorway(r.at(0,.122),z,1.555,2.364,K,True,False)
                r.b('Sign',1.389,-.048,z+1.566,.581,.086,.213,'nIron')
                r.txt('106'if k==1 else '3.09' if k==3 else 'Reception',1.389,-.101,z+1.573,.085)
            else:
                r.slab('Wall',-2.215,2.213,0,.243,z,Z-.039,'wallIvory')
                doorway(r.at(0,-.021),z,1.434,2.312,K,True,False,K)
            F.b('Stair wall',s*2.017,7.232,(z+Z)/2,.218,5.991,Z-z,'wallIvory')
        F.b('Rear wall',0,10.379,(z+Z)/2,4.291,.216,Z-z,'nCast')
        screen(F,0,10.201,.5*(z+Z),2.994,2.237,5,4,'nEbon','eSky')
        F.b('Cornice',0,4.339,Z-.24,4.241,.221,.144,'nCast')
        F.col('Pendant',0,2.26,Z-.318,.294,.082,'bronze',20)
        F.ball('Opal globe',0,2.26,Z-.41,(.262,.262,.162),'opalWarm',16,8)
        F.light('Lobby',0,2.169,Z-.603,54,2.884,2.522)
        if k:
            screen(F,0,.441,z+1.517,1.665,2.251,3,4,'nEbon','clearPane')
        if k==3:
            F.slab('Stair ceiling',-2.187,2.195,3.366,10.506,14.61,14.753,'nCast')
            continue
        rise=(Z-z)/22
        for j in (0,1):
            r=F.at(-.938,4.35)if not j else F.at(.933,8.091,pi)
            h=z+j*11*rise
            for i in range(11):
                Y=.34*(i+.5);zz=h+(i+1)*rise
                r.b('Tread',0,Y,zz-.086,1.788,.346,.171,'nStone')
                r.b('Nosing',0,Y-.143,zz+.004,1.778,.039,.011,'nIron')
                r.b('Contrast',0,Y-.083,zz+.004,1.777,.043,.011,'nCast')
            q=r.at(-.881,0,T)
            q.tilt('Inclined soffit',(0,h-.106),(3.741,h+11*rise-.106),-.883,1.803,.181,'wallIvory')
            for s in(-1,1):
                r.rod('Rail',(.816*s,0,h+1.031),(.816*s,3.74,h+11*rise+1.023),.038,'nRail',10)
                for i in range(23):
                    r.b('Baluster',.821*s,.17*i,h+.558+.5*i*rise,.024,.027,.954,I)
        F.slab('Landing',-1.925,1.914,8.087,10.339,(Z+z)*.5-.202,(Z+z)*.5,'nStone')
        F.light('Stair',0,9.792,.5*(z+Z)+2.341,69,2.187,1.621,(0,6.047,h+.24),(.879,.932,1.))
        for s in(-1,1):F.b('Wainscot',s*1.918,7.312,z+1.065,.104,5.897,2.212,'nCast')
    F.slab('Stair foot',-.011,1.921,4.33,10.299,.12,L[0],'nStone')
    F.slab('Below stair',-1.976,.074,4.339,10.278,.13,.764,'nRock')
    F.slab('Stair enclosure',-.074,1.937,4.861,5.113,L[0],3.728,'nCast')
    F.slab('Upper landing',-1.919,-.03,4.314,6.041,L[3]-.184,L[3],'nStone')
    for k in range(6):F.b('Guard',-.091,4.421+k*.331,L[3]+.494,.029,.032,1.039,I)
    F.b('Top rail',-.091,5.144,L[3]+1.04,.083,1.804,.075,'nRail',.008)
    F.b('Turn guard',-1.019,5.981,L[3]+1.037,1.821,.083,.075,'nRail',.008)
    for i in range(10):F.b('Square post',-.153-.189*i,5.989,L[3]+.52,.032,.037,1.046,I)
    for i,z in enumerate(L[:3]):
        b=(L[i+1]-.244)
        F.slab('Office floor',2.253,11.614,-.762,8.184,z-.064,z,'carpetBlue')
        F.slab('Office ceiling',2.252,11.605,-.804,8.19,b,b+.089,'wallIvory')
        F.slab('Blinds',2.275,11.615,4.964,5.083,z,b,'nBone')
        for j in range(4):
            x=3.193+2.486*j
            h=1.897 if i==0 else 1.219
            F.b('Window blind',x,-.565 if j!=3 else -.046,z+2.58,1.921,.064,h*.68,'nPanel')
            F.b('Desk',x,1.747,z+.878,1.674,.864,.087,'oakLight')
            F.ins('Gordon • staff monitor',x,1.707,z+.931)
            F.b('Handrail',x,1.233,z+.402,1.757,.07,.822,'nGlaze')
    for j in range(4):
        x=-9.044+j*3.013
        F.b('Glass head',x,.501,13.979,1.841,.034,.42,'nPanel')
def oakpanels(f,a,b,z,h):
    f.slab('Backing',a,b,.011,.156,z,z+h,K)
    n=max(1,round((b-a)/.933));w=(b-a)/n
    for j in range(n):
        x=a+w*(j+.5)
        f.b('Veneer',x,0,z+.5*h,w-.017,.048,h-.057,M,.003)
        frame(f,x,-.036,z+.51*h,w-.119,.053,h*.771,.047,K,.004)
        f.b('Raised field',x,-.035,z+.51*h,w-.244,.053,h*.677,'eChestnut',.005)
    for v,d in((z+.071,.134),(z+h-.138,.076),(z+h,.112)):f.b('Moulding',.5*(a+b),-.03,v,b-a,.143,d,K,.006)
def reception():
    g.group('48 Gordon House / 05 Ground floor • Classics')
    f=F.at(-6.268,.391)
    z=L[0]
    f.slab('Carpet',-4.113,4.038,-.013,9.862,z-.076,z,'carpetGrey')
    f.slab('Ceiling',-4.104,4.108,-.022,9.93,4.368,4.54,'wallIvory')
    f.slab('Rear',-4.102,4.137,9.514,9.765,z,4.471,'nBone')
    f.slab('West',-4.151,-3.974,.026,9.727,z,4.491,'wallIvory')
    f.slab('Office divider',3.932,4.163,4.242,9.813,z,4.415,'wallIvory')
    # A shallow display case with small ceramic profiles and a waist-level identification strip.
    q=f.at(-3.88,4.344,T)
    q.b('Dresser',0,-.39,z+.429,5.518,.707,.856,'oakMid',.01)
    q.b('Case',0,-.061,z+1.648,5.413,.11,1.593,'nPetrol')
    q.b('Cap',0,-.379,z+2.479,5.54,.691,.097,M,.003)
    for j in(-2,-1,0,1,2):q.b('Timber mullion',j*1.349,-.372,z+1.665,.079,.659,1.585,M)
    screen(q,0,-.716,z+1.661,5.396,1.642,4,1,K,'clearPane')
    q.b('Light',0,-.612,z+2.401,5.186,.121,.054,'opalWarm')
    for j in range(4):
        x=(j-1.5)*1.342
        h=z+1.081
        q.b('Block',x,-.372,z+.966,.486,.433,.246,S)
        q.b('Legend',x,-.781,z+.691,.61,.027,.119,S)
        q.txt(('Attic','Corinthian','Archaic','Classical')[j],x,-.803,z+.69,.069,E)
        a=1.-.21*(j%2)
        for k,(v,V,r,r2,m)in enumerate(((0,.056,.108,.139,I),(.056,.239,.121,.19,'terracotta'),(.239,.451,.191,.207,I),(.451,.483,.207,.197,'terracotta'),
                                          (.483,.583,.199,.166,I),(.583,.634,.166,.094,'terracotta'),(.634,.828,.091,.079,I),(.828,.86,.111,.123,'terracotta'))):
            q.col('Ceramic profile',x,-.369,h+a*.5*(v+V),r*a,(V-v)*a,m,16,r2*a)
        for s in (-1,1):q.path('Handle',[(x+s*u*a,-.369,h+a*v) for u,v in ((.135,.569),(.219,.684),(.191,.76),(.083,.78))],.018*a,I,6)
    f.b('Reception',0,4.411,z+.49,4.679,.723,.978,'oakMid',.011)
    f.b('Counter',0,4.411,z+1.023,4.764,.853,.089,'nMarble',.012)
    f.b('Screen',0,4.706,z+1.888,4.323,.017,1.814,'clearPane')
    q=f.at(0,4.015)
    q.b('Directory',0,0,z+.489,2.413,.076,.689,'nPetrol',.007)
    q.txt('GREEK   &   LATIN',0,-.044,z+.57,.179)
    q.txt('G O R D O N   H O U S E',0,-.044,z+.377,.091)
    for k in range(4):
        f.b('Leaflets',-.619+.017*k,4.21,z+1.082+.021*k,.371,.207,.021,('nIndigo','nFlor','nAqua','nCast')[k],.002,.068*k)
    for k in range(2):f.ins('Gordon • stack chair',-1.442+2.841*k,5.393,z,.143*k)
    q=f.at(-3.856,8.351,T)
    q.b('Board',0,0,z+1.76,2.578,.109,1.292,'nPetrol')
    frame(q,0,-.069,z+1.76,2.665,.103,1.379,.056,'oakMid')
    for j,t in enumerate(('HISTORY','MATERIAL','ARCHIVE')):
        x=(j-1)*.76
        q.b('Card',x,-.081,z+1.767,.632,.042,.916,'nFlor')
        q.txt(t,x,-.115,z+2.076,.076,I)
        for k in range(6):q.b('Printed matter',x,-.106,z+1.882-.073*k,.436-.038*(k%3),.016,.014,'nSoot')
    for j in (-1,1):f.ins('Gordon • staff monitor',j*1.279,4.547,z+1.076)
    for a in(-1,1):
        strip(f,1.988*a,2.572,4.412,.196,3.346)
        strip(f,1.988*a,6.978,4.412,.196,3.421)
        f.light('Reception',1.916*a,4.252,3.995,108,2.932,5.148)
    for x in(-2.546,0,2.546):screen(f,x,9.343,2.577,1.895,2.261,3,4,'sash','eSky')
def details():
    with g.prototype('Gordon • staff monitor'):
        O.b('Base',0,0,.018,.226,.167,.035,'nIron',.006)
        O.b('Foot',0,0,.165,.049,.036,.276,'eChrome')
        O.b('Screen',0,.028,.323,.604,.067,.362,I,.012)
        O.b('Logo',0,-.011,.316,.084,.012,.048,'eChrome')
    with g.prototype('Gordon • stack chair'):
        for s in(-1,1):
            O.path('Chrome frame',[(.236*s,-.225,0),(.217*s,-.185,.424),(.218*s,.164,.418),(.224*s,.247,.016)],.014,'eChrome',7)
            O.rod('Back',(.214*s,.165,.419),(.207*s,.226,.822),.016,'eChrome',6)
        O.b('Seat',0,0,.461,.466,.419,.075,'nIndigo',.031)
        O.b('Back',0,.214,.753,.474,.064,.246,'nIndigo',.029)
    with g.prototype('Gordon • student desk'):
        O.b('Worktop',0,0,.749,1.248,.51,.038,'oakLight',.008)
        for j in (-1,1):
            O.b('Stanchion',.558*j,0,.361,.036,.073,.712,'eChrome')
            O.b('Foot',.558*j,0,.022,.061,.451,.037,'eChrome',.007)
        O.b('Rail',0,.141,.657,1.109,.044,.073,'nGlaze')
def chamber():
    g.group('48 Gordon House / 06 Former council chamber • teaching')
    f=F.at(-6.247,.448)
    z=L[1];Z=L[2]-.219
    parquet(f,-4.113,4.007,-.118,9.914,z,.698)
    f.slab('Rear wall',-4.131,4.079,9.677,9.894,z,Z,'nBone')
    f.slab('Ceiling',-4.192,4.027,-.102,9.982,Z,Z+.163,'ePearl')
    f.slab('Return',-4.169,-3.936,.018,9.813,z,Z,'nFlor')
    f.slab('Short wall',3.938,4.114,4.122,9.837,z,Z,'nFlor')
    for s in(-1,1):
        q=f.at(3.861*s,4.784,-s*T)
        if s<0:oakpanels(q,-4.734,4.865,z,1.736)
        else:
            oakpanels(q,-4.884,1.822,z,1.736)
            oakpanels(q,3.651,4.789,z,1.736)
        q.b('Picture rail',0,0,Z-.508,9.589,.146,.098,K,.005)
    oakpanels(f.at(0,9.593),-3.966,3.977,z,1.746)
    oakpanels(f.at(0,.06,pi),-3.945,3.947,z,.346)
    for x in (-3.982,-1.327,1.554,3.997):
        f.b('Window jamb',x,.008,(z+Z)/2,.233,.228,Z-z,K,.006)
        f.b('Capital',x,.049,Z-.181,.324,.341,.279,M,.006)
    # Stepped mouldings, three ceiling roses and narrow ribs.
    for w,d,h,v,m in ((7.884,9.675,.077,.149,S),(7.722,9.558,.102,.088,R),
                    (7.529,9.339,.158,.047,S),(7.16,8.931,.064,.047,R),(6.921,8.717,.092,.059,S)):
        for s in(-1,1):
            f.b('Plaster run',w*.5*s,4.812,Z-h*.5,v,d,h,m,.004)
            f.b('Plaster run',0,4.812+d*.5*s,Z-h*.5,w,v,h,m,.004)
    for c in(2.003,4.827,7.651):
        for radius,v,m in ((.447,.056,S),(.386,.066,R),(.289,.048,S),(.199,.031,'nBone')):
            f.tor('Plaster rose',0,c,Z-.037,radius,v,m,24,7)
        f.col('Boss',0,c,Z-.054,.213,.069,'nBone',20)
        f.col('Large pendant',0,c,Z-.172,.017,.289,'brass')
        f.col('Rim',0,c,Z-.31,.288,.049,'bronze',20)
        f.ball('Opal pendant',0,c,Z-.377,(.277,.277,.134),'opalWarm',16,8)
        for s in(-1,1):
            q=f.at(2.186*s,c)
            for k in(-1,1):
                q.b('Field trim',k*.904,0,Z-.031,.057,2.315,.05,R,.004)
                q.b('Field trim',0,k*1.133,Z-.031,1.857,.063,.05,R,.004)
            strip(f,s*2.188,c,Z,.115,1.653)
            f.light('Chamber lighting',s*2.168,c,Z-.319,54,2.693,2.329)
    # Desktop and screen placement leaves the entry cross aisle clear.
    for i in range(5):
        y=.948+i*1.109
        for x in(-2.477,-1.223,1.223,2.477):
            f.ins('Gordon • student desk',x,y+.347,z)
            for s in(-1,1):
                if i==1 and x>2:continue
                f.ins('Gordon • stack chair',x+.314*s,y-.113,z,pi+s*.032)
    f.b('Roll-up case',0,9.203,Z-.279,4.514,.213,.224,I,.018)
    f.b('Projection',0,9.174,Z-1.397,4.217,.068,2.081,'eSky')
    frame(f,0,9.123,Z-1.391,4.291,.061,2.171,.049,'nEbon',.004)
    f.b('Header',0,9.129,Z-1.046,3.845,.015,.421,'nPetrol')
    f.txt('GREEK   &   LATIN',0,9.113,Z-1.051,.234,'inkwhite')
    for s in (-1,1):
        q=f.at(s*3.817,6.624,-s*T)
        q.b('Relief panel',0,-.008,z+2.292,1.591,.108,.821,'nBone')
        frame(q,0,-.091,z+2.291,1.672,.089,.928,.04,K,.004)
        for i in range(8):
            x=(i-3.5)*.176
            q.b('Fluted miniature',x,-.088,z+2.276,.048,.051,.412,'nMantel')
            q.b('Capital',x,-.099,z+2.478,.092,.067,.042,'nMantel')
        q.shape('Pediment',[(-.769,z+2.489),(.764,z+2.489),(0,z+2.635)],-.144,-.087,'nMantel')
        q.b('Stylobate',0,-.087,z+2.056,1.486,.094,.059,'nMantel')
    f.col('Ceiling bracket',.773,5.441,Z-.139,.033,.281,'steel')
    f.b('Projector',.778,5.443,Z-.33,.456,.283,.139,'nCast',.019)
    f.rod('Lens',(.861,5.569,Z-.316),(.861,5.609,Z-.316),.061,I,12)
    for k in range(5):
        f.b('Notebook',(-1)**k*2.489,1.286+1.109*k,z+.781,.292,.197,.027,('nGarnet','nPetrol','nBlue','nSoot','nPetrol')[k],.003,.05*(k-2))
        f.b('Open page',(-1)**k*2.498,1.284+1.109*k,z+.798,.264,.184,.007,'nFlor',.001,.05*(k-2))
    f.txt('University College London',0,9.132,Z-1.459,.136,'nAqua')
    f.txt('G O R D O N   H O U S E',0,9.131,Z-1.987,.084,'nGlaze')
    for k in(-1,1):
        f.b('Speaker',2.681*k,9.086,Z-.637,.244,.223,.479,I,.021)
        f.b('Board',2.914*k,9.261,Z-1.632,1.258,.066,1.301,'boardGreen',.004)
    q=f.at(-2.46,7.737)
    q.b('Lectern',0,0,z+.523,1.337,.641,1.018,K,.009)
    q.b('Desk',0,0,z+1.049,1.443,.751,.072,M,.012)
    frame(q,0,-.32,z+.54,1.111,.061,.764,.058,M,.006)
    q.txt('UCL',0,-.374,z+.557,.168)
    q.ins('Gordon • staff monitor',-.24,0,z+1.092)
    q.path('Microphone',[(.347,0,z+1.074),(.347,0,z+1.39),(.316,.161,z+1.473)],.008,I)
    f.light('Daylight',0,.643,z+1.847,88,6.337,1.363,(0,4.13,z+1.017),(.756,.847,1))
def soft():
    g.group('48 Gordon House / 07 Wellbeing room • third floor')
    profiles=((.001,.564),(.088,.663),(.221,.696),(.341,.653),(.462,.532),(.551,.422),(.463,.273),(.349,.114))
    for i,m in enumerate(('nOrange','nAqua','nGarnet')):
        with g.prototype('Gordon • bean bag '+str(i)):
            vs=[];fs=[];n=18
            for k,(z,r)in enumerate(profiles):
                for j in range(n):
                    a=j*tau/n
                    t=r*(1+.05*cos(4*a+.49*k))
                    y=t*sin(a);x=t*cos(a)
                    vs.append((x,y+.077*max(0,k-3),z+max(0,y*.641)*min(1,k/3)))
                    if k:
                        p=k*n+j;q=k*n+(j+1)%n
                        fs.append((p-n,q-n,q,p))
            fs.append(tuple(range(n-1,-1,-1)));fs.append(tuple(range(len(vs)-n,len(vs))))
            g.mesh('Upholstered bag',vs,fs,m,True)
            for j in (0,5,9,14):O.path('Seam',vs[j::n],.006,'nSoot',5)
    f=F.at(2.283,-.561)
    z=L[3]
    f.slab('Carpet',0,9.237,-.174,10.928,z-.061,z,'carpetGrey')
    f.slab('Ceiling',-.131,9.269,-.19,10.989,14.53,14.765,'plasterWhite')
    f.slab('End wall',-.012,9.231,8.793,9.052,z,14.631,'nChalk')
    f.slab('Feature wall',9.079,9.242,-.168,9.097,z,14.569,'nLime')
    f.slab('Stair lining',-.126,.124,5.139,8.835,z,14.583,'nWash')
    f.slab('Window corner',-.226,.067,-.31,1.032,z,14.601,'nChalk')
    f.col('Round rug',4.487,4.087,z+.011,2.807,.021,'carpetBlue',36)
    for i in range(6):
        t=i*tau/6
        f.ins('Gordon • bean bag '+str(i%3),4.543+2.208*sin(t),4.067+2.144*cos(t),z+.021,-t,s=.887+.041*(i%3))
    f.col('Table',4.537,4.086,z+.393,.823,.062,'oakLight',28)
    f.col('Drum',4.537,4.087,z+.201,.496,.37,'nCast',24)
    for i in range(3):f.b('Paperback',4.478+.024*i,4.337,z+.441+.037*i,.312,.229,.037,('nGarnet','nLino','nCast')[i],.003,.166*i)
    for i in range(6):
        f.b('Storage',1.08+i*1.19,8.446,z+.447,1.172,.607,.871,'oakLight',.006)
        f.b('Pull',1.441+i*1.19,8.117,z+.652,.216,.034,.023,'eChrome')
    f.b('Counter',4.063,8.409,z+.906,7.3,.701,.081,'nCast',.009)
    f.b('Noticeboard',4.138,8.603,z+1.846,5.951,.139,1.294,'nMine')
    frame(f,4.138,8.514,z+1.846,6.041,.081,1.38,.071,'oakMid')
    f.txt('Community',2.37,8.511,z+1.949,.242,'nFlor')
    f.txt('Gordon House   /   3.09',2.341,8.516,z+1.653,.109,'inkwhite')
    rnd=Random(309)
    for i in range(11):
        x=3.784+.562*(i%6);h=1.586+(i//6)*.508
        f.b('Notice',x,8.511,z+h,.364,.027,.399,('nFlor','nAqua','nBone','nPanel')[i%4],.001)
        f.ball('Pin',x,8.489,z+h+.131,.019,'nGarnet',6,5)
        for j in range(4):f.b('Text',x,8.492,z+h+.062-.044*j,rnd.uniform(.155,.278),.016,.01,I)
    for j in range(4):
        f.col('Fruit bowl',1.383+j*1.789,8.329,z+1.039,.079,.159,'nCast',14,.205)
        for k in range(4):f.ball('Fruit',1.383+j*1.789+.082*sin(k*T),8.32+.081*cos(k*T),z+1.13,.068,('nOrange','nGarnet','nGrass')[(j+k)%3],8,5)
    for x,y in ((1.478,6.692),(7.982,2.028),(7.838,6.954)):
        f.col('Base',x,y,z+.037,.211,.071,'nEbon',18)
        f.col('Standard',x,y,z+.751,.018,1.491,'brass')
        f.col('Shade',x,y,z+1.583,.266,.437,'opalWarm',18,.166)
        f.light('Floor lamp',x,y,z+1.334,17,.576,.558,c=(1,.752,.473))
    q=f.at(9.009,4.476,-T)
    q.b('Wall panel',0,.041,z+1.59,3.639,.109,1.423,'nAqua',.009)
    q.txt('W E L L B E I N G',0,-.023,z+1.661,.214)
    q.txt('Gordon House',0,-.021,z+1.379,.107)
    for i in range(7):
        q.b('Slat',1.248+.06*i,-.036,z+1.543,.018,.025,.993-.087*i,'nFlor')
        q.b('Slat',-1.248-.06*i,-.036,z+1.543,.018,.025,.993-.087*i,'nFlor')
    f.col('Pot',8.421,5.957,z+.334,.243,.668,'nSlate',14,.338)
    for k in range(23):
        a=k*2.397;h=rnd.uniform(.376,1.113)
        f.rod('Stem',(8.421,5.957,z+.614),(8.421+.238*cos(a),5.957+.214*sin(a),z+.628+h),.017,'leaf1',6)
        f.ball('Leaf',8.421+.293*cos(a),5.957+.269*sin(a),z+.636+h,(.121,.142,.243),'leaf'+str(1+k%4),7,4)
    f.light('Quiet light',4.458,4.126,z+2.486,109,6.415,5.537)
    for k in range(3):
        f.b('Drum',4.451,2.088+2.324*k,z+2.588,.523,.424,.122,'nCast',.022)
        f.b('Diffuser',4.451,2.088+2.324*k,z+2.515,.471,.381,.031,'opalWarm',.011)
def views():
    F.cam(253,'Gordon House · Gordon Street',(-2.182,-13.478,2.109),(.63,.448,7.231),14.494)
    F.cam(254,'Gordon House · main entrance',(4.771,-6.972,1.873),(.176,-.098,2.577),19.574)
    F.cam(255,'Greek and Latin · reception',(-2.688,1.573,2.461),(-7.114,4.821,2.272),18.283)
    F.cam(256,'Gordon House · first-floor seminar',(-9.578,.981,6.144),(-5.238,6.993,6.094),17.95)
    F.cam(257,'Former council chamber · plasterwork',(-4.128,8.874,5.962),(-7.231,3.863,6.836),17.747)
    F.cam(258,'Gordon House · wellbeing space',(2.889,2.213,13.332),(7.987,4.496,12.981),17.323)
    api.CAMERAS[256]['ev']=-.239
    api.CAMERAS[257]['ev']=-.248
    start=[(.074,-4.684,.066),(.007,-3.286,.066),(.023,-1.556,L[0]),(.027,.493,L[0]),(.004,2.217,L[0])]
    F.walk('Gordon House • Classics',[*start,(-.492,2.499,L[0]),(-2.221,2.529,L[0]),(-5.796,2.487,L[0]),(-6.114,3.383,L[0])])
    def flight(k):
        z,Z=L[k:k+2];h=(z+Z)*.5
        return [(-.861,3.456,z),(-.934,4.267,z),(-.944,8.136,h),(-.766,8.944,h),(.761,8.959,h),(.934,8.149,h),(.936,4.278,Z),(.894,3.489,Z)]
    F.walk('Gordon House • council chamber',start+flight(0)+[(.496,2.779,L[1]),(-1.941,2.631,L[1]),(-2.623,2.631,L[1]),(-2.842,3.658,L[1]),(-2.808,7.512,L[1]),(-4.152,7.993,L[1])])
    F.walk('Gordon House • third-floor wellbeing space',[(.327,2.437,L[1])]+flight(1)+[(.058,2.459,L[2])]+flight(2)+[(1.111,2.824,L[3]),(2.147,2.52,L[3]),(3.451,2.49,L[3]),(3.964,3.336,L[3]),(3.941,4.678,L[3])])
def build():
    details();envelope();stairs();reception();chamber();soft();views()
