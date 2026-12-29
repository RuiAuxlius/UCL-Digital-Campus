"""Street return modules: bays, spandrels, piers, window surrounds, screen walls.
Rhythms are authored for this atlas, including unspecified back walls.
"""
from fabric import *
from housing import sash,door
# finish / trim / preferred horizontal pitch in metres / opening ratio / glass family
TYPES={
 'camley':('sand','rough',2.38,.6,0),'mansard':('pale','cream',2.95,.61,0),
 'portland':('brown','mortar',3.41,.62,0),
 'buff':('pale','cream',2.96,.53,0),'brick':('brown','mortar',2.74,.56,0),
 'tan':('tan','lime',3.47,.71,0),'bronze':('bronze','bronze',2.95,.82,1),
 'red':('red','cream',2.78,.52,0),'works':('ox','terra',3.45,.72,0),
 'moor':('red','cream',3.12,.60,0),'hospital':('rough','cap',4.27,.77,1),
 'piers':('ash','cap',3.5,.62,1),'zinc':('zinc','alum',3.68,.91,1),
 'limestone':('lime','cream',3.21,.64,0),'bma':('ox','lime',3.21,.57,0),
 'ifor':('brown','cream',2.66,.73,0),'max':('tan','cap',2.43,.67,0),
 'denys':('warm','mortar',2.22,.51,0),'newhall':('rough','steel',2.71,.64,0),
 'shop':('wash','cream',2.32,.61,0),'pavilion':('pale','chalk',2.76,.77,0),
 'royal':('ash','cap',4.41,.88,0),'tower':('mortar','cream',2.65,.83,0),
 'gardens':('pale','lime',2.88,.59,0),'infirmary':('red','cream',2.71,.53,0),
 'zayed':('bronze','ochre',3.27,.895,1),'warburg':('straw','lime',3.55,.69,0),
 'ri':('wash','lime',3.54,.57,0),'astro':('cream','cap',3.12,.61,0),
 'dome':('ox','cream',2.87,.44,0),'cave':('prussian','iron',3.59,.58,0)}
def store(f,u,w,h,shop=False,out=.03):
    xw=w-.16
    f.rect('iron',u,.055,xw,h-.14,out)
    for x in (-.25,.25):
        f.rect('sea1',u+x*xw,.138,xw*.417,h-.41,out+.012)
        f.rect('steel',u+x*xw*.26,1.024,.036,.38,out+.021)
    f.block('steel' if not shop else 'shop',u,h-.2,w+.211,.244,.882,.926)
    f.block('paper',u,h-.267,w,.083,.79,.034)

def archbay(f,u,w,h,base,trim):
    # Repurposed Victorian wharf frontage using roundheaded recesses.
    top=base+h-w*.5
    f.rect('dark',u,base,w,top-base+.004,.061)
    f.fan('dark',u,top,w*.5,.061)
    f.arch(trim,u,top,w*.5,.174,.112)
    f.rect('pane2',u,base+.11,w-.18,top-base-.11,.09)
    f.rect('iron',u,base+.11,.047,top-base-.11,.131)
    f.rect('iron',u,base+.52*(top-base),w,.045,.124)
    f.fan('pane0',u,top,w*.5-.086,.085)
    f.block(trim,u,base-.082,w+.213,.108,.18,.20)

def screen(f,s,h,n,bays,front,priority,offset):
    L=f.L;d=L/bays;dy=h/n
    main=s in ('zayed','bronze')
    f.rect('sea0',L/2,.04,L-.03,h-.17,.043)
    for j in range(bays):
        u=(j+.5)*d
        for i in range(n):
            y=i*dy
            k=pane(i,j+offset,True)
            if i==0 and j==bays//2 and priority:store(f,u,d-.126,min(dy*.787,3.31),out=.101)
            else:f.rect(k,u,y+.14,d-.09,dy-.283,.059)
        f.rect('silver',u+.485*d,.14,.041,h-.35,.088)
    for i in range(n):
        z=(i+.83)*dy
        f.band('bronze' if main else 'alum',z,.116 if main else .29,.172,.193)
    if main:
        count=bays*(4 if s=='zayed' else 2)
        for j in range(count+1):
            u=min(max(j*L/count,.05),L-.05)
            z=dy*.91 if front else .14
            proj=.66 if s=='zayed' else .39
            if s=='zayed':proj+=.093*cos(j*.67)
            f.block('ochre' if s=='zayed' else 'bronze',u,z,.107 if s=='zayed' else .169,h-z-.129,proj,proj+.014,False)
    else:
        for j in range(bays+1):
            u=max(.056,min(j*d,L-.056))
            f.block('zinc',u,.092,.105,h-.206,.162,.177,False)

