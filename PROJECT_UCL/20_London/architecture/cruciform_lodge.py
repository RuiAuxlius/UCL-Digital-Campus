"""East lodge and the low court roofs on the Gower Street side.
Dimensions registered on OSM 863409202. Building up each moulding in
relief, with separate coloured voussoirs and projecting silver lettering.
"""
from cruciform_parts import *

def threshold(f,depth=.96):
    """The tessellated strip under the shallow vaulted porch."""
    f.b(0,.46,G-.095,2.451,depth+.32,.19,'cuGranite','Landing')
    for i,(w,d,m) in enumerate([(1.998,.981,'cuSnow'),(1.95,.926,'cuTile'),(1.875,.851,'cuSnow')]):
        f.b(0,.502,G+.0005+i*.001,w,d,.002,m,'Mosaic border')
    for r in range(3):
        for k in range(6):
            x=(k-2.5)*.302;t=.502+(r-1)*.274
            diamond=[f.p(x+a,t+b,0)[:2] for a,b in ((.151,0),(0,-.137),(-.151,0),(0,.137))]
            prism('Diamond',diamond,G+.0022,G+.0043,'cuTile')

def doors(f):
    f.b(0,-.107,2.893,1.961,.282,.147,'cuBlack','Transom')
    for s in (-1,1):
        f.b(s*.942,-.119,1.703,.128,.239,2.494,'cuBlack','Lining')
        f.b(s*.908,-.061,1.71,.044,.194,2.432,'cuQuarry','Stop')
        g=f.offset(s*.886,-.163,-s*1.526)
        x=-s*.431
        grid(g.offset(x),.838,1.046,2.19,0,3,3,'cuBlack','clearPane',.062,.026,.073)
        g.b(x,0,1.094,.843,.083,1.181,'cuBlack','Lower leaf')
        for t in (-1,1):
            g.b(x,t*.053,.553,.838,.034,.147,'brass','Kickplate')
            for j in range(9):g.b(x+(j-4)*.077,t*.047,1.041,.028,.038,.731,'cuQuarry','Flute')
            for z,d,h in ((1.458,.133,.091),(1.521,.16,.046),(1.595,.103,.096)):
                g.b(x,0,z,.84,d,h,'cuBlack','Lock rail')
            barrel(g,-.795*s,.077*t,1.533,t*.043,.372,'brass')
            boss(g,-.792*s,.088,1.202,.034,.176,'brass',12)
            boss(g,-.792*s,.09,1.202,.013,.005,'cuBlack',12)
        for j in (.036,.816):g.b(-s*j,0,1.651,.081,.109,2.314,'cuBlack','Stile',.003)
        for i in range(3):
            cyl('Hinge',g.p(0,.029,.766+i*.906),.016,.124,'brass',10)
        for j in range(7):
            y=1.256+.228*j
            f.b(s*1.128,.04,y+.112,.223,.112,.214,'cuCookie','Dress',.003)
            for d in (.019,.048,.196):
                f.b(s*1.119,.103,y+d,.229,.044,.018,'cuSilt','Mould')
        f.b(s*1.098,.12,.79,.203,.215,.788,'cuGranite','Footstone')
    f.b(-1.118,.154,1.531,.132,.052,.187,'cuSilver','Call plate',.003)
    f.b(-1.117,.19,1.52,.085,.018,.112,'cuInk','Inset')
    boss(f,-1.116,.206,1.519,.018,.039,'cuGold')
    roundtop(f,0,.023,2.956,.997,.298,.224,'cuMarl',22)
    f.b(0,.039,3.044,1.839,.032,.18,'cuGranite','Panel')
    tone(f,'THE WOLFSON INSTITUTE FOR BIOMEDICAL RESEARCH',0,.059,3.074,.052,'cuBlack')
    tone(f,'UNIVERSITY COLLEGE LONDON',0,.058,3.007,.041,'cuBlack')
    dressed(f,.117,2.92,1.037,.336,.154,.214,'cuCookie','cuMarl',13)
    curve(f,.132,2.92,1.008,.331,.024,.041,'cuRusset')
    curve(f,.134,2.92,1.17,.485,.028,.045,'cuBole')
    for i in range(22):
        f.b((i-10.5)*.077,.043,2.906,.036,.02,.031,'cuQuarry','Transom dentil')
        
