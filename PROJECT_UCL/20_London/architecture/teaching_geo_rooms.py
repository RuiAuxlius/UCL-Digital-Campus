"""Teaching, drawing-room and astronomy furniture for the North-West Wing."""
from teaching_geography import *
def theatre():
    f=THEATRE
    g.group(D+'07 Lecture Theatre • G22')
    # The paired wood doors have four clear upper panes over solid lower panels.
    q=Room(-67.891,-57.429,pi,G)
    for s in (-1,1):
        a=q.at(s*.852,.064,-s*1.526)
        a.b('Lower panel',-s*.413,0,.422,.826,.072,.844,'oakMid')
        frame(a,-s*.413,0,1.577,.825,.084,1.52,.071,'oakMid',.005)
        screen(a,-s*.413,0,1.57,.761,1.458,2,2,'oakMid','clearPane')
        a.b('Plate',-s*.413,-.067,.106,.774,.026,.169,J)
        a.rod('Pull',(-s*.742,-.147,.957),(-s*.742,-.147,1.419),.023,'tGilt')
    frame(q,0,0,1.245,1.898,.203,2.513,.094,'oakMid',.004,bottom=False)
    q.b('Sign',0,-.141,2.556,1.514,.042,.193,I,.003)
    q.txt('Lecture Theatre    /    G22',0,-.169,2.547,.099)
    f.b('Floor',0,5.762,.006,7.09,11.411,.017,'tFelt')
    for val,c in enumerate(('tPlum','tSoft','tKey')):
        with g.prototype('Geography • seat '+str(val)):
            for x in(-.207,.207):
                O.b('Side',x,.174,.401,.032,.063,.791,'nIron')
                O.b('Shoe',x,.132,.032,.063,.237,.063,'nIron')
                O.b('Hinge',x,0,.426,.037,.414,.044,'tWire')
                O.b('Post',x,-.356,.353,.032,.026,.706,'nIron')
            O.b('Seat pad',0,-.024,.462,.452,.423,.086,c,.031)
            O.b('Back',0,.22,.732,.456,.097,.349,c,.029)
            O.b('Back welt',0,.157,.736,.41,.023,.312,c,.013)
            O.b('Table',0,-.418,.739,.484,.294,.041,P,.003)
            O.b('Rail',0,-.486,.687,.483,.061,.059,I)
    rng=Random(112)
    for j in range(6):
        y=3.442+j*1.102;z=.026+.159*j
        f.slab('Concrete',-3.533,3.542,y,11.483,.016,z,'terrazzo')
        f.b('Edge',0,y+.031,z+.004,7.076,.066,.009,'tInk')
        for k in range(10):
            x=(k-4.5)*.484
            f.ins('Geography • seat '+str(rng.choice((0,0,1,1,2))),x,y+.734,z+.013)
            if not j:f.b('Modesty panel',x,y+.164,z+.474,.484,.063,.487,'nRock')
    for side in (-1,1):
        x=side*3.438
        f.path('Handrail',[(x,3.244,.938),(x,8.979,1.745),(x,10.741,1.754)],.031,'tWire')
        for j in range(6):
            f.rod('Bracket',(x,3.498+j*1.116,.936+.159*j),(side*3.627,3.498+j*1.116,.884+.159*j),.016,J)
    # Acoustic oak lining on the aisle, sash windows opposite and two angled rear cheeks.
    f.b('Acoustic lining',-3.539,7.253,2.216,.079,8.481,4.41,'nDesk')
    for k in range(70):
        y=3.152+k*.118
        f.b('Slat',-3.489,y,2.18,.024,.013,4.422,'nSand')
    for s in(-1,1):f.b('Panel',s*3.044,11.446,2.184,.892,.14,4.439,'nDesk')
    r=f.at(3.527,5.408,-T)
    for x in (-3.292,0,3.292):daylight(r,x,.007,2.628,1.443,2.393,2)
    r.light('Geography G22 | daylight',0,-.329,2.663,377.,1.266,8.238,(.209,-4.913,.866),(.761,.877,1.))
    f.rod('Clock',(0,11.442,3.153),(0,11.312,3.153),.233,'nIron',24)
    f.rod('Face',(0,11.333,3.153),(0,11.287,3.153),.209,W,24)
    f.path('Hands',[(-.131,11.275,3.094),(0,11.275,3.153),(.094,11.275,3.276)],.01,I)
    r=f.at(0,.153,pi)
    r.panel(0,-.029,2.064,5.681,2.383)
    r.b('Screen',0,-.084,2.064,4.686,.023,2.337,'nWash')
    r.b('Header',0,-.099,3.047,4.682,.009,.367,'tDeep')
    r.txt('Geography   /   London',0,-.11,3.039,.219)
    r.txt('Cartography and visualisation',0,-.116,2.491,.191,I)
    for row in range(12):
        r.path('Contour',[(1.387*cos(k*tau/36)*(1.-.048*row)+.19*sin(2*k*tau/36),-.124,1.682+.51*sin(k*tau/36)*(1.-.063*row)+.11*cos(3*k*tau/36))for k in range(37)],.008,'tAqua'if row%3 else 'tCivic',4)
    podium(r,1.374,-1.574,.015)
    desk(r,-1.017,-1.646,2.459,.917,m='nWash')
    taskchair(r,-.863,-.88,0)
    r.b('Projector',.094,-5.674,3.959,.446,.324,.127,'nCast',.009)
    r.col('Hanger',.098,-5.675,4.178,.044,.441,J)
    for y in(1.637,4.621,7.599,10.309):
        for x in (-2.110,0,2.11):strip(f,x,y,4.421,.576,.554)
        f.light('Geography | G22',0,y,4.173,197.,5.819,2.255)
