"""Reconstructed public teaching interior of the Christopher Ingold Building.
Two real raked auditoria and a level-access PC cluster. Circulation is illustrative.
"""
from endsleigh_ingold import C,T,O,D,P,S,I,A,G,Z
from north_parts import *
from endsleigh_bentham import sect
from north_physics import strip
LG=-2.832
# C local x,y floor → XLG2 front / XLG1 front
F2=C.at(-39.624,4.851,-T)
F1=C.at(-12.384,-5.312)
def plinth(f,x,X,y,Y,z,m):
    f.slab('Structural slab',x,X,y,Y,z-.179,z-.029,'concreteFine')
    f.slab('Floor finish',x,X,y,Y,z-.038,z,m)
def entrance():
    g.group('49 Christopher Ingold / 09 Chemistry reception')
    f=C
    tile(f,'Warm grey flooring',-2.29,2.963,.034,2.177,G,.671,.682,'nThreshold')
    tile(f,'Floor',-3.116,4.217,2.177,11.392,G,.695,.694,'nLino')
    tile(f,'Lobby',-1.409,3.987,11.339,16.424,G,.677,.684,'nLino')
    f.slab('Suspended ceiling',-3.069,4.341,.021,10.684,3.713,3.916,'wallIvory')
    f.slab('Higher ceiling',-1.66,4.349,10.607,16.767,4.061,4.28,'wallIvory')
    for x in(-2.321,2.971):f.b('Welcoming return',x,1.197,2.189,.141,2.511,3.057,'eSoffit')
    for s in(-1,1):
        q=f.at(.279+1.856*s,1.983)
        screen(q,0,.054,1.991,1.126,2.479,1,1,'eChrome')
        q.b('Mat strip',0,-.009,G+.006,1.021,.137,.017,'nSoot')
        for i in range(5):q.b('Strip',.187*(i-2),0,2.134,.086,.013,.1,'nCast')
    f.b('Header',.292,1.994,3.468,5.216,.229,.508,'eChrome')
    f.b('Door mat',.277,1.164,G+.011,2.373,1.711,.024,'nGlaze')
    f.slab('Foyer side',-3.188,-2.941,2.213,10.994,G,4.281,'wallIvory')
    f.slab('Foyer return',-3.121,-2.31,2.15,2.377,G,3.812,'wallIvory')
    f.slab('Foyer side',4.017,4.217,2.264,11.511,G,4.279,'wallIvory')
    f.slab('Foyer return',2.796,4.014,2.342,2.623,G,4.063,'wallIvory')
    for xx in(-2.669,-1.821,-.424,.447,1.257):
        f.b('Gate',xx,4.052,G+.534,.16,1.191,1.061,'eChrome',.038)
        f.b('Black cap',xx,4.057,G+1.056,.161,1.142,.059,'nGlaze',.023)
        f.b('Light',xx,3.574,G+1.102,.061,.117,.021,'nScope')
    q=f.at(2.01,5.744,-T)
    q.b('Orange fascia',0,.974,3.366,5.914,2.126,.68,'eCoral')
    q.b('Green lining',0,1.906,1.927,5.526,.223,2.392,'eApple')
    q.b('Counter',0,0,1.213,5.261,.653,.941,'eCoral',.017)
    q.b('Plinth',0,0,.827,5.276,.716,.149,'nGlaze')
    q.b('Work top',0,0,1.717,5.389,.849,.087,'oakMid',.014)
    q.b('Panel',0,-.072,2.321,5.284,.017,1.184,'clearPane')
    q.txt('Reception',0,-.107,3.353,.259,'inkwhite')
    for x in (-1.926,-.698,.732,1.527):
        q.col('Downlight',x,.33,3.013,.121,.034,'opalWarm')
    for x in(-1.356,.91):
        q.b('Display',x,.199,2.086,.593,.061,.376,'nIron',.017)
        q.b('Stem',x,.264,1.839,.05,.032,.211,'eChrome')
        q.b('Desk stand',x,.214,1.777,.216,.156,.021,'eChrome')
    q.b('Trays',-.564,-.113,1.872,.391,.206,.176,'nEbon',.006)
    for k in range(5):q.b('Forms',.101,-.176,1.784+k*.016,.317,.213,.014,'nBone',.002,.013*k)
    q.b('Information',.661,1.786,2.483,1.431,.028,.689,'ePearl')
    q.txt('Chemistry',.67,1.763,2.547,.103,'nAqua')
    q.b('Shelf',.291,1.539,1.681,4.121,.516,.073,'nCast')
    q.b('Shelf',-.867,1.659,2.248,.516,.114,.882,'nLino')
    # A legible directory facing the visitor, with framing adapted from the public photographs.
    q=f.at(-2.831,6.54,T)
    q.b('Pinboard',0,0,2.252,4.83,.053,1.121,'nPetrol')
    q.txt('UCL   CHEMISTRY',-.158,-.033,2.482,.21)
    q.txt('Auditorium    /    Teaching rooms',-.221,-.033,2.141,.126)
    q.txt('Ramsay Lecture Theatre   /   G20',-.229,-.033,1.926,.089)
    q.b('Notice',1.823,-.039,2.261,.712,.043,.894,'nFlor')
    for k in range(7):q.b('Line',1.871,-.076,2.473-.075*k,.481-.049*(k%3),.029,.011,'nStone')
    for j in range(10):
        y=.732+j*1.073
        f.b('Recessed strip',.369,y,3.672,4.38,.079,.061,'ePearl')
        f.b('Luminous slot',.365,y,3.631,4.186,.056,.037,'opalGlow')
    for y in(1.434,4.233,7.812,10.356):
        f.light('Foyer',.049,y,3.431,67,3.616,2.219)
    f.light('Reception',2.656,5.533,2.981,41,1.419,4.743)
    f.light('Doorway',.299,-.493,3.188,27,2.276,1.809)
    # Public hallway to teaching rooms. Four shallow treads at the change in level.
    g.group('49 Christopher Ingold / 10 Upper lobby and link')
    f.slab('Vestibule rear wall',-2.937,4.232,16.173,16.437,G,4.127,'nCast')
    f.b('College sign',.732,16.131,2.771,3.713,.099,.971,'nPetrol',.018)
    f.txt('UCL    /    CHEMISTRY',.737,16.071,2.824,.246)
    f.txt('C H R I S T O P H E R    I N G O L D',.739,16.067,2.563,.076)
    for sign in (-1,1):
        r=f.at((-1.327 if sign<0 else 3.944),13.475,-sign*T)
        for i in range(4):
            y=.177+i*.349;h=G+(Z-G)*(i+1)/4
            r.b('Stair',0,y,h-.123,3.915,.351,.246,'nStone')
            r.b('Nosing',0,y-.134,h+.008,3.912,.043,.016,'nIron')
        for x in(-1.881,1.878):
            r.path('Red top rail',[(x,-.174,G+.011),(x,-.167,G+.927),(x,1.422,Z+.927),(x,1.592,Z+.926),(x,1.592,Z)],.027,'eCoral')
            r.b('Jamb',x*1.095,.565,2.426,.176,2.283,3.395,'wallIvory')
        r.b('Directional sign',0,-.079,3.741,2.317,.071,.37,'nGlaze')
        r.txt('LECTURE  THEATRES' if sign<0 else 'G20    /    G21',0,-.127,3.745,.136)
    f.light('Turn foyer',1.236,13.264,3.819,61,3.997,3.814)
    plinth(f,-23.943,-2.711,10.699,16.671,Z,'nThreshold')
    plinth(f,5.331,26.063,10.719,16.676,Z,'nLino')
    f.slab('Teaching ceiling',-23.971,-2.852,10.679,16.698,4.08,4.143,'plasterWhite')
    f.slab('Teaching ceiling',5.489,26.149,10.745,16.654,3.896,4.102,'nCast')
    f.slab('Locker wall',-24.028,-2.414,16.417,16.658,Z,4.139,'nCast')
    f.slab('Return',5.198,26.119,16.422,16.764,Z,4.026,'wallIvory')
    f.slab('End',25.681,26.097,10.757,16.671,Z,4.062,'nMantel')
    f.slab('Corner return',-4.727,-2.783,10.571,10.874,Z,4.283,'nStone')
    f.slab('Corner return',-24.103,-20.063,10.538,10.851,Z,4.331,'nStone')
    f.slab('Under bridge',-23.935,-2.689,16.659,19.129,-.127,4.221,'nStone')
    for j in range(6):
        x=-21.711+3.364*j
        strip(f.at(x,13.611,T),0,0,4.066,.11,2.199)
        f.light('Teaching hall',x,13.617,3.764,58,2.802,3.601)
    for j in range(5):
        x=7.318+4.011*j
        strip(f.at(x,13.617,T),0,0,3.888,.11,2.341)
        f.light('Cluster lobby',x,13.493,3.589,51,3.345,3.379)
    f.b('Fire separation',-13.476,11.073,3.967,16.069,.241,.127,'eChrome')
    # Room name signs on the corridor side.
    for x,t in ((-9.073,'XLG1   /   Chemistry'),(-16.137,'XLG2   /   Auditorium')):
        f.b('Sign',x,10.903,2.792,2.47,.066,.683,'nPetrol',.009)
        f.at(x,10.951,pi).txt(t,0,-.011,2.832,.151)
    for j in range(18):
        x=-21.811+.876*j
        for k in range(3):
            f.b('Lockers',x,16.126,Z+.311+.641*k,.872,.604,.631,'nBlue',.009)
            f.b('Handle',x-.312,15.804,Z+.326+.641*k,.051,.044,.109,'eChrome')
            f.b('Slot',x+.129,15.819,Z+.499+.641*k,.313,.023,.022,'nGlaze')
