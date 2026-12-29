"""Second photographic pass, from the stair details through to the top rail.
All joints use the original walking surface and have a physical section.
"""
from student16_parts import *
from student16_forum import RAMPS
WEST,SEAT,CENTRE,END=31.439,34.043,36.23,38.305

def pointing(x,X0,y,Y0,z,d=.452,w=.904):
    """Track the stagger and trimmed last unit of the existing stone bond.
    A 3–5 mm joint, narrower than the arris-to-arris gap, prevents the
    pale faces merging as soon as the stairs occupy less than a full screen.
    """
    rng=Random(int(2357*x*y))
    tz=z+.00233
    cols=('Pore','Pore','Vein','Soot','Joint')
    for row in range(ceil((Y0-y)/d)):
        v=y+row*d;q=min(Y0,v+d)
        if row:
            box((x+X0)/2,v,tz,X0-x,.00441,.00079,rng.choice(cols),'Pointed bed joint')
        u=x
        while u<X0-.001:
            r=u+w*(.5 if u==x and row%2 else 1.)
            if r>X0-.133:r=X0
            if u>x and q-v>.01:
                box(u,(v+q)/2,tz,.00379,q-v-.00449,.00091,rng.choice(cols),'Cross joint')
            u=r

def ashlar():
    grp('03 The forum / Honed limestone')
    pointing(26.354,46.588,START,87.992,G)
    pointing(31.323,44.139,59.206,TOP,M)
    v=START-9*T
    pointing(WEST,END,v-BREAK,v,G+9*R,.42666667,.8435)
    w=(END-SEAT)/6
    for step in range(18):
        y=START-step*T-(BREAK if step>=9 else 0.)
        z=G+(step+1)*R
        for j in range(6):
            x=SEAT+w*(j+.5)
            # The pale strip sitting above the darker die is the nosing
            # stone. Its projecting arris catches light at a grazing angle.
            box(x,y+.007,z-.008,w-.004,.006,.011,'EdgeStone','Mitred fillet')
            box(x,y+.004,z-.029,w-.004,.005,.004,'Scribe','Honed shadow line')
            box(x,y+.0034,z-R+.0061,w-.004,.0029,.0062,'Ashlar','Filled toe joint')
            # A fine dense grip bar inside the existing dark inset.
            box(x,y-.021,z+.00292,w-.006,.0022,.00065,'Mouse','Aluminium key')
            if j:
                u=SEAT+w*j
                box(u,y+.0032,z-.098,.00367,.0027,.126,'Pore','Riser grout')
                box(u,y-T/2-.028,z+.00232,.0037,T-.062,.00109,'Pore','Tread grout')
    for j in range(6):
        y=START-j*3*T-(BREAK if j>=3 else 0.)
        z=G+(j+1)*3*R
        # A rounded oak lip over the stone face and a tiny recessed rail.
        box(32.741,y+.01,z-.055,2.596,.013,.019,'Umber','Recess below seat')
        box(32.741,y+.027,z-.011,2.59,.009,.012,'Tongue','Seat lip')
        box(32.741,y+.013,z-.07,2.596,.012,.012,'Ashlar','Undercut')
        for u in (32.307,33.175):
            box(u,y+.0081,z-.287,.0048,.005,.423,'Pore','Riser grout')
        box(32.741,y+.0082,z-R*3+.0086,2.598,.0077,.012,'Ashlar','Lower joint')
        # Countersunk fasteners at the front corners of each terrace.
        for x in (WEST+.057,SEAT-.056):
            cyl(x,y-.067,z+.00247,.0081,.0014,'Edge','Oak dowel',10)
            cyl(x,y-.067,z+.00302,.0058,.00064,'Sawn','End grain',10)
    # The landing meets the front of the lowest plinth.
    for x,u,y in ((SEAT,END,START+.0122),(WEST,SEAT,START+.0163)):
        box((x+u)/2,y,G+.0037,u-x,.0101,.0032,'Scribe','Compression seal')

