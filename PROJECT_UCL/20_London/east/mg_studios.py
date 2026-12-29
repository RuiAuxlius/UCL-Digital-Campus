"""East loggia, refectory, teaching rooms and Project Space."""
from mg import *
from mg_atrium import stairpts,wallband
from mg_public import coffeebar,exhibit
ZONE='45 Marshgate / '
def dining():
    g.group(ZONE+'01 Refectory / Dining hall')
    f=floor(2)
    # The double height zone occupies the southern glazing, under the
    # partial third floor. A narrower row of tables faces the service line.
    q=f.at(46.142,20.622,pi)
    shopfront(q,32.981,3.644,[(-11.644,3.607,3.159),(7.478,4.209,3.252)],B,2.71,.187,.162,False)
    for x,w in ((-11.644,3.607),(7.478,4.209)):
        door(q.at(x),w-.041,3.099,True,True,B)
    q.b('Reveal',.0,-.084,3.484,32.91,.287,.401,'uSteel')
    q.txt('Refectory',7.491,-.239,3.461,.276,P)
    q.txt('UCL East',-11.646,-.239,3.461,.287,P)
    f.b('Kitchen',26.817,10.239,1.831,6.142,20.188,3.666,'uSteel')
    f.b('East wall',62.502,10.366,3.867,.264,20.391,7.791,C)
    for k in range(2):
        q=f.at(32.987,5.701+8.906*k,T)
        coffeebar(q,7.571)
        q.b('Header',.0,-.116,3.179,7.898,.492,.427,'uDarkBlue')
        q.txt(('Hot food','Deli & coffee')[k],0,-.384,3.188,.271,P)
    # Public tables arrayed off the column centre lines.
    for j in range(4):
        y=2.879+4.79*j
        for i in range(6):
            x=36.789+4.587*i
            if (i==0 and j>=2)or (j==0 and i in (0,2,4)) or x>59.4:continue
            q=f.at(x,y)
            if j<2:
                cafe(q,i+j*6,('uBaltic',B,'uOlive'))
            else:
                desk(q,2.872,1.199,'uWalnut')
                for s in(-1,1):
                    for k in range(-1,2):q.ins('East | chair '+(B if (i+s+k)%3 else 'uMaple'),.893*k,.973*s,0,0 if s>0 else pi)
                q.ins('East | cafe cup',.319,-.124,.767)
    for j in range(3):
        x=40.132+8.937*j
        q=f.at(x,6.017)
        utilities(q,8.939,8.547,K[4]-K[2]-.351)
        q.light('Marshgate | refectory bay',0,0,6.763,414.,7.654,7.618)
        q.light('Marshgate | south windows',0,-4.562,3.078,651.,8.,4.673,(.0,4.442,1.871),(.876,.937,1.))
        p=f.at(x,15.438)
        for k in(-1,1):
            utilities(p.at(0,k*2.342),8.934,4.72,3.652)
            p.light('Marshgate | refectory',0,k*2.342,2.643,134.,6.793,4.071)
    f.b('Upper return',49.187,10.517,6.092,26.565,.294,4.013,'uBirch')
    for j in range(18):f.b('Joint',36.749+1.479*j,10.356,5.973,.014,.017,4.037,'uMalt')
    f.b('Light raft',49.001,10.514,3.688,26.743,.524,.451,P)
    # The long, rising clerestory facing the glazed south seats.
    f.b('End',35.722,5.614,6.132,.191,9.019,4.002,M)
    f.b('Strip',49.384,10.209,3.743,26.145,.103,.062,'uLED')
    f.txt('UCL East',59.777,10.341,5.398,.422,B)
