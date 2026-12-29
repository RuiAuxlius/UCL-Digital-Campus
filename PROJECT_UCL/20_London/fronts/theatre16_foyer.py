"""The entrance foyer, glazed portal and light over the ticket windows.
Stair feet and landings are fixed to the existing public walking paths.
"""
from theatre16_parts import *

def vestibule():
    # Small quarry pavers and folded brass edges. No step level changes
    # apart from the few millimetres of finish.
    rng=Random(1972)
    def colour():return rng.choice(('Soot','Flint','Iron','Ash','DarkBrick','Flint','Ash'))
    for j in range(7):
        z=V+(G-V)*(j+1)/7;y=89.667-j*.294
        for i in range(55):
            x=8.456+(i+.5)*4.117/55.
            B(x,y+.004,z-.087,.071,.013,.13,colour(),'Clay riser')
            B(x,y-.183,z+.002,.071,.216,.006,colour(),'Quarry paver')
        B(10.514,y-.031,z+.006,4.115,.078,.009,'Gilt','Threshold cap')
        B(10.514,y+.011,z-.013,4.115,.009,.046,'Brass','Turned edge')
        for v in (.017,.034,.051):
            B(10.514,y-v,z+.011,4.104,.003,.002,'Bronze','Score')
        if j in (0,3,6):
            for x in (8.611,10.54,12.424):
                C(x,y-.156,z+.015,.047,.018,'Gilt','Brass collar',12)
    for i in range(34):
        for j in range(7):
            x=8.311+(i+.5)*.1334
            y=89.672+(j+.5)*.2137
            B(x,y,V+.002,.129,.209,.005,colour(),'Lobby setts')
    # Bare terra-cotta brick returns at the end of the flight and glazed
    # balustrade spigots. The photograph locates the spigots behind the brass.
    q=F(8.422,89.284,pi/2)
    for j in range(13):
        for i in range(7):
            u=(i-3)*.222+(.101 if j%2 else 0.)
            q.b(u,.009,V+.038+j*.079,.215,.022,.073,colour(),'Brick return')
    for y in (88.51,89.46,90.62):
        for u in (-.043,.043):
            B(8.239+u,y,G+.222,.016,.132,.321,'Nickel','Clamp')
            for z in (.131,.313):R((8.239+u-.013,y,G+z),(8.239+u+.013,y,G+z),.012,'Tin','Pin',9)
        C(8.255,y,G+.01,.078,.02,'Steel','Foot',16)
    B(8.238,89.593,G+.976,.047,2.762,.023,'Gilt','Capping')
    # Solids for the entrance floor. Warm, broad laid bays with a narrow joint.
    for l,r,a,b in [(8.319,12.805,84.976,87.599),(12.803,14.33,84.977,88.562),
                    (9.651,13.786,82.62,84.974),(5.591,8.318,85.041,88.207)]:
        nx=round((r-l)/.837);ny=round((b-a)/.77)
        for i in range(nx):
            for j in range(ny):
                x=l+(r-l)*(i+.5)/nx
                y=a+(b-a)*(j+.5)/ny
                B(x,y,G+.001,(r-l)/nx-.003,(b-a)/ny-.003,.004,'PearlFloor'if(i+j)%5 else 'Floor','Limestone')
    # Satin enamel columns and black skirtings with a separate metal return.
    for x,y in ((8.227,88.172),(13.364,88.072),(7.817,85.411)):
        for j in range(4):
            f=F(x,y,j*pi/2)
            t=.176 if j%2 else .184
            f.b(0,t,3.881,.352 if j%2 else .336,.014,3.8,'White','Column face')
            f.b(0,t+.011,G+.09,.388 if j%2 else .371,.017,.179,'Casing','Plinth')
            f.b(0,t+.018,G+.181,.386 if j%2 else .37,.009,.012,'Satin','Skirt')
            for k in (-1,1):f.b(k*.167,t+.001,3.881,.007,.013,3.802,'Mushroom','Arris')
    # Pin lights are let directly into the dark ceiling over the counter.
    B(10.682,86.939,5.859,5.918,3.902,.056,'Slag','Ceiling shadow')
    for i in range(12):
        x=7.856+(i+.5)*.483
        for j in range(7):
            y=85.184+(j+.5)*.501
            C(x,y,5.722,.036,.152,'Dusk','Sleeve',10)
            C(x,y,5.646,.036,.019,'Gold','Recess',12)
            C(x,y,5.63,.025,.016,'Opal','Glowing face',10)
    for x in (8.665,10.499,12.338):
        B(x,89.951,5.877,.048,1.997,.035,'Satin','Light trough')
        B(x,89.951,5.856,.027,1.96,.011,'Milk','Ceiling strip')
    brass()
    brick_wall(F(7.547,85.008,pi),-2.082,2.017,G,5.787,2026)
    # Cast brass sill under the internal gallery windows.
    B(7.301,85.083,5.58,3.579,.136,.092,'Pewter','Wall slot')
    B(7.301,85.144,5.533,3.509,.021,.012,'Opal','Wall wash')
    for u in (-1.641,-1.285,1.234,1.683):
        B(7.301+u,85.079,5.61,.024,.162,.123,'Tin','Bracket')

