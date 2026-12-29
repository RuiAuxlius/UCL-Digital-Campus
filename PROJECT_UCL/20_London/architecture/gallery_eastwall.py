"""Donaldson, at the end of the axis of the reading tables.

The 2024 UCL Press photograph, Survey of London 19, fig. 38, looking
east, shows the capital, bracketed return, dark mesh panels, clock on its
raised plinth, two short cases and the spring of the upper wall recess.
https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=87
Local detail tests/gallery_detail86.jpg. The earlier Commons axial photo
exposes the niche profile, arc over the oak head and relief silhouetted in
the half dome. https://commons.wikimedia.org/wiki/File:UCL_Main_library_reading_room.jpg

The read is strong at silhouette scale. Depth of recess, escutcheon,
joinery, applied mouldings, clock typography and casework are interpreted.
The dial follows the exterior pavilion clock. No claim that the real clock
shows that time or that the closed leaves give access to a room beyond.
"""
from gallery_common import O,g,pi,tau,T,sin,cos,frame,old,board,F,D
from gallery_law import NAVE,ZONE
from gallery_ornament import capital,turning,ribbon

EAST=54.779
END=NAVE.at(0,EAST)
ZC=4.186
SPRING=5.548
COLUMN='Donaldson • full Corinthian column'
MESH='Donaldson • bronze lattice'

def ring(f,section,material,n=56):
    # r and distance out from the wall. Cross section travels from the
    # circumference in towards the centre.
    ribbon('Clock bezel',[[f.p(r*cos(tau*i/n),-d,r*sin(tau*i/n))
                           for i in range(n)]for r,d in section],
           material,True,smooth=False)

def clock(q):
    f=q.at(z=ZC)
    f.rod('Oak surround',(0,-.202,0),(0,-.472,0),.644,'glWalnut',64)
    ring(f,[(.64,.37),(.675,.384),(.676,.421),(.657,.443),(.65,.477),
            (.635,.483),(.598,.489),(.568,.523)],'glWarmTimber')
    ring(f,[(.568,.523),(.55,.537),(.537,.534),(.521,.512)],'gcBrass')
    ring(f,[(.521,.512),(.512,.532),(.49,.53),(.476,.516)],'gcInk')
    ring(f,[(.476,.516),(.466,.511),(.459,.502),(.454,.49)],'gcBrass')
    f.rod('Painted dial',(0,-.462,0),(0,-.493,0),.466,'glParchment',64)
    ring(f,[(.424,.495),(.42,.496)],'gcInk')
    ring(f,[(.301,.495),(.297,.496)],'gcBrass')
    for i in range(60):
        a=i*tau/60
        f.tilt('Minute',(.423*sin(a),.423*cos(a)),(.448*sin(a),.448*cos(a)),
               -.496,.004,.009 if i%5==0 else .0048,'gcInk')
    # Applied numerals are geometry, so a close-up needs neither a font file
    # nor a text object's front normal reversed on the underside of an arch.
    for i,number in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        a=i*tau/12
        advance={'I':.034,'X':.064,'V':.059}
        x=-.5*sum(advance[c]for c in number)
        def uv(x,z):
            return x*cos(a)+z*sin(a),z*cos(a)-x*sin(a)
        def stroke(x,u,b,t,w):
            f.tilt('Hour',uv(x,b),uv(u,t),-.496,.004,w,'gcInk')
        for c in number:
            b=x+.5*advance[c]
            if c=='I':
                stroke(b,b,.309,.405,.012)
                for h in (.311,.403):stroke(b-.013,b+.013,h,h,.005)
            else:
                stroke(b+.022 if c=='X' else b,b-.023,.309,.405,.012)
                stroke(b-.022 if c=='X' else b,b+.023,.309,.405,.006)
            x+=advance[c]
    for k,(ang,length) in enumerate((((4+.931)/12*tau,.276),(.931*tau,.412))):
        w=.019 if not k else .013
        def at(x,t):
            return x*cos(ang)+t*sin(ang),t*cos(ang)-x*sin(ang)
        side=[(w,-.082),(w*.62,.061),(w*.77,length*.456),
              (w*1.43,length*.654),(w*.638,length*.763),(0,length)]
        y=-.512-.013*k
        f.shape('Blued hand',[at(x,t) for x,t in side]+
                [at(-x,t) for x,t in side[-2::-1]],y-.005,y,'gcInk')
        x,z=at(0.,-.082)
        f.rod('Balance',(x,y,z),(x,y-.005,z),.025,'gcInk',12)
    f.rod('Boss',(0,-.495,0),(0,-.541,0),.026,'gcBrass',18)
    f.rod('Pin',(0,-.54,0),(0,-.547,0),.009,'gcInk',8)

