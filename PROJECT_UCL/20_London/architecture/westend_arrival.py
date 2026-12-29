"""15 Gordon Street. Separate street stair, canopy, vestibule, upper hall and ticket desk."""
from westend_parts import *
def sign():
    # Individual bent-tube strokes and blue backing returns, interpreted from
    # Gordon Street signage. Coordinates are local to this handmade drawing.
    strokes={
    'B':(1.01,[[(.102,-.047),(.389,.522),(.74,1.067)],[(.018,.871),(.365,1.047),(.771,1.078),(1.044,1.021),(1.116,.928),(1.027,.826),(.437,.56),(.149,.46),(.818,.586),(.997,.545),(1.015,.453),(.912,.364),(.618,.229),(-.174,-.031)]]),
    'L':(.605,[[(.479,.908),(-.046,.103),(-.064,.018),(.017,-.016),(.517,.362)]]),
    'O':(.315,[[(.294,.306),(.241,.362),(.15,.343),(-.003,.093),(.003,.046),(.052,.022),(.148,.054),(.305,.277),(.294,.306)]]),
    'M':(.553,[[(-.038,-.064),(.195,.339),(.186,.081),(.294,.183),(.446,.34),(.395,.161),(.023,-.498)]]),
    'S':(.371,[[(.386,.482),(.132,.342),(.121,.294),(.194,.263),(.361,.211),(.315,.158),(-.228,-.088)]]),
    'b':(.386,[[(.056,-.019),(.265,.407)],[(.135,.384),(.323,.424),(.394,.381),(.371,.301),(.138,.225),(.313,.228),(.341,.139),(.223,.063),(-.097,-.039)]]),
    'U':(.329,[[(.136,.357),(.008,.079),(.066,.052),(.328,.358),(.061,-.154)]]),
    'R':(.405,[[(-.025,.019),(.126,.353)],[(.114,.337),(.328,.362),(.399,.292),(.324,.231),(.082,.145),(.161,.177),(.433,-.382),(.547,-.525)]]),
    'Y':(.582,[[(.025,.353),(.057,.168),(.001,-.027)],[(.069,.133),(.263,.401),(.513,.616),(.778,.797),(.984,.826),(1.099,.794)]]),
    'T':(.878,[[(.321,-.021),(.779,.836)],[(-.133,.526),(.027,.637),(.445,.781),(.874,.859),(1.365,.905),(1.972,.91),(2.463,.863)]]),
    'H':(.384,[[(-.061,-.011),(.231,.552)],[(.219,.045),(.435,.481)],[(-.068,.163),(.454,.342)]]),
    'E':(.417,[[(.409,.419),(.068,.296),(-.012,.123),(.026,.035),(.126,.014),(.354,.107)],[(.008,.175),(.429,.302)]]),
    'A':(.451,[[(-.077,-.03),(.257,.392),(.371,.421),(.284,-.141)],[(-.065,.124),(.457,.308)]]),
    't':(.334,[[(.066,-.005),(.279,.492)],[(-.052,.344),(.349,.52),(.712,.585)]]),}
    f=Face(11.426,93.469,pi)
    u=0;word=[]
    for ch in 'BLOOMSbURY THEAtRE':
        if ch==' ':u+=.269;continue
        w,lines=strokes[ch]
        for path in lines:word.append([(x+u,z)for x,z in path])
        u+=w
    import gordon_light
    return gordon_light.lettering(word,u)
def facade():
    import westend_front
    westend_front.build()
    import sys
    if getattr(sys.modules.get('flyloft'),'ACTIVE',False):return
    # Fly tower carried over the pageant line above the roof of the gym.
    block('Fly tower',-12.264,8.434,75.063,84.862,21.233,24.726,'lodgebrick')
    block('Fly roof',-12.441,8.511,74.927,84.945,24.721,24.913,'lead')
    for j in range(20):
        x=X+(j-9.5)*1.039
        box('Rib',(x,84.914,21.853),(.099,.138,5.667),'redbrick')
    block('Rear clerestory',-12.284,8.444,84.819,84.911,18.542,22.18,'lodgebrick')
    for x in (-12.253,8.376):box('Tower wall',(x,79.865,21.446),(.146,9.693,6.057),'lodgebrick')
def canopy():
    import gordon_light
    gordon_light.canopy(True)
    sign()
    gordon_light.views()
