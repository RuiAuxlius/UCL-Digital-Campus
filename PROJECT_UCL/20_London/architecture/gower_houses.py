"""Two Gower Street terraces and the 1938–39 College Hall offices.
Window groups follow the National Heritage List and contemporary street photographs.
Basement areas are dark grates on the public pavement level. Only the bookshop is open.
"""
from gower_shared import *
from campus_api import camera,route
from shapely.geometry import Polygon
R=Random(1789)
hotels={83:'AROSFA HOTEL',77:'ARRAN HOTEL',75:'HOTEL CAVENDISH',71:'REGENCY HOUSE',69:'GARTH HOTEL',67:'RIDGEMOUNT HOTEL',63:'JESMOND HOTEL'}
lit=['darkglass','glass','windowGrey','windowAmber','glowLibrary','glowCurtain']
def pane():return R.choices(lit,[26,27,28,7,6,6])[0]
def details():
    with prototype('Gower • Georgian guard'):
        f=Face(0,0)
        for h in (.048,.615,.689):f.b(0,0,h,1.219,.041,.031,'iron','Guard')
        for i in range(9):
            x=(i-4)*.146
            f.rod((x,0,.032),(x,0,.671),.012,'iron',5)
            if i<8:
                f.rod((x,0,.057),(x+.144,0,.589),.008,'iron',4)
                f.rod((x+.144,0,.057),(x,0,.589),.008,'iron',4)
    with prototype('Gower • spike'):
        cyl('Picket',(0,0,.583),.016,1.147,'iron',6)
        cyl('Spear',(0,0,1.179),.036,.149,'iron',5,.001)
        cyl('Collar',(0,0,1.09),.031,.046,'iron',6)
    with prototype('Gower • urn'):
        for z,r,h,t in [(.611,.032,1.211,.032),(1.148,.067,.065,.065),(1.23,.04,.09,.073),(1.29,.077,.053,.065),(1.344,.041,.071,.006)]:
            cyl('Urn finial',(0,0,z),r,h,'iron',7,t)
    with prototype('Gower • sash'):
        f=Face(0,0)
        for s in (-1,1):
            f.b(s*.542,-.123,1.084,.067,.097,2.162,'sash','Rebated jamb')
            f.b(s*.507,-.077,1.068,.023,.039,2.084,'wallIvory','Parting bead')
            f.b(0,-.122,1.084+s*1.044,1.143,.113,.069,'sash','Sash edge')
        f.b(0,-.089,1.088,1.098,.091,.056,'sash','Meeting rail')
        f.b(0,-.076,1.13,.086,.019,.028,'brass','Sash lock')
        f.b(0,-.036,-.057,1.314,.367,.114,'stoneLime','Cill')
        f.b(0,.122,-.013,1.327,.088,.065,'trim','Drip')
    with prototype('Gower • glazing bars'):
        f=Face(0,0)
        for s in (-1,1):
            f.b(s*.175,-.119,1.074,.023,.039,2.107,'sash','Glazing bar')
            for j in (1,2):f.b(0,-.122,1.086+s*.355*j,1.091,.036,.023,'sash','Glazing bar')
    with prototype('Gower • runner'):
        f=Face(0,0)
        for k in range(11):
            a=pi*(k+.5)/11
            f.rod((.101*cos(a),0,.103*sin(a)),(.644*cos(a),0,.641*sin(a)),.012,'iron',4)
        arch(f,0,0,0,.097,.099,.019,.04,'iron',11)
        arch(f,0,0,0,.475,.481,.017,.043,'iron',11)
    with prototype('Gower • flower box'):
        f=Face(0,0)
        f.b(0,0,.107,1.176,.241,.191,'ironInk','Window box')
        f.b(0,0,.196,1.264,.291,.045,'iron','Box cap')
        for i in range(18):
            x=(i%9-4)*.122;t=.094*(2*(i//9)-1)
            h=R.uniform(.195,.347)
            sphere('Leaf cluster',f.p(x,t,h),(.12,.111,.108),R.choice(['leaf1','leaf2','leaf3']),6,4)
            for j in range(3):sphere('Blossom',f.p(x+R.uniform(-.068,.068),t+.063,h+.079+j*.016),.039,R.choice(['gRose','gScarlet','gCarnation','inkwhite']),5,3)
    with prototype('Gower • chimneypiece'):
        f=Face(0,0)
        f.b(0,0,.147,.629,2.294,2.981,'stockHearth','Shared stack')
        for z,w,d,h,m in [(1.22,.697,2.358,.157,'stockAsh'),(1.483,.736,2.402,.206,'stockSoot'),(1.65,.767,2.448,.113,'stoneDamp')]:f.b(0,0,z,w,d,h,m,'Corbelling')
        for k in range(6):
            y=(k-2.5)*.369
            h=R.uniform(.386,.619);m=R.choice(['terracotta','brickBaked','stockHearth'])
            for z,r,l,t in ((1.745,.168,.136,.13),(1.79+h/2,.127,h,.112),(1.789+h,.139,.069,.136)):
                cyl('Clay pot',(0,y,z),r,l,m,9,t)
            cyl('Flue',(0,y,1.827+h),.109,.004,'black',9)
    with prototype('Gower • dormer'):
        f=Face(0,0)
        f.b(0,-.37,.671,1.611,1.186,1.314,'slate','Dormer box')
        f.b(0,-.237,1.349,1.79,1.426,.126,'lead','Lead roof')
        f.b(0,.241,.698,1.358,.052,1.089,'darkglass','Attic sash')
        for i in (-1,0,1):
            f.b(i*.689,.284,.693,.076,.101,1.164,'sash','Casement')
            if i:f.b(i*.349,.285,.698,.024,.061,1.092,'sash','Glazing')
        for z in (.113,.666,1.267):f.b(0,.287,z,1.507,.119,.059,'sash','Rail')
    with prototype('Gower • aerial'):
        f=Face(0,0)
        f.rod((0,0,0),(0,0,2.274),.019,'steel')
        f.rod((-.718,0,2.103),(.485,0,2.103),.014,'steel')
        for i in range(7):f.rod((-.681+i*.181,-.241,2.113),(-.681+i*.181,.24,2.113),.012,'lead')
    with prototype('Gower • area grille'):
        f=Face(0,0)
        f.b(0,0,.011,1,.933,.018,'shadow','Area well')
        for j in range(11):f.b((j-5)*.096,0,.028,.011,.929,.019,'iron','Grate')
        for j in range(4):f.b(0,(j-1.5)*.296,.032,1.028,.022,.022,'lead','Grate')
def rail(f,w,z=.051,h=1.135):
    if w<.051:return
    for k in (.071,.748,.899):
        f.b(0,0,z+h*k,w,.048,.035,'iron','Area rail')
    n=round(w/.133)
    for j in range(n+1):
        key='urn' if j%9==0 or j==n else 'spike'
        repeat(f,key,w*(j/max(1,n)-.5),0,z,(1,1,h*.819))
def balustrade(f,width,level,return_w=.173):
    f.b(0,return_w/2,level-.036,width+.04,return_w+.074,.085,'lead','Balcony bed')
    count=max(round(width/1.219),1)
    for i in range(count):
        repeat(f,'Georgian guard',width*((i+.5)/count-.5),return_w,level,(width/count/1.218,1,1))
    for s in (-1,1):
        f.rod((s*width/2,.013,level+.691),(s*width/2,return_w,level+.691),.02,'iron')
def panel(f,u,w,z0,z1,m):
    if w<.001 or z1-z0<.001:return
    f.b(u,-.151,(z1+z0)/2,w,.302,z1-z0,m,'Front masonry')
    if m in ('stoneLime','sash','trim') and z1<4.98:
        for j in range(1,10):
            z=.425*j
            if z0+.007<z<z1-.007:f.b(u,.006,z,w,.017,.015,'stoneStreak','Rustication joint')
def sash(f,z,w,h,no,level,arched=False):
    sx=w/1.151;sz=h/2.171;gl=pane()
    f.b(0,-.188,z+h*.5,w-.013,.042,h,gl,'Recessed glazing')
    repeat(f,'sash',z=z,scale=(sx,1,sz))
    multi=no>=115 or no in (74,76,78,80,91,75,69,65,67,83,63,61)
    if multi:repeat(f,'glazing bars',z=z,scale=(sx,1,sz))
    elif R.random()>.49:f.b(0,-.112,z+h*.5,.026,.043,h,'sash','Centre bar')
    if R.random()<.46:
        q=R.uniform(.092,.525)*h
        f.b(0,-.154,z+h-q/2,w-.111,.014,q,R.choice(['stoneStreak','gEnamel','wallIvory','gDusk','gIvory']),'Roller blind')
        f.b(0,-.147,z+h-q,w-.116,.015,.026,'oakCoffee','Blind hem')
    elif R.random()<.61:
        v=R.choice(['gIvory','stoneDoll','gDusk','gRose','stoneStreak'])
        for s in (-1,1):
            for j in range(R.randint(3,6)):f.b(s*(w*.453-.036*j),-.149-(j%2)*.012,z+h*.5,.037,.014,h-.079,v if j%2 else 'stoneDoll','Curtain pleat')
    if not arched and no not in (107,109,111,113):
        r='brickBaked' if no in (115,119,121,123) else 'stockSoot'
        f.poly([(-w/2,z+h),(w/2,z+h),(w*.623,z+h+.194),(-w*.623,z+h+.194)],-.045,.009,r,'Gauged brick lintel')
        for j in range(10):
            x=(j/9-.5)*w
            f.rod((x,.013,z+h),(1.246*x,.013,z+h+.197),.005,'stoneDoll',4)
    if level==1 and (no in (87,115,117,74,76,78,80) or no<86 and no%2):
        balustrade(f,w+.081,z,.281 if no==115 else .126)
    if level<2 and (no in (74,76,78,80,91,105) or no<86 and no%2):
        for s in (-1,1):
            x=s*w*.365
            f.poly([(x-.071,z-.112),(x+.071,z-.112),(x+.052,z-.295),(x-.052,z-.295)],.019,.133,'stoneDoll','Sill console')
    if level==0 and no in (63,67,69,71,75,77,81,83,89,103,105):
        repeat(f,'flower box',0,.152,z+.012,(sx,1,.947))
    if level==1 and no==105:
        for s in (-1,1):f.rod((s*(w*.5+.124),.088,z+h+.167),(0,.088,z+h+.574),.053,'trim',6)
        f.b(0,.087,z+h+.092,w+.266,.179,.099,'trim','Pediment')
def entrance(f,no,hot):
    base=.482 if no%2 or no==78 else .411
    panel(f,0,1.826,.014,base,'stoneDoll')
    color='gRoyal' if no in (74,78,80) else R.choice(['gOxford','ironInk','gFern','black','oakEspresso'])
    h=2.241;z=base+h
    f.b(0,-.262,base+h*.5,1.536,.065,h,color,'Painted door',.007)
    for s in (-1,1):
        for k,(b,a) in enumerate(((.152,.618),(.86,.233),(1.202,.856))):
            u=s*.293
            m='darkglass' if hot and k==2 else color
            f.b(u,-.213,base+b+a*.5,.49,.051,a,m,'Recessed panel',.01)
            for j in (-1,1):
                f.b(u+j*.245,-.183,base+b+a*.5,.03,.045,a+.02,color,'Panel moulding',.005)
                f.b(u,-.181,base+b+a*.5+j*a*.5,.51,.045,.03,color,'Panel moulding',.005)
    f.b(0,-.133,base+.94,.341,.064,.082,'brass','Letter slot',.009)
    boss(f,.393,-.098,base+1.087,.039,.108,'brass',10)
    ring(f,0,-.133,base+1.555,.084,.015,'brass',11)
    boss(f,0,-.124,base+1.631,.052,.102,'brass',8)
    text(f,str(no),0,-.149,base+1.942,.125,'gold','House number')
    for s in (-1,1):
        if no in (74,99,101,103,119,121):
            cyl('Doric column',f.p(s*.774,.041,base+h*.5),.141,h,'trim',12,.117)
            for z0 in (base+.076,z-.113):f.b(s*.774,.024,z0,.337,.357,.139,'stoneLime','Capital')
        else:
            f.b(s*.761,-.097,base+h*.5,.186,.326,h,'sash','Lining')
            f.b(s*.756,.081,base+h*.5,.103,.052,h-.312,'stoneLime','Pilaster')
            for z0 in (base+.079,z-.151):f.b(s*.757,.031,z0,.259,.252,.123,'trim','Order')
    fan_r=.657
    fan_h=.462 if no in (65,67,73,81,85,101) else .653
    f.b(0,-.088,z+.279,1.708,.217,.817,'stockSoot' if no in (87,89,91,93,95,97,115) else 'stoneDoll','Arch bed')
    roundtop(f,0,.027,z,fan_r,fan_h,.066,'glowCurtain' if hot else 'darkglass')
    arch(f,0,.171,z,fan_r,fan_h,.138,.151,'trim',13,True)
    if no not in (105,107,123):
        repeat(f,'runner',t=.061,z=z,scale=(1,1,fan_h/.65))
    f.b(0,.016,z,1.772,.419,.119,'stoneLime','Fanlight bar')
    f.b(0,.024,z-.083,1.689,.276,.051,'sash','Door head')
    if no<=85 and no%2 or no in (105,107):
        for s in (-1,1):f.b(s*.879,.078,base+1.533,.167,.226,3.094,'trim','Doorcase')
        for a,b,c,m in ((3.637,2.019,.183,'stoneLime'),(3.782,2.197,.126,'trim'),(3.865,2.31,.072,'wallIvory')):
            f.b(0,.139,a,b,.432,c,m,'Doorcase cornice')
        for j in range(12):f.b((j-5.5)*.166,.314,3.703,.081,.116,.093,'stoneLime','Dentil')
        f.b(0,.14,3.407,.217,.204,.391,'trim','Keystone')
    if hot:
        f.b(0,.018,z-.276,1.271,.081,.236,'ironInk','Hotel sign')
        text(f,hot,0,.071,z-.277,min(.104,1.804/len(hot)),'gCanvas')
    for j in range(3):
        depth=1.318-j*.322
        f.b(0,depth/2-.073,base*(j+.5)/3,1.746,depth+.346,base/3,'step','Entrance stair')
        f.b(0,depth+.072,base*(j+1)/3-.026,1.748,.076,.052,'stoneDoll','Nosing')
    for s in (-1,1):
        x=s*.892
        f.rod((x,.297,1.362),(x,1.311,.971),.026,'iron',7)
        for j in range(7):
            t=.302+j*.161;f.rod((x,t,.115),(x,t,1.358-j*.061),.015,'iron',5)
        repeat(f,'urn',x,1.311,.045,(1,1,.769))
def plaque(f,u,z,title,detail):
    boss(f,u,.109,z,.284,.086,'sash',28)
    boss(f,u,.122,z,.262,.026,'gBlueGlaze',28)
    text(f,title,u,.131,z+.051,.042,'inkwhite','Commemorative lettering')
    text(f,detail,u,.131,z-.049,.033,'sash','Commemorative lettering')
def signs(f,w,no,du,hot):
    if hot:
        u=du+1.253
        g=f.offset(u,.04)
        g.b(0,.035,1.955,.77,.102,.474,'ironInk','Hotel plaque',.004)
        for i,line in enumerate(hot.split(' ')):
            text(g,line,0,.093,2.074-i*.126,.1 if len(line)<11 else .083,'inkwhite')
        lamp(f,du-.955,.18,2.497)
        if no in (63,75,83):
            g=f.offset(du+.953,.549,pi/2)
            g.b(0,0,3.217,.841,.094,.374,'gFascia','Projecting plaque')
            g.rod((-.514,0,3.506),(.422,0,3.506),.034,'iron')
            for s in (-1,1):
                g.rod((s*.268,0,3.486),(s*.268,0,3.371),.014,'iron')
                text(g.offset(0,0,s*pi/2+pi/2),hot.split(' ')[0],0,.055,3.22,.093,'gCanvas')
    if no in (89,111,115,119,74,78,80):
        u=du+(-1.27 if no%2==0 else 1.164)
        g=f.offset(u,.077)
        g.b(0,0,2.003,.546,.071,.317,'gBlack','Directory')
        text(g,'UCL' if no!=111 else 'NEWMAN HOUSE',0,.042,2.066,.067 if no!=111 else .037)
        text(g, {89:'JOHN TOVELL',115:'ARTHUR TATTERSALL',119:'ARTHUR TATTERSALL',111:'CATHOLIC CHAPLAINCY'}.get(no,'%d  GOWER ST'%no),0,.042,1.944,.03)
    if no==91:plaque(f,-.738,6.256,'GEORGE DANCE','ARCHITECT')
    if no==129:plaque(f,.876,3.169,'VICTOR HORSLEY','SURGEON')
    if no==111:
        for x in (-1.094,1.094):lamp(f,du+x,.062,2.55)
        x=du+.987
        f.rod((x,0,3.49),(x+.251,1.013,5.408),.027,'iron')
        for i,m in enumerate(['gSun','sash']):
            a=.22+i*.24
            f.poly([(x+.161+a,4.829),(x+.16+a+.234,4.793),(x+.243+a+.234,5.371),(x+.243+a,5.412)],.999,1.017,m,'Flag')
    if no in (85,87):streetname(f,'GOWER ST.','WC1E',(1 if no==87 else -1)*(w/2-.941),4.219,.139)
def footprint(f,w,osm,z):
    # Shared wall sections clipped independently to their OSM back additions.
    points=[f.p(x,t,0)[:2] for x,t in ((-w/2-.001,-.284),(w/2+.001,-.284),(w/2+.001,-24),(-w/2-.001,-24))]
    p=Polygon(WAYS[osm]['xy']).buffer(0).intersection(Polygon(points))
    for part in getattr(p,'geoms',[p]):
        if part.is_empty or part.area<.1:continue
        poly=list(part.exterior.coords)[:-1]
        prism('Surveyed rear',poly,-.203,z,'stockHearth')
        prism('Roof bed',poly,z+.002,z+.071,'lead')
        for a,b in zip(poly,poly[1:]+poly[:1]):
            g,d=line(a,b)
            # Include rear court windows but do not create hidden party-wall openings.
            if d<1.846 or cos(g.a-f.a)>-.723:continue
            n=max(round(d/2.561),1)
            for j in range(n):
                x=((j+.5)/n-.5)*d
                for h in (1.894,5.673,9.072):
                    g.b(x,.035,h,1.067,.072,1.851,pane(),'Rear sash')
                    g.b(x,.078,h,.036,.035,1.818,'trim','Centre bar')
                    g.b(x,.077,h,1.081,.039,.054,'sash','Meeting rail')
                    g.b(x,.075,h-.911,1.242,.144,.104,'stoneDoll','Cill')
            g.b(0,.034,z+.124,d,.106,.174,'stoneStreak','Yard coping')
def roof(f,w,no,level,depth,storey,cap):
    # The reduced gradient at the top and the individual returns give the roofs their width.
    h=level+.177
    if not storey:
        # Build one continuous sloping section across the lot, with a standing seam finish.
        path=[(-depth,h-.151),(-depth+.951,h+1.759),(-depth/2,h+2.77),(-1.542,h+1.997),(-.47,h-.151)]
        side=f.offset(-w/2,0,pi/2)
        side.poly([(-t,z) for t,z in path],0,w,'slate','Mansard')
        for j in range(1,11):
            a=j/11
            p=.473+1.071*a;zz=h-.15+2.144*a
            f.b(0,-p+.015,zz,w,.057,.021,'lead','Slate lip')
        g=f.offset(0,-depth/2)
        g.rod((-w/2,0,h+2.763),(w/2,0,h+2.763),.068,'lead')
        for s in (-1,1):
            repeat(f,'dormer',s*w*.216,-.82,h+.15,(.81 if no<80 else .9,1,1))
        if no in (105,115):
            for s in (-1,1):
                u=s*w*.216
                for i in (-1,1):f.rod((u+i*.703,-.552,h+1.577),(u,-.552,h+1.947),.056,'trim')
        top=h+2.229
    else:
        top=h+.057
        f.b(0,-depth*.5,top-.118,w-.067,depth-.518,.284,'lead','Flat roof')
        f.b(0,-depth*.733,top+.174,w*.483,1.631,.512,'slate','Roof light')
        f.b(0,-depth*.733,top+.454,w*.476,1.564,.068,'glass','Skylight')
        for j in range(6):f.b((j-2.5)*w*.079,-depth*.733,top+.512,.027,1.699,.067,'lead','Glazing bar')
    if no<119 or no in (119,123,129):
        repeat(f,'chimneypiece',-w/2+.133,-4.074,top+R.uniform(-.209,.197))
        if no%3==0:repeat(f,'aerial',-w*.324,-3.63,top+.441)
    f.b(0,.051,level+.087,w+.021,.35,.166,'stoneDoll','Parapet coping')
    f.b(0,-.098,level-.091,w+.017,.256,.197,cap,'Parapet')
    if no<=85 and no%2 or no==105:
        f.b(0,.073,level-.264,w,.267,.212,'trim','Eaves')
        f.b(0,.144,level-.129,w,.331,.086,'stoneLime','Cornice')
        for j in range(42):f.b((j-20.5)*w/42,.159,level-.401,.082,.128,.137,'stoneDoll','Dentil')
def terrace(f,w,no,osm):
    east=no%2==0;regency=not east and no<87
    storey=no in (65,67,73,91,103) or no>=119
    late=no>=119
    depth=12.025 if east else 10.281 if no>113 else 11.463
    if no==91:depth=11.779
    mat=R.choice(['stockCoal','stockSoot','stockAsh']) if regency else R.choice(['stockHearth','stockUmber','stockAsh'])
    if no in (74,76,78,80,115):mat='stockGold'
    if no in (107,109,111,113):mat='stoneLime'
    ground='stoneLime' if no in (95,97,105,107,109,111,113,117) or late else 'stockCoal' if regency or east else mat
    no_door=no in (76,109,113,127,131)
    layout=2 if late else 3
    hot=hotels.get(no)
    grid=w/layout
    positions=[(j+(1-layout)/2)*grid for j in range(layout)]
    if late:positions=[-w*.212,w*.212]
    if regency or no in (87,89,91,93,95,97,99,101,103,105,107,109,111,113):positions=[-w*.312,.018*w,.337*w]
    door_index=layout-1 if east else 0
    du=positions[door_index]
    # The corner pairs and the Roman Catholic chaplaincy have distinct alignments.
    if no==111:door_index=1;du=positions[1]
    if no==85:door_index=0;du=positions[0]
    if no==83:door_index=0;du=positions[0]
    top=11.796+.121*(no%3) if not east else 12.139
    if no in (95,97):top=11.645
    if no in (107,109,111,113):top=11.884
    if no==115:top=12.024
    if storey:top=(14.542 if late else 14.275)
    footprint(f,w,osm,top-.082)
    levels=[(1.034,2.285,1.204),(4.551,2.604,1.209),(8.373,2.087,1.18)]
    if late:levels=[(1.076,2.223,1.334),(4.651,2.547,1.291),(8.432,1.948,1.241)]
    if storey:levels.append((11.96,1.466,1.213))
    prev=-.166
    for l,(z,h,b) in enumerate(levels):
        m=ground if l==0 else mat
        base=prev
        prev=z+h
        windows=[]
        for j,x in enumerate(positions):
            if l==0 and j==door_index and not no_door:
                windows.append((x,1.773,'door'))
            else:windows.append((x,b,'light'))
        last=-w/2
        for x,width,kind in windows:
            panel(f,(last+x-width/2)/2,x-width/2-last,base,prev,m)
            if kind=='door':
                entrance(f.offset(x),no,hot)
                panel(f,x,width,3.343,prev+.019,m)
            else:
                panel(f,x,width,base,z,m)
                g=f.offset(x)
                rounded=l==0 and no in (65,67,74,99,101,103,119,121)
                sash(g,z,width,h,no,l,rounded)
                if rounded:
                    arch(g,0,.113,z+h-.23,width*.5+.032,.314,.082,.148,'trim',11)
                    g.b(0,.089,z+h+.092,.16,.112,.242,'stoneDoll','Key')
                    for s in (-1,1):
                        g.b(s*(width*.5+.042),.039,z+h*.41,.071,.116,h-.311,'stoneDoll','Ground arcade')
            last=x+width/2
        panel(f,(last+w/2)/2,w/2-last,base,prev,m)
        if l==0:
            panel(f,0,w,prev,4.373,ground)
            prev=4.373
            if no!=91:
                f.b(0,.031,4.367,w,.179,.187,'stoneLime' if no>85 or east else 'trim','First sill band')
        if l==1 and late and no!=121:balustrade(f,w-.26,z,.389)
    if no in (76,78):
        f.b(0,.024,7.898,w,.086,.91,'stoneLime','Rendered apron')
        f.b(0,.071,7.484,w,.135,.073,'trim','Apron lip')
    panel(f,0,w,prev,top-.035,mat)
    if storey:
        for z in (11.314,11.466):f.b(0,.057,z,w,.249,.133,'trim','Stone cornice')
    # Lightwell decking, steps and railings vary by building line and door position.
    parts=[(-w/2,w/2)] if no_door else [(-w/2,du-.898),(du+.898,w/2)]
    for lo,hi in parts:
        span=hi-lo
        if span<.178:continue
        center=(lo+hi)/2
        f.b(center,1.173,.061,span,.171,.106,'stoneStreak','Area wall')
        rail(f.offset(center,1.168),span,.121,1.216)
        n=max(1,round(span))
        for j in range(n):repeat(f,'area grille',lo+(j+.5)*span/n,.56,.004,(span/n,1.133,1))
        for x in (lo+.021,hi-.021):
            if abs(x)>w*.482:continue
            rail(f.offset(x,.641,pi/2),1.014,.052,1.065)
    if no%4 in (0,1) or no==87:hopper(f.offset(w/2-.067),top-.365,.149,.174)
    signs(f,w,no,du,hot)
    roof(f,w,no,top,depth,storey,mat)
def corner(a,b,no):
    """Gable ends on two opposite sides of Torrington Place, weathered and patched."""
    f,w=line(a,b)
    m='stockSoot' if no==87 else 'stockCoal'
    f.b(0,.038,5.935,w,.213,12.046,m,'Return')
    profile=[(-w/2,11.906),(-w*.396,14.062),(0,14.889),(w*.393,14.13),(w/2,11.896)]
    f.poly(profile,-.138,.153,m,'Side gable')
    for u,v in zip(profile,profile[1:]):f.rod((u[0],.168,u[1]),(v[0],.168,v[1]),.079,'lead')
    # Blind and reopened lights make the former party-wall history legible.
    for j in (-1,1):
        u=j*w*.233
        for k,z in enumerate((1.151,4.671,8.326)):
            g=f.offset(u,.337)
            if k==1 or (k+j+no)%3==0:
                sash(g,z,1.12,1.981,no,k)
            else:
                g.b(0,-.167,z+1.019,1.283,.061,2.064,'stockAsh','Bricked-in opening')
                g.b(0,-.12,z+2.115,1.426,.079,.157,'stockHearth','Lintel')
            g.b(0,-.174,z-.078,1.391,.196,.082,'stoneDoll','Cill')
    for u in (-w*.39,w*.411):hopper(f.offset(u,.168),11.829,.155,.092)
    for z in (1.11,4.265,11.867):f.b(0,.156,z,w,.069,.132,'stoneStreak','Drip')
    for j in range(9):
        x=R.uniform(-w*.48,w*.48);z=R.choice([3.862,7.75,10.909])
        f.b(x,.149,z,R.uniform(.441,1.56),.021,.173,'stockHearth','Patch')
    streetname(f,'TORRINGTON PLACE','WC1E',(-1 if no==87 else 1)*(w/2-1.276),3.911,.194,2.041)
def hall():
    group(ZONE+' / 66–72 • College Hall west front')
    f,w=line((310.738,-67.822),(344.951,-67.855))
    footprint(f,w,42155126,20.387)
    # Water-coloured brick in a limestone frame. Five square lights either side
    # of a canted central stair-bay, as photographed in 2025 (Survey fig.125).
    for s in (-1,1):
        length=w/2-1.967
        g=f.offset(s*(1.967+length/2))
        for level in range(6):
            z=.077+level*3.301
            base=(-.132,4.313,7.495,10.732,13.941,17.199)[level]
            top=(4.313,7.495,10.732,13.941,17.199,20.417)[level]
            if level==0:g.b(0,.068,4.367,length,.305,.225,'trim','String')
            b=2.392 if level==0 else 2.669+3.222*level
            for j in range(5):
                u=(j-2)*length/5
                h=2.092 if level==0 else (1.513 if level==5 else 1.946)
                a=g.offset(u)
                is_end=j==2+s*2
                stone=is_end or level in (0,5)
                m='stoneLime' if stone else 'brickHall'
                offset=.067 if is_end else 0
                section=length/5
                g0=a.offset(0,offset)
                panel(g0,0,section,base,b-h/2,m)
                panel(g0,0,section,b+h/2,top,m)
                for v in (-1,1):panel(g0,v*(section+1.532)/4,(section-1.532)/2,b-h/2,b+h/2,m)
                if is_end and 0<level<5:
                    for k in range(7):a.b((k-3)*.19,.073,b-1.349,.032,.016,.476,'stoneStreak','Spandrel flute')
                g0.b(0,-.208,b,1.534,.088,h,'ironInk','Deep frame')
                g0.b(0,-.159,b,1.392,.021,h-.132,R.choice(['glass','darkglass','windowGrey','windowAmber']),'Steel window')
                if R.random()<.763:
                    d=R.choice([.319,.396,.501,h-.188,h-.149,h-.322])
                    g0.b(0,-.122,b+(h-d)*.5-.053,1.367,.013,d,R.choice(['stoneStreak','gDusk','windowGrey','windowAmber']),'Shade blind')
                    g0.b(0,-.107,b+h*.5-.052-d,1.379,.018,.028,'bronze','Blind weight')
                for v in (-1,1):g0.b(v*.734,-.089,b,.052,.139,h,'iron','Jamb')
                g0.b(0,-.043,b-h*.5,1.649,.352,.078,'stoneDoll','Cill')
                g0.b(0,-.095,b+h*.5-.023,1.513,.123,.069,'ironInk','Head')
                g0.b(0,-.076,b,1.397,.014,h-.136,'clearPane','Reflection')
                if level==0:
                    a.b(0,.081,.379,1.626,.139,.698,'ironInk','Lower-ground light')
                    rail(a.offset(0,1.313),2.257,.1,1.117)
                    a.b(0,.639,.026,2.214,1.238,.032,'iron','Grating')
                    for k in (-1,1):a.b(k*1.321,1.276,.63,.449,.445,1.226,'stoneDoll','Rail pier')
        for z,h,d in [(4.402,.19,.267),(17.126,.33,.401),(17.373,.152,.531),(20.074,.148,.235)]:g.b(0,.12,z,length,d,h,'stoneLime','Cornice')
    f.b(0,-.041,10.288,4.174,.471,20.454,'stoneLime','Central risalit')
    for level in range(1,6):
        b=2.691+level*3.221
        f.b(0,.576,b,2.239,.134,2.033,'ironInk','Central light')
        for j in (-1,0,1):
            f.b(j*.675,.647,b,.61,.023,1.907,pane(),'Three-light oriel')
        for j in range(8):f.b((j-3.5)*.254,.587,b-1.567,.026,.023,.847,'stoneStreak','Flute')
        for s in (-1,1):
            g=f.offset(s*1.658,.331,s*pi*.206)
            g.b(0,0,b+.129,1.188,.344,3.225,'stoneLime','Canted bay')
            g.b(0,.191,b,.591,.061,2.001,'iron','Side frame')
            g.b(0,.229,b,.5,.039,1.894,'windowGrey','Side light')
            g.b(s*.442,.162,b,.089,.108,3.316,'stoneDoll','Pilaster')
            f.b(s*1.122,.295,b,.179,.634,3.261,'stoneLime','Pilaster')
        f.b(0,.307,b-1.498,2.402,.548,1.145,'stoneLime','Parapet')
    for z in (4.381,17.217,20.076):
        f.b(0,.31,z,3.321,.992,.244,'stoneDoll','Bay cornice')
    f.b(0,.294,2.151,2.477,.261,2.712,'stoneDoll','Portal')
    f.b(0,.464,2.072,1.689,.105,2.731,'oakCoffee','Main entrance')
    for s in (-1,1):
        f.b(s*.403,.523,2.227,.697,.059,1.798,'oakMid','Flush door')
        f.b(s*.123,.599,2.041,.033,.047,.64,'brass','Pull')
        f.b(s*1.404,.287,2.097,.368,.129,2.644,'darkglass','Side light')
    for i in range(5):
        d=1.51-.25*i
        f.b(0,.337+d/2,.094+.152*i,3.436,d,.161,'step','Stone approach')
    for s in (-1,1):f.b(s*1.764,1.044,.522,.223,1.656,1.079,'stoneDoll','Cheek')
    f.b(0,.533,3.61,3.377,.909,.196,'stoneLime','Porch')
    f.b(0,.689,2.576,.144,.094,.237,'brass','Doorplate')
    f.b(-2.077,.276,2.163,.628,.101,.495,'gBlack','Building sign')
    text(f,'UCL',-2.077,.338,2.247,.136)
    text(f,'66–72   GOWER STREET',-2.077,.339,2.087,.038)
    f.b(0,-.091,20.532,w,.58,.911,'brickHall','Parapet')
    f.b(0,-.124,21.066,w,.734,.161,'lead','Parapet cap')
    for i in range(4):
        x=(i-1.5)*6.744
        f.b(x,-4.993,21.463,3.943,4.584,2.033,'brickHall','Attic plant')
        f.b(x,-4.941,22.523,4.021,4.664,.171,'lead','Plant coping')
        for j in range(10):f.b(x,-2.674,21.003+.107*j,2.52,.096,.044,'iron','Louvre')
def frontage():
    # Positive west-side house numbers increase towards Euston Square (local -X).
    group(ZONE+' / 87–97 • John Tovell House and neighbours')
    a=[234.428,226.745,219.772,212.75,205.912,198.886,192.239]
    a+=[192.239-(192.239-135.762)*(i+1)/8 for i in range(8)]
    def pt(x):
        if x>192.239:return x,-85.938+.001659*(x-192.239)
        return x,-85.512-.00754*(x-135.762)
    for i,(x,X) in enumerate(zip(a,a[1:])):
        no=87+2*i
        if no==99:group(ZONE+' / 99–113 • Newman House and chapel')
        terrace(*line(pt(x),pt(X)),no,131667333)
    group(ZONE+' / 115–131 • Arthur Tattersall House')
    a=[135.762,128.515,121.226]+[121.226-(121.226-76.684)*(i+1)/7 for i in range(7)]
    def pt2(x):return x,-85.512+.001861*(x-135.762)
    for i,(x,X) in enumerate(zip(a,a[1:])):terrace(*line(pt2(x),pt2(X)),115+2*i,48161698)
    group(ZONE+' / 59–85 • Hotel terrace')
    for oid in [*range(42112140,42112150),42112151,42112152]:
        obj=WAYS[oid];no=int(obj['addr:housenumber'].split('-')[0])
        front=[p for p in obj['xy'] if p[1]>-88]
        lhs=max(front);rhs=min(front)
        if '-' in obj['addr:housenumber']:
            mid=[(a+b)/2 for a,b in zip(lhs,rhs)]
            terrace(*line(lhs,mid),no,oid)
            terrace(*line(mid,rhs),no+2,oid)
        else:terrace(*line(lhs,rhs),no,oid)
    group(ZONE+' / 74–80 • Blue doors')
    for no,oid in ((80,42155128),(78,865465679),(76,42155127),(74,865465680)):
        p=[q for q in WAYS[oid]['xy'] if q[1]<-65]
        terrace(*line(min(p),max(p)),no,oid)
    group(ZONE+' / Torrington Place • western returns')
    corner((233.84,-97.39),(234.428,-85.868),87)
    corner((251.779,-84.934),(251.611,-96.967),85)
    # Cast-iron access gate to the yard at the bookshop boundary.
    f,w=line((273.94,-67.371),(276.681,-67.363))
    for s in (-1,1):
        f.b(s*(w*.5-.109),0,2.163,.247,.392,4.324,'stoneDoll','Gatepost')
        g=f.offset(s*w*.231)
        rail(g,w*.455,.077,2.21)
        for k in range(4):
            h=.38+k*.271;ring(g,0,0,h,.126,.013,'iron')
    f.b(0,0,3.974,w,.371,.452,'stoneLime','Return cornice')
    f.b(0,0,4.315,w,.372,.127,'stoneDoll','Balustrade bed')
    for k in range(5):
        u=(k-2)*.493
        f.b(u+.221,0,4.628,.065,.139,.555,'stoneDoll','Pier')
        ring(f,u,0,4.622,.175,.034,'stoneDoll',14)
    f.b(0,0,4.927,w,.362,.112,'trim','Balustrade cap')
def views():
    camera(184,'The Arosfa • Gower Street hotels',(253.819,-77.461,1.624),(271.927,-85.91,3.781),31)
    camera(185,'Blue doors • 74 to 80 Gower Street',(274.461,-81.999,1.664),(291.935,-67.88,5.647),24)
    camera(186,'College Hall • 66 to 72 Gower Street',(302.75,-82.207,2.119),(327.583,-66.708,8.633),20.5)
    camera(187,'Arthur Tattersall House • tall sashes',(86.656,-70.67,1.647),(114.873,-85.711,5.938),29)
    camera(188,'Newman House • the chapel range',(134.543,-69.166,1.676),(156.092,-86.309,5.913),27)
    camera(189,'Torrington Place • the two returns',(251.064,-58.469,1.843),(237.682,-92.461,5.592),32)
    route('Gower Street • the hotel terrace',[(x,y,1.641) for x,y in [(254.925,-82.625),(260.265,-82.869),(266.839,-82.819),(280.817,-82.979),(292.472,-83.102),(301.015,-83.117),(315.138,-83.198),(325.466,-83.324),(331.572,-83.346),(333.284,-83.758)]])
def build():
    R.seed(1789)
    details();frontage();hall();views()
