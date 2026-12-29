"""Malet Place, Foster Court, the clock-tower stair and seminar 114."""
from medical_lib import *
from medical_quad import green,cycle_row
C=ZONE+'06 Foster Court / '
L=.352;F=4.944
U=Face(149.078,-2.428,-.0091)
V=Face(149.235,13.769,pi-.0091)
def sl(x,X,y,Y,z,Z,m='plasterWhite'):block('Wall',x,X,y,Y,z,Z,m)
def baykit():
    for i in range(3):
        with kit('FC • steel '+str(i)):
            f=Face(0,0)
            for k,(z,h) in enumerate(((6.907,2.561),(10.844,1.918))):
                for s in (-1,1):
                    p=f.offset(s*.756)
                    grid(p,1.366,h,z,.037,3,5 if not k else 3,'sash','clearPane' if i==2 and not k else 'windowGrey' if i!=1 or k else 'glowCurtain',.064,.018)
                    p.b(0,.073,z+.591-k*.229,1.372,.076,.068,'sash','Meeting rail')
                    p.b(.166*s,.103,z+.587-k*.233,.127,.034,.021,'metalOld','Latch')
                    p.b(-s*.009,.084,z,.032,.066,h,'sash','Glazing bar')
                f.b(0,.086,z,.133,.154,h+.04,'sash','Double post')
                reveal(f,2.906,h,z,.113,'stockFins',.162,True)
                f.b(0,.198,z-h/2-.079,3.092,.313,.1,'stoneWindow','Sill',.003)
                f.b(0,.126,z+h/2+.171,3.2,.245,.246,'stoneChalk','Dressed stone')
                if k==0:
                    f.b(0,.116,5.232,2.891,.097,.395,'stockLemon','Decorative panel')
                    for row in (0,1):
                        for j in range(17):
                            x=(j-8)*.161+.031*(2*row-1)
                            box('Diaper',f.p(x,.174,5.158+row*.157),(.085,.054,.085),'stockCreamBlack',(0,pi/4,0))
            f.b(0,.09,12.372,3.238,.154,.083,'stockCream','Brick header')
            for j in range(16):f.b((j-7.5)*.196,.146,12.445,.1,.167,.124,'stockFins','Corbel')
    for k in range(2):
        with kit('FC • stone '+str(k)):
            f=Face(0,0)
            # Street level windows have deep splayed concrete reveals.
            f.b(0,.051,2.299,4.26,.197,4.674,'stoneClay','Cast ground-floor casing')
            grid(f,2.847,2.095,2.714,.166,1,2,'wallIvory','msLinen' if k else 'windowGrey',.083,.087)
            for x in (-1.57,1.57):f.b(x,.229,2.699,.287,.263,3.267,'stoneWindow','Jamb')
            f.b(0,.229,1.531,3.017,.281,.238,'stoneChalk','Cill')
            f.b(0,.211,4.101,3.378,.32,.566,'stoneWindow','Head')
            for s in (-1,1):
                f.b(s*1.963,.216,2.676,.581,.322,3.295,'stoneWindow','Stone pier')
            f.b(0,.209,.899,4.429,.277,.654,'stoneWindow','Ashlar band')
            grid(f,1.807,.601,.362,.161,4,1,'sash','darkglass',.041,.036)
            patina(f,.861,.321,.183,.436)
    with kit('FC • yard'):
        f=Face(0,0)
        for s in (-1,1):
            grid(f.offset(.779*s),1.519,2.299,2.741,.09,2,2,'sash','windowGrey',.092,.048)
        reveal(f,3.113,2.298,2.741,.167,'stockCream',.139,True)
        f.b(0,.063,.527,3.963,.199,1.161,'stockBlue','Blue engineering brick')
        f.b(0,.197,1.073,4.163,.233,.123,'stoneClay','Base course')
        patina(f,.619,.751,.185,.628)
    with kit('FC • table'):
        f=Face(0,0)
        f.b(0,0,.752,1.432,.663,.035,'oakLight','Edge band',.003)
        f.b(0,0,.77,1.421,.652,.011,'sash','Laminate')
        for s in (-1,1):
            f.b(s*.63,0,.381,.067,.09,.711,'brushedMetal','Table base')
            f.b(s*.63,0,.043,.071,.568,.057,'brushedMetal','Sled')
            f.b(s*.63,0,.702,.051,.582,.066,'brushedMetal','Arm')
    for col in ('fabricPear','msRose'):
        with kit('FC • '+col):
            f=Face(0,0)
            f.b(0,0,.443,.431,.421,.054,col,'Fabric',.017)
            box('Moulded back',(0,.23,.69),(.429,.041,.355),'wallIvory',(-.145,0,0),.019)
            for s in (-1,1):
                for p in (-1,1):f.rod((s*.207,p*.192,.021),(s*.162,p*.166,.431),.012,'brushedMetal',7)
                f.rod((s*.174,-.198,.394),(s*.174,-.225,.601),.014,'brushedMetal')
    with kit('FC • mugs'):
        f=Face(0,0)
        for i in range(5):
            cyl('Cup',f.p((i-2)*.122,.052,.057),.041,.113,'ironInk',12,.046)
            f.rod(((i-2)*.122+.032,.052,.035),((i-2)*.122+.059,.065,.068),.007,'ironInk')
        cyl('Vacuum flask',f.p(-.442,-.054,.141),.079,.281,'brushedMetal',16,.065)
        cyl('Lid',f.p(-.442,-.054,.304),.073,.045,'ironInk',14)
        f.rod((-.485,-.061,.269),(-.573,-.061,.221),.014,'ironInk')
        f.rod((-.573,-.061,.221),(-.543,-.061,.106),.021,'ironInk')
