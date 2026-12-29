"""Lead figure in Queen Square Gardens, after photographs of the extant casting.
The public record identifies a crowned queen with an uncertain attribution.
The anatomical modelling is an interpretation in the local sculptor's frame.
"""
from queen_support import *
from math import exp,sqrt
from queen_square import A,K
PALETTE=dict(figLead='798181',figHighlight='969D98',figShade='51595A',figBlack='3A4343',
             figStone='D6D1BF',figAsh='BCB297',figBronze='6B5C4C',figGilt='B1A381')
L='figLead';H='figHighlight';S='figShade';D='figBlack'
def vadd(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def unit(a):return mul(a,1/max(.0000001,sqrt(sum(x*x for x in a))))
def cross(a,b):
    x,y,z=a;u,v,w=b;return y*w-z*v,z*u-x*w,x*v-y*u
def spline(rows,step=3):
    if step<2:return rows
    pts=[]
    for j in range(len(rows)-1):
        a,b,c,d=rows[max(0,j-1)],rows[j],rows[j+1],rows[min(j+2,len(rows)-1)]
        for i in range(step):
            t=i/step;t2=t*t;t3=t2*t
            pts.append(tuple(.5*(2*v+(p-u)*t+(2*u-5*v+4*p-q)*t2+(-u+3*v-3*p+q)*t3)for u,v,p,q in zip(a,b,c,d)))
    pts.append(rows[-1]);return pts
def loft(f,name,rings,m=L,cap=True):
    n=len(rings[0]);verts=[];faces=[]
    for i,row in enumerate(rings):
        verts.extend(f.p(*p)for p in row)
        if not i:continue
        b=(i-1)*n
        for k in range(n):
            j=(k+1)%n
            faces.append((b+k,b+j,b+j+n,b+k+n))
    if cap:faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(verts)-n,len(verts)))])
    g.mesh(name,verts,faces,m,True)
def cast(f,name,rows,m=L,st=3,n=18,warp=None):
    rings=[]
    for z,x,y,w,d in spline(rows,st):
        row=[]
        for j in range(n):
            a=j*tau/n;u=sin(a);v=-cos(a)
            p=x+w*u,y+d*v,z
            row.append(warp(*p,a,u,v)if warp else p)
        rings.append(row)
    loft(f,name,rings,m)
def sweep(f,name,rows,m=L,n=7,st=2,squash=1.,warp=0.):
    # Swept profiles along a cubic centreline use parallel-transported section axes.
    rows=spline(rows,st);rings=[];b=None
    for i,r in enumerate(rows):
        p=r[:3];rad=max(.00034,r[3]);t=unit(sub(rows[min(i+1,len(rows)-1)][:3],rows[max(0,i-1)][:3]))
        if b is None:b=(1.,0.,0.) if abs(t[0])<.78 else (0.,1.,0.)
        a=unit(cross(b,t));b=unit(cross(t,a))
        row=[]
        for j in range(n):
            ang=tau*j/n;d=rad*(1.+warp*sin(ang*5.+i*.247))
            row.append(vadd(p,vadd(mul(a,d*cos(ang)),mul(b,d*squash*sin(ang)))))
        rings.append(row)
    loft(f,name,rings,m)
def cord(f,pts,r,m=H,n=6,st=2):
    sweep(f,'Relief',[(*p,r)for p in pts],m,n,st)
def pebble(f,x,y,z,r,m=H,k=(1.,1.,1.),n=8):
    g.sphere('Relief',f.p(x,y,z),tuple(r*v for v in k),m,n,5)
def oval(f,x,y,z,w,d,r,m=H,phase=0,n=24):
    cord(f,[(x+w*cos(phase+tau*j/n),y+d*sin(phase+tau*j/n),z)for j in range(n+1)],r,m,6,1)