def seats():
    for i,mat in enumerate(('ePear','eCaramel','eSmoke','nGarnet','nIndigo','nBlue')):
        with g.prototype('Chemistry • seat '+str(i)):
            O.b('Squab',0,0,.474,.533,.389,.086,mat,.028)
            O.b('Back rest',0,.184,.698,.556,.089,.523,mat,.034)
            O.b('Upholstered panel',0,.234,.761,.518,.026,.333,mat,.011)
            O.b('Back hinge',0,.159,.451,.507,.137,.101,'nGlaze')
            for k in (-1,1):
                O.b('Rail',k*.247,.137,.266,.044,.073,.498,'nGlaze')
                O.b('Arm',k*.289,.027,.647,.043,.267,.03,'oakMid'if i<4 else 'nIron',.007)
                O.b('Upright',k*.285,.047,.517,.037,.044,.261,'nIron')
    with g.prototype('Chemistry • writing ledge'):
        O.b('Desk',0,-.316,.733,.674,.281,.046,'nGlaze',.004)
        O.b('Edge',0,-.183,.745,.674,.019,.043,'nSoot',.002)
        O.b('Socket',0,-.358,.757,.124,.054,.009,'nCast',.003)
        for x in(-.036,.036):O.b('Slot',x,-.371,.762,.023,.01,.002,I)
        O.b('Support',0,-.376,.337,.061,.059,.684,'nIron')
        O.b('Panel',0,-.446,.458,.673,.033,.537,'nRock')
