"""Christopher Ingold Building, 20 Gordon Street. Survey of London 175–177 and UCL's 2026
street and refurbishment photographs. Dimensions in metres. Ground datum, not OS height.
"""
import geo as g
from north_parts import *
from endsleigh_bentham import sect
C=Frame(-14.815,117.499,atan2(-.71,37.32))
T=pi/2;O=Frame()
D='eConcrete';P='eWashed';V='eSoffit';S='nCast';A='eStucco'
I='eIron';G=.741;Z=1.417
def moulds():
    for j in range(3):
        with g.prototype('Ingold • lab bay '+str(j)):
            # Inset sash fronts, projecting concrete below and the two protective cone covers.
            f=O
            f.b('Shuttered concrete',0,.182,-1.073,3.109,.436,2.151,D)
            f.b('Band',0,.142,2.033,3.111,.426,.136,P)
            f.b('Foreshadow',0,-.085,-1.641,2.546,.132,.692,I)
            f.b('Bracket',0,-.251,-.874,2.526,.458,1.257,D,.008)
            for s in (-1,1):
                f.b('Tension cover',s*1.304,-.211,-1.116,.38,.676,1.918,D,.009)
                f.b('Drip stain',s*1.296,-.308,-2.068,.32,.441,.057,'nRock')
                f.b('Pier',s*1.466,.059,.966,.187,.519,2.051,D,.008)
                f.b('Cheek',s*1.329,-.084,.84,.127,.376,2.148,P,.005)
            f.b('Glazing head',0,-.091,1.825,2.677,.28,.184,P,.007)
            f.b('Glazing rail',0,-.228,.058,2.749,.282,.146,'eChrome',.004)
            screen(f,0,-.168,.931,2.653,1.733,1,1,'eChrome','clearPane')
            f.b('Dark inner glass',0,.108,.937,2.541,.09,1.668,'darkglass' if j!=2 else 'glass')
            if j!=1:
                f.b('Screen track',0,-.071,1.685,2.583,.042,.083,'nCast')
                f.b('Screen',0,-.034,1.378 if not j else 1.096,2.584,.032,.669 if not j else 1.202,'nLino')
            for s in(-1,1):
                f.rod('Tie hole',(s*1.268,-.562,-1.855),(s*1.268,-.531,-1.855),.027,'nAttic',7)
                f.rod('Tie hole',(s*.927,-.493,-.431),(s*.927,-.452,-.431),.024,'nAttic',7)
            f.b('Matrix line',0,-.486,-.971,2.249,.011,.017,'nRock')
    with g.prototype('Ingold • roof pier'):
        O.b('Exhaust riser',0,.108,0,.954,1.294,6.139,D,.014)
        O.b('Joint',0,-.556,2.49,.958,.037,.021,'nRock')
        O.b('Flashing',0,.106,3.094,1.013,1.366,.079,'nSlate')
        O.b('Grille',0,.133,3.154,.754,.933,.032,'nIron')
        for i in range(7):O.b('Guard',0,.024+.124*(i-2),3.193,.738,.023,.038,'lead')
    with g.prototype('Ingold • research window'):
        screen(O,0,.077,.516,1.417,2.216,2,2,'eChrome','glass')
        O.b('Blue spandrel',0,.087,-1.012,1.41,.176,.831,'ePlastic')
        O.b('Divider',0,-.027,-.609,1.477,.11,.063,'nCast')
        O.b('Band',0,-.022,-1.477,1.604,.114,.136,P)
        for s in(-1,1):O.b('Pier',.761*s,-.037,.01,.111,.31,3.424,D,.005)
        O.b('Hopper',0,.013,1.031,1.367,.051,.081,'nCast')
    with g.prototype('Ingold • services module'):
        O.b('Base',0,0,.11,2.777,1.322,.231,'nSlate')
        O.b('Cabinet',0,0,.797,2.536,1.204,1.284,'nMantel')
        O.b('Heat rejection',0,-.612,.789,2.321,.079,1.074,'nGlaze')
        for j in range(10):O.b('Louvre',0,-.659,.343+.098*j,2.302,.093,.033,'brushedMetal')
        for s in(-1,1):
            O.col('Fan',s*.638,0,1.456,.514,.063,I,14)
            O.col('Hub',s*.639,0,1.497,.082,.052,'brushedMetal',10)
            O.b('Corner',s*1.213,0,.817,.074,1.249,1.293,'nCast')
            for j in range(5):
                x,y=.22*sin(j*tau/5),.22*cos(j*tau/5)
                O.rod('Blade',(s*.638,0,1.51),(s*.638+2*x,2*y,1.528),.047,'nAttic',6,.113)
    with g.prototype('Ingold • extract'):
        O.col('Vent',0,0,1.034,.156,2.062,'brushedMetal',10)
        O.col('Collar',0,0,.209,.266,.412,'lead',10,.178)
        O.col('Collar',0,0,1.43,.179,.064,'nSlate',10)
        O.col('Head',0,0,2.068,.212,.132,'nCast',10,.177)
        O.col('Grille',0,0,2.142,.16,.013,'nIron',10)