def lattice():
    with g.prototype(MESH):
        w=.693;h=2.168
        O.b('Green lining',0,0,0,w,.027,h,'gcBaize')
        for sign in(-1,1):
            for j in range(-18,19):
                z=.083*j
                lo=max(-w/2,-h/2-z);hi=min(w/2,h/2-z)
                if hi-lo>.001:
                    O.tilt('Screen',(sign*lo,z+lo),(sign*hi,z+hi),
                           -.016-.002*sign,.003,.0041,'gcMesh')
        for j in range(1,6):
            O.b('Cross rail',0,-.025,h*(j/6-.5),w,.024,.027,'glWalnut',.002)
            O.b('Reed',0,-.041,h*(j/6-.5)+.007,w,.008,.009,'glAsh')
        frame(O,0,-.014,0,w+.064,.083,h+.061,.033,'glAsh',.003)
        frame(O,0,-.053,0,w+.097,.027,h+.102,.024,'glWarmTimber',.003)

def casework(q):
    lattice()
    q.b('Back lining',0,-.137,1.649,2.959,.253,3.286,'gcInk',.004)
    q.b('Threshold',0,-.277,.041,2.957,.317,.069,'glWalnut',.006)
    q.b('Lintel',0,-.28,3.063,2.921,.217,.212,'glWalnut',.006)
    for s in(-1,1):
        x=s*.505
        q.b('Oak leaf',x,-.273,1.511,.998,.112,2.92,'glWarmTimber',.004)
        q.ins(MESH,x,-.343,1.636)
        q.b('Kickplate',x,-.346,.173,.832,.019,.147,'glWalnut',.004)
        frame(q,x,-.352,.357,.821,.052,.171,.034,'glAsh',.003)
        q.b('Lock',s*.061,-.343,1.192,.079,.041,.263,'gcBrass',.004)
        q.rod('Grip',(s*.082,-.418,1.103),(s*.082,-.418,1.292),
              .016,'gcBrass',9)
        for h in(1.103,1.292):
            q.rod('Return',(s*.082,-.418,h),(s*.059,-.347,h),.013,'gcBrass',7)
        p=q.at(s*1.217,-.339)
        p.b('Pilaster',0,0,1.542,.327,.212,3.036,'glWarmTimber',.006)
        for k in range(-3,4):
            p.b('Flute',k*.043,-.114,1.562,.019,.023,2.569,'glAsh',.003)
        for z,w,h,d,m in ((.14,.379,.28,.282,'glWalnut'),(.293,.363,.045,.262,'glMaple'),
                            (2.911,.359,.131,.247,'glAsh'),(2.988,.39,.075,.289,'glWarmTimber')):
            p.b('Capital',0,0,z,w,d,h,m,.005)
        # Small secondary responds beyond the oak pilasters.
        p=q.at(s*1.793,-.094)
        p.b('Outer pilaster',0,0,1.553,.382,.203,3.106,'gcMarl',.004)
        p.b('Field',0,-.114,1.621,.29,.076,2.614,'gcPutty',.004)
        for z,w,h in ((.176,.417,.349),(.373,.428,.057),(3.037,.439,.063),
                      (3.089,.47,.078),(3.137,.49,.034)):
            p.b('Impost',0,-.053,z,w,.254,h,'gcTorus',.004)
    for z,w,h,d,m in ((3.059,2.973,.108,.397,'glAsh'),(3.127,3.011,.053,.429,'glWarmTimber'),
                        (3.169,3.097,.044,.448,'glWalnut'),(3.201,3.158,.037,.47,'glMaple')):
        q.b('Head',0,-.303,z,w,d,h,m,.003)
    q.shape('Pediment',[(-1.567,3.216),(1.567,3.216),(0,3.446)],-.519,-.125,'glWarmTimber')
    for s in(-1,1):
        q.tilt('Rake',(0,3.444),(s*1.581,3.218),-.433,.254,.043,'glWalnut',.003)
        q.tilt('Bead',(0,3.461),(s*1.581,3.235),-.464,.203,.019,'glMaple')
    for z,w,h in ((3.382,1.026,.104),(3.467,.961,.061),(3.621,.88,.265),(3.776,.936,.072)):
        q.b('Clock plinth',0,-.292,z,w,.387,h,'glWalnut',.004)
    q.b('Inlay',0,-.496,3.582,.798,.023,.136,'glAsh',.003)
    frame(q,0,-.51,3.572,.814,.022,.176,.013,'gcBrass')
    clock(q)

