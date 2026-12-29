"""Public entrance, visitor lounge and a ground-floor teaching room."""
from torrington_parts import *
def entry():
    group(Z+'04 / Five steps and polished steel')
    # Entry from the pavement. Datum contacts at +4 mm. Public opening 1.08 m.
    steps(-14.624,-6.526,.152,.331,5,.004,.165,'tpIvoryStone','tpGrille')
    tiled(-14.624,-6.526,1.805,3.659,H,'tpStone',.634)
    for x in (-14.61,-11.787):
        rail(x,.209,.152,1.628,H-.056,n=2)
        for v,z,k in ((.209,.152,-1),(1.628,H-.056,1)):
            rod((x,v,z+.944),(x,v+.297*k,z+.944),.028)
    # Protected platform beside the broad stair and the window seat.
    slab(-16.711,-14.674,-.021,2.116,.005,.111,'brushedMetal','Platform')
    slab(-16.781,-14.635,2.117,3.624,.017,H,'tpStone','Platform threshold')
    for x in (-16.681,-14.711):
        slab(x-.068,x+.068,-.024,2.21,.086,H+.204,'tpSilver','Platform surround')
        slab(x-.018,x+.018,.101,2.159,H+.205,H+.944,'clearPane','Glass guard')
        slab(x-.028,x+.028,-.011,2.195,H+.93,H+.993,'brushedMetal','Coping')
        for v in (0,2.154):post(F,x,-v,H+.203,.757,.027)
    slab(-16.724,-14.633,-.094,-.009,.087,1.129,'steel','Platform gate')
    slab(-14.662,-14.596,.109,2.221,.1,H+.157,'step','Lining')
    slab(-18.702,-16.743,0,3.621,.017,H,'step','Raised gallery')
    slab(-6.532,-4.21,.003,3.647,.017,H,'tpStone','Threshold return')
    # Dry soffit, stainless portal and straight black shopfront.
    slab(-18.743,-4.117,-.029,3.658,3.927,4.25,'tpIvory','Soffit')
    for x in (-17.701,-15.774,-13.917,-11.751,-9.628,-7.535):
        sinklamp(*pt(x,2.451,3.925),.089)
    for x in (-18.618,-5.814):
        slab(x-.071,x+.071,-.029,3.832,.033,4.171,'tpStone','Return')
    for x in (-13.747,-7.935,-5.976):
        item('Jamb',x,3.597,2.395,.619,.296,3.171,'tpSilver',.004)
        item('Brushed edge',x-.305,3.481,2.403,.016,.042,3.022,'aluminiumPewter')
    slab(-13.454,-8.242,3.531,3.687,3.256,3.654,'brushedMetal','Head')
    panes(F,-10.872,-3.659,3.803,5.372,.397,5,'windowGrey','tpGrille',.034)
    glazed(q(-10.645,3.581),1.08,2.44,H,True,'brushedMetal',False)
    for x,w in ((-12.348,2.179),):
        panes(F,x,-3.629,2.036,w,2.378,2,'clearPane','brushedMetal',.067)
        for i in range(8):
            for z in (1.813,2.339):item('Frit',x-w/2+.115+(w-.23)*i/7,3.571,z,.052,.009,.053,'sash')
    for x,w in ((-17.696,1.926),(-15.386,2.672),(-6.723,1.934)):
        panes(F,x,-3.645,2.369,w,3.072,2 if w>2 else 1,'clearPane','ironInk',.082)
        for z in (H+.082,H+.151):item('Kick rail',x,3.583,z,w,.103,.073,'ironInk')
    slab(-5.963,-4.141,3.517,3.694,.506,4.241,'tpIvory','Return')
    slab(-10.023,-8.111,3.547,3.786,H,3.394,'tpStone','Travertine panel')
    for i in range(4):item('Joint',-9.037,3.541,H+.522+i*.644,1.916,.014,.008,'stoneStreak')
    item('Information panel',-9.147,3.511,2.138,1.508,.073,.397,'ironInk')
    tone(F,'1–19 Torrington Place',-9.144,-3.461,2.148,.121,'inkwhite')
    item('Entrance sign',-5.944,3.463,2.538,.492,.049,.362,'tpIndigo')
    tone(F,'UCL',-5.944,-3.432,2.537,.142,'inkwhite')
    item('Poster',-14.421,3.799,2.51,.641,.065,1.729,'tpCoral')
    for k,s in enumerate(('UCL','Bloomsbury','Campus')):
        tone(F,s,-14.416,-3.75,2.929-.286*k,.083,'inkwhite')
    item('Door mat',-10.958,3.81,H+.005,4.106,1.127,.013,'tpCarbon')
    for j in range(21):item('Sealing rib',-10.957,3.279+j*.052,H+.012,4.061,.014,.005,'lead')
    for x in (-18.597,-5.827):
        for j in range(4):item('Panel joint',x,1.814,.768+.814*j,.038,3.609,.008,'stoneStreak')
    item('External plaque',-5.139,-.051,1.876,.359,.061,.422,'tpBrass')
    tone(F,'UCL',-5.142,.099,1.888,.107,'tpIvory')
    light('Porch',-10.884,1.95,3.704,47,2.71,1.13)
    view(465,'Torrington Place • the main entrance',(-6.124,-4.659,1.637),(-11.05,3.533,2.102),22)
