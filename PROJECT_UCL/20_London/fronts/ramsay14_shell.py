"""Maple Street, Fitzroy Street, Whitfield Street and inner elevations.
True punched openings with inset steel lights and expanded-metal screens.
"""
from ramsay14_parts import *
from ramsay14_foyer import aluminium
R=random.Random(273)
U=4.028
V=15.958
D=(V-U)/4

def kits():
    # Full-height split lights without cross-rails. Set the aluminium back to
    # allow the jamb and the cill stone to cast separate shadows.
    for k in range(9):
        with g.prototype('R14 casement '+str(k)):
            n=2 if k<7 else 3
            m=['slate','shade','mist','teal','slate','shade','teal','slate','shade'][k]
            A.b(0,-.251,0,1.231,.031,1.372,m,'Room shade')
            A.frame(0,-.097,0,1.238,1.382,.044,.081,'mullion','Outer frame')
            A.b(0,-.048,-.688,1.308,.249,.051,'mullion','Projecting cill')
            A.b(0,.037,.691,1.292,.086,.023,'white','Head drip')
            pitch=1.15/n
            for i in range(n):
                x=(i-(n-1)/2)*pitch
                if i:A.b(x-.5*pitch,-.086,0,.041,.077,1.295,'mullion','Mullion')
                # Curtain panels at variable fullness, visible through the glass.
                if k in (3,4,5,8) or (i==0 and k in (1,6,7)):
                    rm=('linen','blind','peach','linen','linen','blind','linen','linen','blind')[k]
                    width=(pitch-.037)*(.76 if k==6 else .949)
                    A.b(x,-.183,.004,width,.014,1.25,rm,'Curtain')
                    if k in (1,3,8):
                        for j in (-1,0,1):
                            A.b(x+j*width*.297,-.164,0,.017,.026,1.249,'blind','Fold')
                    gm='glaze'
                else:gm=m
                f=A.sub(x,-.068)
                if k in (1,4,6) and i==n-1:
                    f=A.sub(x-pitch/2+.02,-.096,-.316).sub(pitch/2-.02)
                    f.frame(0,0,0,pitch-.026,1.278,.028,.041,'mullion','Open light')
                    A.rod((x+pitch/2-.029,-.1,-.517),f.p(pitch/2-.017,0,-.517)[:1]+(-f.p(pitch/2-.017,0)[1],-.517),.007,'steel','Stay',6)
                f.b(0,-.007,0,pitch-.029,.016,1.274,gm,'Casement')
    # The 1964 expanded screen has a separate frame, rear fold and a clear edge.
    # Blade strips rather than opaque cutout cards keep it ventilated in both
    # the GLB and the blend. Pitch is coarsened for the walkable asset.
    for key,n,mat in [('London',43,'mesh'),('New York',55,'fin')]:
        with g.prototype('R14 '+key+' blade'):
            for j in range(n):
                u=(j+.5)/n-.5
                g.box('Louvre',(u,-.006,0),(.0092 if key=='London' else .0064,.028,.993),'ra14'+mat,(-.001,0,.333*(-1 if j%2 else 1)))
            for i in range(27):
                z=(i-13)/27
                g.box('Weft',(0,.014,z),(.998,.028,.0065),'ra14'+('fold' if key=='London' else mat),(.262,0,0))
    with g.prototype('R14 gutter'):
        A.post(0,.126,0,1,.052,'steel','Cast-iron rain pipe',10)
        for z in (.064,.337,.621,.913):
            A.post(0,.126,z,z+.0035,.063,'zinc','Pipe socket',10)
            A.b(0,.051,z,.127,.108,.002,'steel','Pipe brace')
        A.b(0,.123,.982,.264,.216,.021,'steel','Hopper')
        A.b(0,.123,.993,.287,.237,.004,'zinc','Hopper lip')