def royal_institution(f,h):
    L=f.L;rhythm=L/13;dy=(h-1.684)/3
    f.band('mortar',.01,.55,.25,.26)
    for row in range(3):
        for j in range(13):
            u=(j+.5)*rhythm
            if not row and j in [2,6,10]:
                door(f,u,.326,1.48,3.74,j)
            else:
                sash(f,u,.95+row*dy,1.52,dy*(.64 if row!=2 else .533),pane(row,j))
    for j in range(14):
        u=.51+(L-1.02)*j/13
        x,y,z=f.xyz(u,-.179,0)
        m=f.m
        f.block('cream',u,.025,1.27,1.27,.879,1.07)
        m.cylinder(x,y,1.28,.695,.24,'cream',14)
        m.cylinder(x,y,1.517,.555,h-4.253,'wash',18,.489)
        # Shadows of flute grooves on the public-facing half of the shaft.
        for q in range(9):
            a=pi*(q+1)/10
            xx=u+.511*cos(a)
            f.rect('ivory',xx,1.573,.036,h-4.51,.181+.546*sin(a))
        m.cylinder(x,y,h-2.78,.552,.793,'cream',14,.744)
        for a in range(8):
            t=a*pi/8+pi/16
            x,y,z=f.xyz(u+.564*cos(t),-.205-.55*sin(t),h-2.709)
            m.cylinder(x,y,z,.077,.473,'wash',5,.152)
        f.block('wash',u,h-2.037,1.522,.26,.967,1.21)
    f.band('wash',h-1.786,1.684,.898,1.12)
    f.band('mortar',h-1.493,.205,.959,1.33)
    f.band('cream',h-.513,.241,1.13,1.396)
    for j in range(67):
        f.block('wash',L*(j+.5)/67,h-.78,.187,.255,1.09,.294,False)

def camley(f,h,n,bays,contact):
    # AHMM's brick and metal palette, articulated into independent roof steps.
    # Exposed ends get a metal recess instead of another row of brick piers.
    d=f.L/bays;dy=(h-.247)/n
    metal=abs(f.c)>.33 and abs(f.c)<.98
    f.band('tar',.031,.336,.185)
    f.band('stock',h-.3,.288,.219)
    if metal:f.rect('carbon',f.L*.5,.37,f.L-.066,h-.693,.058)
    for j in range(bays):
        if contact(f,(j+.5)/bays):continue
        x=(j+.5)*d
        storebase=(n>4 and f.L>11 and j not in (0,bays-1))
        if storebase:
            f.rect('dark',x,.06,d-.006,dy-.04,.085)
            f.rect('sea1',x,.148,d-.236,dy-.38,.096)
            f.rect('bronze',x,.145,.062,dy-.18,.141)
            f.block('stock',x+.43*d,.01,.272,dy+.17,.337,.367,False)
        for i in range(1 if storebase else 0,n):
            z=.021+i*dy
            w=d*(.793 if metal else .619)
            opening=dy*.664
            y=z+.205*dy
            if metal:
                f.rect('zinc'if(j+i)%4 else 'lead',x,z+.036,d-.14,dy-.078,.079)
                f.rect('silver',x+.444*d,z,.063,dy,.114)
            f.rect('dark',x,y-.071,w+.089,opening+.151,.13)
            f.rect(pane(i,j,metal),x,y,w,opening,.154)
            f.rect('iron',x-.18*w,y,.062,opening,.165)
            f.rect('steel',x,y+opening*.708,w,.051,.171)
            f.block('bronze'if metal else'ochre',x,y-.109,w+.134,.102,.221,.24,False)
            if not metal:
                f.block('rough',x+.51*w,y,.077,opening,.188,.21,False)

def mansard(m,p,h,extra,contact):
    # 169 Euston Road. The Survey of London confirms the occupied sixth
    # storey sits within a mansard. Keep dormer rhythm a design estimate.
    x,y=p.centroid.coords[0]
    def inset(k):
        return (x+(k[0]-x)*.824,y+(k[1]-y)*.783)
    rings=list(p.exterior.coords)
    top=Polygon([inset(t) for t in rings])
    m.cap(top,h+extra,'lead')
    for a,b in zip(rings,rings[1:]):
        c,d=inset(a),inset(b)
        m.quad('slate',(*a,h-.18),(*b,h-.18),(*d,h+extra),(*c,h+extra))
        f=Face(m,a,b)
        if f.L<6 or contact(f,.5):continue
        bays=max(1,round(f.L/3.36)-1)
        for j in range(bays):
            u=1.28+(j+.5)*(f.L-2.56)/bays
            f.block('lead',u,h+.33,1.764,1.93,-.202,1.29)
            f.block('zinc',u,h+2.14,1.94,.181,-.152,1.43)
            f.rect('dark',u,h+.411,1.578,1.626,-.168)
            f.rect(pane(j,3),u,h+.498,1.478,1.43,-.136)
            f.rect('iron',u,h+.474,.066,1.58,-.123)
            f.rect('steel',u,h+1.508,1.48,.046,-.111)
    fascia(m,top,h+extra-.079,'zinc',.211,.178,.32)