def main_block():
    g.group('49 Christopher Ingold / 01 Gordon Street • twelve structural bays')
    q=C.at(2.919,-6.043)
    width=37.352;step=width/12
    q.slab('Sill zone',0,width,.104,.471,-.151,.387,P)
    for k in range(12):
        x=(k+.5)*step
        q.b('Lower pier',x-step*.5,.123,1.874,.269,.522,3.749,D)
        q.b('Spandrel',x,.166,3.606,step,.571,1.179,D)
        screen(q,x,.122,1.697,2.859,2.754,5,1,'eChrome','clearPane'if 2<=k<=6 else 'darkglass',.077)
        for j in range(4):q.b('Extruded mullion',x+(j-1.5)*.561,-.088,1.712,.081,.202,2.807,'nStone',.003)
        for j in range(3):q.ins('Ingold • lab bay '+str((k+j*2)%3),x,0,5.762+j*4.148)
        q.b('Vent stack backing',x,.346,16.971,step,.923,2.117,D)
        q.b('Cable niche',x,-.166,16.581,.777,.114,.379,I)
        for s in(-1,1):
            q.b('Vertical cap',x+.328*s,-.254,16.419,.168,.416,.804,D)
        # Light metal attic, interspersed with the shafts of the original building.
        q.ins('Ingold • roof pier',x-step*.5,0,18.746)
        screen(q,x,.064,18.928,2.733,1.62,3,1,'nCast','glass',.064)
        q.b('Guard',x,-.099,18.116,2.764,.181,.119,I)
        q.b('Aluminium attic',x,.031,20.429,2.491,.37,1.426,'eCement')
        for j in range(6):q.b('Standing seam',x+.372*(j-2.5),-.158,20.429,.017,.034,1.429,'nSoot')
        if k in(1,4,7,10):
            q.b('Ventilator',x,-.173,20.326,1.721,.066,.823,I)
            for j in range(7):q.b('Grille',x,-.222,19.992+.103*j,1.713,.046,.039,'eChrome')
    q.ins('Ingold • roof pier',width-.119,0,18.727)
    for x in(.061,width-.072):
        q.b('Corner',x,.232,7.889,.461,.653,15.89,D)
    for z in(4.131,8.242,12.393,16.541,20.741):
        q.slab('Slab',.096,width-.147,.314,25.173,z,z+.319,'nStone')
    # End wall narrows along Gordon House. The open passage remains full width.
    r=C.at(40.267,-6.041,T)
    for x,X,y in ((0,5.847,0),(5.848,15.327,-3.03),(15.327,19.656,-1.717),(19.656,25.314,-.286)):
        r.slab('End wall',x,X,y,y+.467,.124,21.125,D)
        for z in(4.058,8.192,12.337,16.491):r.b('Construction joint',.5*(x+X),y-.006,z,X-x,.019,.024,I)
        n=max(1,round((X-x)/1.689))
        for j in range(n):r.b('Panel seam',x+j*(X-x)/n,y-.008,10.527,.02,.024,20.98,'nSlate')
    for y,x,X in ((-.194,40.114,43.304),(9.289,41.96,43.296),(13.61,40.56,42.031)):
        C.slab('Concrete return',x,X,y,y+.298,.076,21.101,D)
    C.slab('Main roof',2.911,40.594,-5.849,19.336,20.984,21.201,'lead')
    g.group('49 Christopher Ingold / 02 Rooftop service equipment')
    for y in (1.811,14.644):
        for j in range(7):
            x=6.762+4.881*j
            C.ins('Ingold • services module',x,y,21.218)
            for k in range(3):C.ins('Ingold • extract',x+(k-1)*.823,y+1.33,21.168,s=(1.,1.,1.+.28*(j%3)))
        for s in(-1,1):
            C.rod('Insulated riser',(5.592,y-1.321,21.586+s*.21),(37.981,y-1.321,21.586+s*.21),.173,'nMantel',8)
    C.slab('Central service way',4.15,38.971,4.136,9.912,21.103,22.856,'nStone')
    C.slab('Roof cap',4.087,39.038,4.013,9.997,22.856,23.037,'lead')
    for j in range(10):
        x=5.579+j*3.496
        C.b('Louvres',x,3.983,22.032,2.93,.117,1.246,'nAttic')
        for k in range(5):C.b('Louvres',x,3.912,21.617+k*.209,2.963,.099,.058,'eChrome')
    # Institutional frontage seen from Taviton Street and the Institute of Archaeology.
    g.group('49 Christopher Ingold / 03 Rear ranges')
    for a,b,z,n in [((40.613,19.314),(15.596,19.342),21.147,12),
                      ((15.596,19.342),(15.608,31.575),18.287,6),((15.608,31.575),(18.635,31.575),18.222,1),
                      ((18.638,31.575),(18.668,43.089),18.264,5),((18.665,43.089),(-3.347,43.088),18.191,10),
                      ((-3.346,43.089),(-3.442,19.131),18.141,11),((-3.442,19.131),(-11.023,19.153),18.279,4),
                      ((-11.023,19.153),(-11.018,20.218),18.228,0),((-11.018,20.218),(-25.48,20.239),18.101,7)]:
        f,w=edge(C,a,b)
        f.b('Rear range',0,.245,z*.5,w,.51,z,D)
        f.b('Band',0,.091,z,w,.652,.153,'lead')
        if not n:continue
        for j in range(n):
            x=w*((j+.5)/n-.5)
            if j%3==1:f.b('Vertical fin',x-w/(2*n),-.142,z*.5,.261,.348,z,P)
            for k in range(4):f.ins('Ingold • research window',x,-.179,5.266+3.514*k,s=(w/n/1.592,1.,1.))
    C.poly('Rear slab',[(-3.401,19.14),(15.577,19.172),(15.579,31.559),(18.61,31.559),(18.656,43.102),(-3.38,43.051)],17.933,18.277,'lead')
    C.slab('Service tower',2.641,6.874,15.381,36.252,18.211,24.327,D)
    C.slab('Tower roof',2.535,6.982,15.296,36.363,24.312,24.439,'lead')
    for j in range(3):C.ins('Ingold • services module',10.967,23.327+4.721*j,18.279)
