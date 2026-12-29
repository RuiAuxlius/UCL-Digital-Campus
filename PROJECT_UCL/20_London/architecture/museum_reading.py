"""Reading Room. The visitor bay is open. The rest is a period-derived interior
study, best seen in the section cameras. All shelves and desks are real meshes.
"""
from museum_parts import *
import numpy as np
from museum_court import polar,F
from shapely.geometry import box as rect
from math import tan
from museum_roof import R,CROWN
U=21.337; H=32.296; SPRING=18.565
def shell():
    g.group(Q+'01 / Limestone drum and paired arched lights')
    r=Random(1857)
    y=R*cos(pi/20);w=2*R*sin(pi/20)
    for i in range(20):
        t=tau*i/20;q=F.sub(*polar(y,t,0),t)
        p=rect(-w*.5,-.163,w*.5,18.946)
        if i==0:
            p=p.difference(rect(-1.537,-.199,1.537,3.427))
        for v in (-1,1):
            x=v*.888
            pts=[(x-.827,10.058),(x+.827,10.058)]+[(x+.827*cos(j*pi/16),15.824+.827*sin(j*pi/16)) for j in range(17)]
            p=p.difference(Polygon(pts))
        extrude(q,'Drum',p,0,.803,'bmCourt',True)
        for j in range(17):
            z=(j+.5)*.538
            # Clad the lower part with sectors of a circle. Keep the access opening clear.
            width=tau/80
            for l in range(4):
                if i==0 and z<3.63 and l in (1,2):continue
                a=t+(l-2)*width+.00013;b=a+width-.00026
                block=[polar(rad,ang,0)[:2] for rad,ang in ((R-.346,a),(R+.027,a),(R+.027,b),(R-.346,b))]
                F.slab(block,z-.267,z+.267,r.choices(('bmCourt','bmSalt','bmCream'),(79,17,4))[0],'Stone drum')
        q.b(0,-.001,9.225,w+.018,.022,.149,'bmSalt','Drip edge')
        for v in(-1,1):
            x=v*.888
            arch(q,x,.301,1.626,10.066,15.824,.818,'bmMirror',.037)
            stone_arch(q,x,.163,1.65,10.052,15.819,.827,.068,'bmBronze')
            for j in range(4):q.b(x,.235,10.221+1.674*j,1.728,.219,.068,'bmZinc','Window rail')
            q.b(v*2.044,-.076,13.357,.258,.19,7.606,'bmCream','Architrave')
            q.b(0,-.078,13.357+3.688*v,4.288,.189,.249,'bmCream','Sill and lintel')
            q.b(v*2.081,.923,13.41,.215,.295,7.728,'bmPlaster','Internal moulding')
            q.b(v*2.081,.978,13.49,.069,.246,7.674,'bmGilt','Gilding')
        q.b(0,-.027,12.93,.116,.345,5.871,'bmCream','Mullion')
        q.b(0,-.027,15.883,.309,.319,.293,'bmGilt','Central capital')
        # The inner appearance is lit as daylight in the original library windows.
        for v in (-1,1):
            x=.888*v
            arch(q,x,.62,1.609,10.067,15.824,.811,'bmSkylight',.017)
            for j in range(7):q.b(x,.659,10.221+.887*j,1.662,.056,.036,'bmTarnish','Glazing bar')
            for j in (-1,0,1):q.b(x+j*.402,.665,12.934,.026,.066,5.699,'bmTarnish','Glazing bar')
        if i==0:
            for v in (-1,1):
                q.b(v*1.612,-.087,1.736,.162,.561,3.478,'bmSalt','Door jamb')
                q.b(v*1.472,.319,1.604,.127,.912,3.231,'bmSeal','Frame')
            q.b(0,-.226,3.562,3.824,.581,.235,'bmCream','Lintel')
            q.b(0,.029,.013,3.561,2.793,.026,'bmSeal','Stone threshold')
            q.b(0,-1.682,.013,3.014,.941,.026,'bmBronze','Entrance mat')
            for j in range(19):q.b(0,-1.272-j*.046,.027,2.994,.014,.004,'bmZinc','Mat rail')
            for v in (-1,1):
                q.b(v*1.612,-.313,1.736,.291,.25,3.473,'bmCream','Flush jamb')
                q.b(v*1.481,-.355,1.546,.098,.135,3.095,'bmBronze','Metal edging')
            q.b(0,-.001,3.245,2.991,.941,.334,'bmBlack','Entrance fascia')
            q.text('Reading Room',0,-.479,3.245,.139,'bmIvory')
        if i in (0,19):
            # Vertical graphics, composed afresh for this interpretation.
            q.b(3.027,-.248,10.014,1.471,.07,15.847,'bmInk' if not i else 'bmOxford','Hanging banner')
            q.b(3.028,-.291,6.924,1.398,.027,.038,'bmGilt','Banner band')
            q.text('1 8 5 7',3.027,-.292,6.454,.291,'bmIvory')
            q.text('The British',3.027,-.293,3.353,.237,'bmCream')
            q.text('Museum',3.027,-.293,3.104,.278,'bmCream')
            # Lettering is editable, rotated within the banner plane.
            g.label('The Reading Room','Reading Room' if i else 'The British Museum',q.p(2.847,-.291,11.967),.837,'bmIvory',(pi/2,-pi/2,q.a),extrude=.002)
            g.label('Archive','A history of reading' if i else 'Queen Elizabeth II Great Court',q.p(3.421,-.292,11.973),.348,'bmGilt',(pi/2,-pi/2,q.a),extrude=.002)
            for u in range(8):
                q.rod((2.487,-.302,4.481+u*.135),(3.593,-.302,5.634-u*.135),.011,'bmGilt','Graphic',5)
        # Topmost ring carries a fine stone bead separating the glazing from the fascia.
        for h in (17.353,18.739):
            q.b(0,-.036,h,w+.046,.109,.128,'bmCream','Bead')
    for h,r,m in ((18.221,22.286,'bmCream'),(18.761,22.304,'bmShell'),(18.91,22.369,'bmSeal')):
        g.torus('Ring beam',F.p(0,0,h),r,.101,m,120,6)
    # Fill the chord-to-circle gap level with the glass support ring.
    lathe(F,'Curb',[(18.774,21.207),(18.815,22.28),(19.091,22.298),(19.301,21.31)],'bmZinc',120)
    # Curved inscription broken into characters.
    letters='THE QUEEN ELIZABETH II GREAT COURT   •   2000   •   THE BRITISH MUSEUM'
    for j,c in enumerate(letters):
        if c==' ':continue
        t=(j-(len(letters)-1)/2)*.01656
        F.sub(*polar(22.269,t,18.084),t).text(c,0,0,0,.528,'bmBone')
