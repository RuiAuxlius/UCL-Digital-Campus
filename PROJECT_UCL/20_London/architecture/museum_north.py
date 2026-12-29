"""Montague Place, Burnet's King Edward VII Galleries and the public route via Room 24."""
from museum_parts import *
from museum_court import N,F
def fanlight(q,x,y,z,w,h,nx,ny):
    t=q.sub(x,y,z)
    t.b(0,.064,h*.5,w+.129,.151,h+.164,'bmSeal','Reveal')
    t.b(0,-.031,h*.5,w,.044,h,'bmSlate','Metal casement')
    for j in range(nx+1):t.b(w*(j/nx-.5),-.091,h*.5,.049 if j%2 else .075,.121,h+.113,'bmHaze','Mullion')
    for j in range(ny+1):t.b(0,-.087,j*h/ny,w+.059,.119,.038 if j not in (0,ny)else .082,'bmHaze','Rail')
    t.b(0,-.173,-.073,w+.543,.475,.168,'bmLime','Sill')
    for v in (-1,1):t.b(v*(w*.5+.172),-.072,h*.5,.243,.247,h+.183,'bmFossil','Reveal')
def facade():
    g.group(P+'01 / King Edward VII Galleries')
    q=M.sub(-.329,108.771,0,pi)
    # 21 opening bays. Higher unfluted pavilions close the two ends of the stone screen.
    pitch=4.651
    for j in range(21):
        x=pitch*(j-10)
        if j==10:continue
        q.b(x,.266,10.741,pitch,.531,21.663,'bmFossil','Bay')
        fanlight(q,x,-.114,5.021,2.647,6.714,4,6)
        fanlight(q,x,-.114,13.171,2.311,3.557,4,3)
        q.b(x,-.215,12.179,3.074,.511,.266,'bmAsh','Drip')
        if abs(j-10)==1:
            fanlight(q,x,-.073,.499,1.873,2.581,2,2)
        else:fanlight(q,x,-.073,.706,2.138,1.732,4,2)
        q.b(x,-.091,3.777,pitch,.989,.537,'bmAsh','Podium')
        q.b(x,-.226,4.141,pitch,1.137,.241,'bmLime','Sill course')
        for i in range(6):
            for v in(-1,1):q.b(x+v*1.876,-.037,.328+i*.552,.862,.177,.531,'bmGrit','Rustication')
        if j%2==0:
            q.b(x,-.381,22.174,1.487,.377,.894,'bmAsh','Royal cipher')
            q.text('E R',x,-.588,22.041,.299,'bmGilt')
            for k in range(5):q.b(x+(k-2)*.083,-.604,22.346,.056,.118,.111+abs(k-2)*.035,'bmGilt','Crown')
    for i in range(22):
        x=(i-10.5)*pitch
        pillar(q,x,-.271,4.191,13.657,.644)
        q.b(x,-.331,18.378,1.513,1.291,.868,'bmLime','Capital block')
        oval(q,x,-.928,19.531,.278,.376,.334,'bmShell',11,6)
    for v in(-1,1):
        x=v*53.616
        q.b(x,.043,11.917,9.468,1.398,24.024,'bmAsh','Pavilion')
        q.b(x,-.814,22.783,9.67,1.249,1.135,'bmLime','Crown')
        q.b(x,-.977,17.784,9.749,.692,.648,'bmShell','Band')
        for j in (-1,0,1):
            fanlight(q,x+2.762*j,-.712,5.281,1.638,6.661,3,5)
            fanlight(q,x+2.762*j,-.712,13.261,1.53,3.477,3,3)
    q.b(0,.49,13.906,4.772,1.185,17.913,'bmLime','Centre bay')
    fanlight(q,0,-.249,6.813,2.316,4.812,3,4)
    fanlight(q,0,-.249,13.218,2.288,3.395,3,3)
    q.b(0,-.391,18.771,99.917,1.111,1.968,'bmAsh','Entablature')
    cornice(q.sub(0,-.714),116.955,19.283,1.29)
    q.b(0,-.321,21.073,116.688,.996,1.321,'bmFossil','Parapet')
    q.b(0,.551,22.121,116.794,1.689,1.118,'bmBone','Roofline')
    q.b(0,.334,22.727,116.733,2.311,.276,'bmSoot','Capping')
    for i in range(45):q.b((i-22)*2.402,-.591,21.339,.438,.866,.488,'bmShell','Guttae')
    for v in(-1,1):
        x=v*1.956
        q.b(x,-.656,2.031,.81,1.323,4.163,'bmGranite','Granite portal')
        q.b(v*1.511,-.718,1.792,.192,1.311,3.601,'bmMarble','Marble inner frame')
        q.b(v*2.118,-.656,4.593,.633,1.62,1.059,'bmLime','Acanthus')
        for i in range(18):
            u=i*tau/18
            oval(q,v*2.289+.311*cos(u),-.98,6.275+.451*sin(u),.073,.084,.106,'bmGilt',7,5)
        q.b(v*7.147,-1.204,.311,1.897,3.413,.634,'bmGranite','Plinth')
        q.place('BM • marble lion',v*7.147,-1.248,.628,-pi/2,(1.163,1.118,1.122))
    q.b(0,-.702,3.794,4.778,1.509,.496,'bmGranite','Lintel')
    q.b(0,-.738,4.549,3.881,1.17,.931,'bmFossil','Foundation tablet')
    q.b(0,-.661,5.078,5.019,1.529,.196,'bmGrey','Head')
    q.text('THE BRITISH MUSEUM',0,-1.464,3.788,.188,'bmGilt')
    q.text('KING EDWARD VII',0,-1.34,4.632,.128,'bmInk')
    q.text('G A L L E R I E S',0,-1.34,4.383,.092,'bmInk')
    leafdoor(q.sub(0,.021,D),2.779,3.406)
    # Low retaining wall. Main access has no outside flight.
    for v in(-1,1):
        q.b(v*33.332,-4.611,.347,47.914,.5,.699,'bmGranite','Forecourt wall')
        q.b(v*33.332,-4.621,.747,48.164,.618,.106,'bmFossil','Coping')
