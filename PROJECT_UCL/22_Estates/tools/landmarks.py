"""Individual street motifs keyed to site observations, in metre units."""
from fabric import *
from street import store,street

def monogram(f,u,z,h,out,k='chalk'):
    # Simple built-up letters as a location cue, not a copied institutional logo.
    for x,y,w,d in [(-1,0,.116,1),(-.426,0,.116,1),(-.714,0,.666,.121),(.33,0,.562,.117),(.33,.883,.562,.117),(.009,0,.118,1),(.934,0,.122,1),(1.149,0,.544,.114)]:
        f.block(k,u+(x-.21)*h,z+y*h,w*h,d*h,out,.061*h)

def broadcast(m,p,b,contact):
    """A continuous outer envelope at Here East. The large host is not UCL's GFA."""
    h=b['height'];fritWidth=1.454
    m.group('01 Broadcast shell')
    m.shell(p,h-.217,'carbon','zinc')
    m.group('02 Perimeter glazing')
    for f in edges(m,p,.235):
        if f.L<1.21:continue
        front=f.c>.918;back=f.c<-.92
        if f.L<15:
            for t in range(3):
                f.rect('pane1',f.L*.5,.67+t*h/3,f.L-.206,h/3-.928,.057)
            continue
        bays=round(f.L/fritWidth);pitch=f.L/bays;scale=h/3
        f.band('alum',.015,.281,.137)
        for j in range(bays):
            u=(j+.5)*pitch
            x,y,z=f.xyz(u,0,0)
            at=front and -53.6<x<-12.6
            for i in range(3):
                z=scale*i+.326
                k=pane(i,j+17,True)
                if i==0 and front:k='sea0' if j%4 else 'sea3'
                if back:k='pane1' if i==0 else ('lead' if j%5 else 'dusk')
                f.rect(k,u,z,pitch-.082,scale-.552,.05)
                f.rect('iron',u,z+scale*.47,pitch-.056,.089,.083)
                if not back and (i>0 or not front):
                    # Interrupted printed-glass field, oscillating at a scale larger than one unit.
                    y0=.5*(1+sin(j*.081-i*1.543+cos(j*.218)*.411))
                    for tile in range(5):
                        a=.5+.5*sin(117.6*j+tile*76.1-i*21.3)
                        if a>y0*.52+.214:continue
                        w=.276+.504*(cos(72.8*tile+73.8*j)**2)
                        f.rect('paper'if a<.21 else'ice',u+(.5-(j*13+tile*9)%17/16)*.46,z+.358+tile*(scale-.63)/5.,w,.25+.817*a,.079)
                if i==0 and front and j%15==6:
                    f.block('saffron',u,0,.302,scale,.431,.461)
            if j%3==0:f.block('iron',u-pitch/2,.24,.094,h-.34,.176,.183,False)
            if at and j%11==5:
                store(f,u,pitch*1.74,3.464,False,.106)
        for i in (1,2,3):
            f.band('carbon',i*scale-.4,.55,.217)
            f.band('steel',i*scale-.214,.093,.24)
        if front:
            # OSM w1489604487 spans -53.46 .. -12.72 in this front-aligned frame.
            u=(-33.13-f.x)/f.c
            if 17<u<f.L-17:
                f.block('iron',u,4.636,35.58,.443,2.239,2.37)
                f.block('saffron',u,4.694,35.58,.205,2.251,.039)
                for delta in (-16.31,-5.76,5.76,16.31):
                    f.block('saffron',u+delta,0,.221,4.709,2.02,.281)
                f.block('dark',u,5.111,5.665,1.734,.683,.765)
                monogram(f,u,5.359,1.15,.774)
        if abs(f.c)<.30:
            for j in range(0,bays,8):
                u=j*pitch+.206
                f.block('saffron',u,.061,.201,h-.253,.741,.831)
    m.group('03 Roof and rooflights')
    fascia(m,p,h-.285,'carbon',.301,.29,.51)
    for j in range(15):
        for i in range(5):
            x=(j-7)*16.63;y=(i-2)*19.05
            f=Face(m,(x,y),(x+1,y))
            f.block('lead',0,h-.23,12.684,.49,2.39,4.78)
            f.block('silver',0,h+.219,12.391,.101,2.29,4.58)
            for q in range(6):f.block('dusk',-5.02+q*2.01,h+.283,1.944,.109,1.865,3.73)

