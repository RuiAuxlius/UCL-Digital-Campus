"""Gordon Street at Euston Road, including the adjoining Quaker buildings.
The two portals and the roof above the old large meeting room are separate objects.
"""
from north_parts import *
from endsleigh_bentham import sect
D=Frame(-112.677,120.415,atan2(-2.88,37.43)).at(-2.284,-2.057)
T=pi/2
O=Frame()
G=.524;LG=-2.696
BR='stock';S='nCast';R='nAshlar';P='nStone';I='nIron'
def details():
    for tag,h,w,nx,ny in (('Georgian',2.277,1.169,3,4),('Attic',1.386,.942,3,3),('Court',1.849,1.143,3,4)):
        for clear in ((0,1)if tag=='Georgian' else (0,)):
            with g.prototype('Drayton • '+tag+str(clear)):
                f=O
                screen(f,0,.139,0,w,h,nx,ny,'sash','clearPane'if clear else 'darkglass',.024)
                f.b('Meeting rail',0,.112,0,w,.089,.052,'sash')
                f.b('Sill',0,.02,-h*.5-.048,w+.143,.379,.097,S,.005)
                if tag=='Attic':
                    frame(f,0,0,.023,w+.217,.077,h+.174,.109,S,.004)
                else:
                    # A splayed flat arch of gauged headers, sitting in a real reveal.
                    for j in range(9):
                        x=(j-4)*(w/9)
                        f.shape('Gauged flat arch',[(x-.062,h*.5),(x-.079+.003*(j-4),h*.5+.223),(x+.075+.003*(j-4),h*.5+.223),(x+.062,h*.5)],-.013,.082,'brick')
                    for s in (-1,1):f.b('Box sash',s*(w/2+.013),.116,0,.077,.127,h+.031,'sash',.003)
    with g.prototype('Drayton • paired brick quoins'):
        for j in range(46):
            w=.447 if j%2 else .691
            O.b('Quoin',w/2-.03,-.015,j*.226+.112,w,.089,.154,BR,.004)
            O.b('Deep joint',w/2-.016,-.028,j*.226+.19,w,.055,.014,'nRock')
    with g.prototype('Drayton • giant order'):
        # Eighteen flutes per shaft, slight taper and entasis above the first third.
        xy=[((.609-.039*sin(pi*k/5))*cos(tau*(5*j+k)/90),(.609-.039*sin(pi*k/5))*sin(tau*(5*j+k)/90)) for j in range(18)for k in range(5)]
        g.mesh('Greek Doric shaft',[(x*r,y*r,z)for z,r in((.22,1.),(3.19,.995),(6.436,.951),(9.859,.886))for x,y in xy],
               [tuple(range(89,-1,-1)),tuple(range(270,360))]+[(q+i,q+(i+1)%90,q+(i+1)%90+90,q+i+90)for q in(0,90,180)for i in range(90)],R)
        for z,h,r,r2,m in ((.071,.142,.719,.719,S),(.185,.089,.656,.637,R),(9.792,.077,.581,.581,S),(9.883,.083,.604,.611,S),
                            (10.047,.266,.605,.788,R),(10.201,.064,.794,.794,S)):
            O.col('Doric moulding',0,0,z,r,h,m,32,r2)
        O.b('Abacus',0,0,10.307,1.669,1.665,.139,S,.006)
    with g.prototype('Drayton • grille'):
        O.b('Stanchion',-.913,0,.563,.046,.068,1.141,I,.003)
        for i in range(8):O.b('Vertical bar',-.706+.206*i,0,.524,.019,.027,.982,I)
        for z in (.071,.919,1.047):O.b('Top rail',0,0,z,1.855,.046,.027,I,.003)
        O.rod('Ball finial',(-.916,0,1.099),(-.916,0,1.199),.041,I,8,.011)
    with g.prototype('Drayton • cross panel'):
        O.b('Stanchion',-.913,0,.563,.046,.068,1.141,I,.003)
        for z in (.067,.923,1.048):O.b('Rail',0,0,z,1.861,.049,.027,I,.003)
        for u in (-.448,.448):
            for s in(-1,1):O.rod('Diagonal',(u-.448*s,0,.071),(u+.448*s,0,.923),.018,I,5)
            O.b('Stud',u,0,.488,.067,.054,.069,I,.003)
        O.b('Centre',0,0,.517,.033,.051,.949,I)
    with g.prototype('Drayton • roundel'):
        O.rod('Oculus',(0,-.124,0),(0,.059,0),.646,S,32)
        O.rod('Roundel',(0,-.138,0),(0,-.127,0),.557,'nMantel',32)
        for r,y in ((.689,-.099),(.568,-.151)):
            pts=[(r*cos(tau*j/27),y,r*sin(tau*j/27))for j in range(28)]
            O.path('Frame',pts,.049,S,6)
        for j in range(4):
            a=j*T
            O.b('Key',.666*cos(a),-.108,.666*sin(a),.283,.153,.306,S,.006)
    with g.prototype('Drayton • balcony'):
        O.b('Cantilever',0,-.212,0,1.742,.719,.229,R,.005)
        O.b('Drip',0,-.251,.145,1.849,.773,.081,S,.005)
        for s in (-1,1):
            O.b('Corbel',s*.512,-.119,-.162,.203,.434,.211,R,.012)
        O.b('Balcony',0,-.604,.609,1.783,.084,.813,R,.006)
        for j in range(5):O.b('Field',.311*(j-2),-.647,.632,.256,.044,.521,'nStone',.008)
        O.b('Coping',0,-.603,1.022,1.846,.16,.107,S,.005)