def historic_screen(f):
    # The Deptford niche is concealed, as it normally is in the refitted teaching room.
    # Hide only the removable screen collection to exhibit the brickwork behind it.
    g.group(D+'08 G23 / 1513 niche • historical interpretation')
    f.b('Background',0,.382,1.807,3.226,.132,3.337,'nFossil')
    rng=Random(1513)
    for j in range(39):
        z=.201+j*.083
        for k in range(14):
            x=(k-6.5+.5*(j%2))*.229
            if .431<z<1.641+max(0.,1.-abs(x)/.523)*.237 and abs(x)<.565:continue
            f.b('Tudor brick',x,.24,z,.219,.167,.073,rng.choice(('redbrick','brick','teak','nSoot','nOxide')),.003)
    for s in (-1,1):
        def xy(t):return s*(.622*(1-t)**2+.622*(1-t)*t*(1.289-1.186*t)),1.557+1.157*t
        for k in range(15):
            x,z=xy(k/15);X,Z=xy((k+1)/15)
            f.tilt('Ogee hood',(x,z),(X,Z),.068,.181,.121,'nRock',.004)
            f.tilt('Drip',(x*1.125,z+.127),(X*1.125,Z+.127),-.033,.098,.071,'nSoot')
        f.b('Reveal',s*.564,.109,1.169,.097,.236,.893,'nSoot')
        f.tilt('Intrados',(s*.584,1.595),(0,1.913),.053,.139,.089,'nRock',.007)
    f.b('Tablet',0,.004,.469,1.338,.224,.409,'nRock',.009)
    f.txt('1   5   1   3',0,-.114,.471,.17,'nSoot')
    f.b('Sill',0,-.021,.748,1.368,.341,.166,'nSoot',.009)
    g.group(D+'08 G23 / Removable screen')
    f.b('Plasterboard',0,-.275,2.147,4.917,.174,4.373,W)
    f.panel(0,-.385,2.081,3.434,2.079)
    f.b('Header',0,-.452,2.947,3.401,.074,.327,'tCivic')
    f.txt('UCL    /    Geography',0,-.496,2.926,.159)
    f.txt('Urban history',0,-.419,2.315,.214,'tInk')