def face(f):
    q=f.sub(.018,-.034,0,.119)
    # Facial prominence is modelled in the head surface. Hollow sockets,
    # temples, cheekbones and the nose integrate with the brow rather than
    # sitting on independent balls.
    def contour(x,y,z,a,u,v):
        if v>-.1:return x,y,z
        def blob(c,h,w,d):return exp(-((abs(x)-c)/w)**2-((z-h)/d)**2)
        delta=.012*blob(.041,1.688,.027,.016)-.011*blob(.035,1.708,.031,.012)
        delta-=.012*blob(.048,1.662,.031,.015)+.024*blob(.0,1.66,.011,.036)
        delta-=.013*blob(.0,1.641,.016,.012)+.008*blob(.0,1.593,.031,.013)
        delta+=.004*blob(.03,1.632,.009,.017)
        return x,y+delta*(max(.0,-v)**2),z
    rows=[(1.551,.0,.007,.053,.051),(1.571,.0,-.032,.035,.048),
          (1.588,.0,-.029,.048,.072),(1.618,.0,-.017,.067,.083),
          (1.647,.0,-.009,.078,.091),(1.677,.0,0,.089,.101),(1.697,.0,.002,.088,.104),
          (1.712,.0,.004,.091,.104),(1.739,.0,.009,.096,.104),
          (1.774,.0,.013,.092,.099),(1.804,.0,.014,.071,.079),(1.815,.0,.014,.031,.046)]
    cast(q,'Face',rows,L,4,50,contour)
    for s in(-1,1):
        pebble(q,.085*s,-.003,1.664,.017,L,(.63,.83,1.76))
        pebble(q,.012*s,-.113,1.642,.0089,L,(1.21,.97,.842))
        pebble(q,.011*s,-.118,1.639,.0054,D,(1.12,.85,.44))
        pebble(q,.035*s,-.091,1.687,.0126,S,(1.46,.842,.631),10)
        for k in(-1,1):
            cord(q,[(s*.016,-.103,1.685),(s*.027,-.102,1.686+k*.005),(s*.039,-.098,1.687+k*.006),
                    (s*.051,-.091,1.688+k*.003),(s*.056,-.085,1.687)],.0029,H if k==1 else L)
        pebble(q,.034*s,-.102,1.687,.0036,D,(.92,.53,1.02))
        sweep(q,'Brow',[(.013*s,-.104,1.706,.003),(.036*s,-.104,1.712,.005),
            (.056*s,-.093,1.71,.004),(.069*s,-.076,1.705,.0013)],S,6)
    cord(q,[(-.029,-.096,1.614),(-.013,-.107,1.621),(0,-.108,1.618),(.012,-.107,1.621),(.028,-.096,1.615)],.0035,L)
    cord(q,[(-.026,-.096,1.614),(0,-.109,1.614),(.025,-.096,1.615)],.0022,D)
    sweep(q,'Lower lip',[(-.024,-.096,1.612,.001),(0,-.108,1.609,.005),(.024,-.096,1.612,.001)],H)
    # The high, rolled coiffure tapers into ringlets on each shoulder.
    cast(q,'Hair',[(1.617,0,.067,.092,.056),(1.692,0,.064,.11,.087),(1.754,0,.037,.119,.1),
       (1.793,0,.018,.123,.116),(1.829,0,.027,.081,.081)],S,2,20)
    for s in(-1,1):
        for i in range(8):
            pts=[]
            for j in range(11):
                t=j/10.
                a=.22+i*.349+.4*t
                x=s*(.029+.084*sin(a)+.016*t)
                y=-.089+.181*(i/7)+.067*t
                z=1.783+.034*sin(t*pi)-.116*t+.023*sin(a*3.74)
                pts.append((x,y,z,.022-.005*t))
            sweep(q,'Roll',pts,L if i%2 else H,7,1,.816)
        for i in range(4):
            x=s*(.087+.01*i);y=-.049+.037*i
            sweep(q,'Ringlet',[(x+s*(.011*sin(j*1.159+i*.838)+.022*(j/17)**4),y+.014*cos(j*1.159+i*.71),1.747-.0147*j,.018-.00035*j) for j in range(18)],L,7,1)
        for i in range(4):
            x=s*(.024+.023*i);y=-.092+.012*i;z=1.787-.009*i
            pts=[(x+.021*s*cos(j*.555),y+.004*j*.5,z+.019*sin(j*.555))for j in range(11)]
            cord(q,pts,.009,H,6,1)
    # Coronet of closed arches with alternating bosses.
    t=q.sub(.0,.026,1.821)
    cast(t,'Crown',[(0,0,0,.071,.07),(.013,0,0,.08,.073),(.046,0,0,.09,.083),
        (.086,0,0,.082,.075),(.106,0,0,.039,.039),(.114,0,0,.008,.008)],S,2,19)
    for z,r in[(.007,.078),(.026,.082),(.066,.093)]:oval(t,0.,0.,z,r,.94*r,.0044,H)
    for j in range(12):
        a=j*tau/12
        if not j%2:
            p=t.sub(a=a)
            sweep(p,'Arch',[(.083,0,.033,.008),(.092,0,.071,.009),(.071,0,.108,.008),(.05,0,.114,.007),(0.,0,.111,.006)],H,7,3)
        pebble(t,.092*cos(a),.088*sin(a),.064,.01,H)
        pebble(t,.084*cos(a),.077*sin(a),.027,.006,H,n=6)
    pebble(t,.0,.0,.122,.014,H)
    t.c(.0,.0,.142,.004,.028,L,'Cross',7)
    t.b(0,0,.146,.028,.009,.007,H,'Cross')
