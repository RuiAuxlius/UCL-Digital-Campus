"""The New York, Paris, Rome and Indian YMCA ranges around the two courts."""
from ramsay_parts import *
D=PRE+'04 Whitfield and Fitzroy / '
def top(f,n,w,d=10.28,z=15.966,m='stockBaker'):
    f.b(0,-d/2,z+1.456,w-.173,d-2.103,3.102,m,'Attic range')
    f.b(0,-d/2,z+2.882,w+.084,d-1.827,.553,'sash','Rim')
    for i in (0,1):
        p=f.offset(0,-1.024-(d-2.055)*i,pi*i)
        for j in range(n):
            u=w*((j+.5)/n-.5)
            grid(p.offset(u),min(1.621,w/n-.436),1.672,z+1.249,.128,2,2,'sash','windowDorm',.073,.044)
            if j%4==1:
                p.b(u,.158,z+1.836,min(w/n-.313,1.661),.219,.104,'sash','Shade')
    roof(f.offset(0,-.968),w-.177,d-1.762,z+3.146,False)
def new_york():
    group(D+'New York Block / 1971')
    # Whitfield Street version of the continuous attic and external gallery.
    sl(22.651,33.623,.319,72.841,4.019,15.988,'stockMaple','Whitfield Street')
    sl(22.65,32.412,.329,38.084,-.208,4.026,'stockBaker','Plinth')
    sl(22.599,32.443,41.596,72.853,-.197,4.028,'stockBaker','Plinth')
    f=face(33.628,36.586,H)
    f.b(0,0,4.029,72.499,.349,.144,'stoneRim','Plinth')
    for i in range(4):
        windows(f,71.843,28,i,5.761+i*2.947,1.376,1.28)
    for i in range(2):
        p=f.offset(0,.913)
        p.b(0,-.612,12.964+2.914*i,71.487,1.372,.158,'rhDark','Gallery')
    # A full-length balcony with separate stanchions and metal screens.
    for j in range(20):
        u=(j-9.5)*3.537
        q=f.offset(u)
        q.b(1.747,.531,14.387,.099,1.159,2.898,'rhGalv','Gallery fin')
        q.b(0,1.062,14.027,3.513,.099,1.938,'rhSteel','Screen')
        for k in range(9):q.b(0,1.127,13.134+.215*k,3.501,.034,.044,'rhGalv','Blade')
    p=face(28.115,.311)
    for j in range(4):
        for u,d in ((-2.167,1.284),(2.346,2.43)):snap(p,'RH • dormer '+str((j+6)%9),u,.03,5.747+2.941*j,(d/1.224,1,1.074))
    p.b(0,.05,4.04,10.993,.383,.172,'stoneMaple','Course')
    f.b(0,.058,15.943,72.47,.355,.187,'rhWhite','Cornice')
    top(f,28,72.489,10.933)
    roof(face(27.953,2.276),8.074,13.475,19.082)
    roof(face(28.361,56.458),8.446,15.681,19.175)
    for j in range(2):
        a,b=(.451,38.009) if not j else (41.789,72.611)
        g=face(32.458,(a+b)/2,H)
        for i in range(9):
            q=g.offset((b-a)*((i+.5)/9-.5))
            grid(q,2.769 if not j else 1.877,2.76 if not j else .716,2.199 if not j else 2.87,.118,3,2 if not j else 1,'rhWhite','windowBed',.083,.042)
            if i%2==0:cyl('Column',q.p(-1.431,1.018,1.98),.175,4.101,'wallIvory',15)
        q=face(22.607,(a+b)/2,-H)
        for i in range(4):windows(q,b-a,round((b-a)/2.563),i+5,5.741+i*2.934)
        for i in range(8):grid(q.offset((b-a)*(i/8-.438)),2.518,1.639,2.344,.117,3,2,'rhWhite','windowGrey')
        q.b(0,.141,4.051,b-a,.33,.182,'stoneMaple','Drip')
        if j:hopper(q.offset(5.788),15.937,.184,.211)
    grid(face(27.495,.29),6.127,2.681,2.608,.102,5,2,'sash','windowGrey')
    streetname(p,'MAPLE STREET','W1',3.915,4.471,.242)
    streetname(f,'WHITFIELD STREET','W1',-34.812,4.475,.235)
    # A covered link over the historical Hertford Place service road.
    g=face(33.571,39.798,H)
    g.b(0,-5.493,3.86,3.71,11.159,.356,'rhWhite','Soffit')
    g.b(0,-5.535,.023,3.775,11.103,.144,'rhGrit','Setts')
    for i in (0,1):
        p=g.offset(0,-i*10.868,i*pi)
        for s in (-1,1):
            for j in range(11):p.b(.841*s+.148*(j-5),0,1.826,.047,.061,3.671,'rhBlue','Gate')
            p.b(.887*s,0,1.491,1.782,.081,.105,'rhBlue','Rail')
    # Stair bay articulating the split east range into two wings.
    f=face(33.773,39.921,H)
    grid(f,3.972,11.686,9.873,.051,4,10,'rhGalv','windowTeal',.079,.056)
    for i in range(4):f.b(0,.173,5.812+i*2.966,4.061,.127,.224,'rhDark','Spandrel')
    for j in (-1,1):f.b(j*2.046,.016,10.041,.229,.57,12.17,'rhSteel','Reveal')
    shot(757,'Whitfield Street • New York Block',(44.089,-12.386,10.376),(26.341,3.747,9.487),19.7)
    shot(758,'New York Block • gallery',(42.855,10.329,1.664),(33.47,30.837,6.741),21.1)