def windows(f,l,r,xx,material='stock',width=1.239,height=1.384,levels=4,base=U,dz=D,c=.576,
            band=True,offset=.0,th=.288):
    # All storeys have independent head, jamb and cill returns. The list may
    # include pairs of (centre, opening width) for non-standard windows.
    apertures=sorted(v if isinstance(v,tuple) else (v,width) for v in xx)
    for k in range(levels):
        bottom=base+dz*k; z=bottom+dz*c+offset
        a=z-height/2; b=z+height/2
        f.r(l,r,-th/2,bottom,a,th,material,'Brick apron')
        f.r(l,r,-th/2,b,bottom+dz,th,material,'Brick head')
        cursor=l
        for u,w in apertures:
            assert cursor<=u-w*.5+.003 and u+w*.5<=r+.003,(l,r,u,w,cursor)
            f.r(cursor,u-w/2,-th/2,a,b,th,material,'Reveal')
            f.slot('casement '+str(R.choice((7,7,8) if w>1.88 else (0,1,2,0,3,4,0,5,6))),
                   u,0,z,(w/1.238,1,height/1.382))
            cursor=u+w/2
        f.r(cursor,r,-th/2,a,b,th,material,'Reveal')
        if band and k:f.r(l,r,.003,bottom-.017,bottom+.015,.013,'brown','Soldier bed')
    if band:
        f.r(l-.003,r+.003,-.074,base-.058,base+.043,.251,'cream','String')
        f.r(l,r,.029,base-.113,base-.057,.038,'steel','Drip')

def bays(l,r,n):return [l+(i+.5)*(r-l)/n for i in range(n)]

def rail(p,l,r,z,h=1.031,m='zinc',lines=3):
    n=max(1,round((r-l)/1.828))
    for j in range(n+1):
        x=l+(r-l)*j/n
        p.b(x,0,z+h/2,.03,.034,h,m,'Stanchion')
        p.b(x,0,z+.021,.081,.073,.031,m,'Socket')
    for j in range(lines):
        p.b((l+r)/2,.013,z+h-j*(h-.209)/max(1,lines-1),r-l,.029,.027 if j else .038,m,'Rail')

def penthouse(p,l,r,n,m='chalk',railing=True):
    q=p.sub(0,-1.255)
    x=bays(l,r,n)
    windows(q,l,r,[(u,min(2.014 if (i%7 in (2,3)) else 1.112,(r-l)/n-.094))for i,u in enumerate(x)],
            m,levels=1,base=V,dz=2.421,c=.508,height=1.471,band=False,th=.254)
    q.r(l-.053,r+.051,-.092,18.337,19.034,.361,'white','White fascia')
    q.r(l-.076,r+.076,-.093,19.034,19.092,.42,'mullion','Aluminium edge')
    q.r(l-.031,r+.041,.039,18.292,18.354,.119,'bead','Shadow line')
    p.r(l,r,-.626,15.876,15.968,1.279,'steel','Terrace deck')
    if railing:rail(p.sub(0,-.132),l+.051,r-.051,V)
    rail(q.sub(0,-.19),l+.081,r-.091,19.089,.854,'steel',3)