def corset(f):
    cast(f,'Bodice',[(.942,0,0,.179,.131),(1.039,0,0,.129,.096),(1.144,.0,-.014,.151,.108),
        (1.231,0,-.023,.173,.12),(1.302,0,-.031,.191,.142),(1.381,0,-.027,.212,.131),
        (1.432,0,-.007,.207,.105),(1.481,0,.0,.151,.092),(1.523,.0,-.016,.076,.067),
        (1.592,.01,-.021,.068,.061)],L,3,29)
    for i in range(3):
        z=1.119+i*.085;y=-.12-.027*i;w=.083+i*.024
        pts=[(w*j/8,y+.028*(j/8)**2,z+.014*(j/8)**2)for j in range(-8,9)]
        cord(f,pts,.012,S,7,1)
        for k,p in enumerate(pts[::2]):
            pebble(f,*p,.013 if k==4 else .0095,H,n=6)
    for j,(z,h,w,d)in enumerate([(1.508,.028,.083,.086),(1.506,.043,.087,.086),(1.495,.121,.167,.152)]):
        for i in range(21):
            a=i*pi/20
            pebble(f,w*cos(a),-.022-d*sin(a),z-h*sin(a),.0088,H if j<2 else L,n=6)
    for s in(-1,1):
        sweep(f,'Collar',[(.0,-.158,1.322,.019),(.089*s,-.149,1.346,.026),(.162*s,-.099,1.371,.031),
            (.183*s,-.029,1.469,.039),(.132*s,.036,1.504,.038),(.069*s,.073,1.529,.026)],H,9,3,.68,.116)
        for j in range(9):
            t=j/9;pebble(f,.163*s*t,-.175+.068*t*t,1.318+.045*t,.011 if j%2 else .014,L,n=6)
    for j in range(4):pebble(f,.009*(j%2),-.185,1.371-j*.021,.012,H,n=7)