def table(f,x,y,z):
    q=f.at(x,y)
    q.b('Podium',0,0,z+.547,4.116,.671,1.074,'nGlaze',.008)
    q.b('Work top',0,0,z+1.071,4.237,.789,.083,'oakMid',.007)
    a=q.at(0,.341,pi)
    a.txt('UCL',-1.401,-.014,z+.399,.353)
    a.txt('CHEMISTRY',.35,-.017,z+.343,.171)
    q.b('Display',.631,.054,z+1.327,.613,.074,.383,'nGlaze',.009)
    q.col('Foot',.637,.117,z+1.166,.034,.107,'eChrome')
    q.path('Lectern mic',[(-1.392,0,z+1.111),(-1.392,0,z+1.385),(-1.376,-.178,z+1.479)],.009,'nIron')
    for s in(-1,1):
        q.b('Papers',s*.377,-.111,z+1.127,.284,.187,.021,'nFlor',.003,.124*s)
def periodic(f,w,h):
    # Symbol bands are original geometry, legible from the aisle.
    f.b('Periodic table',0,0,h,3.712,.081,1.779,'nCast')
    for j,row in enumerate((('H',None,None,None,None,None,None,None,None,None,None,None,None,None,None,None,None,'He'),
                            ('Li','Be',None,None,None,None,None,None,None,None,None,None,'B','C','N','O','F','Ne'),
                            ('Na','Mg',None,None,None,None,None,None,None,None,None,None,'Al','Si','P','S','Cl','Ar'),
                            ('K','Ca','Sc','Ti','V','Cr','Mn','Fe','Co','Ni','Cu','Zn','Ga','Ge','As','Se','Br','Kr'),
                            ('Rb','Sr','Y','Zr','Nb','Mo','Tc','Ru','Rh','Pd','Ag','Cd','In','Sn','Sb','Te','I','Xe'),
                            ('Cs','Ba','La','Hf','Ta','W','Re','Os','Ir','Pt','Au','Hg','Tl','Pb','Bi','Po','At','Rn'),
                            ('Fr','Ra','Ac','Rf','Db','Sg','Bh','Hs','Mt','Ds','Rg','Cn','Nh','Fl','Mc','Lv','Ts','Og'))):
        for i,sym in enumerate(row):
            if not sym:continue
            x=.191*(i-8.5);v=h+.548-j*.191
            m='nAqua'if i==17 else 'eHoney'if i<2 else 'nLino'if i<12 else 'eCement'
            f.b('Tile',x,-.059,v,.184,.038,.184,m,.002)
            if j<2 or i==17:f.txt(sym,x,-.082,v,.079,I)