def wall_fields(q):
    with g.prototype(COLUMN):
        O.b('Die',0,0,.29,.651,.645,.58,'gcMarl',.006)
        O.b('Skirt',0,0,.077,.71,.709,.131,'gcRim',.004)
        O.b('Cap',0,0,.585,.691,.682,.077,'gcPutty',.005)
        turning(O,'Base',[(.302,.621),(.299,.663),(.26,.686),(.235,.729),
                          (.24,.748),(.241,.766)],'gcMarl')
        O.tor('Torus',0,0,.701,.25,.026,'gcPearl')
        turning(O,'Column',[(.237,.765),(.232,1.326),(.22,2.853),
                           (.194,4.452),(.194,4.656)],'gcPearl')
        capital(O.at(z=4.644))
    q.b('Back',0,.117,2.773,23.394,.236,5.578,'gcMarl')
    q.b('Back',0,.107,7.785,10.677,.216,4.534,'gcPutty')
    for s in(-1,1):
        for x in (6.392,8.204,10.011):
            q.ins('Donaldson • law press '+str((int(x)+s)%5),s*x,-.17)
        q.ins(COLUMN,s*2.684,-.538)
        q.ins('Donaldson • law press '+str(1 if s<0 else 4),s*3.394,-.936,0,s=(.798,1,.851))
        for x in(1.917,3.549):
            q.b('Springing',s*x,-.133,3.112,1.844 if x>2 else .573,.211,.063,'gcTorus')
        for z,h in((1.662,2.591),(4.059,1.521)):
            p=q.at(3.634*s,-.023,z=z)
            p.b('Field',0,0,0,1.438,.04,h,'gcPutty')
            frame(p,0,-.043,0,1.431,.076,h,.061,'gcMarl',.003)
            frame(p,0,-.08,0,1.308,.068,h-.112,.027,'gcTorus',.002)
            frame(p,0,-.088,0,1.234,.067,h-.179,.034,'gcPearl',.002)
        q.b('Pedestal',3.616*s,-.079,.237,1.561,.214,.452,'gcRim')
    # A shallow blind arch behind the clock head.
    for m,d,offset,depth in (('gcRim',.002,.107,.015),('gcPearl',.027,.155,.037),
                             ('gcMarl',.066,.131,.068),('gcTorus',.137,.105,.041)):
        ribbon('Arched surround',[[q.p((2.014+w)*cos(k*pi/36),-y,3.123+
                    (1.731+w)*sin(k*pi/36))for k in range(37)]
                  for w,y in ((d,offset),(d+depth,offset),(d+depth,.017))],m,
                  reverse=True,smooth=False)
    for centre,start,stop,project,raise_ in ((0,-2.287,2.287,.746,0),
                      (-3.503,-4.748,-2.287,1.107,.099),(3.503,2.287,4.748,1.107,.099)):
        for z,h,d,mat in ((5.008,.094,-.122,'gcTorus'),(5.069,.042,-.06,'gcRim'),
             (5.113,.054,-.029,'gcPearl'),(5.226,.184,-.055,'gcPutty'),
             (5.329,.039,-.029,'gcMarl'),(5.366,.033,.015,'gcTorus'),
             (5.426,.091,-.002,'gcSlot'),(5.503,.076,.08,'gcMarl'),
             (5.548,.022,.095,'gcGilt'),(5.581,.042,.102,'gcPearl')):
            q.b('Stepped return',centre,-(project+d)*.5,z+raise_,stop-start+.003,
                project+d,h,mat,.002)
        n=round((stop-start)/.137)
        for j in range(n):
            x=start+(j+.5)*(stop-start)/n
            q.b('Dentil',x,-project-.022,5.427+raise_,.069,.076,.096,'gcPearl')
        if raise_:
            q.b('Column head',centre,-.437,5.036,stop-start,.881,.263,'gcMarl')
            for k in range(3):
                q.b('Dentil',2.297*(1 if centre>0 else -1),-.817-k*.129,
                     5.427+raise_,.069,.068,.096,'gcPearl')

