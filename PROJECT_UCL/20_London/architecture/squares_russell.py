"""Russell Square · centre jets, small public buildings, the statue and the terrace."""
from squares_core import *
from squares_gardens import layout,RUSSELL
K='65 London squares / Russell Square / '
EXCLUDE={75302749,458258126,75302755}
def jets():
    g.group(K+'01 · jumping jets')
    t=Frame(575.054,252.821,.115)
    # Radial stone paving and narrow drain slots beneath the shallow water.
    for j in range(36):
        a=j*tau/36
        for k in range(4):
            r=3.494+1.446*k;s=r+1.436
            t.slab([(u*cos(v),u*sin(v)) for u,v in [(r,a+.0008),(s,a+.0008),(s,a+tau/36),(r,a+tau/36)]],-.023,.013,
                    ('qsSoft','qsSand','qsStucco','qsWarm')[(j//4+k*7)%4],'Granite fan')
    t.c(0,0,.011,3.566,.017,'qsSilver','Drain',64)
    t.c(0,0,.021,3.489,.018,'qsSoft','Pad',64)
    t.c(0,0,.034,3.429,.011,'sqWater','Skim',72)
    rand=Random(55101)
    with g.prototype('SQ | mist'):
        q=Frame()
        for i in range(39):
            r=rand.uniform(.069,.356);a=rand.random()*tau
            q.bulb(r*cos(a),r*sin(a),rand.uniform(.02,.101),rand.uniform(.018,.039),'qsLight'if i%2 else'sqWater','Spray',5)
    for j in range(9):
        q=t.sub(2.368*cos(j*pi/4)if j else 0,2.368*sin(j*pi/4)if j else 0)
        h=rand.uniform(.443,.803)if j else 2.128;r=.08 if j else .216
        q.c(0,0,.041,.326,.021,'qsSteel','Drain grille',20)
        q.c(0,0,.052,.109,.023,'sqChrome','Outlet',14)
        q.place('SQ | mist',0,0,.04,j)
        # Water column with an aerated core, falling threads and broken droplets.
        for k in range(5):
            q.c(0,0,h*(k+.5)/5+.043,r*(1.25-.124*k),h/5+.023,'qsGlow'if k%3 else'sqWater','Water jet',10,r*(1.103-.12*k))
        for i in range(11):
            a=i*2.4;dh=rand.uniform(.73,1.032)*h;R=r*rand.uniform(1.,2.08)
            def point(u):return (cos(a)*R*(u+.34),sin(a)*R*(u+.34),.081+dh*(1.-u*u))
            for k in range(4):
                q.rod(point(k/7),point((k+1)/7),.388*r if k<2 else .194*r,'qsLight'if i%2 else'sqChrome','Fall',5)
            for k in range(2):q.bulb(*point(rand.uniform(.61,.975)),rand.uniform(.009,.023),'sqChrome','Droplet',5)
        for k in (.391,.483,.59):
            pts=[(k*cos(a*tau/24),k*sin(a*tau/24),.041)for a in range(25)]
            for a,b in zip(pts,pts[1:]):q.rod(a,b,.007,'sqChrome','Ripple',4)
    for i in range(36):
        a=i*tau/36+pi/4
        if abs(cos(2*a))<.46:continue
        q=t.sub(10.693*cos(a),10.693*sin(a),0,a+pi/2)
        q.place('QS | bench',0,0,0,pi)
    for x,y in ((566.822,253.042),(575.87,244.189),(575.141,261.252),(583.711,252.667)):
        F.place('QS | lantern',x,y,.129)
def beds():
    g.group(K+'02 · shrub beds')
    rand=Random(64613)
    for a in W.values():
        if a.get('natural')!='scrub'or not a.get('closed'):continue
        s=shape(a['id'])
        if s.area<.23 or s.area>276 or not s.intersects(shape(RUSSELL)):continue
        surface(s,.062,.105,'sqPeat','Bed')
        x,y,X,Y=s.bounds
        n=0
        for j in range(500):
            u,v=rand.uniform(x,X),rand.uniform(y,Y)
            if not s.contains(Point(u,v)):continue
            F.place('SQ | briar' if n%5 else 'SQ | border 1',u,v,.109,rand.uniform(-pi,pi),(1.44,1.48,rand.uniform(.71,1.53)))
            n+=1
            if n>s.area/5.8:break
def shelter():
    g.group(K+'03 · Cabmen’s shelter')
    f=Frame(486.005,174.664,.033,1.671)
    f.b(0,0,.123,4.736,2.341,.294,'qsInk','Plinth')
    f.b(0,0,1.336,4.652,2.277,2.34,'sqHolly','Box')
    for j,(w,d)in enumerate([(4.674,2.319),(2.319,4.674)]*2):
        q=f.sub(a=j*pi/2).sub(y=-d/2)
        for i in range(round(w/.147)):q.b(i*.147-w*.5+.071,-.013,1.36,.131,.047,2.212,'sqHolly','Board')
        for i in range(round(w/1.16)+1):
            x=-w/2+i*w/round(w/1.16)
            q.b(x,-.041,1.309,.111,.147,2.42,'qsTeal','Rib')
            q.bar((x,-.054,2.211),(x,-.341,2.5),.073,.073,'qsTeal','Corbel')
        for k in range(round(w/1.16)):
            x=-w/2+(k+.5)*w/round(w/1.16)
            if j==0 and k==2:
                q.b(x,-.071,1.337,.902,.071,2.231,'qsTeal','Door')
                q.b(x,-.12,1.718,.465,.024,.611,'qsBook','Notice')
                q.text('CABMEN',x,-.138,1.758,.074,'qsInk')
                q.c(x+.325,-.141,1.144,.038,.191,'qsGold','Pull')
                continue
            q.b(x,-.081,1.835,.713,.052,.877,'qsInk','Sash')
            for i in(-1,1):
                for s in(-1,0,1):q.b(x+.162*i,-.112,1.835+.249*s,.278,.031,.217,'qsGlow' if k%2 else 'qsKhaki','Pane')
            q.b(x,-.15,1.385,.857,.217,.076,'qsTeal','Sill')
            q.b(x,-.156,1.186,.781,.254,.189,'sqHolly','Flower box')
            q.place('SQ | border %d'%(k%3),x,-.171,1.282,.0,(.577,.383,.552))
        q.b(0,-.11,2.476,w+.423,.257,.164,'qsInk','Eave')
        for i in range(round(w/.462)):
            x=i*.462-w/2+.21;q.bulb(x,-.252,2.381,.051,'opalWarm','Lamp',6)
    for j in range(8):
        f.b(0,0,2.608+j*.087,5.391-j*.173,3.037-j*.278,.113,'qsRoof' if j%3 else'qsInk','Hipped slate')
    f.section([(-2.163,3.216),(-1.919,3.511),(1.919,3.511),(2.163,3.216)],-.457,.457,'qsTeal','Hip')
    f.b(0,0,3.451,.722,.721,.843,'qsTeal','Flue')
    for j in range(4):f.b(0,0,3.52+j*.103,.898,.873,.047,'qsInk','Louvre')
    f.b(0,0,3.908,1.009,.99,.117,'qsLead','Cap')
    f.c(0,0,4.064,.102,.319,'qsInk','Vent')
    f.b(0,-1.276,.198,1.243,.595,.218,'qsInk','Step')
    # K6 telephone kiosks, at registered positions north-west and west.
    with g.prototype('SQ | K6'):
        q=Frame()
        q.b(0,0,.11,.947,.919,.219,'qsInk','Cast base')
        q.b(0,0,1.227,.812,.812,2.164,'sqSlate','Interior')
        for j in range(4):
            p=q.sub(a=j*pi/2).sub(y=-.437)
            p.b(.417,0,1.206,.113,.112,2.191,'qsRed','Jamb')
            for k in range(9):p.b(0,0,.291+.217*k,.822,.07,.042,'qsRed','Bar')
            for k in(-1,1):p.b(k*.193,0,1.161,.039,.073,1.738,'qsRed','Light')
            p.b(0,0,2.158,.917,.093,.247,'qsRed','Band')
            p.b(0,-.055,2.158,.751,.028,.178,'qsWhite','Glass')
            p.text('TELEPHONE',0,-.074,2.157,.096,'qsInk')
        for i in range(4):q.b(0,0,2.329+i*.061,.962-.049*i*i,.962-.049*i*i,.063,'qsRed','Cap')
    for x,y in[(502.596,173.689),(499.612,321.613),(501.736,323.088),(505.784,326.417),(636.516,331.627)]:
        F.place('SQ | K6',x,y,.011,.177)

def cafe():
    g.group(K+'04 · Caffè Tropea')
    f,w=edge(path(75302749)[5],path(75302749)[4])
    t=f.sub(z=.154)
    surface(shape(75302749),-.243,.154,'qsWarm','Plinth')
    surface(shape(75302749).buffer(.312,join_style=2),2.934,3.159,'qsLead','Roof')
    surface(shape(75302749).buffer(.265,join_style=2),3.158,3.244,'qsSilver','Edge')
    t.b(9.67,-1.569,-.107,21.13,3.714,.202,'qsSand','Paving')
    t.b(15.391,8.723,1.39,7.499,4.457,2.788,'qsLime','Service')
    t.b(6.131,7.245,1.41,12.17,.198,2.827,'qsLime','Back')
    for k in(0.,.5*w+1.137):
        width=w*.5-1.137
        t.curtain(k+.5*width,0,width,.043,2.683,6,'qsTeal',mid=2.303)
    t.sub(w/2,0).glazeddoor(2.151,2.665,'qsTeal')
    for x in(0,w):t.sub(x,3.674,0,pi/2).curtain(0,0,7.348,.007,2.71,5,'qsTeal',mid=2.303)
    for x in(.08,6.34,12.97,w-.118):
        t.c(x,-2.513,1.289,.047,2.615,'qsSilver','Post',9)
        t.bar((x,-2.62,2.478),(x,.0,2.808),.072,.076,'qsInk','Spreader')
    for j in range(54):
        x=(j+.5)*w/54
        t.bar((x,-2.727,2.471),(x,-.072,2.797),w/54+.001,.037,'qsNavy' if j%4 else 'qsStucco','Canvas')
    t.b(w*.5,-2.73,2.398,w+.07,.087,.197,'qsBlue','Valance')
    t.b(w*.5,-2.754,2.641,4.124,.109,.676,'sqBlue','Sign')
    t.text('caffè   T R O P E A',w*.5,-2.818,2.627,.329,'qsBook')
    # Fixed furniture is approximate. A central street-door aisle remains clear.
    for x in(1.303,3.673,6.893,12.441,15.096,17.798):
        for y in (-1.376,1.368,3.513):
            t.place('SQ | table',x,y,0,.193*(x%3))
    for x in(5.48,13.891,.161,19.198):plant(t,x,-1.923,0,1.247)
    t.b(8.12,5.848,.489,8.947,.782,.978,'qsTeal','Counter')
    t.b(8.12,5.848,1.016,9.081,.901,.081,'qsWarm','Top')
    for i in range(35):t.b(3.817+i*.25,5.451,.519,.223,.071,.816,'oakLight','Reed')
    for x in(4.34,6.893,11.624):
        t.b(x,5.877,1.367,1.017,.46,.618,'qsSilver','Machine')
        t.b(x,5.61,1.467,.898,.13,.237,'qsInk','Hopper')
        for j in range(4):t.c(x-.331+j*.207,5.627,1.148,.052,.176,'qsBook','Cup',9,.068)
    for x in(2.534,6.489,9.762,13.727,17.304):
        for y in(1.738,4.902):
            t.c(x,y,2.571,.024,.506,'qsLead','Flex')
            t.c(x,y,2.331,.225,.215,'qsInk','Shade',12,.052);t.bulb(x,y,2.232,.095,'opalWarm','Globe',8)
        t.light('Pavilion downlight',(x,3.141,2.608),125.,2.97,4.7)
    p=[t.p(x,y,.006) for x,y in ((-4.313,-3.388),(.652,-3.666),(7.662,-4.091),(9.136,-4.042),(9.643,-3.522),(9.664,-2.517),(9.67,1.11),(9.731,4.484))]
    walk('Russell Square • from the diagonal to Caffè Tropea',p)
    t.shot(654,'Caffè Tropea • tables beneath the awning',(3.293,-5.487,1.536),(8.734,-1.513,1.521),21)
    t.shot(655,'A window seat in Russell Square',(15.13,5.446,1.461),(10.133,-.214,1.33),21)
def duke():
    g.group(K+'05 · Bedford monument')
    f=Frame(646.069,260.601,.077,pi/2)
    for i,(h,H,w)in enumerate([(0,.188,5.413),(.188,.404,4.786),(.404,.618,4.014),(.618,.755,3.782),
            (.755,1.23,3.542),(1.23,1.473,3.673),(1.473,3.085,2.648),(3.085,3.192,2.804),
            (3.192,3.371,2.998),(3.371,3.561,2.571)]):
        f.b(0,0,(h+H)/2,w,.984*w,H-h,'qsSoft'if i<6 else 'qsSand','Stone pedestal',r=.024)
    for j in range(4):
        q=f.sub(a=j*pi/2)
        q.b(0,-1.318,2.239,1.931,.043,.907,'sqBronze','Bas-relief')
        for i in range(11):
            x=i*.153-.736;h=.247+.106*cos(i*1.7)
            q.c(x,-1.354,2.191,.058,h,'qsTeal','Relief',6,.037);q.bulb(x,-1.369,2.18+h*.63,.052,'sqBronze','Relief',8)
        q.b(0,-1.349,2.731,2.088,.093,.078,'qsLead','Relief frame')
        q.b(0,-1.349,1.755,2.088,.093,.078,'qsLead','Relief frame')
        q.bulb(1.372,-1.338,1.853,.31,'sqBronze','Season',10)
        q.bulb(1.382,-1.361,2.149,.15,'sqBronze','Season',10)
        q.text('BEDFORD',0,-1.784,1.019,.169,'qsDark')
    q=f.sub(z=3.559)
    q.c(0,0,1.046,.548,2.101,'sqBronze','Drapery',14,.365)
    q.c(0,0,2.206,.339,.596,'sqBronze','Torso',12,.467)
    q.c(0,0,2.525,.111,.296,'sqBronze','Neck')
    g.sphere('Head',q.p(0,0,2.884),(.208,.176,.257),'sqBronze',13,8)
    for i in range(13):
        a=i*tau/13
        q.rod((.512*cos(a),.512*sin(a),.225),(.424*cos(a+1.1),.424*sin(a+1.1),2.228),.063,'sqBronze','Drape',6,.037)
    q.rod((.359,0,2.39),(.831,-.191,1.657),.149,'sqBronze','Arm',9,.081)
    q.rod((-.378,0,2.381),(-.564,-.437,1.913),.139,'sqBronze','Arm',9,.113)
    q.rod((-.564,-.437,1.913),(.275,-.473,2.293),.113,'sqBronze','Arm',9,.08)
    q.rod((.822,-.211,1.727),(.859,-.714,.173),.053,'sqBronze','Plough',7)
    g.sphere('Sheep',q.p(-.518,-.672,.367),(.337,.591,.344),'sqBronze',10,8)
    q.bulb(-.678,-.792,.642,.194,'sqBronze','Sheep',10)
def routes():
    seq=[(505.544,173.509,.074),(508.392,181.121),(515.783,177.013),(521.014,175.841),(523.572,175.786),(523.737,177.132),(522.221,183.873)]+path(33969293)[::-1]
    ring=path(870508157)
    walk('Russell Square • from the SOAS gate to the fountain',seq+ring[17:]+ring[:3]+path(221671594)[-2:2:-1])
    walk('Russell Square • the fountain and south-east gate',ring[2:12]+path(333923123)[1:])
    walk('Russell Square • across the lawn to the Bedford monument',ring[11:6:-1]+path(23792650)[-2:1:-1]+[(606.881,287.371),(610.152,290.141),(614.774,295.765),
         (626.685,308.173),(640.505,298.443),(646.806,297.749),
         (649.275,285.927),(648.782,275.737),(642.715,271.199),(635.465,266.58),(635.711,260.858)])
    for i,n,a,b,l in [
     (650,'The cabmen’s shelter',(493.308,168.558,1.632),(486.011,174.672,1.911),26),
     (651,'Russell Square • garden path',(532.061,209.135,1.772),(553.37,229.16,2.21),25),
     (652,'The fountain at the centre of the square',(569.471,247.942,1.162),(575.055,252.822,.846),27),
     (653,'Russell Square • behind the jets',(579.081,254.311,.698),(575.081,252.821,.934),23),
     (656,'Russell Square • Bedford monument',(636.087,260.438,1.672),(646.125,260.669,3.389),23),
     (657,'Bedford monument • southwest corner',(652.231,270.066,2.214),(646.079,260.579,3.349),22),
     (658,'From the western gate',(521.621,184.686,1.645),(513.121,199.733,3.781),34),
     (659,'Aerial • Russell Square',(664.03,156.893,154.166),(570.62,251.853,0),18)]:
        camera(i,n,a,b,l)
def build():
    layout(RUSSELL,'Russell Square')
    beds();jets();shelter();duke();cafe();routes()