def lecture(f,big):
    g.group('49 Christopher Ingold / '+('12 Auditorium • XLG2' if big else '11 Chemistry Lecture Theatre • XLG1'))
    w=9.42 if big else 7.689
    d=15.764 if big else 16.072
    z=LG if big else -2.519
    top=Z
    rows,chairs=(15,22) if big else (12,15)
    start=2.824 if big else 3.259
    end=13.979 if big else 14.301
    step=(end-start)/rows;rise=(top-z)/rows
    q=f.at(0,.218,pi)
    # Full floor section and enclosed shell, including the slab below the front seats.
    f.slab('Subfloor',-w,w,0,d,z-.443,z-.037,'concreteFine')
    f.slab('Speaker area',-w,w,0,start,z-.061,z,'nLino')
    f.slab('Board wall',-w,w,-.16,.164,z-.129,4.238,'nCast')
    ceiling=4.083 if big else 4.006
    f.slab('Acoustic lid',-w,w,.061,d+.026,ceiling,ceiling+.211,'ePearl')
    for s in(-1,1):
        x=w*s
        f.b('Side',x,d*.5,(ceiling+z)*.5,.257,d,ceiling-z,'wallIvory')
        a=f.at((w-.139)*s,0,-s*T)
        for j in range(14):
            y=(j+.5)*d/14
            a.b('Panel',-s*y,-.013,2.44,d/14-.012,.063,2.976,'nBone'if big else 'nPanel')
        a.b('Skirting',-s*d*.5,-.024,1.039,d-.117,.079,.109,'nSoot')
        if big:
            q0=f.at(s*(w-.248),3.711,-s*T)
            periodic(q0,3.648,2.224)
        else:
            f.rod('Wall-mounted handrail',((w-.227)*s,start,z+1.093),((w-.227)*s,end,top+.998),.033,'eChrome',8)
    entry=-7.144 if big else 5.788
    sect(f,-w,w,d-.044,z,4.117,[(entry,1.876,top,top+2.334)],'eStucco',.159,'Lobby wall')
    doorway(f.at(entry,d+.023),top,1.751,2.223,'oakDark',False,False)
    f.b('Threshold',entry,d+.046,top-.028,2.111,.367,.059,'nRock')
    if big:
        # Enclosure continues along the back wall up to the connection with the lobby.
        f.slab('Lobby turn',-12.274,-9.351,d-.077,d+.174,top,4.134,'nCast')
    q1=f.at(entry,d+.164,pi)
    q1.b('Sign',0,-.041,top+2.512,1.38,.076,.244,'nIron')
    q1.txt('XLG2' if big else 'XLG1',0,-.091,top+2.512,.159)
    # Continuous upper entrance landing. Seating on the last row is shortened for the level bays.
    f.slab('Rear landing',-w,w,end,d+.014,z-.047,top,'nThreshold')
    for j in range(9):
        y=1.017+j*1.729
        if big:
            f.b('LED slot',0,y,ceiling-.073,15.279,.074,.089,'opalGlow',.009)
            f.b('Shadow',0,y,ceiling-.017,15.489,.248,.044,'nSoot')
        else:
            for x in (-4.459,0,4.459):
                f.b('Luminaire',x,y,ceiling-.067,2.683,.369,.093,'nMantel')
                f.b('Diffuser',x,y,ceiling-.127,2.558,.332,.061,'opalGlow')
    for k in range(14):
        f.b('Ceiling channel',k*1.064-6.919,d*.5,ceiling-.018,.021,d,.044,'nStone')
    rng=Random(1824+int(big))
    for j in range(rows):
        h=z+(j+1)*rise;y=start+(j+.5)*step
        if big:n=chairs if j<14 else 12
        else:n=chairs
        width=(7.739 if big else 5.586)
        f.b('Stepped concrete',0,y,(z+h)*.5-.011,width*2,step+.005,h-z-.034,'nSoot')
        f.b('Carpet',0,y,h-.018,width*2,step+.003,.036,'carpetGrey')
        for s in(-1,1):
            for l in(0,1):
                sh=h-rise*.5*(1-l)
                xx=.5*(width+w-.127)*s;yy=y+(l-.5)*step*.5
                f.b('Aisle',xx,yy,(z+sh)*.5,w-width-.121,step*.5+.004,sh-z,'nThreshold')
                f.b('White nosing',xx,yy-step*.215,sh+.004,w-width-.177,.053,.012,'ePearl')
                f.b('Light',xx+s*.415,yy+.057,sh+.004,.053,.091,.011,'opalWarm')
        for k in range(n):
            a=(k-(n-1)*.5)*.677
            t=(rng.choices([0,1,2,3],[3,2,2,2])[0] if big else 4+j%2)
            f.ins('Chemistry • seat '+str(t),a,y+.092,h,s=(1.,.911 if big else 1.,1.))
            f.ins('Chemistry • writing ledge',a,y+.088,h,s=(1.,.949 if big else 1.,1.))
    if big:
        r=f.at(-9.486,12.677,T)
        r.b('Teaching sign',0,-.071,2.312,1.691,.094,.542,'nIron')
        r.txt('XLG2',0,-.124,2.32,.289)
    # Stage front and teaching screen. The lower hall has clear access across the floor.
    q.b('Projection case',0,-.181,3.27,7.101,.239,.298,'nGlaze',.026)
    q.b('Projection surface',0,-.127,1.371,6.906,.092,3.609,'nCast')
    frame(q,0,-.212,1.369,7.053,.064,3.724,.066,'nGlaze',.005)
    q.b('Screen',0,-.189,1.371,6.837,.023,3.498,'eSky')
    q.b('Banner',0,-.214,2.266,6.204,.031,.862,'nPetrol')
    q.txt('UCL    CHEMISTRY',0,-.242,2.278,.392)
    q.txt('CHRISTOPHER   INGOLD   BUILDING',0,-.242,1.378,.192,'nPetrol')
    for s in(-1,1):
        x=s*(5.436 if big else 5.212)
        q.b('Speaker',x,-.19,2.649,.362,.376,.727,I,.018)
        q.b('Writing board',x,-.097,.374,3.336,.123,2.806,'nCast')
        frame(q,x,-.144,.373,3.447,.117,2.941,.063,'eChrome')
        q.b('Pen tray',x,-.19,-1.082,3.396,.211,.09,'nSoot')
    if not big:
        f.slab('Raised stage',-5.264,5.247,.311,2.41,z,z+.151,'nThreshold')
        f.b('Edge',0,2.356,z+.154,10.513,.064,.011,'nCast')
    table(f,.247,1.496,z if big else z+.151)
    for x in(-4.11,4.11):
        for y in(3.091,8.124,13.218):
            f.light('Lecture lighting',x,y,ceiling-.311,163 if big else 124,6.876 if big else 5.817,4.383)
    f.light('Speaker',0,1.725,3.322,128,6.438,2.776)
