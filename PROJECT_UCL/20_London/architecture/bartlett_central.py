"""14 Upper Woburn Place. J. M. Sheppard's former GFTU headquarters with
the 1972 attic and the 2014 library. See HB 1502_DWG_00_201_C1, Survey of
London monograph 19 pp 305–308, and UCL Library's self-guided tour.
The street elevation uses the central axis of the photograph and plan.
The 2026 OSM entrance node lies east of that axis by about three metres.
"""
from bartlett_parts import *
from bartlett_studio import booklet
from bartlett_ssees import extrude,arch,archhead
from shapely.geometry import box as rect,Polygon
from shapely.ops import unary_union
from bartlett_street import flags
P='44 Central House / '
F=Frame(-61.884,343.807,0,.0057)
G=.829;L=(G,5.467,8.932,12.496,16.003,19.303,22.082,25.102)
E=11.838
B=(1.788,5.873,8.538,11.838,15.121,17.79,21.893)
PLAN=[(.014,.456),(23.724,.456),(24.341,10.571),(16.624,10.687),(17.522,28.987),(25.683,28.921),(26.176,39.398),(2.159,39.748),(1.494,28.067),(6.382,28.064),(5.727,11.046),(.664,11.103)]
def sash(f,x,y,z,w,h,panes=3,rows=4,m='sash',glass='clearPane',detail=True):
    f.b(x,y+.188,z+h/2,w,.018,h,glass,'Glazing')
    for j in range(panes+1):
        t=x-w/2+w*j/panes
        f.b(t,y+.137,z+h/2,.067 if j in (0,panes) else .026,.123 if j in (0,panes) else .064,h,m,'Glazing bar')
    for j in range(rows+1):
        v=z+h*j/rows
        f.b(x,y+.121,v,w,.113 if j in (0,rows,rows//2) else .068,.064 if j in (0,rows,rows//2) else .027,m,'Meeting rail')
        if detail and j==rows//2:f.b(x,y+.071,v-.017,w,.039,.022,'btGBand','Sash step')
    f.b(x,y+.033,z-.037,w+.227,.392,.087,'trim','Sill')
    if detail:
        f.b(x,y-.164,z-.064,w+.214,.04,.061,'granite','Drip mould')
        for j in (-1,1):f.b(x+j*(w/2+.046),y+.073,z+h/2,.089,.206,h+.062,'btHeader','Red-brick quoin')

def shield(f,x,y,z):
    # Radiating header courses with dressed keystone.
    f.section([(x-.83,z),(x+.83,z),(x+.984,z+.318),(x-.984,z+.318)],y-.053,y+.182,'btHeader','Gauged head')
    for i in range(-6,7):
        f.bar((x+.122*i,y-.057,z),(x+.142*i,y-.057,z+.314),.009,.013,'btPennant','Lime bed')
    f.section([(x-.085,z-.04),(x+.085,z-.04),(x+.134,z+.403),(x-.134,z+.403)],y-.108,y+.241,'stone','Keystone')

def inscription(f):
    # A raised Roman-capital frieze. Single-line strokes are edged with short serifs.
    paths={'C':['88 69 29 07 02 20 60 81'], 'E':['89 09 00 80','04 64'],
           'N':['00 09 80 89'], 'T':['09 89','49 40'], 'R':['00 09 69 88 86 64 04','44 80'],
           'A':['00 49 80','13 73'],'L':['09 00 80'],'H':['00 09','80 89','04 84'],
           'O':['20 60 82 87 69 29 07 02 20'],'U':['09 02 20 60 82 89'],'S':['88 69 29 08 06 24 64 82 81 60 20 01']}
    word='CENTRAL  HOUSE';s=.0435
    for j,c in enumerate(word):
        if c==' ':continue
        x=E+(j-(len(word)-1)/2)*.487-.172
        for line in paths[c]:
            a=[(x+int(k[0])*s,-.056,15.702+int(k[1])*s) for k in line.split()]
            for p,q in zip(a,a[1:]):f.bar(p,q,.055,.044,'btSmoke','Raised bronze lettering')
            for p in (a[0],a[-1]):
                if p[2]<15.71 or p[2]>16.08:
                    f.b(*p,.112,.059,.022,'btSmoke','Serif')

def rail(f,x,y,z,w,h=.769):
    for dz in (.054,h):f.b(x,y,z+dz,w,.046,.043,'iron','Balcony rail')
    n=max(2,round(w/.124))
    for j in range(n+1):
        u=x-w/2+j*w/n
        f.b(u,y,z+h*.5,.017,.027,h,'btMill','Baluster')
        if j%4==0:
            f.c(u,y,z+h+.022,.028,.061,'btDull','Pinnacle',8,.018)
            for d in (-1,1):f.bar((u,y,z+.149),(u+.049*d,y,z+.356),.014,.014,'btDull','Scroll')

def street_face():
    f=F;g.group(P+'01 Former GFTU headquarters / Upper Woburn Place')
    # Portland-stone podium, flanking arches and two glazed office fronts.
    shape=rect(.006,.03,23.677,5.487)
    holes=[rect(E-1.016,-.112,E+1.016,4.683)]
    for s in (-1,1):
        x=E+10.051*s
        holes.append(Polygon(arch(x,.434,1.512,3.428,.775,25)))
        archhead(f,x,.071,1.583,3.414,.766,.239,'trim',19,'stone')
        f.b(x,.448,2.132,1.53,.117,3.417,'btSmoke','Side door panel')
        f.curtain(x,.331,1.501,.723,3.207,2,'btDull','btFacade',name='Side entry')
        for j in range(7):
            t=pi*j/6
            f.rod((x,.293,3.421),(x+.747*cos(t),.293,3.421+.747*sin(t)),.024,'sash','Fanlight')
        f.b(x,.296,3.414,1.503,.103,.083,'sash','Transom')
        f.section([(x-.174,4.097),(x+.174,4.097),(x+.217,4.725),(x-.217,4.725)],-.183,.124,'stone','Arch key')
        # Window openings to the front office and teaching room.
        u=E+4.552*s
        holes.append(rect(u-2.217,1.253,u+2.217,4.483))
        sash(f,u,0,1.254,4.434,3.229,9,5,detail=False)
        for j in (-1,1):f.b(u+.734*j,.113,2.883,.104,.236,3.237,'sash','Timber mullion')
        f.b(u,.107,3.217,4.469,.245,.122,'sash','Timber transom')
        for j in (-1,1):
            f.b(u+j*2.303,.011,2.861,.174,.294,3.48,'trim','Surround')
        f.b(u,-.079,4.596,4.913,.389,.179,'trim','Hood')
    extrude(f,'Portland podium',shape.difference(unary_union(holes)),.092,.531,'stone',True)
    for j in range(12):
        z=.441+j*.382
        for x,w in ((.463,.893),(3.261,1.199),(9.892,1.051),(13.826,.846),(20.496,.969),(23.203,.876)):
            f.b(x,.064,z,w,.061,.363,'trim' if j%4==2 else 'stone','Ashlar')
    for d in (-1,1):
        f.b(E+d*1.159,-.041,2.81,.237,.483,3.945,'trim','Door case')
        for v,w,h in ((.898,.391,.243),(4.48,.328,.171),(4.613,.403,.091)):
            f.b(E+d*1.166,-.073,v,w,.541,h,'trim','Moulding')
        for k in range(4):f.b(E+d*(1.091+k*.048),-.296,2.748,.019,.028,3.167,'stone','Reed')
    f.b(E,-.112,4.796,2.809,.671,.222,'trim','Ledge')
    f.text('CENTRAL   HOUSE',E,-.228,5.17,.143,'btDull')
    f.b(E,-.065,5.167,4.936,.3,.353,'stone','Frieze')
    f.b(E+1.694,-.066,2.626,.505,.105,.825,'btSmoke','University plaque')
    f.text('UCL',E+1.742,-.129,2.838,.154)
    f.text('Bartlett',E+1.694,-.129,2.583,.102)
    f.text('Library',E+1.694,-.129,2.438,.101)
    # A single open leaf and a fixed side screen, 980 mm clear.
    q=f.sub(E,.274,G)
    q.curtain(-.726,.263,.511,0,2.649,1,'btMill')
    q.curtain(.749,.263,.487,0,2.649,1,'btMill')
    leaf=q.sub(.506,.263,0,-1.557)
    leaf.curtain(-.49,0,.98,0,2.56,1,'btDull')
    leaf.c(-.83,-.092,1.189,.018,.756,'brushedMetal','Push bar',9)
    q.b(0,.263,2.656,1.997,.209,.154,'btMill','Operator')
    q.curtain(0,.263,1.993,2.744,3.854,3,'btMill')
    # Five central bays project from the outer pair, each with its own cornice depth.
    g.group(P+'01 Former GFTU headquarters / Brickwork and balcony')
    for j in (-1,0,1):
        u=E+9.98*j;y=.337 if j else .016;w=3.689 if j else 16.296
        shp=rect(u-w/2,L[1],u+w/2,19.924)
        for col in ([0] if j<0 else [6] if j>0 else [1,2,3,4,5]):
            x=B[col]
            for i in range(1,5):
                z=L[i]+(.261 if i==1 else .649 if i<4 else .297)
                h=(2.425 if i==1 else 2.045 if i==3 else 2.279 if i<4 else 1.991)
                width=1.302 if i<4 else 1.264
                shp=shp.difference(rect(x-width/2,z,x+width/2,z+h))
                sash(f,x,y,z,width,h,3,5 if i<4 else 4,'sash','btSmoke' if (col+i)%4==1 else 'btIndigo',True)
                if i in (2,3) and not(i==2 and col==3):shield(f,x,y,z+h)
                if i==1:
                    f.b(x,y-.171,z-.104,1.93,.672,.163,'stone','Balcony ledge')
                    rail(f,x,y-.467,z-.035,1.815)
                    for d in (-1,1):
                        f.b(x+d*.774,y-.052,z+1.112,.171,.341,2.735,'stone','Window case')
                        f.b(x+d*.896,y-.267,z+.294,.029,.391,.033,'iron','Balcony return')
                    f.b(x,y-.066,z+2.513,1.786,.331,.184,'trim','Window head')
        extrude(f,'Recessed brick',shp,y+.011,y+.426,'btPink',True)
        for z,h,d in [(5.347,.273,.413),(5.548,.105,.506),(6.28,.142,.154),(8.734,.141,.145),(8.853,.083,.206),(20.082,.133,.264),(20.48,.252,.383),(20.743,.151,.494),(20.916,.179,.34)]:
            f.b(u,y+.062,z-(1.012 if z>19 else 0),w+.054,d,h,'trim' if z<10 else 'stone','String course')
        if j==0:
            for k in range(63):f.b(3.84+k*.258,y-.139,19.237,.122,.194,.206,'stone','Dentil')
        f.b(u,y+.123,20.43,w,.403,.961,'btPink','Attic plinth')
        f.b(u,y+.076,20.953,w+.072,.521,.139,'stone','Parapet cap')
    inscription(f)
    # Broken pediment above the central, second-floor balcony.
    f.b(E,-.359,9.184,2.618,.954,.247,'stone','Balcony')
    f.b(E,-.398,9.356,2.714,1.061,.151,'trim','Balcony')
    for j in range(10):
        x=E-1.107+j*.246
        f.c(x,-.814,9.861,.086,.641,'stone','Baluster',12,.056)
        f.c(x,-.814,9.629,.092,.201,'trim','Collar',12,.066)
    f.b(E,-.832,10.176,2.641,.151,.172,'trim','Handrail')
    for s in (-1,1):
        f.b(E+s*.816,-.099,10.998,.176,.348,2.061,'stone','Balcony jamb')
        f.b(E+s*.846,-.092,11.979,.329,.471,.199,'trim','Capital')
        f.bar((E+s*1.234,-.193,12.298),(E,-.193,12.711),.695,.163,'trim','Pediment')
    f.section([(E-1.114,12.284),(E+1.114,12.284),(E,12.672)],-.248,.198,'stone','Tympanum')
    f.b(E,-.051,12.183,2.35,.662,.213,'trim','Header')

def exterior():
    g.group(P+'02 Former GFTU headquarters / Courts and rear range')
    f=F
    for i,(a,b) in enumerate(zip(PLAN[1:],PLAN[2:]+PLAN[:1])):
        x,y=a;u,v=b;w=hypot(u-x,v-y);q=f.sub((x+u)/2,(y+v)/2,0,atan2(v-y,u-x))
        if i==5: # Rear wall, long reading windows along the library.
            q.b(0,0,.753,w,.408,1.534,'btPink','Window apron')
            q.b(0,0,4.772,w,.423,1.408,'btPink','Soffit')
            for j in range(8):
                X=-w*.5+(j+.5)*w/8
                sash(q,X,0,1.493,w/8-.637,2.584,3,3,detail=False)
                # Venetian slats sit on the room side of the glass.
                for k in range(17):
                    q.b(X,.273,3.07+.055*k,w/8-.641,.086,.019,'btMilk','Blind')
                q.b(-w*.5+j*w/8,.033,2.798,.648,.494,2.679,'btPink','Reading pier')
            q.b(w*.5,.033,2.798,.648,.494,2.679,'btPink','Reading pier')
        elif i==3:
            q.b(0,0,4.694,w,.398,1.596,'btPink','Courtyard head')
            q.b(3.594,0,1.962,1.092,.341,3.899,'wallIvory','Courtyard end')
        elif i==2:
            q.curtain(0,0,w,1.221,4.887,max(1,round(w/1.601)),'sash',mid=3.868,name='Courtyard')
            q.b(0,0,.591,w,.436,1.224,'btPink','Sill')
            q.b(0,0,5.139,w,.399,.633,'btPink','Head')
        else:q.b(0,0,2.662,w+.041,.401,5.657,'btPink','Lower bay')
        q.b(0,.099,13.238 if i in (0,10) else 13.796,w+.064,.309,15.545 if i in (0,10) else 16.659,'btPink' if i in (0,10) else 'stock','Court range')
        n=max(1,round(w/3.311))
        for j in range(n):
            for k in range(1,5 if i in (0,10) else 6):
                x=(j+.5)*w/n-w*.5;z=L[k]+.762
                if w/n<1.938:continue
                q.b(x,-.082,z+1.043,1.234,.079,2.062,'btGlaze','Office sash')
                for v in (-.64,0,.64):q.b(x+v,-.146,z+1.023,.052,.101,2.109,'sash','Upright')
                for v in (.031,1.053,2.074):q.b(x,-.153,z+v,1.322,.143,.069,'sash','Transom')
                q.b(x,-.124,z-.056,1.492,.311,.119,'stone','Sill')
        q.b(0,0,20.911 if i in (0,10) else 21.978,w+.034,.408,.16,'stone','Coping')
    # Lightwell extension over the old southern courtyard, completed in 2014.
    front=Polygon(PLAN)
    f.slab([(0,0),(23.591,0),(24.461,10.622),(25.582,28.926),(26.177,39.398),(2.159,39.748),(1.494,28.067),(6.382,28.064),(5.727,11.046),(.664,11.103)],-.102,G,'btGBand','Library subfloor')
    for i,h in enumerate(L[1:7],1):
        lvl=front if i<6 else front.intersection(rect(-1,3.211,28.,42.))
        extrude(f,'Office slab',lvl,h-.269,h,'concreteFine')
    # Inner plaster returns and the reading-room skirting.
    for j in range(8):
        x=3.643+3.008*j;y=39.45-.0145*(x-2.16)
        f.b(x,y,.778,3.015,.117,1.562,'wallIvory','Plastered apron')
        f.b(x,y,4.723,3.015,.117,1.285,'wallIvory','Plastered ceiling border')
        f.b(x-1.514,y,2.757,.594,.119,2.648,'wallIvory','Plastered pier')
        f.b(x,y-.075,.946,2.983,.057,.141,'btDull','Skirting')
    g.group(P+'03 H. W. Turk 1972 / Mansard')
    f.bar((E,.518,19.788),(E,5.861,24.991),23.467,.253,'slate','Slate roof')
    for k in range(34):
        y=.643+.153*k;z=19.933+.149*k
        f.b(E,y,z+.138,23.441,.041,.036,'btSlate','Slate course')
    f.b(E,7.857,24.961,23.774,4.979,.251,'btZinc','Main deck')
    f.b(11.894,19.633,23.437,10.311,18.701,3.721,'btSlate','Attic wing')
    f.b(13.891,34.261,23.432,23.746,10.602,3.662,'btSlate','Rear attic')
    for i,x in enumerate((4.134,7.941,10.539,13.137,15.735,19.55)):
        y=3.121 if i not in (0,5) else 2.457
        h=22.354 if i not in (0,5) else 21.521
        f.b(x,y+1.419,h+1.16,1.741,2.896,2.657,'btGBand','Dormer cheek')
        sash(f,x,y-.327,h+.112,1.361,2.173,3,4,'sash','btGlaze',False)
        f.b(x,y+.737,h+2.482,1.971,2.649,.163,'trim','Dormer cap')
        if i in (1,2,3,4):
            f.b(x,1.755,21.381,1.67,1.846,1.991,'btGBand','Lower dormer')
            sash(f,x,.608,21.043,1.339,.873,3,2,'sash','btGlaze',False)
            f.b(x,1.737,22.156,1.79,2.469,.124,'trim','Dormer cap')
    ac_pods(f,8.112,17.252,25.308,5)
    ac_pods(f,8.112,25.789,25.312,4)
    f.b(8.137,9.238,26.132,4.179,4.138,2.244,'btGBand','Lift overrun')
    f.b(8.137,9.238,27.313,4.314,4.28,.188,'btZinc','Cover')

def arrival():
    g.group(P+'04 Upper Woburn Place / Stop and pavement')
    f=F
    flags(f.sub(-.631,-5.094),24.673,5.733,169)
    f.b(11.856,-8.35,-.034,24.707,5.681,.031,'asphalt','Bus lane')
    f.b(6.172,-5.51,-.003,8.41,.112,.017,'btSun','Stop marker')
    # Bus stop 72926 and the shelter are modelled individually.
    a=f.sub(6.329,-3.399,.071)
    a.curtain(0,.33,5.764,.156,2.382,4,'btMill',name='Bus shelter')
    for s in (-1,1):
        for j in range(2):a.b(1.355*s,-.161,.374+j*.227,2.722,.318,.074,'btRed','Bench')
        a.b(2.832*s,.294,1.223,.109,.193,2.442,'btMill','Post')
    a.b(-1.572,-.009,1.282,1.114,.18,2.038,'btMill','Information case')
    a.b(-1.571,-.106,1.307,.983,.048,1.82,'btIndigo','Map')
    for k in range(7):a.b(-1.573,-.142,1.884-.203*k,.774,.018,.027,'btCream','Timetable')
    a.b(0,-.144,2.461,5.941,1.598,.107,'btMill','Shelter canopy')
    a.b(0,-.946,2.448,5.951,.032,.104,'btRed','Shelter fascia')
    a.b(0,-.412,2.382,5.226,.081,.043,'opalWarm','Underlight')
    a.c(3.221,-.381,1.691,.04,3.382,'btDull','Flag post',12)
    a.b(3.221,-.381,3.067,.541,.074,.695,'btSnow','Bus sign')
    a.rod((3.221,-.428,3.13),(3.221,-.471,3.13),.206,'btRed','Roundel',24)
    a.rod((3.221,-.478,3.13),(3.221,-.486,3.13),.128,'btSnow','Centre',24)
    a.b(3.221,-.496,3.13,.466,.022,.094,'btRed','Bar')
    a.text('BUS STOP',3.221,-.516,3.133,.058)
    a.text('Upper Woburn Place',3.221,-.423,2.834,.043,'btSmoke')
    a.b(3.221,-.437,1.439,.311,.084,.646,'btCream','Stop information')
    a.b(3.221,-.487,1.689,.298,.017,.103,'btRed','Header')
    for k in range(5):a.b(3.221,-.487,1.554-k*.084,.212,.021,.016,'btDull','Route')
    rise=(G-.066)/5
    for k in range(5):
        z=.066+rise*(k+1);y=-2.771+.351*(k+.5)
        f.b(E,y,(.065+z)/2,2.866,.351,z-.064,'granite','Entrance treads',r=.005)
        f.b(E,y-.166,z-.016,2.866,.031,.038,'btGBand','Nosing')
    f.b(E,-.359,G*.5,2.966,1.343,G,'stone','Entry landing')
    for s in (-1,1):
        x=E+1.318*s
        f.balustrade(x,-2.762,x,-1.014,.066,G,'btDull',False,.913)
        for v in (-.295,-.034):f.b(E+1.591*s,v,.618,.429,.632,1.144,'stone','Cheek')
    f.b(E+1.639,-1.531,G*.5,1.929,1.068,G,'granite','Return')
    f.bar((E+2.518,-1.53,G-.088),(E+9.283,-1.53,-.022),1.101,.177,'granite','Access ramp')
    for v in (-.983,-2.073):
        f.balustrade(E+2.518,v,E+9.283,v,G,.066,'btDull',False,.962)
    # Areas, balustrades and basement lights.
    for x,w in ((5.574,8.557),(17.49,7.839)):
        f.b(x,-.573,.563,w,.234,1.024,'stone','Area wall')
        f.b(x,-.598,1.128,w+.137,.339,.136,'trim','Area coping')
        for j in range(round(w/.483)):f.b(x-w*.5+j*.483,-.712,.587,.153,.172,.69,'trim','Baluster')
    for k in range(4):
        z=.064+(k+1)*.169
        f.b(21.917,-1.902+.318*k,z*.5,1.898,.314,z,'stone','Side entrance step')
    for k in range(5):
        f.c(23.009,-2.117+.321*k,.613+.146*k,.021,.919,'iron','Side entry',8)
    f.rod((23.009,-2.233,.991),(23.009,-.451,1.832),.028,'iron','Handrail')

def terminal(f):
    f.b(0,.117,.161,.357,.142,.049,'brushedMetal','Stand')
    f.b(0,.168,.263,.108,.06,.279,'btMill','Upright')
    f.b(0,.092,.371,.529,.068,.348,'btMill','Screen',r=.004)
    f.b(0,.054,.379,.482,.011,.282,'screenBlue','Active area')
    f.b(-.168,.045,.379,.109,.009,.26,'btIndigo','Catalogue')
    for k in range(6):f.b(.041,.043,.457-.03*k,.237,.005,.011,'btCream','List')
    f.b(-.034,-.176,.018,.406,.143,.024,'btSmoke','Keyboard')
    for k in range(5):f.b(-.039,-.227+.024*k,.032,.363,.017,.006,'btDull','Keys')
    f.b(.251,-.163,.022,.062,.093,.041,'btSmoke','Mouse',r=.009)
def prototypes():
    f=Frame()
    with g.prototype('GS • Central PC'):terminal(f)
    with g.prototype('GS • Swivel'):
        f.c(0,0,.235,.043,.386,'brushedMetal','Stem',10)
        for j in range(5):
            q=f.sub(0,0,0,j*tau/5)
            q.bar((0,0,.119),(.276,0,.07),.033,.041,'btMill','Spider')
            q.rod((.272,-.026,.039),(.272,.026,.039),.036,'btSmoke','Castor',8)
        f.b(0,0,.434,.482,.468,.106,'btDull','Seat',r=.017)
        f.b(0,.216,.623,.431,.106,.398,'btDull','Backrest',r=.025)
        for d in (-1,1):f.b(d*.212,.109,.568,.072,.217,.249,'btDull','Arm',r=.017)
    for i in range(4):
        with g.prototype('GS • Birch %d'%i):
            r=Random(141+i)
            for j in (-1,1):f.b(.458*j,0,1.094,.033,.548,2.188,'btPly','Birch cheek',r=.003)
            f.b(0,0,.069,.93,.497,.133,'oakMid','Plinth')
            for k in range(7):
                z=.131+k*.339
                f.b(0,0,z,.915,.542,.03,'btPly','Shelf')
                f.b(0,-.275,z,.917,.014,.007,'oakMid','Cut edge')
                if k==6:continue
                for d in (-1,1):
                    x=-.438
                    while x<.37:
                        w=r.uniform(.027,.064);h=r.uniform(.216,.301);y=d*r.uniform(.142,.16)
                        col=r.choice(('btGrape','btMaroon','btGold','btBerryBlue','btCoral','btSmoke','btIndigo','btCream','btWorn','btNotebook','btDull','btRuby','btWillow','btSalmon','btAzure','btLeaf'))
                        f.b(x+.5*w,y,z+.017+h/2,w-.001,.21,h,col,'Monograph')
                        f.b(x+.5*w,y+d*.106,z+.058,w*.83,.004,.029,'btSnow','Shelfmark')
                        if r.random()<.45:f.b(x+.5*w,y+d*.106,z+h-.02,w*.74,.004,.011,'btGold','Title')
                        x+=w+.003
    with g.prototype('GS • print station'):
        f.b(0,0,.527,.61,.59,.966,'btMica','MFD',r=.012)
        for j in range(3):f.b(0,-.301,.223+j*.174,.546,.019,.012,'btDull','Paper drawer')
        f.b(0,-.207,.787,.51,.218,.146,'btDull','Output')
        f.b(0,.032,1.058,.586,.512,.091,'btMilk','Lid',r=.01)
        f.b(-.169,-.298,.957,.247,.087,.111,'btSmoke','Control')
        f.b(-.169,-.344,.962,.196,.013,.091,'screenBlue','Touch panel')
    with g.prototype('GS • pod'):
        f.b(0,0,.738,1.245,1.428,.057,'btSnow','Work surface',r=.009)
        f.b(0,0,.935,1.242,.053,.407,'btAzure','Screen',r=.012)
        for j in (-1,1):
            f.b(.547*j,0,.368,.053,1.218,.708,'btDull','Gable')
            f.place('GS • Swivel',0,.957*j,0,0 if j==1 else pi)
        booklet(f,'btSalmon',.378,-.34,.767,.197,.274,.034,.149)

def reception():
    g.group(P+'05 Common hall / Reception')
    f=F.sub(0,0,G)
    # Dark, strip-laid oak follows the route from the front through to G16.
    r=Random(140)
    for k in range(31):
        x=9.342+k*.147;y=.431
        while y<28.834:
            h=min(r.uniform(.883,1.807),28.842-y)
            if h<.009:break
            f.b(x,y+h/2,.006,.144,h-.003,.012,r.choice(('oakDark','oakDark','btWorn','btCheck')),'Laid strip')
            y+=h
    f.b(E,1.428,.021,1.544,1.573,.021,'btDull','Mat')
    for x in (9.414,14.669):
        f.b(x,4.038,2.174,.296,7.428,4.334,'wallIvory','Entrance hall wall')
        for y in (1.335,4.43,7.427):
            f.b(x,y,2.148,.419,.421,4.296,'stone','Pilaster')
            f.b(x,y,4.132,.518,.592,.259,'trim','Capital')
        f.b(x,3.751,.127,.376,6.733,.246,'btGBand','Skirting')
    f.b(13.841,4.241,.534,1.156,2.623,1.048,'oakMid','Welcome counter')
    f.b(13.841,4.241,1.099,1.201,2.744,.093,'btMarble','Counter slab')
    f.b(13.841,5.994,.353,1.156,.837,.698,'oakLight','Accessible shelf')
    f.b(13.841,5.994,.735,1.192,.868,.045,'btMarble','Low top')
    f.place('GS • Central PC',13.616,4.344,1.152,pi/2)
    f.text('RECEPTION',13.233,4.233,.729,.141,'btCream',-pi/2)
    f.b(14.483,4.571,2.091,.061,2.628,1.031,'btIndigo','Reception branding')
    f.text('UCL',14.443,4.453,2.228,.348,'btCream',-pi/2)
    f.text('CENTRAL HOUSE',14.44,4.467,1.892,.154,'btSnow',-pi/2)
    f.b(9.898,3.774,.484,.602,.81,.944,'btPly','Returns bin')
    f.b(10.208,3.769,.807,.025,.567,.088,'btMill','Slot')
    f.text('RETURNS',10.222,3.769,.529,.09,'btIndigo',pi/2)
    for x in (10.65,11.415,12.538):
        f.b(x,6.292,.449,.201,.91,.911,'btDull','Desk gate',r=.009)
        f.b(x,6.292,.922,.211,.891,.04,'brushedMetal','Reader top')
        f.b(x,6.119,.958,.122,.168,.042,'btMill','Reader')
    f.b(9.887,7.912,1.679,.527,1.762,3.358,'btGBand','Lift reveal')
    for j in (-1,1):f.b(10.164,7.924+.25*j,1.117,.058,.484,2.226,'brushedMetal','Lift panel')
    f.b(10.18,7.931,2.45,.079,.363,.176,'btMill','Indicator')
    f.text('G',10.229,7.929,2.456,.113,'btSun',pi/2)
    f.b(14.593,9.333,2.028,3.956,2.833,4.014,'concreteFine','Retained staircase enclosure')
    f.sub(14.034,7.871).glazeddoor(1.412,2.427,'btMill',False,'STAIR')
    # Passage from the porter's desk to the library entrance.
    f.sub(11.107,8.818).glazeddoor(1.773,2.445,'btDull',True)
    f.sub(11.373,11.188).glazeddoor(1.794,2.374,'btMill',True)
    f.b(11.359,11.132,2.854,2.931,.433,.661,'btPly','Library soffit')
    f.text('BARTLETT LIBRARY',11.365,10.9,2.865,.201,'btMill')
    f.b(18.208,5.557,1.999,.16,9.924,4.009,'wallIvory','Seminar wall')
    for j in range(7):
        for k in range(4):
            f.place('GS • chair %d'%((j+1)%3),2.266+j*.786,5.11+k*1.093,0,pi)
    f.b(6.794,9.367,1.989,5.344,.156,3.979,'wallIvory','Screen wall')
    f.b(6.798,9.266,2.119,4.059,.06,2.186,'btDull','Projection border')
    f.b(6.798,9.231,2.119,3.914,.021,2.052,'btMica','Projection')
    for j in range(2):
        for k in range(4):f.place('GS • meeting desk',19.442+j*2.407,2.201+k*2.311)
    f.light('Central House / reception',(11.847,4.212,3.881),417,3.663,6.445)
    f.light('Central House / stair lobby',(11.11,9.524,3.439),166,2.456,3.272)
    for y in (2.312,5.738,8.276):
        f.c(11.792,y,4.074,.023,.421,'brass','Chain',8)
        f.bulb(11.792,y,3.796,.186,'opalWarm','Pendant',16)

def library():
    g.group(P+'06 Bartlett Library / Coral and birch')
    f=F.sub(0,0,G)
    f.b(8.11,20.131,.018,4.614,17.482,.027,'carpetGrey','Floor')
    # The bright joinery wall changes depth and colour along the spine.
    f.b(10.221,15.889,1.548,.144,9.818,3.096,'btPly','Birch spine')
    f.b(10.191,24.938,2.938,.288,8.158,.397,'btPly','Birch fascia')
    f.b(13.499,20.187,1.528,.193,17.952,3.051,'btPly','Right-hand spine')
    f.b(11.757,19.805,3.055,3.517,18.339,.197,'btPly','Soffit')
    f.b(10.628,19.893,2.921,.088,18.253,.067,'opalWarm','Continuous strip')
    # Group room with a glazed entrance, and a run of pick-up cubbies.
    f.b(15.199,13.425,1.641,3.229,4.395,3.281,'btPly','Group study wall')
    f.sub(13.309,12.756,0,-pi/2).glazeddoor(1.326,2.317,'oakLight',False,'GROUP STUDY')
    f.b(13.321,12.749,1.213,.035,1.282,2.289,'btFacade','Glazed inset')
    for j in range(4):
        y=14.261+j*.644
        f.b(13.32,y,1.341,.452,.633,2.673,'btPly','Click and collect unit')
        for k in range(5):
            h=.474+k*.428
            f.b(13.058,y,h,.097,.584,.389,'btCoral' if (k+j)%4==1 else 'btAzure','Cubbies')
            if (k+j)%3:
                for q in range(3):f.b(12.984,y-.18+.058*q,h-.044,.122,.044,.244,['btIndigo','btSnow','btGold'][q],'Reserved books')
    f.text('CLICK  AND  COLLECT',12.991,15.233,2.476,.111,'btSmoke',-pi/2)
    # Enquiry point with two seated Explore PCs in a coral-lined recess.
    f.b(10.47,17.497,.445,.692,2.93,.845,'btPly','Enquiry desk')
    f.b(10.476,17.497,.899,.831,3.015,.055,'btMarble','Worktop',r=.006)
    f.b(10.372,17.48,1.812,.106,2.915,1.714,'btAzure','Recess')
    f.b(10.531,17.497,2.644,.53,3.092,.174,'btPly','Enquiry head')
    f.text('INFORMATION',10.451,17.48,2.141,.192,'btSnow',pi/2)
    f.place('GS • Central PC',10.648,17.527,.928,pi/2)
    for j in range(3):booklet(f,'btRuby',10.573,16.433,.926+.034*j,h=.031,a=.065*j)
    f.b(10.136,20.27,1.384,.401,2.716,2.714,'btPly','Portal')
    f.b(10.371,20.273,1.342,.053,2.549,2.578,'btCoral','Coral liner')
    for y in (19.017,21.517):f.b(10.458,y,1.346,.71,.091,2.646,'btCoral','Coral return')
    f.b(10.458,20.267,2.628,.698,2.523,.118,'btCoral','Coral soffit')
    f.b(10.667,20.268,2.553,.061,2.024,.046,'opalWarm','Task light')
    f.b(10.681,20.263,.758,.679,2.523,.051,'btPly','Explore shelf')
    for j in (-1,1):
        f.place('GS • Central PC',10.694,20.259+j*.584,.785,pi/2)
        f.place('GS • chair 3',11.304,20.285+j*.546,0,-pi/2)
    for j in range(2):
        f.b(10.281,22.211+j*.997,1.211,.292,.921,2.321,'btPly','Self-issue backing')
        q=f.sub(10.553,22.211+j*.997,0,pi/2)
        q.b(0,0,.839,.782,.426,.08,'btMica','Book cradle')
        q.b(0,.061,1.32,.481,.064,.371,'btMill','Self issue')
        q.b(0,.026,1.322,.416,.011,.316,'screenBlue','Touch interface')
        q.text('BORROW',0,.015,1.336,.063,'btIndigo')
    for j in range(5):
        y=21.111+j*.431
        for k in range(5):
            f.b(13.216,y,.399+k*.398,.404,.423,.386,'btAzure','Laptop locker')
            f.b(13.002,y+.133,.421+k*.398,.026,.046,.088,'btSmoke','Latch')
    for j in range(2):f.place('GS • print station',10.589,24.381+j*.939,0,pi/2)
    f.b(10.411,26.923,1.324,.477,1.722,2.61,'btPly','Water point')
    f.b(10.662,26.939,1.471,.213,.953,.91,'btAzure','Splashback')
    f.b(10.815,26.94,.884,.336,1.051,.084,'brushedMetal','Water tray')
    f.b(10.828,26.932,1.632,.187,.112,.066,'brushedMetal','Filler')
    f.text('WATER',10.689,26.934,2.126,.126,'btDull',pi/2)
    # Wall, WC and plant footprints are closed at the circulation side.
    f.b(15.151,22.082,1.92,3.126,13.099,3.843,'wallIvory','Store core')
    for y in (17.78,18.992,24.394):
        q=f.sub(13.342,y,0,-pi/2)
        q.b(0,0,1.114,.959,.177,2.228,'btDull','Reveal')
        q.b(0,-.088,1.077,.891,.051,2.137,'btPly','Flush door')
        q.b(.264,-.157,1.061,.204,.074,.04,'btMill','Lever')
        q.text('WC' if y<20 else 'STAFF',0,-.127,1.57,.128,'btSmoke')
    f.light('Central House / lobby',(11.995,14.853,2.849),173,2.113,5.674)
    f.light('Central House / issue',(11.867,20.055,2.789),181,2.021,4.374)
    f.light('Central House / lockers',(11.958,25.383,2.787),192,2.203,4.442)
    # The staff corner and its canted bay are visible from the church-side court.
    for y in (13.392,17.981,21.61,25.761):
        f.place('GS • meeting desk',8.426,y)
        f.place('GS • Swivel',8.44,y+.687)
        f.place('GS • Central PC',8.382,y,.766,pi)
    f.b(7.934,28.461,1.756,4.582,.199,3.52,'wallIvory','Office end')
    f.b(8.271,19.928,1.743,4.048,.129,3.486,'wallIvory','Office divider')

def collection():
    g.group(P+'06 Bartlett Library / G16 Collection')
    f=F.sub(0,0,G)
    f.b(13.991,34.637,.017,23.856,10.172,.031,'carpetGrey','Charcoal carpet')
    f.b(13.412,29.568,.016,22.713,1.987,.03,'carpetGrey','Charcoal carpet')
    # Long sightlines extend from an aisle through the desks to each rear window.
    for i in range(8):
        x=6.531+2.101*i
        for j in range(7):
            if i==7 and j in (2,3):continue
            f.place('GS • Birch %d'%((i*3+j)%4),x,30.816+j*.934,.036,pi/2)
        for y in (30.321,36.928):
            f.b(x,y,1.131,.633,.057,2.186,'btPly','Stack end')
            f.b(x,y+(1 if y>35 else -1)*.043,1.619,.379,.024,.221,'btIndigo','Shelfmark panel')
            f.text('H %d'%(21+i),x,y+(1 if y>35 else -1)*.061,1.622,.09,'btSnow',pi if y>35 else 0)
        f.b(x,33.679,3.896,.24,9.913,.314,'concreteFine','Drop beam')
        f.b(x+1.018,34.361,3.62,.118,9.377,.096,'btMica','Louvre')
        f.b(x+1.018,34.361,3.562,.087,9.282,.022,'opalGlow','Fluorescent tube')
        for j in range(3):f.c(x+1.019,30.431+j*3.876,3.966,.009,.631,'btDull','Suspension',6)
    for j in range(6):
        x=5.897+j*2.95
        q=f.sub(x,38.841,.041,pi/2)
        q.b(0,0,.733,1.067,1.885,.061,'btPly','Study desk',r=.006)
        q.b(0,0,.816,1.056,.046,.848,'btPly','Divider')
        for side in (-1,1):
            q.b(0,side*.918,.374,1.059,.047,.743,'btPly','Desk end')
            q.place('GS • Swivel',-.036,.613*side,.014,0 if side==1 else pi)
            booklet(q,'btCoral' if j%2 else 'btAzure',.201,.288*side,.771,.217,.32,.025,.018*j)
        if j in (1,3):q.place('GS • Central PC',-.163,-.251,.778)
    # Folios on deeper bays, then the row of three computers at the journal-room threshold.
    for j in range(4):f.place('GS • Birch %d'%j,3.107,33.141+j*1.094,.04,pi/2,(1.147,1.06,1.109))
    for j in range(3):
        y=32.258+j*1.582
        f.place('GS • meeting desk',23.293,y,.033,pi/2)
        f.place('GS • Central PC',23.309,y,.8,pi/2)
        f.place('GS • Swivel',24.081,y,.034,-pi/2)
    f.b(25.137,33.783,1.631,.279,3.623,3.219,'btPly','End panel')
    for x in (5.178,13.516,21.513):
        f.light('Central House / reading',(x,34.134,3.382),391,6.523,6.788,colour=(1,.923,.846))
    f.light('Central House / windows',(13.364,38.181,3.181),293,14.612,1.761,colour=(.804,.891,1))
    g.group(P+'06 Bartlett Library / South court reading room')
    # A glazed ridge admits top light to the infilled courtyard.
    f.b(21.004,19.583,.018,7.238,18.234,.032,'carpetGrey','Study room carpet')
    f.b(24.441,19.624,1.951,.183,18.449,3.829,'plasterWhite','Blind flank')
    f.b(20.643,11.094,1.774,7.747,.126,3.546,'wallIvory','Front wall')
    f.sub(19.132,11.178).glazeddoor(.933,2.347,'sash',False)
    f.b(19.121,11.223,1.267,.591,.062,1.657,'btGlaze','Quiet room door')
    f.b(21.783,11.184,1.599,2.827,.211,2.955,'btPly','Journals display')
    for j in range(4):
        for k in range(3):
            f.b(20.871+j*.611,11.318,.618+k*.78,.583,.148,.742,'btMica' if j!=k else 'btCoral','Inset')
            f.b(20.863+j*.611,11.423,.432+k*.78,.226,.077,.301,['btGrape','btSmoke','btGold','btAzure'][(k+j)%4],'Journal')
    f.b(20.143,11.939,3.615,7.891,2.66,.169,'plasterWhite','Acoustic ceiling')
    f.b(20.782,27.558,3.615,7.472,2.84,.169,'plasterWhite','Acoustic ceiling')
    f.b(18.347,19.695,3.601,2.418,12.952,.176,'plasterWhite','Ceiling')
    f.b(23.307,19.695,3.601,2.202,12.952,.176,'plasterWhite','Ceiling')
    for side in (-1,1):
        x=20.873+1.369*side
        f.bar((x,19.741,3.659),(20.873,19.741,4.718),12.916,.019,'clearPane','Rooflight')
        f.b(x,19.709,3.591,.109,13.041,.238,'sash','Upstand')
        for k in range(13):
            y=13.269+1.078*k
            f.bar((x,y,3.697),(20.873,y,4.745),.057,.068,'sash','Glazing rib')
    for y in (13.225,26.218):f.section([(19.512,3.557),(22.263,3.557),(20.873,4.739)],y-.033,y+.033,'clearPane','Glazed gable')
    f.b(20.873,19.729,4.751,.067,13.009,.087,'sash','Ridge')
    f.bar((24.448,19.598,2.044),(23.307,19.598,3.58),17.794,.084,'plasterWhite','Splayed soffit')
    for j in range(7):
        y=13.614+j*2.024
        f.b(20.758,y,3.168,5.577,.119,.157,'btMica','Suspended fitting')
        f.b(20.761,y,3.081,5.474,.086,.025,'opalGlow','Linear light')
        for x in (18.391,23.212):f.c(x,y,3.388,.014,.377,'btDull','Ceiling hanger',7)
    # The former quiet suite is fitted with book bays on one wall and study pods.
    for j in range(16):f.place('GS • Birch %d'%(j%4),17.934,12.01+j*.932,.036,pi/2)
    for j in range(8):
        y=12.282+j*2.055
        for x in (20.778,22.881):
            f.place('GS • pod',x,y,.046,pi/2,(1,.824,1))
    f.b(21.196,28.662,3.03,7.03,.243,.956,'btPly','Header')
    f.b(18.298,28.662,1.301,1.371,.191,2.611,'btPly','Door case')
    f.b(22.681,28.662,1.302,4.113,.19,2.601,'btPly','Door case')
    f.sub(19.793,28.619,.032,pi).glazeddoor(1.566,2.397,'oakMid',True,'JOURNALS')
    f.b(19.763,28.831,2.889,2.138,.122,.281,'btAzure','Wayfinding')
    f.text('JOURNALS',19.759,28.905,2.883,.151,'btIndigo',pi)
    for y in (14.262,20.961,25.006):f.light('Central House / skylight',(20.757,y,2.996),216,4.211,3.902,colour=(.922,.972,1))

def views():
    front=[(18.034,-4.117,.064),(14.66,-3.781,.067),(12.853,-3.679,.063),(11.903,-3.392,.064),(E,-2.771,.066),(E,-1.015,G),(E,3.714,G),(11.972,5.454,G),(11.968,6.877,G),(11.511,7.699,G),(11.171,8.616,G),(11.118,9.808,G),(11.411,11.226,G),(11.765,13.993,G),(11.942,18.011,G),(12.139,20.019,G),(12.221,24.263,G),(12.159,27.729,G)]
    z=G+.039
    F.walk('Bartlett Library | Upper Woburn Place to the rear windows',front+[(12.112,29.095,z),(11.785,29.708,z),(11.782,35.982,z),(11.717,37.119,z),(11.173,37.572,z),(6.543,37.534,z),(4.941,37.465,z)])
    F.walk('Bartlett Library | From the collection to the journals room',[(9.627,36.22,z),(9.64,30.466,z),(9.935,29.733,z),(10.738,29.454,z),(18.381,29.463,z),(19.365,29.365,z),(19.731,28.891,z),(19.752,27.361,z),(19.113,26.345,z),(19.08,22.792,z),(19.022,15.04,z)])
    F.shot(166,'Central House | Upper Woburn Place',(11.817,-18.877,9.594),(E,.251,10.916),13.13)
    F.shot(167,'Bartlett Library | Coral and birch',(12.347,23.917,2.154),(10.231,18.817,2.131),22)
    F.shot(168,'Bartlett Library | Reading by the windows',(15.947,34.314,2.372),(15.991,38.657,2.235),23)
    F.shot(169,'Bartlett Library | A roof of daylight',(19.491,27.104,2.478),(20.889,17.886,2.873),20)
def build():
    prototypes();street_face();exterior();arrival();reception();library();collection();views()