def grilles(f,w,z=.233):
    a=max(1,round(w/1.838));d=w/a
    for k in range(a):f.ins('Drayton • '+('cross panel' if k%4==2 else 'grille'),d*((k+.5)-a/2),0,z,s=(d/1.829,1.,1.))
    f.b('End post',w*.5,0,z+.516,.052,.068,1.098,I)
def trim(f,w,attic=True):
    for z,d,h,m in ((.522,.426,1.117,'nStone'),(1.067,.708,.098,S),(11.409,.244,.136,R),
                    (11.613,.393,.279,S),(11.804,.643,.107,S),(11.947,.999,.199,S),(12.133,.913,.171,R),(12.265,1.033,.114,S),(12.347,1.087,.046,'nSoot')):
        f.b('Basement and cornice',0,0,z,w+.071,d,h,m,.004)
    if attic:
        f.b('Attic band',0,0,14.103,w+.027,.277,.367,R)
        f.b('Parapet',0,0,14.292,w+.074,.403,.091,'nStone',.004)
        f.b('Safety rail',0,.378,14.983,w-.144,.053,.044,'nAttic')
        a=max(1,round(w/2.435))
        for j in range(a+1):f.b('Rail upright',(w-.131)*(j/a-.5),.373,14.636,.029,.037,.722,'nAttic')
def wall(f,w,n,side=0,clear=False,low=False):
    """Five-sash front or ten-sash return. Side is the end carrying a balcony and roundel."""
    pad=1.735 if n>=8 else 1.662
    xs=[(w-pad*2)*(i/(n-1)-.5) for i in range(n)] if n>1 else [0]
    f.slab('Luton brick',-w/2,w/2,0,.394,.036,1.064,'nStone')
    z=1.063
    for k,(mid,u,h,tag)in enumerate(((2.348,1.169,2.277,'Georgian'),(5.933,1.169,2.277,'Georgian'),(9.446,1.169,2.277,'Georgian'),(13.094,.942,1.386,'Attic'))):
        if k==3 and low:continue
        holes=[]
        for j,x in enumerate(xs):
            special=bool(side)and j==(1 if side<0 else n-2)
            if special and k==2:
                f.ins('Drayton • roundel',x,0,mid)
                continue
            f.ins('Drayton • '+tag+str(int(clear and k==0)),x,0,mid)
            holes.append((x,u,mid-h*.5,mid+h*.5))
            if special and k==1:
                frame(f,x,-.033,mid,1.719,.131,2.761,.214,S,.006)
                f.b('Hood',x,-.052,mid+1.419,1.841,.367,.177,S,.005)
                f.b('Block',x,-.045,mid+1.638,1.271,.218,.237,R)
                f.ins('Drayton • balcony',x,0,mid-1.592)
        Z=(4.424,7.956,12.193,14.294)[k]
        sect(f,-w/2,w/2,0,z,Z,holes,BR,.376,'English bond')
        z=Z
    trim(f,w,not low)
