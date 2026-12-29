"""Two rebuilt post-war terminal rooms. Central clerestories calibrated to
Environment Agency DSM, relative to the court. See Survey of London 19 pp.87–88.
"""
from gallery_common import *
from gallery_stacks import shelf,table,light
ZONE='62 Wilkins / 06 Junction libraries / '
SCAN=H
LOFT=3.158
SCAN_ROOM=Room(-54.178,14.885,T,SCAN)
TUCK=Room(60.483,7.191,0,H+.471)
def shell(f,dx,dy,spring,crest,offset=0):
    # Rebuild the tall masonry removed from the simple 008 junction block.
    # Each outer face includes punched metal cheeks and a row of circular windows.
    for j in range(4):
        axis=f.at(0,offset,j*T)
        w,d=(dx,dy)if j%2==0 else (dy,dx)
        q=axis.at(0,d)
        q.b('Masonry',0,.114,spring-1.555,w*2+.406,.312,3.265,'brick')
        for z,u,h,m in((spring-.086,.39,.329,'stone'),(spring+.112,.463,.131,'lead'),(spring-2.443,.413,.132,'trim')):
            q.b('Cornice',0,.178,z,w*2+.709,u,h,m)
        for i in range(-2,3):
            p=q.at(i*w*.379,.285,pi)
            p.rod('Porthole',(0,0,spring-1.136),(0,-.061,spring-1.136),.546,'trim',20)
            p.rod('Porthole',(0,-.061,spring-1.136),(0,-.096,spring-1.136),.448,'glass',20)
            for k in(-1,1):
                p.b('Mullion',k*.157,-.106,spring-1.136,.044,.047,.847,'lead')
            p.b('Meeting rail',0,-.109,spring-1.136,.887,.052,.041,'lead')
        for i in(-1,1):
            p=q.at(i*(w-.491),.309,pi)
            p.rod('Rainwater pipe',(0,0,spring-.414),(0,0,3.336),.064,'iron',9)
            p.b('Hopper',0,0,spring-.412,.352,.317,.291,'lead',.022)
    # Tapered cap under the true lantern. The intersection remains open inside.
    r=4.117
    for a,b in ((-dx,-r),(r,dx)):
        f.slab('Lead',a,b,offset-dy,offset+dy,spring-.111,spring+.054,'lead')
    for a,b in ((-dy,-r),(r,dy)):f.slab('Lead',-r,r,offset+a,offset+b,spring-.111,spring+.054,'lead')
    p=f.at(0,offset)
    def profile(j,u):
        a=j*tau/56
        if u==0:return 4.162*cos(a)/max(abs(cos(a)),abs(sin(a))),4.162*sin(a)/max(abs(cos(a)),abs(sin(a))),spring+.052
        r=.961+3.34*cos(T*u)
        z=spring+.113+(crest-spring-1.693)*sin(T*u)
        return r*cos(a),r*sin(a),z
    pts=[p.p(*profile(j,i/8))for i in range(9)for j in range(56)]
    faces=[(k*56+j,k*56+(j+1)%56,(k+1)*56+(j+1)%56,(k+1)*56+j)for k in range(8)for j in range(56)]
    g.mesh('Lead dome',pts,faces,'lead',True)
    for j in range(0,56,2):p.path('Raised seam',[profile(j,i/8)for i in range(9)],.024,'slate',5)
    for z,r,h,m in ((crest-1.511,1.224,.186,'lead'),(crest-.947,1.057,1.051,'glass'),(crest-.429,1.196,.145,'lead'),(crest-.233,1.112,.264,'slate')):
        p.col('Roof light',0,0,z,r,h,m,32)
    p.col('Cap',0,0,crest-.087,1.116,.217,'lead',32,.203)
    for j in range(16):
        a=tau*j/16
        p.col('Lantern',1.067*cos(a),1.067*sin(a),crest-.954,.045,1.066,'lead',7)
