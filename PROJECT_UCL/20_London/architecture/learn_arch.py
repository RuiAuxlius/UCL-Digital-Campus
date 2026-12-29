"""31–34 Gordon Square.
The entrance, teaching gallery and lecture room sit on one continuous route.
The fifth-floor study rooms use the published individual desk counts. Room
boundaries are a fit to the shell and sketch plans rather than measured lines.
"""
from learn_parts import *
import ioe_arch as io

L5=io.L5
LEVELS=(.5,4.68,8.,11.32,14.64,L5)
F=Frame();G=Frame(z=.5);L=Frame(z=L5);T=Frame(58.82,152.72,.5)
PIT=(54.118,152.6,63.53,164.552)
PALETTE=dict(ioBurnish='9A5837',ioSlip='C58960',ioPaint='43312A',ioClay='DBA673',ioStone='B19572',ioCream='E6CAA0',
    ioFelt='524F53',ioSage='3D774F',ioPanel='925739',ioAsh='B97F56',ioDark='2A2627',ioPortable='D2B797',
    ioFawn='BA9A75',ioOlive='556444',ioAvocado='647741',ioEnamel='F3EACD',ioVitrine='DDDBCF',ioMarl='4C4847',
    ioQuarry='846858',ioBinder='3A5152',ioPipe='C7C0AC',ioLine='C3A976',ioCanvas='CEC5A7')
def layer(title):io.group(title)

def carve(fn):
    if hasattr(fn,'io_pit'):return fn
    def outer(name,c,d,m,*a,**kw):
        u,v,z=c;w,h,t=d
        l=u-w/2;r=u+w/2;p=v-h/2;q=v+h/2
        x,y,X,Y=PIT
        x=max(l,x);X=min(r,X);y=max(y,p);Y=min(Y,q)
        if name not in ('Paved city','Test ground') or x>=X or y>=Y:return fn(name,c,d,m,*a,**kw)
        for a1,b1,a2,b2 in ((l,p,x,q),(X,p,r,q),(x,p,X,y),(x,Y,X,q)):
            if a2-a1>.0001 and b2-b1>.0001:
                fn(name,((a1+a2)*.5,(b1+b2)*.5,z),(a2-a1,b2-b1,t),m,*a,**kw)
    outer.io_pit=True
    return outer
def prepare():
    if api.active and io.omit not in api.OMIT:return
    import sys
    if 'bloomsbury' in sys.modules:
        import bloomsbury
        bloomsbury.box=carve(bloomsbury.box)
    x,y,X,Y=PIT
    api.excavate('01 Site / Datum',(x,y,-1.52,X,Y,.141))
    # The legacy raised footway extends behind the east wall of G6.
    # Limit the notch to the same pit as the base and to the flag thickness.
    api.excavate('09 Bloomsbury / Gordon Square • garden precinct',(x,y,-.178,X,Y,.004))
    def edge(fn):
        def one(n,a,b,c,d,z,t,m):
            if n=='East return' and z==.5:
                fn(n,a,b,c,y,z,t,m);fn(n,X,y,c,d,z,t,m);return
            return fn(n,a,b,c,d,z,t,m)
        return one
    def env(fn):
        def b(n,x,y,z,w,d,h,m,*args):
            if n=='Studio wall' and 8<z<10:return
            if n=='Arcade glass' and y<150:m='clearPane'
            if n=='Blank brick face' and z>L5:m='stock'
            return fn(n,x,y,z,w,d,h,m,*args)
        return b
    def clear(fn):
        def one(x,y,z,w,h,*a,**kw):
            if 8<z<11 and 126<y<137 and x>62:return fn(x,y,z,w,h,True)
            return fn(x,y,z,w,h,*a,**kw)
        return one
    replace_during(io,'arch_envelope',flat=edge,b=env,front_window=clear)
    replace_during(io,'arch_stair',b=skip('Display case','Case interior','Case side','Case end','Case hood','Case light','Display label'),artifact=lambda fn:lambda *a:None)
    def stacks(fn):
        def emit(x,y,z,*a,**kw):
            if x<57.9 and (127.5<y<139.5 or 150<y<156.46):return
            return fn(x,y,z,*a,**kw)
        return emit
    def furniture(fn):
        def emit(x,y,z,*a,**kw):
            if (x<57.9 and 127.5<y<139.5) or y>161:return
            return fn(x,y,z,*a,**kw)
        return emit
    def retrofit(fn):
        # Legacy module uses g.instance directly. The override only applies
        # during this call and is restored even on error.
        def emit(*a,**kw):
            old=g.instance
            def place(n,xyz,*params,**opts):
                x,y,z=xyz
                if (x<57.9 and 127.5<y<139.57) or y>161:return
                return old(n,xyz,*params,**opts)
            try:
                g.instance=place;return fn(*a,**kw)
            finally:g.instance=old
        return emit
    replace_during(io,'arch_library',b=skip('Collections end panel','Papyrus','Fieldwork engraving','Plinth'),artifact=lambda fn:lambda *a:None,
        stack=stacks,desk_light=furniture,fitted_table=furniture)
    if not getattr(io.arch_library,'_io_clean',False):
        io.arch_library=retrofit(io.arch_library);io.arch_library._io_clean=True

def arch_door(f,w,h=2.321,title='',colour='ioPanel',sign='stInk'):
    for s in (-1,1):
        x=w*.5*s
        f.b(x,0,h*.5,.08,.181,h,'stIvory','Architrave')
        f.b(x+s*.04,-.105,h*.5,.114,.031,h,'stSalt','Rebate')
        a=f.sub(x,.031,0,s*pi/2)
        # Local x is signed so each leaf opens inward.
        L=w*.5-.046;X=s*L*.5
        a.b(X,0,.535,L,.066,1.051,colour,'Lower panel')
        a.b(X,0,(h+2.025)*.5,L,.072,h-2.025,colour,'Top panel')
        for j in (-1,1):a.b(X+j*(L+.181)*.25,0,1.543,(L-.181)*.5,.071,.964,colour,'Panel')
        a.b(X,0,1.544,.185,.019,.973,'clearPane','Vision glass')
        a.b(X,-.038,.139,L-.021,.011,.199,'stPewter','Kick')
        for side in (-1,1):
            a.b(s*(L-.105),side*.042,1.141,.145,.016,.423,'stSteel','Push plate')
            a.rod((s*(L-.101),side*.105,1.019),(s*(L-.101),side*.105,1.319),.014,'stRim','Door pull')
            for z in (1.03,1.31):
                a.rod((s*(L-.101),side*.045,z),(s*(L-.101),side*.104,z),.012,'stRim','Bracket')
            a.b(X,side*.038,h-.124,.328,.071,.083,'stPewter','Closer')
    f.b(0,0,h+.032,w+.129,.187,.093,'stIvory','Head')
    if title:
        f.b(0,-.099,h+.267,w+.201,.051,.29,sign,'Destination')
        f.text(title,0,-.129,h+.269,min(.167,w*1.58/len(title)),'stSnow')

def divide(f,x,X,door,y,w,z,h,label,m='stSalt',wt='ioPanel'):
    q=f.sub(door,y,z)
    for left,right in ((x,door-w/2),(door+w/2,X)):f.b((left+right)*.5,y,z+h*.5,right-left,.151,h,m,'Enclosure')
    q.b(0,0,(h+2.36)/2,w,.151,h-2.36,m,'Overdoor')
    arch_door(q,w,2.35,label,wt)