def facade(m,f,b,h,n,front,priority,idx,contact):
    s=b['style']
    wall,trim,pitch,r,blue=TYPES[s]
    L=f.L;dy=(h-.31)/n
    if L<1.44:return
    if s=='ri' and priority and L>38:
        royal_institution(f,h);return
    bays=max(1,round(L/pitch))
    if s=='camley':
        camley(f,h,n,bays,contact);return
    if s=='portland':
        f.band('mortar',.011,.619,.281,.33)
        f.band('lime',h-.566,.227,.411,.46)
        f.band('mortar',dy+.18,.246,.281,.31)
        for j in range(bays+1):
            f.block('stock',max(.152,min(L-.152,j*L/bays)),dy+.43,.312,h-dy-1.01,.224,.235,False)
    if s in ('bronze','zayed','zinc','cave'):
        screen(f,s,h,n,bays,front,priority,idx);return
    if s in ('gardens','ifor','max','tower','royal','pavilion','tan','hospital'):
        for i in range(n):
            f.band(trim,.22+i*dy,max(.105,min(.273,.072*dy)),.164 if s!='royal' else .368,None,0,False)
        if s=='royal':
            for i in range(n):f.rect('brown',L*.5,.624+i*dy,L-.07,.36,.08)
    if s in ('infirmary','moor','bma','limestone','shop','ri'):
        for i in set([0,n-1,1]):
            if i!=0:f.band(trim,i*dy+.15,.236,.197,None,0,False)
        f.band('cream',h-.87,.256,.23,None,0,False)
        if s in ('moor','limestone','bma','shop'):
            f.rect('mortar'if s!='shop'else 'lime',L*.5,.005,L,dy,.022)
            for i in range(9):
                f.rect('rough',L*.5,.07+dy*(i+1)/10,L,.019,.034)
    if s in ('piers','max','ifor','bma','works','gardens','tower','hospital'):
        for j in range(bays+1):
            d=L/bays
            if s in ('tower','hospital')and j%2 and j!=bays:continue
            x=max(.086,min(j*d,L-.086))
            dep=.31 if s in ('gardens','works','bma')else .152
            f.block(trim if s not in ('works','bma')else wall,x,.11,min(.25,d*.152),h-.25,dep,dep+.02,False)
    if s=='newhall' and priority and L>28:
        # Deliberate reveal between old street wall and the set-back contemporary address.
        f.block('stock',L*.50,.021,L-.18,11.18,1.21,.51)
        f.band('mortar',11.04,.222,1.33,.71)
        face=Face(m,f.xyz(0,-1.226,0)[:2],f.xyz(L,-1.226,0)[:2])
        units=max(5,round(L/3.332));w=L/units
        for i in range(3):
            for j in range(units):
                if i==0 and j in (0,units-2):store(face,w*(j+.5),w*.826,2.994)
                else:archbay(face,w*(j+.5),w*.57,2.632,.544+3.569*i,'warm')
    if s=='shop' and priority:
        f.band('shop',dy-.457,.664,.27)
        f.band('milk',dy+.171,.106,.288)
    d=L/bays;w=min(d*r,d-.23)
    if w<.65:return
    for j in range(bays):
        if contact(f,(j+.5)/bays):continue
        u=d*(j+.5)
        for i in range(n):
            z=.156+i*dy
            win=dy*(.58 if s not in ('pavilion','gardens','infirmary','ri')else .69)
            base=z+.23*dy
            rich=front and i>0
            if i==0 and priority and j==bays//2 and s not in ('pavilion','dome','astro'):
                store(f,u,w+.141,min(3.25,dy*.866),s=='shop',.11)
                continue
            if s in ('infirmary','moor','bma')and (i==n-1 or i==0):
                archbay(f,u,min(w,1.927),win,base,trim);continue
            if s=='ri' or (s=='shop'and i>0) or (s=='bma'and i>0):
                sash(f,u,base,w,win,pane(i,j),rich);continue
            if s=='newhall' and priority and L>28 and i<3:continue
            k=pane(i,j+idx,blue)
            f.rect('dark',u,base-.071,w+.113,win+.157,.054)
            f.rect(k,u,base,w,win,.078)
            if s in ('max','ifor','hospital','tower','pavilion','royal'):
                f.rect('steel',u+.21*w,base,.05,win,.095)
                if s=='royal':f.rect('steel',u-.21*w,base,.05,win,.095)
                f.rect('iron',u,base+.74*win,w,.05,.108)
                if s=='max' and i>0:
                    f.rect('larch',u,base-.343,w,.22,.094)
            elif s=='gardens':
                f.rect('bronze',u,base,.109,win,.11)
                # Two recessed window bays share a pale projected brick blade.
                f.block('cream',u+w*.53,base-.13,.224,win+.274,.478,.491,False)
                f.block('pale',u,base-.182,w+.239,.176,.42,.46,False)
            else:
                f.rect('chalk'if s in ('red','brick','denys','ifor','shop')else'iron',u,base,.062,win,.108)
                f.rect(trim,u,base+win*.681,w,.063,.103)
                if s=='works':f.rect('iron',u,base+win*.34,w,.056,.107)
                if s=='warburg' and i==n-1:
                    f.rect('cream',u,base-.148,w+.294,.166,.122)
                if rich:
                    f.block(trim,u,base-.123,w+.208,.103,.186,.215,False)
                else:f.rect(trim,u,base-.122,w+.194,.114,.078)
                if s in ('red','brick','works','denys','moor','infirmary'):
                    f.rect('terra' if s in ('red','works')else'mortar',u,base+win+.091,w+.193,.124,.073)
        if j%4==0 and s in ('denys','red','brick','works','moor','infirmary','bma','shop'):
            x,y,z=f.xyz(max(.13,u-.458*d),-.167,.06)
            m.cylinder(x,y,z,.071,h-.267,'iron',6)