def link():
    g.group(ZONE+'02 Refectory / Lower escalator landing')
    f=floor(2)
    # The section above the library side is expressed as two storeys of
    # smooth concrete with black service grilles and a narrow window.
    p=f.at(31.221,22.513,-T)
    p.b('Wing return',.0,.074,1.817,4.459,.243,3.686,'uBirch')
    q=f.at(34.847,23.742,pi)
    q.b('Student desk',0,.021,.549,5.171,1.096,1.097,'uMilk')
    q.b('Desk cap',0,.021,1.117,5.202,1.118,.061,'uSteelBlue')
    q.txt('Hello',1.761,-.549,.673,.349,I)
    for j in (-1,1):
        q.ins('Tutorial • desktop PC',j*1.142,.261,1.148,pi)
        q.ins('Tutorial • chair tInk',j*1.136,1.079)
    f.b('Pier',30.037,23.126,1.784,.611,3.841,3.614,C)
    for j in range(5):
        x=32.643+j*6.195
        p=f.at(x,25.661)
        if j<2:boarding(p,6.202,6.177,3.412,'uMaple')
        pendant(p,5.684,3.184,.242)
        p.light('Marshgate | level 2 landing',0,.917,2.886,139.,5.31,4.321)
    q=f.at(62.604,22.518,pi)
    q.b('Core',-8.47,.721,1.901,17.14,1.431,3.844,M)
    q=f.at(62.582,12.621,-T)
    screenwall(q,20.311,3.599,.0,'uMilk',1.338,False)
    for s in(-1,1):elevator(q.at(s*1.373,-.136),'',2)
    q=f.at(73.256,24.771)
    screenwall(q,15.65,3.637,.0,'uMilk',1.417,False)
    q.txt('Students’ Union UCL',.0,-.065,2.182,.277,I)
    for j in(-1,1):notice(q.at(j*4.831,-.121),'What’s on',2.676,42+j,'uGreen')
    for j in range(3):
        p=f.at(66.423+5.949*j,27.496)
        boarding(p,5.9,4.912,3.502,'uMaple')
        pendant(p,4.771,3.267,.214)
        p.light('Marshgate | SU',0,0,2.991,101.,4.297,3.53)
    # Three-sided glazed meeting rooms beyond the landing.
    q=f.at(49.739,52.217)
    shopfront(q,20.177,3.612,(),B,1.631)
    q.b('Dado',0,0,.268,20.173,.174,.536,C)
    for j in range(7):
        p=q.at((j-3)*2.777,2.287)
        desk(p,2.579)
        for i in(-1,1):
            p.ins('Tutorial • desktop PC',i*.586,0,.762,pi)
            p.ins('East | chair uOlive',i*.631,.813)
    q.light('Marshgate | specialist computer lab',0,1.376,3.296,229.,12.415,2.194)
    q.b('Rear',0,6.711,1.826,20.144,.237,3.654,M)
    q=f.at(38.625,51.231,T)
    screenwall(q,8.179,3.642,.0,M,1.338,False)
    q=f.at(70.641,48.562)
    screenwall(q,21.224,3.629,.0,C,2.33)
    q.txt('Student Support',-1.06,-.087,2.476,.389,I)
    notice(q.at(4.861,-.176),'UCL East',2.57,1,'uBaltic')
    q=f.at(62.681,41.991)
    q.light('Marshgate | east undercroft',0,0,5.61,218.,4.271,5.157)
def terrace():
    g.group(ZONE+'03 East balcony and approach')
    q=floor(2).at(75.418,38.725,-T)
    # Glazed loggia looking toward One Pool. The retained 001 balcony slab
    # finishes 21 cm higher than the newly modelled Level 2 floor.
    shopfront(q,14.071,7.613,[(2.858,2.197,3.127)],B,1.454,.096,.124)
    door(q.at(2.858,z=.196),2.197,2.916,True,True,B)
    q.b('Door sill',2.858,-.236,.074,2.461,.702,.151,'uSawn')
    q.b('Weather strip',2.858,-.516,.149,2.392,.087,.029,J)
    q.b('Lower rail',.0,0,3.561,14.133,.187,.432,B)
    q.b('Head',0,0,7.766,14.141,.304,.419,C)
    q.txt('East balcony',2.858,-.147,3.53,.173,P)
    q.b('Slab',-.621,3.992,3.697,6.359,7.978,.153,C)
    for y in(-.82,4.933):q.b('Soffit beam',y,-6.319,7.763,.223,12.913,.344,'uSteel')
    for x in (64.419,72.922):
        p=floor(2).at(x,37.851)
        for s in(-1,1):
            p.tor('Collar',0,0,1.168+.144*s,.544,.033,'uSteelBlue')
            p.col('Boot',0,0,.166,.486,.337,'uChrome')
    for x,y in ((64.331,33.659),(64.356,41.541),(68.574,40.939),(71.823,41.582)):
        p=floor(2).at(x,y)
        cafe(p,int(x+y),('uMaple','uBaltic',B))
    for i in range(3):
        x=66.126+3.628*i
        p=floor(2).at(x,36.637)
        boarding(p,3.611,11.921,7.647,'uBirch')
        for s in(-1,1):pendant(p.at(.953*s,0,T),10.653,7.522,.179)
        p.light('Marshgate | loggia',0,0,6.991,328.,3.01,9.254)
    f=floor(2).at(0,0,z=.214)
    for k in(-1,1):
        y=35.871+k*2.677
        q=f.at(81.166,y)
        q.b('Bench',0,.0,.473,6.052,.547,.121,'uWarm',.013)
        for j in range(5):
            q.b('Groove',0,(j-2)*.097,.537,6.021,.007,.011,'uMalt')
        for x in(-2.467,0,2.467):q.b('Foot',x,0,.224,.151,.43,.451,'uSteel')
    for x in(77.791,81.54):
        f.b('Grille',x,0+35.861,.007,.067,8.187,.019,'uChrome')
    f.light('Marshgate | covered terrace',80.271,35.611,4.536,108.,5.239,4.676)