def seminar():
    f=SEMINAR
    g.group(D+'08 G23 / Seminar room')
    f.b('Carpet',0,5.749,.009,5.171,11.532,.017,'carpetGrey')
    for x in (-1,1):
        for k in range(2):
            desk(f,x*.926,3.923+2.776*k,1.848,2.771,m='oakLight')
            for j in range(3):taskchair(f,x*2.057,2.947+.892*j+2.777*k,-x*T,'tPlum',.884)
            f.ins('Tutorial • stack of books',.412*x,3.778+2.411*k,.775,r=.18*x)
    # A console reveals the surviving niche only when the shell panel is hidden.
    historic_screen(f.at(0,11.704))
    g.group(D+'08 G23 / Seminar room')
    desk(f,0,9.786,2.056,.776)
    taskchair(f,-.443,10.413,0)
    for y in(1.668,4.741,7.441,10.278):
        for s in(-1,1):strip(f,s*1.349,y,4.422,.26,2.138)
        f.light('Geography | classroom',0,y,4.219,236.,4.273,2.871)
    g.group(D+'09 G26 / Raised teaching room')
    f=TUTOR
    f.b('Raised floor',0,3.589,-.382,5.647,7.186,.765,'nThreshold')
    f.b('Carpet',0,3.607,.009,5.623,7.216,.019,'tFelt')
    for x in (-1,1):
        daylight(f,x*1.442,7.129,1.428,1.388,2.297,2)
        desk(f,x*.756,3.666,1.499,1.519,m='oakLight')
        for r in(-1,1):
            taskchair(f,.726*x,3.669+1.113*r,0 if r>0 else pi,'tCivic',.934)
            taskchair(f,1.826*x,3.67+r*.463,-x*T,'tCivic',.891)
    r=f.at(2.748,3.783,-T)
    r.panel(0,0,1.671,2.684,1.657)
    r.txt('Isolines   /   Hyde Park',-.083,-.023,2.298,.144,F)
    for j in range(6):
        r.path('Isochrone',[(.749*cos(i*tau/24)*(1.-.122*j)+.064*sin(i*tau/8),-.026,1.634+.398*sin(i*tau/24)*(1.-.122*j)+.043*cos(i*tau/4))for i in range(25)],.007,'tTeal' if j%2 else 'tCivic',5)
    r.b('Marker tray',0,-.059,.843,2.521,.129,.031,J)
    for j in range(3):r.b('Marker',.43+j*.231,-.068,.886,.183,.026,.026,('tInk','tRose','tCivic')[j])
    for s in(-1,1):
        f.b('Skirt',s*2.789,3.564,.099,.041,7.08,.193,I)
    f.dado(-2.734,2.723,7.195)
    notice(f.at(-2.773,3.719,T),'UCL   /   Geography',2.755,4,'tPlum')
    f.ins('Tutorial • stack of books',-.843,3.344,.771,s=.821)
    f.light('Geography | high window',0,6.649,2.156,239.,4.157,1.441,(.094,3.781,1.276),(.793,.883,.974))
    for y in (1.781,4.963):
        for x in(-1,1):strip(f,x*1.47,y,3.672,.19,2.383)
        f.light('Geography | G26',0,y,3.472,166.,4.332,2.433)
def campus_model(q,scale=.0061):
    from pathlib import Path
    import json
    R=Path(__file__).resolve().parents[2]/'02_GIS'
    data=json.loads((R/'campus_context.json').read_text());quad=json.loads((R/'main_quad.json').read_text())
    def coord(x,y):return (.0+(x-31.)*scale,.0+(y+4.)*scale)
    w,d=3.087,2.081
    q.b('Campus table',0,0,.824,w+.071,d+.068,.153,'oakMid',.024)
    q.b('Print',0,0,.907,w,d,.024,'tDeep',.009)
    for i in(-1,1):
        q.b('Side',i*1.218,0,.452,.077,1.823,.909,'tInk')
    visited=set()
    for obj in quad['buildings']+quad['lawns']+data['polygons']:
        pts=[coord(x,y)for x,y in obj['xy']]
        if len(pts)<4 or any(abs(x)>.5*w-.008 or abs(y)>.5*d-.009 for x,y in pts):continue
        ident=obj['id']
        if ident in visited:continue
        visited.add(ident)
        h=.014;m='tSage'
        if obj.get('building') or obj.get('building:part'):
            try:h=scale*(4.03*float(obj.get('building:levels',3.71)))
            except ValueError:h=.106
            if ident==50059498:m='tRose'
            elif ident in (680050665,50059489,50059493,50059492):m='tGilt'
            elif ident in (90021958,90021966):m='tKey';h=.024
            elif ident in (4960709,4960711):m='tTeal';h=.03
            else:m='nWash'
        if pts[0]==pts[-1]:pts=pts[:-1]
        if len(pts)>2:q.poly('Scale model',pts,.919,.919+h,m)
    u,v=coord(0,15.313)
    q.col('Rotunda',u,v,1.038,.077,.067,'nWash',22)
    q.ball('Dome',u,v,1.062,(.076,.076,.055),'nSlate',20,8)
    q.col('Lantern',u,v,1.123,.011,.032,'tGilt',9)
    for i in range(10):q.col('Column',u+.019*(i-4.5),v-.116,.959,.004,.089,'nCast',6)
    q.b('Pediment',u,v-.116,1.012,.212,.063,.021,'nWash')
    q.b('Label',0,-1.078,.833,2.172,.021,.127,I,.006)
    q.txt('BLOOMSBURY    /    UNIVERSITY COLLEGE LONDON',0,-1.093,.826,.062)