def paris():
    group(D+'Paris Block / 1980s infill')
    sl(.981,17.799,.012,12.875,-.183,15.97,'brickTubbs','Paris Block')
    sl(17.793,23.788,2.78,11.519,.027,15.961,'stockMaple','Stair link')
    sl(.012,1.001,0.,12.86,3.959,15.937,'stockMaple','Junction')
    q=face(9.376,.023)
    for j in range(4):
        windows(q,16.578,8,j+1,5.837+j*2.918,1.366,1.211)
        f=face(9.363,12.887,pi)
        windows(f,16.452,7,j,5.876+j*2.896,1.412,1.512)
        if j==0:
            for i in range(5):
                grid(f.offset((i-2)*3.094),2.57,1.875,2.158,.097,3,2,'rhWhite','windowGrey')
            f.b(0,.097,4,16.787,.223,.156,'stoneRim','Drip')
    q.b(0,.112,1.916,16.753,.211,3.923,'stockBaker','Ground floor')
    for i in range(6):grid(q.offset((i-2.5)*2.791),2.316,1.458,2.046,.281,2,1,'rhWhite','windowBed')
    q.b(0,.14,3.965,16.857,.501,.171,'stoneMaple','Band')
    q.b(0,.041,15.978,16.937,.309,.22,'stoneMaple','Cap')
    f=face(20.745,2.746)
    grid(f,5.963,15.642,8.13,.011,6,11,'rhWhite','windowTeal',.063,.045)
    for j in range(5):
        f.b(0,.111,3.811+j*2.979,6.064,.204,.341,'rhWhite','Spandrel')
        for i in range(7):f.b(0,.157,3.566+j*2.981-i*.171,.599,.079,.018,'rhGalv','Brise soleil')
    for s in (-1,1):
        p=f.offset(s*2.95,1.346,-s*H)
        grid(p,2.628,15.773,8.079,.1,3,11,'rhGalv','windowDorm',.118)
        cyl('Round column',f.p(s*2.723,2.343,1.966),.148,3.912,'rhWhite',13)
    q.b(10.807,.072,3.931,5.347,.372,.254,'rhWhite','Canopy')
    q.b(10.807,.049,.136,5.368,2.963,.277,'step','Entry')
    top(face(12.139,.042),10,23.308,11.796)
    p=face(15.381,12.936,pi)
    grid(p,3.187,2.803,2.449,.127,3,2,'rhGalv','windowDorm',.11,.071)
    plaque(p,0,.172,3.776,3.049,.227,'PARIS   •   NEW YORK',.121,'rhDark')