def brass():
    rise=(G-V)/7
    t=atan2(rise,.294)
    # Station the top and centre rails to the steps, with truly swept ends
    # and a diffused section along the underside of the two inner returns.
    for x in (8.611,10.54,12.424):
        rd=.122
        a=89.667-.53*.294
        b=a-6*.294
        base=V+rise
        for j in (0,3,6):
            y=a-j*.294
            z=base+j*rise
            C(x,y,z+.452,.014,.913,'Gold','Standard',12)
            for h in (.43,.883):
                C(x,y,z+h,.023,.038,'Brass','Rail sleeve',13)
                R((x-.023,y,z+h),(x+.024,y,z+h),.005,'Gilt','Bolt',7)
        for h,r in[(.91,.0245),(.431,.0117)]:
            z=base+h
            Z=G+h
            # Fourteen sampling stations at each bent return. Blend the
            # pitched line to the short horizontal landing with easing radii.
            first=[(x,a+.156+rd*sin(j*pi/15),z-rd*(1+cos(j*pi/15))-.018)
                   for j in range(16)]
            last=[(x,b-.155-rd*sin(j*pi/15),Z-rd*(1-cos(j*pi/15))+.018)
                  for j in range(16)]
            q=[(x,a,z-.264),*first,(x,a+.026,z-.018),(x,a,z),(x,b,Z),
               (x,b-.026,Z+.018),*last,(x,b,Z-.226)]
            if h<.6:q=[(x,a,z),(x,b,Z)]
            pipe(q,r,'Gold','Continuous rail',16 if r>.02 else 9)
            if h>.6:
                for j in (1.1,4.8):
                    y=a-.294*j;z0=z+rise*j
                    R((x,y,z0),(x,y-.026,z0+.026*rise/.294),.027,'Gilt','Slip ring',14)
                R((x,a-.024,z-.014),(x,b+.024,Z-.039),.0035,'Honey','Concealed light',7)

def handbill(q,z,i):
    # Original miniature programme art for a fictional series. The artwork is
    # all scene geometry, including the DM Sans letter transfers.
    names=('AIR','BACH','HUSH','FLUX','MOTH','BELL','ARIA')
    fg=('Paper','Chalk','Paper','Ink','Paper','Paper','Blue')[i]
    bg=('Blue','Magenta','Teal','Coral','Ultramarine','Scarlet','Dusty')[i]
    hi=('Cyan','Yellow','Copper','Magenta','Lilac','Coral','Paper')[i]
    q.b(0,.105,z,.135,.026,.196,'Chalk','Leaf edges',.0014)
    q.b(0,.121,z,.136,.007,.197,bg,'Programme')
    q.b(-.062,.127,z,.004,.002,.194,hi,'Spine')
    if i%2:
        for j in range(8):
            a=j*tau/8
            q.disc(.025*cos(a),.125+j*.0006,z+.025*sin(a),.017,.0012,hi,'Rosette',9)
        q.disc(0,.132,z,.013,.001,fg,'Centre',10)
    else:
        for j in range(13):
            h=.013+.047*(.5+.5*cos(j*.65+.78*i))
            q.b((j-6)*.0082,.126,z-.033+.5*h,.004,.002,h,hi,'Waveform')
    q.text(.002,.127,z+.064,names[i],.028,fg,.068,.001,.11,front=True)
    for j in range(3):
        q.b(-.018,.127,z-.056-j*.009,.058+.013*cos(j*2),.001,.003,fg,'Type')
    q.b(.053,.127,z-.065,.012,.002,.019,hi,'Ticket')
    q.b(0,.145,z-.087,.15,.006,.027,'FlintGlass','Brochure stop')
    q.b(0,.147,z-.075,.149,.006,.002,'Satin','Polished edge')