def vessels():
    f=Frame()
    # Wheel-thrown profiles. The lips turn inward and the walls return into
    # the cavity. Colour bands follow the actual radius of each profile.
    profiles=[
      [(0,.066),(.022,.089),(.042,.072),(.146,.148),(.255,.188),(.346,.172),(.408,.113),(.452,.067),(.628,.061),(.646,.092),(.67,.097)],
      [(0,.068),(.018,.088),(.029,.081),(.071,.154),(.158,.198),(.188,.201),(.21,.191),(.222,.204)],
      [(0,.071),(.024,.079),(.035,.067),(.075,.128),(.187,.161),(.281,.144),(.322,.113),(.362,.044),(.458,.051),(.483,.082)],
      [(0,.083),(.041,.088),(.094,.044),(.159,.041),(.199,.079),(.228,.191),(.266,.231),(.289,.241)],
      [(0,.062),(.022,.072),(.109,.127),(.208,.124),(.273,.054),(.327,.044),(.388,.041),(.406,.054)],
      [(0,.044),(.029,.057),(.091,.13),(.164,.132),(.21,.108),(.242,.123)]]
    for i,p in enumerate(profiles):
        m=('ioClay','ioBurnish','ioCream','ioPaint','ioSlip','ioStone')[i]
        with g.prototype('IoA | ceramic '+str(i)):
            h,r=p[-1]
            loft(f,'Fired clay',m,[(z,0,0,a,a)for z,a in p]+[(z-.003,0,0,a-.016,a-.016)for z,a in p[-1:1:-1]],24)
            def radius(z):
                for (a,r0),(b,r1) in zip(p,p[1:]):
                    if z<=b:return r0+(z-a)*(r1-r0)/(b-a)
                return p[-1][1]
            for k,v in enumerate((.171,.354,.388,.448,.646,.684,.903,.965)):
                z=v*h;r1=radius(z);r2=radius(z+.014*h)
                f.c(0,0,z+.007*h,r1+.0016,.014*h,'ioPaint'if m!='ioPaint'else'ioCream','Slip band',24,r2+.0016)
            if i in (0,2,4):
                for s in (-1,1) if i!=4 else (1,):
                    rows=[(.907,.048),(.933,.104),(.884,.162),(.781,.19),(.686,.17),(.596,.119)]
                    if i==4:rows=[(.925,.041),(.928,.084),(.889,.125),(.732,.149),(.61,.115)]
                    filament(f,[(x*s,0,z*h) for z,x in rows],.017 if i==0 else .013,m,'Loop handle')
            if i==3:
                for s in (-1,1):
                    filament(f,[(s*x,0,z) for x,z in ((.202,.241),(.281,.249),(.306,.307),(.283,.311),(.228,.278))],.014,m,'Kylix handle')
            if i in (0,1,2):
                for j in range(18):
                    t=j*tau/18
                    pts=[]
                    for k in (-1,0,1):
                        z=h*(.496+.11*(1-abs(k)));r=radius(z)+.003
                        pts.append((sin(t+k*pi/18)*r,cos(t+k*pi/18)*r,z))
                    filament(f,pts,.0038,'ioPaint','Chevrons',4)

def lectern(f):
    f.b(0,0,.068,.691,.594,.13,'ioDark','Plinth')
    f.b(0,0,.502,.562,.411,.816,'stSteel','Computer cabinet')
    f.b(0,0,.952,.81,.65,.097,'stSteel','Top')
    f.b(0,-.209,.531,.412,.024,.597,'stTrim','Door')
    for k in range(12):f.b(0,-.222,.34+.026*k,.372,.019,.009,'ioDark','Ventilation')
    f.place('Institute • library catalogue terminal',-.044,-.044,1.004)
    filament(f,[(.319,-.166,1.021),(.309,-.112,1.341),(.264,-.071,1.407),(.188,-.046,1.42)],.006,'ioDark')
    f.bulb(.183,-.045,1.42,(.035,.018,.021),'ioDark','Wind shield')