def portal(f,entry=False):
    # Pilasters in antis carry the lintel. The grey limestone threshold sits clear of the paving.
    for s in(-1,1):
        f.ins('Drayton • giant order',2.101*s,.156,G)
        x=s*4.355
        f.b('Anta',x,.725,5.842,2.183,1.792,10.437,R,.006)
        f.b('Inset pilaster',x,-.208,5.783,1.767,.178,10.061,S,.007)
        for z,w,d,h,m in ((.716,2.288,2.113,.374,S),(.953,2.231,2.01,.134,R),(10.346,2.241,2.078,.136,S),(10.558,2.299,2.175,.271,R),(10.787,2.387,2.368,.201,S)):
            f.b('Dressed pilaster',x,.723,z,w,d,h,m,.008)
        for j in range(3):
            f.b('Bolt',x,-.335,2.524+j*.137,.094,.088,.093,'bronze')
    for z,d,h,m,w in ((11.019,2.604,.254,S,11.173),(11.263,2.719,.211,R,11.329),(11.907,2.619,1.091,S,11.275),
                       (12.489,2.792,.132,R,11.403),(12.622,2.941,.146,S,11.61),(12.801,3.179,.225,'nCast',11.821),
                       (12.936,3.212,.064,'lead',11.874),(13.491,1.283,1.074,R,10.684),(14.088,1.395,.149,S,10.849)):
        f.b('Entablature',0,.691,z,w,d,h,m,.008)
    # Two flanking sign bands preserve the scale of signage in the reference.
    if entry:
        f.b('Department sign',4.357,-.336,2.016,.671,.128,.422,'nIron',.007)
        f.txt('UCL',4.507,-.408,2.089,.137)
        f.txt('Economics',4.281,-.408,1.924,.086)
        f.b('Stone sign',2.417,-1.911,.491,1.708,.418,.899,'nCast',.011)
        f.b('Inlaid strip',2.416,-2.143,.689,1.414,.066,.32,'nIron',.006)
        f.txt('Drayton House',2.421,-2.182,.696,.135)
        for s in(-1,1):
            for j,txt in enumerate(('DRAYTON','HOUSE')):f.txt(txt,s*4.352,-.303,6.914-j*.213,.158,'nMantel',.003)
    sect(f,-3.331,3.331,1.421,G,10.91,[(0,2.217,G,3.628)],R,.436,'Dressed portico')
    for z,h in ((6.178,3.402),(9.71,1.358)):
        screen(f,0,1.33,z,1.776,h,4,6 if z<8 else 3,'sash','darkglass')
        frame(f,0,1.378,z,2.13,.175,h+.372,.186,S,.009)
    for z,d,h,w,m in ((3.737,.464,.222,2.881,S),(3.943,.622,.164,3.043,S),(4.034,.691,.093,3.119,R)):
        f.b('Door lintel',0,1.363,z,w,d,h,m,.006)
    if entry:
        doorway(f.at(0,1.627),G,1.937,2.456,'oakDark',True,True,'nEbon')
        screen(f,0,1.48,3.379,2.221,.417,4,1,'oakDark','glass')
    else:
        doorway(f.at(0,1.621),G,1.957,2.521,'oakDark',True,False,'nEbon')
        screen(f,0,1.542,3.378,2.201,.428,4,1,'oakDark','glass')
    f.slab('Entrance paving',-5.679,5.677,-1.392,1.943,.011,G,'nStone')
    for i in range(3):
        f.b('Shallow step',0,-1.611-.409*i,G-.152*i-.085,5.914,.471,.171,'nCast',.006)
        f.b('Nosing',0,-1.821-.409*i,G-.152*i+.002,5.899,.038,.004,'nMantel')
    for s in(-1,1):
        grilles(f.at(s*4.322,-1.329),2.617,G)
        f.b('Dressed podium',s*4.327,-1.29,.354,2.711,.397,.592,'nAshlar')
        f.b('Globed lantern',s*1.717,1.25,3.241,.189,.273,.557,'nEbon',.012)
        f.b('Milk glass',s*1.716,1.102,3.257,.148,.075,.479,'opalWarm',.006)
    f.slab('Entrance mat',-1.072,1.074,-.818,1.636,G,G+.009,'nIron')
