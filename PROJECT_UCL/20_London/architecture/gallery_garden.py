"""Bernard Katz Building, room 3.4. Piano recital arrangement in the Garden
Room reached through two double doors via the Wilkins South Corner.
The Japanese Garden-facing side includes a second, direct approach."""
from gallery_common import *
from gallery_ground import entrance
ZONE='62 Wilkins / 10 Garden Room / '
C=51.927
U=G+.021
def vestibule():
    g.group(ZONE+'South Corner and Eisai lobby')
    # The ground floor of Bernard Katz and the Wilkins ground level meet
    # across a former joint. The exterior arch was retained at the landing.
    O.slab('Corner',47.368,56.818,6.959,27.944,G-.155,G,'wStone')
    O.slab('South Corner ceiling',47.368,56.838,15.123,27.921,5.022,5.135,'glLatex')
    O.slab('South Corner ceiling',51.51,56.838,6.964,15.133,5.022,5.135,'glLatex')
    O.slab('Cross corridor',47.388,56.835,27.625,31.927,G-.153,G,'glTerrazzo')
    O.slab('Threshold',47.166,47.969,29.328,31.101,G-.104,G,'glSlate')
    O.slab('Soffit',47.383,56.826,27.543,31.753,3.985,4.083,'glCove')
    O.slab('End lobby',56.618,56.855,7.039,31.742,G,5.056,'glCove')
    for x in(47.637,56.789):
        O.slab('Lining',x-.106,x+.098,22.646,27.859,G,5.076,'glCove')
    for y in(23.449,):
        p=Room(C,y,z=G)
        p.wall(-4.397,4.837,0,0,4.323,'glCove',[(0,1.58,2.677)],.22)
        entrance(p,1.578,2.611,'Garden Room','glReaders',True)
        for s in(-1,1):
            old.glazing(angle(p.at(2.41*s,-.141)),1.81,G+.634,G+2.511,.902,'glReaders',True)
            radiator(p.at(2.416*s,-.167),0,1.736,.499)
        board(p,1.586,-.194,1.719,.786,.229,'3.4',.11,'glBlue')
    w=Room(55.574,25.561,-T,G)
    w.b('Lift',-.091,.312,1.889,3.648,1.018,3.779,'glLatex')
    w.b('Lift face',0,-.214,1.314,2.168,.176,2.614,'glGrey')
    for i in(-1,1):w.b('Car',i*.448,-.342,1.226,.876,.123,2.393,J)
    w.b('Landing',0,-.331,2.552,.39,.076,.163,'glInk')
    w.txt('G',0,-.378,2.551,.11,'glStrip')
    w.txt('South Junction',0,-.218,2.958,.179,'glBlue')
    w=Room(56.451,18.224,-T,G)
    notice(w,'South Junction',2.875,3,'glBlue')
    hall_door(w.at(-2.683),1.121,'South Junction','G',colour='glWarmTimber',open=False,single=True)
    hall_door(w.at(2.689),1.216,'Office','G',colour='glWarmTimber',open=False,single=True)
    O.slab('Pier',48.189,48.653,12.359,12.871,G,5.054,'glCove')
    O.slab('Cap',48.11,48.716,12.28,12.943,4.704,5.029,'glLatex')
    for j,y in enumerate((9.46,14.726,19.746,25.386,29.438)):
        z=4.934 if j<4 else 3.952
        for x in(49.827,53.837):
            strip(O,x,y,z,.11,2.096,'glStrip')
        O.light('Garden | South Corner',51.812,y,z-.217,118.,6.136,3.548)
    for s in(-1,1):
        q=Room(51.794,27.843,0,G)
        q.b('Soffit',0,0,3.622,8.748,.851,1.124,'glLatex')
        q.b('Side pier',s*3.62,.081,1.637,1.277,.571,3.249,'glCove')
        q.b('Dado',s*3.62,.0,.141,1.303,.631,.293,'glStone')
    p=Room(47.564,30.237,T,G)
    entrance(p,1.857,2.603,'South Cloister','glPacifica')
    p.b('Head',0,0,2.908,2.054,.123,.611,'brick')
    for i in(-1,1):
        p.b('Pier',i*1.158,0,1.613,.394,.354,3.313,'brick')
    p.b('Lobby return',-1.854,0,1.638,1.174,.266,3.391,'brick')
    p.b('Rule',0,-.167,2.642,1.948,.13,.088,J)