def street(m,p,b,contact):
    s=b['style'];wall,trim,_,_,_=TYPES[s]
    h=b['height'];n=b['levels']
    if s=='mansard':h-=3.067;n-=1
    m.group('01 Shell')
    m.shell(p,h-.15,wall,'oldzinc' if s=='zinc' else 'felt')
    options=[f for f in edges(m,p,.092) if f.L>1.414 and not contact(f,.5)]
    primary=max(options,key=lambda f:f.L*(.35+max(f.c,0)**5),default=None)
    m.group('02 Window bays')
    for j,f in enumerate(options):
        facade(m,f,b,h,n,f.c>.62 or f is primary,f is primary,j+int(b['osm'])%51,contact)
    m.group('03 Roof')
    fascia(m,p,h-.211,'lead'if s in ('brick','works','red') else trim,.237,.137,.361)
    if s=='mansard':mansard(m,p,h,3.067,contact)
    if s=='portland':
        core=p.buffer(-3.04,join_style='mitre')
        m.shell(core,h+2.973,'lead','steel',h-.171)
        fascia(m,core,h+2.904,'zinc',.207,.088,.242)
        for f in edges(m,core):
            if f.L>4 and abs(f.c)>.72:
                f.rect('iron',f.L*.5,h+.611,f.L-.37,1.399,.026)
                N=max(1,round(f.L/1.323))
                for j in range(N):
                    f.rect('dusk',f.L*(j+.5)/N,h+.66,(f.L-.51)/N-.097,1.32,.063)
    if s=='shop':fascia(m,p,h-.54,'wash',.204,.119,.278)
    if s in ('hospital','bronze','piers','limestone','zinc','red','bma','moor','royal','zayed','buff','max','tower'):
        core=p.buffer(-min(3.454,max(1.882,p.area**.5*.105)),join_style='mitre',mitre_limit=1.8)
        # Low penthouse relief, never a claim about rooftop plant.
        for g in polygons(core):
            if g.area<21:continue
            c=g.representative_point()
            k=min(1.33,max(.34,(b['stats']['h95']-h)*.71))
            q=g.intersection(box(c.x-5.483,c.y-3.002,c.x+5.483,c.y+3.002))
            if q.area>12:m.shell(q,h+k,'zinc','slate',h-.165)
    if s in ('infirmary','warburg','works'):
        for g in polygons(p.buffer(-.988)):
            if g.area<15:continue
            x,y=g.representative_point().coords[0]
            L=min(9.4,g.boundary.distance(Point(x,y))*1.83)
            if L<2.5:continue
            f=Face(m,(x,y),(x+1,y))
            for q in [-.94,.94]:
                f.block('zinc',0,h-.165,L,.312,-q,.05)
            for j in range(5):
                x0=x+(-.5+j/5.)*L;x1=x0+.195*L
                m.quad('ice',(x0,y-.968,h+.09),(x1,y-.968,h+.09),(x1,y,h+.833),(x0,y,h+.833))
                m.quad('ice',(x0,y,h+.833),(x1,y,h+.833),(x1,y+.968,h+.09),(x0,y+.968,h+.09))