def doors():
    group(K+'04 Street / vestibule')
    # The Gordon Street scheme leaves a narrow strip to the entrance footprint.
    # Stagger its flagstone joints. Keep the two flights clear of the student stands.
    for x,X,y,Y in [(-22.413,5.876,91.168,94.413),(5.876,17.497,91.168,95.116)]:
        nx=round((X-x)/.891);ny=round((Y-y)/.592)
        for j in range(ny):
            for i in range(nx):
                a=x+(X-x)*i/nx;b=x+(X-x)*(i+1)/nx
                c=y+(Y-y)*j/ny;d=y+(Y-y)*(j+1)/ny
                if a<13.482 and b>8.386 and d<94.631 and a>=8.362 and b<=13.507:continue
                block('York stone',a+.002,b-.002,c+.002,d-.002,-.06,.078+(.002*(i%2)),('paving','paving4','paving5')[(i+2*j)%3])
    staircase(10.929,95.026,0,.091,V,5.111,.322,4,(-2.456,-.423,2.466),'weWear','step',r='brushedMetal',base=-.034)
    block('Street plinth',8.374,13.489,91.164,93.739,-.082,V,'weWear')
    for i in range(22):
        box('Paver joint',(8.39+.235*i,92.473,V+.001),(.004,2.521,.003),'weAsh')
    for j in range(11):
        box('Paver joint',(10.903,91.226+.245*j,V+.001),(5.026,.005,.003),'weAsh')
    f=Face(10.497,91.173,pi)
    for u,w in ((-1.217,2.02),(1.063,1.856)):
        glazed(f.offset(u),w,2.516,V,True,'weBronze')
        grid(f.offset(u),w+.103,2.473,4.564,.032,1,1,'weBronze','clearPane')
    f.b(0,.024,3.291,4.428,.236,.134,'weBronze','Transom')
    f.l(0,.001,V,5.83,.164,.171,'weBronze','Post')
    plaque(f,0,.105,V+1.688,.192,.234,'15',.117,'weCharcoal','weLetter')
    for x in (6.743,13.486):
        q=Face(x,91.921,pi)
        q.b(0,0,5.639,.131,.143,.331,'weCharcoal','Lamp back')
        cyl('Overdoor light',q.p(0,.114,5.637),.085,.478,'weDay',14)
        for s in (-1,1):cyl('Sleeve',q.p(0,.114,5.636+.237*s),.087,.027,'brushedMetal',14)
    f.l(-2.475,.002,V,5.819,.416,.113,'lodgebrick','Pier')
    f.l(-4.979,.002,-.111,6.018,4.591,.227,'lodgebrick','Studio side')
    f.l(2.237,.007,.066,6.021,.216,.213,'lodgebrick','Return')
    for a in (.533,1.495,2.443):
        g=Face(13.36+a,91.319,pi)
        flyer(g,1.672,round(2*a),.821,1.23)
    box('Wayfinding',(15.467,91.344,2.929),(4.163,.071,.671),'weCharcoal')
    tone(Face(15.318,91.38,pi),'S T U D E N T S’   U N I O N     /     T E A M U C L',0,.008,2.986,.125,'weDay')
    tone(Face(15.318,91.38,pi),'←      G Y M       •      B L O O M S B U R Y    S T U D I O',0,.008,2.787,.078,'weDay')
    block('Lower vestibule',8.316,12.873,87.574,91.173,V-.263,V,'weSlate')
    block('Left bay',12.849,13.139,88.066,91.173,V-.188,V,'weSlate')
    staircase(10.514,89.667,0,V,G,4.117,.294,7,(-1.903,.026,1.91),'weWear','step',r='weBrass',base=V-.138)
    block('West stair cheek',8.287,8.423,87.431,91.154,V,G+.016,'lodgebrick')
    block('East stair cheek',12.578,12.782,87.526,89.697,V,G+.063,'weCream')
    block('Gordon upper threshold',8.322,12.821,84.964,87.61,G-.178,G,'weStone')
    block('Landing',12.762,14.362,84.913,88.573,G-.184,G,'weStone')
    block('Entry ceiling',5.566,17.598,84.958,91.173,5.897,6.171,'weCream')
    for x,y in ((8.227,88.172),(13.364,88.072),(7.817,85.411)):
        box('Column',(x,y,3.772),(.342,.358,4.366),'weCream')
        box('Skirt',(x,y,G+.094),(.368,.381,.187),'weBronze')
    for x in (5.587,8.168,11.786,14.291):
        for y in (89.308,90.441):overhead(x,y,5.881,.071)
    area('Clear vestibule',(11.649,89.869,5.621),211,4.319,2.642)