def portico(f):
    group(D+'01 • Polychrome porch')
    step(f.offset(0,2.131),.003,G,2.437,.351,3,'cuGranite','cuGranite')
    threshold(f,1.285)
    doors(f)
    for s in (-1,1):
        # The arch bears on separate compact granite blocks. The right
        # cheek is open to the rising iron ramp behind its handrail.
        g=f.offset(s*1.516,1.581)
        for h,H_,w,d,mat in [(-.51,.28,.65,.77,'cuGranite'),(.28,.408,.69,.81,'cuGranite'),(.408,.978,.628,.684,'cuGranite'),(.978,1.073,.699,.757,'cuGranite'),(1.073,1.314,.61,.702,'cuGranite'),(1.314,1.391,.621,.725,'cuOchre')]:
            g.l(0,0,h,H_,w,d,mat,'Plinth')
        g.l(0,-.129,1.341,3.55,.577,.379,'cuCookie','Pier')
        if s<0:
            g.l(0,-.97,-.23,1.386,.569,1.244,'cuGranite','Plinth')
            g.l(0,-.92,1.385,3.57,.573,1.331,'stockGlaze','Pier')
        g.l(0,-.667,2.942,3.882,.577,1.927,'stockGlaze','Impost')
        for z,r,h,col,q in [(1.404,.222,.055,'cuCookie',.198),(1.445,.207,.045,'cuGranite',.201),(1.502,.174,.076,'cuGranite',.14),(2.428,.154,1.838,'cuGranite',.131),(3.372,.158,.068,'cuOchre',.158),(3.429,.161,.053,'cuCookie',.204),(3.496,.213,.098,'cuCookie',.216)]:
            cyl('Polished column',g.p(0,.161,z),r,h,col,24,q)
        for z,r in ((1.481,.165),(1.547,.145),(3.342,.147),(3.395,.163),(3.542,.208)):
            geo.torus('Torus',g.p(0,.161,z),r,.021,'cuMarl',24,6)
        for a in (-1,1):
            boss(g,a*.141,.397,3.49,.079,.132,'cuBole',14)
            ring(g,a*.141,.399,3.49,.074,.011,'cuOchre',16)
            ring(g,a*.141,.412,3.49,.043,.008,'cuGranite',14)
            boss(g,a*.141,.413,3.49,.016,.034,'cuRusset')
        for z,w in ((3.581,.513),(3.639,.572),(3.699,.535),(3.758,.478),(3.834,.525),(3.897,.625)):
            g.b(0,.151,z,w,w,.062,'cuMarl' if z==3.639 else 'cuCookie','Abacus',.004)
        for j in range(12):
            v=1.36+j*.124
            g.b(-s*.339,.171,v,.19,.277,.121,'cuMarl' if j%3==1 else'cuBole','Rib',.003)
            for d in (.015,.091):g.b(-s*.339,.32,v+d-.053,.179,.026,.016,'cuRusset','Fillet')
        # Rail curves around the granite return.
        knots=[(s*u,t,z)for u,t,z in [(1.116,1.009,1.237),(1.118,1.287,1.163),(1.126,1.65,1.008),(1.171,1.859,.934),(1.231,1.99,.901),(1.391,2.04,.869)]]
        for p,q in zip(knots,knots[1:]):f.rod(p,q,.029,'cuQuarry',10)
        for p in knots[1::2]:f.rod(p,(s*1.362,min(1.857,p[1]),p[2]-.119),.018,'cuQuarry',6)
        g.l(0,.08,4.085,4.445,.353,.37,'cuMarl','Die')
        for z,w,h in ((4.417,.469,.07),(4.496,.299,.092),(4.569,.213,.063)):
            g.b(0,.119,z,w,w,h,'cuOchre','Ball pedestal')
        sphere('Ball finial',g.p(0,.12,4.726),.134,'cuCookie',16,9)
    round_opening(f,2.766,1.121,.961,4.078,1.681,1.762,'stockGlaze',32)
    dressed(f,1.878,2.766,1.065,.918,.152,.271,'cuCookie','cuMarl',31)
    for r,b,t,m in [(1.031,.042,1.897,'cuBole'),(1.073,.027,1.927,'cuOchre'),(1.187,.023,1.908,'cuMarl'),(1.208,.056,1.863,'cuRusset')]:
        curve(f,t,2.766,r,r-.147,b,.088,m,29)
        for s in (-1,1):f.l(s*(r+b*.5),t-.044,1.331,2.766,b,.088,m,'Rib')
    f.poly([(-.082,3.628),(.082,3.628),(.126,3.921),(-.126,3.921)],1.824,1.954,'cuCookie','Key')
    for v,h,d,w,m in ((3.878,.059,.186,2.418,'cuRusset'),(4.044,.276,.129,2.609,'cuMarl'),(4.203,.063,.269,3.61,'cuCookie'),(4.268,.058,.326,3.69,'cuRusset'),(4.33,.074,.406,3.762,'cuCookie')):
        f.b(0,1.799,v,w,d,h,m,'Architrave')
    tone(f,'UNIVERSITY COLLEGE LONDON',0,1.873,4.037,.189,'cuIvory')
    for j in range(17):
        x=(j-8)*.177;z=4.399+.145*(x/1.45)**2
        f.l(x,1.741,4.351,z+.084,.18,.236,'cuCookie','Parapet')
        f.b(x,1.762,z+.108,.185,.293,.057,'cuMarl','Weather course')
    f.b(0,.731,4.113,3.511,1.571,.222,'cuRoof','Lead cap')
    spot(f,0,.953,3.538,1.68,1.71,57,.142)