def classroom(f,num,w,d,lab=False):
    # Flexible flat floor. Partition in the correct zone, furniture is an
    # illustrative seminar layout with a central sightline.
    g.group(ZONE+'04 Seminar / '+num)
    f.wall(-w/2,w/2,0,0,3.812,'uBirch',[(0,2.011,2.444)])
    door(f,2.011,2.444,True,False,'uPowder')
    plate(f.at(1.842,-.096),'Teaching Room '+num,1.436,.131)
    f.txt(num,-2.943,-.135,2.124,.441,I,.008)
    for s in(-1,1):
        f.b('Partition',s*w*.5,d/2,1.921,.128,d,3.85,'uDry')
        f.b('Writing wall',s*(w*.5-.139),.572*d,1.448,.087,d*.521,1.376,'uPaper')
        f.b('Tray',s*(w*.5-.197),.572*d,.776,.073,d*.521,.068,J)
        for j in range(3):f.b('Pen',s*(w*.5-.217),.437*d+j*.244,.829,.046,.166,.041,('uSangria','uBaltic','uCoal')[j])
    f.b('Lining',0,d,1.869,w,.173,3.747,M)
    f.b('Screen',0,d-.117,1.814,3.886,.192,2.163,B,.017)
    f.b('Surface',0,d-.213,1.818,3.782,.036,2.051,'uDarkBlue')
    f.txt('UCL East',.941,d-.237,2.551,.232,P)
    f.txt('Data  /  communities',.0,d-.237,1.992,.221,P)
    for j in range(45):
        u=(j-22)*.076
        for k in range(2):f.b('Graphic',u,d-.241,1.253+.16*sin(u*4.819+k)+.071*k,.062,.011,.071,('uWater','uSaffron')[k])
    for j in range(12):
        f.b('Slat',-3.836+j*.162,d-.183,1.901,.041,.139,3.766,'uMilk')
    podium(f.at(2.763,d-1.127,pi),0,0,m='uSmoke')
    for row in range(3):
        for s in(-1,1):
            q=f.at(s*2.148,2.716+1.901*row,pi)
            desk(q,2.812,.712)
            for k in range(-1,2):
                q.ins('East | chair '+('uOlive','uMaple','uBaltic')[(row+k)%3],k*.857,.729)
                if lab:q.ins('Tutorial • desktop PC',k*.857,0,.762,pi,s=.872)
            if not lab and s>0:q.ins('East | book',.314,.14,.765)
    for j in range(2):
        p=f.at(0,d*(.25+.5*j))
        utilities(p,w-.24,d*.5,3.769)
        p.light('Marshgate | teaching '+num,0,0,2.512,201.,6.637,3.819)
