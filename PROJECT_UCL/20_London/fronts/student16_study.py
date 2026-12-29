"""The narrow desks along the timber gallery, roof-level window tables
and group booth. Locations and prop dressing are inferred from NHA pp.11–16.
"""
from student16_parts import *
from random import Random

def chair():
    with library('Reading chair'):
        p=Plane(X,Y,0)
        for s in (-1,1):
            for t in (-1,1):
                p.rod((s*.198,t*.192,.035),(s*.149,t*.156,.435),.012,'Inox','Leg',7)
                p.c(s*.198,t*.192,.022,.015,.028,'Matte','Glide',7)
            p.rod((s*.154,-.153,.41),(s*.154,.168,.41),.012,'Brushed','Stretcher',7)
            p.rod((s*.149,.144,.422),(s*.164,.193,.626),.011,'Inox','Back post',8)
        def edge(x):return (1 if x>=0 else -1)*abs(x)**.377
        def warp(z,x,y,a,b,t):
            i,j=edge(cos(t)),edge(sin(t))
            return x+a*i,y+b*j,z+.019*i*i-.014*(1.-j*j)
        p.section('Chair shell',[(.422,0,0,.168,.176),(.426,0,0,.216,.199),
                 (.45,0,0,.222,.206),(.465,0,0,.206,.193)],'OliveCloth',18,warp)
        def roll(z,x,y,a,b,t):
            i,j=edge(cos(t)),edge(sin(t))
            return x+a*i,y+b*j+.107*(z-.616)-.052*i*i,z
        p.section('Curved ply',[(.565,0,.205,.148,.006),(.581,0,.208,.196,.016),
                  (.719,0,.211,.209,.018),(.772,0,.211,.202,.016),
                  (.791,0,.211,.154,.009)],'Celadon',18,roll)
        for s in (-1,1):
            p.rod((s*.163,.153,.621),(s*.163,.21,.621),.009,'Brass','Boss',8)

def screen():
    # Local origin at desktop level. Chair goes at +y and faces -y.
    with library('Monitor'):
        f=Plane(X,Y,0)
        f.b(0,0,.015,.241,.173,.026,'Graphite','Foot')
        f.c(0,-.038,.131,.022,.229,'Inox','Monitor stem',10)
        f.rod((0,-.039,.203),(.146,-.037,.337),.022,'Brushed','Spring arm',8)
        f.rod((.146,-.036,.337),(0,.038,.452),.021,'Silver','Arm',8)
        f.rod((0,.026,.45),(0,.096,.45),.034,'Graphite','Screen pivot',9)
        for x,z in ((0,.203),(.146,.336)):
            f.rod((x,-.065,z),(x,.003,z),.029,'Matte','Pivot',9)
        f.b(0,.111,.457,.522,.051,.314,'Deep','Monitor')
        f.b(0,.084,.457,.335,.033,.192,'Graphite','Vented housing')
        f.b(0,.138,.462,.493,.009,.271,'Screen','Monitor glass')
        f.b(0,.144,.46,.476,.006,.248,'SteelBlue','Desktop')
        for i in range(12):
            f.b(-.136+.025*i,.065,.526,.012,.008,.026,'Void','Vent')
        for s in (-1,1):
            f.b(s*.228,.086,.471,.011,.008,.087,'Pewter','Bumper')
        f.b(.193,.143,.312,.027,.007,.005,'Indicator','Power LED')
        f.b(0,.149,.565,.473,.006,.014,'Cold','Window bar')
        f.b(-.198,.149,.45,.061,.006,.203,'BlueGrey','Menu')
        for i in range(4):f.b(-.198,.153,.524-.034*i,.048,.003,.005,'Paper','Tick')
        for j in range(6):
            a=.171+.092*sin(1.8*j)
            f.b(a*.5-.139,.151,.513-.021*j,a,.003,.005,'Cold','Graph trace')
        for i in range(7):
            f.b(-.124+i*.041,.152,.379+.009*sin(1.71*i),.023,.004,.048+.018*sin(1.71*i),
                'Neon'if i%3 else 'Honeybee','Histogram')
        f.b(-.027,.309,.014,.377,.129,.021,'Matte','Keyboard')
        for j in range(4):
            # Physical keyboard rows, with spaces between the keycaps.
            for i in range(12 if j<3 else 5):
                f.b(-.184+.028*i-.003*j,.269+.024*j,.027,.023,.019,.008,'Scribe','Key')
        f.b(.04,.343,.027,.123,.021,.008,'Scribe','Space bar')
        f.dot(.241,.315,.024,(.037,.053,.019),'Graphite','Mouse',9,4)
        f.c(.246,.083,.004,.024,.01,'Matte','Grommet',9)
        for path in (((.243,.276,.013),(.281,.221,.009),(.266,.156,.009),(.246,.085,.009)),
                     ((.127,.253,.015),(.212,.196,.011),(.231,.136,.007),(.245,.076,.008)),
                     ((.094,.065,.447),(.014,-.065,.376),(-.061,-.061,.246),
                      (-.026,-.062,.108),(.123,-.059,.027),(.236,.073,.011))):
            for a,b in zip(path,path[1:]):f.rod(a,b,.0033,'Cord','Cable',5)