def research_block():
    g.group('49 Christopher Ingold / 04 Research block • exposed north return')
    C.slab('Green wall structure',-20.083,-2.234,-5.936,-5.531,.011,18.417,D)
    C.slab('Entrance return',-2.546,-2.227,-5.831,.141,.079,18.449,D)
    C.slab('Ground beam',-21.73,-2.173,-6.075,-5.507,3.782,4.416,P)
    C.slab('Attic',-20.136,-2.285,-5.935,19.287,18.104,18.391,'lead')
    C.slab('Rear workshop',-25.518,-10.983,6.367,20.229,17.918,18.227,'lead')
    C.slab('Terminal return',-25.491,-19.821,5.874,6.431,4.541,18.194,D)
    C.slab('Step',-25.494,-25.221,5.978,20.216,4.552,18.172,D)
    C.slab('Research wing',-20.177,-19.783,-5.85,6.438,-.244,18.261,D)
    # Long return with turquoise spandrels faces toward 22 Gordon Street.
    for x,y,count in ((-20.103,6.109,8),(-25.431,20.167,9)):
        f=C.at(x,y,-T)
        for i in range(count):
            u=(i+.5)*(1.502 if count==8 else 1.557)
            for j in range(4):f.ins('Ingold • research window',u,-.201,5.942+j*3.478,s=(.957,1,1))
    for z in(4.314,7.706,11.179,14.661):C.slab('Research slab',-20.011,-2.264,-5.739,19.232,z,z+.217,'nMantel')
    for j in range(3):
        for i in range(4):
            C.ins('Ingold • services module',-17.564+i*3.464,-2.487+5.024*j,18.368)
    for k in range(6):
        x=-19.44+2.873*k
        C.ins('Ingold • extract',x,1.147,18.319,s=(1.,1.,1.32))
    C.slab('Rear plenum',-13.265,-3.265,11.714,18.568,18.154,20.843,'nMantel')
    C.slab('Coping',-13.308,-3.147,11.616,18.646,20.837,21.022,'lead')
    for j in range(5):
        x=-12.729+j*2.179
        for i in range(2):C.ins('Ingold • extract',x,13.47+i*2.721,21.021)
    g.group('49 Christopher Ingold / 05 Low auditorium')
    # Only the upper volume of the auditorium rises into the street.
    C.slab('North auditorium wall',-40.183,-39.81,-6.124,19.527,-3.56,4.607,A)
    C.slab('Rear',-40.145,-25.327,19.163,19.573,-3.371,4.688,A)
    C.slab('Front',-40.171,-23.852,-6.195,-5.741,-3.56,4.661,A)
    C.slab('Connector',-23.873,-19.876,-5.858,-5.337,-3.56,4.663,V)
    C.slab('Roof',-40.172,-20.013,-6.124,19.535,4.412,4.631,'nMantel')
    for x,y,w in ((-32.061,-6.222,16.34),(-21.932,-5.86,4.918)):
        C.b('Weathered copper coping',x,y,4.641,w,.344,.252,'patina')
        for k in range(8):C.b('Standing seam',x+(k-3.5)*w/8,y-.181,4.636,.017,.024,.237,'nSlate')
    for j in range(20):
        C.b('Sheeted roof',-39.527+.721*j,6.763,4.64,.022,25.252,.055,'nSoot')
    for i in range(8):
        C.b('Inscribed joint',-39.625+2.111*i,-6.202,2.276,.015,.026,4.417,'nStone')
    for z in(1.481,2.959):C.b('Joint',-32.01,-6.198,z,16.193,.029,.015,'nStone')
    C.slab('West landing wall',-21.051,-2.249,-6.057,-5.719,.069,4.068,A)
    for x in(-22.387,-20.916):
        C.b('Door',x,-5.914,1.614,1.427,.087,2.844,'nGlaze')
        frame(C,x,-6.031,1.618,1.434,.126,2.896,.072,'lead',.004)