def handrails():
    grp('03 The forum / Paired bent rails and bronze sockets')
    # Photo pp. 5 and 10. The upright is a narrow, dark vertical flat.
    # Radius and the four support centres follow the two retained loops.
    for j,((v,h),(V,H)) in enumerate(zip(RAMPS,RAMPS[1:])):
        rise=H-h
        if rise>0:
            for s in (-1,1):
                x=CENTRE+s*.082
                bar((x,v,h+.927),(x,V,H+.927),.031,.008,'Frame','Bronze lipping')
                bar((x+s*.0149,v,h+.933),(x+s*.0149,V,H+.933),.002,.004,'Hot','Burnished edge')
            for fraction in (.012,.344,.659,.988):
                y=v+fraction*(V-v)
                z=h+fraction*rise+.972
                foot=h+(1+int(fraction*9))*R+.0026
                box(CENTRE,y,foot+.004,.063,.083,.007,'Frame','Inset footplate')
                box(CENTRE,y,foot+.015,.032,.048,.011,'Matte','Socket')
                for s in (-1,1):
                    x=CENTRE+s*.082
                    # Two small domed bolts visible from the side on the
                    # standoff. Washers pick up the overhead lantern.
                    cyl(x,y,z-.065,.0188,.007,'Hot','Saddle boss',10)
                    cyl(x,y,z-.069,.0079,.003,'Inox','Head',8)
                    cyl(x,y,z-.071,.0047,.0016,'Anodised','Keyway',6)
                    rod((CENTRE+.009*s,y,z+.111),(CENTRE+.014*s,y,z+.111),
                        .0051,'Hot','Socket cap',8)
                    cyl(CENTRE+s*.024,y,foot+.0083,.0065,.0014,'Buck','Washer',10)
            # Top and bottom returns have a narrow collar at the spring.
            for y,z in ((v-.047,h+.972+.047*rise/(v-V)),(V+.047,H+.972-.047*rise/(v-V))):
                for s in (-1,1):
                    x=CENTRE+s*.082
                    a=.0021;dy=rise*a/(v-V)
                    rod((x,y+a,z-dy),(x,y-a,z+dy),.02691,'Frame','Radius joint',14)
        # Hand rail at the reading tiers has a secondary bronze flat above
        # and an oak grasp at 930 mm. On the other cheek the light is inset
        # between two lips. Match its rake and make the housing continuous.
        bar((31.42,v,h+.911),(31.42,V,H+.911),.034,.011,'Frame','Carrying flat')
        bar((31.4201,v,h+.943),(31.4201,V,H+.943),.040,.007,'Polished','Eased grip')
        bar((31.383,v,h+1.116),(31.383,V,H+1.116),.038,.013,'Deep','Guard return')
        # Centre of the original strip is x=38.270 and z=1.026.
        for cap in (-1,1):
            elevation=1.026+cap*.0176
            bar((38.273,v,h+elevation),(38.273,V,H+elevation),.021,.012,'Matte','Light channel')
        for n in range(1 if rise==0 else 3):
            f=(n+.366)/(1 if rise==0 else 3)
            y=v+f*(V-v)
            z=h+rise*f+.778
            for sign in (-1,1):
                rod((38.2739,y+sign*.024,z),(38.2775,y+sign*.024,z),.0047,'Silver','Stud',8)
                rod((38.2729,y+sign*.024,z),(38.2742,y+sign*.024,z),.0027,'Seal','Stud recess',6)
            rod((38.193,y,z),(38.206,y,z),.0164,'Hot','Handrail collar',9)
    for y,z in ((START,G),(TOP,M)):
        # Square closure at the ends of the glass return above the seating.
        box(31.384,y,z+.585,.043,.038,1.088,'Deep','End standard')
        rod((31.383,y,z+.931),(31.43,y,z+.931),.009,'Anodised','End bracket',9)