def booth(q):
    # Close silvered blinds above the window, then break the panes at both
    # transaction recesses. The timber and metal stops have separate reveals.
    for a,b,open_ in ((-1.595,-.414,False),(-.414,.091,True),(.091,.914,False),(.914,1.352,True)):
        y=(a+b)*.5; w=b-a-.038
        z=2.995 if open_ else 2.834
        q.b(y,.004,(4.282+z)/2,w,.014,4.282-z,'FlintGlass','Ticket glass')
        q.b(y,.016,4.243,w,.057,.051,'Nickel','Roller track')
        for i in range(3):
            q.b(y,-.043,4.21-i*.022,w,.041,.014,'Ecru','Rolled blind',tilt=-.14)
        for u in (a+.061,b-.064):
            q.b(u,.026,4.194,.013,.048,.043,'Tin','Rear bracket')
            q.b(u,.015,3.625,.0018,.003,1.143,'Nickel','Wire')
        if not open_:
            q.b(y,.018,2.903,w,.004,.157,'Frost','Acid-etched privacy strip')
        else:
            for u in (a+.069,b-.069):
                q.b(u,.137,2.879,.039,.151,.125,'Ecru','Blotter',tilt=.23)
                q.b(u,.209,2.868,.041,.018,.098,'Satin','Blotter end')
    # A second low room behind the screen. Keep the old desk, bar stools and
    # workstations. Their screens face the staff, their backs face the hall.
    q.b(0,-.674,4.369,3.314,1.383,.033,'Ecru','Lower soffit')
    q.b(0,-.223,2.714,3.245,.318,.194,'Mushroom','Desk trunk')
    for u in (-1.062,-.498,.059,.62,1.179):
        q.b(u,-.666,4.35,.009,1.341,.009,'Nickel','Tee')
    for t in (-.428,-.981):
        q.b(0,t,4.348,3.276,.008,.009,'Nickel','Tee')
    for u in (-.597,.612):
        x,y,z=q.p(u,-.838,4.344)
        C(x,y,z-.056,.017,.117,'Nickel','Suspension',10)
        C(x,y,z-.112,.124,.04,'Mushroom','Pendant',24,.107)
        C(x,y,z-.138,.115,.018,'Milk','Diffuser',24,.12)
    q.b(0,-1.333,2.991,3.186,.084,.142,'Ecru','Conduit')
    for i in (-1.296,-1.167,-.342,.362,.472,1.289):
        q.b(i,-1.283,2.994,.086,.016,.086,'White','Faceplate')
        for t,h in ((-.016,-.008),(.016,-.008),(0,.018)):
            q.b(i+t,-1.275,2.994+h,.008,.003,.011,'Rack','Socket')
    for u in (-.342,.472):
        q.b(u,-1.256,3.001,.036,.059,.038,'Casing','Moulded plug')
        q.line([(u,-1.255,3.001),(u,-1.197,2.987),(u+.019,-1.232,2.752),
                (u-.046,-1.258,2.531),(u-.119,-1.009,2.437)],.0047,'Lead','Desk lead')
    for u in (-.962,.781):
        q.b(u,-.444,2.977,.484,.029,.279,'Rack','Rear monitor cover',.005)
        q.b(u,-.417,2.967,.196,.036,.169,'Lacquer','VESA box',.006)
        q.disc(u,-.396,2.98,.033,.005,'Rim','Badge',14)
        for j in range(18):q.b(u+(j-8.5)*.022,-.428,3.076,.014,.004,.021,'Lacquer','Cooling')
        q.b(u,-.451,2.742,.048,.044,.251,'Rim','Pedestal')
        # Low rounded task chair behind the workstation.
        p=[(u-.213,2.242),(u+.213,2.242)]+[(u+.213*cos(j*pi/12),2.598+.153*sin(j*pi/12)) for j in range(13)]
        q.poly(p,-1.334,-1.272,'Shell','Bent chair back')
    # Beside the terminal, a headset on its stand and a gooseneck microphone.
    u=-.204
    q.b(u,-.61,2.657,.171,.102,.034,'Rack','Foot')
    q.r((u,-.61,2.658),(u,-.61,3.113),.011,'Tin','Cradle')
    q.b(u,-.611,3.122,.092,.05,.011,'Zinc','Top')
    p=[q.p(u+.112*cos(j*pi/14),-.611,3.014+.119*sin(j*pi/14))for j in range(15)]
    pipe(p,.0087,'Shell','Headband',8)
    for s in (-1,1):
        q.r((u+s*.112,-.611,3.017),(u+s*.104,-.611,2.966),.007,'Tin','Slider')
        q.r((u+s*.074,-.611,2.956),(u+s*.126,-.611,2.956),.043,'Rack','Earcup',14,.036)
    q.line([(u+.113,-.611,2.94),(u+.132,-.563,2.841),(u+.101,-.629,2.79),(u+.115,-.721,2.654)],.003,'Lead')
    p=[q.p(a,b,c)for a,b,c in ((.272,-.375,2.632),(.279,-.371,3.038),(.285,-.376,3.145),
        (.291,-.393,3.178),(.311,-.431,3.187),(.383,-.563,3.197))]
    pipe(p,.0047,'Nickel','Intercom',7)
    q.r((.382,-.561,3.198),(.402,-.599,3.199),.011,'Ecru','Microphone',10,.015)
    # Clock and programme frames on the pale wall behind the counter.
    p=q.turn(-1.454,-1.375)
    z=3.698
    p.disc(0,.006,z,.123,.047,'Lacquer','Wall clock',32)
    p.disc(0,.053,z,.106,.002,'Print','Clock face',32)
    for j in range(12):
        c=cos(j*pi/6); s=sin(j*pi/6)
        p.r((.083*c,.057,z+.083*s),(.096*c,.057,z+.096*s),.003,'Ink','Hour',5)
    p.r((0,.059,z),(-.054,.059,z+.041),.0038,'Ink','Hours',6)
    p.r((0,.061,z),(.068,.061,z+.045),.0027,'Ink','Minutes',6)
    p.disc(0,.065,z,.006,.003,'Red','Hub',7)
    for j,u in enumerate((-.35,.192)):
        p=q.turn(u,-1.353)
        p.b(0,0,3.581,.506,.04,.833,'Rack','Poster')
        p.b(0,.023,3.581,.47,.012,.794,'Paper'if j==0 else 'Blue','Print')
        if j==0:
            for r,value in enumerate(('THIS','SEASON')):
                p.text(-.054,.032,3.892-r*.079,value,.078,'Ink',.03,maxw=.318,front=True)
            for r in range(4):
                for k in range(5):
                    m=('Copper','Teal','Pool','Scarlet','Blue','Magenta','Yellow')[(r*2+k*5)%7]
                    p.b((k-2)*.088,.032,3.666-r*.105,.085,.003,.102,m,'Listings')
                    p.disc((k-2)*.088,.034,3.677-r*.105,.019,.003,'Ink' if k%2 else 'Paper','Campaign',7)
            for r in range(4):
                p.b(-.066,.032,3.271-.015*r,.26+.034*sin(r),.004,.006,'Ink','Credit')
        else:
            p.disc(0,.031,3.622,.206,.004,'Dusty','Sphere',28)
            for r in range(11):
                a=r*pi/6
                p.disc(.093*cos(a),.038+.0009*r,3.622+.115*sin(a),.066,.002,'Coral'if r%2 else'Scarlet','Colour',14)
            p.text(.001,.032,3.297,'SOUND',.076,'Print',.183,maxw=.391,front=True)