def dome():
    g.group(Q+'02 / Iron ribs, coffered dome and lantern')
    # Span and crown follow the historical dimensions. The cap is a spherical approximation.
    span=21.354;rise=H-SPRING;radius=(span*span+rise*rise)/(2.*rise);centre=H-radius
    amax=asin(span/radius);amin=asin(5.147/radius)
    def z(a,u=0.):return centre+(radius-u)*cos(a)
    def point(a,t,u=.0):
        return F.p(*polar((radius-u)*sin(a),t,z(a,u)))
    def section(name,a,b,s,t,u,mat,reverse=False):
        nx=max(2,round((t-s)/.073));ny=max(1,round((b-a)/.115))
        p=[point(a+(b-a)*j/ny,s+(t-s)*i/nx,u)for j in range(ny+1)for i in range(nx+1)]
        faces=[]
        for j in range(ny):
            for i in range(nx):
                k=j*(nx+1)+i;indices=(k,k+nx+1,k+nx+2,k+1)
                faces.append(indices[::-1] if reverse else indices)
        g.mesh(name,p,faces,mat,True)
    section('Copper skin',amin,amax,0,tau,-.169,'bmCopper')
    section('Library ceiling',amin,amax,0,tau,0,'bmPlaster',True)
    lathe(F,'Library cornice',[(17.475,21.413),(17.599,20.903),(17.68,20.754),(17.862,20.914),(18.244,20.849),(18.338,20.571),(18.507,20.631),(18.604,21.406)],'bmCream',100)
    for h,r in ((10.018,20.839),(17.534,20.812),(17.866,20.853),(18.306,20.623),(18.591,20.708)):
        g.torus('Gold band',F.p(0,0,h),r,.061,'bmGilt',120,6)
    for i in range(20):
        t=tau*i/20
        for j,(a,b) in enumerate(((amin+.019,.553),(.568,.907),(.924,amax-.027))):
            section('Gilt panel frame',a,b,t-.127,t+.127,.067,'bmGilt',True)
            section('Painted field',a+.014,b-.014,t-.117,t+.117,.117,'bmLapis',True)
        for k in range(14):
            a=amin+(amax-amin)*k/14;b=amin+(amax-amin)*(k+1)/14
            for d,u,m,w in ((pi/20,.124,'bmIvory',.267),(pi/20-.013,.112,'bmGilt',.043),(pi/20+.013,.112,'bmGilt',.043),(pi/20,-.222,'bmZinc',.061)):
                g.beam('Rib',point(a,t+d,u),point(b,t+d,u),w,m,7)
        # Circular medallion set directly into the dome in a tangent plane.
        for a,rad in ((.799,.744),(1.112,1.116)):
            o=np.array(point(a,t,.157));d=np.array(point(a,t,.157+1.))-o
            X=np.array(point(a,t+.001,.157))-o;X/=np.linalg.norm(X);Y=np.cross(d,X)
            ring=[o+rad*(X*cos(j*tau/28)+Y*sin(j*tau/28)) for j in range(28)]
            g.mesh('Roundel',ring,[tuple(range(28))],'bmTeal',False)
            for j in range(28):g.beam('Roundel border',ring[j-1],ring[j],.066,'bmOchre',5)
    h=z(amin)
    lathe(F,'Oculus curb',[(h-.332,5.467),(h-.221,5.036),(h-.062,4.963),(h+.308,5.243),(h+.821,5.301)],'bmGilt',80)
    F.c(0,0,h+.252,5.209,.063,'bmSkylight','Lantern',80)
    for i in range(40):
        t=i*tau/40
        F.rod((0,0,h-.021),polar(5.196,t,h-.021),.029,'bmZinc','Lantern rib',6)
    for i in range(1,5):g.torus('Lantern hoop',F.p(0,0,h-.061),i*1.036,.027,'bmBlack',80,5)
    F.c(0,0,h-.158,.497,.291,'bmGilt','Hub',28)
    F.c(0,0,h+.853,7.211,.319,'bmCopper','External lantern',36)
    F.c(0,0,h+1.798,6.72,1.729,'bmHaze','Clerestory',36)
    for i in range(36):
        t=tau*i/36;F.c(*polar(6.739,t,h+1.741),.066,1.691,'bmZinc','Upright',8)
    F.c(0,0,h+3.089,7.139,1.293,'bmCopper','Lantern cap',36,.849)
    F.c(0,0,h+3.828,.86,.262,'bmZinc','Vent',16)
    F.light('Museum | oculus',(0,0,h-.778),1420,7.349,7.349,colour=(.81,.9,1.))
    for i in range(8):
        t=i*tau/8
        F.light('Museum | borrowed light',polar(19.897,t,14.824),944,3.513,6.262,(4.255*cos(t),4.255*sin(t),2.),(.862,.93,1.))
        F.light('Museum | dome uplight',polar(18.127,t,16.313),1194,4.62,3.802,polar(12.009,t,27.),(1,.886,.746))