def rome():
    group(D+'Rome • the former 49 Grafton Way')
    # Edwardian red-brick façade. Rows of six-lights with two narrower bays.
    sl(1.176,22.622,61.509,72.841,-.211,17.197,'brickRome','1900s brick')
    f=face(11.916,72.856,pi)
    for x,w in ((-8.592,2.453),(-5.136,2.352),(-1.943,1.222),(1.571,2.415),(4.698,1.234),(8.039,2.627)):
        q=f.offset(x)
        for i in range(5):
            z=2.171+i*3.229
            if i==0 and abs(x+1.943)<.111:
                q.b(0,.147,1.688,1.748,.309,3.389,'brickDoll','Porch')
                q.b(0,.337,1.645,1.242,.10,2.552,'rhCoral','Old door')
                for j in (-1,1):
                    relief(q,.274*j,.407,1.492,.467,1.806,'brickBaked',.064,.039)
                q.b(0,.482,2.979,1.466,.581,.157,'brickRome','Hood')
                q.b(0,.568,.197,1.662,.661,.377,'stoneMaple','Threshold')
            else:
                grid(q,w,1.894,z,.134,3 if w>2 else 1,2,'sash','windowGrey' if i%3 or w<2 else 'windowBed',.092,.043,.09,2)
                reveal(q,w,1.894,z,.139,'brickDoll',.116)
                for j in range(9):
                    t=j/9-.5
                    q.poly([(w*t,z+.948),(w*(t+.109),z+.948),((w+.343)*(t+.109),z+1.242+.087*cos(pi*t)),((w+.343)*t,z+1.242+.087*cos(pi*t))],.035,.244,'brickDoll' if j%2 else 'brickRome','Gauged brick')
                if i:q.b(0,.141,z-1.644,w+.15,.275,.18,'brickBaked','String')
    for x in (-10.501,-6.855,-3.438,-.535,3.191,6.019,10.168):
        f.b(x,.087,8.701,.253,.345,17.323,'brickDoll','Pier')
        f.b(x,.192,16.963,.536,.439,.481,'brickDoll','Capital')
        if x in (-6.855,-.535,6.019):hopper(f.offset(x+.279),17.726,.071,.313)
    for z in (3.729,13.651,16.991,17.181):
        f.b(0,.192,z,21.586,.541,.158,'brickDoll','Cornice')
    # The addition to the street range, set behind the parapet.
    f.b(0,-5.542,18.679,21.127,9.842,3.074,'rhGalv','Zinc dormers')
    for i in range(7):
        grid(f.offset((i-3)*2.922),2.056,1.551,18.817,-.454,2,2,'rhWhite','windowDorm')
    roof(f.offset(0,-.423),21.223,10.139,20.188,False)
    f=face(11.936,61.423)
    f.b(0,-.011,8.633,21.281,.223,17.084,'stockTruffle','Older courtyard façade')
    for j in range(6):
        f.b((j-2.5)*3.516,.189,8.737,.389,.588,17.323,'stockSoot','Pilaster')
        if not j%2:hopper(f.offset((j-2.5)*3.516+.369),17.236,.093,.57)
    for j in range(5):
        z=2.136+j*3.221
        for i in range(5):
            p=f.offset((i-2)*3.516,.049)
            barfan(p,.846,.217,z+.858,.123,4)
            grid(p,1.697,1.731,z,.119,2,2,'sash','windowGrey',.067,.043,.081,2)
            arch(p,0,.16,z+.838,.882,.224,.091,.144,'stockSoot',11,True)
    for i in range(16):snap(f,'SQ • creeper',-2.276+.544*sin(i*.393),.367,15.839-i*.927,(1.885,1.362,1.639))
    for u,w in ((-6.814,7.326),(4.813,10.727)):rail(face(11.916-u,73.821,pi),w,.054,1.131)
    shot(759,'Grafton Way • Rome Block',(20.488,84.778,1.683),(12.148,72.611,7.572),16.47)