def ends(f,entry):
    for s in (-1,1):
        q=f.at(s*12.095,1.411)
        wall(q,13.355,5,clear=entry)
        q.ins('Drayton • paired brick quoins',-6.656 if s<0 else 6.656,0,1.074,s=(1 if s<0 else -1,1.,1.))
        f.b('Parapet band',s*4.999,1.498,13.297,2.179,.687,1.864,BR)
        f.b('Raised base',s*12.064,-.939,.126,13.383,.37,.331,R,.008)
        grilles(f.at(12.066*s,-.932),13.348,.293)
        f.b('Basement grating',s*12.077,.348,.051,13.439,2.401,.165,'nGlaze')
        for j in range(36):f.b('Grate bar',s*12.138+(j-17.5)*.368,.267,.166,.048,2.429,.06,'lead')
    f.slab('Roof balustrade',-5.532,5.532,1.27,1.618,12.024,14.284,BR)
    portal(f,entry)
def envelope():
    details()
    g.group('47 Drayton House / 01 Distyle portico • Gordon Street')
    ends(D,True)
    for s in(-1,1):
        g.group('47 Drayton House / 02 '+('Euston Road' if s<0 else 'Endsleigh Gardens'))
        side=D.at(s*18.758,16.664,s*T)
        wall(side,30.535,10,s*-1)
        side.ins('Drayton • paired brick quoins',-15.237 if s>0 else 15.237,0,1.074,s=(1 if s>0 else -1,1.,1.))
        side.b('Rail base',0,-2.184,.216,30.453,.384,.449,R,.004)
        grilles(side.at(0,-2.173),30.45,.434)
        side.b('Basement well',0,-.927,.057,30.438,2.246,.139,'nGlaze')
        grilles(D.at(19.709*s,-.933),2.224,.286)
        grilles(D.at(20.891*s,.251,s*T),2.394,.286)
        D.b('Plinth corner',19.771*s,-.938,.157,2.35,.365,.351,R,.005)
        D.b('Return plinth',20.888*s,.187,.157,.358,2.452,.345,R,.005)
        D.b('Grate bed',19.741*s,.238,.041,2.214,2.441,.164,'nRock')
        for x in(-13.777,9.861):side.col('Downpipe',x,-.119,5.965,.067,10.968,'lead',9)
        D.slab('Attic roof',min(s*18.71,s*11.567),max(s*18.71,s*11.567),1.577,31.95,13.733,14.095,'lead')
        D.slab('Eaves',min(s*18.687,s*11.514),max(s*18.687,s*11.514),1.873,31.926,4.021,4.318,'nMantel')
        D.slab('Soffit under rooms',min(s*18.673,s*11.552),max(s*18.673,s*11.552),1.849,31.919,7.449,7.738,'nMantel')
        # Internal return of the office wing faces the sunken court.
        a=D.at(s*11.692,20.727,-s*T)
        a.b('Office wing',0,.136,7.032,22.563,.322,14.123,BR)
        for j in range(8):
            for z in(2.432,5.916,9.288,12.905):a.ins('Drayton • Court0',(j-3.5)*2.697,-.183,z)
        a.b('Courtyard coping',0,.067,14.132,22.561,.527,.133,S)
    D.slab('Flat roof',-11.643,11.643,1.575,9.919,13.739,14.099,'lead')
    D.slab('Stair overrun',-4.153,4.464,5.546,9.217,14.023,15.471,'nStone')
    D.slab('Lift roof',-4.219,4.537,5.43,9.33,15.441,15.64,'lead')
    for j in range(3):
        D.b('Louvre',2.267,5.537,14.657+j*.187,2.173,.098,.127,I)
        D.b('Landing',-1.106,5.402,14.378+.215*j,2.618,.137,.121,'nGlaze')
    D.slab('Office slab',-11.698,11.701,1.833,9.837,4.019,4.286,'nMantel')
    D.slab('Upper floors',-11.697,11.695,1.831,9.859,7.643,7.941,'nMantel')
    r=D.at(0,9.866,pi)
    r.b('Court backing',0,.188,9.013,23.52,.395,10.122,BR)
    for i in range(8):
        for z in (5.941,9.597,13.058):r.ins('Drayton • Court0',(i-3.5)*2.781,-.178,z)
    r.b('Roof edge',0,.013,14.118,23.771,.583,.144,S)
    D.slab('Over court',-8.042,8.572,22.183,31.999,.033,3.907,BR)
    D.slab('Court roof',-8.174,8.696,22.143,32.011,3.907,4.107,'lead')
    D.slab('Covered void',-11.823,11.834,10.121,31.846,.011,.083,'nSoot')
    for j in range(6):
        x=-6.77+j*2.765
        D.ins('Drayton • Court0',x,21.976,2.224)
        D.b('Window lintel',x,22.058,3.272,1.407,.187,.183,R)
        D.b('Glass block',x,22.083,1.098,1.413,.324,.436,S)
    for x in (-6.219,4.749):
        D.b('Bench base',x,16.742,.267,2.214,.521,.417,'nStone',.021)
        D.b('Seat',x,16.742,.512,2.31,.604,.086,'oakMid',.017)
    for x,y in ((4.918,15.641),(-3.293,13.828),(1.479,18.043)):
        D.col('Tub',x,y,.462,.341,.745,'nThreshold',12,.523)
        D.col('Mulch',x,y,.844,.489,.036,'nEbon',12)
        for j in range(9):
            t=j*2.391
            v=(x+.382*cos(t),y+.372*sin(t),1.061+.153*(j%4))
            D.rod('Branch',(x,y,.774),v,.031,'bark',6,.016)
            D.ball('Evergreen',*v,(.362,.293,.362),'leaf'+str(1+j%4),7,5)
    # Shaded retaining walls and actual rooms below ground are made by the interior layer.
    for n,(x,y,r0,title) in enumerate(((17.403,1.404,0,'GORDON'),(18.755,2.764,T,'ENDSLEIGH'))):
        f=D.at(x,y,r0)
        f.b('Street plaque',0,-.032,4.731,.83,.078,.455,'nCast',.012)
        f.txt(title,0,-.079,4.814,.131,I)
        f.txt('STREET'if not n else 'GARDENS',0,-.079,4.652,.121,I)