def workstation():
    with g.prototype('Chemistry • PC'):
        O.b('Small tower',.347,.137,.668,.18,.311,.174,'nGlaze',.014)
        O.b('Desk',0,0,.748,1.245,.746,.055,'nChalk',.009)
        for s in(-1,1):
            O.b('Leg',s*.539,.11,.378,.074,.097,.683,'nGlaze')
            O.b('Foot',s*.538,0,.031,.081,.649,.056,'nIron',.009)
        O.b('Cable route',0,.216,.581,1.074,.151,.093,'nSoot')
        O.b('Power strip',0,.209,.817,.511,.131,.076,'nCast',.009)
        O.b('Pedestal',0,.093,.804,.249,.226,.034,'nIron',.008)
        O.b('Upright',0,.089,.958,.068,.037,.299,'eChrome')
        O.b('Screen',0,.044,1.179,.625,.067,.393,'nGlaze',.011)
        O.b('LCD',0,.006,1.187,.599,.011,.354,'nPetrol')
        O.b('Tab',0,-.006,1.329,.585,.014,.039,'nPlum')
        O.b('Mask',-.092,-.003,1.176,.303,.012,.213,'nCast')
        for k in range(5):O.b('Text',-.102,-.014,1.244-.032*k,.209-.018*(k%3),.011,.013,'nSoot')
        O.b('Keyboard',0,-.214,.797,.446,.146,.029,'nGlaze',.007)
        for j in range(4):O.b('Keys',0,-.264+.032*j,.814,.394,.022,.006,'nRock')
        O.ball('Mouse',.324,-.211,.811,(.033,.062,.032),I,10,5)
        O.path('Lead',[(.322,-.169,.793),(.316,.019,.797),(.21,.26,.791)],.005,'nIron')
    with g.prototype('Chemistry • blue chair'):
        for j in range(5):
            x=.291*sin(tau*j/5);y=.291*cos(tau*j/5)
            O.rod('Leg',(0,0,.161),(x,y,.077),.027,'nIron',7)
            O.rod('Castor',(x-.026,y,.039),(x+.029,y,.039),.034,'nGlaze',8)
        O.col('Pedestal',0,0,.289,.038,.281,'brushedMetal',10)
        O.b('Blue cushion',0,0,.464,.451,.454,.111,'nBlue',.039)
        O.b('Back support',0,.228,.609,.084,.069,.389,'nIron',.012)
        O.b('Back',0,.201,.767,.467,.087,.423,'nBlue',.036)
        for s in(-1,1):
            O.b('Armrest',s*.241,0,.633,.059,.287,.049,I,.009)
            O.b('Support',s*.236,-.025,.566,.031,.041,.157,I)