def rounded(f,s):
    # Rounded corner, curved courses and cast metal letters following the arc
    g=f.offset(s*3.504,-.937)
    def sector(z,Z,r,m):
        p=[g.p(0,0,0)[:2]]+[g.p(s*sin(i*H/20)*r,r*cos(i*H/20),0)[:2] for i in range(21)]
        prism('Quadrant',p,z,Z,m)
    sector(-.344,7.013,.936,'stockGlaze')
    for z,h,m,r in [(1.47,.122,'cuMarl',.958),(1.99,.112,'cuGranite',.951),(2.276,.117,'cuIvory',.949),(2.523,.112,'cuGranite',.953),(2.791,.119,'cuIvory',.953),(3.029,.109,'cuGranite',.958),(3.741,.122,'cuCookie',1.014),(3.851,.118,'cuBole',1.062),(3.97,.093,'cuCookie',1.149),(4.121,.131,'cuMarl',.981),(6.141,.116,'cuGranite',.954),(6.461,.149,'cuMarl',.98),(6.737,.177,'cuCookie',1.011),(6.865,.111,'cuMarl',1.113),(7.011,.129,'cuCookie',1.151)]:
        sector(z-h/2,z+h/2,r,m)
    for i in range(5):
        a=(i+.4)*H/5
        g.offset(s*.964*sin(a),.964*cos(a),s*a).b(0,0,6.527,.157,.192,.222,'cuCookie','Console')
    for i,title in enumerate(('UNIVERSITY','COLLEGE','LONDON')):
        for j,c in enumerate(title):
            a=s*.686+(j-(len(title)-1)/2)*.147
            k=g.offset(1.017*sin(a),1.017*cos(a),a)
            tone(k,c,0,.012,5.875-.41*i,.221,'cuSilver')
            k.b(0,-.041,5.861-i*.41,.142,.014,.015,'cuQuarry','Letter rail')