def upper_floor():
    g.group(ZONE+'04 Media and teaching corridors')
    p=floor(3)
    classroom(p.at(45.34,24.966,pi),'303',8.493,10.154)
    classroom(p.at(54.107,24.966,pi),'304',8.758,10.154,True)
    f=p.at(36.126,25.071,pi)
    screenwall(f,9.557,3.757,.0,M,1.213,False)
    notice(f.at(.0,-.093),'UCL East',2.348,7,'uBaltic')
    f=p.at(61.676,19.841,-T)
    screenwall(f,20.873,3.871,.0,M,1.467,False)
    for s in(-1,1):elevator(f.at(s*1.341,-.127),'',3)
    # Glazed sightline from the level 3 corridor preserves the exposed
    # concrete parapet. At the north end a projecting stair opens on to level 4.
    p.b('Pier',58.684,27.661,1.903,.519,.48,3.851,C)
    shopfront(p.at(54.488,30.557,z=1.217),27.569,2.643,(),B,1.967,.124,.171,False)
    p.b('Landing return',73.263,25.337,1.897,11.479,.322,3.796,'uBirch')
    p.b('South end',62.614,25.307,1.896,8.48,.319,3.797,M)
    for i in range(5):
        q=p.at(34.263+i*7.176,27.814)
        boarding(q,7.168,5.233,3.754,M)
        pendant(q,5.616,3.648,.332)
        q.light('Marshgate | corridor',0,0,3.184,164.,5.912,4.323)
    q=p.at(54.261,54.923)
    shopfront(q,26.725,3.746,(),B,1.639)
    q.b('Wall',0,3.851,1.851,26.822,.322,3.702,M)
    q.b('Opaque ribbon',0,.029,.467,26.729,.207,.943,'uPowder')
    q.txt('Media Studios',0,-.093,.536,.286,B)
    for j in range(6):
        a=q.at(3.478*(j-2.5),2.799)
        desk(a,2.747);a.ins('Tutorial • desktop PC',.0,.012,.764)
        a.ins('Tutorial • chair tInk',0,-.736,.0,pi)
    p.light('Marshgate | north gallery',47.982,47.997,3.459,221.,7.719,2.788)
    p.light('Marshgate | north gallery',58.844,47.997,3.459,221.,7.719,2.788)
def project():
    g.group(ZONE+'05 Project Space')
    f=floor(4)
    # Across the north elevation the large opening is lined with oak.
    p=f.at(48.788,54.763)
    for s in (-1,1):
        p.b('Lining',s*10.211,0,3.683,6.256,.217,7.376,'uMilk')
        p.b('Reveal',s*7.149,-.144,2.076,.172,.494,4.237,'uEbony')
        p.b('Trim',s*7.112,-.341,2.04,.029,.054,3.987,'uBronze')
    p.b('Fascia',0,0,5.393,14.312,.219,4.348,'uMilk')
    p.b('Lintel',0,-.141,3.412,14.448,.438,.384,'uEbony')
    p.txt('Project',-2.191,-.128,5.743,1.347,B,.018)
    p.txt('Space',-2.531,-.128,4.449,1.347,B,.018)
    # Open through level 5. Perimeter of the lightwell carries a glazed guard.
    p.b('West',-10.078,6.127,3.711,.17,12.693,7.522,M)
    p.b('East',10.861,6.127,3.712,.17,12.697,7.516,M)
    shopfront(p.at(.0,11.609),21.623,6.847,[(2.761,2.314,2.811)],B,1.561,.159,.197,False)
    door(p.at(2.761,11.609),2.314,2.811,True,True)
    plate(p.at(2.761,11.465),'Terrace',1.288,.179,z=3.434)
    # Sky light modelled as a large soft source at the glass wall.
    p.light('Project Space | north sky',1.291,11.241,3.734,581.,12.81,3.38,(1.311,6.213,1.824),(.868,.93,1.))
    for i in range(2):
        q=p.at(.0,2.966+i*5.835)
        utilities(q,20.104,5.828,7.558)
        q.light('Marshgate | Project Space',.0,0,5.879,636.,11.667,5.636)
        for j in(-1,1):
            a=q.at(j*5.917,0)
            desk(a,5.084,1.528,M)
            for s in(-1,1):
                for k in range(-2,3):
                    a.ins('East | chair '+('uOlive','uMaple',B)[(i+k)%3],k*.947,s*1.167,.0,0 if s>0 else pi)
                    if (i+k+j+s)%3==0:a.ins('East | laptop',k*.904,s*.52,.763,pi if s>0 else .0)
            for k in range(5):a.b('Book',.973*(k-2),0,.801,.277,.392,.069,('uSaffron','uWater','uOlive')[(i+j+k)%3],.006)
    for j in(-1,1):
        r=p.at(j*7.713,1.441,-j*T)
        screen(r,0,0,1.471,2.119,1.313,1,1,B,'uDry')
    q=f.at(53.281,52.826)
    q.light('Marshgate | project threshold',0,0,5.719,384.,9.471,4.217,(-4.71,1.991,4.712))
    # Covered bridge to the Design Studio along the open east side.
    q=f.at(69.584,37.992,-T)
    screenwall(q,20.658,3.849,.0,M,1.184,False)
    for j in(-2,-1,0,1,2):exhibit(q.at(j*3.711,-.096,z=1.726),2.016,1.443,j+2)
    for j in range(3):
        q=f.at(65.739,31.681+j*6.588,T)
        boarding(q,6.588,7.146,3.466)
        pendant(q,5.168,3.226,.142)
        q.light('Marshgate | eastern gallery',0,0,3.181,176.,5.197,5.738)
        for s in(-1,1):q.ins('East | quiet booth',s*.612,-1.329,0,pi)
    q=f.at(58.179,24.242,pi)
    shopfront(q,29.652,3.57,[(6.463,3.577,2.931)],B,2.013,.162,.142)
    door(q.at(6.463),3.553,2.921,True,True)
    q.b('Header',0,0,3.36,29.748,.249,.506,'uBurnt')
    q.txt('Design Studio',6.466,-.144,3.361,.294,P)
    for i in range(2):
        p=f.at(51.213,11.764+8.048*i)
        utilities(p,25.331,7.982,3.451)
        p.light('Marshgate | design studio',0,.0,2.367,422.,22.159,5.913)
        for s in(-1,1):
            for k in range(2):
                a=p.at(6.837*s,1.741*(2*k-1))
                desk(a,8.563,1.568,M)
                for j in range(6):
                    for v in(-1,1):
                        x=(j-2.5)*1.393
                        a.ins('East | chair '+(B if (i+j+s)%2 else 'uMaple'),x,1.133*v,0,.0 if v>0 else pi)
                        if (k+j+v)%3==0:a.ins('East | book',x,.487*v,.763)
                        if j%3==2:a.ins('East | laptop',x,.419*v,.764,.0 if v<0 else pi)
    p=f.at(40.226,6.898,pi)
    p.b('Partition',-9.671,.0,1.721,36.841,.204,3.424,'uDry')
    for j in range(6):exhibit(p.at(-3.688*j,-.176,z=1.643),2.529,1.489,j+1)