def vault_end(q):
    # A blind cross-vault at the clock end. The front is a pointed curve.
    # The rear profile is semicircular. The intervening groin is a three-
    # dimensional surface, so the depth also reads from the side aisle.
    w=2.269
    def throat(i,t,inset=0.,y=0.):
        a=i*pi/56
        x=(w+inset)*cos(a)
        arch=2.133+t*(1.133-.661*abs(cos(a)))+inset
        return x,-.127-.696*t+y,SPRING+.053+arch*sin(a)
    def course(t,d,u=0):
        return [q.p(*throat(i,t,d,u))for i in range(57)]
    outline=[(-w,9.927),(w,9.927)]+[(x,z)for x,y,z in(throat(i,1)for i in range(57))]
    q.shape('Arched pocket',outline,-.817,-.744,'gcStucco')
    ribbon('Groin',[course(i/9,0)for i in range(10)],'gcMarl',reverse=True)
    for t in(0,1):
        for m,prof in (
            ('gcTorus',[(0.,0.),(.022,-.041),(.051,-.048)]),
            ('gcPearl',[(.051,-.048),(.076,-.029),(.119,-.055),(.123,-.018)]),
            ('gcMarl',[(.123,-.018),(.145,-.023),(.161,.014),(.162,.034)])):
            ribbon('Hood',[course(t,d,u)for d,u in prof],m,reverse=True,smooth=False)
    ribbon('Intrados',[course(.0,0.),course(.0,-.014,.141)],
           'gcTorus',reverse=False)
    for s in(-1,1):
        q.b('Pendentive',s*3.561,-.524,7.772,2.59,1.041,4.543,'gcStucco')
        f=q.at(3.358*s,-1.043)
        f.b('Plane',0,0,6.696,1.711,.031,1.55,'gcStucco')
        frame(f,0,-.026,6.697,1.777,.047,1.608,.063,'gcMarl',.002)
        frame(f,0,-.044,6.697,1.637,.062,1.462,.023,'gcTorus',.002)
        frame(f,0,-.053,6.697,1.568,.064,1.393,.042,'gcPearl',.003)
        # Higher triangular coffers where the side return meets the barrel.
        for i in range(3):
            walk=[(-.794+.111*i,7.732+.06*i),(.785-.105*i,7.732+.06*i),
                  (.638-.071*i,8.282-.038*i),(-.794+.111*i,9.142-.109*i)]
            f.path('Canted coffer',[(s*x,-.021-.009*i,z)for x,z in walk+[walk[0]]],
                   (.029,.021,.023)[i],('gcMarl','gcTorus','gcPearl')[i],6)
        p=q.at(1.179*s,-.821,z=8.795)
        tri=[(-.851,.457),(.866,.457),(.866,-.893)]
        for i,m in enumerate(('gcMarl','gcPearl')):
            p.path('Spandrel',[(s*x*(1-i*.18),-.015,z*(1-i*.18))for x,z in tri+[tri[0]]],.02,m,6)
    q.b('Niche',0,-.047,6.589,4.518,.108,2.171,'gcStucco')
    q.rod('Drop',(0,-.16,7.657),(0,-.159,7.096),.014,'gcMarl',6)
    for z in (7.132,6.14):
        q.ball('Knop',0,-.168,z,(.05,.049,.068),'gcTorus',9,5)
    p=q.at(0,-.144,z=6.643)
    shield=[(0,.481),(.402,.326),(.801,.089),(.527,-.123),(.367,-.332),
            (0,-.495),(-.367,-.332),(-.527,-.123),(-.801,.089),(-.402,.326)]
    for j,m in enumerate(('gcTorus','gcMarl','gcPutty')):
        k=1-.092*j
        p.shape('Escutcheon',[(x*k,z*k)for x,z in shield],-.042-.025*j,-.013-.025*j,m,.004)
    for s in(-1,1):
        for k in range(4):
            x=s*(.334+.102*k);z=.28-.067*k
            p.rod('Leaf',(x,-.088,z),(x-.085*s,-.124,z+.123),.033,'gcPearl',7,.009)
    p.ball('Boss',0,-.111,.013,(.127,.058,.136),'gcMarl',12,6)
    p.rod('Necking',(-.223,-.083,-.336),(.223,-.083,-.336),.029,'gcTorus',8)
    # A shaded wash beside the niche replaces the small high-intensity
    # emitter that formerly burned a white patch into the upper wall.
    q.light('Donaldson | mouldings',-2.942,-2.55,6.18,49.,1.001,1.78,
            (-.33,-.24,6.523),(.915,.96,1.))
    q.light('Donaldson | clock',1.578,-2.883,4.871,73.,2.112,2.374,
            (-.427,-.133,3.368),(1.,.932,.848))

def ends():
    # Reuse the exact 010 west opening and the double-sided landing geometry.
    g.group(ZONE+'Clock and reading room entrances')
    old.sidewall(old.A(0,26.744,pi),23.37,D,12.238,3.72,D+4.598,'glLatex',.243)
    O.slab('Soffit above refectory',-8.812,8.812,24.266,26.479,F-.182,F-.142,'glLatex')
    O.slab('Tympanum',-5.458,5.458,26.669,27.093,12.021,16.714,'glLatex')
    O.slab('Portal cornice',-5.436,5.436,26.934,27.16,12.006,12.162,'glBone')
    for a in(old.A(0,26.636),old.A(0,26.859,pi)):
        old.arch(a,1.846,D+3.083,D,.167,'glRelief',.167,.071,28,rise=1.47)
    old.doorway(old.A(0,26.917,pi),3.383,3.031,D,'glWalnut')
    board(NAVE.at(0,26.921,pi),0,-.039,4.852,2.97,.317,
          'DONALDSON LIBRARY',.151,'glWalnut','glParchment')
    g.group(ZONE+'Terminal bay • blind cross-vault')
    wall_fields(END)
    vault_end(END)
    g.group(ZONE+'Terminal bay • oak, brass and dial')
    casework(END)