def screen(f,l,r,z,n,floors,key):
    pitch=(r-l)/n
    dark=key=='New York'
    depth=1.046 if dark else .997
    m='fin' if dark else 'mesh'
    for j in range(floors):
        b=z+j*D
        f.r(l-.026,r+.026,depth/2,b-.057,b+.061,depth+.026,'rail','Access slab')
        f.r(l,r,depth-.012,b+.059,b+.111,.064,m,'Toe curb')
        f.r(l,r,depth+.014,b+.103,b+.159,.047,m,'Panel lip')
        for i in range(n):
            u=l+pitch*(i+.5)
            # A solid transverse cheek at each module, casting a long wedge of
            # shadow over the outward screen, is visible in the 2025 view.
            if i%2==0:
                q=f.sub(u-pitch/2,0,-pi/2)
                q.poly([(0,b+.061),(depth-.047,b+.061),(depth-.047,b+D-.033),(0,b+D-.033)],-.034,.037,
                       'kerb' if dark else 'mesh','Transverse cheek')
                f.r(u-pitch/2-.044,u-pitch/2+.044,depth,b+.011,b+D,.072,m,'Outer angle')
            f.slot(key+' blade',u,depth-.014,b+D*.5+.021,(pitch-.044,1,D-.199))
            f.b(u+pitch/2,depth,b+D*.5,.042,.048,D-.076,m,'Screen joint')
        rail(f.sub(0,depth-.141),l+.061,r-.061,b+.051,1.039,'zinc' if dark else 'fold',4)
        for line in (1.058,2.246): f.b((l+r)/2,depth+.012,b+line,r-l,.045,.037,m,'Continuous stiffener')
    f.r(l-.044,r+.044,depth/2,z+D*floors-.046,z+D*floors+.056,depth+.029,m,'Screen head')
    f.b(r,depth/2,z+D*floors/2,.089,depth,D*floors,'kerb' if dark else 'mesh','End panel')

def nameplate(p,street):
    w=1.012 if len(street)<14 else 1.249
    p.b(0,.011,4.483,w,.032,.436,'enamel','Street enamel',.004)
    p.frame(0,.03,4.483,w-.024,.414,.009,.008,'rail','Border')
    p.title(0,.033,4.508,street,.091,'char',.01,.003,w-.071)
    p.title(.303,.033,4.363,'W1',.058,'cherry')

def maple_base():
    group('04   London  •  white plinth and ramp doorway')
    sl(-23.738,-6.705,-.011,.145,-.163,1.952,'cream','Spandrel')
    sl(-23.738,-6.688,-.008,.148,3.493,4.038,'cream','Band')
    for l,r,n in [(-23.527,-17.062,5),(-16.971,-12.519,4),(-12.407,-7.515,4)]:
        p=P((l+r)/2,.019)
        tray(p,0,0,2.725,r-l,1.558,n,1,'white','glaze',.062,.097)
        p.b(0,.051,2.245,r-l,.039,.042,'mullion','Meeting rail')
        p.b(0,.063,1.946,r-l+.089,.213,.057,'mullion','Cill')
        p.b(0,-.164,3.448,r-l,.059,.068,'steel','Blind rail')
        for i in range(n*10):
            x=l+(i+.5)*(r-l)/(n*10)
            if -17.32<x<-15.107 or -10.247<x<-9.117:continue
            g.box('Blind vane',(x,.217,2.726),((r-l)/(n*10)*1.033,.011,1.397),'ra14'+('peach' if i%4 else 'blind'),-.361)
    for x,w in ((-23.615,.221),(-17.016,.094),(-12.463,.12),(-7.119,.818)):
        A.b(x,-.064,2.724,w,.183,1.552,'cream','Pier')
    sl(-33.351,-26.513,.013,.333,-.24,4.026,'buff','Western base')
    sl(-26.513,-23.687,.012,.326,-.076,G,'cream')
    sl(-26.513,-23.692,.014,.271,3.654,U,'cream')
    sl(-26.513,-26.172,.011,.263,G,3.661,'cream')
    sl(-24.062,-23.692,.011,.277,G,3.66,'cream')
    for i in (-1,1):aluminium(P(-25.117+i*.528,.055),1.053,2.143,G,i if i>0 else False)
    tray(P(-25.117,.047),0,0,3.363,2.108,.568,2,1,'white','glaze')
    sl(-26.313,-23.529,.396,4.037,G-.218,G,'linoleum','Accessible lobby')
    sl(-26.31,-26.154,.309,4.124,G,3.99,'warm')
    sl(-26.304,-23.529,3.984,4.138,G,3.991,'warm')
    sl(-26.304,-23.529,.309,4.139,3.757,4.019,'white')
    board(P(-24.781,3.982),2.498,.838,.227,'LONDON','ink','vellum',.086)
    for i in range(3):
        tray(P(-32.044+2.078*i,.006),0,.031,2.432,1.751,1.852,2,1,'white','mist')
    A.b(-20.018,.062,3.852,26.688,.327,.108,'white','Soffit')
    A.b(-20.006,.203,3.911,26.68,.089,.067,'zinc','Drip')