def routes():
    z=K[2];h=K[3];u=K[4]
    path(F,'Marshgate | refectory at Level 2',[(40.364,29.143,z),(39.891,28.377,z),(39.168,27.83,z),(38.728,26.425,z),(38.651,22.611,z),(38.612,19.289,z),(38.631,13.911,z),(39.094,12.236,z),(39.104,6.861,z),(38.721,5.217,z),(38.315,4.419,z)])
    path(F,'Marshgate | the East Balcony',[(40.364,29.143,z),(42.261,28.856,z),(43.277,27.537,z),(45.044,26.719,z),(56.893,26.693,z),(60.173,27.381,z),(62.356,29.786,z),(63.786,31.206,z),(66.094,32.438,z),(67.369,34.311,z),(68.219,35.429,z),(69.881,35.828,z),(74.575,35.871,z),(75.081,35.87,z+.15),(75.611,35.867,z+.214),(77.827,35.814,z+.214),(82.841,35.741,z+.214),(85.941,35.671,z+.214)])
    path(F,'Marshgate | upper escalators and Project Space',[(40.364,29.143,z),(38.572,29.071,z),(37.141,29.421,z)]+UPPER.walk()+[(43.488,47.871,u),(44.553,48.536,u),(45.836,48.642,u),(50.361,48.731,u),(52.183,48.75,u),(53.132,48.903,u),(53.779,49.627,u),(54.113,51.386,u),(54.162,52.183,u),(53.631,53.613,u),(51.031,54.652,u),(49.949,55.663,u),(49.483,57.363,u),(49.491,63.997,u)])
    path(F,'Marshgate | bridge to the Design Studio',[(54.113,51.386,u),(54.579,49.931,u),(55.393,48.858,u),(56.728,48.414,u),(59.766,48.427,u),(60.818,47.783,u),(61.229,46.281,u),(61.341,30.901,u),(60.673,28.276,u),(59.138,26.832,u),(57.643,26.617,u),(53.711,26.632,u),(52.211,26.489,u),(51.806,25.688,u),(51.698,24.318,u),(51.69,22.339,u),(51.65,15.531,u),(51.653,9.763,u)])
    q=Room(43.461,50.741,-T,h)
    path(F,'Marshgate | media corridor via the Project Space stair',[(54.113,51.386,u),(53.779,50.879,u),(53.309,50.786,u)]+stairpts(q,8.932,u-h,25,.889)[::-1]+[(42.258,50.623,h),(41.787,49.982,h),(41.86,48.766,h),(42.717,48.041,h),(44.323,47.833,h),(57.439,47.816,h),(61.572,47.859,h)])
    origin=[LIB.p(1.798,-.427,h-z),(30.903,27.818,h),(32.048,27.652,h),(36.691,27.673,h)]
    for n,x in (('303',45.34),('304',54.107)):
        path(F,'Marshgate | from the library gallery to '+n,origin+[(x-2.189,27.711,h),(x-1.184,27.462,h),(x-.336,26.797,h),(x-.047,25.788,h),(x,23.591,h),(x,17.079,h)])