def soffit(q,r,z,depth,halo=False):
    def pt(a,t):
        edge=r/max(abs(cos(a)),abs(sin(a)))
        d=edge-(edge-1.039)*sin(t*.5*pi)
        return d*cos(a),d*sin(a),z+depth*sin(t*T)**.661
    n=72;k=11
    pts=[q.p(*pt(i*tau/n,j/k))for i in range(n)for j in range(k+1)]
    faces=[(i*(k+1)+j,i*(k+1)+j+1,((i+1)%n)*(k+1)+j+1,((i+1)%n)*(k+1)+j)for i in range(n)for j in range(k)]
    g.mesh('Pendentives',pts,faces,'glCove'if halo else 'glLatex',True)
    q.col('Disc',0,0,z+depth,1.077,.093,'glLit',48)
    ring(q,0,0,z+depth-.043,1.069,.082,'glBone',48)
    for k in range(12):
        a=k*tau/12
        q.rod('Glazing',(0,0,z+depth-.053),(1.083*cos(a),1.083*sin(a),z+depth-.053),.019,'glRelief',6)
    q.light('Junction | lantern',0,0,z+depth-.213,171.,2.283,2.268,c=(.787,.881,1.))
    q.light('Junction | lantern bounce',0,0,z-1.276,126.,4.13,4.087,(0,0,z+1.))
    for i in range(4):
        a=q.at(0,0,T*i);p=a.at(0,r)
        for j,m,h,d in ((.125,'glBone',.178,.237),(.232,'glRelief',.12,.396),(.298,'glStrip' if halo else 'glCove',.066,.349)):
            p.b('Cornice',0,0,z-j,2*r+.167,d,h,m)
        if halo:p.light('Theatre | indirect',0,-.256,z-.245,29.,3.865,.267,(0,-.466,z+1.102),(1.,.745,.451))
def stairs(f):
    # Narrow winding timber stairs bookend the north gallery. The left
    # return is walkable, with two edge posts and a full timber partition.
    n=19;d=.279;r=LOFT/n
    for j in range(n):
        z=(j+1)*r;y=(j+.5)*d
        f.b('Stair',0,y,z-.108,1.313,d+.004,.216,'glWax')
        f.b('Nosing',0,j*d,z-.022,1.328,.061,.051,'glGilt')
        for s in(-1,1):
            x=s*.611
            f.col('Baluster',x,y,z+.466,.018,.949,'glWalnut',8)
            f.rod('Rail',(x,y-d*.5,z+.938-r*.5),(x,y+d*.5,z+.938+r*.5),.043,'glWax',8)
        if j>1:
            f.b('Panelling',0,y,.5*(z-.117),1.182,d,z-.117,'glReaders')
    for s in(-1,1):
        f.b('Newel post',s*.611,.147,.671,.120,.134,1.215,'glWax')
        f.rod('Return handrail',(s*.613,n*d,LOFT+.91),(s*.613,n*d+.249,LOFT+.91),.048,'glWax',8)
def balcony(f,x,X,y,Y):
    f.slab('Gallery beam',x,X,y,Y,LOFT-.236,LOFT-.021,'glLatex')
    f.slab('Lino',x,X,y,Y,LOFT-.023,LOFT,'glStacks')
def balustrade(q,l):
    q.b('Apron',0,0,-.025,l,.143,.214,'glWax')
    q.b('Gallery guard',0,0,.283,l,.144,.451,'glMaple')
    q.b('Rail',0,0,.978,l+.026,.153,.143,'glWax',.014)
    n=round(l/.853)
    for i in range(n+1):
        q.b('Baluster',l*(i/n-.5),0,.627,.083,.103,.886,'glWax',.004)
    q.b('Cap bead',0,-.093,.487,l,.052,.069,'glAsh',.008)