def meetinghouse():
    g.group('47 Drayton House / 03 Friends House • Endsleigh Gardens')
    # The small meeting house has a centred triple of almost full-height arched windows.
    f=D.at(18.663,47.59,T)
    f.b('Raised base',0,.046,.544,31.371,.731,1.109,P)
    for j in range(-3,4):
        x=j*4.192
        w=2.671 if abs(j)<2 else 1.955
        z=6.947 if abs(j)<2 else 4.891
        q=f.at(x,.316 if abs(j)==2 else 0)
        sect(q,-2.12,2.12,0,.513,10.907,[(0,w,1.084,z+w/2+.057)],BR,.426,'Luton brick')
        screen(q,0,.217,.5*(1.09+z),w,z-1.086,5 if abs(j)<2 else 3,8 if abs(j)<2 else 4,'sash','darkglass',.036)
        q.b('Arched glass',0,.228,z+w/4,w,.018,w/2+.087,'darkglass')
        arch(q,0,.079,.178,z,w,w/2,.139,BR)
        for k in range(13):
            a=k*pi/12
            q.rod('Glazing fan',(0,.187,z),(.49*w*cos(a),.181,z+.49*w*sin(a)),.018,'sash',5)
        q.b('Keystone',0,-.093,z+.527*w,.349,.276,.319,S,.004)
        for s in (-1,1):
            q.b('Springer',s*w*.5,-.062,z,.319,.273,.163,S,.004)
            q.b('Recessed jamb',s*(.5*w+.079),-.061,(z+1.103)*.5,.149,.214,z-1.103,S)
        if abs(j)==2:
            screen(q,0,-.067,8.324,2.593,1.889,5,3,'sash','glass')
            q.b('Sill',0,-.071,7.324,2.913,.335,.129,S)
        elif abs(j)==3:
            q.ins('Drayton • roundel',0,0,8.137)
        else:
            for s in(-1,1):screen(q,.837*s,-.064,9.916,1.058,.851,3,2,'sash','glass',.021)
    f.b('Stone frieze',0,.033,10.966,30.117,.682,.683,R,.004)
    f.b('Dentil',0,-.197,11.326,30.166,.619,.122,S,.004)
    f.b('Cornice',0,.021,11.534,30.289,1.401,.311,S,.007)
    f.b('Coping',0,-.399,11.721,30.354,.73,.113,'nMantel')
    f.b('Rear',0,1.228,5.86,31.161,1.323,11.791,BR)
    for s in(-1,1):f.b('Corner',15.144*s,.511,5.927,1.053,1.143,11.804,BR)
    g.group('47 Drayton House / 04 Friends House • Euston Road')
    f=D.at(-18.832,47.628,-T)
    f.slab('Meeting house facade',-15.917,15.841,1.643,2.439,.091,11.99,R)
    for x in (-5.437,-1.812,1.812,5.437):f.ins('Drayton • giant order',x,.107,G)
    for x in(-3.623,0,3.623):
        doorway(f.at(x,1.547),G,1.956,2.494,'nEbon',True,False,'oakDark')
        screen(f,x,1.538,3.475,2.117,.485,4,1,'nEbon','glass')
        f.b('Architrave',x,1.427,3.941,2.513,.521,.284,S,.006)
        for j in range(-3,4):f.col('Fasces',x+.139*j,1.414,4.435,.063,.656,S,8)
        screen(f,x,1.557,6.602,1.971,2.397,4,5,'sash','glass')
        frame(f,x,1.349,6.593,2.329,.329,2.784,.17,S,.009)
    for s in(-1,1):
        f.b('Side bay',11.897*s,.913,5.621,7.874,1.948,11.102,BR)
        f.b('Door bay',10.729*s,.049,5.647,4.119,.521,11.209,R)
        for x in (7.828,13.459):
            f.b('Pilaster',s*x,.427,5.491,1.722,1.433,10.991,S,.008)
            for z in (.684,10.579,10.814):f.b('Anta',s*x,.403,z,1.911,1.669,.176,R)
        x=10.629*s
        doorway(f.at(x,-.253),G,1.828,2.462,'oakDark',False,False,'nEbon')
        screen(f,x,-.323,3.778,1.871,1.395,4,3,'nEbon','glass')
        frame(f,x,-.26,2.743,2.191,.217,4.507,.182,S,.004)
        f.b('Pediment',x,-.231,4.993,2.439,.517,.177,S,.004)
        f.ins('Drayton • Georgian0',x,-.446,7.305)
        frame(f,x,-.335,7.301,1.587,.366,2.817,.198,S,.004)
        for z,t in((6.873,'FRIENDS'),(6.569,'HOUSE')):f.txt(t,s*7.84,-.299,z,.184,'nSoot')
    for z,h,d,m in ((10.991,.273,2.593,R),(11.591,1.053,2.611,S),(12.193,.168,2.759,R),(12.347,.157,2.96,S),(12.524,.213,3.133,S),(12.697,.124,3.187,P)):
        f.b('Entablature',0,.677,z,28.983,d,h,m,.005)
    f.b('Landing',0,.207,G*.5,28.741,3.021,G,'nCast')
    for j in range(3):f.b('Tread',0,-1.538-.362*j,G-.152*j-.079,28.752,.429,.159,'nAshlar',.005)
    g.group('47 Drayton House / 05 Roof lantern over the meeting hall')
    D.slab('Hall',-16.197,17.451,31.865,63.488,.058,9.227,'lodgebrick')
    D.slab('Hall roof',-18.738,18.717,31.874,63.461,9.188,9.376,'lead')
    D.slab('Ridge',-14.861,15.264,34.171,59.764,9.366,11.632,'lodgebrick')
    D.slab('Upper roof',-15.054,15.393,34.017,59.908,11.614,11.823,'lead')
    # Concentric rooflights in the replacement roof of The Light.
    D.slab('Roof box',-12.935,7.164,37.761,57.068,11.813,13.965,'nGlaze')
    D.slab('Lantern glazing',-13.156,7.431,37.622,57.191,13.953,14.115,'glass')
    for k in range(13):D.b('Zinc seam',-13.028+1.688*k,47.391,14.148,.063,19.494,.116,'lead')
    for j in range(10):D.b('Zinc seam',-2.77,37.753+2.156*j,14.162,20.513,.073,.143,'nAttic')
    g.group('47 Drayton House / 06 Friends House • east courtyard')
    for s in(-1,1):
        x=-18.826 if s<0 else 17.289
        wall(D.at(x,79.162,s*T),31.414,10,s)
        a=D.at(7.158*s,72.379,-s*T)
        a.b('Brick wall',0,.154,7.065,17.312,.387,14.125,BR)
        for i in range(6):
            for z in(2.368,5.941,9.545,12.977):a.ins('Drayton • Court0',2.611*(i-2.5),-.231,z)
        D.slab('East offices',min(x,s*7.221),max(x,s*7.221),63.455,94.799,13.978,14.127,'lead')
        D.slab('East office floors',min(x,s*7.394),max(x,s*7.394),63.445,94.614,3.667,3.848,P)
    ends(D.at(-.764,96.261,pi),False)
    D.slab('Upper deck',-10.077,10.053,79.246,94.681,13.937,14.128,'lead')
    for y,r in ((64.366,pi),(79.293,0)):
        f=D.at(0,y,r)
        f.b('Court wall',0,.293,7.047,15.036,.532,14.124,BR)
        for k in range(5):
            for z in(2.361,5.913,9.422,12.893):f.ins('Drayton • Court0',2.869*(k-2),-.189,z)
    D.slab('Quiet court',-7.17,7.191,64.03,79.621,.01,.234,'nMantel')
    D.slab('East walk',-20.273,17.864,95.091,101.678,-.161,.072,'paving2')
    grilles(D.at(18.848,79.073,T),31.308,.318)
    grilles(D.at(-20.144,79.073,-T),31.308,.318)