def geography():
    g.group(D+'10 Department of Geography')
    f=Room(z=G)
    f.slab('Reception',-26.829,-22.17,-51.779,-51.001,0,1.037,'oakMid')
    f.slab('Front',-26.637,-22.332,-51.861,-51.775,.124,.858,'tSage')
    f.slab('Top',-26.926,-22.098,-51.89,-50.981,1.018,1.085,A)
    f.txt('Department of Geography',-24.507,-51.887,.504,.228)
    for x in(-25.841,-23.196):
        f.ins('Tutorial • desktop PC',x,-51.572,1.086,pi)
        taskchair(f,x,-50.346)
        strip(f,x,-52.016,4.426,.417,2.824)
    f.b('Sign',-24.111,-49.567,2.489,4.817,.189,1.523,'tDeep')
    f.txt('UCL',-24.11,-49.666,2.731,.349)
    f.txt('GEOGRAPHY',-24.121,-49.661,2.191,.241)
    f.light('Geography | welcome',-24.326,-52.272,4.12,382.,5.772,3.178)
    for x in(-34.724,-24.915):
        q=f.at(x,-57.569,pi)
        for u in(-2.272,1.462):daylight(q,u,7.008,1.956,1.411,2.423,2)
        for u in(-3.14,0,3.113):
            strip(q,u,3.78,4.431,.427,3.799)
            q.light('Geography | teaching',u,3.768,4.107,219.,2.782,5.477)
        notice(q.at(0,6.948),'Geography    /    Fieldwork',1.617,31,'tTeal')
        for j in range(2):
            for k in(-1,1):
                desk(q,k*2.141,2.478+j*2.825,2.43,1.038,m='nWash')
                for i in(-1,1):
                    taskchair(q,k*2.147+.584*i,1.646+j*2.798,pi,'tSage')
                    q.b('Map',k*2.121+.459*i,2.428+j*2.825,.766,.647,.456,.009,'nWash',r=.03*i)
                q.ins('Tutorial • stack of books',k*2.187,2.666+j*2.825,.771,s=.788)
    f=COMMON
    g.group(D+'11 Geography common room')
    for x in(-3.419,-.091,3.254):
        daylight(f,x,6.978,2.489,1.419,2.942)
        strip(f,x,3.729,4.078,.427,3.482)
        f.light('Geography | common room',x,3.837,3.832,261.,3.121,5.194)
    for j in range(2):
        for k in(-1,1):
            u=f.at(k*(2.494 if j or k<0 else 2.023),(2.134 if j or k<0 else 2.613)+j*3.146,.529*k*j)
            u.col('Table',0,0,.746,.774,.064,'oakLight',24)
            u.col('Base',0,0,.353,.09,.73,J)
            u.col('Foot',0,0,.031,.401,.067,'tWire')
            u.ins('Tutorial • stack of books',.282,.263,.784,r=-.061)
            for t in range(4):taskchair(u,.982*cos(t*T),.986*sin(t*T),-T+t*T,'tSage'if t<2 else'tAqua',.893)
    f.dado(-5.1,5.34,7.115)
    for x in(-3.418,-.085,3.238):radiator(f.at(x,7.086),0,1.562)
    for s in(-1,1):f.b('Skirting',5.38*s,3.698,.062,.042,6.938,.121,I)
    q=f.at(5.39,3.999,-T)
    notice(q,'Student Society',2.699,18,'tDeep')
    bookcase(q,0,-.283,4,2)
    q=f.at(-5.301,3.567,T)
    notice(q,'Fieldwork',3.476,18,'tSage')
    bookcase(q,0,-.257,3,2)