def pier():
    # The NHA entrance photograph includes a deep blade above the wall
    # beside the recessed bench. This pier bears against the transfer beam
    # below the upper gallery. Its base stays clear of the seat cushion.
    grp('03 The forum / Return above the recessed bench')
    a,b=38.435,38.666
    c,d=73.716,74.113
    wall(a,b,c,d,G+1.024,L[0]-.625,'Fossil','Inner blade',.005)
    wall(a,b,74.012,d,G,G+1.025,'Fossil','Cheek end',.004)
    wall(a,38.572,c,74.013,G,G+1.028,'Fossil','Seat flank')
    wall(a-.019,b+.023,c-.018,d+.044,L[0]-.673,L[0]-.635,'Joint','Bearing pad')
    wall(a-.009,b+.014,c+.016,d+.288,L[0]-.64,L[0]-.587,'Fossil','Transfer seat')
    for j in range(3):
        h=G+1.242+j*1.843
        box((a+b)/2,d+.0008,h,b-a,.0027,.0043,'Pore','Lift joint')
        box(b+.0008,(c+d)/2,h,.0027,d-c,.0043,'Pore','Lift joint')
        for y in (c+.095,d-.095):
            for z in (h+.214,h+1.413):
                rod((b-.001,y,z),(b+.002,y,z),.011,'Joint','Form tie',10)
                rod((b+.001,y,z),(b+.0026,y,z),.0083,'Plug','Cement plug',8)
    for z in (.061,.087):
        box(38.553,d+.0016,z,.227,.006,.013,'Pore','Skirting')

def top_guard():
    """P.14 of the NHA book. The two long sides are timber. Both rails
    across the opening are narrow, dark flats with an offset timber grip.
    """
    grp('03 The forum / Steel screens on the top bridge')
    z=L[3]
    for a,b,y,s in ((34.544,44.18,TOP,-1),(32.1,38.96,START,1),(39.231,44.18,START,1)):
        w=b-a;mid=(a+b)/2
        box(mid,y,z-.118,w,.127,.322,'Matte','Recessed fascia')
        box(mid,y,z+.033,w,.105,.034,'Anodised','Picket foot')
        box(mid,y,z+1.066,w+.016,.074,.037,'Matte','Top flat')
        box(mid,y,z+1.086,w+.013,.065,.004,'Hot','Bronze edge')
        box(mid,y,z-.284,w,.168,.064,'Cast','Slab lip')
        n=ceil(w/.117)
        for j in range(n+1):
            x=a+j*w/n
            box(x,y,z+.404,.0177,.047,1.284,'Matte','Steel flat')
            box(x,y-.025*s,z-.121,.018,.017,.291,'Frame','Fascia return')
            if j%9==1:
                box(x,y,z+.69,.022,.053,.129,'Manganese','Bracket plate')
                rod((x,y,z+.683),(x,y+.078*s,z+.683),.009,'Matte','Bracket',8)
                cyl(x,y+.078*s,z+.72,.0089,.081,'Matte','Return',9)
                box(x,y+.078*s,z+.754,.096,.03,.009,'Frame','Saddle')
        rod((a,y+.078*s,z+.779),(b,y+.078*s,z+.779),.0261,'Rail','Oak handrail',14)
        for x in (a,b):
            rod((x,y+.078*s,z+.779),(x,y,z+.779),.0253,'Rail','Return end',14)
        for j in range(1,round(w/2.894)):
            u=a+j*w/round(w/2.894)
            rod((u-.0017,y+.078*s,z+.779),(u+.0017,y+.078*s,z+.779),
                 .02654,'Anodised','Collar',12)