def stacks():
    g.group(Q+'03 / Library galleries, catalogue and radial desks')
    q=Frame();rng=Random(1857)
    with g.prototype('BM • library bay'):
        q.b(0,.308,1.492,2.103,.144,2.98,'bmUmber','Bookcase')
        for x in (-1.027,0,1.027):q.b(x,-.002,1.494,.057,.53,2.989,'bmSeat','Upright')
        for k in range(7):
            z=.091+k*.39
            q.b(0,.017,z,2.106,.506,.042,'bmOak','Shelf')
            x=-.998
            while x<.969:
                w=rng.uniform(.078,.158);h=rng.uniform(.276,.362)
                q.b(x+w*.5,rng.uniform(-.041,.034),z+h*.5+.027,w-.006,.278,h,rng.choice(('bmVelvet','bmInk','bmBlue','bmChestnut','bmUmber','bmCopper')),'Binding')
                if rng.random()<.26:q.b(x+w*.5,-.172,z+.247,w-.014,.018,.029,'bmOchre','Foil')
                x+=w
    with g.prototype('BM • readers'):
        q.b(0,0,.759,1.323,1.488,.077,'bmOak','Desk')
        q.b(0,0,.885,1.349,.124,.411,'bmSeat','Book rack')
        for v in(-1,1):
            q.b(0,.429*v,.802,1.147,.57,.015,'bmNight','Leather')
            q.b(.572*v,0,.37,.091,1.303,.737,'bmChestnut','Support')
            q.b(0,.142*v,.929,1.167,.123,.039,'bmOak','Lip')
            q.b(0,1.021*v,.443,.468,.464,.101,'bmChestnut','Chair')
            q.b(0,1.213*v,.729,.453,.073,.442,'bmSeat','Bentwood')
            for x in(-.172,.172):
                for y in(-.174,.174):q.c(x,1.021*v+y,.212,.022,.421,'bmSeat','Spindle',6)
        q.c(-.617,0,1.283,.016,.476,'bmGilt','Light standard',7)
        q.b(0,0,1.505,1.313,.183,.104,'bmTeal','Library shade')
        q.b(0,0,1.446,1.231,.145,.036,'opalWarm','Tube')
    F.c(0,0,-.111,22.032,.221,'bmUmber','Library floor',120)
    for i in range(60):
        t=tau*i/60
        if i!=0:
            for j in range(3):F.place('BM • library bay',*polar(20.948,t,j*3.121),t+pi)
        if i%3==1:
            F.c(*polar(20.372,t,4.647),.088,9.295,'bmBlack','Gallery post',9)
        if i!=0:
            for j in range(2):
                h=3.071+3.149*j;D=pi/60
                F.slab([polar(r,t+b,0)[:2] for r,b in ((19.374,-D),(21.53,-D),(21.53,D),(19.374,D))],h-.133,h,'bmSeat','Gallery')
                for k in range(2):
                    z=h+.126+.841*k
                    F.rod(polar(19.402,t-D,z),polar(19.402,t+D,z),.029,'bmBlack','Gallery rail',6)
                F.c(*polar(19.402,t,h+.489),.024,.981,'bmGilt','Baluster',7)
    for i in range(20):
        t=tau*i/20
        if i in(0,1,19):continue
        for j in range(7):F.place('BM • readers',*polar(9.622+j*1.349,t,0),t-pi/2)
    for r in (3.384,6.394):
        for i in range(36):
            if i==18:continue
            t=tau*i/36;w=2*r*tan(pi/36)
            k=F.sub(*polar(r,t,0),t)
            k.b(0,0,.552,w+.046,1.179,1.109,'bmChestnut','Circular desk')
            k.b(0,0,1.141,w+.118,1.239,.084,'bmOak','Desktop')
            k.b(0,-.651,.554,w*.81,.049,.736,'bmUmber','Field')
            if i%3==0:
                k.c(0,0,1.481,.027,.633,'bmGilt','Lamp post')
                k.b(0,0,1.837,.393,.229,.114,'opalWarm','Shade')
    # Visitor area: a short open walk with a stop before the radial study desks.
    for i in range(12):
        a=(i-6)*.071;b=a+.071
        F.rod(polar(10.111,a,1.056),polar(10.111,b,1.056),.028,'bmGilt','Barrier rail',8)
        F.c(*polar(10.111,a,.528),.021,1.056,'bmBronze','Barrier',8)
    for v in(-1,1):
        F.balustrade(v*4.182,-9.172,v*5.453,-18.49,0,0,'bmBronze',False)
    for i in range(10):
        t=i*tau/10
        F.light('Museum | reading lights',polar(13.37,t,7.449),336,5.1,4.53)
    F.light('Museum | catalogue',(0,0,6.233),417,5.64,5.64)
def build():shell();dome();stacks()