def desk_lamp():
    with library('Reading lamp'):
        f=Plane(X,Y,0)
        f.c(0,0,.016,.072,.026,'Matte','Lamp base',11)
        f.b(0,0,.036,.052,.03,.017,'Brass','Switch')
        for s in (-1,1):
            f.rod((s*.013,0,.038),(s*.013,-.112,.324),.006,'Inox','Task arm',6)
            f.rod((s*.013,-.112,.324),(s*.013,.087,.431),.006,'Inox','Task arm',6)
        for v,h in ((-.112,.324),(.087,.431)):
            f.rod((-.024,v,h),(.024,v,h),.017,'Graphite','Pivot',9)
            f.rod((.019,v,h),(.026,v,h),.009,'Brass','Cap',8)
        f.b(0,.091,.416,.29,.059,.033,'Manganese','Lamp shell')
        f.b(0,.091,.399,.255,.039,.013,'Fresh','Lens')

def stationery():
    with library('Paper cup'):
        f=Plane(X,Y,0)
        for z,h,r,R,m in ((.052,.104,.027,.041,'Paper'),(.057,.054,.034,.041,'Hot'),
                           (.107,.009,.044,.044,'Letter'),(.114,.008,.043,.039,'Paper')):
            f.c(0,0,z,r,h,m,'Coffee cup',16,R)
        f.b(0,-.032,.119,.018,.006,.003,'Matte','Sip opening')
        f.c(0,0,.0013,.0288,.0028,'Frame','Rolled paper foot',16)
        f.c(0,0,.117,.035,.003,'Vinyl','Recessed lid',16)
        torus(X,Y,.117,.036,.0025,'Letter','Rolled lip',18,4)
        f.b(0,-.032,.118,.019,.008,.004,'Deep','Lid plug')
        for j in range(24):
            a=tau*(j+.4)/24
            f.rod((.0344*cos(a),.0344*sin(a),.0315),
                  (.0408*cos(a),.0408*sin(a),.0814),.00092,'Buck','Crimped sleeve',4)
    with library('Sketches'):
        f=Plane(X,Y,0)
        f.b(0,0,.007,.286,.197,.014,'Teal','Sewn binding')
        f.b(-.002,0,.016,.274,.189,.008,'Enamel','Cartridge paper')
        for j in range(3):
            f.b(0,0,.022+.0008*j,.272,.185,.00085,'Paper','Notebook page',j*.028)
        for i in range(10):
            x=-.108+i*.023
            h=.076*(.85+.15*cos(i*.58))
            f.b(x,.043,.026,.0011,h,.0011,'Pencil','Grid')
            if i%2==0:f.b(x,-.016,.026,.007,.009,.001,'Wine','Columns')
        for i in range(4):
            f.b(-.012,.022+.016*i,.026,.208,.0011,.0012,'Cold','Sections')
        for i in range(3):
            f.b(-.046,-.041-.011*i,.026,.098+.011*i,.0015,.001,'Pencil','Rule')
        f.rod((-.107,-.081,.031),(.061,-.008,.031),.004,'Tangerine','Pencil',6)
        f.rod((.061,-.008,.031),(.074,-.003,.031),.004,'Oak','Point',6,.00077)
    with library('Bottle'):
        f=Plane(X,Y,0)
        f.section('Blue flask',[(0.,0,0,.025,.025),(.006,0,0,.035,.035),
                 (.147,0,0,.035,.035),(.168,0,0,.028,.028),(.174,0,0,.021,.021)],
                 'Teal',14)
        f.c(0,0,.188,.023,.031,'Inox','Cap',14)
        f.c(0,0,.177,.024,.006,'Matte','Seal',14)
        f.b(0,0,.206,.01,.043,.009,'Brushed','Lock')
    with library('Folio'):
        f=Plane(X,Y,0)
        for j in range(3):
            a=.097*j-.084
            f.b(0,0,.017+j*.032,.207,.281,.031,
                ('Teal','Wine','BlueGrey')[j],'Book cloth',a)
            f.b(.003,0,.017+j*.032,.208,.276,.024,'Paper','Trimmed leaves',a)
            f.b(.003-.14*sin(a),.14*cos(a),.017+j*.032,.209,.007,.029,
                ('Teal','Wine','BlueGrey')[j],'Spine',a)
        f.b(-.0041,-.037,.097,.127,.031,.0014,'Enamel','Title band',.11)
        for j in range(3):
            a=.097*j-.084
            # End papers and a small square cloth marker for each title.
            x=.003-.1439*sin(a);y=.1439*cos(a)
            f.b(x,y,.017+j*.032,.051,.002,.018,'Enamel','Library label',a)
            f.b(x+.048*cos(a),y+.048*sin(a),.017+j*.032,.009,.002,.019,
                ('Honeybee','Mint','Crimson')[j],'Cloth marker',a)
        # An original foil line drawing of the main court on each cover.
        p=Plane(X,Y,.09647,.11)
        def rule(x,y,u,v,d=.0016,m='Bright'):
            p.bar((x,y,.00025),(u,v,.00025),d,.0005,m,'Dome study')
        for y in (.002,.006,.011,.054,.059,.062):rule(-.065,y,.065,y)
        for i in range(10):
            x=(i-4.5)*.01286
            p.b(x,.032,.00026,.0035,.041,.00057,'Bright','Portico')
            p.b(x,.052,.00026,.007,.002,.00057,'Bright','Capital')
        for s in (-1,1):
            rule(0.,.081,.066*s,.062,.0027)
            rule(.011*s,.074,.011*s,.083)
        for i in range(12):
            a=pi*i/12;b=pi*(i+1)/12
            rule(.023*cos(a),.083+.019*sin(a),.023*cos(b),.083+.019*sin(b))
        p.b(0,.106,.00026,.009,.01,.00057,'Bright','Lantern')
        for y,w in ((-.076,.094),(-.082,.076),(-.088,.068)):
            p.b(0,y,.00026,w,.0013,.00057,'Letter','Cover rules')