def stool(k,m):
    with kit(k):
        f=Face(0,0)
        f.b(0,0,.461,.472,.446,.073,m,'Pad',.016)
        f.b(0,-.214,.673,.443,.062,.368,m,'Shell',.014)
        f.b(0,-.217,.869,.37,.061,.042,m,'Rounded back',.011)
        for x in (-.179,.179):
            f.rod((x,-.193,.438),(x,-.224,.728),.021,'tpCarbon')
            f.rod((x,-.193,.429),(x,.173,.429),.017,'tpCarbon')
        cyl('Gas lift',(0,0,.273),.041,.322,'tpGrille',8)
        cyl('Foot',(0,0,.132),.067,.101,'tpCarbon',8)
        for i in range(5):
            a=i*tau/5;x=.261*cos(a);y=.261*sin(a)
            beam('Leg',(0,0,.143),(x,y,.077),.023,'tpCarbon',6)
            cyl('Castor',(x,y,.042),.032,.064,'engRubber',7)
def desk():
    group(Z+'05 / Reception • London plane and fluted panels')
    # The desk front is 3m behind the doors. The lowered return is 760 mm high.
    f=q(-10.701,6.671)
    for x,w,h,t in [(-1.731,1.342,1.05,0),(-.351,1.406,.76,-.189),(1.382,2.039,1.05,0)]:
        f.b(x,t-.121,H+h*.5,w,.313,h-.015,'tpGold','Veneered apron')
        f.b(x,t-.119,H+h-.024,w+.016,.403,.048,'tpWheat','Oak worktop',.007)
        k=round(w/.113);d=w/k
        for j in range(k):
            u=x+(j+.5)*d-w/2
            f.b(u,t+.057,H+h-.317,d-.017,.039,.526,'tpIvoryStone','Fluted stone',.004)
            f.b(u-.024,t+.081,H+h-.315,d*.414,.028,.526,'tpIvoryStone','Chamfer')
    for x in (-2.373,2.366):
        f.b(x,-1.126,H+.509,.127,2.302,1.021,'tpGold','Desk end')
        f.b(x,-1.122,H+1.026,.211,2.353,.048,'tpWheat','Desk edge')
    f.b(0,-.631,H+.731,4.668,.841,.052,'tpWheat','Desk surface',.007)
    for x in (-1.65,1.43):
        monitor(q(-10.701+x,7.137,pi),0,0,H+.756,.614)
        pin('Office chair',-10.701+x,8.152,H)
    for j in range(4):
        item('Notes',-11.293,7.025,H+.761+j*.004,.181,.239,.004,'gCanvas' if j else 'gSky',0,j*.152)
    f.b(-2.06,.007,H+1.214,.201,.027,.286,'gCanvas','Visitor notice')
    tone(f,'UCL',-2.06,.026,H+1.292,.048,'tpCarbon')
    for j in range(5):f.b(-2.063,.026,H+1.237-j*.019,.118+.03*(j%3),.002,.006,'tpGrille','Printed rule')
    slab(-13.772,-4.083,8.876,9.281,H,4.262,'tpBark','Backing')
    for x,w in ((-10.635,6.212),(-5.714,3.142)):
        wainscot(q(x,8.87),w,H+.786,2.307)
        item('Base cabinet',x,8.771,H+.419,w,.246,.836,'tpGold')
        for j in range(1,7):
            item('Oak joint',x+(j/7-.5)*w,8.638,H+.427,.008,.017,.791,'tpBark')
    item('Oak door',-7.339,8.801,H+1.162,1.029,.15,2.324,'tpWheat')
    barrel(F,-7.717,-8.694,H+1.116,.087,.396)
    item('Soffit',-10.721,7.778,3.896,6.202,2.328,.187,'ironInk')
    for x in (-12.544,-10.647,-8.752):
        for j in (-1,1):rod((x+.198*j,7.114,3.523),(x,7.11,3.838),.004,'ironInk',5)
        for z,r,h,m in [(3.512,.281,.042,'tpGrille'),(3.482,.246,.021,'opalFlax')]:cyl('Disc light',pt(x,7.108,z),r,h,m,24)
        light('Reception pendants',x,7.082,3.446,37,.563,.563)
    # Upholstered lobby bench and chrome sled legs against the windows.
    for j in range(3):
        x=-7.061+.826*j
        item('Seat pad',x,4.136,H+.368,.82,.614,.153,'tpTextile',.037)
        item('Back pad',x,3.913,H+.596,.794,.201,.287,'tpIce',.032)
        for i in (-1,1):
            u=x+i*.395
            rod((u,3.886,H+.301),(u,3.886,H+.024),.013)
            rod((u,4.375,H+.301),(u,4.375,H+.024),.013)
            rod((u,3.886,H+.024),(u,4.375,H+.024),.013)
    item('Welcome board',-8.097,6.525,H+1.022,.789,.061,2.044,'tpAzure')
    for j,col in enumerate(('tpGold','tpCoral','tpGreen')):
        item('Graphic',-8.097,6.489,H+.24+j*.295,.786,.022,.295,col)
    tone(F,'UCL',-8.09,-6.482,H+1.742,.197,'inkwhite')
    tone(F,'Welcome',-8.09,-6.482,H+1.419,.121,'ironInk')
    slab(-4.441,-4.13,3.61,9.87,H,4.23,'wallIvory','Return')
    item('Skirting',-4.461,6.766,H+.053,.051,6.211,.106,'tpCarbon')
    view(466,'Torrington Place • reception',(-13.909,4.18,H+1.518),(-10.087,7.414,H+1.173),23)
