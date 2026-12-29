"""Maple Street. The Qube's varied aluminium fins and the older north side."""
from ramsay_parts import *
from gower_shared import lamp as lantern
E=PRE+'08 Maple Street / '
def screens(f,w,n,r,tint=False):
    # Irregular vertical fins and three relief strips per slab edge.
    for j in range(5):
        z=4.187+3.602*j
        for dz,d,t,m in ((0,.44,.084,'ironInk'),(.166,.108,.139,'rhDark'),(-.145,.058,.127,'rhSteel'),(.027,.047,.171,'iron')):
            f.b(0,t,z+dz,w+.149,2*t+.029,d,m,'Curtain wall')
        k=0
        while k<n:
            i=r.choice((1,2,2,2,3,4));i=min(i,n-k)
            h=(w/n)*i;x=(k+i*.5)*w/n-w/2;u=k*w/n-w/2
            visible=(j==0 and not tint and ((u>w/2-18 and w>40) or (u<-w/2+18 and w<40)))
            m='clearPane' if visible else r.choice(('windowDorm','windowDorm','windowGrey','windowGrey','windowTeal','windowBed'))
            p=f.offset(x)
            grid(p,h,3.246,z+1.806,.092,1 if i<4 else 2,1,'rhDark',m,.032,.028,.036)
            v=.448 if i>1 else .318
            f.b(u,v/2,z+1.806,.088,v,3.246,'rhWhite','Aluminium blade')
            f.b(u,v,z+1.806,.079,.059,3.221,'rhGalv','Fin tip')
            if not visible and (j==4 or r.random()<.166):
                h2=1.719 if j!=4 else 2.56
                p.b(0,.089,z+3.388-h2*.5,h-.115,.021,h2,'rhMist','Solar blind')
                p.b(0,.116,z+3.38-h2,h-.086,.058,.026,'rhGalv','Rail')
            k+=i
    f.b(0,.156,22.156,w+.146,.323,.214,'rhWhite','Fascia')
    f.b(0,.105,22.481,w,.119,.466,'rhMist','Glass balcony')
    f.b(0,.097,22.719,w+.159,.146,.056,'lead','Head')