def tower(m,p,b,contact):
    h=b['height']
    st=h-30.47
    m.group('01 One Canada Square')
    # Short podium follows the entire footprint. The upper volume is squared at
    # the principal corner mullions, including the small setback on the east.
    m.shell(p,11.126,'steel','lead')
    g=box(-30.81,-28.01,26.82,28.01)
    m.shell(g,st,'mirror','steel',11.106)
    m.group('02 Reflective bands')
    for f in edges(m,p,.103):
        if f.L<1.65:continue
        n=max(1,round(f.L/3.44));d=f.L/n
        f.rect('dark',f.L*.5,.15,f.L-.086,10.86,.065)
        for j in range(n):
            u=d*(j+.5)
            f.rect('sea1',u,.236,d-.344,9.26,.126)
            f.block('silver',u-d*.451,.013,.341,10.94,.76,.83)
        f.band('alum',9.95,.833,.394)
    for f in edges(m,g):
        d=(st-11.126)/48
        for j in range(48):
            z=11.123+j*d
            f.rect('pane1' if j%7 else 'dusk',f.L*.5,z+.15,f.L-.152,d*.588,.09)
            f.rect('silver',f.L*.5,z+d*.631,f.L-.117,d*.256,.101)
            f.rect('lead',f.L*.5,z+d*.876,f.L-.117,.101,.112)
            if j in (0,19,30,45,46):f.band('lead',z+.18,d*.395,.171)
        for j in range(31):
            u=.36+(f.L-.72)*j/30
            f.block('steel',u,11.12,.348 if j%5 else .628,st-11.12,.223,.244,False)
        f.band('silver',st-.712,.691,.351)
    m.group('03 Metal pyramid')
    apex=(-1.995,0.,h)
    for f in edges(m,g):
        a=f.xyz(0,0,st);c=f.xyz(f.L,0,st)
        m.tri('silver',a,c,apex)
        for j in range(20):
            x=f.L*(j+.316)/20
            m.tri('zinc',f.xyz(x,-.06,st),f.xyz(x+.217,-.06,st),apex)
        for j in range(1,11):
            def Q(u,t):
                P=f.xyz(u,-.066,st)
                return tuple(k+(l-k)*t for k,l in zip(P,apex))
            t=j/12.
            m.quad('steel',Q(0,t),Q(f.L,t),Q(f.L,t+.006),Q(0,t+.006))

def pearl(m,p,b,contact):
    h=b['height']
    m.group('01 Folded hall')
    m.shell(p,h-.132,'dark','shale')
    m.group('02 Steel and glass')
    for f in edges(m,p,.075):
        if f.L<2:continue
        n=max(1,round(f.L/1.014));d=f.L/n
        for j in range(n+1):
            f.block('prussian',j*d,.237,.135,h-.422,.115,.132,False)
        f.band('lead',.015,.202,.14)
        if f.c>.9:
            f.rect('sea0',f.L/2,.029,f.L-.378,h-.29,.157)
            for j in range(24):
                u=f.L*(j+.5)/24
                for i in range(3):f.rect(pane(i,j,True),u,.242+i*(h-.24)/3,f.L/24-.112,(h-.24)/3-.195,.169)
            entry=.34*f.L
            store(f,entry,3.161,3.272,False,.273)
            f.block('dark',entry,3.115,9.499,1.342,.382,.354)
            monogram(f,entry,3.338,.902,.477)
            m.group('04 Weathered screen')
            # True open gaps between fins. Discontinuous plate strips leave
            # staggered apertures where the published photography shows a flock pattern.
            for j in range(28):
                u=f.L*(j+.5)/28
                a=f.xyz(u,-.49,0)[:2];c=f.xyz(u+.88,-1.882,0)[:2]
                g=Face(m,a,c);q=g.L
                base=4.84 if abs(u-entry)<4.97 else .14
                col=('oxide','rust','terra')[j%3]
                zmid=max(base+.59,6.266+2.386*sin(j*.387))
                g.block(col,q*.5,base,q,zmid-.46-base,.064,.119)
                g.block(col,q*.5,zmid+.681,q,h-.92-zmid,.064,.119)
                for i in range(6):
                    x=(i+.5)*q/6
                    g.block(col,x,zmid-.471,q*(.078+.044*sin(j+i)**2),1.178,.065,.116)
            m.group('02 Steel and glass')
    m.group('03 Solar roof')
    fascia(m,p,h-.213,'iron',.224,.159,.319)
    f=Face(m)
    for j in range(15):
        y=-48.94+j*6.901
        for i in range(4):
            x=-17.81+i*9.11;w=8.588
            f.block('zinc',x+w*.5,h-.165,w,.23,-y,4.052)
            for a in range(7):
                X=x+a*w/7.;Y=X+w/7.-.093
                m.quad('pcb',(X,y,h+.084),(Y,y,h+.084),(Y,y+4.01,h+.434),(X,y+4.01,h+.434))