def antique(q):
    # Low polygon historical gallery cue with closed robe, pedestal and abstract features.
    q.b(0,0,.527,2.281,1.693,1.044,'bmMarble','Display plinth')
    oval(q,0,0,1.454,1.092,.697,.415,'bmTarnish',15)
    oval(q,0,.051,2.189,.736,.427,1.026,'bmBronze',16)
    for v in (-1,1):
        q.rod((v*.468,0,2.611),(v*.66,-.189,1.964),.176,'bmBronze','Sleeve',10,.141)
        q.rod((v*.66,-.189,1.964),(v*.17,-.488,1.771),.141,'bmTarnish','Fold',10,.109)
    oval(q,0,-.016,3.241,.357,.323,.489,'bmBronze')
    oval(q,0,.021,3.562,.374,.361,.274,'bmTarnish')
    q.c(0,0,3.824,.113,.293,'bmTarnish','Finial',10,.036)
def north_stair():
    g.group(P+'02 / Top-lit hall and marble stairs')
    # South-facing local frame starts at Montague Place.
    q=M.sub(-.329,108.856,D,pi)
    q.b(0,7.554,-.133,28.639,15.284,.267,'bmMarble','Lower landing')
    for v in(-1,1):
        q.b(v*11.961,13.431,6.643,.59,26.929,13.521,'bmPlaster','Vestibule wall')
        for j in range(7):q.b(11.537*v,j*3.968+1.369,1.361,.336,3.936,2.751,'bmBone','Dado')
        q.b(v*11.443,13.386,2.743,.449,26.671,.131,'bmGranite','Cap')
        for x in (3.925,9.667):
            for j in range(3):pillar(q,x*v,2.276+j*4.737,0,5.191,.373)
        q.b(6.783*v,3.681,.489,3.781,1.216,.968,'bmUmber','Visitor desk')
        q.b(6.783*v,3.681,1.029,3.887,1.272,.103,'bmCream','Top')
        for x in (6.36,7.417):q.b(v*x,3.65,1.326,.646,.072,.416,'bmBlack','Screen')
    q.b(0,6.724,5.458,23.921,13.621,.591,'bmPlaster','Low ceiling')
    for j in range(5):
        for i in range(4):
            x=(j-2)*4.404;y=1.898+i*3.182
            q.b(x,y,5.135,3.886,2.696,.099,'bmShell','Coffer')
            q.b(x,y,5.074,3.391,2.221,.073,'bmSkylight' if j==2 else 'bmCream','Light well')
            for v in(-1,1):q.b(x+v*1.725,y,5.014,.063,2.276,.089,'bmTarnish','Liner')
            if i%2==1 and j%2==0:q.light('Museum | vestibule',(x,y,4.966),436,3.245,2.327)
    # Level -1 to 0. Use six and seven risers with an intermediate landing.
    h=(G-D)/13
    for i in range(13):
        y=15.083+i*.378+(1.251 if i>=6 else 0)
        z=(i+1)*h
        q.b(0,y+.189,z*.5-.007,6.937,.387,z+.014,'bmMarble','Stair')
        q.b(0,y+.046,z+.008,6.916,.049,.014,'bmBronze','Nosing')
    q.b(0,17.977,3*h,6.922,1.262,6*h,'bmMarble','Landing')
    q.b(0,24.883,G-D-.174,23.533,7.369,.349,'bmMarble','Entrance to Room 24')
    for v in(-1,1):
        for a,b,z,Z in ((14.833,17.391,.064,6*h),(17.391,18.534,6*h,6*h),(18.534,21.296,6*h,G-D)):
            q.balustrade(3.294*v,a,3.294*v,b,z,Z,'bmBronze',False,.96)
            q.bar((v*3.477,a,z+.574),(v*3.477,b,Z+.574),.327,1.031,'bmBone','String')
        q.b(v*7.713,17.762,.974,8.421,7.595,1.984,'bmGranite','Plinth')
        q.b(v*7.713,17.766,2.101,8.438,7.624,.239,'bmMarble','Marble')
        for x in(4.899,9.63):pillar(q,v*x,16.569,2.231,9.94,.614,True)
        q.b(v*7.722,21.44,6.524,8.498,.374,9.94,'bmRose','Recess')
        for j in range(3):
            q.b(v*7.721,21.211,4.734+j*2.221,7.974,.181,1.974,'bmPlaster','Panel')
    antique(q.sub(-7.122,17.639,2.226))
    # Gilt lift grille is a visual element only.
    for i in range(24):q.c(5.896+i*.106,17.168,4.585,.019,4.717,'bmGilt','Grille',6)
    for z in (2.374,3.225,5.286,6.821):q.b(7.148,17.156,z,2.726,.127,.078,'bmTarnish','Grille rail')
    q.b(0,20.675,12.428,23.761,14.786,.613,'bmPlaster','Coffer')
    for i in range(6):
        for j in range(4):
            q.b((i-2.5)*3.7,15.256+j*3.447,12.074,3.515,3.16,.143,'bmCream','Frame')
            q.b((i-2.5)*3.7,15.256+j*3.447,11.988,2.839,2.831,.1,'bmSkylight' if i in (2,3) else 'bmPlaster','Light')
    for x in (-6.845,0,6.845):q.light('Museum | marble stairs',(x,18.024,11.847),931,5.8,8.8)
    for v in(-1,1):
        q.b(v*8.369,27.569,6.657,10.973,.686,9.104,'bmLime','Portal wall')
        q.b(v*2.683,27.02,5.117,.666,1.956,6.763,'bmFossil','Door pier')
    q.b(0,27.594,10.389,26.114,.844,4.194,'bmShell','Lintel')
    q.b(0,26.628,7.981,6.517,.833,.997,'bmInk','Gallery sign')
    q.text('24    Living and Dying',0,26.184,7.965,.387,'bmCream')