def boxoffice():
    group(K+'05 Ticket hall / box office')
    f=Face(13.994,86.846,-pi/2)
    # The gym door opens from x13.929, y82.823–84.921.
    f.l(0,-1.446,G,5.991,3.584,.123,'weCream','Ticket office')
    for s in (-1,1):f.l(s*1.721,-.662,G,5.953,.118,1.592,'weCream','Office return')
    slats(f,3.243,G+.094,G+.96,.036,.074,'weCedar','weWalnut',.043)
    f.b(0,0,G+.063,3.477,.099,.126,'weNearBlack','Toe')
    f.b(0,.091,G+.984,3.382,.322,.069,'weTeak','Counter')
    f.b(0,.147,G+.937,3.374,.078,.02,'weGlow','Wash')
    f.l(0,.008,G+1.041,G+2.49,3.327,.013,'clearPane','Ticket window')
    for i in (-1.595,-.783,.101,.85,1.595):
        f.l(i,.012,G+.994,G+2.491,.045,.121,'weWalnut','Window post')
    f.l(0,.049,G+2.493,5.897,3.536,.226,'weTeak','Fascia')
    f.b(0,.174,G+2.538,3.561,.105,.062,'weCedar','Lip')
    f.b(0,.222,G+2.571,3.521,.015,.022,'weGlow','Amber reveal')
    f.b(0,-.691,G+.794,3.319,.648,.074,'weStone','Desk')
    for u in (-.962,.781):
        monitor(f,u,-.52,G+.831,.48)
        barstool(*f.p(u,-1.11,G),.456)
        flyer(f.offset(u,-1.391),G+1.786,int(u+.9),.623,.868,.038)
    for i in range(7):
        f.b((i-3)*.169,.114,G+1.124,.15,.071,.21,['weRuby','weGreen','weIndigo','weMint'][i%4],'Programmes')
        f.b((i-3)*.169,.153,G+1.161,.111,.014,.039,'weCream','Title')
    q=f.offset(1.472,.291)
    cove(q,.347,G+.07,5.88)
    vertical(q,'BOX OFFICE',4.761,1.997)
    area('Ticket window',f.p(0,-.916,5.261),61,2.617,1.24)
    for i in range(60):
        box('Ceiling batten',(7.769+.102*i,86.939,5.756),(.062,3.914,.143),'weWalnut')
    for x in (8.224,9.626,11.054,12.488,13.597):
        for y in (85.611,86.921,88.229):
            cyl('Pendant',(x,y,5.584),.087,.262,'weBrass',16)
            cyl('Dichroic',(x,y,5.448),.069,.018,'weGlow',14)
    area('Box office warm wash',(11.074,86.833,5.261),246,4.664,2.689,color=(1,.743,.57))
    # The west hall connects the café and upper exit to the ticket desk.
    block('Upper entrance',5.479,8.36,84.963,91.138,G-.183,G,'weStone')
    block('Hall wall',5.486,9.661,84.841,85.009,G-.056,5.965,'lodgebrick')
    for i in range(3):flyer(Face(6.304+i*.972,85.022,pi),G+1.744,i+3,.712,1.024)
    balustrade((8.255,88.196),(8.255,90.972),G,G,.954,'weBrass',.024,.008,.627)
    box('Rail glass',(8.239,89.599,G+.532),(.019,2.756,.819),'clearPane')
def views():
    reframe(78,(11.543,87.579,G+1.659),(12.681,84.994,G+1.806),17.1)
    camera(1300,'Gordon Street • the Bloomsbury marquee',(13.894,101.161,1.792),(11.011,91.771,4.107),23.)
    camera(1301,'Bloomsbury Theatre • signature in neon',(11.432,99.628,2.489),(11.432,93.241,4.578),20.9)
    camera(1302,'Bloomsbury Theatre • street elevation',(-13.572,102.361,2.111),(-2.371,91.489,5.323),17.1)
    camera(1303,'Bloomsbury Theatre • entrance hall',(8.786,87.296,G+1.591),(12.966,85.372,G+1.766),18.5)
    camera(1304,'Bloomsbury Theatre • box office',(10.331,85.362,G+1.593),(13.614,86.751,G+2.131),18.9)
    camera(1305,'Bloomsbury Theatre • vestibule',(11.694,91.469,V+1.621),(10.413,87.631,G+1.141),17.7)
def build():
    facade();canopy();doors();boxoffice();views()