def stations():
    # The gallery behind 904 is kept as an open bay for a side-on view
    # of the light. None of the old moving camera positions are changed.
    grp('07 Balconies / Continuous window desks')
    for i,level in enumerate(L[:3]):
        spans=((34.608,38.914),(39.283,41.579))
        if i==1:spans=((32.334,38.914),(39.283,44.027))
        if i==2:spans=((36.841,38.914),(39.283,41.579))
        for j,(u,v)in enumerate(spans):
            x=(u+v)/2;w=v-u
            box(x,74.142,level+.447,w,.046,1.079,'Umber','Spandrel lining')
            if i==1:
                n=round(w/.092)
                for q in range(n):
                    box(u+w*(q+.5)/n,74.011,level+.469,w/n-.025,.049,1.097,
                        'Flax'if q%3 else 'Sawn','Fluted oak')
            box(x,74.493,level+.74,w,.644,.043,'Jute','Writing surface')
            box(x,74.493,level+.763,w-.011,.636,.014,'Paper','Laminate')
            box(x,74.814,level+.751,w-.009,.022,.039,'Sawn','Hardwood edge')
            box(x,74.291,level+.632,w-.05,.128,.115,'Graphite','Basket')
            box(x,74.169,level+1.188,w,.019,.237,'LowIron','Screen')
            box(x,74.185,level+1.068,w,.083,.045,'Brushed','Fixing channel')
            for a in (u+.082,v-.082):
                box(a,74.465,level+.359,.067,.512,.719,'Fossil','Gable')
                box(a,74.494,level+.04,.075,.521,.071,'Matte','Shoe')
                for z in (.451,.821):
                    box(a,74.236,level+z,.082,.164,.052,'Inox','Bracket')
            n=round(w/1.106)
            for h in range(n):
                u0=u+w*(h+.5)/n
                place('Monitor',u0,74.328,level+.7702,.025*sin(h*2.+i))
                place('Reading chair',u0+.039*cos(i*3+h),75.016+.034*sin(i+h),level,
                      .093*sin(h*2.31+i*2.08))
                if (i+h+j*3)%4==1:
                    place('Paper cup',u0+.38,74.653,level+.7702,.264*i)
                if (i+h+j*5)%5==0:
                    place('Bottle',u0-.364,74.427,level+.7702,.133)
    # Continuous precast blade dividing the upper banks.
    for l,r in zip(L[:4],L[1:]):
        box(39.095,74.267,(l+r)/2,.285,.633,r-l,'Cast','Blade pier')
        for y in (73.95,74.583):
            for z in (l+.292,l+1.818,r-.614):
                rod((39.096,y-.002,z),(39.096,y+.002,z),.01,'Joint','Capped tie',8)
    box(39.095,74.263,6.918,.28,.623,.621,'Clay','Blade head')
    # The office fronts are physically ribbed timber on the gallery side.
    # Doorways and the acoustic screens over the reading desks remain open.
    for level in L[1:3]:
        for i,(u,v)in enumerate(((31.882,34.264),(34.537,37.764),(39.872,42.375))):
            x=(u+v)/2;w=v-u
            box(x,78.469,level+1.608,w,.085,3.193,'Umber','Reeded backing')
            n=round(w/.074)
            for j in range(n):
                a=u+w*(j+.5)/n
                if i==1 and n*.224<j<n*.778:
                    for h,H in ((.015,.931),(2.11,3.205)):
                        box(a,78.379,level+(h+H)/2,w/n-.019,.109,H-h,'Oak','Door rib')
                else:
                    box(a,78.406,level+1.612,w/n-.026,.104,3.204,
                        ('Edge','Sawn','Oak','Sapele')[j%4],'Reeded wall')
            if i==1:
                box(x,78.388,level+1.517,w*.56,.036,1.196,'DarkBlue','Notice panel')
                box(x,78.347,level+.948,w*.61,.169,.049,'Sawn','Sill')
                for t in (-1,1):
                    box(x+t*.411,78.349,level+1.511,.671,.049,.819,'Paper','Notices')
                    for n in range(5):
                        width=.311+.079*cos(n*.82+i+t)
                        box(x+t*.411,78.321,level+1.684-n*.087,width,.006,.014,'Cold','Typesetting')
            box(x,78.365,level+3.236,w,.173,.075,'Sawn','Lighting recess')
            box(x,78.328,level+3.199,w-.063,.026,.028,'Glow','Grazer')