def office():
    f=CART
    g.group(D+'12 Drawing Office / Cartography')
    campus_model(f.at(0,3.412))
    for j in range(4):
        x=(j-1.5)*3.174
        daylight(f,x,7.081,2.507,1.442,2.861)
        radiator(f.at(x,6.974),0,1.543)
        strip(f,x,3.783,4.099,.45,4.087)
        f.light('Drawing Office | window bay',x,3.426,3.883,259.,3.113,4.919)
    f.light('Drawing Office | morning light',0,6.644,2.364,266.,9.693,1.431,(0,2.731,.927),(.759,.861,.951))
    for x in (-4.891,4.826):
        for y in (2.763,5.216):
            desk(f,x,y,2.839,1.188,m='oakMid')
            f.ins('Tutorial • desktop PC',x+.448,y+.284,.776)
            taskchair(f,x+.302,y-.784,pi-.189,'tInk')
            f.b('Map sheet',x-.731,y-.217,.774,.817,.406,.013,'nWash',r=.046)
            for i in range(3):
                dx=x-.653+.314*i
                f.rod('Map roll',(dx,y+.041,.82),(dx,y+.486,.829),.053,'nBone',12)
                f.rod('Core',(dx,y+.036,.82),(dx,y+.024,.82),.033,'tKey',12)
    for k in(-1,1):
        q=f.at(2.096*k,6.126)
        q.b('Flat files',0,0,.568,2.86,.891,1.119,'tCivic')
        for j in range(8):
            q.b('Drawer',0,-.462,.134+j*.125,2.749,.046,.107,'nLino',.007)
            for s in(-1,1):q.b('Pull',s*.681,-.499,.133+j*.125,.218,.051,.032,J)
        q.b('Worktop',0,0,1.158,2.975,.967,.077,'oakLight')
        q.ins('Tutorial • stack of books',-.829,-.028,1.195)
        for j in range(8):q.b('Plan',.084,.039,1.204+.006*j,1.417,.66,.004,'nWash',r=.009*j)
    q=f.at(-6.738,3.623,T)
    notice(q,'Maps of London',3.61,34,'tTeal')
    q=f.at(6.809,4.045,-T)
    q.b('Side panel',0,-.179,2.131,3.832,.251,1.468,'tDeep')
    q.txt('UCL    /    Geography',0,-.315,2.414,.263)
    q.txt('Drawing Office',0,-.314,1.887,.247)