def cluster():
    g.group('49 Christopher Ingold / 13 Public PC cluster • G20')
    workstation()
    f=C.at(14.333,1.106)
    z=Z
    plinth(f,-8.322,8.571,0,9.669,z,'carpetGrey')
    f.slab('Ceiling',-8.368,8.738,.012,9.629,3.947,4.135,'plasterWhite')
    f.slab('Right wall',8.263,8.507,.016,9.782,z,3.966,'nCast')
    f.slab('Left wall',-8.173,-7.994,.011,9.814,z,3.961,'wallIvory')
    f.slab('Rear wall',-8.184,8.352,.012,.257,z,4.026,'wallIvory')
    sect(f,-8.176,8.374,9.478,z,3.938,[(-6.597,1.767,z,z+2.262)],'wallIvory',.202,'Lobby lining')
    doorway(f.at(-6.597,9.569),z,1.651,2.181,'nGlaze',False,False)
    f.b('Threshold',-6.597,9.664,z-.018,1.894,.334,.039,'nSlate')
    q=f.at(-6.598,9.734,pi)
    q.b('Sign',1.329,-.019,z+1.559,.713,.088,.321,'nPetrol',.005)
    q.txt('G20',1.329,-.072,z+1.556,.158)
    for y in (2.074,4.731,7.364):
        for j in range(9):
            x=-4.668+1.279*j+(.949 if j>=4 else 0)
            f.ins('Chemistry • PC',x,y,z,pi)
            f.ins('Chemistry • blue chair',x+.039*sin(j*1.76),y+.758,z,.074*((j%4)-1.5))
    q=f.at(.416,.338,pi)
    q.b('Display',0,-.109,2.797,3.182,.099,1.647,'nIron',.011)
    q.b('Graphic',0,-.172,2.797,3.062,.029,1.554,'ucl',.009)
    q.txt('UCL',.906,-.194,3.226,.359)
    q.txt('Public PC Cluster',-.21,-.191,2.746,.221)
    q.txt('G20    /    CHRISTOPHER INGOLD',-.189,-.19,2.432,.096)
    for s in(-1,1):
        q.b('Board',4.121*s,-.113,2.738,3.663,.057,1.309,'nCast')
        frame(q,4.121*s,-.107,2.718,3.756,.105,1.422,.05,'eChrome')
        q.b('Pen ledge',4.121*s,-.157,2.081,3.715,.121,.046,'nMantel')
    for i in range(5):
        x=(i-2)*3.034
        for j in range(4):
            y=1.551+j*2.071
            f.b('Light',x,y,3.926,.589,.61,.044,'opalGlow')
    for x in(-5.18,0,5.181):
        f.light('Computer room',x,4.861,3.815,129,4.511,7.361)
    for s in(-1,1):
        q=f.at((-7.896 if s<0 else 8.171),4.793,-s*T)
        q.b('Notice board',0,.012,2.821,5.362,.097,1.016,'nAqua')
        q.txt('UCL    |    PUBLIC PC CLUSTER',-1.233,-.047,2.918,.108)
        for j in range(5):
            q.b('Notice',.077+.498*j,-.063,2.845,.419,.061,.669,'nFlor')
            for k in range(4):q.b('Text',.078+.497*j,-.101,2.967-.064*k,.302-.067*(k%3),.019,.011,'nSoot')
    # Simple retained ground supports behind the main block's original street rail.
    plinth(C,3.057,40.192,-5.891,.994,.32,'concreteFine')
    C.slab('Closure',3.002,40.211,.988,1.205,.19,4.162,'nSlate')
    for i in range(6):C.b('Pier',5.912+i*5.964,-3.859,2.203,.513,.614,3.964,D)
    C.slab('Office return',4.139,6.107,1.041,10.832,.073,4.034,'nStone')
    C.slab('Office return',22.733,40.149,1.012,10.814,.069,4.124,'nStone')