def corner():
    group(E+'90 Whitfield Street • the Qube')
    w=WAYS[42999373]['xy'];a,b=w[14],w[18]
    f,l=line(a,b);g,m=line(b,w[20])
    r=Random(1989)
    # Use the measured street corner to anchor the open ground and first-floor office.
    prism('The Qube • upper offices',w,7.717,22.362,'rhDark')
    prism('The Qube • office floor',w,3.957,4.218,'rhDusk')
    prism('The Qube • limestone entrance',w,-.183,.132,'stoneRim')
    prism('The Qube • upper roof',w,22.361,22.434,'lead')
    prism('The Qube • shop units',w[:15]+[(47.25,-323.954),(65.698,-323.921),(65.79,-344.25)]+w[20:],.119,7.751,'rhDark')
    f.b(12.676,-17.793,23.603,21.663,21.343,2.332,'rhSteel','Rooftop plant')
    f.b(-15.241,-16.42,23.386,20.141,17.148,2.035,'rhGalv','Lift enclosure')
    f.b(12.683,-17.811,24.893,21.794,21.475,.221,'lead','Capping')
    screens(f,l,61,r);screens(g,m,36,r)
    q,v=line(w[9],w[14]);screens(q,v,43,r,True)
    for j in range(6):
        d=(v-.456)/6;p=q.offset((j-2.5)*d)
        grid(p,d-.104,3.431,1.953,.121,4,1,'rhSteel','windowDorm')
        p.b(0,.197,3.71,d-.116,.325,.468,'rhInk','Shop fascia')
        p.b(-d/2,.166,2.038,.139,.393,4.082,'rhSteel','Pier')
        p.b(0,.186,.172,d,.399,.334,'stoneMaple','Skirting')
        for s in (-1,1):barrel(p,.105*s,.188,1.346,.069,.823)
    streetname(q,'TOTTENHAM COURT ROAD','W1',v/2-1.12,3.512,.376,2.117)
    for f_,l_,u in ((f,l,l/2-20.682),(g,m,1.416)):
        # all of Maple ends at the corner, all of Whitfield starts there
        side=f_ is f
        L=20.677 if side else 18.477
        x=(l_-L)/2*(1 if side else -1)
        F=f_.offset(x)
        grid(F,L,3.879,2.049,.09,round(L/1.513),1,'rhSteel','clearPane',.048,.039)
        F.b(0,.114,.18,L,.24,.221,'rhGalv','Kick plate')
        F.b(0,1.054,3.986,L+.141,2.128,.059,'clearPane','Glass awning')
        for j in range(round(L/1.418)+1):
            v=L*(j/round(L/1.418)-.5)
            F.b(v,1.038,4.018,.047,2.084,.075,'rhSteel','Cantilever')
        F.b(0,2.055,3.973,L,.079,.073,'rhMesh','Glass edge')
        for j in range(84):
            u=L*((j+.5)/84-.5)
            if side and abs(u+2.937)<2.316 or not side and u>-.862:continue
            p=F.offset(u,-.335,.714*(1 if j%2 else -1))
            p.b(0,0,2.077,L/84*1.383,.026,3.654,'rhMesh'if j%2 else 'rhTeal','Curtain fold')
        # Dry jointed granite and loading shutters beyond the entrance.
        a=f_.offset(-L/2 if side else L/2);d=l_-L
        for k in range(round(d/1.16)):
            x=(k+.5)*d/round(d/1.16)-d/2
            a.b(x,.096,2.063,d/round(d/1.16)-.012,.174,3.883,'rhInk'if k%6 else'rhDark','Granite')
        if side:
            a.b(-3.793,.171,1.972,5.774,.391,3.912,'ironInk','Delivery gate')
            for i in range(25):a.b(-3.787,.379,.166+i*.144,5.591,.041,.099,'rhDark','Shutter')
            plaque(a,1.321,.2,1.81,1.,.26,'CYPRESS PLACE',.083)
            for j in range(5):
                x=-d/2+1.324+j*2.311
                grid(a.offset(x),2.279,3.441,1.953,.237,1,1,'rhSteel','windowTeal')
    p=g.offset(-m/2)
    tone(p,'90',1.431,.179,2.892,1.015,'opalFlax')
    tone(p,'Whitfield',2.894,.183,3.041,.282,'opalFlax')
    tone(p,'Street',2.729,.183,2.719,.289,'opalFlax')
    for x in (10.125,11.551):barrel(p,x,.146,1.281,.066,1.239)
    for i in range(2):
        h=.136+4.095*i
        for x in (3.197,11.297):
            for y in (3.413,11.571):
                cyl('Column',p.p(x,-y,h+1.912),.237,3.839,'rhWhite',13)
        for j in range(2):
            for k in range(2):
                x=2.967+j*7.161;y=2.796+k*7.358
                for a in (-1,1):
                    p.b(x+a*1.889,-y,h+3.369,2.463,.143,.046,'opalFlax','Office strip')
                area('90 Whitfield • offices',p.p(x,-y,h+3.282),216,4.744,5.113,color=(1,.831,.63))
        for j in range(4):
            for k in range(4):
                x=1.446+j*3.719;y=1.948+k*3.643
                snap(p,'RH • desk',x,-y,h,(1.667,1.277,1.))
                monitor(p,x,-y,h+.756)
                snap(p,'RH • chair rhBottle',x,-y-.91,h)
        p.b(9.055,-15.084,h+1.794,18.161,.246,3.719,'oakMid','Core')
        p.b(14.833,-7.361,h+1.844,.17,15.211,3.728,'wallIvory','Core')
    streetname(f,'MAPLE STREET','W1',l*.5-.981,4.113,.221,1.432)
    streetname(g,'WHITFIELD STREET','W1',-m*.5+1.272,4.143,.224,1.612)
def roebuck():
    group(E+'2 Maple Street • former Roebuck')
    f,w=line((30.509,-303.953),(30.832,-297.083))
    skydeck('No 2',294886284,-.182,13.047,'stockMaple')
    for i in range(3):
        z=5.418+2.904*i
        for j in (-1,0,1):
            q=f.offset(j*1.934)
            grid(q,1.144,1.917-.244*i,z,.112,1,2,'sash',('windowBed','windowGrey','windowDorm')[(i+j)%3],.081,.049)
            reveal(q,1.144,1.917-.244*i,z,.123,'stockBaker',.091)
            q.b(0,.071,z+1.064-.119*i,1.431,.135,.258,'brickRome','Gauged brick arch')
            for k in range(12):
                x=(k-5.5)*.113;t=z+1.065-.119*i
                q.rod((x,.141,t-.122),(x*1.088,.141,t+.127),.006,'stoneMaple',4)
    for z,d,h,m in ((.473,.346,.934,'rhInk'),(3.871,.393,.79,'rhDark'),(4.231,.481,.152,'ironInk'),(3.414,.476,.078,'ironInk')):
        f.b(0,d*.5,z,w,d,h,m,'Woodwork')
    for x in (-3.191,2.883,1.309):
        f.b(x,.164,1.817,.264,.363,3.275,'rhDark','Pilaster')
        f.b(x,.201,3.286,.348,.429,.279,'rhDark','Capital')
    grid(f.offset(-.928),4.172,2.467,2.06,.223,4,1,'ironInk','windowGrey')
    grid(f.offset(2.085),1.324,2.892,1.582,.376,2,2,'rhInk','windowTeal')
    f.b(-.906,.939,3.022,4.36,1.862,.182,'rhInk','Canvas awning')
    f.b(-.906,1.858,2.921,4.394,.127,.317,'rhDark','Valance')
    lantern(f,2.111,.41,3.313)
    for i in range(2):snap(f,'RH • pub bench',-1.952+i*1.853,.791,.065)
    hopper(f.offset(-w/2+.171),12.932,4.378,.125)
    f.b(-2.738,-4.961,13.531,.642,1.593,1.025,'stockBaker','Flue')
    for k in range(3):cyl('Chimney pot',f.p(-2.738,-5.394+k*.427,14.211),.149,.428,'brickTubbs',9,.117)