def robes(f):
    # Contrapposto. A lifted hem opens over one shoe. Phase shifts down the
    # front create flutes which broaden and turn back as they meet the plinth.
    def warp(x,y,z,a,u,v):
        w=max(.006,.047-.034*z)
        t=.56*sin(z*3.8)+z*.931
        d=w*(.657*sin(8*a+t)+.412*sin(14*a+z*2.58)+.19*cos(19*a-t))
        h=(.012+.018*cos(7*a))*(max(0,1-z/.2))
        return x+d*u,y+d*v,z+h+.03*exp(-z*14)*max(.0,-v)
    cast(f,'Court dress',[(.002,.0,.018,.301,.258),(.024,.003,.017,.313,.266),(.061,.0,.015,.287,.258),
        (.125,-.006,.019,.27,.234),(.234,-.011,.017,.25,.223),(.413,-.02,.007,.229,.211),
        (.639,-.015,.004,.214,.193),(.827,.0,.001,.198,.169),(.96,.0,-.007,.174,.123),
        (1.028,.0,-.002,.123,.099)],L,3,72,warp)
    for s in(-1,1):
        g.sphere('Shoe',f.p(.091*s,-.227,.048),(.064,.149,.04),L,11,6)
        # Two distinct layers meet in a knot above the long pair of hanging cords.
        for j in range(3):
            sweep(f,'Bunched apron',[(.0,-.131,1.008-j*.012,.012),(.083*s,-.139,.997-j*.033,.016),
              (.146*s,-.116,.976-j*.049,.025),(.197*s,-.088,.943-j*.049,.022),(.213*s,.001,.891-j*.043,.018)],
              L if j%2 else H,8,3,.563)
        sweep(f,'Outer pleat',[(.0,-.121,1.003,.011),(.108*s,-.163,.881,.022),(.156*s,-.177,.628,.043),
              (.171*s,-.187,.332,.047),(.221*s,-.201,.084,.039),(.28*s,-.249,.024,.017)],L,9,4,.73)
        # Broad trailing mantle, with its own cast edge in deep relief.
        sweep(f,'Mantle',[(.126*s,.023,1.496,.058),(.195*s,.064,1.407,.081),(.209*s,.103,1.188,.094),
            (.237*s,.126,.908,.089),(.256*s,.154,.631,.108),(.264*s,.176,.36,.141),(.311*s,.192,.085,.161),(.357*s,.211,.041,.168)],
            S,18,3,.638,.143)
    # Draped mantle catches the elbow next to the baluster.
    sweep(f,'Falling mantle',[(-.159,.061,1.448,.039),(-.214,.083,1.327,.067),(-.296,.06,1.209,.083),
        (-.327,.016,1.104,.091),(-.361,-.016,1.013,.093),(-.418,-.047,.851,.061),(-.394,.037,.804,.043)],S,14,3,1.139,.161)
    for j in (0,1):
        cord(f,[(-.274,.07,1.259),(-.329,.027,1.167),(-.364-j*.03,-.074,1.081),(-.419,-.108,.913+j*.024),(-.41,-.106,.853)],.016,L)
    cast(f,'Train',[(.0,0,.226,.357,.223),(.055,0,.217,.342,.204),(.371,.0,.179,.288,.149),(.806,.0,.143,.206,.099),
       (1.257,.0,.071,.201,.079),(1.488,0,.058,.174,.04)],S,3,34,warp)
    for j,s in enumerate((1,-1)):
        x=.031*s
        cord(f,[(0.,-.137,1.011),(x,-.195,.694),(.037+x,-.221,.431),(.045+x,-.257,.274-j*.051)],.008,H)
        z=.266-j*.051;t=f.sub(.045+x,-.261,z)
        cast(t,'Tassel',[(-.108,0,0,.034,.028),(-.076,0,0,.022,.021),(-.053,0,0,.024,.024),(-.027,0,0,.016,.014),(0.,0.,0.,.029,.026),(.014,0,0,.011,.01)],H,2,9)
    for i in range(9):
        a=i*tau/9;pebble(f,.038*cos(a),-.146,1.019+.023*sin(a),.019,L,n=7)