def facade(f):
    group(D+'02 • Lodge and inscription')
    panel(f,7.01,-.368,3.888,[(-2.646,.877,.945,2.899),(0,1.984,.426,2.971),(2.646,.877,.945,2.899)],.393,-.196,'stockGlaze')
    panel(f,7.01,3.888,6.964,[(x,.89,4.306,6.209) for x in (-2.646,-.881,.881,2.646)],.393,-.196,'stockGlaze')
    for x in (-2.646,-.881,.881,2.646):
        g=f.offset(x)
        grid(g,.894,1.913,5.258,-.153,3,4,'sash','clearPane',.053,.025)
        g.b(0,-.135,5.258,.894,.093,.063,'sash','Meeting rail')
        reveal(g,.89,1.902,5.259,.004,'cuIvory',.071)
        dressed(g,.071,6.209,.466,.041,.183,.219,'cuGranite','cuBole',7)
        for a in (-1,1):
            for i in range(10):g.b(a*.591,.032,4.363+.19*i,.164,.189,.189,'cuIvory' if i%2==0 else 'cuCookie','Banded mullion')
            g.b(a*.749,.066,5.35,.122,.139,1.97,'cuCookie','Pilaster')
            for z in (4.41,6.208,6.251):g.b(a*.749,.087,z,.172,.176,.041,'cuMarl','Neck')
        if abs(x)<2:continue
        grid(g,.888,1.524,1.699,-.143,3,3,'sash','clearPane',.046,.022)
        round_opening(g,2.461,.44,.436,2.911,.001,.39,'stockGower')
        barfan(g,.445,.441,2.461,-.112,3,'sash','clearPane',.04)
        reveal(g,.891,1.516,1.703,.011,'cuGranite',.069)
        dressed(g,.068,2.466,.452,.447,.302,.146,'cuGranite','cuBole',11)
        for a in (-1,1):
            g.b(.53*a,.063,1.692,.104,.142,1.518,'cuMarl','Jamb')
            for j in range(4):g.b(.711*a,.029,2.475+j*.228,.282,.11,.121,'cuIvory' if j%2 else 'cuGranite','Course')
    for s in (-1,1):
        rounded(f,s)
        g=f.offset(s*4.44,-4.412,s*H)
        openings=[(-2.081,1.12,1.387,3.14),(.063,1.12,1.387,3.14),(2.133,1.12,1.387,3.14)]
        # Keep clear of the return flight.
        if s<0:openings=[(2.133,1.12,1.421,3.14),(.036,1.12,1.694,3.14)]
        for z,Z,ops in [(-.23,3.91,openings),(3.91,7.037,[(i,1.139,4.326,6.278)for i in (-2.078,0,2.078)])]:
            panel(g,6.984,z,Z,ops,.211,-.105,'stockGlaze')
            for x,w,a,b in ops:
                grid(g.offset(x),w,b-a,(a+b)/2,-.098,3,4,'sash','clearPane',.059,.031)
                reveal(g.offset(x),w,b-a,(a+b)/2,.041,'cuMarl',.074,True)
        for z,w,h,m in [(3.876,.211,.103,'cuBole'),(3.963,.282,.082,'cuCookie'),(6.671,.227,.241,'cuCookie'),(6.861,.352,.122,'cuRusset'),(7.011,.447,.145,'cuMarl')]:
            g.b(0,.036,z,7.094,w,h,m,'String')
        hopper(g.offset(-s*3.137),6.839,.56,.147,'cuQuarry')
    for z,w,h,m in [(3.794,.217,.111,'cuCookie'),(3.876,.211,.103,'cuBole'),(3.963,.283,.082,'cuCookie'),(6.391,.151,.181,'cuMarl'),(6.675,.227,.241,'cuCookie'),(6.86,.352,.122,'cuRusset'),(7.011,.447,.145,'cuMarl')]:
        band(f,.032,z,7.021,w,h,m)
    for i in range(-16,17):
        x=i*.217
        f.b(x,.13,6.554,.121,.273,.212,'cuBole','Bedmould')
        for j in (-1,1):f.b(x+j*.041,.21,6.797,.043,.13,.081,'cuMarl','Dentil')