def volume():
    group(C+'Warehouse ranges')
    # This cut leaves an open, roofed passage through the surveyed footprint.
    from shapely.geometry import Polygon,box as rect
    from shapely.ops import unary_union
    from campus_api import _prism
    p=Polygon(WAYS[27703173]['xy']).buffer(0)
    void=rect(146.929,-3,151.438,15.28)
    stair=rect(142.806,-1.879,146.966,13.137)
    lobby=rect(151.401,7.652,158.121,13.421)
    _prism('Lower warehouse',p.difference(unary_union([void,stair,lobby])),-.15,F-.297,'stockFins',0)
    _prism('First floor slab',p.difference(rect(142.868,1.181,146.794,13.12)),F-.297,F,'concreteFine',0)
    empty=rect(131.502,-2.453,146.922,13.124)
    _prism('Library storey',p.difference(empty),F,8.757,'stockLemon',0)
    _prism('Top floor',p,8.757,13.058,'stockLemon',0)
    _prism('Lead roof',p,13.06,13.188,'lead',0)
    # Recessed modern addition, inconsistent heights measured along Malet Place.
    for l,r,h in ((117.753,128.942,16.806),(128.939,145.961,16.273),(145.961,157.223,16.884),(157.207,182.637,14.486)):
        sl(l,r,-.716,9.621,13.089,h,'stockFins')
        sl(l,r,-.829,9.691,h,h+.154,'lead')
        if h>15:
            p=Face((l+r)/2,-.762)
            n=round((r-l)/1.423)
            for j in range(n):grid(p.offset((r-l)*((j+.5)/n-.5)),(r-l)/n-.199,1.62,14.837,.049,2,2,'sash','windowGrey')
            q=Face((l+r)/2,9.692,pi)
            for j in range(n):grid(q.offset((r-l)*((j+.5)/n-.5)),(r-l)/n-.199,1.4,14.797,.049,2,2,'sash','windowGrey')
    sl(118.476,128.368,13.223,28.697,13.026,16.226,'stockFins')
    plant(161.219,6.933,14.645,6.491,7.383,1.517)
    plant(176.451,5.878,14.656,5.668,6.119,1.846)
    sl(184.462,188.691,-.427,5.688,13.17,14.506,'lead')
    for j in range(12):
        x=120.69+j*5.351
        cyl('Extract flue',(x,11.199,16.519 if j<7 else 15.344),.127,1.934,'brushedMetal',9)
def tall(f,u,z,h=11.914):
    p=f.offset(u)
    g=Face(*p.p(0,0,0)[:2],p.a)
    g.b(0,.276,z,h*.048,.628,h,'stockLemon','Brick pier')
    for v in (4.734,4.874,12.679):
        g.b(0,.339,v,.788,.764,.117,'stockCream','Pier cap')
    g.b(0,.324,12.876,.747,.683,.169,'stoneWindow','Coping')