def barrier():
    group(Z+'06 / Foyer and main lift lobby')
    # Static glass furniture in an open state. The left hand passage is wider.
    for j,x in enumerate((-19.187,-17.825,-16.914,-16.002,-15.091,-14.179)):
        item('Lane',x,7.685,H+.471,.255,1.147,.935,'tpCarbon',.056)
        for s in (-1,1):
            cyl('End cap',pt(x,7.684+s*.527,H+.465),.141,.925,'brushedMetal',12)
            item('Glass',x+s*.069,7.734,H+1.069,.014,.813,.481,'clearPane')
        item('Top',x,7.692,H+.941,.267,1.123,.023,'brushedMetal',.008)
    for x in (-13.968,-19.482):
        item('Column',x,7.74,2.492,.417,.569,3.331,'wallIvory')
    for x in (-18.003,-15.487):
        g=q(x,13.011)
        g.b(0,-.076,2.478,2.554,.221,3.233,'wallIvory','Lift bank')
        for s in (-1,1):g.b(.334*s,.126,H+1.091,.654,.118,2.19,'brushedMetal','Lift doors')
        relief(g,0,.142,H+1.129,1.521,2.281,'tpGrille',.087,.131)
        g.b(0,.116,H+2.384,.324,.051,.149,'tpCarbon','Indicator')
        tone(g,'G',0,.151,H+2.379,.083,'opalGlow')
        g.b(.876,.084,H+1.127,.135,.057,.443,'brushedMetal','Control')
        for z in (1.114,1.212):boss(g,.876,.134,H+z,.026,.034,'opalGlow')
    for x in (-13.881,-19.696):
        slab(x-.113,x+.124,11.17,13.213,H,4.217,'wallIvory','Lobby corner')
    slab(-19.989,-4.187,13.08,13.494,H,4.215,'wallIvory','Back wall')
    slab(-13.902,-13.694,8.847,13.17,H,4.215,'wallIvory','Rear of reception')
    # Large-format porcelain on a continuous structural slab.
    tiled(-19.557,-4.101,3.605,11.832,H)
    tiled(-19.688,-4.134,11.822,13.219,H)
    tiled(-29.204,-19.549,.388,11.836,H)
    tiled(-25.763,-23.481,11.827,17.321,H)
    slab(-19.971,-19.502,11.82,17.417,H-.303,H,'tpIvoryStone','Margin')
    slab(-21.842,-19.434,.211,7.934,H,4.261,'wallIvory','Office')
    slab(-21.784,-19.448,.006,.275,-.049,H,'step','Apron')
    slab(-19.607,-18.721,3.661,6.746,H,4.238,'wallIvory','Return')
    item('Wall monitor',-18.684,5.519,H+1.936,.059,1.293,.727,'tpCarbon')
    item('Display',-18.643,5.519,H+1.936,.027,1.226,.663,'screenBlue')
    tone(q(-18.624,5.52,pi/2),'Torrington Place',0,.008,H+1.956,.104,'inkwhite')
    for x in (-24.311,-20.657,-17.347,-14.236,-11.431,-8.776,-6.393):
        for v in (5.217,10.317):
            if v>8 and x>-13.921 or v<8 and x<-20:continue
            item('Panel light',x,v,3.732,1.283,.275,.049,'tpGrille')
            item('Diffuser',x,v,3.694,1.193,.227,.023,'opalGlow')
            light('Foyer',x,v,3.606,51,1.192,1.349,(.989,.954,.898))
    slab(-21.938,-4.168,3.62,11.77,4.122,4.277,'tpCarbon','Exposed soffit')
    for y in (4.081,5.879,6.374,9.539,11.336):
        rod((-21.257,y,4.),(-4.224,y,4.),.049,'tpGrille',8)
    for x in (-17.312,-15.396,-8.229,-6.937):
        item('Duct',x,7.732,4.035,.583,7.87,.198,'tpGrille')
        for j in range(6):
            item('Duct joint',x,4.474+j*1.269,4.005,.608,.042,.214,'tpCarbon')
        cyl('Vent',pt(x,5.894,3.837),.22,.077,'tpGrille',20)
        for i in range(3):cyl('Vent ring',pt(x,5.894,3.784-i*.021),.196-i*.042,.021,'steel',20)
    for x in (-14.192,-20.493,-26.748):
        g=q(x,11.587);g.b(0,0,3.419,1.656,.049,.371,'tpCarbon','Wayfinding')
        tone(g,('Lifts   ↑' if x>-15 else 'B17    ↓' if x>-23 else 'G09    G10'),0,.041,3.417,.141,'inkwhite')
        for s in (-1,1):g.rod((s*.674,0,3.571),(s*.674,0,4.191),.007,'tpGrille')
    view(467,'Torrington Place • visitor lounge',(-18.209,6.489,H+1.562),(-9.811,4.713,H+1.301),23)