def roof(f):
    group(D+'03 • Slate, lead and parapet')
    # Large lead hips. The steep lower faces are hand-laid in half lap.
    rng=Random(1927)
    def hip(h):
        v=(h-7.032)*.31
        return 4.495-v,4.036-v
    def vert(a,b,z,t=0):
        w,d=hip(z)
        return f.p((w+t)*a,-3.948+(d+t)*b,z)
    p=[vert(i,j,z)for z in (7.031,8.996)for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))]
    mesh('Hipped top',p,[geo.CUBE[i] for i in (1,3,4,5)],'cuRoof')
    f.b(0,-3.968,8.941,7.942,6.988,.071,'wallIvory','Attic top')
    for i in range(4):beam('Hip cap',p[i],p[i+4],.081,'lead',8)
    for j in range(15):
        a=7.047+j*.13;b=a+.127;d=hip(a)[0];w=hip(b)[0]
        n=32
        for i in range(n):
            x=(i/n*2-1);y=x+2/n-.001
            if 1.997<abs((x+y)*.5*(w+d)*.5)<3.368:continue
            path=[vert(u,1,z,t)for t in (-.009,.018)for u,z in ((x,a),(y,a),(y,b),(x,b))]
            mesh('Natural Welsh slate',path,geo.CUBE,rng.choice(['cuRoof','cuSlate','cuRoof','cuRoof','slate']))
    # Ashlar linings behind the dormers
    panel(f.offset(0,-.664),7.944,6.79,8.961,[(x,1.01,7.102,8.829)for x in (-2.739,2.739)],.157,-.081,'wallIvory')
    for s in (-1,1):
        f.rod((s*3.872,-.487,8.994),(s*3.87,-7.382,8.994),.061,'lead',8)
        for i in range(6):
            x=s*(1.213+.534*i)
            f.rod((x,-.52,8.996),(x,-7.37,8.996),.023,'lead',5)
        # Pair of glazed box dormers.
        g=f.offset(s*2.739,.114)
        for a in (-1,1):g.b(a*.536,-.38,8.022,.133,.821,1.98,'lead','Dormer cheek')
        g.b(0,-.374,8.933,1.156,.823,.132,'lead','Dormer top')
        grid(g,.953,1.669,7.991,.041,3,4,'sash','clearPane',.047,.022)
        for a in (-1,1):g.b(a*.532,.064,7.994,.095,.131,1.799,'cuGlaze','Lining')
        for v in (7.114,8.871):g.b(0,.082,v,1.144,.151,.107,'cuIvory','Fascia')
        g.b(0,-.25,8.952,1.334,1.041,.108,'lead','Drip')
    f.poly([(-2.277,6.942),(2.277,6.942),(0,8.334)],-.787,.262,'stockGlaze','Pediment')
    for s in (-1,1):
        for v,t,w,h,m in ((6.93,.274,.086,.11,'cuMarl'),(7.024,.297,.161,.081,'cuCookie'),(7.103,.328,.19,.033,'lead')):
            f.poly([(0,v+1.401),(s*2.322,v),(s*2.322,v+h),(0,v+1.401+h)],t-w,t,m,'Coping')
        for i in range(21):
            x=(i+.43)*.098;v=8.193-.604*x
            f.b(s*x,.274,v,.054,.072,.083,'cuOchre','Dentil')
        # Relief scrolls behind the simple shield
        for i in range(5):
            a=s*(.175+i*.095);z=7.38+.306*exp(-i*.706)
            f.rod((a,.312,z),(a+s*.109,.326,z+.083),.031,'cuCookie',6,.005)
            f.rod((a,.315,z),(a+s*.11,.33,z-.032),.037,'cuBole',6,.005)
        ring(f,s*.243,.311,7.636,.091,.013,'cuOchre',15)
    f.poly([(-.183,7.85),(0,7.912),(.183,7.85),(.17,7.612),(.139,7.541),(0,7.44),(-.14,7.543),(-.17,7.612)],.251,.362,'cuGranite','Shield')
    tone(f,'M D C C C C V',0,.316,7.203,.266,'cuIvory')
    for z in (7.053,7.357):band(f,.27,z,1.737,.122,.041,'cuMarl')
    f.rod((-3.889,-.515,9.018),(3.889,-.515,9.018),.07,'lead',8)
    for s in (-1,1):
        g=f.offset(s*2.917,-6.854)
        g.l(0,0,8.531,10.682,.661,.968,'stockGlaze','Chimney')
        for z in (9.528,9.849,10.184):g.b(0,0,z,.723,1.036,.104,'cuGranite','Band')
        for a in (-1,1):
            for b in (-1,1):g.l(a*.261,b*.379,10.681,11.548,.16,.223,'stockGlaze','Pot')
        g.b(0,0,11.547,.844,1.193,.087,'lead','Flue cap')
    # The gallery directly behind the lodge has a separate short hipped roof.
    import cruciform as old
    old.roof('Covered way',-.472,-96.576,6.961,6.648,10.282,1.684,4.974,8.386,'slate',-.028)