def entrance(f,north):
    q=f
    q.b(0,.211,3.28,4.23,.384,2.428,'stoneClay','Stone porch')
    q.b(0,.269,1.66,4.232,.462,3.313,'stoneWindow','Plinth')
    g=q.offset(0,.584)
    g.b(0,0,1.936,2.21,.031,2.718,'ironInk','Darkroom')
    for side in (-1,1):
        grid(g.offset(side*.511),.975,2.292,1.816,.08,1,1,'aluminiumPewter','windowGrey',.079,.051)
        barrel(g,.217*side,.121,1.672,.094,.763)
    g.b(0,.081,3.362,2.434,.159,.57,'lead','Transom')
    for i in range(4):g.b(0,.4+i*.326,.088*(4-i),2.649,.341,.172*(4-i),'stoneWindow','Steps')
    if north:
        plaque(g,0,.177,3.364,2.51,.437,'F O S T E R    C O U R T',.126,'ironInk')
        plaque(g,1.593,.054,2.391,.672,.841,'North End',.093,'msBottle','inkwhite','Malet Place')
    else:
        plaque(g,-1.587,.061,2.487,.846,.914,'South End',.116,'msBottle','inkwhite','Foster Court')
        g.b(1.849,1.217,.648,.261,2.37,1.279,'stoneWindow','Lift parapet')
        g.b(.494,2.289,.648,2.678,.221,1.279,'stoneWindow','Lift parapet')
        g.b(.617,1.233,.417,2.164,1.817,.798,'brushedMetal','Platform')
def street():
    group(C+'Malet Place')
    # Seven openings to the north, eight to the south of the covered way.
    for side,n,pitch in ((-1,7,4.304),(1,8,4.714)):
        q=U.offset(0,-.304 if side==1 else -.013)
        d=(pitch*n)
        for j in range(n):
            x=side*(2.414+pitch*(j+.5))
            g=q.offset(x)
            if side<0 and j in (1,2,3):
                # Window openings in teaching Room 114. Actual through-glass bays.
                panel(g,pitch,4.944,8.766,[(0,2.896,5.612,8.201)],.176,-.055,'stockLemon')
                snap(g,'FC • steel 2',0,.12,0)
            else:
                g.b(0,-.184,6.83,pitch,.471,3.884,'stockLemon','Soffit return')
                snap(g,'FC • steel '+str(int(j%4==1)),0,.133,0)
            if j==n-2:entrance(g,side<0)
            else:snap(g,'FC • stone '+str(j%2),0,.117,0)
            tall(q,side*(2.414+pitch*j),8.711,7.829)
            if not j%2:
                walllight(g,-1.818,.562,3.672)
                hopper(g.offset(1.841),12.74,.248,.55)
        p=q.offset(side*(2.414+d/2))
        for z,v,h,m in ((4.511,.347,.26,'stockBlue'),(4.781,.368,.192,'stoneClay'),(4.912,.252,.088,'stockCream'),(12.637,.249,.167,'stockCream'),(12.809,.349,.108,'metalOld'),(13.072,.342,.232,'stoneWindow')):
            p.b(0,.207,z,d,v,h,m,'Course')
        p.b(0,.047,4.841,d,.215,.268,'stockFins','Bed')
    # The former delivery passage, with chocolate faience and terracotta corbels.
    for s in (-1,1):
        p=U.offset(s*2.512)
        p.b(0,.267,2.257,.706,.812,4.514,'stockBlue','Glazed brick pier')
        p.b(0,.362,.462,.806,.946,.931,'stockCoal','Dark plinth')
        p.b(0,.364,4.489,.873,.981,.198,'stoneWindow','Head')
        p.b(0,.299,4.658,.933,1.016,.148,'stockCream','Head plate')
        p.b(0,.153,5.002,.624,.638,.851,'stockLemon','Pilaster')
        for j in range(7):
            frac=j/6
            p.b(-s*(.369+frac*.253),.244,3.754+j*.094,.108+.33*frac,.529,.108,'stockRust','Moulded corbel')
        boss(p,0,.698,3.489,.249,.051,'gScarlet',23);boss(p,0,.707,3.489,.213,.042,'sash',23)
        tone(p,'3.4 m',0,.714,3.493,.104,'ironInk')
        cyl('Bollard',p.p(-s*.459,.815,.178),.11,.324,'granite',10,.088)
    U.b(0,.018,4.502,4.506,.68,.286,'stockRust','Beam')
    U.b(0,.117,4.826,5.133,.981,.317,'stoneWindow','Head')
    grid(U,4.063,7.093,8.786,.141,9,7,'sash','windowGrey',.096,.031)
    relief(U,0,.156,8.786,4.352,7.334,'stoneWindow',.175,.341)
    U.b(0,.129,12.745,5.341,.481,.337,'stockFins','Cornice')
    for s in (-1,1):tall(U,2.404*s,8.763,7.928)
    plaque(U,0,.604,4.664,2.447,.293,'F O S T E R   C O U R T',.128,'ironInk','inkwhite')
    # Street seating and bicycle parking, set against the building edge.
    for j,x in enumerate((-24.02,-15.383,-10.997,-6.162,6.021,11.878,22.241,33.969)):
        g=U.offset(x,.761 if x<0 else .534)
        g.b(0,0,.206,2.19,.546,.334,'ironInk','Plinth')
        for i in range(7):g.b(0,-.21+i*.076,.411,2.201,.067,.051,'oakBoardD','Slat',.006)
        snap(g,'SQ • planter',1.747,.01,.049,.686)
    for x in (-20.666,17.071):
        f=U.offset(x,1.134,pi/2)
        snap(f,'SQ • rack',0,0,.021)
        snap(f,'SQ • bicycle'+str(int(x<0)),0,.118,.046)
    # The visible end by the physiology arch.
    q=Face(112.471,-1.884)
    for j in (0,1):
        g=q.offset((j-.5)*3.668)
        snap(g,'FC • steel '+str(j),0,.096,0)
        snap(g,'FC • stone 0',0,.001,0)
    for z in (4.33,4.598,12.932):q.b(0,.17,z,7.243,.381,.221,'stoneWindow','Course')
    plaque(q,.691,.43,1.797,1.531,.513,'F O S T E R',.119,'stoneWindow','soot','C O U R T')