def midford():
    group(E+'Maple + Midford • no. 4–8')
    w=WAYS[294886285]['xy']
    f,d=line(w[1],w[0])
    prism('No. 4–8 • floor',w,-.156,.172,'stoneRim')
    prism('No. 4–8 • upper floors',w,3.883,15.369,'rhSteel')
    prism('No. 4–8 • reception back',[(24.5,-303.958),(24.471,-327.546)]+w[2:],.162,3.904,'wallIvory')
    f.b(-.551,-10.86,16.507,15.468,5.483,2.341,'rhGalv','Plant enclosure')
    f.b(-.551,-10.86,17.708,15.662,5.771,.144,'lead','Coping')
    f.b(0,-.077,15.543,d,.407,.356,'rhGalv','Parapet')
    for k in range(7):
        x=d*((k+.5)/7-.5);q=f.offset(x)
        r=d/7
        for j in range(3):
            z=5.868+j*3.696
            grid(q,r-.332,3.253,z,.133,2,1,'rhDark',('windowDorm','windowGrey','windowGrey','windowTeal')[(k+j)%4])
            q.b(0,.229,z-1.736,r-.216,.294,.261,'rhSteel','Cill')
            q.b(0,.161,z+1.591,r-.301,.257,.249,'rhSteel','Reveal')
            if j==1 and k%3!=0:
                q.b(0,.121,z+1.038,r-.481,.022,.927,'rhMist','Blind')
                q.b(0,.154,z+.587,r-.481,.031,.038,'rhDark','Tube')
        if k!=3:
            grid(q,r-.273,3.632,2.026,.089,2,1,'rhSteel','clearPane')
            for j in range(6):
                q.b(-1.188+j*.453,-.367,2.199,.089,.178,3.118,'oakLight','Slats')
            if k%3:
                snap(q,'RH • barrel',0,-1.41,.163,(1.369,1.369,1.493))
            else:
                snap(q,'RH • desk',0,-2.117,.181,(1.496,1.375,1.))
                snap(q,'RH • chair rhCoral',0,-2.851,.183)
        else:
            grid(q,r-.274,3.691,2.03,-.633,2,1,'rhDark','clearPane')
            for h in (-1,1):barrel(q,h*.144,-.592,1.466,.084,1.416,'brass')
            q.b(0,.289,3.243,r,2.064,.279,'rhDark','Entrance canopy')
            tone(q,'MAPLE + MIDFORD',0,1.34,3.263,.182,'inkwhite')
            q.b(0,-2.686,.69,2.647,1.139,1.081,'oakMid','Reception')
            q.b(0,-2.63,1.254,2.697,1.176,.086,'stoneRim','Reception')
            q.b(0,-5.941,2.066,4.619,.151,3.486,'rhMesh','Interior lining')
            tone(q,'4   –   8',0,-5.781,2.414,.553,'sash')
        q.b(0,-2.616,3.724,1.882,.155,.063,'opalWarm','Lamp')
        if not k%2:area('Maple + Midford',q.p(0,-2.327,3.424),166,3.239,3.783,color=(1,.832,.642))
    for j in range(8):
        x=d*(j/7-.5)
        for k,h,m in ((.387,.546,'rhDark'),(.493,.331,'rhGalv'),(.612,.171,'rhDark')):
            f.b(x,k/2,9.625,h,k,11.556,m,'Shaped mullion')
        f.b(x,.057,2.129,.264,.326,4.12,'rhSteel','Column')
    for z,t,w,m in ((4.05,.46,.148,'rhSteel'),(4.137,.563,.108,'rhDark'),(15.214,.467,.146,'rhDark')):
        f.b(0,t/2,z,d+.442,t,w,m,'Drip')
    f.b(-8.073,-3.358,15.392,5.831,6.127,.114,'rhSand','Terrace')
    rail(f.offset(-8.074),5.864,15.426,1.082,-.322,'rhSteel')