def railing(f,u,w,z=.076):
    g=f.offset(u,1.746)
    g.b(0,0,z-.091,w,.165,.182,'cuIvory','Kerb')
    n=round(w/2.155);count=round(w/.126)
    for x in (.151,1.239,1.429):
        g.b(0,0,z+x,w,.039,.042,'ironInk','Flat bar')
    for i in range(count+1):
        x=w*(i/count-.5)
        if abs(x-w*(round(i*n/count)/n-.5))<.132:continue
        g.b(x,0,z+.744,.024,.026,1.465,'ironInk','Square baluster')
        g.b(x,0,z+1.524,.035,.036,.169,'cuQuarry','Point')
        g.rod((x,0,z+1.606),(x,0,z+1.669),.028,'ironInk',5,.002)
        g.b(x,0,z+.107,.044,.053,.174,'cuSilt','Foot')
    for j in range(n+1):
        x=w*(j/n-.5)
        for a in (-1,1):
            g.b(x+a*.118,0,z+.812,.035,.038,1.613,'ironInk','Post')
            for h in (.219,.829,1.447):g.b(x+a*.118,0,z+h,.044,.058,.061,'cuQuarry','Ferrule')
            for h in (.447,1.14):
                g.rod((x+a*.096,0,z+h+.217),(x-a*.096,0,z+h-.217),.012,'ironInk')
                for k in (-1,1):ring(g,x+a*.055,0,z+h+k*.184,.046,.009,'ironInk',8)
        arch(g,x,.018,z+1.593,.107,.129,.023,.031,'ironInk',11)
        ring(g,x,.008,z+1.57,.064,.011,'ironInk',9)
        ring(g,x,.013,z+.826,.104,.012,'ironInk',9)

def courts(f):
    group(D+'04 • Low courts and wrought iron')
    import campus_api
    from shapely.geometry import Polygon,box as rect
    shapes={q['id']:q['xy'] for q in json.load(open(ROOT/'02_GIS/campus_context.json'))['polygons']}
    a=rect(-4.655,-92.115,4.28,-83.79).union(rect(-3.823,-96.414,3.168,-91.46)).union(rect(-5.915,-114.301,4.712,-96.4))
    for k in (863409199,863409200):
        shape=Polygon(shapes[k]).buffer(0).difference(a)
        for z,Z,m in ((.362,1.768,'stockGlaze'),(1.768,1.847,'cuRoof')):
            campus_api._prism('Covered court',shape,z,Z,m,.003)
    # Drainage strips in front of the lightwell, stone aprons and the
    # inset grille beneath the posts, with a shallow rear upstand.
    f.b(.938,.66,-.392,48.71,2.604,.112,'cuQuarry','Lightwell base')
    f.b(.971,1.767,-.235,49.4,.149,.498,'cuSilt','Front upstand')
    f.b(.92,.219,-.249,49.39,.667,.637,'stockGower','Masonry footing')
    for s,a,b in ((-1,3.454,23.74),(1,3.469,27.485)):
        w=b-a;g=f.offset(s*(b+a)*.5,-.076)
        g.b(0,-.289,.813,w,.563,2.529,'stockGlaze','Front apron')
        for z,d,h,m in ((1.791,.213,.161,'cuMarl'),(1.942,.291,.113,'cuCookie'),(2.043,.306,.088,'cuMarl'),(2.639,.183,.062,'cuBole'),(2.719,.267,.095,'cuMarl')):
            g.b(0,.067,z,w,d,h,m,'Copings')
        n=round(w/2.748);e=w/n
        for i in range(n):
            u=(i+.5)*e-w/2
            q=g.offset(u)
            q.b(0,.03,1.041,1.335,.129,1.586,'cuRusset','Lintel')
            grid(q,1.195,1.407,.931,.111,3,2,'cuIvory','windowSmoke',.066,.04,.06)
            reveal(q,1.25,1.42,.935,.112,'cuCookie',.098,True)
            q.b(e*.5-.2,-.081,2.344,.446,.494,.528,'stockGower','Pier')
            for a0 in (-1,1):
                for a1 in (-1,1):
                    x=a0*(e-.425)*.25-.194
                    t=(e-.425)*.25
                    q.poly([(x-t,2.071+.249*(1-a1)),(x-t,2.131+.249*(1-a1)),(x+t,2.131+.249*(1+a1)),(x+t,2.071+.249*(1+a1))],-.183,.081,'cuBole','Lattice')
            for j in range(14):q.b((j-6.5)*e/14,.083,2.643,.057,.113,.096,'cuOchre','Dog tooth')
        g.b(-s*(w/2-1.558),-.114,2.363,2.711,.389,.593,'stockGlaze','End panel')
        if s>0:ucl(g,-s*(w/2-1.59),.141,2.335,1.591,'Cruciform Building',.347)
        if s<0:railing(f,-(b+1.881)/2,b-1.881)
        else:railing(f,(b+14.759)/2,b-14.759)
        for j in range(1,5):
            u=s*(a+w*j/5)
            hopper(f.offset(u),1.971,-.049,.245,'cuQuarry',.18)