def street():
    g.group('47 Drayton House / 07 Gordon Street and Endsleigh Gardens')
    # The pavement between the basement rail and the crossing turns across the chamfer.
    m=['paving3','paving5','paving4','paving2','paving4']
    tile(D,'Flags',-23.312,20.381,-4.917,-.881,.066,.927,.653,m,.008,.058)
    tile(D,'Corner',20.384,21.93,-3.295,-.881,.066,.929,.692,m,.008,.058)
    D.poly('Kerb corner',[(20.38,-3.295),(20.375,-4.916),(21.932,-3.295)],-.058,.067,'paving2')
    tile(D,'Return',20.863,22.181,-.872,31.981,.067,.65,.951,m,.008,.057)
    tile(D,'Euston return',-24.791,-20.933,-3.935,31.966,.067,.667,.984,m,.008,.053)
    for x,X,y,Y in ((18.517,21.974,31.946,63.523),(18.917,21.393,63.525,96.826),(-24.805,-18.837,31.966,64.186),(-24.769,-20.075,64.19,96.157)):
        D.slab('Flagstone walk',x,X,y,Y,-.058,.066,'sidewalk')
    # Road surface aligned to the approach, below the adjoining Bartlett flags.
    for z,(a,b,w) in enumerate((((-33.187,-9.031),(-10.683,-9.114),9.11),((-10.683,-9.114),(24.514,-11.929),10.217),
                 ((25.698,-16.074),(25.284,16.891),7.37),((25.288,16.863),(24.74,60.164),7.279),((24.74,60.139),(24.341,98.87),6.718))):
        f,h=edge(D,a,b)
        f.b('Road',0,0,.0003+z*.0013,h+.122,w,.038,'asphalt')
    for k in range(10):
        D.b('Crossing stud',12.815+.681*k,-4.236,.07,.069,.286,.009,'nSoot')
    D.poly('Tarmac',[(-11.,-9.838),(-11.,-4.491),(22.314,-4.377),(24.367,-12.361)],-.027,.021,'asphalt')
    D.slab('Pavement bed',-20.916,21.001,-1.073,1.433,-.141,.028,'nThreshold')
    D.slab('Road',20.36,22.444,-6.577,-3.227,-.108,.019,'asphalt')
    for a,b in (((-23.618,-4.916),(20.379,-4.916)),((20.379,-4.916),(21.926,-3.287)),((21.926,-3.287),(22.158,31.927)),
                ((22.158,31.927),(21.421,96.882)),((-24.814,96.174),(-24.814,-4.074))):
        f,w=edge(D,a,b);n=max(1,round(w/.914))
        for k in range(n):f.b('Granite kerb',w*((k+.5)/n-.5),-.061,.002,w/n-.004,.191,.126,'granite',.005)
        f.b('Yellow line',0,-.354,.028,w,.071,.008,'ochre')
    for k in range(4):
        for y in (-7.119,-7.568):
            D.b('Broken line',22.517+1.832*k,y,.027,1.023,.167,.007,'white')
    for x in (-13.766,9.869):
        D.col('Lamp standard',x,-4.12,3.592,.074,7.109,'nIron',12,.044)
        D.col('Base',x,-4.12,.863,.121,1.503,'nIron',10,.104)
        D.path('Crook',[(x,-4.119,7.103),(x,-4.288,7.553),(x,-4.977,7.899),(x,-6.153,8.042)],.058,'nIron')
        D.b('Lantern',x,-6.111,7.989,.271,.916,.151,'nIron',.013)
        D.b('Lamp',x,-6.143,7.906,.201,.768,.027,'opalWarm')
    for x,y in ((4.963,-3.678),(21.587,7.361)):
        q=D.at(x,y,0 if x<10 else T)
        q.col('Post',0,0,1.677,.047,3.248,'eChrome')
        q.b('Sign',0,-.047,2.754,.752,.064,.927,'nCast',.009)
        q.rod('Rim',(0,-.091,2.847),(0,-.111,2.847),.288,'signalRed',24)
        q.rod('Centre',(0,-.115,2.847),(0,-.121,2.847),.239,'white',24)
        q.txt('20',0,-.129,2.846,.257,I);q.txt('ZONE',0,-.091,2.417,.12,I)
def views():
    D.cam(246,'Drayton House · from the junction',(27.156,-17.851,2.251),(5.849,4.829,6.886),17.752)
    D.cam(247,'Department of Economics · Gordon Street',(-6.711,-10.119,1.837),(.611,.49,5.873),14.86)
    D.cam(248,'Friends House · Euston Road',(-36.422,27.71,2.164),(-16.788,44.232,6.529),19.224)
def build():
    envelope();meetinghouse();street();views()
    import endsleigh_economics
    endsleigh_economics.build()