def room():
    g.group(ZONE+'Scandinavian Library')
    f=SCAN_ROOM
    shell(f,7.643,6.303,6.897,10.611,6.229)
    # The central well is framed on four sides by the German book gallery.
    f.b('Floor',0,6.272,-.088,15.457,12.642,.177,'glStacks')
    f.wall(-7.732,7.712,0,0,6.654,'glCove',[(.615,2.183,2.535)])
    entry=f.at(.615)
    frame(entry,0,-.061,1.275,2.31,.206,2.594,.091,'glWax',.008,bottom=False)
    board(entry,0,-.143,2.741,3.318,.224,'Scandinavian Reading Room',.146)
    f.b('Back',0,12.471,3.361,15.452,.139,6.714,'glCove')
    c=6.229;r=3.761;z=6.397
    for s in(-1,1):
        f.b('Side',s*7.649,c,3.319,.196,12.551,6.694,'glLatex')
        x,X=sorted((s*r,s*7.722))
        f.slab('Soffit',x,X,0.,12.501,z,z+.18,'glLatex')
        x1,x2=sorted((s*r,s*5.581))
        balcony(f,x1,x2,.0,12.454)
        x1,x2=sorted((s*5.579,s*7.637))
        balcony(f,x1,x2,.0,4.819)
        balcony(f,x1,x2,10.123,12.551)
        stairs(f.at(s*6.421,4.823))
        q=f.at(s*r,c,-s*T,LOFT)
        balustrade(q,2*r)
        for j in range(3):light(q,3.98*(j-1),1.952,z-LOFT,48.,1.409)
        for j in range(3):
            f.ins('Library • inset leather desk',s*1.811,c+3.354*(j-1))
            for k in(-1,0,1):
                f.ins('W · chair '+str((j+1)%3),s*2.887,c+3.354*(j-1)+k*1.051,0,s*T+.06*sin(k+j))
            f.ins('Library • quiet lamp',s*1.856,c+3.354*(j-1),.796)
            if j!=1:f.ins('Library • periodical',s*2.034,c+3.354*(j-1)-.941,.801,s*T)
        for y in (c-r,c+r):
            x=s*r
            f.b('Pier',x,y,z*.5,.532,.541,z,'glCove')
            f.b('Skirting',x,y,.131,.591,.599,.263,'glWax',.008)
            f.b('Abacus',x,y,z-.269,.729,.709,.275,'glRelief')
        for j in range(6):
            a=(j+.5)*1.943+.394
            if j<2 or j==5:
                shelf(f,s*7.306,a,j,-s*T,h=.943)
            shelf(f.at(z=LOFT),s*7.308,a,j+1,-s*T)
        for j in range(2):light(f,s*4.616,3.198+j*6.431,LOFT-.249,48.,2.398)
        f.light('Scandinavian | gallery',s*2.239,c,5.892,133.,2.57,6.527)
        f.light('Scandinavian | tables',s*1.921,c,3.731,61.,2.182,5.031,c=(.911,.938,1.))
    for a,b in ((.0,c-r),(c+r,12.479)):
        balcony(f,-r,r,a,b)
        f.slab('Soffit',-r,r,a,b,z,z+.169,'glLatex')
        q=f.at(0,a if a>c else b,0 if a>c else pi,LOFT)
        balustrade(q,2*r)
        for i in(-1,0,1):
            q.col('Porthole',i*1.849,.263,2.967,.331,.118,'glStrip',20)
        q.light('Scandinavian | gallery cases',0,1.106,2.888,83.,6.351,1.612)
        q.light('Scandinavian | folios',0,1.106,-.434,58.,6.274,1.458)
    for i in range(-3,4):
        x=i*1.955
        for d in(0,LOFT):
            p=f.at(z=d)
            shelf(p,x,12.054,i,s=1.037,h=.954 if d==0 else 1.)
            if d or i:shelf(p,x,.366,i+2,pi,1.016,.964 if not d else 1.)
        if abs(i)<3:
            f.b('Flat chest',x*.82,11.18,.497,1.511,.961,.986,'glMaple')
            for j in range(7):
                f.b('Folio drawer',x*.82,10.668,.162+.118*j,1.482,.071,.108,'glReaders')
                for s in(-1,1):f.b('Pull',x*.82+s*.496,10.619,.161+.118*j,.146,.069,.023,'glGilt')
    soffit(f.at(0,c),r,z,1.629)
    for s in(-1,1):
        q=f.at(0,c+s*(r-.363),0 if s>0 else pi)
        pts=[(-r+.448,5.609),(r-.448,5.609)]+[((r-.448)*cos(i*pi/26),5.619+.864*sin(i*pi/26))for i in range(27)]
        q.shape('Lunette',pts,.0,.041,'glLit')
        q.b('Lunette sill',0,-.041,5.612,r*1.82,.121,.087,'glBone')
        for k in range(-7,8):
            h=.872*sqrt(1-(.127*k)**2)
            q.b('Radial mullion',(r-.449)*k*.127,-.033,5.612+h*.5,.047,.049,h,'glCove')
def views():
    f=SCAN_ROOM
    f.cam(724,'Main Library · Scandinavian Reading Room',(.004,2.171,1.984),(.032,11.817,2.272),17.248)
    cap.CAMERAS[724].update(shift=.041,ratio=1.523)
    f.walk('Main Library • the Scandinavian Reading Room',[(.615,-1.211,0),(.615,.217,0),(.137,1.621,0),(.01,3.457,0),(.01,6.227,0),(.01,9.853,0)])
    f.walk('Main Library • the German book gallery',[(.603,-.603,0),(.603,.681,0),(.213,.979,0),(-2.337,.967,0),(-5.614,.966,0),(-6.121,1.328,0),(-6.413,2.391,0),(-6.413,4.748,0),(-6.413,10.12,LOFT),(-6.413,10.684,LOFT),(-6.171,11.173,LOFT),(-5.583,11.241,LOFT),(-4.793,11.241,LOFT),(-4.126,11.121,LOFT),(-2.684,11.041,LOFT),(.071,11.041,LOFT)])
    f.cam(808,'Main Library · the Scandinavian gallery',(.213,10.928,LOFT+1.684),(-.372,4.387,.873),18.269)
    f.cam(809,'Main Library · German books',(-6.467,11.089,LOFT+1.648),(-.467,9.953,LOFT+1.211),22.671)
    f.cam(810,'Main Library · the oak stair',(-6.339,1.613,1.591),(-5.774,7.618,2.118),21.429)
    from gallery_tuck import views as tuckviews
    tuckviews()