def boxoffice():
    q=F(13.994,86.846,-pi/2)
    # Veneer changes at actual board intervals. The warm light below the
    # soffit strikes the slats, while the coloured blade is a distinct fitting.
    for i in range(15):
        u=(i-7)*.233
        m=('Veneer','Fruit','Alder','Teak','Oak')[i%5]
        q.b(u,.169,5.095,.231,.026,1.543,m,'Book-matched veneer')
        q.b(u-.114,.182,5.099,.004,.003,1.533,'Heart','Kerf')
        q.b(u,.186,4.401,.231,.008,.081,'Edge','Warm reveal')
        q.b(u,.193,4.359,.231,.008,.023,'Honey','Lining')
    q.b(0,.228,4.329,3.554,.108,.035,'Fruit','Cornice')
    q.b(0,.247,4.351,3.527,.052,.009,'Amber','Cornice wash')
    q.b(0,.243,G+.984,3.446,.066,.065,'Alder','Timber ledge',.003)
    q.b(0,.238,G+.958,3.417,.069,.021,'Heart','Drop')
    q.b(0,.215,G+.947,3.409,.074,.006,'Amber','Desk strip')
    for i in range(44):
        u=(i-21.5)*(3.243/44)
        q.b(u,.079,G+.501,.041,.012,.798,
             ('Veneer','Chestnut','Alder','Oak','Cedar')[i%5],'Fluted apron')
        q.b(u,.086,G+.854,.041,.003,.091,'Amberwood','Warm lining')
    q.b(0,.086,G+.063,3.392,.068,.125,'Rack','Foot')
    # Ticket screens, the two shallow transaction trays and tiny ironmongery.
    booth(q)
    for i,u in enumerate((-1.595,-.414,.091,.914,1.352,1.595)):
        q.b(u,.012,3.536,.046,.122,1.476,'Alder','Mullion')
        q.b(u,.078,3.536,.036,.018,1.476,'Heart','Stop')
        q.b(u+.02,.059,3.536,.007,.009,1.465,'Bronze','Seal')
        for h in (2.894,4.193):
            q.disc(u,.088,h,.008,.006,'Gold','Pin',8)
    for centre in (-.16,1.127):
        q.b(centre,.041,3.004,.367,.037,.023,'Teak','Bottom rail')
        for s in (-1,1):
            q.b(centre+s*.176,.037,3.631,.018,.026,1.256,'Heart','Glazing bead')
            q.b(centre+s*.169,.129,2.841,.027,.147,.053,'Brass','Tray cheek',tilt=-.26)
        q.b(centre,.12,2.821,.334,.193,.014,'Tin','Tray')
        q.b(centre,.124,2.829,.253,.123,.007,'Bronze','Recess')
        q.r((centre-.142,.042,3.316),(centre+.078,.042,3.315),.005,'Nickel','Screen bar',7)
        q.disc(centre+.078,.032,3.315,.009,.021,'Tin','Stop',8)
    # Small pair of queue signs and the blue hearing-loop notice.
    p=q.turn(-1.38,.046)
    p.b(0,0,3.523,.266,.019,.169,'Ink','Notice')
    p.b(0,.012,3.523,.253,.005,.159,'Paper','Paper')
    p.text(0,.016,3.564,'BOX OFFICE',.023,'Ink',.062,maxw=.22,front=True)
    for j in range(4):p.b(0,.016,3.536-j*.016,.149+.051*cos(2*j),.002,.004,'SmokeGrey','Fine type')
    p.b(0,.011,3.288,.115,.006,.113,'Ultramarine','Induction loop')
    p.text(.026,.016,3.269,'T',.039,'Paper',.02)
    p.r((-.045,.017,3.247),(.039,.017,3.331),.0027,'Paper','Loop',5)
    p.line([(-.009+.02*cos(j*.3),.017,3.298+.021*sin(j*.3))for j in range(15)],.0022,'Paper','Ear',5)
    for j,u in enumerate((-1.101,-.905,-.614,.198,.386,.612,.812)):
        handbill(q.turn(u,.041,(j%3-1)*.076),2.916,j)
    # The 2026 signs are set as one continuous sideways line, read downwards.
    q=q.turn(1.472,.339)
    q.b(0,0,3.883,.413,.125,3.984,'Cedar','Tall box')
    q.b(0,.067,3.883,.372,.014,3.94,'Rosebud','Acrylic edge')
    q.b(0,.076,3.883,.33,.009,3.927,'Pink','Backlit face')
    for s in (-1,1):
        q.b(s*.182,.078,3.882,.014,.028,3.962,'Alder','Stile')
        q.b(s*.168,.089,3.882,.005,.009,3.961,'Bronze','Seal')
    q.text(0,.085,4.923,'BOX OFFICE',.216,'Milk',.123,.005,1.643,-pi/2)
    q.b(0,.082,4.002,.35,.009,.007,'Ink','Joint')
    q.b(0,.042,G+.059,.419,.177,.121,'Rack','Plinth')
    for z in (1.973,3.973,4.025,5.786):
        for s in (-1,1):q.disc(s*.18,.092,z,.006,.004,'Tin','Screw',7)