def clock():
    group(C+'1937 clock and lantern')
    p=V.offset(0,.091)
    grid(p,4.008,7.377,8.714,.033,11,7,'sash','windowGrey',.106,.029)
    for h in (5.097,8.354,12.466):p.b(0,.098,h,4.519,.299,.123,'sash','Transom')
    for s in (-1,1):
        p.b(s*2.169,.084,8.751,.193,.275,7.535,'sash','Mullion')
        p.b(s*2.534,.077,8.761,.572,.748,8.139,'stockLemon','Pier')
    for z,w,d,h,m in ((4.484,5.016,.761,.208,'stockRust'),(4.741,5.538,.81,.307,'stoneWindow'),(12.741,5.499,.648,.438,'stockFins'),(13.038,5.57,.981,.158,'stoneChalk')):
        p.b(0,.182,z,w,d,h,m,'Cornice')
    p.b(0,-1.633,14.949,3.886,4.226,3.777,'stoneChalk','Clock chamber')
    for s in (-1,1):
        g=p.offset(1.949*s,-1.653,s*pi/2)
        grid(g,2.644,2.441,14.893,.076,4,5,'sash','windowGrey',.098,.034)
        for x in (1.639,-1.639):g.b(x,.077,14.895,.225,.294,3.057,'stoneWindow','Frame')
    for s in (-1,1):
        p.b(1.602*s,.509,14.873,.269,.169,3.042,'stoneWindow','Frame')
        p.b(1.602*s,.573,16.336,.433,.296,.246,'stoneChalk','Capital')
    p.b(0,.519,14.763,2.756,.147,2.781,'gOxford','Enamel clock')
    relief(p,0,.614,14.763,2.879,2.901,'stoneWindow',.093,.103)
    for z in (16.449,16.64,16.827):
        p.b(0,-1.668,z,4.312+.752*(z-16.449),4.739,.173,'stoneWindow','Cornice')
    # 10:08. Applied gilt Roman numerals, minute diamonds and hands.
    ring(p,0,.633,14.752,1.279,.021,'gIvory',58)
    ring(p,0,.638,14.752,.869,.014,'gIvory',52)
    for j in range(60):
        a=j*tau/60
        p.rod((1.211*sin(a),.641,14.752+1.211*cos(a)),(1.268*sin(a),.641,14.752+1.268*cos(a)),.012 if j%5 else .028,'gSpine')
    for i,s in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')):
        a=tau*i/12
        tone(p,s,1.052*sin(a),.659,14.752+1.052*cos(a),.207,'gIvory')
    for a,r in ((-.976,.775),(.838,1.143)):
        p.rod((-.189*sin(a),.709,14.752-.189*cos(a)),(r*sin(a),.709,14.752+r*cos(a)),.041,'gSun',8,.015)
    boss(p,0,.751,14.752,.107,.071,'brass')
    p.b(-4.203,2.168,8.752,3.054,3.128,17.746,'stockFins','Brick lift shaft')
    for z in (4.37,13.563,17.649):p.b(-4.206,2.168,z,3.298,3.316,.188,'stoneWindow','Lift shaft cap')
    p.b(-4.201,2.167,17.898,3.449,3.43,.262,'stoneChalk','Parapet')