def terrace():
    grp('07 Balconies / Terrace writing desk')
    z=L[3]
    for i,(a,b)in enumerate(((31.683,35.026),(37.921,43.992))):
        w=b-a;x=(a+b)/2
        box(x,61.339,z+.732,w,.627,.053,'Flax','Window table')
        box(x,61.329,z+.756,w-.023,.609,.013,'Ivory','Honed finish')
        box(x,61.062,z+.851,w-.123,.066,.164,'Manganese','Power bar')
        box(x,61.648,z+.722,w-.021,.029,.045,'Edge','Oak lip')
        n=2 if i==0 else 4
        for j in range(n+1):
            u=a+.077+(w-.154)*j/n
            box(u,61.347,z+.364,.051,.429,.72,'Frame','Support')
            box(u,61.36,z+.035,.081,.512,.061,'Matte','Pad')
        for j in range(n):
            u=a+w*(j+.5)/n
            place('Reading chair',u,61.955+.071*sin(i+j),z,.137*cos(j*2.311+i))
            place('Reading lamp',u-.486,61.221,z+.763,0)
            place('Sketches'if j%2 else 'Folio',u-.068,61.411,z+.763,.13*cos(j*3.))
            place('Paper cup'if j%2 else 'Bottle',u+.404,61.37,z+.7631,.718)
    # Transparent, deeply rebated, window-side carrels.
    for j in range(3):
        y=66.409+j*3.114
        f=Plane(45.837,y,z,pi/2)
        f.b(0,0,.728,2.899,.698,.058,'Flax','Long window desk')
        f.b(0,-.273,.81,2.841,.063,.121,'Frame','Cable trough')
        for s in (-1,1):
            f.b(s*1.431,0,.374,.053,.659,.747,'Sawn','End panel')
            f.b(s*1.458,.029,1.101,.032,.683,.741,'Ivy','Felt divider')
            f.place('Reading chair',s*.689,.665,0,.044*s)
            f.place('Reading lamp',s*.743-.33,-.144,.758,0)
            f.place('Sketches',s*.701,.159,.758,.08*s)
            if s>0:f.place('Bottle',s*.743+.342,-.089,.7573,.39*s)
    for i in range(7):
        y=65.113+(73.99-65.113)*i/6
        box(44.427,y,z+1.606,.069,.052,3.201,'Sawn','Carrel mullion')
        if i<6:
            box(44.43,y+.74,z+2.091,.021,1.441,2.18,'LowIron','Carrel light')
            box(44.405,y+.738,z+1.063,.177,1.489,.065,'Sawn','Hand rest')
    box(44.404,69.569,z+3.172,.234,9.008,.162,'Flax','Floating pelmet')