def room():
    vestibule()
    g.group(ZONE+'Katz 3.4 • piano recital')
    O.slab('Concrete subfloor',47.438,56.801,31.596,44.518,G-.155,G,'step')
    O.slab('Carpet tiles',47.508,56.797,31.624,44.497,G,U,'glKatz')
    O.slab('Reveals',47.366,47.836,31.259,44.509,G-.119,G+.035,'glSlate')
    O.slab('Ceiling',47.487,56.801,31.595,44.492,3.91,4.088,'glLatex')
    O.slab('Rear lining',47.399,56.78,44.119,44.426,U,3.93,'glCove')
    O.slab('Rear skirting',47.467,56.68,44.053,44.153,U,U+.169,'glWax')
    O.slab('Side lining',56.237,56.621,31.62,44.383,U,3.927,'glLatex')
    p=Room(C,31.731,z=G)
    p.wall(-4.466,4.682,0,0,3.311,'glCove',[(0,1.694,2.392)],.177)
    entrance(p,1.692,2.344,'Garden Room   ·   3.4','glMaple',True,True)
    notice(p.at(2.339,-.213),'Concert diary',1.544,2,'glLake')
    board(p,-1.582,-.114,1.541,.836,.272,'3.4',.144)
    O.b('Wall',47.541,31.997,2.348,.306,1.388,3.433,'brick')
    # Real openings to the garden replace all first-tier OSM proxy windows here.
    for i in range(4):
        u=33.51+i*2.981
        f=Room(47.538,u,T,U)
        screen(f,0,0,1.363,2.357,2.514,2,2,'glGalvanized','clearPane',.039)
        f.b('Panel',0,0,2.938,2.964,.312,.684,'brick')
        f.b('Base',0,0,.064,2.978,.312,.15,'glSlate')
        for s in(-1,1):
            q=f.at(1.329*s)
            q.b('Return',0,.012,1.471,.315,.322,2.881,'brick')
            q.b('Painted return',0,-.174,1.618,.389,.147,3.225,'glCove')
            for k in range(8):
                w=(1.142-.049*k)*s
                m=('glPort','glInk','glPacifica','glBole','glWalnut')[k%5]
                f.col('Curtain',w,-.329+.036*cos(k*2.714),1.454,.051,2.828,m,8)
        f.b('Pelmet',0,-.18,2.978,3.028,.239,.569,'glLatex')
        f.light('Garden | tall window',0,-.516,1.837,72.,1.729,2.196,(0,-5.487,.984),(.793,.906,1.))
    for i in range(19):
        q=Room(56.087,38.072+(i-9)*.223,-T,U)
        q.b('Veneer',0,0,1.531,.219,.246,3.074,'glWax' if i%4 else 'glReaders')
        q.b('Beading',.099,-.129,1.514,.018,.028,3.024,'glWarmTimber')
    q=Room(55.948,38.072,-T,U)
    frame(q,0,-.089,1.903,2.471,.116,1.307,.067,'glAsh',.012)
    q.b('Projection niche',0,-.111,1.903,2.317,.041,1.177,'glReaders')
    q.b('Sill',0,-.191,1.232,2.592,.297,.063,'glWax',.013)
    for x in(-1.622,0,1.622):
        q.col('Downlight',x,-.574,3.011,.065,.038,'glStrip',12)
        q.light('Garden | panelling',x,-.919,2.951,13.,.631,.419,(x,-.079,1.333),(1.,.683,.347))
    # Shallow plaster vaults. Paired shadow beads follow each sprung bay.
    for i in range(3):
        y=33.897+4.042*i
        q=Room(51.997,y,T,U)
        q.b('Cross beam',2.002,0,2.993,.457,8.621,.357,'glCove')
        for u in(-1,1):
            q.b('Pier',1.976,3.886*u,1.509,.478,.432,3.06,'glLatex')
            q.b('Skirt',1.976,3.886*u,.086,.506,.471,.165,'glWax')
        def arch(u):return 2.971+.148*cos(u*T/2.026)
        pts=[(-2.046,3.237),(2.046,3.237)]+[(2.046-.2046*k,arch(2.046-.2046*k))for k in range(21)]
        q.shape('Vault',pts,-4.19,4.193,'glCove')
        for x in(-1.642,-1.561,1.561,1.642):q.b('Vent',x,0,arch(x)-.022,.052,7.52,.048,'glStone')
        for x in(-1.316,1.316):
            for j in range(-2,3):
                q.col('Downlight',x,j*1.516,arch(x)-.033,.093,.057,'glStrip',14)
        q.light('Garden | uplight',0,0,2.893,83.,2.977,5.68)
    for j in range(9):
        y=32.432+j*1.306
        O.b('Carpet seam',51.926,y,U+.002,8.497,.006,.002,'glGrey')
    O.b('Front skirting',56.119,38.111,U+.081,.162,12.134,.157,'glWax')
    # Recital layout. The old 88-key piano is retained as editable geometry.
    old.piano(51.654,41.272,U)
    f=Room(51.654,41.272,z=U)
    f.txt('STEINWAY  &  SONS',0,.012,.874,.026,'glGilt')
    f.b('Nameboard',0,.073,.872,1.227,.113,.098,'wPiano')
    for s in(-1,1):
        q=f.at(s*.129)
        for k in range(3):
            z=.996+.088*k
            for j in range(5):
                zz=z+.009*j
                q.b('Printed staff',0,.019+(zz-.995)*.253,zz,.209,.0011,.0017,'glInk')
            for j in range(10):
                x=-.089+.019*j
                h=z+.014+.011*sin(k*3.754+j*2.41)
                y=.014+(h-.995)*.253
                q.b('Note',x,y,h,.0082,.0015,.004,'glInk')
                q.b('Stem',x+.003,y+.001,h+.011,.0015,.002,.023,'glInk')
    for j in range(13):
        f.col('Tuning pin',-.577+.092*j,.467,.978,.011,.033,'glGalvanized',7)
    # Recital programmes on alternating seats, two stands and acoustic leaves.
    for j in range(8):
        x=49.199+5.568*(j%2)
        y=34.058+(j//2)*1.026
        q=Room(x,y,.135*sin(j*3.81),U+.504)
        q.b('Programme',0,0,.003,.157,.229,.007,'glPaper')
        q.b('Colour band',0,.072,.008,.137,.047,.004,'glUCL')
        for i in range(4):q.b('Ruling',0,.021-i*.018,.008,.096+.019*sin(i),.004,.003,'glInk')
    for j in(-1,1):
        q=Room(51.871+2.357*j,43.713,z=U)
        for i in range(7):
            q.b('Reed',(i-3)*.174,0,1.453,.127,.109,2.418,'glReaders',.003)
        q.b('Header',0,.026,2.646,1.297,.188,.183,'glWax')
        q.b('Plinth',0,.026,.259,1.297,.188,.114,'glWax')
    for j in range(6):
        for i in range(6):O.ins('W · chair 2',51.977+(i-2.5)*.865+(-.618 if i<=2 else .618),34.026+1.023*j,U)
    f=Room(54.941,43.296,-.194,U)
    for s in(-1,1):
        f.b('Stand',s*.357,0,.851,.043,.073,1.618,'glPaper')
        f.b('Trolley',s*.357,0,.122,.067,.728,.073,'glPaper')
        for k in(-1,1):f.rod('Caster',(s*.357-.033,k*.315,.054),(s*.357+.033,k*.315,.054),.053,'glGrey')
    f.b('Television',0,-.034,1.533,1.914,.104,1.114,'glInk',.014)
    f.b('Screen',0,-.093,1.528,1.851,.022,1.057,'glBlue')
    f.txt('Chamber Music',0,-.111,1.578,.154)
    f.txt('UCL     /     Garden Room',0,-.109,1.321,.074,'glParchment')
    old.lectern(49.079,42.227,U)
    for j in range(2):
        p=Room(48.625,34.288+j*.771,-T,U)
        p.ins('W · chair 2',0,0)
def adapt():
    cap.CAMERAS[46].update(eye=(52.146,33.713,U+1.634),target=(51.748,41.77,U+1.235),lens=22.077)
    pts=[(31.34,29.183,.706),(31.34,25.264,G),(31.34,22.007,G),(31.561,20.47,G),(32.79,19.374,G),(43.28,19.369,G),(45.159,18.167,G),(46.289,17.33,G),(47.883,17.331,G),(49.841,18.111,G),(51.672,20.827,G),(C,22.633,G),(C,23.474,G),(C,26.134,G),(C,29.251,G),(C,31.728,G),(C,32.807,U),(C,36.618,U),(C,39.652,U),(52.653,40.362,U),(53.027,41.211,U)]
    cap.ROUTES['Garden Room · from Japanese Garden']=[[x,y,z+1.62]for x,y,z in pts]
def views():
    O.cam(711,'Garden Room · raised Steinway lid',(53.522,40.155,U+1.457),(51.31,41.877,U+.995),32.364)
    O.cam(712,'Garden Room · looking back towards Wilkins',(53.725,43.411,U+1.673),(51.173,36.165,U+1.213),21.549)
    O.cam(818,'Garden Room · glazed lobby',(51.944,25.174,G+1.614),(51.681,31.91,G+1.47),24.128)
    O.cam(819,'Garden Room · facing the Japanese Garden',(55.412,39.716,U+1.719),(48.61,37.212,U+1.311),22.673)
    O.cam(820,'Bernard Katz · Garden Room windows',(41.136,29.858,2.361),(48.127,36.548,2.482),22.317)
    path('Garden Room • north-west windows and lobby',[(45.925,30.185,.694),(47.591,30.234,G),(49.924,30.244,G),(51.314,30.327,G),(51.836,30.787,G),(51.924,31.537,G),(51.943,33.176,U),(51.944,36.492,U),(51.962,39.537,U),(52.312,40.209,U),(53.421,41.318,U)])