def green_wall():
    g.group('49 Christopher Ingold / 06 Living wall')
    # Folded lanceolate leaves lie over uneven vegetation panels. A common wall datum
    # supports the planted texture, but edges and hanging shoots break the silhouette.
    for k in range(5):
        rng=Random(7513+k)
        with g.prototype('Ingold • foliage '+str(k)):
            for j in range(6):
                x=rng.uniform(-.51,.51);z=rng.uniform(-.47,.47)
                O.ball('Plant base',x,-.032,z,(.409,.14,.34),'leaf'+str(1+(j+k)%3),7,5)
            for j in range(193):
                x=rng.uniform(-.652,.652);z=rng.uniform(-.607,.607)
                y=-.113-.062*sin(x*5+z*5+k*1.871)-rng.random()*.093
                a=rng.uniform(-1.179,1.19)
                h=rng.uniform(.143,.329);w=h*rng.uniform(.161,.418)
                u=h*.579*sin(a);v=h*.518*cos(a)
                tip=(x+u*1.43,y-.044,z-v*1.38)
                pts=[(x,y+.066,z),(x+.71*u+w*cos(a),y-.013,z-.73*v+w*sin(a)),
                     tip,(x+.71*u-w*cos(a),y-.008,z-.73*v-w*sin(a)),(x+.61*u,y-.09,z-.72*v)]
                mat='leaf'+str(min(5,max(1,round(2.73+.78*sin(x*3.6+z*2.5+k)+rng.uniform(-1.222,1.444)))))
                g.mesh('Leaf',pts,[(0,4,1),(1,4,2),(2,4,3),(3,4,0)],mat)
            for j in range(3):
                x=rng.uniform(-.591,.591);z=rng.uniform(-.631,.018)
                O.path('Runner',[(x,-.061,z),(x+.09,-.279,z-.208),(x+.076,-.314,z-.337),(x-.01,-.326,z-.426)],.009,'leaf3',5)
    f=C.at(-11.243,-6.104)
    f.b('Insulation',0,.049,11.266,17.532,.268,14.005,'leaf1')
    rng=Random(527)
    for j in range(13):
        for k in range(11):
            f.ins('Ingold • foliage '+str(rng.randrange(5)),(j-6)*1.324,-.032+rng.uniform(-.065,.013),4.986+1.243*k,
                  s=(rng.uniform(.99,1.131)*(-1 if rng.random()<.46 else 1),1.,rng.uniform(1.,1.184)))
    for s in(-1,1):
        f.b('Perimeter trim',s*8.792,.063,11.217,.114,.594,14.117,'eCement')
    f.b('White cap',0,-.092,18.286,17.692,.744,.364,'ePearl')
    f.b('Drain channel',0,-.093,4.182,17.683,.479,.201,'nAttic')
    # Public science trail, seven elements in the order shown at UCL. Independent type and plate geometry.
    g.group('49 Christopher Ingold / 07 Ramsay • noble gases')
    q=C.at(3.665,-6.633)
    q.slab('Terminal wall',-.739,.822,.023,1.407,0,20.716,D)
    q.slab('Panel return',-.748,-.626,.125,6.672,.053,20.719,D)
    for j in range(5):
        q.b('Seal',-.556+.269*j,.01,10.373,.011,.027,20.692,I)
    for j,(symbol,name,number)in enumerate((('He','Helium',2),('Ne','Neon',10),('Ar','Argon',18),('Kr','Krypton',36),('Xe','Xenon',54),('Rn','Radon',86),('Og','Oganesson',118))):
        z=16.951-1.531*j
        q.b('Panel bracket',0,-.036,z,1.281,.15,1.329,'nIron',.008)
        q.b('Vitreous enamel',0,-.162,z,1.288,.129,1.316,'ePearl',.014)
        q.txt(str(number),-.489,-.233,z+.503,.127,I)
        q.txt(symbol,0,-.237,z+.043,.651,'nIron')
        q.txt(name,0,-.237,z-.421,.131,'nGlaze')
    # External face of the stair at the reveal between the two wings.
    f=C.at(.316,.088)
    f.b('Stair wall',0,.597,11.083,5.175,.417,14.901,'nAttic')
    screen(f,0,.123,11.057,5.077,14.687,4,10,'eChrome','glass',.064)
    f.b('Flash',0,.341,18.478,5.269,.693,.183,'lead')
    for k in range(4):
        x=-1.903+1.268*k
        f.b('External fin',x,.046,11.048,.048,.198,14.759,'brushedMetal')