def astrophysics():
    g.group(D+'13 Astrophysics / reception')
    f=ASTRO
    for j in range(4):
        x=(j-1.5)*3.113
        daylight(f,x,7.052,1.437,1.29,1.217,2)
        radiator(f.at(x,6.964),0,1.544)
        f.light('Astrophysics | daylight',x,6.657,1.572,117.,2.18,1.193,(x,2.186,.812),(.702,.825,1.))
    f.b('Carpet',0,3.466,.007,12.552,6.814,.013,'tFelt')
    f.dado(-6.121,6.232,7.061)
    f.dado(-5.738,3.94,.113)
    r=f.at(-.588,.103,pi)
    r.b('Poster backing',0,-.057,1.678,3.89,.083,1.593,'tInk',.012)
    for j,t in enumerate(('Stellar evolution','Solar parallax','Spectroscopy')):
        a=r.at((j-1)*1.266,-.113)
        a.b('Poster',0,0,1.636,1.227,.009,1.451,('tCivic','tPlum','tTeal')[j])
        a.txt(t,0,-.013,2.164,.127)
        for k in range(6):
            a.b('Legend',0,-.016,1.087+.042*k,1.018,.006,.012,A)
            x=(k-2.5)*.143
            if j==0:a.ball('Star',x,-.029,1.683+.062*k,(.071,.012,.071),'tGilt',9,4)
            elif j==1:a.path('Parallax',[(x,-.021,1.466),(-x*.5,-.023,1.981)],.008,'nWash',5)
            else:a.b('Emission',x,-.021,1.722,.044,.011,.538,('tGilt','tRose','tLime')[k%3])
        a.b('Frame',0,-.028,2.375,1.243,.054,.043,J)
    for x in (-3.877,.196,4.239):
        for y in (1.766,4.949):strip(f,x,y,3.047,.554,1.588)
        f.light('Astrophysics | study',x,3.282,2.867,216.,3.606,5.676)
    q=f.at(3.429,3.193,.087)
    q.b('Reception',0,0,.534,4.238,.834,1.041,'oakMid')
    q.b('Surface',0,0,1.062,4.354,.977,.062,'nWash',.007)
    q.b('Front',0,-.459,.571,3.787,.113,.627,'tDeep')
    q.txt('Astrophysics',0,-.523,.674,.239)
    q.txt('PHYSICS AND ASTRONOMY',0,-.524,.406,.117)
    for x in(-.966,.813):
        q.ins('Tutorial • desktop PC',x,-.039,1.098,r=pi)
        taskchair(q,x,.894,0,'tInk')
    q=f.at(6.146,4.556,-T)
    notice(q,'Colloquia',3.522,45,'tCivic')
    u=f.at(.156,5.973)
    g.group(D+'14 Astrophysics / explanatory model')
    u.panel(0,0,1.473,3.869,2.471,'tDeep','eChrome')
    rng=Random(132)
    for j in range(104):
        x=rng.uniform(-1.866,1.869)
        y=rng.uniform(.274,2.697)
        if abs(x)<1.175 and y>2.032:continue
        u.ball('Stars',x,-.024,y,rng.uniform(.004,.017),'ePearl'if j%6 else 'tGilt',6,3)
    u.txt('Exoplanets',0,-.026,2.294,.211)
    u.txt('Measuring a transit',0,-.028,2.066,.092)
    u.path('Schematic light curve',[(-1.676,-.054,1.798),(-.884,-.054,1.789),(-.631,-.054,1.784),(-.448,-.054,1.587),(-.322,-.054,1.559),(.322,-.054,1.559),(.448,-.054,1.587),(.631,-.054,1.784),(1.719,-.054,1.797)],.009,'tAqua')
    u.b('Sill',0,-.304,.766,3.986,.678,.104,'oakMid')
    u.ball('Star',-.771,-.324,1.141,.272,'tSun',24,14)
    u.ball('Planet',-.766,-.604,1.141,.054,'tInk',16,8)
    u.ball('Planet',.727,-.311,1.117,.086,'tAqua',17,9)
    for x,y in ((-.771,-.324),(-.766,-.604),(.727,-.311)):u.col('Pin',x,y,.961,.008,.338,'tGilt')
    u.b('Label',0,-.654,.732,2.07,.047,.164,I)
    u.txt('Illustrative only   /   Not to scale',0,-.684,.731,.071)
    # A small original astronomical refractor on a display plinth. Schematic exhibit.
    q=f.at(-2.118,3.989)
    q.col('Base',0,0,.103,1.034,.204,'nRock',24)
    q.col('Edge',0,0,.222,1.021,.042,'tGilt',24)
    q.col('Top',0,0,.252,.994,.035,'nSlate',24)
    for j in range(3):
        p=q.at(a=tau*j/3)
        p.rod('Leg',(.651,0,.251),(.135,0,1.357),.048,'oakMid')
        p.rod('Lower',(.636,0,.294),(.363,0,.899),.022,'tGilt')
        p.rod('Brace',(.451,0,.638),(0,0,.688),.017,J)
        p.col('Foot',.651,0,.267,.076,.044,I)
    q.col('Mount',0,0,1.381,.176,.082,'tGilt',22)
    q.col('Pillar',0,0,1.533,.074,.223,'tWire',16)
    q.rod('Axis',(0,-.167,1.652),(0,.19,1.652),.103,'tGilt',18)
    def axis(t):return (.882*t,.048,1.689+.471*t)
    q.rod('Tube',axis(-.771),axis(1.048),.124,'nCast',24,.154)
    q.rod('Hood',axis(.793),axis(1.133),.178,I,24)
    q.rod('Objective',axis(1.134),axis(1.149),.151,'glass',26)
    q.rod('Rear',axis(-.881),axis(-.759),.133,I,21)
    q.rod('Extension',axis(-1.07),axis(-.856),.051,'tGilt',15)
    for t in(-.724,-.226,.226,.773):q.rod('Collar',axis(t-.029),axis(t+.029),.157,'tGilt',21)
    f.b('Sign',-.481,2.991,.884,.667,.109,.474,'tDeep')
    f.txt('Refracting',-.481,2.926,.961,.088)
    f.txt('telescope',-.481,2.926,.821,.091)
    f.col('Standard',-.481,2.994,.321,.037,.684,'nIron')
    f.col('Foot',-.481,2.994,.046,.142,.062,'nIron')