def portal():
    # Timber structure and high glass fanlight in the 2018 foyer. Height
    # increases only in the pocket over the gallery. The gym floor stays put.
    f=F(11.761,82.612,pi)
    f.b(0,.037,4.732,4.169,.223,.394,'Veneer','Lintel')
    f.b(0,.156,4.745,4.146,.021,.341,'Alder','Veneer')
    for j in range(13):
        f.b((j-6)*.311,.167,4.745,.0023,.003,.339,'Grain','Joint')
    f.b(0,.151,4.56,4.166,.042,.041,'Heart','Lower arris')
    f.b(0,.171,4.586,4.149,.014,.021,'Brass','Underline')
    f.b(0,.134,4.934,4.167,.078,.053,'Edge','Upper arris')
    # Raised dark bronze letters over the portal. The glazed opening above
    # them is the feature most easily lost in a first-person view.
    f.text(0,.174,4.752,'THEATRE',.31,'Slag',.439,.039,2.997)
    f.text(0,.214,4.753,'THEATRE',.31,'Lacquer',.439,.006,2.997)
    for s in (-1,1):
        for j in range(3):
            f.b(s*(1.952+.056*j),.076,5.899,.055,.174,2.025,
                ('Oak','Grain','Veneer')[j],'Window return')
        f.b(s*1.916,.082,5.896,.024,.067,1.914,'Gasket','Glazing channel')
        f.b(s*1.914,.093,5.896,.009,.069,1.902,'Nickel','Bead')
        f.b(s*2.063,.019,3.167,.069,.19,2.738,'Grain','Return')
        f.b(s*2.051,.122,3.167,.033,.025,2.738,'Oak','Arris')
        f.b(s*1.938,.083,3.176,.034,.022,2.72,'Bronze','Strip')
    f.b(0,.059,6.915,4.177,.202,.145,'Alder','Head')
    f.b(0,.038,5.897,3.818,.019,1.899,'FlintGlass','High light')
    f.b(0,.01,4.974,3.887,.128,.039,'Dusk','Channel')
    for s in (-1,1):
        f.b(s*1.006,.047,4.389,1.336,.114,.056,'Bronze','Overhead stop')
        f.b(s*1.006,.108,4.387,.401,.02,.033,'Nickel','Closer')
    # One working handle on both sides of each leaf. No spindle crosses
    # the open route. Bolt patterns sit on the inside of the wood.
    for l in (-1,1):
        for s in (-1,1):
            h=f.turn(l*1.006+s*.855,0,s*pi/2)
            for y in (.074,-.074):
                h.b(-s*.429,y,G+1.028,.716,.034,.055,'Brass','Push bar',.003)
            h.b(-s*.429,.03,G+.092,.752,.022,.169,'Bronze','Foot')
            h.b(-s*.429,-.031,G+.092,.751,.021,.172,'Brass','Foot')
            for x in (.109,.711):
                h.r((-s*x,-.069,G+1.028),(-s*x,.069,G+1.028),.015,'Gold','Bar end',9)
            for h0 in (.34,1.893,2.331):
                p=h.p(-s*.025,.019,G+h0)
                C(*p,.024,.176,'Nickel','Hinge',10)
                C(*p,.027,.022,'Bronze','Hinge ring',10)
    # Veneer baffles and felt return to the lower foyer ceiling.
    W(9.647,13.806,75.461,84.972,6.997,7.166,'Mushroom','Raised soffit')
    W(9.563,9.715,75.518,84.968,6.104,7.156,'Brick','Return')
    W(13.754,13.877,75.516,84.923,6.106,7.162,'White','Return')
    W(9.675,13.821,75.485,75.58,6.432,7.026,'Ecru','Lintel')
    W(9.675,13.803,84.879,84.959,5.901,7.111,'Mushroom','Return')
    for i in range(46):
        x=9.749+i*.088
        B(x,83.754,6.921,.051,2.312,.151,
          ('Bole','Chestnut','Alder','Heart','Bole','Cedar')[i%6],'Coffered soffit')
    for j in range(5):
        y=76.169+j*1.378
        B(11.756,y,6.874,3.922,1.16,.164,'White','Ceiling field')
        B(11.756,y-.61,6.901,3.938,.113,.154,'Casing','Shadow line')
        for x in (10.757,11.756,12.754):
            for d in (-.091,.091):
                spot(x+d,y,6.791,.049,'Opal','Twin downlight')
        for i in (-1,1):
            B(11.756+i*1.935,y,6.735,.07,1.22,.163,'Ecru','Cove')
    for k in range(4):
        for i in range(3):spot(10.224+.962*k,83.093+.664*i,6.848,.034)
    # A slim entrance indicator and lacquered green shuttered box.
    for x in (9.803,13.687):
        q=F(x,82.821,pi)
        q.b(0,0,4.587,.085,.108,.071,'Lacquer','Magnet')
        q.disc(0,.055,4.586,.012,.006,'Mint','Pilot',10)