def courtyard():
    group(C+'Foster Quad')
    for s,i0,i1,d in ((1,0,4,4.433),(-1,0,6,4.711)):
        for j in range(i0,i1):
            u=(2.437+d*(j+.5))*s
            g=V.offset(u,.918)
            tall(g,-s*d/2,6.636,12.431)
            snap(g,'FC • steel '+str(j%2),0,.169,0)
            snap(g,'FC • yard',0,.191,0)
            if s>0 and j in (1,2):g.b(0,.078,6.831,d,.393,4.18,'stockArlesey','Casing')
            if not j%2:hopper(g.offset(-1.79),12.767,.082,.457)
            for z in (4.588,12.681,12.889):g.b(0,.227,z,d,.408,.121,'stoneChalk','String')
    p=Face(128.633,21.869,pi/2)
    for i in range(3):
        q=p.offset((i-1)*4.692)
        tall(q,-2.314,6.441,12.698)
        snap(q,'FC • steel '+str(int(i==1)),0,.166,0)
        snap(q,'FC • yard',0,.174,0)
    # The silver birch memorial ring, cycle shelter and cast lamps.
    green(139.912,21.376,1.177,10201,True)
    for i in range(22):
        a=tau*i/22
        box('J K • memorial seat',(139.912+1.331*cos(a),21.376+1.331*sin(a),.48),(.419,.359,.072),'oakBoardC',a,.006)
        if i%3==0:box('Bearer',(139.912+1.331*cos(a),21.376+1.331*sin(a),.224),(.291,.082,.448),'iron',a)
    cycle_row(Face(166.318,16.328,pi),12)
    for i in range(4):
        p=Face(134.557+i*10.901,19.376-i*.691)
        p.rod((-5.04,-2.642,6.019),(5.854,2.129,5.813),.009,'ironInk',5)
        p.rod((.237,-.333,5.913),(.237,-.333,4.833),.018,'ironInk',6)
        cyl('Lamp',p.p(.237,-.333,4.864),.231,.201,'aluminiumPewter',12,.068)
        cyl('Lens',p.p(.237,-.333,4.762),.214,.027,'opalWarm',12)
    for i,x in enumerate((133.981,143.874,158.42)):
        put('SQ • planter',x,15.854,.072,0,1.153)
    sl(119.6,185.1,12.504,34.671,-.111,.039,'sidewalk')
    for j in range(35):box('Expansion joint',(128.964+j*1.467,22.138,.042),(.008,14.062,.006),'stoneDamp')