def hands(f):
    # Left as seen from the garden. The original sceptre has been lost.
    sweep(f,'Silk sleeve',[(-.109,.0,1.407,.077),(-.211,.004,1.369,.094),(-.236,-.007,1.264,.084),
        (-.266,-.034,1.154,.083),(-.31,-.064,1.104,.093),(-.351,-.109,1.065,.093)],L,13,3,.976,.098)
    sweep(f,'Forearm',[(-.325,-.072,1.096,.058),(-.372,-.104,1.033,.055),(-.413,-.127,.988,.043),
        (-.458,-.148,.959,.031)],H,14,3)
    for j in range(3):
        q=f.sub(-.204-j*.044,0,-j*.037)
        sweep(q,'Turned cuff',[(-.035,.04,1.176,.024),(-.06,-.04,1.201,.045),(-.065,-.114,1.19,.038),
            (-.036,-.177,1.146,.024),(.008,-.124,1.108,.014)],L,9,3,.867)
    sweep(f,'Palm',[(-.452,-.147,.966,.032),(-.468,-.161,.948,.036),(-.498,-.179,.926,.037),(-.524,-.196,.912,.027)],H,12,2,.741)
    for j in range(4):
        y=-.219+.019*j;x=-.512+.005*j
        sweep(f,'Knuckles',[(x+.012,y,.918,.012),(x-.016,y-.004,.906,.011),(x-.031,y,.892,.009),
            (x-.049+.006*j,y-.003,.883+j*.006,.008),(x-.052+.006*j,y+.008,.873+j*.006,.006)],H if j%2 else L,6)
    sweep(f,'Thumb',[(-.472,-.181,.952,.016),(-.47,-.208,.936,.013),(-.49,-.231,.928,.012),(-.509,-.229,.93,.007)],L,7)
    sweep(f,'Left sleeve',[(.113,.0,1.424,.062),(.193,.0,1.377,.087),(.229,-.011,1.252,.076),
         (.246,-.037,1.119,.067),(.259,-.061,1.048,.071),(.271,-.064,.99,.077)],L,15,3,.934,.086)
    sweep(f,'Lower arm',[(.259,-.061,1.049,.057),(.275,-.092,.985,.048),(.279,-.117,.904,.036),(.29,-.112,.859,.033)],H,12,3)
    for j in range(3):
        t=f.sub(.245+j*.007,-.041-j*.008,1.097-j*.049)
        cast(t,'Lace cuff',[(-.034,0,0,.087,.084),(-.017,0,0,.093,.086),(.017,0,0,.062,.062),(.046,0,0,.05,.051)],L if j%2 else H,
             2,18,lambda x,y,z,a,u,v:(x,y,z+.014*sin(6*a+1.24*j)))
    sweep(f,'Palm',[(.289,-.114,.887,.028),(.292,-.127,.844,.037),(.287,-.131,.806,.036),(.272,-.132,.783,.027)],L,11,3,.811)
    for j in range(4):
        x=.255+j*.015
        sweep(f,'Finger',[(x,-.134,.811,.01),(x-.003,-.141,.776,.01),(x-.003,-.146,.743,.009),(x-.012,-.129,.724+j*.007,.007)],H if j%2 else L,7)
    sweep(f,'Thumb',[(.266,-.121,.853,.019),(.248,-.149,.838,.014),(.237,-.161,.81,.011),(.244,-.167,.789,.009)],H)
def column(f):
    # The twisted stone-like support is on the viewer's left. Its fluted drum
    # swells twice and carries a square, tasselled cushion with a piped seam.
    q=f.sub(-.347,-.024)
    def helical(x,y,z,a,u,v):
        h=.012*cos(12*a-22.51*z)+.0033*cos(24*a-45.02*z)
        return x+u*h,y+v*h,z
    cast(q,'Fluted baluster',[(.051,0,0,.124,.124),(.137,0,0,.137,.137),(.219,0,0,.152,.152),(.298,0,0,.141,.141),
          (.467,0,0,.1,.1),(.56,0,0,.084,.084),(.679,0,0,.111,.111),(.728,0,0,.122,.122)],L,5,64,helical)
    for z,Z,r,R in[(.0,.044,.167,.164),(.041,.078,.151,.131),(.078,.105,.145,.143),(.693,.713,.123,.126),(.71,.753,.144,.153),(.748,.772,.176,.179),(.769,.792,.167,.157)]:
        q.c(0,0,(z+Z)/2,r,Z-z,H if z>.5 else L,'Fillet',20,R)
    def corner(x,y,z,a,u,v):return (x*(1+.36*abs(v)),y*(1+.36*abs(u)),z+.014*abs(sin(2*a)))
    cast(q,'Cushion',[(.775,.0,.0,.145,.13),(.801,.0,.0,.177,.158),(.828,.0,.0,.177,.161),
         (.857,.0,.0,.161,.151),(.866,.0,.0,.114,.103)],L,2,26,corner)
    for z1 in(.804,.827):
        cord(q,[corner(.175*sin(a),.163*cos(a),z1,a,sin(a),cos(a)) for a in(j*tau/32 for j in range(33))],.007,H,6,1)
    for j in range(4):
        a=j*pi/2+pi/4;x=.171*cos(a);y=.168*sin(a)
        t=q.sub(x,y)
        cord(t,[(.0,.0,.823),(.044*cos(a),.041*sin(a),.787),(.048*cos(a),.057*sin(a),.764)],.008,H)
        cast(t.sub(.053*cos(a),.054*sin(a)),'Fringe',[(.707,0,0,.029,.026),(.732,0,0,.023,.023),(.754,0,0,.013,.014),(.767,0,0,.016,.016)],L,2,8)