def boatshed(m,p,b,contact):
    h=b['height'];e=h-1.46
    m.group('01 Timber shell')
    m.shell(p,e,'ebony','timber')
    m.group('02 Weatherboards')
    for f in edges(m,p):
        L=f.L
        f.band('rough',0,.235,.111)
        for j in range(17):
            z=.264+j*(e-.247)/17
            f.block('pitch' if j%4 else 'carbon',L/2,z,L,.174,.102,.121,False)
        for q in (.083,L-.083):f.block('ebony',q,.116,.124,e-.092,.185,.22)
        if abs(f.s)>.9:
            for i in range(3):
                u=L*(i+.53)/3.
                f.rect('wash',u,1.181,1.33,1.362,.145)
                f.rect('pane3',u,1.25,1.216,1.219,.164)
                f.rect('chalk',u,1.245,.063,1.245,.184)
                f.rect('chalk',u,1.857,1.233,.054,.185)
                f.block('cap',u,1.137,1.424,.087,.23,.21)
        else:
            f.m.tri('pitch',f.xyz(0,0,e),f.xyz(L,0,e),f.xyz(.5*L,0,h))
            w=2.932 if f.c>0 else 1.179
            f.block('timber',L*.5,.156,w,2.576,.174,.193)
            for i in range(16):f.rect('carbon',L*.5+w*((i+.5)/16-.5),.17,w/16-.019,2.53,.181)
            for z in (.257,1.291,2.596):f.block('iron',L*.5,z,w+.04,.08,.206,.072)
            f.block('iron',L*.5,.116,.082,2.618,.21,.078)
            f.rect('wash',L*.5,e+.124,.747,.588,.052)
            f.rect('pane2',L*.5,e+.179,.648,.479,.065)
    m.group('03 Pitched roof')
    # Extend bargeboards to mask the slight trapezoid recorded by OSM.
    for side in (-1,1):
        x=side*3.257
        a,b,c,d=(x,-6.554,e-.071),(x,6.553,e-.071),(0,6.553,h+.083),(0,-6.554,h+.083)
        if side<0:a,b,c,d=b,a,d,c
        m.quad('slate',a,b,c,d)
        for i in range(26):
            y=-6.547+i*.51
            m.quad('lead',(x,y,e-.054),(x,y+.034,e-.054),(0,y+.034,h+.103),(0,y,h+.103))
        for y in (-6.56,6.56):
            m.quad('ebony',(x,y,e-.167),(0,y,h-.038),(0,y,h+.117),(x,y,e-.022))
    Face(m).block('lead',0,h+.061,.161,.083,6.601,13.196)

def observatory(m,p,b,contact):
    street(m,p,b,contact)
    m.group('04 Dome')
    key=b['osm']
    if key==1189018568:params=[(-.872,-2.729,5.33,13.19)]
    elif key==1189018567:params=[(-.05,-2.378,2.989,8.659)]
    else:params=[(-5.39,-1.142,1.576,5.213),(.01,-1.142,1.662,5.721),(5.38,-1.142,1.576,5.102)]
    for j,(x,y,r,h) in enumerate(params):
        n=36 if r>2 else 24
        rise=r*.869
        base=h-rise
        z0=b['height']-.227
        m.cylinder(x,y,z0,r*.979,base-z0,'red' if key!=1189018569 else 'wash',n)
        m.cylinder(x,y,base-.317,r+.11,.322,'lead',n)
        m.cylinder(x,y,base-.066,r+.062,.187,'alum',n)
        dome(m,x,y,base,r,rise,'silver' if key!=1189018568 else 'paper',n,11)
        # Raised closed sliding-shutter strip curves over the roof.
        start=(j-1)*.616;ds=.16
        def T(a,sgn):
            xx=r*1.004*cos(a)*sqrt(1-ds*ds);yy=sgn*r*ds
            return x+xx*cos(start)-yy*sin(start),y+xx*sin(start)+yy*cos(start),base+.186+rise*sin(a)*sqrt(1-ds*ds)
        for i in range(20):
            a=pi*i/20;b1=pi*(i+1)/20
            m.quad('zinc',T(a,-1),T(a,1),T(b1,1),T(b1,-1))
            for s in (-1,1):
                A=T(a,s);B=T(b1,s)
                m.quad('lead',A,B,(*B[:2],B[2]-.213),(*A[:2],A[2]-.213))