def lower():
    group(C+'Covered way')
    # Slightly pitched grey setts from the old delivery lane.
    sl(146.69,151.639,-2.74,14.772,-.096,.037,'granite')
    for j in range(35):
        y=-2.447+j*.483
        box('Drain course',(149.18,y,.04),(4.419,.014,.007),'lead')
        for k in range(7):
            x=147.14+.267*(j%2)+k*.579
            box('Sett joint',(x,y-.241,.041),(.009,.456,.008),'stoneDamp')
    for i in range(5):
        u=.107+i*3.069
        p=Face(149.211,u)
        p.b(0,0,4.472,4.412,.211,.284,'plasterWhite','Cross beam')
        p.b(0,.018,4.321,1.014,.228,.069,'opalGlow','Batten')
        area('Foster Court • covered way',p.p(0,0,4.217),77,.913,.366,color=(1,.901,.782))
    for s in (-1,1):
        q=Face(149.171+s*2.151,5.829,-s*pi/2)
        u=-s*5.737
        panel(q,15.981,.033,4.621,[(u,1.835,.039,2.917)],.169,-.059,'plasterWhite')
        for k in (-1,1):
            d=7.991-k*u-.912
            if d>0:q.b(u+k*(d+1.83)/2,.081,.452,d,.088,.782,'stockBlue','Plinth')
        if s<0:
            for j in range(3):
                p=q.offset(-6.944+j*2.243)
                p.b(0,.031,2.171,1.543,.031,2.168,'concreteFine','Surround')
                grid(p,1.328,1.939,2.135,.095,3,4,'ironInk','windowGrey')
        else:
            plaque_board(q,.549,.064,1.873,1.367,1.321)
            for i in range(3):
                p=q.offset(-1.086+i*1.287)
                p.b(0,.061,3.498,1.148,.029,.307,'msBottle','Wayfinding')
                tone(p,('Foster Court','North End','South End')[i],0,.079,3.487,.113,'inkwhite')
        p=q.offset(u,.002)
        p.b(0,.025,2.783,1.869,.176,.282,'concreteFine','Lintel')
        for j in (-1,1):
            g=p.offset(j*1.374)
            grid(g,.832,1.629,1.763,.105,1,1,'brushedMetal','windowGrey',.071)
            g.b(0,.163,.944,.968,.224,.068,'ironInk','Shelf')
            walllight(g,0,.091,2.743)
        if s<0:
            # Two exterior steps. The entrance door opens towards the stair hall.
            p.b(0,.378,.108,2.104,.427,.192,'stoneWindow','Stone tread')
            p.b(0,.067,.196,1.929,.319,.319,'step','Stone tread')
            glazed(p.offset(0,-.159),1.667,2.243,L,True,'aluminiumPewter')
            plaque(p,1.366,.164,1.382,.742,.444,'FOSTER COURT',.075,'stoneWindow','stoneDamp','1937')
        else:
            glazed(p.offset(0,-.153),1.608,2.493,.045,False,'aluminiumPewter')
            sl(151.37,158.17,7.632,13.393,.011,.044,'terrazzo')
            for j in range(5):sl(153.094+j*.313,153.41+j*.313,10.511,12.921,.048,.198+j*.165,'terrazzo')
            sl(154.571,158.058,7.673,13.399,.021,.85,'terrazzo')
            q=Face(157.911,11.568,-pi/2)
            q.b(0,.032,1.992,1.866,.068,2.378,'msCard','Lift door')
            q.b(.009,.076,1.992,.015,.076,2.384,'ironInk','Joint')
            q.b(0,.043,3.371,1.91,.067,.296,'msBottle','Lift indicator')
            tone(q,'Foster Court',0,.082,3.37,.126,'inkwhite')
            area('Foster Court • lift lobby',(154.057,11.447,4.056),61,1.742)
    # Brick shoulders preserve the surveyed edges at the courtyard end.
    sl(146.757,147.053,12.671,13.937,.037,4.54,'stockLemon')
    sl(151.29,151.612,12.77,13.923,.037,4.533,'stockLemon')
    p=Face(149.24,13.796,pi)
    for j in range(4):p.b(0,.057,4.105+.067*j,4.476,.459,.065,'stockRust','Header')
    p.b(0,-.074,4.417,4.718,.661,.093,'stockCream','Lintel')
def steps():
    group(C+'Terrazzo stair')
    import medical_inside as ins
    # A broad terrazzo flight, divided by double handrails. The north
    # staircase blocks are kept well clear of the street-side route.
    sl(142.82,146.947,10.578,13.106,.044,L,'terrazzo')
    sl(142.823,146.824,1.091,1.935,F-.221,F,'terrazzo')
    sl(142.821,142.992,1.142,13.172,L,8.888)
    sl(146.712,146.918,1.153,10.385,L,8.889)
    sl(142.944,146.898,13.039,13.229,L,8.724)
    sl(142.773,146.783,-1.962,-1.819,F,8.814)
    for i,z in enumerate((3.406,6.796)):
        x=142.928 if not i else 146.856
        q=Face(x,6.201,pi/2 if not i else -pi/2)
        for j in range(3):grid(q.offset((j-1)*2.981),2.714,1.958,z,.09,3,4,'sash','msPale')
    # Just above the first floor, inside the clock range.
    p=Face(144.893,-1.749,pi)
    grid(p,2.826,2.376,6.848,.074,4,5,'wallIvory','clearPane')
    reveal(p,2.823,2.376,6.848,.112)
    area('Foster • steel light',(144.831,-1.367,6.803),133,2.318,1.761,(144.812,2.641,F+.41),(.854,.948,1))
    zz=(L+F)/2
    def half(y,Y,z,Z):
        n=14
        for j in range(n):
            a=y+(Y-y)*(j+.5)/n
            h=z+(Z-z)*(j+1)/n
            box('Riser',(144.831,a,(h+.024)/2),(3.765,(y-Y)/n+.005,h-.024),'terrazzo')
            box('Tread',(144.831,a+.009,h-.023),(3.763,(y-Y)/n+.03,.043),'terrazzo',bevel=.004)
            box('Nosings',(144.831,a+(y-Y)/(2*n)-.021,h+.002),(3.733,.047,.006),'ironInk')
        for x in (143.111,144.747,144.928,146.514):
            beam('Stainless rail',(x,y,z+.969),(x,Y,Z+.969),.024,'brushedMetal',8)
            for j in (0,4,8,12):
                a=y+(Y-y)*(j+.5)/n
                h=z+(Z-z)*(j+.5)/n
                cyl('Newel',(x,a,h+.492),.016,.951,'brushedMetal',8)
        for j in range(3):
            a=(j+.517)/3
            y0=y+a*(Y-y)
            box('Step light',(146.688,y0,z+(Z-z)*a+.27),(.02,.177,.068),'opalGlow')
    half(10.59,6.689,L,zz)
    sl(142.944,146.722,5.816,6.711,.024,zz,'terrazzo')
    for x in (143.111,144.747,144.928,146.514):
        beam('Landing rail',(x,6.688,zz+.971),(x,5.814,zz+.971),.024,'brushedMetal',9)
    half(5.814,1.917,zz,F)
    p=Face(144.842,13.023)
    plaque_board(p,.712,.041,1.751,.756,.845)
    sl(142.745,146.933,1.792,13.145,8.681,8.765)
    for y in (2.227,5.548,8.887,11.724):
        box('Light track',(144.894,y,8.593),(2.981,.188,.082),'opalGlow')
        area('Foster Court • stair pendants',(144.823,y,8.497),135,2.456,.423,color=(1,.931,.869))
    area('Covered entrance • stair',(145.57,11.746,4.204),119,1.67,1.151)
    # A frosted stair side-light under the canopy, opaque inside and glazed out.
    for j in range(3):walllight(Face(146.679,6.247,-pi/2),(j-1)*3.031,.115,7.729)
    return [at(149.167,9.265),at(149.039,10.729),at(148.649,11.352),at(148.109,11.551),at(147.633,11.561,.046),at(146.918,11.554,L),at(146.111,11.568,L),at(145.779,11.441,L),at(145.655,11.011,L),at(145.668,10.588,L),at(145.668,6.69,zz),at(145.668,5.819,zz),at(145.668,1.919,F),at(145.663,.583,F),at(145.364,.218,F),at(144.623,.076,F),at(143.149,.086,F)]