def support():
    # The PC-bank photograph shows timber screens with deep cut-throughs.
    # Preserve the two original service stations, the lowered desk and the
    # visible rear sign. Each opening follows the existing terminal pair.
    grp('07 Balconies / Support desk')
    z=L[0]
    y=78.839
    centre=36.151
    for side in (-1,1):
        x=centre+side*2.943
        for s in (-1,1):
            u=x+s*1.319
            box(u,y,z+2.237,.321,.132,2.439,'Umber','Counter cheek')
            for j in range(5):
                box(u+(j-2)*.065,y-.094,z+2.227,.042,.072,2.404,
                    ('Sawn','Sapele','Edge','Flax','Sawn')[j],'Reeded surround')
            # Side return in the opening. A small reveal picks out its edge.
            box(u-s*.165,y-.012,z+1.674,.033,.237,1.297,'Sawn','Lining')
            box(u-s*.181,y-.129,z+1.672,.017,.018,1.308,'Honey','Edge trim')
            box(u,y-.081,z+1.036,.327,.109,.028,'Frame','Rose')
        box(x,y,z+2.893,2.334,.139,1.154,'Umber','Desk header')
        for j in range(35):
            u=x+(j-17)*.066
            box(u,y-.095,z+2.899,.043,.071,1.146,
                 ('Sawn','Sawn','Oak','Oak2','Rail','Flax','Sawn')[(j*5)%7],'Header fin')
        box(x,y-.017,z+2.302,2.34,.273,.057,'Edge','Soffit')
        box(x,y-.118,z+2.273,2.293,.019,.012,'Tape','Desk task light')
        box(x,y-.073,z+1.022,2.31,.117,.013,'Frame','Counter edge')
    # A continuous low-glare cove over all three openings.
    box(centre,y,z+3.026,2.954,.149,.883,'Umber','Opening head')
    for j in range(44):
        x=centre+(j-21.5)*.066
        box(x,y-.096,z+3.026,.043,.072,.883,
            ('Sawn','Oak','Flax','Sawn','Oak2')[j%5],'Acoustic blade')
    box(centre,y-.018,z+2.566,2.974,.239,.051,'Sawn','Central opening trim')
    box(centre,y-.086,z+2.536,2.906,.051,.014,'Tape','Underside lighting')
    box(centre,y-.146,z+3.457,8.852,.044,.067,'Frame','Cove')
    box(centre,y-.171,z+3.476,8.779,.013,.012,'Fresh','Recessed light')
    # Acoustic carpet with alternating tile nap and a protective transition.
    # The threshold crosses the three support desks without altering the
    # floor level used by the accessible route.
    for i in range(21):
        for j in range(9):
            m=('Wool','Nap','Wool','Felt','Nap')[(i+j*3+(i+j)%2*2)%5]
            box(31.974+(i+.5)*.486,74.246+(j+.5)*.491,z+.0028,.4853,.4903,.0054,m,'Acoustic tile')
    for x in (31.971,42.181):
        box(x,76.454,z+.0035,.011,4.423,.007,'Inox','Floor edging')
    for v in (74.241,78.668):
        box(37.078,v,z+.0035,10.216,.011,.007,'Inox','Floor edging')

def garden_door():
    # The existing rear opening is fully traversable. Add only hardware,
    # the parked leaf returns and the shadow of the soffit to its perimeter.
    grp('03 The forum / Garden door reveals')
    z=M
    x=35.239
    box(x,55.619,z+2.725,5.024,.174,.181,'Manganese','Garden head track')
    box(x,55.713,z+2.652,4.947,.039,.022,'Inox','Track liner')
    box(x,55.743,z+2.721,.293,.113,.092,'Deep','Movement sensor')
    box(x,55.803,z+2.704,.163,.018,.018,'Screen','Sensor window')
    box(x,55.816,z+2.723,.031,.011,.012,'Indicator','Sensor LED')
    box(x,55.662,z+3.283,.057,.129,.978,'Anodised','Transom division')
    for s in (-1,1):
        u=x+s*1.651
        box(u,55.614,z+1.366,.112,.124,2.694,'Anodised','Garden jamb')
        box(u-s*.061,55.622,z+1.366,.017,.139,2.604,'Matte','Brush gasket')
        box(u+s*.481,55.399,z+.091,1.041,.072,.121,'Brushed','Plinth rail')
        box(u+s*.481,55.399,z+2.572,1.041,.064,.052,'Patinated','Top rail')
        for h in (.948,1.421):
            for j in range(9):
                box(u+s*(.12+.119*j),55.633,z+h,.043,.013,.048,'Vinyl','Safety square')
        # Reveal lining is aligned to the stationary outer light.
        u=x+s*2.489
        box(u,55.615,z+1.362,.049,.101,2.653,'Manganese','Pocket edge')
        box(u+s*.204,55.67,z+1.356,.247,.109,.439,'Graphite','Operator plate')
        box(u+s*.204,55.73,z+1.388,.204,.012,.171,'Vinyl','Automatic door label')
        box(u+s*.204,55.731,z+1.244,.117,.016,.028,'Indicator','Status band')
    for y in (55.506,55.551,55.609):
        box(x,y,z+.0023,3.265,.013,.0046,'Brushed','Threshold')

def build():
    pier()
    support()
    garden_door()
    top_guard()
    ashlar()
    handrails()