def brick_wall(f,a,b,z,Z,seed,tones=None):
    # Half-lap courses. Separate planes for the exposed cut and the perpend.
    rng=Random(seed)
    if tones is None:tones=['Mocha','Coffee','DarkBrick','Flint','Chocolate','WalnutBrick']
    h=.075;w=.223
    n=round((Z-z)/h)
    for j in range(n):
        z0=z+(Z-z)*(j+.5)/n
        offset=.5*w if j%2 else 0.
        for i in range(round((b-a)/w)+2):
            s=max(a,a-offset+i*w)
            e=min(b,a-offset+(i+1)*w)
            if e-s<.017:continue
            f.b((s+e)*.5,.003+rng.uniform(.0003,.003),z0,e-s-.006,.028,(Z-z)/n-.007,
                rng.choice(tones),'Vitrified brick')
def gallery():
    # Dark west brick and glazed white east lining as seen through the doors.
    # Keep the existing public route and the prints beyond this threshold.
    a=F(10.043,79.768,pi/2)
    a.b(0,-.043,4.416,5.593,.077,5.235,'Pewter','Bed')
    brick_wall(a,-2.791,2.792,G,6.978,2018)
    b=F(13.572,79.762,-pi/2)
    b.b(0,-.055,4.412,5.633,.103,5.224,'White','Backing')
    for i in range(6):
        u=(i-2.5)*.933
        b.b(u,.005,3.442,.928,.028,3.281,'White' if i%3 else 'Ecru','Interior lining')
        b.b(u,.027,3.442,.925,.017,3.279,'WarmGlass','Glazed lining')
        b.b(u,.026,1.864,.926,.016,.112,'Tin','Foot')
        b.b(u+.463,.021,3.445,.008,.036,3.274,'Mushroom','Channel')
    b.b(0,.045,5.979,5.582,.146,1.815,'Heart','Dark backing')
    for i in range(94):
        b.b((i-46.5)*.0595,.132,5.982,.033,.06,1.819,
             ('Cedar','Veneer','Teak','Bole')[i%4],'Screen')
    b.b(0,.139,5.078,5.588,.093,.041,'Alder','Cap')
    W(9.615,10.05,82.488,82.57,G,6.841,'Grain','West return cheek')
    W(13.564,13.85,82.488,82.57,G,6.841,'Grain','East return cheek')
    # Small, metal-finished railing details and a real shallow return.
    for f,s in ((a,1),(b,-1)):
        z=G+.945
        f.r((-2.539,.116,z),(2.539,.116,z),.025,'Gold','Handrail',12)
        for i in range(7):
            x=(i-3)*.8279
            f.disc(x,.03,z-.119,.044,.011,'Brass','Wall button',10)
            f.line([(x,.045,z-.118),(x,.09,z-.118),(x,.108,z-.11),(x,.116,z-.089),(x,.116,z-.018)],.009,'Brass','Clip',7)
        for i in (-1,1):
            f.line([(i*(2.538+.074*sin(t)),.116,z-.074*(1-cos(t)))for t in [j*pi/11 for j in range(12)]],
                  .025,'Gold','Turn',10)
        for u in (-2.492,-1.038,1.124,2.468):
            f.r((u,.213,6.253),(u,.061,6.115),.062,'Tin','Wash light',12)
            f.r((u,.187,6.202),(u,.156,6.166),.066,'Honey','Glass',12)
    # Between the two sections, the narrow white beam and brick reveals
    # following the actual change of finish.
    for x in (9.993,13.579):
        B(x,76.923,4.254,.16,.093,4.871,'Ecru','Return')
    for j in range(7):
        y=75.647-.285*j;z=G+.14*(j+1)
        B(11.245,y-.046,z+.009,4.97,.073,.009,'Gilt','Brass nosing')
        B(11.245,y+.002,z-.016,4.97,.015,.046,'Brass','Turn')
        B(11.245,y-.151,z+.004,4.975,.18,.009,'Pepper','Stair runner')
    for x in (9.958,11.566,13.29):
        B(x,77.339,6.702,.045,2.715,.098,'White','Batten')
        for y in (76.436,77.397,78.311):
            C(x,y,6.644,.034,.032,'Opal','Spot',12)