def room():
    from medical_halls import projector,whiteboard,lecture_lamp
    group(C+'Classroom 114')
    # A wall of operable panels, square columns and two window bays.
    sl(131.379,141.834,5.561,5.735,F,8.894)
    sl(131.416,131.617,-2.274,5.674,F,8.787)
    sl(131.442,141.752,-2.319,-2.134,F,5.634)
    sl(131.442,141.752,-2.316,-2.134,8.201,8.773)
    sl(131.423,141.84,-2.358,5.674,F-.036,F+.02,'carpetGrey')
    p=Face(141.784,1.694,pi/2)
    panel(p,7.798,F,8.777,[(-1.473,.974,F,F+2.185)],.121,-.05,'plasterWhite')
    f=p.offset(-1.473)
    for s in (-1,1):
        f.b(.511*s,.031,F+1.11,.081,.149,2.242,'oakMid','Door frame')
    f.b(0,.043,F+2.191,1.105,.168,.086,'oakMid','Head')
    g=f.offset(.479,-.047,-pi/2)
    g.b(-.482,0,F+1.073,.947,.057,2.128,'oakLight','Door slab')
    for z,h in ((.656,.544),(1.619,.754)):grid(g.offset(-.629),.214,h,F+z,.044,1,1,'oakDark','msPale',.031,.023)
    plaque(f,.919,.056,F+1.564,.624,.298,'Room 114',.083,'msCard','inkwhite','Foster Court')
    f.b(.899,.081,F+1.277,.157,.074,.118,'gSun','Information')
    # Carpeted side lobby and a white corridor return.
    sl(141.738,142.868,4.813,5.061,F,8.732)
    p=Face(141.858,1.876,pi/2)
    plaque_board(p,.564,.073,F+1.689,.814,.794)
    sl(141.711,143.107,-1.983,-1.831,F,8.743)
    sl(146.618,146.743,-1.822,1.931,F,8.433)
    plaque_board(Face(146.622,.358,-pi/2),0,.081,6.58,1.22,.879)
    sl(141.708,146.736,-1.87,1.882,8.372,8.521)
    sl(131.442,141.802,-2.206,5.772,8.332,8.521)
    for x in (133.676,136.893,140.158):
        sl(x-.152,x+.152,2.871,3.236,F,8.363)
    p=Face(136.669,5.472)
    for j in range(9):
        q=p.offset((j-4)*1.079)
        q.b(0,.003,F+1.711,1.07,.072,3.384,'engBirch','Operable panel')
        q.b(-.526,.052,F+1.694,.019,.027,3.328,'oakDark','Edge seal')
    for x in (-2.763,.924):
        p.b(x,.053,F+1.856,.227,.022,.339,'sash','Notice')
        p.b(x,.067,F+1.972,.212,.014,.044,'engMustard','Header')
    q=Face(131.648,1.571,pi/2)
    whiteboard(q.offset(-1.779,.056),2.324,F+1.667,1.743)
    q.b(1.357,.075,F+1.75,3.027,.104,1.931,'iron','Screen')
    q.b(1.356,.141,F+1.757,2.914,.036,1.824,'sash','Screen fabric')
    projector(135.933,1.35,8.289)
    for i in range(4):
        for j in range(3):
            x=133.278+1.878*i;y=-.597+j*2.318
            lecture_lamp(x,y,8.278,.461,.558)
    for x in (134.476,138.904):
        area('Room 114 • grid',(x,1.711,8.211),191,3.474,4.436,color=(.939,.96,1))
    area('Room 114 • windows',(136.145,-1.637,7.294),259,5.937,1.811,(136.594,1.204,5.754),(.842,.931,1))
    area('Foster • lobby',(142.724,.102,7.991),74,1.45)
    for i,x in enumerate((134.909,137.584,139.951)):
        for j,y in enumerate((-.911,1.883,4.163)):
            put('FC • table',x,y,F+.021)
            for s in (-1,1):put('FC • '+('msRose' if not (i*3+j+s)%4 else 'fabricPear'),x+.352*s,y+.557,F+.021)
    put('FC • table',132.774,2.832,F+.068,pi/2)
    put('FC • mugs',132.754,2.839,F+.849,pi/2)

    # The façade is glazed through the two primary modules.
    for x in (135.946,140.173):
        q=Face(x,-2.133,pi)
        grid(q,2.936,2.544,6.914,.03,6,5,'wallIvory','clearPane',.083,.021)
        q.b(0,.133,5.603,3.072,.342,.116,'sash','Sill')
    for x in (133.79,138.033):
        sl(x-.614,x+.614,-2.313,-2.103,5.599,8.231)
    # Narrow strip at the terminal bay.
    sl(131.519,133.248,-2.311,-2.138,5.599,8.231)
    return [at(142.094,.206,F),at(141.085,.228,F),at(138.598,.349,F),at(135.127,.286,F),at(133.338,.246,F)]