def london():
    group('11   London  •  Maple Street')
    p=P()
    # The room apertures on level 1 already belong to the furnished bedroom
    # and kitchen. Insert the rest of the perimeter instead of plugging them.
    x=[-16.626+(i-6)*33.282/13 for i in range(13)]
    windows(p,-33.336,-20.939,x[:5],levels=1)
    windows(p,-12.438,.037,x[8:],levels=1)
    windows(p,-33.336,.037,x,levels=3,base=U+D)
    sl(-20.939,-12.438,0,.20,4.029,H,'stock','Slab edge')
    sl(-20.939,-12.438,.009,.202,6.869,U+D,'stock','Slab edge')
    sl(-6.698,.961,.212,10.409,3.999,4.132,'soffit','Arch slab')
    sl(-33.347,-23.47,.254,10.398,3.941,4.066,'soffit','West slab')
    sl(-33.34,-23.519,10.187,36.979,-.089,.088,'deck','West slab')
    sl(-33.211,-23.238,10.183,36.932,3.906,U,'soffit','West slab')
    A.b(-16.626,-.006,U+D,33.301,.024,.032,'brown','Bed')
    sl(-33.332,.957,.017,10.417,15.798,V,'deck','London main deck')
    sl(-33.336,-23.194,10.419,37.02,15.798,V,'deck','West deck')
    sl(-3.522,.986,10.418,13.977,15.799,V,'deck','Link deck')
    penthouse(p,-32.119,.954,13)
    sl(-32.136,.776,1.478,9.431,18.857,19.08,'grit','London felt roof')
    group('12   London  •  three-storey green screen')
    screen(p,-31.252,-1.481,U+D,13,3,'London')
    group('13   London  •  Fitzroy and courtyard stair')
    q=P(-33.352,37.047,-pi/2)
    windows(q,0,36.806,bays(.301,36.771,14),width=1.281)
    windows(q,0,36.751,bays(.087,36.719,8),'buff',3.647,1.891,1,-.054,4.081,.568,False)
    for i in (2,5,7):q.slot('gutter',36.671*i/8,.004,.129,(1,1,15.765))
    nameplate(P(-32.366,-.017),'MAPLE STREET')
    nameplate(P(-33.365,1.144,-pi/2),'FITZROY STREET')
    penthouse(q,.982,35.789,13)
    sl(-32.124,-24.289,9.424,35.904,18.866,19.089,'grit','West felt roof')
    p=P(-23.211,10.383,pi/2)
    for l,r,n in [(0,16.103,6),(19.108,26.655,3)]:
        windows(p,l,r,bays(l,r,n),width=1.342)
        windows(p,l,r,bays(l,r,max(2,n-1)),'buff',2.476,1.974,1,.01,U-.013,.551,False)
    p.slot('gutter',19.33,.014,.246,(1,1,15.624))
    penthouse(p,0,25.563,10)
    sl(-23.372,-20.611,26.486,26.661,.115,16.213,'stock')
    sl(-23.316,-20.615,29.351,29.506,.115,16.211,'stock')
    sl(-23.326,-20.589,26.483,29.509,15.989,16.241,'deck')
    q=P(-20.615,27.98,pi/2)
    tray(q,0,0,8.142,2.882,15.747,4,14,'zinc','mist')
    q=P(-28.286,37.047,pi)
    windows(q,-4.979,4.828,bays(-4.898,4.782,4))
    q.b(0,-.126,2.003,9.831,.257,4.036,'stock','North wall')
    penthouse(q,-3.841,3.818,3)
    # Occupied court elevations. The two-storey stair window is left clear.
    for l,r,n in [(-23.216,-17.078,2),(-11.423,-3.491,3)]:
        q=P(0,10.394,pi)
        windows(q,-r,-l,bays(-r,-l,n),width=1.327)
        q.slot('gutter',-r+.113,.073,3.832,(1,1,12.068))
    q=P(-14.286,13.795,pi)
    windows(q,-2.774,2.771,bays(-2.755,2.741,2),'clinker',1.792,2.123,3,7.202,(V-7.202)/3,.5)
    for x in (-17.047,-11.532):A.b(x,-12.078,11.581,.165,3.404,8.782,'clinker','Stair wall')
    sl(-17.059,-11.465,10.391,13.796,15.902,16.218,'deck','Stair cap')
    q=P(-1.353,13.977,pi)
    windows(q,-2.343,2.176,bays(-2.313,2.171,2))
    sl(-3.537,-3.349,10.385,13.818,U,V,'stock')
    penthouse(P(0,10.405,pi),-.859,23.712,9)