def lecture():
    layer('08 • G6 / tiered seating')
    f=Frame()
    with g.prototype('IoA | tip seat'):
        for x in (-.176,.176):
            f.b(x,.027,.194,.034,.041,.389,'stShadow','Steel tube')
            f.b(x,.041,.026,.061,.381,.048,'stDark','Foot',r=.01)
            f.rod((x,.156,.318),(x,.227,.701),.018,'ioDark','Seat rail',7)
            f.rod((x-.018,.082,.348),(x+.018,.082,.348),.034,'stSteel','Pivot',7)
        f.b(0,0,.354,.459,.404,.047,'stShadow','Seat pan',r=.01)
        f.b(0,0,.398,.469,.416,.067,'ioFelt','Pad',r=.021)
        f.b(0,.169,.536,.46,.107,.218,'ioFelt','Lumbar',r=.025)
        f.b(0,.197,.664,.462,.098,.216,'ioFelt','Upholstered back',r=.024)
        f.b(0,.238,.61,.453,.024,.281,'ioMarl','Back shell',r=.009)
        f.b(0,.239,.774,.429,.024,.009,'stGrey','Welt')
    with g.prototype('IoA | speaker seat'):
        for x in(-.244,.244):
            for y in(-.205,.205):
                f.bar((x,y,0),(x,y*.872,.443 if y<0 else .868),.033,.038,'ioFawn','Leg')
            f.b(x,0,.392,.042,.45,.061,'ioFawn','Tendon')
            f.b(x,-.119,.652,.043,.188,.038,'ioFawn','Elbow rest')
        f.b(0,0,.401,.493,.421,.061,'ioFawn','Rail')
        f.b(0,.208,.817,.51,.049,.072,'ioFawn','Backrest',r=.019)
        f.b(0,0,.451,.465,.421,.073,'ioSage','Padded seat',r=.022)
        f.b(0,.176,.718,.45,.078,.228,'ioSage','Pad',r=.019)
    f=T
    f.b(0,.609,-.095,9.36,1.455,.19,'ioMarl','Rear landing')
    f.b(0,6.504,-1.412,9.36,10.402,.233,'stPewter','Floor soffit')
    for s in (-1,1):f.b(s*4.619,5.868,1.061,.164,11.704,4.838,'stIvory','Side wall')
    f.b(0,11.666,1.18,9.426,.174,4.971,'stSalt','Stage enclosure')
    f.b(0,5.921,3.11,9.417,11.874,.091,'stIvory','Acoustic ceiling')
    # Ten rows of fixed teaching benches. Four rear places released for a
    # level entry, with no handrails in the stepped gangways.
    for k in range(10):
        h=-.128*(k+1);v=1.34+.781*k
        f.b(0,v+.39,(h-1.38)/2,9.287,.781,h+1.38,'ioMarl','Raked floor')
        f.b(0,v+.021,h+.007,9.155,.043,.014,'stIvory','Nosing')
        n=10 if k==0 else 14;w=n*.495
        for j in range(n):f.place('IoA | tip seat',(j-(n-1)*.5)*.495,v+.257,h,pi)
        f.b(0,v+.651,h+.72,w+.016,.298,.042,'ioAsh','Continuous bench top',r=.009)
        f.b(0,v+.498,h+.702,w+.015,.011,.026,'ioPanel','Lipping')
        if k==9:
            for i in range(8):f.b(0,v+.79,h+.307+i*.046,w,.021,.043,'ioPanel','Modesty louvre')
        for j in range(n//2+1):
            x=-w*.496+j*(w*.992/(n//2))
            f.b(x,v+.674,h+.355,.034,.057,.71,'ioDark','Bench standard')
            f.b(x,v+.695,h+.022,.076,.232,.044,'ioDark','Foot')
    f.b(0,10.354,-1.317,9.307,2.419,.158,'ioMarl','Speaker aisle')
    f.b(0,10.679,-1.17,8.967,1.803,.163,'ioMarl','Rostrum')
    f.b(0,9.80,-1.089,8.89,.051,.018,'stSalt','Leading edge')
    # At each end of the room, luminaires and a narrow timber-panelled return.
    for side in (-1,1):
        for j in range(13):
            y=.511+j*.892
            f.b(4.469*side,y,.647,.114,.878,3.839,'ioPanel'if j%3 else 'ioAsh','Walnut lining')
            f.b(4.407*side,y-.443,.643,.018,.014,3.834,'ioDark','Quirk')
            f.b(4.391*side,y,-1.14,.055,.89,.235,'ioDark','Skirting')
        f.b(4.139*side,5.829,2.824,.786,11.692,.475,'stSalt','Bulkhead')
        for y in (1.271,4.526,7.715,10.841):
            f.c(side*4.012,y,2.574,.079,.044,'opalWarm','Lamp',12)
    for j in range(18):
        y=.474+j*.637
        f.b(0,y,3.032,7.623,.022,.035,'stPewter','Ceiling tee')
        for s in (-1,1):
            if j%3==1:
                f.b(s*2.294,y+.309,3.029,1.241,.497,.041,'ioPipe','Diffuser')
                f.b(s*2.294,y+.309,3.001,1.191,.437,.028,'opalWarm','Prismatic panel')
            if j%4==0:f.b(s*3.083,y+.217,3.021,.292,.303,.05,'stGrey','Loudspeaker')
    for j in range(13):f.b((j-6)*.586,5.873,3.043,.014,11.6,.029,'stPewter','Tee')
    layer('08 • G6 / teaching wall')
    f.b(0,11.514,.823,6.692,.135,3.69,'stSnow','Teaching wall')
    f.b(0,11.411,.82,6.572,.057,3.192,'ioEnamel','Whiteboard')
    for y in (-.147,.147):
        f.b(0,11.36,-.529+y,6.6,.06,.047,'stSteel','Sliding trim')
    f.b(0,11.25,2.62,4.603,.224,.194,'stSalt','Roller housing')
    f.b(0,11.174,1.369,4.367,.03,2.468,'ioDark','Screen edge')
    f.b(0,11.146,1.369,4.243,.027,2.381,'ioEnamel','Screen')
    a=f.sub(0,11.109,1.366)
    # Original illustration, traced from the same vessel profile as the
    # teaching cases. It is not a photograph or an attribution of a real talk.
    a.text('The shape of a vessel',-.584,0,.822,.265,'stInk')
    a.text('Rim     /     shoulder     /     foot',-.829,0,.464,.158,'ioPanel')
    for i in range(4):
        q=a.sub(-1.537+i*.539,0,-.274)
        for s in (-1,1):
            q.bar((-.214,0,-.429),(.214,0,-.429),.009,.017,'ioLine')
            filament(q,[(s*r*(.958+sin(i+t*5)*.27),-.02,t*.94-.42) for t,r in (
                (0,.094),(.056,.075),(.252,.171),(.429,.182),(.563,.083),(.752,.069),(.804,.092))],.012,'ioPaint')
    a.b(1.234,0,0,1.37,.021,1.913,'ioPanel','Inset')
    for s in (-1,1):
        filament(a,[(1.234+r*s,-.023,(t-.433)*1.938)for t,r in ((0,.131),(.042,.139),(.096,.101),(.317,.331),(.49,.362),(.624,.292),(.689,.118),(.821,.111),(.861,.162))],.019,'ioCream')
        filament(a,[(1.234+r*s,-.028,t)for r,t in ((.113,.706),(.249,.726),(.344,.573),(.344,.396),(.298,.337))],.021,'ioCream')
    for z,w in ((-.839,.279),(-.468,.388),(.109,.734),(.83,.321)):a.b(1.234,-.03,z,w,.01,.021,'ioCream','Linework')
    for j in range(4):f.place('IoA | speaker seat',-.664+j*.631,11.027,-1.088)
    f.b(.137,10.306,-.343,2.123,.633,.071,'ioFawn','Panel table',r=.012)
    for x in(-.817,1.097):
        for y in (10.048,10.562):f.b(x,y,-.73,.049,.055,.713,'ioFawn','Table legs')
    lectern(f.sub(-3.152,10.472,-1.088,pi))
    for x in (-3.836,3.836):
        f.b(x,11.383,1.566,.381,.317,.611,'stDark','Speaker cabinet')
        for z,r in ((1.681,.071),(1.477,.114)):f.rod((x,11.193,z),(x,11.226,z),r,'stShadow','Cone',12)
    f.c(0,5.519,2.779,.032,.487,'stPewter','Projector support')
    f.b(0,5.501,2.495,.527,.379,.211,'stSalt','Projector',r=.023)
    f.rod((.118,5.691,2.481),(.118,5.744,2.481),.071,'stDark','Lens',13)
    for j in range(7):f.b((j-3)*.038,5.306,2.495,.017,.021,.123,'stSteel','Ventilation')
    for y in (2.517,6.477,9.762):
        for x in(-2.416,2.174):f.light('G6 • ceiling panel',(x,y,2.87),142,3.064,2.348,None,(1,.91,.834))
    f.light('G6 • screen',(0,9.155,1.986),66,3.316,1.458,(0,11.091,1.037),(1,.952,.91))


def gallery():
    layer('07 • A. G. Leventis Gallery / exhibition cases')
    f=G
    vessels()
    divide(f,51.86,63.471,58.493,123.788,1.936,0,3.948,'A. G. Leventis Gallery')
    divide(f,51.86,63.461,61.83,149.728,1.846,0,3.945,'G6   /   Lecture Theatre')
    divide(f,54.112,63.452,61.83,152.71,1.846,0,3.914,'G6')
    f.b(55.845,136.754,1.984,.121,25.985,3.971,'stWarm','Lining')
    f.b(53.667,136.701,1.912,4.294,25.699,3.786,'stIvory','Non-public area')
    f.b(59.733,136.717,.009,7.581,25.788,.018,'ioQuarry','Polished floor')
    for i in range(16):
        y=124.11+i*1.6
        f.b(59.717,y,.021,7.618,.008,.004,'stGrout','Joint')
    for i in range(5):f.b(56.301+i*1.58,136.739,.021,.009,25.738,.004,'stGrout','Joint')
    r=Random(772911)
    for i in range(7):
        y=125.899+i*3.333
        a=f.sub(56.62,y,0,pi/2)
        a.b(0,.01,.416,3.285,1.092,.814,'ioVitrine','Plinth')
        a.b(0,.01,.077,3.291,.979,.132,'stSteel','Recess')
        a.b(0,.011,.828,3.292,1.145,.076,'stPewter','Case bead')
        a.b(0,-.525,1.715,3.26,.013,1.712,'clearPane','Glass front')
        for side in (-1,1):a.b(side*1.601,0,1.715,.011,1.079,1.712,'clearPane','Glass end')
        a.b(0,.477,1.681,3.257,.063,1.935,'ioCanvas' if i%2 else 'stSalt','Display back')
        a.b(0,.012,2.633,3.302,1.134,.137,'ioVitrine','Case head')
        a.b(0,-.51,2.641,3.315,.114,.174,'stSteel','Edge')
        a.b(0,-.473,2.532,3.18,.085,.017,'opalWarm','Case light')
        for s in (-1,1):
            a.b(s*1.613,-.538,1.685,.033,.047,1.744,'stSteel','Glass corner')
            a.b(s*1.616,.398,1.68,.028,.032,1.729,'stSteel','Clip rail')
        a.b(-1.204,.398,1.711,.804,.019,1.569,'stInk','Interpretive panel')
        a.text(('CYPRUS','AEGEAN','EGYPT','CRETE','LEVANT','GREECE','CERAMICS')[i],-1.205,.376,2.251,.109,'stIvory')
        a.text(str(i+1).zfill(2),-1.206,.371,1.974,.242,'ioCream')
        for k in range(7):a.b(-1.207,.371,1.719-.066*k,r.uniform(.433,.616),.015,.009,'stIvory','Caption')
        for j,z in enumerate((.875,1.445,1.989)):
            a.b(.031,-.022,z,3.101,.822,.024,'stPaper' if not j else 'clearPane','Glass shelf')
            a.b(.031,-.437,z,3.107,.017,.019,'stRim','Shelf trim')
            for k in range(5):
                x=-.726+.51*k
                kind=(i+j*3+k*5)%6;scale=r.uniform(.689,.886) if kind else .744
                a.place('IoA | ceramic '+str(kind),x,.018,z+.014,r.uniform(-.41,.25),scale)
                a.b(x,-.327,z+.026,.197,.139,.016,'stSnow','Specimen card')
                for n in range(3):a.b(x,-.372+.029*n,z+.036,.112+.011*n,.011,.003,'stSteel','Caption')
        a.light('IoA • vitrine',(0,-.264,2.45),21.,2.847,.34,(0,.073,1.431),(1,.848,.642))
    layer('07 • A. G. Leventis Gallery / exhibits and benches')
    f.b(56.437,148.309,1.504,.237,2.426,2.808,'ioPaint','End board')
    a=f.sub(56.569,148.316,1.647,pi/2)
    a.text('A. G. Leventis',0,-.002,.859,.247,'stSnow')
    a.text('Cyprus and the Eastern Mediterranean',0,-.002,.557,.102,'ioCream')
    for j in range(11):
        t=j*tau/11
        a.rod((.512*sin(t),-.013,.509*cos(t)-.401),(.512*sin(t),-.026,.509*cos(t)-.401),.137,'ioClay'if j%2 else'ioStone','Ceramic design',12)
    for y in (126.116,130.98,135.831,140.771,145.926):
        for x in (59.694,62.38):f.c(x,y,3.571,.114,.194,'stInk','Spotlight',9,.083)
        f.light('IoA • Leventis',(59.717,y,3.384),89,3.648,3.179,None,(1,.882,.762))
        a=f.sub(62.622,y,.02,-pi/2)
        a.b(0,0,.266,2.641,.529,.358,'ioDark','Bench base')
        for k in range(4):
            a.b((k-1.5)*.66,.012,.469,.652,.531,.127,'stLeather','Padded seat',r=.036)
            a.b((k-1.5)*.66,.218,.763,.645,.109,.532,'stLeather','Back cushion',r=.054)
        a.b(0,.061,.083,2.313,.339,.171,'stSteel','Plinth')
    for x in (59.694,62.38):
        f.b(x,136.878,3.713,.084,24.931,.097,'stInk','Track')
        for k in range(9):f.c(x,125.383+2.914*k,3.827,.023,.242,'stSteel','Suspension')
    for j in range(7):
        y=121.526+(j+.5)*(26.974/8)
        if y<124:continue
        for k in range(12):
            f.b(63.394,y,3.021-k*.079,.113,3.113,.019,'stIvory','Venetian blind')
        for s in(-1,1):f.c(63.332,y+s*1.236,2.62,.004,1.017,'stPaper','Blind cord',4)
    # The narrow double-door lobby lies between the gallery and G6.
    f.b(54.498,151.201,1.834,.182,2.967,3.665,'stIvory','Return')
    f.b(58.831,151.162,.008,8.756,2.712,.017,'ioFelt','Entrance mat')
    f.b(57.617,152.584,1.607,4.268,.081,1.263,'ioPanel','Plywood')
    f.text('G6   /   Lecture Theatre',57.616,152.531,1.608,.277,'stSnow')
    f.b(58.991,151.285,3.128,8.862,3.153,.074,'stSalt','Ceiling')
    for x in (56.875,61.113):f.b(x,151.166,3.072,1.261,.573,.061,'opalGlow','Troffer')
    f.light('IoA • G6 foyer',(59.821,151.071,2.99),104,4.556,1.322)


def stair():
    layer('09 • Square entrance / stone, rails and lamps')
    # Canopy depth, mill-finished strips, rain drip, pale lobby handrails.
    f=G.sub(64.376,120.277,0,pi/2)
    for s in (-1,1):
        q=f.sub(2.742*s)
        q.b(0,-.757,3.461,.085,3.385,.41,'stWarm','Canopy hem')
        q.b(0,-.758,3.262,.113,3.399,.042,'stRim','Drip')
        q.b(-.741*s,-1.072,.016,.169,.776,.042,'stPewter','Post base')
        q.rod((-.741*s,-.681,.941),(-.741*s,-1.403,.941),.032,'brushedMetal','Approach rail',9)
        q.rod((-.741*s,-1.403,.941),(-.741*s,-2.433,.476),.032,'brushedMetal','Return',9)
        for v,h in ((-.692,.95),(-1.317,.95),(-2.374,.502)):q.c(-.741*s,v,h-.457,.032,.913,'brushedMetal','Post',9)
    for i in range(18):f.b(-2.529+i*.295,-.774,3.204,.009,3.204,.012,'stInk','Blue soffit joint')
    for i in range(3):
        for v in (i*.313+1.661,i*.313+1.701):
            f.b(0,-v,.003-.149*i,3.773,.015,.007,'stFlint','Traction strip')
    for x in (-1.712,1.712):
        f.b(x,.798,1.439,1.053,.069,.074,'stSalt','Manifestation')
        f.b(x,.799,1.028,1.053,.068,.052,'stSalt','Manifestation')
        f.b(x,.797,.114,1.081,.073,.197,'stPewter','Kickplate')
        for k in (-.484,.484):f.b(x+k,.807,1.39,.037,.083,2.717,'stSteel','Meeting rail')
    f.b(0,2.124,.012,2.616,2.214,.024,'stInk','Scraper mat')
    for i in range(28):f.b(0,1.045+.078*i,.029,2.558,.017,.008,'stPewter','Aluminium strip')
    f.b(0,3.857,3.68,5.173,.529,.584,'stSalt','Ceiling beam')
    f.b(.061,3.555,3.094,3.136,.095,.489,'stCobalt','Header')
    f.text('Library   5      /      Gallery    G',0,3.499,3.094,.196,'stSnow')
    for j in(-1,1):f.c(j*1.381,3.564,3.544,.019,.428,'stSteel','Hanger',8)
    for x in (56.915,61.383):
        G.b(x,119.98,3.852,.129,7.672,.092,'stPewter','Track')
        G.light('IoA • via Gordon Square',(x,119.141,3.482),84,2.785,2.046)
    layer('09 • Stair / underside, handrail returns, floor index')
    for k,(z,Z) in enumerate(zip(LEVELS,LEVELS[1:])):
        h=(Z-z)*.5
        for j,y in enumerate((114.768,112.536)):
            a,b=(58.684,55.026)if not j else(55.026,58.684)
            low=z+h*j;hi=low+h
            F.bar((a,y,low-.121),(b,y,hi-.121),2.079,.207,'stWarm','Folded concrete')
            for s in(-1,1):
                v=y+s*.985
                F.bar((a,v,low+.187),(b,v,hi+.187),.034,.062,'stInk','Base rail')
                F.bar((a,v,low+.422),(b,v,hi+.422),.021,.029,'stInk','Middle rail')
                for i in range(24):
                    u=(i+.5)/24
                    F.c(a+(b-a)*u,v,low+h*u+.621,.009,.799,'stInk','Picket',5)
        for y,dy in ((113.783,-1),(113.521,1)):
            F.rod((58.685,y,z+(0 if dy<0 else 2*h)+1.028),(59.038,y,z+(0 if dy<0 else 2*h)+1.028),.035,'oakDark','Level handrail')
        filament(F,[(55.026-.139*sin(t),113.653+.131*cos(t),z+h+1.028)for t in (i*pi/12 for i in range(13))],.035,'oakDark','Half landing handrail')
        # Avoid the different rear window heights across floors. Broad glazed
        # sidelights are set in the side facing Gordon Square.
        for x in (60.988,62.278):
            F.b(x,113.544,Z-.394,.143,2.533,.116,'stSteel','Suspended light')
            F.b(x,113.544,Z-.452,.109,2.406,.017,'opalGlow','Diffuser')
        F.light('IoA • stair landing',(61.135,113.736,Z-.53),81,2.054,2.418)
        a=F.sub(63.81 if k else 63.219,113.311,z,-pi/2)
        a.b(0,0,1.642,1.296,.064,1.634,'stInk','Floor plate')
        a.text('0'+str(k),0,-.046,1.896,.727,'stIvory')
        a.text('Gallery' if k==0 else 'Teaching',0,-.047,1.282,.176,'stIvory')
        a.text('Library   /   5',0,-.047,1.045,.128,'stOcher')
        if k in (1,3,4):
            u=F.sub(0,0,z)
            u.b(57.86,123.872,1.552,12.163,.143,3.1,'stSalt','End wall')
            u.b(55.131,120.025,1.543,6.322,7.666,3.092,'stWarm','Non-public study rooms')
            u.b(59.121,119.831,1.05,.082,2.131,2.1,'ioPanel','Private door')
            u.b(59.156,119.831,2.177,.153,2.256,.172,'stSteel','Overdoor')
            u.b(60.874,119.912,2.856,.24,4.012,.084,'opalGlow','Linear light')
            u.light('IoA • private landing',(61.313,119.883,2.684),76,2.241,3.814)
            u.b(60.884,123.773,1.745,2.061,.046,.961,'ioBinder','Orientation')
            u.text('Institute of Archaeology',60.884,123.734,1.851,.14,'stSalt')
            u.text('GORDON SQUARE',60.884,123.734,1.562,.086,'stOcher')
    layer('10 • 209 / classroom')
    f=F.sub(0,0,8.)
    f.b(55.204,121.496,1.546,6.289,10.697,3.082,'stWarm','Enclosure')
    f.b(58.418,121.721,1.55,.162,10.943,3.101,'stSalt','Return')
    # Only a public classroom is modelled beyond the second-floor landing.
    divide(f,51.954,63.984,60.911,127.32,1.822,0,3.104,'209   /   Seminar')
    f.b(57.811,138.424,1.542,12.117,.158,3.092,'stIvory','End')
    f.b(53.706,132.828,1.542,3.546,11.072,3.091,'stSalt','Storage wall')
    f.b(59.706,132.816,.01,8.442,10.899,.02,'stCord','Carpet')
    f.b(59.721,132.713,3.021,8.519,11.011,.049,'stIvory','Ceiling')
    for i in range(17):f.b(59.69,128.025+i*.586,2.986,8.494,.014,.018,'stPewter','Tee')
    for i in range(15):f.b(55.594+i*.586,132.766,2.99,.013,10.864,.019,'stPewter','Tee')
    for y in (129.451,132.048,134.843,137.361):
        for x in (56.916,59.773,62.472):f.b(x,y,2.971,.604,.616,.021,'opalWarm','Light')
        f.light('IoA • 209',(59.493,y,2.914),141,5.962,1.564)
    for x in (57.548,61.842):
        for i in range(5):
            y=129.794+i*1.496
            for offset in (-.679,.679):
                a=x+offset
                io.fitted_table(a,y,8.026,1.341,.618,'stOak')
                for u in (-.324,.324):f.place('IoA • curved study chair',a+u,y-.584,.017,pi)
            if i%2==1:f.place('Institute • desk still life',x+.538,y,.79)
    f.b(59.705,138.243,1.531,5.278,.083,1.791,'stPewter','Board')
    f.b(59.705,138.19,1.531,5.211,.028,1.715,'stSnow','White surface')
    f.b(59.721,138.097,1.617,2.837,.142,1.643,'stInk','Display')
    f.b(59.714,138.013,1.625,2.734,.03,1.552,'stTeal','Projection')
    for j in range(13):
        pts=[(-1.241+q*.052,-.012-j*.0004,.046*sin(q*.27)+.051*cos(j*.733+q*.538)+.065*j-.526) for q in range(49)]
        filament(f.sub(59.714,137.99,1.625),pts,.007,'stOcher' if j%3 else 'ioEnamel','Stratigraphy',5)
    f.text('Reading the landscape',59.711,137.963,2.117,.164,'stIvory')
    f.b(59.723,138.055,2.512,.201,.129,.072,'ioDark','Camera')
    f.rod((59.723,137.975,2.512),(59.723,137.989,2.512),.023,'stSteel','Lens')
    lectern(f.sub(56.691,137.242,.021,pi))
    for i in range(5):
        y=110.57+(i+9.5)*(148.12-110.57)/20
        f.b(63.914,y,2.655,.193,1.411,.174,'stSalt','Blind head')
        f.b(63.842,y,2.476,.028,1.327,.26,'stLinen','Blind')
        f.b(63.878,y,.758,.336,1.331,.058,'stOak','Sill')
    for j in range(5):
        y=117.098+j*2.129
        f.b(61.047,y,2.974,2.328,.187,.073,'opalWarm','Concourse light')
        f.light('IoA • 2nd floor',(61.288,y,2.854),36,1.842,1.159)


def carrels():
    layer('11 • 505 and 506 / individual study')
    f=Frame()
    with g.prototype('IoA | small desk'):
        f.b(0,0,.722,1.169,.728,.048,'ioAsh','Worktop',r=.01)
        f.b(0,0,.751,1.142,.716,.011,'stOak','Veneer')
        for s in(-1,1):
            f.b(s*.519,0,.377,.064,.501,.662,'ioPanel','Side')
            f.b(s*.519,0,.032,.067,.564,.064,'ioDark','Foot')
        f.b(0,.211,.819,.343,.083,.113,'stSteel','Outlet')
        for x in(-.099,.093):
            f.b(x,.162,.82,.067,.026,.083,'stSalt','Faceplate')
            for l in (-1,1):f.b(x+.016*l,.144,.823,.008,.009,.009,'stDark','Pins')
        f.b(0,.316,1.021,1.139,.053,.531,'ioBinder','Sound screen',r=.023)
        f.b(.554,-.019,.936,.037,.694,.366,'ioBinder','Divider',r=.014)
        f.place('IoA • curved study chair',-.036,-.661,.0,pi)
    with g.prototype('IoA | folio'):
        f.b(0,0,.01,.414,.286,.019,'ioPanel','Cloth')
        for s in(-1,1):
            f.b(s*.103,0,.022,.203,.282,.014,'ioCream','Paper',r=.003)
            for i in range(11):
                f.b(s*.106,.112-.02*i,.03,.151 if i%3 else .102,.0021,.0013,'stDrab','Rules')
            f.b(s*.096,.128,.031,.112,.004,.002,'ioPaint','Title')
        f.rod((-.021,-.096,.04),(.076,.116,.043),.006,'stOcher','Pencil',7)
    with g.prototype('IoA | floor plant'):
        f.c(0,0,.173,.147,.329,'ioBurnish','Terracotta',15,.219)
        f.c(0,0,.317,.233,.069,'ioPaint','Rim',15)
        f.c(0,0,.354,.202,.022,'stEarth','Soil',15)
        for j in range(17):
            t=j*2.406;x=cos(t);y=sin(t)
            z=1.172-.027*j
            filament(f,[(x*.06,y*.07,.338),(x*.139,y*.131,z-.153),(x*.177,y*.17,z)],.008,'stPine','Stem',5)
            v=[];fac=[]
            for k in range(8):
                u=k/7;w=.089*sin(pi*u)**.7;r=.172+(.142+j*.006)*u;h=z+.042*sin(pi*u)-.116*u
                for a in(-1,0,1):v.append((x*r-a*w*y,y*r+a*w*x,h-.035*abs(a)))
                if k:
                    for a in(-3,-2):b=k*3+a;fac.append((b,b+1,b+4,b+3))
            g.mesh('Waxy leaves',v,fac,('ioOlive','ioAvocado','stGreen')[j%3],True)
    f=L
    for y in(127.568,133.615,139.487):
        f.b(54.546,y,1.614,5.383,.142,3.221,'stSalt','Quiet room')
        f.b(54.544,y,3.211,5.41,.175,.118,'ioPipe','Casing')
    for j,(y,Y,tag) in enumerate(((127.568,133.615,'505'),(133.615,139.487,'506'))):
        v=(y+Y)/2
        a=f.sub(57.171,v,0,pi/2)
        divide(a,-(Y-y)*.5,(Y-y)*.5,0,0,1.574,.001,3.212,tag+'  /  Quiet study')
        for side in(-1,1):
            a.b(side*1.842,-.098,1.62,1.43,.058,1.689,'ioPanel','Oak frame')
            a.b(side*1.842,-.132,1.62,1.396,.019,1.643,'stIvory','Mount')
            a.b(side*1.842,-.144,1.72,1.238,.015,1.146,'ioBinder','Print')
            a.text(('Gordon Square' if side<0 else 'Archaeology'),side*1.842,-.154,.992,.111,'ioPaint')
            for l in range(7):
                u=side*1.842
                for s in(-1,1):
                    filament(a,[(u+s*x*(1-.078*l),-.158-.0009*l,1.241+.914*h)for x,h in (
                        (.156,0),(.163,.061),(.281,.145),(.401,.436),(.361,.567),(.124,.729),(.134,.896),(.217,.938))],.013,'ioCream' if l%2 else 'ioSlip','Print',4)
        for k in range(8 if j else 7):
            x=52.667+1.193*(k%4);p=(y+.618 if k<4 else Y-.618)
            f.place('IoA | small desk',x,p,.012,pi if k<4 else 0)
            if k%3==0:f.place('IoA | folio',x,p-.112*(1 if k>3 else -1),.769,pi if k<4 else 0)
            if k in(2,4):io.desk_light(x+.227,p-.144 if k<4 else p+.144,L5+.77)
        if not j:f.place('IoA | floor plant',56.301,Y-.683,.01)
        for k in range(8):
            f.b(52.288+k*.622,v,3.008,.016,Y-y-.112,.026,'ioPipe','Ceiling rail')
            f.b(54.541,y+.713+k*.615,3.016,5.077,.018,.03,'ioPipe','Ceiling rail')
        for x in(53.269,55.759):
            for p in(v-1.487,v+1.487):f.b(x,p,2.993,1.194,.263,.021,'opalWarm','Panel')
        f.light('IoA • quiet study',(54.372,v,2.884),147,3.767,3.835,None,(1,.943,.861))
        for k in range(3):
            p=y+(k+.5)*(Y-y)/3
            f.b(52.015,p,2.738,.293,1.931,.131,'stSteel','Roller')
            f.b(52.027,p,2.508,.047,1.743,.328,'ioCanvas','Blind')
            if k==1:f.place('Institute • trailing ivy',52.047,p,.788,.41,.672)
    layer('12 • Kenyon Study Room')
    divide(f.sub(57.469,153.234,0,pi/2),-2.997,3.061,0,0,1.478,0,3.233,'Kenyon Study Room')
    for y in(150.207,156.316):f.b(55.856,y,1.605,3.277,.163,3.237,'stSalt','Lining')
    f.b(55.571,153.274,.74,1.046,3.827,.065,'ioFawn','Seminar table')
    for x in(55.176,55.948):
        for y in (151.821,154.642):f.b(x,y,.354,.078,.071,.719,'stSteel','Leg')
    # Leave a break in the seating where the door opens onto the table.
    for j in (0,1,2,3,5):
        f.place('IoA • curved study chair',55.562+(-.839 if j<3 else .852),151.85+(j%3)*1.349,.009,pi/2 if j>2 else -pi/2)
    f.place('IoA • curved study chair',55.522,150.945,.009,pi)
    f.place('IoA • curved study chair',55.552,155.583,.009)
    f.place('IoA | folio',55.543,152.091,.771)
    f.b(55.808,150.318,1.627,2.546,.092,1.535,'stSteel','Frame')
    f.b(55.808,150.374,1.627,2.487,.026,1.467,'stSnow','Board')
    f.text('Kenyon',55.807,150.4,1.726,.361,'ioBinder',pi)
    f.text('Study room',55.807,150.4,1.382,.16,'ioPanel',pi)
    f.b(55.946,153.277,3.058,2.107,.447,.067,'opalWarm','Ceiling rose')
    f.light('IoA • Kenyon',(55.924,153.248,2.956),103,1.817,3.324)
    layer('12 • Rear study / height-adjustable tables')
    for k,x in enumerate((55.153,56.634,58.923,60.492,62.085)):
        a=f.sub(x,163.259,0,0)
        h=(.765,.789,1.013,.749,.878)[k]
        a.b(0,0,h,1.391,.752,.042,'ioFawn','Adjustable worktop',r=.014)
        for t in (-1,1):
            a.b(t*.507,.009,.304,.088,.107,.539,'stSteel','Drive')
            a.b(t*.507,.009,h*.5+.151,.077,.092,h-.349,'stPewter','Lift')
            a.b(t*.507,.009,.028,.126,.649,.057,'stSteel','Base')
        a.b(.466,-.376,h-.044,.16,.081,.055,'ioDark','Controller')
        for j in range(4):a.b(.416+.035*j,-.42,h-.043,.019,.009,.017,'stIvory','Control')
        a.b(0,.318,h+.239,1.32,.049,.421,'ioBinder','Sound screen',r=.019)
        if k!=2:a.place('IoA • curved study chair',.063,-.713,.013,pi)
        if k%2==0:a.place('IoA | folio',-.119,-.052,h+.023,.084*k)
        io.desk_light(x+.434,163.306,L5+h+.024)
    f.b(58.881,164.418,1.97,5.186,.087,.893,'ioPanel','Wall panel')
    f.b(58.881,164.317,1.966,5.08,.098,.812,'stSalt','Inset')
    f.text('Quiet study',58.868,164.235,2.081,.259,'ioPaint')
    f.text('Height-adjustable desks',58.859,164.234,1.8,.137,'ioBinder')
    for x in(54.58,63.485):f.place('IoA | floor plant',x,162.136,.01)
    f.light('IoA • end study',(58.791,162.873,2.922),178,6.668,1.649)


def library():
    layer('13 • Library / teaching collection, loans and periodicals')
    f=L
    # Glazed lobby furniture, keyboard returns, plant stand and printer.
    a=f.sub(54.005,121.049,0,pi)
    for j in range(32):a.b((j-15.5)*.122,-.009,.466,.039,.022,.808,'ioPanel','Fluting')
    a.b(0,-.032,.555,2.906,.041,.393,'ioBinder','Fascia')
    a.text('Teaching and issue desk',0,-.061,.555,.161,'stIvory')
    a.b(.659,.311,1.083,.476,.291,.136,'stDark','Return tray')
    a.b(.659,.311,1.156,.421,.26,.021,'ioCream','Returns')
    # Under-counter terminals and a hinged screen.
    for j in range(3):
        q=f.sub(63.467,120.333+j*.869,0,-pi/2)
        q.b(0,0,.947,.769,.71,1.824,'ioDark','Locker')
        for i in range(7):
            q.b(0,-.368,.216+.202*i,.678,.046,.174,'stPewter','Laptop tray')
            q.b(0,-.396,.22+.202*i,.193,.023,.022,'stInk','Slot')
            q.b(.251,-.405,.223+.202*i,.029,.015,.023,'opalWarm','Indicator')
        q.b(0,-.374,1.702,.679,.033,.233,'ioBinder','Top')
        q.text('Laptop loans',0,-.396,1.701,.089,'stIvory')
    f.place('IoA | floor plant',56.704,120.446,.014,0,1.156)
    # Loose issues, labels and wall shelves along the circulation side.
    for i in range(3):
        q=f.sub(56.945,123.417+2.098*i,0,pi/2)
        q.b(0,-.227,1.842,.438,.035,.491,'stIvory','Range card')
        q.b(0,-.251,2.033,.423,.037,.102,'ioBinder','Subject')
        q.text(('Fieldwork','Cyprus','Aegean')[i],0,-.282,2.033,.057,'stIvory')
        for k in range(5):q.b(0,-.271,1.902-k*.051,.327-k%2*.091,.023,.007,'stSteel','Guide')
    f.b(62.716,162.721,2.696,2.283,.064,.423,'ioBinder','Index')
    f.text('Periodicals',62.716,162.669,2.695,.173,'stSnow')
    for x in (-.934,.934):f.c(62.716+x,162.717,3.064,.014,.31,'stInk','Hanger',7)
    for j in range(9):
        y=140.164+j*2.152
        for s in(-1,1):
            x=57.293 if s<0 else 59.583
            if s<0 and j in(5,6,7):continue
            a=f.sub(x,y,0,-s*pi/2)
            a.b(0,-.039,.174,.493,.054,.213,'ioPanel','Kick board')
            a.b(0,-.062,2.087,.462,.049,.137,'ioBinder','Series')
            a.text(('A'if s<0 else 'P')+'   '+str(j+1),0,-.098,2.082,.079,'stSnow')
    # Library profiles include brass shades, a ball chain and a milky lens.
    with g.prototype('IoA | courtesy lamp'):
        a=Frame()
        a.c(0,0,.017,.101,.032,'stRim','Base',16,.069)
        a.c(0,0,.197,.013,.366,'stRim','Shaft',8)
        a.c(0,0,.344,.021,.024,'stRim','Neck')
        a.rod((-.147,0,.38),(.147,0,.38),.013,'stRim','Pivot')
        a.rod((-.126,0,.396),(.126,0,.396),.072,'ioOlive','Shade',12)
        a.b(0,-.021,.344,.232,.068,.019,'opalWarm','Lens')
        a.c(.101,-.071,.277,.003,.157,'stRim','Chain',5)
        a.bulb(.101,-.071,.201,.01,'stRim','Finial',7)
    for b,y in enumerate((121.5,127.28,133.065)):
        for j in range(4):
            x=61.424;p=y+j*1.19
            for s in(-1,1):
                if (j+s*2+b)%5==0:continue
                if (j+s+b)%4==1:f.place('IoA | folio',x+s*.525,p,.772,s*pi/2)
                if j%2==0:f.place('IoA | courtesy lamp',x+s*.209,p+.371,.77,s*pi/2)
            if j==1:f.place('IoA | ceramic '+str((b+2)%6),x,p,1.391,pi/2,.489)
        f.b(x, y+1.785,1.062,.071,4.661,.093,'ioBinder','Centre strip')
    # Horizontal glazing bars, window cords and heaters seen from the desks.
    for j in range(10):
        y=110.57+(j+5.5)*(148.12-110.57)/20
        a=f.sub(64.032,y,0,-pi/2)
        a.b(0,-.082,.466,1.044,.106,.443,'ioPipe','Radiator')
        for k in range(16):a.b((k-7.5)*.063,-.143,.465,.023,.018,.428,'ioPipe','Fin')
        a.b(0,-.062,.737,1.353,.279,.052,'ioFawn','Sill')
        a.b(0,-.039,2.683,1.334,.137,.111,'ioPipe','Blind')
        if j%3:a.b(0,-.072,2.462,1.089,.029,.469,'ioCanvas','Linen')
        a.c(-.494,-.105,2.247,.004,.816,'stRim','Chain',4)
    for i,(name,xyz,W,w,d,target,tint,group) in enumerate(api.AREAS):
        if group.startswith(io.IA) and name.startswith('Archaeology •'):
            api.AREAS[i]=(name,xyz,W*.76,w*.861,d*.953,target,tint,group)

def facade():
    layer('14 • Weathered masonry / sash furniture')
    f=Frame(64.345,0,0,pi/2)
    for h in LEVELS[1:]:
        for a,b,n,r in ((110.57,148.12,20,1.059),(148.12,164.365,4,3.152)):
            pitch=(b-a)/n
            for j in range(n):
                u=a+(j+.5)*pitch
                if n==4 and h==L5:
                    for v in (-1.,1.):
                        f.b(u+v,-.006,h+1.693,.172,.026,.194,'ioDark','Airbrick')
                        for k in range(4):f.b(u+v,-.024,h+1.609+k*.047,.154,.019,.018,'ioPanel','Brick slit')
                    continue
                for s in(-1,1):
                    f.b(u+s*(r*.5-.026),.091,h+1.698,.024,.043,1.842,'stIvory','Glazing bead')
                    f.b(u+s*(r*.5+.026),-.006,h+1.681,.022,.031,1.946,'ioFawn','Return joint')
                f.b(u,-.036,h+.715,r+.154,.142,.062,'stFlint','Water table')
                f.b(u,-.087,h+.687,r+.133,.034,.025,'stDark','Drip')
                f.b(u,.036,h+2.673,r+.021,.152,.093,'ioPipe','Lintel')
                f.b(u,.049,h+(1.324 if n==4 else 1.651),r-.097,.047,.018,'stFlint','Weather strip')
                if h<L5 and j%4==1:f.b(u,.206,h+2.124,r-.117,.038,.901,'ioCanvas','Blind')
    for h in (4.687,21.341,24.266):
        f.b(137,-.066,h,55.47,.159,.038,'ioPipe','Termination trim')
        for k in range(38):f.b(109.551+k*1.476,-.145,h,.013,.008,.043,'stSteel','Panel joint')
    for j in range(17):
        p=109.54+j*3.224
        f.b(p,-.037,22.739,.079,.088,2.628,'stSteel','Pier joint')
        for h in (21.654,23.965):f.b(p+1.585,.431,h,3.017,.094,.088,'stIvory','Sill')
    for p in(109.475,148.047,164.643):
        f.c(p,-.076,12.822,.049,16.224,'stFlint','Rainwater pipe',9)
        for k in range(6):f.c(p,-.076,4.892+k*3.166,.066,.043,'stSteel','Collar',9)
    for j in range(16):
        p=110.231+j*3.402
        f.b(p,.233,.429,3.352,.086,.059,'step','Plinth trim')
    for i in range(5):
        a=F.sub(56.771,113.416+7.272*i,24.559)
        a.b(0,0,.32,1.851,2.484,.632,'stTrim','Plant base')
        a.b(0,0,.644,1.89,2.553,.031,'stSteel','Cap')
        for j in range(7):a.b(.934,0,.111+j*.071,.041,2.204,.042,'stSteel','Louvres')
        for v in(-.567,.567):
            a.c(0,v,.688,.484,.087,'stDark','Fan',16)
            for k in range(11):
                u=(k-5)*.083;t=sqrt(.468**2-u*u)
                a.b(u,v,.74,.016,t*2,.024,'stPewter','Grille')


def cameras():
    for i,t,e,a,l in (
        (940,'Canopy and lettering',(69.896,123.889,1.782),(64.396,120.208,2.584),22),
        (941,'Gordon Square windows',(75.447,141.779,2.781),(64.221,126.217,9.482),21),
        (942,'Entrance hall',(61.103,118.389,2.118),(55.639,120.071,2.194),23),
        (943,'Leventis Gallery',(58.471,125.581,2.072),(57.955,132.366,2.028),20),
        (944,'Cypriot ceramics',(58.189,128.819,2.137),(56.733,129.031,2.187),29),
        (945,'A. G. Leventis • toward the entrance',(60.551,145.853,2.097),(57.878,136.081,1.917),22),
        (946,'G6 • tiered seating',(61.806,153.798,2.071),(58.578,162.134,1.178),20),
        (947,'G6 • from the rostrum',(57.651,162.261,.973),(59.227,154.582,1.282),19),
        (948,'G6 • front benches',(62.684,160.321,.895),(57.298,159.783,.393),23),
        (949,'Stair and timber rail',(60.189,114.763,5.977),(55.891,113.666,6.229),19),
        (950,'Teaching room 209',(59.354,128.641,9.674),(59.641,137.776,9.409),22),
        (951,'209 • window side',(63.481,136.735,9.584),(58.147,130.295,9.371),21),
        (952,'Library entrance',(58.552,117.281,19.551),(58.542,120.623,19.518),20),
        (953,'Periodicals and carrels',(59.404,127.992,19.529),(61.481,130.353,19.189),24),
        (954,'505 • quiet study',(56.705,130.591,19.524),(53.748,129.629,19.191),21),
        (955,'506 • toward the yard',(54.692,136.752,19.544),(52.142,136.242,19.243),21),
        (956,'Reading aisle',(58.415,144.701,19.428),(58.471,134.514,19.451),23),
        (957,'Kenyon Study Room',(57.721,153.202,19.438),(55.539,152.807,19.218),20),
        (958,'Quiet study • adjustable desks',(58.872,160.791,19.52),(58.532,163.238,19.194),19),
        (959,'Timber shelf end',(58.211,142.995,19.491),(57.099,142.326,19.558),31)):
        F.shot(i,'Archaeology | '+t,e,a,l)
    # Retain the historic street-to-library stair path. Branches start at the
    # same eye height as the parent. Points given in the campus frame.
    line=api.ROUTES['Gordon Square • street to archaeology library by stair']
    def join(title,path,continuation,z):
        api.route('Archaeology | '+title,[*path,*[(x,y,z+1.624)for x,y in continuation]])
    join('Gordon Square to Leventis and G6',line[:5],[(59.134,120.351),(58.503,121.082),(58.49,122.815),
        (58.49,125.214),(58.219,126.809),(58.221,131.441),(58.946,137.737),(58.773,142.804),
        (58.828,146.115),(60.692,147.784),(61.789,148.537),(61.829,151.149),(61.832,152.768),(61.847,153.564)],.5)
    F.walk('Archaeology | G6 rear landing to lectern',[(61.847,153.564,.5),(62.412,153.691,.5),(62.726,153.943,.5)]+
       [(62.716,154.063+.781*i,.487-.128*i)for i in range(11)]+[(62.568,162.242,-.74),(60.372,162.201,-.73),(57.882,162.16,-.73),(56.381,162.164,-.73)])
    k=next(i for i,p in enumerate(line)if p[2]>9.5 and p[0]>61 and p[1]>114.5)
    join('second-floor stair to 209',line[k-2:k+1],[(61.257,119.323),(60.926,124.151),(60.912,127.154),
        (60.928,128.275),(60.484,128.493),(59.721,128.579),(59.672,130.047),(59.684,135.677),(59.697,136.629)],8.024)
    path=[(x,y,L5+1.624)for x,y in ((58.504,117.821),(58.504,120.238),(58.614,123.701),(58.643,128.067))]
    join('library door to 505',path,[(58.547,130.111),(58.187,130.502),(57.008,130.578),(54.596,130.588),(53.387,130.594)],L5)
    for room,y,start,end in (('506',136.551,133.847,53.943),('Kenyon Study Room',153.234,150.612,56.526)):
        join('aisle to '+room,[],[(58.517,start),(58.543,y-.533),(58.23,y-.117),(57.918,y),(57.162,y),(end,y)],L5)
    join('collections to adjustable desks',[],[(58.5,154.62),(58.5,158.504),(58.504,160.519),(58.536,161.154),
        (59.327,161.643),(61.353,161.701),(62.091,161.701)],L5)

def build():
    study_details();facade();stair();gallery();lecture();carrels();library();cameras()
def apply_materials():
    import bpy,finishes
    for k,col in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.node_tree.nodes.get('IoA | coordinates'):continue
        nt=m.node_tree
        b=nt.nodes.get('Principled BSDF')
        if not b:continue
        wood=k in ('ioPanel','ioAsh','ioFawn')
        clay=k in ('ioClay','ioSlip','ioPaint','ioBurnish','ioStone','ioCream')
        carpet=k in ('ioFelt','ioMarl','ioSage','ioCanvas','ioBinder')
        def node(kind,title,x,y):
            q=nt.nodes.new('ShaderNode'+kind);q.label=q.name='IoA | '+title;q.location=(x,y)
            return q
        v=node('NewGeometry','coordinates',-1242,241)
        s=node('VectorMath','direction',-1026,241);s.operation='MULTIPLY'
        s.inputs[1].default_value=(23,26,.944)if wood else(1,1,1)
        nt.links.new(v.outputs['Position'],s.inputs[0])
        h=node('TexNoise','colour',-802,243);nt.links.new(s.outputs[0],h.inputs['Vector'])
        h.inputs['Scale'].default_value=2.912 if wood else 76 if clay else 117 if carpet else 5.5
        h.inputs['Detail'].default_value=4.84;h.inputs['Roughness'].default_value=.74
        r=node('ValToRGB','grain',-467,292)
        c=finishes.rgb(col)[:3];d=.278 if wood else .364 if clay else .208 if carpet else .157
        for a,p,scale in zip(r.color_ramp.elements,(.269,.729),(1-d,1+d)):
            a.position=p;a.color=tuple(min(1.,v*scale)for v in c)+(1.,)
        nt.links.new(h.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color'])
        a=node('Bump','minute wear',-319,-69)
        a.inputs['Strength'].default_value=.241;a.inputs['Distance'].default_value=.00071 if clay else .00047
        nt.links.new(h.outputs['Fac'],a.inputs['Height']);nt.links.new(a.outputs[0],b.inputs['Normal'])
        b.inputs['Roughness'].default_value=.39 if wood else .722 if clay else .892 if carpet else .321 if k=='ioQuarry' else .436
        if carpet:b.inputs['Sheen Weight'].default_value=.273
        if wood or k=='ioQuarry':b.inputs['Coat Weight'].default_value=.303