def return_run(f,d,n,h=13.449,stone=False):
    # Street setting: simplified frontages indexed by length, not room-by-room reconstruction.
    for k in range(n):
        pitch=d/n
        x=pitch*(k+.5)-d/2;p=f.offset(x)
        for j in range(3):
            z=5.078+j*(h-4.54)/3
            grid(p,pitch*.64,1.8-.146*j,z,.096,2,2,'sash',('windowDorm','windowGrey','windowBed','windowTeal')[(k*3+j)%4],.056,.041)
            reveal(p,pitch*.64,1.8-.146*j,z,.137,'stoneRim' if stone else 'stockTruffle',.076)
            p.b(0,.082,z+1.024-.073*j,pitch*.71,.179,.207,'brickTubbs' if not stone else 'stoneMaple','Arch')
        if k%4==0:
            grid(p,1.342,2.323,1.381,.159,2,1,'rhDark','windowTeal')
            barfan(p,.677,.463,2.587,.144,3,'sash','windowGrey')
            for s in (-1,1):barrel(p,.096*s,.177,1.12,.084,.518)
            p.b(0,.212,.123,1.587,.596,.233,'rhTablet','Threshold')
        else:grid(p,pitch*.796,2.114,1.892,.13,2,2,'rhDark','windowGrey')
        if k%6==2:hopper(p.offset(-pitch*.468),h-.354,.18,.154)
    for z,m,b,h_ in ((3.448,'stoneRim',.438,.236),(h-.282,'stoneRim',.243,.423),(h-.046,'rhTablet',.494,.144)):
        f.b(0,.059,z,d,b,h_,m,'Cornice')
def northern():
    group(E+'Maple Street • return to Whitfield')
    w=WAYS[40916736]['xy'];f,d=line(w[28],w[27])
    prism('10 Midford Place • outline',w,-.22,12.661,'stockHouse')
    prism('Midford Place • roof',w,12.661,12.708,'lead')
    prism('Corner range',[w[27],w[28],(19.433,-343.55),(19.218,-327.439)],12.662,13.873,'stockHouse')
    prism('Whitfield Street office',[(-3.016,-343.102),(-3.091,-334.045),(19.232,-330.892),(19.431,-343.51)],12.662,16.412,'stockBaker')
    return_run(f,d,7,13.78,True)
    f.b(0,-1.053,13.823,d,.847,.733,'rhGrit','Parapet')
    f.b(0,-.833,14.272,d,1.097,.154,'stoneRim','Band')
    f.b(0,.151,3.854,d,.251,.731,'rhInk','Shop fascia')
    for k in range(7):
        x=d*((k+.5)/7-.5)
        f.b(x,.176,.491,1.924,.289,.409,'stockTruffle','Panel')
        if k%3==0:lantern(f,x,.291,3.041)
    streetname(f,'MAPLE STREET','W1',-d/2+.913,3.713,.386)
    m,L=line(w[29],w[28])
    return_run(m.offset(L/2-5.5),11.,5,13.753,True)
    streetname(m,'WHITFIELD STREET','W1',L/2-1.,3.858,.247,1.681)
    v=m.offset(L/2-22.321)
    for i in range(6):
        p=v.offset((i-2.5)*3.67)
        p.b(0,.072,8.106,3.682,.287,16.312,'stockBaker','Piers')
        for j in range(4):
            h=2.156+3.837*j
            grid(p,2.879,2.543,h,.277,3,2,'rhSteel','windowGrey' if i%3 else'windowTeal')
            reveal(p,2.885,2.543,h,.316,'stoneMaple',.116)
    v.b(0,.168,16.331,22.254,.542,.193,'lead','Coping')
    return_run(m.offset(-L/2+11.141),22.282,9,12.6)
    for a,b,n in ((w[0],w[1],1),(w[4],w[0],19),(w[-1],w[0],3)):
        k,m=line(a,b)
        if a==w[0]:continue
        if a!=w[4]:k,m=line(b,a)
        return_run(k,m,n,12.6)
    for j in range(3):
        cyl('Flue',f.p(-4.166+j*.483,-6.861,14.513),.157,1.379,'brickRome',8,.14)
    for a,b,n in ((w[6],w[8],3),(w[11],w[13],4)):
        k,m=line(a,b);return_run(k,m,n,12.595)
def build():
    roebuck();midford();northern();corner()