def ramp(f):
    # Independent, continuous 1:22 metal ramp, landing almost flush to porch.
    group(D+'05 • Ramp')
    y=.737
    f.b(1.602,y,G-.063,1.528,1.043,.126,'cuSlate','Side landing')
    for a,b,z,Z,d0,d1 in ((2.26,4.485,G,G-.101,.517,.514),(4.485,12.893,G-.101,.006,.514,.784)):
        mesh('Plate', [f.p(u,y+i*d,h+dz) for dz in (-.105,0)for u,d,h,i in ((a,d0,z,1),(b,d1,Z,1),(b,d1,Z,-1),(a,d0,z,-1))],geo.CUBE,'cuSlate')
        for s in (-1,1):
            t=y+s*d0;T=y+s*d1
            balustrade(f.p(a,t,0)[:2],f.p(b,T,0)[:2],z,Z,.976,'ironInk',.028,.011,.136)
            f.rod((a,t,z+.731),(b,T,Z+.731),.022,'ironInk',8)
            for i in range(round(b-a)+1):
                u=a+i*(b-a)/round(b-a)
                f.l(u,t+(T-t)*(u-a)/(b-a),-.257,z+(Z-z)*(u-a)/(b-a),.058,.114,'cuQuarry','Shoe')
    for s in (-1,1):f.rod((1.677,y+s*.516,G+.941),(2.26,y+s*.516,G+.977),.029,'ironInk')
    f.b(13.811,.873,-.055,1.928,2.219,.126,'paving','Approach')
    for i in range(14):f.b(12.899,.154+i*.095,.018,.254,.011,.012,'ironInk','Drain')
    f.b(12.09,1.51,.786,.451,.027,.29,'cuInk','Plaque')
    tone(f,'Entrance',12.09,1.527,.79,.092,'cuSnow')
    for i in range(45):
        x=2.31+i*.23;z=G-(x-2.26)*.0434
        f.b(x,.733,z+.001,.019,.805,.005,'cuQuarry','Grip')
    route('Cruciform • ramp and porch',mark(f,[(13.918,2.383,0),(13.495,1.233,.005),(12.93,.778,.012),(4.481,.733,G-.101),(2.392,.756,G),(1.254,.634,G),(.182,.721,G),(0,-1.007,G)],[]))

def build():
    facade(A);portico(A);roof(A);courts(A);ramp(A)
    import cruciform_evening;cruciform_evening.build()
    for n,s,x,t,z,u,v,h,l in [
        (850,'Gower Street • glazed ward bays',.027,15.144,1.68,0,-2.21,5.467,23),
        (851,'Waterhouse • two orders of terracotta',5.642,8.733,1.691,.1,0,3.619,24),
        (852,'Waterhouse • carved threshold',-.92,5.832,1.636,0,.116,2.11,27),
        (853,'Waterhouse • lettering above the ramp',8.243,3.008,1.767,2.495,.018,2.847,26.8),
        (854,'Gower Street • low court roof',-12.794,4.449,1.687,-1.528,0,3.799,31),
        (855,'Waterhouse • silver letters and mansard',-.948,13.392,6.91,1.09,.104,6.077,41)]:
        camera(n,s,A.p(x,t,z),A.p(u,v,h),l)