def views():
    for i,t,x,y,l,s in (
        (26,'Refectory',(40.173,7.267,11.489),(54.534,8.292,11.489),19.877,.088),
        (27,'Across the river',(84.176,35.931,11.699),(161.976,85.917,17.329),24.115,.071),
        (28,'The first escalator',(53.476,51.561,1.706),(47.049,37.667,4.609),19.483,.108),
        (29,'Upper escalators',(37.058,28.616,11.523),(41.945,45.187,14.329),19.247,.144),
        (30,'Teaching Room 303',(45.641,23.516,15.495),(45.344,15.137,15.495),19.773,.032),
        (31,'Teaching Room 304',(54.108,23.799,15.561),(54.121,15.337,15.561),19.187,.023),
        (32,'Concrete gallery',(39.517,27.584,15.539),(52.477,28.243,15.539),20.265,.021),
        (33,'Atrium stair from level 3',(42.861,48.438,15.515),(47.157,50.597,16.346),18.629,-.038),
        (34,'Project Space entrance',(51.893,50.421,19.732),(47.142,56.271,19.733),18.613,.105),
        (35,'The tables',(49.187,55.289,19.832),(48.269,64.127,19.832),18.862,.099),
        (36,'Level 4 gallery',(61.663,44.613,19.748),(60.554,32.687,19.748),19.373,.056),
        (37,'Design Studio',(51.732,23.387,19.826),(51.279,9.613,19.826),21.166,.045),
        (38,'Gaia from the bridge',(60.368,32.263,20.429),(54.867,38.082,18.396),17.461,-.023),
        (39,'Upper atrium',(54.492,29.527,19.637),(54.853,38.329,21.39),16.791,.104)):
        cam(F,i,'Marshgate • '+t,x,y,l,s,ev=.88 if i==27 else None)
def outdoor():
    g.group(ZONE+'06 Terrace / Level 4')
    q=floor(4)
    guard(q.at(56.171,72.567),12.421,1.176,'uSteelBlue',True)
    for i in range(12):
        for j in range(6):
            q.b('Flag',50.432+i*1.035,67.344+j*.948,.021,1.028,.941,.042,'uOyster'if(i+2*j)%5 else 'uFloor')
    # Planters and canteen tables at the north edge.
    q.b('Wind shelter',56.231,72.197,.398,12.074,.57,.71,'uSteel')
    def hedgerow(f,w,k):
        n=round(w/.213)
        f.b('Soil',0,0,.688,w,.517,.14,'uBurnt')
        rng=Random(715+k)
        for i in range(n):
            for _ in range(3):
                u=(i-(n-1)*.5)*w/n;v=rng.uniform(-.172,.172);h=rng.uniform(.224,.377)
                f.ball('Hedge',u,v,.891,(.161,.187,h),rng.choice(['leaf1','leaf2','leaf3','leaf4','meadow']),7,4)
    hedgerow(q.at(56.231,72.194),11.961,4)
    for x,y in ((51.284,70.323),(57.132,70.401),(60.438,70.31)):
        cafe(q.at(x,y,z=.046),int(x+y),('uMaple',B,B))
    # Level 7 south terrace lines the first roof setback between the two towers.
    g.group(ZONE+'07 Terrace / Level 7 and common room')
    f=floor(7)
    f.b('Steel trough',42.281,.794,.419,39.311,.599,.748,'uSteel')
    hedgerow(f.at(42.27,.789),39.331,7)
    for j in range(8):
        p=f.at(27.768+j*4.333,4.698,z=.039)
        for i in(-1,1):
            cafe(p.at(y=1.842*i),i+j+2,(B,'uMaple','uBaltic'))
    q=F
    path(q,'Marshgate | Project Space to north terrace',[(49.491,63.997,K[4]),(49.972,64.656,K[4]),(51.289,65.011,K[4]),(51.513,65.319,K[4]),(51.543,66.183,K[4]),(51.552,67.481,K[4]+.04),(52.471,68.262,K[4]+.04),(53.813,68.785,K[4]+.04),(54.434,69.814,K[4]+.04),(54.411,71.016,K[4]+.04)])
    cam(q,48,'Terrace • Project Space',(50.334,67.73,19.852),(58.918,70.077,19.859),20.714,.023,ev=1.10)
def build():
    outdoor();dining();link();terrace();upper_floor();project();routes();views()