def stone(q):
    # Typological marker for the large basalt figure. No reproduction of carvings.
    q.b(0,0,.281,1.68,1.354,.562,'bmGranite','Base')
    rings=((.556,.661,.408,.0),(.915,.738,.497,.0),(1.47,.673,.378,0),(1.733,.43,.31,.055),
         (1.798,.452,.421,-.141),(2.069,.438,.416,-.082),(2.446,.442,.373,-.041),(2.682,.524,.473,-.125),
         (2.933,.428,.404,-.075),(3.004,.343,.306,-.064))
    vs=[q.p(a*cos(j*tau/16),d+b*sin(j*tau/16),z) for z,a,b,d in rings for j in range(16)]
    faces=[(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for i in range(len(rings)-1)for j in range(16)]
    g.mesh('Basalt study',vs,faces+[tuple(range(144,160))],'bmGranite',True)
    q.c(0,-.392,2.427,.135,.47,'bmGranite','Nose',5,.065)
    for v in(-1,1):
        q.bar((.061*v,-.518,2.493),(.343*v,-.31,2.613),.079,.103,'bmGranite','Brow')
        oval(q,.452*v,-.027,2.271,.087,.104,.338,'bmGranite')
    q.b(0,-.469,2.034,.34,.077,.069,'bmBand','Incision')
def gallery():
    g.group(P+'03 / Wellcome Trust Gallery')
    q=F;r=Random(1923)
    q.b(0,63.892,-.161,27.92,35.854,.318,'bmGrit','Stone floor')
    q.b(0,63.657,10.528,27.853,35.151,.447,'bmLime','Ceiling')
    for v in(-1,1):
        q.b(v*13.731,63.768,5.304,.54,35.264,10.827,'bmPlaster','Lining')
        for i in range(7):
            y=48.564+4.953*i;x=v*12.412
            q.b(x,y,4.884,.875,.824,9.749,'bmCream','Pier')
            q.b(x,y,9.737,1.318,1.411,.447,'bmLime','Cap')
            c=q.sub(x*.843,y,0,pi/2 if v<0 else -pi/2)
            c.b(0,0,.29,3.636,1.386,.579,'bmInk','Case')
            c.b(0,0,3.011,3.67,1.441,.181,'bmInk','Lid')
            c.b(0,.591,1.749,3.659,.159,2.843,'bmTide','Backing')
            c.curtain(0,-.678,3.722,.509,3.006,2,'bmSeal','clearPane',name='Glass',th=.032)
            c.b(0,-.023,2.896,3.43,.112,.04,'opalWarm','LED')
            for a in range(4):
                u=(a-1.5)*.841;z=r.uniform(.681,1.459)
                c.b(u,0,(z+.536)*.5,.555,.536,z-.536,'bmBone','Mount')
                c.c(u,0,z+.174,.116,.344,'bmUmber' if i%2 else 'bmOak','Vessel',9,.181)
                c.c(u,0,z+.389,.177,.11,'bmTarnish','Rim',9,.085)
                c.b(u,-.344,.682,.317,.036,.145,'bmIvory','Caption')
    for i in range(7):
        y=48.56+i*4.927
        q.b(0,y,9.92,25.388,.711,.745,'bmShell','Beam')
        for v in(-1,1):
            q.b(v*5.938,y+1.911,10.211,8.96,2.989,.186,'bmSkylight','Ceiling light')
            if i%2==0:q.light('Museum | 24',(6.042*v,y,9.314),716,8.115,5.177)
    for v in (-1,1):
        for j in range(3):
            c=q.sub(4.305*v,54.158+j*8.169)
            c.b(0,0,.511,1.346,6.431,1.022,'bmInk','Table case')
            c.b(0,0,1.302,1.37,6.446,.537,'clearPane','Cover')
            for i in range(14):
                y=(i-6.5)*.418
                c.b(0,y,1.068,1.224,.397,.089,r.choice(('bmChestnut','bmWheat','bmShell','bmRose','bmUmber','bmAqua')),'Display')
            c.b(0,0,1.574,1.347,6.427,.034,'clearPane','Glass')
    # The central long case is split on either side of the through route.
    # Bespoke printed panels and the suspended sign read in both directions.
    for v in(-1,1):
        t=q.sub(v*3.934,74.913)
        t.b(0,0,1.252,1.48,.223,2.498,'bmTeal' if v<0 else 'bmMap','Gallery text')
        t.text('24',0,.118,2.047,.397,'bmIvory',pi)
        t.text('Living and Dying',0,.119,1.64,.143,'bmIvory',pi)
        for k in range(15):
            t.b(.042 if k%4 else .149,.121,1.367-k*.043,.971 if k%4 else .757,.008,.016,'bmShell','Graphic')
        t.b(0,-.117,1.197,1.197,.028,2.091,'bmInk','Print')
        t.text('24',0,-.135,2.008,.281,'bmIvory')
        t.text('Wellcome Trust',0,-.135,.666,.128,'bmIvory')
        t.text('Gallery',0,-.135,.511,.135,'bmIvory')
        for k in range(9):
            t.c(-.427+.093*k,-.166,1.359,.031,.526+.266*cos(2.44*k),'bmTeal' if k%2 else 'bmMap','Exhibit',6)
    for i in (0,1):
        a=q.sub(0,47.698 if not i else 80.373,0,pi if i==0 else 0)
        a.b(0,0,6.347,6.43,.097,.957,'bmInk','Direction')
        a.text('Great Court' if not i else 'Montague Place',0,-.057,6.399,.324,'bmIvory')
        a.text('Galleries' if not i else 'North entrance',0,-.057,6.122,.137,'bmIvory')
        for v in(-1,1):a.c(2.544*v,0,8.481,.023,3.349,'bmSeal','Wire')
    stone(q.sub(2.973,49.531))
    q.b(-3.173,49.788,.891,1.157,.641,1.784,'bmInk','Gallery list')
    q.text('24',-3.173,49.44,1.385,.344,'bmIvory')
    q.text('Living and Dying',-3.173,49.44,.977,.104,'bmIvory')
def build():facade();north_stair();gallery()