def alcove():
    grp('07 Balconies / Lined group booth')
    z=L[3];x=24.657;y=84.552
    box(x,y,z+1.461,4.701,.137,2.938,'Velvet','Cork-backed panel')
    box(x,y-.075,z+1.439,4.507,.024,2.804,'Mulberry','Velvet lining')
    box(x,y-1.253,z+2.872,4.732,2.611,.166,'Umber','Acoustic ceiling')
    for i in range(28):
        box(x,y-.101-.088*i,z+2.74,4.622,.059,.116,'Sawn'if i%3 else 'Oak','Cedar slats')
    for i in range(3):
        # Floating circular luminaires and their brushed retaining rings.
        u=x+(i-1)*.469;h=z+1.793+.142*i
        rod((u,y-.087,h),(u,y-.154,h),.242,'Bright','Escutcheon',26)
        rod((u,y-.156,h),(u,y-.179,h),.21,'Glow','Luminous ring',26)
        rod((u,y-.179,h),(u,y-.19,h),.163,'Matte','Anti-glare face',26)
    box(x,y-1.243,z+.004,4.247,2.407,.008,'Flannel','Short pile carpet')
    box(x,y-2.413,z+2.752,4.362,.171,.129,'Sawn','Doorway head')
    box(x,y-2.486,z+2.703,4.233,.033,.042,'Split','Doorway trim')
    for s in (-1,1):
        u=x+s*2.218
        box(u,y-1.247,z+1.391,.188,2.465,2.765,'Velvet','Acoustic return')
        box(x+s*1.832,y-1.246,z+.251,.626,2.338,.433,'Velvet','Seat box',b=.028)
        box(x+s*1.84,y-1.246,z+.469,.657,2.317,.13,'Ember','Seat pad',b=.037)
        box(x+s*2.021,y-1.246,z+.793,.147,2.337,.686,'Mulberry','Long cushion',b=.045)
        box(x+s*1.841,y-1.23,z+.134,.533,2.173,.277,'Matte','Inset plinth')
        box(x+s*1.167,y-1.249,z+.756,.676,2.167,.071,'Flax','Private writing surface')
        for h in (.467,1.158,1.939):
            box(x+s*1.222,y-h,z+.364,.072,.124,.731,'Matte','Table leg')
        place('Sketches',x+s*1.181,y-.942,z+.793,.279*s)
        place('Paper cup',x+s*1.291,y-.574,z+.793,.159*s)
        # Stitching joins the separate sections of upholstery. The reading
        # light and ceiling-mounted sensor are set into the cedar lining.
        for j in range(4):
            v=y-.371-j*.581
            box(x+s*1.946,v,z+.833,.009,.005,.581,'Velvet','Inset piping')
            box(x+s*1.744,v,z+.531,.389,.004,.006,'Mulberry','Seat piping')
        box(x+s*2.122,y-2.47,z+1.359,.049,.178,2.701,'Sawn','Door lining')
        box(x+s*1.274,y-.217,z+.845,.168,.053,.108,'Frame','Socket box')
        for q in (-1,1):
            box(x+s*1.274+q*.033,y-.247,z+.846,.045,.017,.066,'PearlGrey','Socket')
        cyl(x+s*.341,y-1.134,z+2.669,.061,.034,'Pewter','Spot ring',12)
        cyl(x+s*.341,y-1.134,z+2.647,.043,.011,'Glow','Light insert',12)
        for j in range(9):
            box(x+s*(2.185+j*.068),y-2.492,z+1.387,.047,.184,2.776,'Flax' if j%3 else 'Maple','Booth surround')