def entrance():
    g.group('49 Christopher Ingold / 08 Main entrance')
    f=C.at(.312,0)
    tile(f,'Granite',-2.582,2.622,-2.771,.581,G,.629,.566,'nStone',.006,.047)
    f.slab('Steps foundation',-2.598,2.597,-2.718,.198,.038,G-.047,'nStone')
    for i in range(4):
        z=G-.168*i
        f.b('Granite steps',.632,-2.961-.381*i,z-.088,3.622,.406,.176,'nStone',.007)
        f.b('Anti-slip',.632,-3.094-.381*i,z+.003,3.617,.048,.009,'nIron')
    for s in(-1,1):
        x=2.318 if s==1 else -1.142
        f.b('Stone cheek',x,-2.266,.422,.216,2.83,.807,V)
        f.path('Painted rail',[(x,-4.551,.206),(x,-4.551,1.056),(x,-4.097,1.056),(x,-2.783,1.748),(x,-2.453,1.748),(x,-2.238,.942)],.036,'eCoral',10)
        for j in range(9):
            y=-4.116+j*.176;h=.189+j*.075
            f.b('Baluster',x,y,h+.414,.026,.03,.933,I)
    f.shape('Approach ramp',[(-13.162,.067),(-2.532,G),(-2.532,.048),(-13.162,.045)],-7.442,-6.268,'nStone')
    f.slab('Level approach',-2.762,-1.523,-7.442,-4.677,.058,G,'nStone')
    # Turn behind the steps to the landing.
    f.slab('Return',-2.596,-1.224,-4.882,-2.667,.056,G,'nStone')
    for x0,y0,y1 in ((-2.583,-6.226,-2.724),(-1.284,-7.42,-4.419)):
        f.b('Guard',x0,(y0+y1)*.5,1.692,.062,y1-y0,.068,I)
        for j in range(19):f.b('Bar',x0,y0+(y1-y0)*j/18,1.183,.022,.022,.998,I)
    for y in (-7.452,-6.254):
        f.rod('Black rail',(-13.163,y,1.067),(-2.561,y,1.735),.03,'nIron')
        f.rod('Edge',(-13.161,y,.116),(-2.565,y,.788),.031,'nIron')
        for j in range(65):f.b('Ramp bar',-13.162+j*.166,y,.583+.0105*j,.019,.027,.969,I)
    for s in (-1,1):
        f.b('Sliding door',s*1.86,-.004,G+1.224,1.239,.018,2.362,'clearPane')
        frame(f,s*1.86,-.047,G+1.217,1.219,.122,2.417,.061,'eChrome',.004)
        f.b('Inner panel',s*1.911,.112,G+1.218,1.24,.021,2.392,'clearPane')
        for j in range(6):f.b('Manifestation',s*1.85+.169*(j-2.5),-.069,2.147,.071,.024,.092,'ePearl')
    f.b('Fascia',0,.007,3.479,5.271,.329,.669,'eChrome',.008)
    f.b('Door sign',0,-.174,3.516,1.047,.058,.264,'nIron')
    f.txt('UCL   CHEMISTRY',0,-.214,3.507,.089)
    f.b('Sign',-3.832,-6.187,2.319,2.016,.102,.541,'nGlaze',.007)
    f.txt('UCL    Department of Chemistry',-3.839,-6.253,2.348,.125)
    f.txt('20   GORDON   STREET',-3.838,-6.253,2.179,.073)
    tile(C,'Slabs',-20.048,3.497,-10.452,-7.521,.071,1.077,.717,'paving3',.009,.054)
    tile(C,'Setts',-2.249,2.901,-7.522,-4.091,.071,.782,.527,'paving4',.006,.054)

def views():
    C.cam(480,'Christopher Ingold · noble gases',(-26.517,-23.118,14.493),(-2.571,-5.728,10.119),17.866)
    C.cam(481,'Christopher Ingold · structural bays',(44.721,-19.634,3.333),(24.337,-5.823,11.026),14.579)
    C.cam(482,'Department of Chemistry · entrance',(-.421,-12.875,1.852),(-.228,-.934,2.384),19.794)
    C.cam(483,'The living wall and Group 18',(1.241,-11.456,3.981),(2.941,-6.157,10.374),13.242)
    C.cam(484,'Gordon Street · research wing',(-42.813,-18.922,18.69),(-18.24,1.893,11.615),21.252)
    for i,ev in ((481,.246),(482,.615),(483,.172)):api.CAMERAS[i]['ev']=ev
def envelope():
    moulds();main_block();research_block();entrance();green_wall()
def build():
    envelope();views()
    import endsleigh_lecture
    endsleigh_lecture.build()