def training():
    group(Z+'07 / Ground floor • G09 seminar')
    slab(-29.343,-21.737,.207,8.045,3.842,4.276,'plasterWhite','Acoustic ceiling')
    slab(-29.342,-28.975,.007,11.842,H,4.281,'wallIvory','Room wall')
    slab(-22.097,-21.741,.009,7.991,H,4.247,'wallIvory','Room wall')
    slab(-29.137,-22.043,.073,.454,-.012,1.409,'wallIvory','Sill')
    slab(-29.221,-23.932,7.866,8.018,H,4.253,'wallIvory','Room wall')
    slab(-22.655,-21.824,7.866,8.018,H,4.253,'wallIvory','Room wall')
    slab(-24.002,-22.617,7.866,8.018,3.053,4.249,'wallIvory','Door head')
    slab(-29.104,-23.593,11.711,12.014,H,4.211,'wallIvory','End wall')
    g=q(-23.302,7.943,pi)
    glazed(g,1.11,2.201,H,True,'tpGold',False)
    g.b(1.23,.093,H+1.553,.477,.066,.34,'tpGrille','Sign')
    tone(g,'G09',1.23,.136,H+1.556,.147,'inkwhite')
    slab(-28.978,-22.097,.403,7.872,H,H+.012,'tpGranite','Carpet')
    for j in range(2):
        for i in range(3):
            x=-26.918+i*1.409;y=3.212+1.954*j
            item('Training table',x,y,H+.752,1.386,.754,.056,'tpWheat',.013)
            for s in (-1,1):
                rod((x+s*.563,y,H+.045),(x+s*.563,y,H+.732),.034,'tpPearl')
                rod((x+s*.563,y-.306,H+.056),(x+s*.563,y+.306,H+.056),.025,'tpGrille')
                pin('Seminar chair',x+s*.362,y-.628,H+.011,pi)
                item('Notepad',x+s*.386,y,H+.783,.228,.298,.006,'gCanvas',0,s*.073)
    g=q(-25.61,7.813)
    g.b(0,0,H+1.638,3.273,.118,1.584,'tpCarbon','Screen')
    g.b(0,.077,H+1.628,3.199,.049,1.501,'screenBlue','Projector')
    tone(g,'UCL',-.917,.112,H+1.991,.212,'tpIndigo')
    tone(g,'Urban data',-.867,.112,H+1.643,.139,'tpIndigo')
    for j in range(10):
        h=.267+sin(j*.674)**2*.699
        g.b(.086+.128*j,.112,H+1.126+.5*h,.081,.017,h,('tpAzure','tpGold','tpCoral')[j%3],'Diagram')
    for j in range(3):
        for k in range(2):
            x=-27.664+j*2.179;y=2.641+3.014*k
            item('Light',x,y,3.821,1.075,.334,.032,'opalGlow')
            light('Seminar room',x,y,3.792,37,1.219,1.314)
    view(468,'Torrington Place • G09 seminar room',(-28.226,1.151,H+1.551),(-25.195,6.124,H+1.351),21)
def routes(base=False):
    # First passage shares the approach to the basement.
    e=H+1.63
    p=[(-7.609,-1.019,1.634),(-8.892,-.812,1.634),(-9.866,-.449,1.634),(-10.507,.06,1.634),(-10.614,1.786,e),(-10.636,2.612,e),(-10.645,3.599,e),(-10.754,4.881,e),(-11.683,5.484,e),(-13.667,5.746,e),(-15.816,5.681,e),(-17.988,5.84,e),(-18.222,6.433,e),(-18.31,6.744,e),(-18.435,7.122,e),(-18.507,7.62,e),(-18.502,8.722,e),(-18.846,9.569,e),(-19.989,9.831,e)]
    r=[(-21.529,9.917,e),(-22.722,9.672,e),(-23.302,9.115,e),(-23.302,8.329,e),(-23.303,7.911,e),(-23.207,6.525,e),(-23.129,4.32,e),(-23.017,1.921,e),(-23.655,1.356,e),(-25.338,1.219,e),(-27.669,1.321,e)]
    if not base:walk('Torrington Place • steps to the G09 seminar',p+r)
    return p
def build():
    stool('Office chair','tpCarbon');stool('Seminar chair','tpSky')
    entry();desk();barrier();training();routes()