def landing():
    # Public corridor after the doors. The gallery carpet meets the
    # entrance mat at a brass strip and turns at the first flight.
    W(9.618,13.834,75.648,81.291,G+.0009,G+.006,'Sisal','Foyer carpet')
    B(11.721,81.287,G+.008,4.194,.021,.004,'Rail','Carpet strip')
    for i in range(7):
        y=75.655+i*.797
        B(11.831,y,G+.006,3.284,.002,.001,'Pepper','Seam')
    # A bank of translucent blocks at the return of the stalls bar.
    q=F(13.735,74.975,-pi/2)
    q.b(0,-.024,4.664,1.993,.089,3.163,'White','Block wall')
    for i in range(8):
        u=(i-3.5)*.236
        for j in range(12):
            z=3.392+.234*j
            q.b(u,.022,z,.226,.047,.225,'Reeded','Glass block')
            q.frame(u,.054,z,.213,.017,.206,.012,'Ecru','Block return')
            q.b(u+.048,.066,z+.071,.046,.005,.008,'White','Shoulder')
    q.b(.002,.069,3.216,1.993,.111,.103,'Tin','Block sill')
    # Slightly recessed rectangular ceiling pockets, ventilation slots and
    # paired downlights in the view from the theatre threshold.
    for i in range(4):
        y=74.682-2.667*i
        for s in(-1,1):
            x=11.28+2.11*s
            B(x,y,6.512,.384,2.679,.179,'White','Soffit')
            B(x-.189*s,y,6.536,.009,2.677,.024,'Pewter','Reveal')
            for dy in (-.661,.661):
                spot(x-s*.498,y+dy,6.596,.053,'Opal')
        B(11.263,y-1.31,6.541,4.209,.106,.113,'White','Recess')
        B(11.278,y-.712,6.572,1.039,.164,.055,'Pewter','Air return')
        for j in range(7):B(11.277,y-.772+j*.02,6.543,1.004,.01,.009,'Mushroom','Grille')
    # Right-hand brick return and dark velvet light-traps at the public
    # entry doors. Keep the curtains open to the existing clear width.
    wall=F(8.784,72.817,pi/2)
    wall.b(0,-.019,4.597,4.946,.071,3.893,'Pewter','Joint')
    brick_wall(wall,-2.411,2.477,2.698,6.515,1985)
    for y,z in ((69.521,2.775),(66.965,3.247),(62.162,M)):
        q=F(8.794,y,pi/2)
        q.b(0,.109,z+2.318,1.975,.129,.059,'Dark','Pelmet')
        q.r((-.97,.166,z+2.302),(.97,.166,z+2.302),.011,'Gold','Curtain rail',8)
        for s in(-1,1):
            for k in range(4):
                u=s*(.817+k*.049)
                q.disc(u,.145,z+2.289,.021,.032,'Gold','Runner',9)
                t=.133+(.019 if k%2 else 0.)
                q.b(u,t,z+1.191,.047,.104,2.217,'Burgundy','Fold')
                q.r((u,t+.052,z+2.277),(u,t+.067,z+.079),.026,'Crimson','Velvet return',8,.03)
            q.b(s*.894,.164,z+.078,.196,.093,.016,'Welt','Hem')
    # Folded access platform at the brick wall beside the lowest flight.
    # Shape inferred from the public guide photographs. No operating model.
    x=9.182; y=75.142; z=G+.271
    for i in (1,4,6):
        y0=75.647-.285*i-.138; h=G+.14*(i+1)
        B(x,y0,h+.421,.069,.113,.856,'Lacquer','Standard')
        B(x,y0,h+.024,.147,.218,.026,'Zinc','Shoe')
        for s in(-1,1):
            C(x+.048*s,y0-.075,h+.041,.012,.014,'Tin','Bolt',6)
    for dz,material,w in ((0,'Zinc',.037),(.073,'Steel',.026),(.393,'Satin',.029)):
        R((x,75.75,G+.503+dz),(x,73.59,G+1.559+dz),w,material,'Stairlift rail',11)
        R((x,73.59,G+1.559+dz),(x,73.28,G+1.559+dz),w,material,'Stairlift return',11)
    spec=F(x+.12,y,pi/2)
    spec.b(0,.017,z+.48,1.043,.181,.884,'Rack','Platform')
    spec.b(0,.119,z+.464,1.044,.046,.787,'Zinc','Cassette')
    for s in(-1,1):
        spec.b(s*.501,.132,z+.477,.048,.106,.801,'Lacquer','Edge')
        spec.disc(s*.458,.173,z+.428,.031,.008,'Alloy','Pivot')
        spec.b(s*.484,.186,z+.481,.012,.008,.623,'Rail','Trim')
    for i in range(3):
        spec.r((-.57,.01+i*.082,z+.912),(.57,.01+i*.082,z+.912),.026,'Lacquer','Folded edge',8)
    spec.b(.302,.149,z+.689,.156,.021,.157,'Mushroom','Control')
    spec.disc(.346,.161,z+.727,.014,.009,'Scarlet','Button')
    spec.disc(.262,.161,z+.727,.014,.009,'Teal','Button')
    for i in range(3):spec.b(.305,.161,z+.68-.016*i,.091,.004,.005,'Rack','Print')
    # White trunking and low reception radiators opposite the staircase.
    q=F(13.531,77.386,-pi/2)
    q.b(0,.026,G+.401,.693,.113,.509,'White','Convectors')
    for i in range(17):
        q.b((i-8)*.038,.089,G+.401,.031,.013,.484,'Mushroom','Heater fin')
    q.b(0,.042,G+.664,.709,.147,.021,'Ecru','Grille')
    for s in(-1,1):
        q.r((.243*s,.057,G+.163),(.243*s,.057,G+.01),.011,'Tin','Pipe',8)

def build():
    group('05 Polished rails and pavers')
    vestibule()
    group('06 Ticket windows and blade')
    boxoffice()
    group('07 Theatre portal')
    portal()
    group('08 Glazed gallery')
    gallery()
    landing()