def routes():
    import campus_api
    a=steps();b=room()
    gate=[at(143.497,-7.264),at(147.264,-7.205),at(148.694,-6.637),at(149.106,-5.137),at(149.231,-2.513),at(149.223,4.139)]
    route('Foster Court • Malet Place through to the clock',gate+[at(149.233,12.531),at(149.444,17.593),at(150.226,20.991),at(151.576,22.472)])
    route('Foster Court • covered way to seminar 114',gate+a+b)
    from medical_lib import at as p
    tunnel=campus_api.ROUTES.get('South Quadrangle • through the barrel vault to Malet Place')
    if tunnel:
        q=[p(78.181,-68.571),p(78.187,-66.435),p(78.186,-63.194),p(78.181,-31.276),p(78.184,-28.166),p(77.958,-27.471),p(77.299,-27.131),p(75.914,-27.117),p(74.914,-26.994),p(74.178,-26.382),p(73.617,-25.107),p(73.511,-20.211),p(73.489,-11.555),p(73.819,-9.271),p(74.973,-7.95)]
        route('Gower Street • South Gate to Foster Court 114',q+tunnel+[p(133.244,-6.413),p(139.093,-7.015)]+gate+a+b)
    camera(583,'Foster Court • Malet Place from the south',(166.142,-6.576,1.529),(149.125,-2.13,3.471),23)
    camera(584,'Foster Court • delivery entrance',(145.664,-7.337,1.549),(149.089,-1.59,2.672),20)
    camera(585,'Foster Court • former Shoolbreds courtyard',(142.623,26.881,2.112),(149.852,14.518,6.924),16.1)
    camera(586,'Foster Court • the 1937 clock',(144.329,25.762,9.067),(149.407,14.315,13.387),37)
    camera(587,'Foster Court • memorial birch',(158.384,19.398,1.647),(140.025,20.457,3.216),24)
    camera(588,'Foster Court • terrazzo stair',(145.56,12.312,1.936),(144.927,4.061,4.621),19)
    camera(589,'Foster Court • seminar 114',(141.246,-1.197,6.493),(135.494,2.178,6.114),19)
    camera(590,'Foster Court • cluster tables',(132.349,1.766,6.385),(136.875,3.201,6.157),18.4)
    camera(591,'Malet Place • campus route',(134.467,-6.501,1.617),(149.856,-2.421,4.253),22)
def build():
    baykit();volume();street();clock();courtyard();lower();routes()