def views():
    C.cam(485,'Christopher Ingold · reception',(-.734,2.329,2.318),(1.163,7.983,2.348),15.991)
    C.cam(486,'Chemistry · teaching corridor',(-3.613,14.351,2.931),(-11.881,11.686,2.844),17.712)
    F2.cam(487,'Auditorium XLG2 · front',(-7.721,1.261,-1.211),(1.114,8.831,.007),16.081)
    F2.cam(488,'Auditorium XLG2 · rake',(5.886,14.691,2.811),(-1.147,5.039,-.538),16.081)
    F1.cam(489,'Chemistry Lecture Theatre XLG1',(-6.247,1.356,-.88),(-.021,8.704,.263),16.896)
    C.cam(490,'G20 · public PC cluster',(7.651,9.643,2.997),(15.722,5.533,2.854),17.416)
    for i,v in ((485,.111),(486,.106),(487,.181),(488,-.219),(489,.137)):api.CAMERAS[i]['ev']=v
    start=[(.734,-9.171,.071),(.759,-4.39,.071),(.731,-2.763,G),(.373,-1.164,G),(.278,1.82,G),(-.871,3.122,G),(-1.09,4.081,G),(-1.092,6.112,G),(-.128,8.919,G),(-.028,12.259,G)]
    C.walk('Chemistry • Gordon Street to G20',start+[(.89,13.146,G),(3.906,13.434,G),(5.366,13.44,Z),(7.141,13.331,Z),(7.743,12.424,Z),(7.747,10.659,Z),(7.748,7.014,Z),(7.977,3.541,Z)])
    hall=[(-.152,11.363,G),(-.313,12.962,G),(-1.329,13.428,G),(-2.742,13.473,Z),(-5.531,13.489,Z)]
    C.walk('Chemistry • XLG2 to the front',hall+[(-15.522,13.427,Z),(-21.573,13.436,Z),(-22.657,12.128,Z),(-23.81,11.996,Z),(-24.509,12.003,Z),(-24.663,13.383,Z),(-25.612,13.373,Z),(-36.83,13.393,LG),(-37.671,13.414,LG),(-37.793,9.581,LG),(-37.702,8.123,LG)])
    C.walk('Chemistry • XLG1 upper lobby',hall+[(-6.581,13.123,Z),(-6.593,10.777,Z),(-6.621,9.76,Z),(-9.417,9.621,Z),(-11.592,9.523,Z)])
def build():
    entrance();seats();lecture(F2,True);lecture(F1,False);cluster();views()