def workrooms():
    grp('07 Balconies / Counter vents and equipment')
    # Thin slatted grilles cover the ducts already in the perimeter zone.
    for level in L[1:3]:
        for x in (25.2,32.633,36.558,43.799,50.342):
            y=87.764 if x<47 else 86.75
            box(x,y-.072,level+.507,4.127,.058,.962,'PearlGrey','Duct grille')
            for j in range(16):
                box(x,y-.093,level+.133+j*.049,4.081,.025,.018,'Soot','Grille slot')
            for i in range(5):
                box(x-2.021+i*1.01,y-.111,level+.52,.027,.026,.802,'Pewter','Upright')
        for j,u in enumerate((27.719,33.682,37.014,40.347,46.162)):
            for i,v in enumerate((80.562,85.212)):
                a=Plane(u,v,level+.7633,pi if j%2==0 else 0)
                # Avoid keyboard and lamp envelopes on both sides.
                a.place('Paper cup'if i+j%2 else 'Bottle',.299,-.319,0,.412)
                if (i+j)%2:a.place('Folio',-.287,.391,0,-.097)
                if level==L[1] and (j+i)%2==0:
                    a.place('Sketches',-.273,.407,0,.057)
    # The loose props on the G reading tiers avoid the five animated
    # students and both occupied tables specified for the film.
    place('Folio',33.773,73.539,G+R*3+.0034,.109)
    place('Paper cup',33.612,73.864,G+R*3+.004,-.236)
    place('Folio',32.104,67.197,G+R*15+.004,.21)
    place('Paper cup',32.266,67.378,G+R*15+.004,-.26)
    # Real presswork at the two nearest books and neoprene pads below the
    # flasks, all in local coordinates of the retained writing terraces.
    for x,y,h,a in ((33.773,73.539,G+R*3+.0034,.109),(32.104,67.197,G+R*15+.004,.21)):
        p=Plane(x,y,h,a+.11)
        print_face(p,-.008,-.0437,.09774,'LONDON',.0181,'AzureInk','Library volume',.00031,.087)
        for j in range(3):
            p.b(.096,-.026-.033*j,.022+j*.009,.032,.017,.00054,
                ('Honeybee','Crimson','Mint')[j],'Book marker',.046*j)
    for k in (0,4):
        z=G+(k+1)*3*R;v=START-k*T*3-.427-(BREAK if k>2 else 0.)
        x=33.159 if not k else 32.423
        cyl(x,v-.091,z+.0032,.034,.0018,'Matte','Flask gasket',16)
        for i in range(18):
            a=tau*i/18
            cyl(x+.0274*cos(a),v-.091+.0274*sin(a),z+.221,.0011,.024,
                'Brushed','Flask cap',5)
        u=32.698 if not k else 32.836
        p=Plane(u,v+.014,z+.0023,-.061 if not k else .147)
        for s in (-1,1):
            for t in (-1,1):p.c(s*.134,t*.086,.00126,.0087,.00256,'Matte','Laptop pad',8)
        # Thin hinges are visible on the back of the lid.
        for s in (-1,1):
            p.rod((s*.093,.109,.021),(s*.132,.109,.021),.0087,'Pewter','Hinge',9)
    # The small café counter looks out towards the garden.
    for i in (0,2,5,6,8):
        u=32.718+i*1.34
        place('Sketches',u,56.503,L[2]+1.095,.127*i)
        place('Paper cup',u+.332,56.43,L[2]+1.095,-.056)

def build():
    chair();screen();desk_lamp();stationery()
    stations();terrace();alcove();workrooms()