def paris():
    group('14   Paris  •  infill')
    p=P(0,.031)
    windows(p,.038,17.788,bays(1.067,17.69,8),'fired',1.184,1.386)
    windows(p,.99,17.79,bays(1.117,17.671,6),'buff',2.178,1.534,1,-.108,U+.108,.549,False)
    sl(.937,1.15,.039,11.776,.021,U,'buff','Lane wall')
    sl(.043,17.792,.032,12.636,15.812,V,'deck','Paris deck')
    sl(.981,17.787,.154,12.648,3.892,U,'soffit','Floor')
    penthouse(p,.951,17.418,7)
    sl(.782,17.449,1.5,11.461,18.853,19.081,'grit','Paris roof')
    q=P(0,12.638,pi)
    windows(q,-17.782,-.986,bays(-17.593,-1.065,7),'fired',1.464)
    windows(q,-17.789,-.973,bays(-17.677,-1.101,5),'fired',2.53,1.926,1,.027,U-.027,.543,False)
    penthouse(q,-17.434,-.806,7)
    p=P(17.784,.027,pi/2)
    p.r(.286,12.404,-.105,-.048,V,.217,'clinker','Setback return')
    p.b(.246,0,10.003,.04,.08,11.871,'brown','Movement joint')
    p.slot('gutter',1.681,.014,.201,(1,1,15.632))
    penthouse(p,1.306,11.622,4)
    # The recessed stair linking the ranges is only a narrow sliver in the
    # reference view. Its return walls cast the strong vertical shadow.
    f=P(20.785,2.785)
    for j in range(5):
        z=U+D*(j-1)
        if j==0:z=.011
        b=U+D*j
        tray(f,0,0,(z+b)/2,5.934,b-z-.076,6,2,'mullion','teal',.047,.081)
        f.b(0,.042,b-.019,6.009,.177,.171,'white','Stair band')
        for i in range(7):f.b(.01,.157,b-.218-.158*i,.708,.132,.013,'zinc','Vent')
    sl(17.803,23.761,2.808,11.493,15.803,V,'deck','Stair roof')
    sl(17.802,23.772,3.073,11.49,18.88,19.065,'grit','Link roof')
    for p in [P(20.78,2.754),P(20.781,11.519,pi)]:
        tray(p,0,0,17.384,5.991,2.825,5,2,'mullion','teal',.044,.079)
        p.b(0,-.022,18.722,6.133,.378,.623,'white','Roof edge')
    p=P(20.142,11.506,pi)
    tray(p,0,0,9.881,4.691,11.769,5,10,'mullion','mist',.056,.09)
    tray(p,0,0,2.077,4.682,3.887,4,2,'white','slate',.083,.127)
    p.b(0,.144,3.943,4.924,.507,.238,'white','Canopy')
    for j in range(5):p.b(0,-.021,U+j*D,4.763,.212,.159,'white','Landing')
    sl(.967,1.161,12.648,13.937,U,V,'fired','Return')