def ymca():
    group(D+'Indian YMCA / Ralph Tubbs')
    # Survey 238538152 joins three uses. Split along the 2026 site-plan boundaries.
    f=face(-33.771,54.314,-H+.020424)
    f.b(0,-5.167,10.746,34.389,10.371,13.389,'stockIYMCA','Hostel')
    f.b(0,-6.211,1.936,34.131,8.417,4.21,'stockIYMCA','Indented plinth')
    for s in (-1,1):
        f.b(s*17.018,-5.29,10.694,.398,10.729,13.455,'stoneMaple','Corner band')
    for i in range(7):
        p=f.offset((i-3)*4.796)
        grid(p,4.702,3.729,2.026,-1.919,5,2,'rhWhite','windowBed',.063,.046)
        cyl('Circular piloti',p.p(-2.381,-.207,2.054),.233,4.241,'rhWhite',16)
        grid(p,4.823,1.996,5.959,.124,4,2,'sash','windowDorm' if i%3 else 'glowKitchen',.066,.035)
        p.b(0,.094,4.893,4.838,.349,.166,'stoneRim','Projecting sill')
        for u in (-1.167,1.167):
            for j in range(2):snap(p,'RH • dormer '+str((i+j+3)%9),u,.038,8.946+j*3.067,(1.346,1.472,1.201))
        # Seven boxes, each deeply shaded and with a fine iron balcony rail.
        grid(p,4.491,2.316,15.094,.143,6,2,'sash','windowDorm',.082,.041)
        for s in (-1,1):
            p.b(0,.632,15.101+s*1.223,4.889,1.335,.132,'stoneRim','Concrete frame')
            p.b(s*2.413,.632,15.101,.093,1.335,2.481,'stoneRim','Box return')
        for j in range(4):p.b(0,1.268,14.102+.208*j,4.719,.041,.027,'iron','Balcony rail')
        for j in (-1,0,1):p.b(j*1.604,1.249,14.375,.031,.043,.938,'iron','Upright')
    for x in (-4.791,4.796):f.b(x,.473,5.969,.186,1.048,3.049,'stoneMaple','Projecting screen')
    for z in (4.146,17.402):f.b(0,.141,z,34.596,.442,.214,'rhWhite','Edge')
    p=f.offset(-16.927,.511)
    p.b(0,0,5.529,.536,.354,3.401,'rhWhite','Blade sign')
    for j,s in enumerate('INDIANYMCA'):tone(p,s,0,.189,6.874-.284*j,.232,'rhInk' if j<6 else 'rhCoral')
    f.b(-4.789,-.587,3.098,6.128,3.686,.148,'rhWhite','Entrance soffit')
    plaque(f,-4.744,1.269,3.077,5.978,.451,'INDIAN     Y M C A',.246,'rhInk')
    grid(f.offset(-4.788),3.698,2.581,1.544,-1.714,4,1,'rhWhite','windowDorm')
    for s in (-1,1):barrel(f,-4.791+s*.129,-1.584,1.374,.079,.512)
    for i in range(2):f.b(-4.801,-.775+i*.412,.09*(2-i),5.529,1.837+i*.788,.184*(2-i),'rhGrit','Step')
    roof(f,34.423,10.532,17.469,False)
    # Semicylindrical prayer-room crown and perforated screen on the square.
    p=face(-28.756,71.618,pi)
    p.b(0,.023,10.787,10.785,.34,13.474,'stoneMaple','Grafton end')
    for i in range(3):
        p.b(-.074,.216,9.568+i*2.75,2.839,.062,1.807,'rhDark','Recess')
        for j in range(12):
            for k in range(7):ring(p,(j-5.5)*.226-.071,.251,9.567+i*2.75+(k-3)*.224,.127,.021,'stoneRim',5)
    p.b(0,-5.07,18.18,6.41,7.929,1.556,'stoneRim','Chapel')
    a=[(3.241*cos(pi*i/24),18.789+1.313*sin(pi*i/24))for i in range(25)]
    p.poly(a,-9.027,-1.046,'wallIvory','Shallow vaulted roof')
    arch(p,0,-.993,18.777,3.212,1.34,.071,.132,'rhGalv',25)
    q=face(-6.44,72.054,pi-.022)
    q.b(0,-5.413,9.461,15.781,10.956,19.012,'stockIYMCA','Grafton wing')
    for j in range(4):windows(q,15.113,6,j,6.038+j*3.274,1.659,1.419,1.549)
    grid(q,8.384,2.298,1.698,.143,7,2,'rhGalv','windowTeal')
    roof(q,15.906,10.983,19.047,False)
    q=face(-18.882,70.862,pi)
    q.b(0,-5.774,9.27,9.454,11.742,18.542,'stockBaker','Glazed link')
    grid(q,8.509,15.734,10.411,.157,8,13,'brushedMetal','windowGrey',.136,.058)
    # The courtyard return adjacent to the later Ian Baker House.
    sl(-15.734,-8.509,34.001,60.141,-.198,19.316,'stockIYMCA')
    sl(-24.213,-12.432,55.844,62.793,-.131,19.449,'stockMaple')
    f=face(-8.401,47.08,H)
    for i in range(5):windows(f,24.521,9,i,3.146+i*3.312)
    g=face(-23.219,46.364,H)
    for i in range(4):windows(g,18.496,7,i,5.711+i*3.13)
    sl(-23.77,-14.801,36.811,55.937,-.29,4.363,'rhWhite')
    shot(760,'Fitzroy Square • Indian YMCA',(-53.157,81.609,1.744),(-33.51,61.749,9.238),21.8)
    shot(761,'Fitzroy Street • Portland stone and brick',(-46.756,44.332,1.629),(-33.845,55.796,7.439),19)
def build():new_york();paris();rome();ymca()