def plinth(f):
    h=0.
    for w,t,m in [(1.334,.198,'figStone'),(1.302,.042,'figAsh'),(1.248,.057,'figStone'),(1.193,.043,'figStone'),(1.131,.038,'figStone'),
       (1.069,.041,'figStone'),(1.009,.958,'figStone'),(1.031,.044,'figStone'),(1.073,.038,'figStone'),(1.168,.064,'figStone'),(1.236,.042,'figStone'),
       (1.267,.063,'figStone'),(1.291,.046,'figStone'),(1.054,.137,'figAsh')]:
        f.b(0.,0.,h+.5*t,w,w,t,m,'Portland stone',r=.004)
        h+=t
    for i in range(4):
        t=f.sub(a=i*pi/2)
        for j in(-1,1):
            t.b(j*.449,-.509,.904,.091,.067,.959,'figStone','Edge',r=.003)
            t.b(j*.376,-.511,.904,.029,.051,.873,'figStone','Inset',r=.004)
        for z in(.467,1.339):t.b(.0,-.518,z,.789,.053,.049,'figStone','Inset',r=.004)
    t=f.sub(0.,-.517,1.124)
    t.b(0,0,0,.313,.023,.223,'figBronze','Plaque',r=.003)
    for k in(-1,1):
        for j in(-1,1):pebble(t,.14*k,-.017,.096*j,.0058,'figGilt',n=6)
    # Condensed paraphrase. The listed motto belonged to an earlier pedestal.
    for j,line in enumerate(('THE FIGURE WAS ONCE','KNOWN AS QUEEN ANNE','IT MAY COMMEMORATE','QUEEN CHARLOTTE','CONSORT OF GEORGE III','APRIL 1775')):
        t.text(line,.0,-.014,.0679-j*.0276,.0181,'figGilt',depth=.00031)
    return h
def build():
    g.group(K+'07 / Queen Square · carved pedestal')
    f=A.sub(15.214,-16.809,.086);z=plinth(f)
    g.group(K+'08 / Queen Square · lead figure')
    q=f.sub(.079,.0,z)
    robes(q);corset(q);hands(q);face(q);column(q)
    f.shot(979,'Queen Square • crown and cast folds',(-.967,-2.927,2.987),(.009,-.056,3.154),35)
def materials():
    import bpy,finishes
    for key in PALETTE:
        mat=bpy.data.materials.get(key)
        if not mat or not mat.node_tree:continue
        nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
        if not bs or nt.nodes.get('QS • patina'):continue
        metal=key not in ('figStone','figAsh')
        def make(k,label,x,y):
            a=nt.nodes.new('ShaderNode'+k);a.name=a.label=label;a.location=x,y;return a
        def bind(a,b):nt.links.new(a,b)
        v=make('NewGeometry','QS • patina',-1345,79)
        n=make('TexNoise','Carbonate bloom',-1081,211);bind(v.outputs['Position'],n.inputs[0]);n.inputs['Scale'].default_value=15.786 if metal else 8.595
        n.inputs['Detail'].default_value=4.312;n.inputs['Roughness'].default_value=.671
        col=finishes.rgb(PALETTE[key]);r=make('ValToRGB','Rain and oxidation',-813,304)
        for i,(t,d) in enumerate(((.237,.469),(.799,1.493))):
            e=r.color_ramp.elements[i];e.position=t;e.color=tuple(min(1,c*d)for c in col[:3])+(1.,)
        bind(n.outputs[0],r.inputs[0]);bind(r.outputs[0],bs.inputs['Base Color'])
        fine=make('TexNoise','Grain',-824,-166);bind(v.outputs['Position'],fine.inputs[0])
        fine.inputs['Scale'].default_value=212.;fine.inputs['Detail'].default_value=3.276
        b=make('Bump','Weathered face',-477,-111);bind(fine.outputs[0],b.inputs['Height'])
        b.inputs['Distance'].default_value=.000896;b.inputs['Strength'].default_value=.663
        bind(b.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.456 if metal else .787
        bs.inputs['Metallic'].default_value=.318 if metal else .021