def tank(x,y,w,d,z,height):
    # Recessed rooftop enclosures with metal coping, vents and a flue.
    sl(x-w/2,x+w/2,y-d/2,y+d/2,z-.037,z+height,'chalk','Plant enclosure')
    A.b(x,-y,z+height-.251,w+.134,d+.148,.521,'white','Roof fascia')
    A.b(x,-y,z+height+.032,w+.154,d+.169,.049,'steel','Capping')
    p=P(x+w/2,y,pi/2)
    for i in (-1,1):
        p.b(i*d*.248,.021,z+1.137,d*.333,.037,1.368,'rail','Louvre')
        for j in range(12):p.b(i*d*.248,.05,z+.511+j*.112,d*.339,.073,.027,'zinc','Vent grille')
    A.post(x-w*.251,-y,z+height+.046,z+height+.891,.089,'steel','Vent',12)
    A.post(x-w*.251,-y,z+height+.861,z+height+.938,.107,'zinc','Collar',12)

def york():
    group('15   New York  •  Maple Street corner')
    p=P(0,.334)
    windows(p,23.771,33.65,[(25.149,1.249),(31.296,2.494)],'clinker',height=1.409)
    penthouse(p,23.57,32.389,4,'chalk')
    nameplate(P(33.046,.298),'MAPLE STREET')
    q=P(23.782,2.916,-pi/2)
    q.r(0,2.452,-.112,U,V,.231,'clinker','Stair recess')
    p=P(28.638,1.455)
    p.b(0,-.813,1.966,9.438,.178,3.972,'buff','Base')
    tray(p,0,0,2.063,7.315,2.984,6,2,'mullion','mist',.069,.121)
    p.b(0,.039,.361,9.326,.341,.491,'deck','Sill')
    p.b(0,0,3.812,9.476,.248,.411,'white','Head')
    for x in (24.117,32.637):p.b(x-28.638,0,1.865,.631,.217,3.798,'buff','Pier')
    sl(23.778,33.431,.364,2.117,3.851,U,'white','Corner soffit')
    A.post(32.894,-.689,.026,3.884,.207,'white','Corner pilotis',22)
    # OSM splits Whitfield into two nearly straight ranges, with a shallow
    # inward kink above the former covered road to Hertford Place.
    group('16   New York  •  Whitfield gallery')
    slots=[5.092+2.741*i for i in range(24)]
    for i,(x0,y0,x1,y1,rows) in enumerate([
        (33.65,.334,32.87,40.05,slots[:13]),(32.87,40.05,33.48,72.85,slots[13:])]):
        length=math.hypot(x1-x0,y1-y0)
        f=P(x0,y0,atan2(y1-y0,x1-x0))
        xs=[(x-y0)*length/(y1-y0) for x in rows]
        windows(f,0 if i else .288,length,xs,'clinker',1.253,1.386)
        if i==0:nameplate(f.sub(.678,.019),'WHITFIELD STREET')
        a=3.901 if not i else 0; b=length-.041 if not i else length-1.468
        screen(f,a,b,U+3*D,13 if not i else 11,1,'New York')
        penthouse(f,1.212 if not i else 0,length-(.001 if not i else 1.258),15 if not i else 12)
        # Projecting floor at z=4. Recess the lobby, no falsely raised street grid.
        g0=1.19 if not i else 1.564
        g1=length-1.968 if not i else length
        f.r(0,length,-5.18,3.807,4.021,10.116,'white','Soffit')
        f.r(0,length,-5.193,15.836,15.974,10.187,'deck','Roof deck')
        f.r(1.396 if not i else 0,length-(.017 if not i else 1.404),-5.067,18.872,19.075,7.731,'grit','Roof felt')
        if not i:
            q=f.sub(0,-1.162)
            q.r(g0,g1,-.102,.025,.721,.221,'clinker','Low wall')
            q.r(g0,g1,-.103,3.454,3.859,.218,'cream','Head')
            for l,r in zip(bays(g0-3.039,g1-3.039,6),bays(g0+3.039,g1+3.039,6)):
                # Columns and return reveals do not protrude into Whitfield Street.
                c=(l+r)*.5
                tray(q,c,-.012,2.086,5.661,2.798,6,2,'mullion','shade',.059,.098)
                q.b(c-2.845,.038,2.077,.379,.211,2.86,'buff','Masonry pier')
                q.post(c-2.863,.713,.036,3.807,.188,'white','Pilotis',18)
            q.r(g0,g1,-.277,.541,3.667,.124,'stock','Shadow wall')
        else:
            q=f.sub(0,-1.119)
            windows(q,g0,g1,bays(g0+.116,g1-.124,10),'buff',1.903,.674,1,.023,3.811,.776,False)
            q.r(g0,g1,.02,2.352,2.426,.103,'cream','Projecting cill')
            q.r(g0,g1,.041,.007,.293,.171,'clinker','Lower plinth')
    # The smooth rear elevation is interrupted at the original crossing.
    group('17   New York  •  inner court')
    p=P(22.631,72.849,-pi/2)
    windows(p,.057,61.312,bays(.121,61.202,23),'stock',1.342,1.388)
    penthouse(p,1.201,61.67,22)
    for l,r in ((0.,31.253),(34.765,61.311)):
        windows(p,l,r,bays(l+.098,r-.063,round((r-l)/3.458)),'buff',2.563,1.843,1,.087,3.925,.548,False)
        p.slot('gutter',l+.21,.031,.211,(1,1,15.678))
    # Keep the historic servicing gap at grade below a continuous brick wall.
    sl(22.573,32.91,38.084,41.593,-.118,.096,'grit','Covered way')
    sl(22.599,32.916,38.074,41.623,3.694,3.802,'soffit','Crossing head')
    for y in (38.043,41.629):A.b(27.21,-y,1.929,9.077,.126,3.733,'buff','Reveal')
    # The covered way is open in the visitor file, with the gate leaves parked.
    for y in (38.195,41.482):
        q=P(31.951,y)
        q.frame(0,0,1.879,1.718,3.444,.053,.066,'navy','Folded gate')
        for j in range(12):q.b((j-5.5)*.128,0,1.887,.021,.021,3.407,'blue','Infill')
    q=P(28.087,72.851,pi)
    windows(q,-5.137,5.189,bays(-5.097,5.128,4),'clinker')
    q.b(0,-.121,1.917,10.429,.247,3.823,'buff','Return')
    penthouse(q,-4.121,4.297,3)
    q=P(22.64,5.609,-pi/2)
    q.r(-5.979,3.041,-.095,U,V,.197,'stock','Stair return')
    sl(22.571,23.779,2.78,3.001,U,V,'stock')
    sl(22.675,23.791,2.839,11.681,15.863,V,'grit')
    group('18   Roof plant and parapets')
    tank(27.48,8.378,5.231,9.073,19.031,2.403)
    tank(27.816,57.391,5.233,12.314,19.064,2.293)
    tank(-26.988,21.492,4.461,6.112,19.064,2.202)
    tank(-9.748,5.128,5.167,3.641,19.061,1.869)
    for i in range(4):
        y=46.121+2.35*i
        A.b(30.754,-y,19.742,1.623,1.796,1.367,'mullion','Fan housing')
        A.b(31.579,-y,19.721,.037,1.461,.956,'steel','Grille')
        for j in range(12):A.b(31.613,-y,19.278+j*.08,.042,1.49,.021,'zinc','Blade')
    for x,y in [(31.474,2.836),(31.021,69.933)]:
        A.post(x,-y,19.085,22.611,.057,'steel','Mast',10)
        A.b(x,-y,21.697,.419,.178,1.702,'enamel','Panel',.016)
        for side in (-1,1):A.rod((x+.702*side,-y-.481,19.056),(x,-y,20.917),.032,'steel','Stay')
        A.rod((x,-y,20.45),(x+1.326,-y-.643,19.048),.032,'rubber','Lead')

def build():
    R.seed(273)
    kits()
    maple_base()
    london()
    paris()
    york()

