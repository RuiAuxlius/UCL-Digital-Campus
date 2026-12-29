"""UCL Student Centre. Study of Nicholas Hare's joinery and vertical circulation."""
from learn_parts import *
import student_science as sc, learn_case, learn_forum as forum
PALETTE=forum.PALETTE
apply_materials=forum.apply_materials
from student_science import G,M,L
F=Frame()
def layer(name):g.group(sc.S+name)

def prepare():
    forum.install()
    # Substitute only display primitives in the old atrium, clear the former
    # ridge roof and move Gordon Street's glazed door line inside the reveal.
    replace_during(sc,'student_ground',
        b=skip('Display cabinet','Display lining','Vitrine face','Display frame','Case deck','Museum label'),
        sign=skip('JEREMY BENTHAM'))
    def glazed(fn):
        def put(x,X,y,z,h,n,*args,**kw):
            if y>87.99 and z==G and kw.get('opening'):return
            return fn(x,X,y,z,h,n,*args,**kw)
        return put
    def stock(fn):
        def wall(name,x,y,X,Y,z,Z,*args):
            if name=='Pale brick return' and X<25:return
            if name=='Return wall' and abs((x+X)/2-46.704)<.002:return
            return fn(name,x,y,X,Y,z,Z,*args)
        return wall
    def bands(fn):
        def box(n,x,y,z,w,d,h,m='concreteFine',a=0,bevel=0):
            if n in ('Fascia','Weather mat'):return
            if n=='Ventilation panel':m='stBronze'
            if n=='Dado':return
            return fn(n,x,y,z,w,d,h,m,a,bevel)
        return box
    def fascia(fn):
        def sign(t,x,y,z,*args):
            if t=='STUDENT CENTRE' and y>85:return
            return fn(t,x,y,z,*args)
        return sign
    replace_during(sc,'student_shell',curtain=glazed,wall=stock,b=bands,sign=fascia)
    def top(fn):
        def put(x,X,y,z,h,n,*args,**kw):
            return fn(x,X,86.623 if abs(y-83.965)<.001 else y,z,h,n,*args,**kw)
        return put
    replace_during(sc,'student_upper',curtain=top,b=skip('Sawtooth hood'),rod=skip('Roof rafter','Ridge'),
                   plane=skip('North light','Gable light','Louvre'))
    # The architects' L1 counter, two front quiet study rooms on L2/L3 and L2 PC room
    # replace placeholder tables. Consume their original RNG stream so other legacy
    # libraries remain byte-for-byte deterministic on a shared build.
    def study(fn):
        def use(x,y,z,*a,**kw):
            if ((z==L[0] and 28<x<43 and y>78) or (z==L[1] and (y>78 or x<20 or (abs(x-26.444)<.04 and y>62))) or
                (z==L[2] and y>78) or (z==-3.72 and x>32) or (z==L[3] and x>31 and y>78)):
                ref=sc.ins
                try:
                    sc.ins=lambda *_,**__:None
                    fn(x,y,z,*a,**kw)
                finally:sc.ins=ref
            else:return fn(x,y,z,*a,**kw)
        return use
    def no_seminar(fn):
        def replaced(x,y,w,d,z,h,number):sc.study(x+w/2,y+d*.545,z,0)
        return replaced
    replace_during(sc,'student_upper',study=study,seminar=no_seminar)
    replace_during(sc,'student_below',study=study)
    # Match slender metal pickets, retaining every original opening.
    def baluster(fn):
        def rail(p,q,z,h=1.08,slat=False):
            if z<0:return fn(p,q,z,h,slat)
            x,y=p;X,Y=q;d=hypot(X-x,Y-y)
            if d<.1:return
            f=Frame(x,y,z,atan2(Y-y,X-x))
            if z==M:slat=False
            mat='stOak' if slat else 'stDark'
            f.b(d*.5,0,.042,d,.065,.057,mat,'Recessed heel')
            f.b(d*.5,0,h-.051,d+.006,.073,.046,mat,'Top rail')
            f.b(d*.5,0,h-.011,d+.008,.094,.046,'oakLight','Rounded oak capping',r=.012)
            n=ceil(d/(.113 if slat else .114))
            for k in range(n+1):
                f.b(k*d/n,0,h*.495,.042 if slat else .014,.117 if slat else .038,h-.093,mat,'Fin' if slat else 'Picket')
        return rail
    def stair_details(fn):
        def flight(x,w,y0,y1,z0,z1,n=21,gap=.87,solid=True,mat='terrazzo',central=False):
            if central and z0==G and z1==M and abs(x-36.23)<.01:return forum.axis()
            return fn(x,w,y0,y1,z0,z1,n,gap,solid,mat,False)
        return flight
    def curved(fn):
        def b(n,x,y,z,w,d,h,m='concreteFine',a=0,bevel=0):
            if n not in ('Shaped seat','Ply back') or not (g.PROTO or '').startswith('SC • chair '):
                return fn(n,x,y,z,w,d,h,m,a,bevel)
            f=Frame()
            def power(u):return (1 if u>=0 else -1)*abs(u)**.345
            if n=='Shaped seat':
                rows=[(.425,0,0,.194,.191),(.43,0,0,.221,.212),(.444,0,0,.229,.221),(.463,0,0,.221,.219),(.471,0,0,.192,.189)]
                def warp(i,t,x,y,z):
                    s,c=power(sin(t)),power(cos(t));w,d=rows[i][3:]
                    return s*w,-c*d,z+.021*s*s-.009*c**4
                loft(f,'Moulded seat',m,rows,20,warp)
                for s in(-1,1):
                    f.rod((-.159,.126*s,.42),(.159,.126*s,.42),.011,'stSteel','Stretcher',6)
                    f.b(.161*s,0,.425,.049,.296,.034,'stTrim','Bracket')
            else:
                rows=[(.577,0,0,.166,.012),(.589,0,0,.198,.024),(.613,0,0,.209,.027),(.76,0,0,.224,.026),(.799,0,0,.216,.024),(.823,0,0,.189,.023),(.83,0,0,.158,.014)]
                def warp(i,t,x,y,z):
                    s,c=power(sin(t)),power(cos(t));w,d=rows[i][3:]
                    return s*w,-.213-.186*(z-.703)+.029*s*s-c*d,z
                loft(f,'Curved shell',m,rows,20,warp)
                for s in(-1,1):
                    for z in(.639,.735):
                        v=-.207-.186*(z-.703)
                        f.rod((s*.178,v-.048,z),(s*.178,v-.011,z),.011,'stSteel','Seat fixing',7)
        return b
    replace_during(sc,'furniture',b=curved)
    for name in ('student_ground','student_upper','student_below'):
        replace_during(sc,name,guard=baluster,flight=stair_details)

def street():
    layer('Gordon Street / Deep reveals and vent panels')
    f=Frame(35.182,88.391,G,pi)
    for side in (-1,1):
        x=side*3.131
        f.b(x,.913,3.326,.124,1.834,6.652,'pale','Stone return')
        for k in range(1,9):f.b(x-side*.063,.87,k*.735,.006,1.742,.009,'stGrout','Course joint')
        f.b(x+side*.304,.066,3.376,.621,.157,6.753,'pale','Flanking pier')
        f.b(x-side*.052,.056,3.373,.036,.173,6.746,'trim','Quirk')
    f.b(0,.809,6.669,6.203,1.642,.129,'pale','Entrance soffit')
    f.b(0,.861,3.572,6.239,1.767,.113,'stShadow','Recessed canopy')
    for j in range(18):
        f.b(0,.068+j*.086,3.505,6.18,.056,.024,'stOak','Timber soffit')
    f.b(0,.065,3.601,6.173,.184,.237,'stTrim','Projecting fascia')
    f.text('UCL Student Centre',0,-.033,3.599,.153,'stSnow')
    for x in (-2.283,-1.144,0,1.144,2.283):
        f.c(x,.771,3.48,.078,.019,'opalWarm','Recessed light',12)
    f.curtain(0,1.571,6.194,3.623,6.685,4,'stBronze',name='High level glass',th=.068)
    for s in (-1,1):
        f.curtain(s*2.269,1.562,1.656,.024,3.502,1,'stBronze',name='Side screen')
        f.b(s*1.418,1.574,1.743,.082,.206,3.492,'stTrim','Sliding jamb')
        f.b(s*2.003,1.348,1.672,1.398,.021,3.281,'clearPane','Retracted leaf')
        for x in (1.304,2.7):f.b(x*s,1.349,1.671,.051,.088,3.275,'stSteel','Door leaf')
        for z in (.087,3.26):f.b(s*2.006,1.35,z,1.453,.088,.098,'stTrim','Door rail')
        f.c(s*1.385,1.271,1.208,.014,.895,'brushedMetal','Pull',9)
        for h in (1.587,.782):f.rod((s*1.385,1.271,h),(s*1.385,1.345,h),.012,'brushedMetal','Standoff')
        for y in (1.33,1.579):
            for z in (1.083,1.431):
                for i in range(10):f.b((1.436+.127*i)*s,y,z,.045,.003,.045,'stIvory','Etched manifestation')
        f.b(3.053*s,.87,1.527,.018,.58,.81,'stInk','Door inscription')
        p=f.sub(s*3.032,.87,1.527,-s*pi/2)
        p.text('UCL',0,0,.266,.132,'stSnow')
        for i,t in enumerate(('Student','Centre','Gordon Street')):p.text(t,0,0,.017-i*.118,.084 if i<2 else .045,'stSnow')
    f.b(0,1.435,3.393,6.112,.403,.183,'stTrim','Door track')
    f.b(0,1.431,.009,3.36,.134,.018,'stPewter','Shoe')
    f.b(0,2.813,.009,4.31,2.564,.019,'stCord','Entrance mat')
    for k in range(78):f.b(0,1.564+k*.032,.0186,4.303,.007,.003,'stSteel','Scraper')
    f.light('Entrance reveal',(0,.81,3.45),116,4.74,.81)
    # Narrow stair slot in the return bay beside the tripartite street elevation.
    for x,X in ((21.581,22.533),(23.861,24.987)):
        F.b((x+X)*.5,88.079,9.631,X-x,.533,19.215,'greybrick','Light brick return')
    for lo,hi in zip((G,3.296,*L[:3]),(3.296,*L[:4])):
        h=hi-lo-.868
        F.b(23.196,88.079,lo+.307,1.329,.531,.614,'greybrick','Spandrel')
        F.b(23.196,88.079,hi-.123,1.329,.531,.25,'greybrick','Lintel')
        F.curtain(23.196,87.923,1.339,lo+.611,hi-.239,1,'stTrim',name='Vertical slot')
        F.b(23.196,88.112,lo+.608,1.383,.569,.067,'stBronze','Sill')
    F.b(23.196,88.08,19.011,1.338,.531,.456,'greybrick','Parapet')
    for j in range(3):
        x=28.382+6.8*j
        if j!=1:F.b(x,88.151,.187,6.397,.352,.278,'pale','Stone stool')
        for k in range(3):
            z=L[k];h=L[k+1]-z
            for i in range(4):
                u=x+(i-1.5)*1.563
                for s in (-1,1):F.b(u-.589+s*.144,88.198,z+h*.46,.017,.078,h-.625,'stSteel','Vent flange')
                for l in range(12):F.b(u-.589,88.195,z+.505+l*.203,.227,.017,.021,'stShadow','Trickle slot')
                F.b(u+.044,88.008,z+.236,.963,.145,.124,'stTrim','Bottom rebate')
    for x in (24.982,31.782,38.582,45.382):
        for k in range(1,25):
            F.b(x,88.399,k*.757,.523,.011,.004,'stPutty','Bed line')
    # Dark ventilation slot at the service passage.
    F.b(46.205,88.376,2.92,.837,.08,5.84,'stShadow','Vent')
    for j in range(9):F.b(45.836+j*.094,88.427,2.933,.044,.103,5.827,'stBronze','Louvre')

def roof():
    layer('Roof / Clerestory, light beams and folded eaves')
    z=22.37
    for i in range(6):
        p=32.1+12.08*i/5
        F.b(p,69.6,z-.251,.202,9.13,.526,'concreteFine','Deep rooflight beam')
        F.b(p,69.6,z+.061,.133,9.134,.194,'stTrim','Aluminium shoe')
        if i<5:
            for j in range(4):
                F.b(p+1.208,65.1+(j+.5)*2.25,z+.121,2.392,2.24,.029,'clearPane','Rooflight panel')
    for j in range(5):
        F.b(38.14,65.1+j*2.25,z+.141,12.25,.094,.145,'stTrim','Roof glazing bar')
    for side in (-1,1):
        y=69.60+4.61*side
        F.b(38.14,y,z-.17,12.267,.219,.531,'concreteFine','Trimmer')
        F.b(38.14,y,z-.431,11.975,.123,.018,'opalWarm','Concealed edge')
        x=38.14+6.127*side
        F.b(x,69.60,z-.225,.187,9.172,.504,'concreteFine','Trimmer')
    F.b(34.136,85.286,22.233,24.942,2.608,.274,'concreteFine','Roof return')
    for x in (21.802,46.488):F.b(x,85.301,20.474,.253,2.683,3.37,'greybrick','Pavilion return')
    F.b(34.132,86.736,22.229,24.937,.343,.373,'stTrim','Fascia')
    for j in range(7):
        x=23.414+j*3.206
        for s in (-1,1):
            F.bar((x+s*1.584,84.366,22.365),(x,84.366,23.618),4.727,.101,'lead','Folded vent cover')
        for y in (82.061,86.679):
            F.section([(x-1.57,22.36),(x+1.57,22.36),(x,23.587)],y-.027,y+.027,'stDark','Closed louvre')
            for k in range(12):
                w=3.133*(1-(k+.62)/12)
                F.b(x,y+.036,22.388+k*.102,w,.071,.036,'stTrim','Metal louvre')
        # Folded end caps finish directly above the glazed clerestory.
        F.b(x,84.322,22.302,3.19,4.617,.142,'stTrim','Pitched canopy deck')



def stairs():
    layer('Forum / Handrails, nosings, soffits and integrated lighting')
    for k in range(1,5):
        x=42.923 if k%2 else 33.327;w=2.264;y=65.1 if k%2 else 74.1;Y=139.2-y
        z=M if k==1 else L[k-2];Z=L[k-1];n=24;gap=1.112
        d=1 if Y>y else -1
        rise=(Z-z)/n;run=(9-gap)/n
        ps=[(y,z),(y+d*run*n*.5,z+(Z-z)/2),(y+d*(run*n*.5+gap),z+(Z-z)/2),(Y,Z)]
        for s in (-1,1):
            u=x+s*(w/2-.047)
            for (v,h),(V,H) in zip(ps,ps[1:]):
                F.bar((u,v,h+1.075),(u,V,H+1.075),.154,.023,'stIvory','Cast coping')
                F.bar((u-s*.087,v,h+.918),(u-s*.087,V,H+.918),.023,.022,'opalWarm','Continuous side illumination')
                F.bar((u+s*.076,v,h-.121),(u+s*.076,V,H-.121),.018,.037,'stBronze','Underflight shadow line')
                for j in range(3):
                    p=(j+.37)/3
                    for o in (.126,.854):
                        F.rod((u+s*.069,v+(V-v)*p,h+p*(H-h)+o),(u+s*.073,v+(V-v)*p,h+p*(H-h)+o),.013,'stPutty','Tie hole',7)
            for v,h in ((y,z),(Y,Z)):
                F.rod((u-s*.164,v,h+.963),(u-s*.074,v,h+.963),.038,'oakMid','Returned handrail',10)
        for i in range(n):
            v=y+d*(run*i+(gap if i>=n/2 else 0));h=z+(i+1)*rise
            F.b(x,v+d*.034,h+.0068,w-.165,.035,.004,'stFlint','Contrasting inset')
            F.b(x,v+d*.5*run,h+.001,.003,run-.008,.002,'stGrout','Stone joint')
        for (v,h),(V,H) in zip(ps,ps[1:]):
            F.bar((x,v,h-.186),(x,V,H-.186),w-.19,.021,'stWarm','Folded soffit')
            for j in range(4 if h!=H else 1):
                a=j*.25;F.b(x,v+(V-v)*a,h+(H-h)*a-.199,w-.195,.021,.023,'stSteel','Cassette joint')
    # Alternate direct and borrowed light up the stacked flights.
    for k in range(1,5):
        z=L[k-1]
        F.light('Open stair daylight',(37.69,69.635,z+2.694),445 if k<4 else 316,6.531,6.041,None,(.893,.946,1))
        x=33.327 if k%2==0 else 42.923;y=74.1 if k%2 else 65.1
        F.light('Stair downlight',(x+.32,69.61,z+.91),197,1.821,3.387,(x,69.61,z-1.983))
        for l in (-1,1):
            v=69.6+l*4.592
            F.b(38.14,v,z-.276,11.889,.123,.062,'stBronze','Shadow gap')
            F.b(38.14,v,z-.313,11.828,.041,.019,'opalWarm','Grazing light')
    F.light('Illuminated steps',(36.152,69.287,5.125),172,3.246,7.83)
    # A fire-rated lining and cross-beam at the lower edge of the stair.
    for x in (31.678,44.48):
        for y in (64.698,74.528):
            for k in range(11):
                for side in (-1,1):
                    F.rod((x+side*.226,y+.112,.578+1.629*k),(x+side*.231,y+.112,.578+1.629*k),.017,'stPutty','Formwork tie',8)
                    F.rod((x+.108,y+side*.228,.578+1.629*k),(x+.108,y+side*.234,.578+1.629*k),.017,'stPutty','Formwork tie',8)

def views():
    for i,n,e,t,l in [
        (900,'Recessed entrance',(31.095,95.463,1.72),(35.976,87.86,2.89),23),
        (901,'Museum cabinet in the forum',(41.258,80.972,1.491),(44.546,80.101,1.051),27),
        (902,'Reading steps across the forum',(37.562,78.896,1.622),(34.31,68.45,2.944),22),
        (903,'Across the atrium',(39.571,63.38,8.863),(37.442,73.516,10.642),19),
        (904,'Roof lantern from the gallery',(35.449,75.537,15.979),(39.411,67.538,20.635),19),
        (905,'Sightline to the terrace',(36.513,60.176,20.362),(29.361,57.505,19.847),23),
    ]:F.shot(i,'Student Centre | '+n,e,t,l)
def build():
    learn_case.install(Frame(44.611,80.165,G,-pi/2))
    sc.orient()
    street();roof();stairs();rooms();forum.build();tours()
    views()


def kit():
    f=Frame()
    # Linked furniture islands. Handful of master objects, a few centimetres'
    # variation in chair positions and in the notebooks on each side of a bench.
    for k in range(3):
        with g.prototype('Study | shared station '+str(k)):
            f.place('SC • desk ivory'if k==1 else 'SC • desk oak',0,0)
            if k!=2:
                f.b(0,0,1.033,3.114,.055,.445,'stTeal' if k==0 else 'stCord','Felt screen',r=.016)
                for x in (-1.466,0,1.466):
                    f.b(x,0,.831,.048,.097,.126,'stSteel','Clamp')
            for s in (-1,1):
                for t in (-1,1):
                    d=f.sub(s*.794,t*.979,.766,pi if t>0 else 0)
                    f.place('SC • chair '+('charcoal' if k==1 else 'teal'),s*.794,t*(.989+.023*s*t),0,d.a+.041*s*t)
                    x=s*.794
                    if k==1:
                        f.place('SC • terminal',x,t*.199,.767,d.a)
                        for a in range(4):
                            for b in range(13):d.b((b-6)*.022,.383+.022*a,.02,.019,.018,.008,'stPewter','Key cap')
                        filament(d,[(.353,.401,.011),(.367,.532,.008),(.334,.598,.01),(.105,.704,.012),(.049,.777,.024)],.0036,'stCord','Mouse cable',5)
                    elif k==0:
                        f.place('SC • task light',x+s*.455,t*.128,.767,0 if s<0 else pi)
                        f.place('SC • study kit'if s*t<0 else 'SC • laptop',x,t*.428,.767,d.a+.036)
                        if s*t>0:
                            d.c(.48,.425,.015,.048,.024,'stSteel','Bottle base')
                            d.c(.48,.425,.126,.043,.203,'stAqua','Flask')
                            d.c(.48,.425,.238,.041,.037,'brushedMetal','Cap',10,.034)
                            d.c(.48,.425,.267,.031,.021,'stSteel','Sipper')
                    elif t>0:f.place('SC • study kit',x,t*.428,.767,d.a+.131)
            if k==0:
                for x in (-.783,.783):
                    for y in (-.119,.119):
                        f.b(x,y,.768,.185,.084,.018,'stShadow','Recessed power socket')
                        for u in (-.055,.055):f.b(x+u,y,.779,.046,.026,.009,'stIvory','Charging point')
    for k,mat in enumerate(('stBurgundy','stMoss','stPine')):
        with g.prototype('Study | conversation '+str(k)):
            for s in (-1,1):
                d=f.sub(0,s*.947,0,0 if s>0 else pi)
                for j in (-1,1):
                    for t in (-1,1):d.c(j*.831,t*.235,.09,.017,.18,'stTrim','Foot',6)
                    d.b(j*.913,0,.548,.117,.748,.806,mat,'Side',r=.039)
                    d.b(j*.417,-.026,.423,.818,.608,.153,mat,'Seat',r=.052)
                    d.b(j*.417,.251,.662,.823,.146,.374,mat,'Lumbar cushion',r=.054)
                    for a in (-1,1):
                        d.rod((j*.417+a*.214,.171,.679),(j*.417+a*.214,.18,.679),.017,mat,'Tuft',10)
                d.b(0,.301,.809,1.825,.139,1.311,mat,'High back',r=.063)
                d.b(0,-.004,.287,1.77,.707,.227,mat,'Box seat',r=.036)
                d.b(0,-.341,.437,1.685,.016,.013,'stCord','Piping')
                d.b(0,-.281,.134,1.416,.051,.096,'stSteel','Charging bar')
            f.place('SC • cafe table',0,0)
            f.place('SC • laptop',-.124,-.127,.745,.161)
    for k,m in enumerate(('stBurgundy','stTeal')):
        with g.prototype('Study | carrel '+str(k)):
            f.b(0,.679,1.162,2.382,.134,2.312,m,'Acoustic back')
            f.b(0,0,2.285,2.407,1.457,.082,'oakLight','Header')
            for s in (-1,1):f.b(s*1.151,0,1.138,.102,1.457,2.266,'oakLight','Lining')
            for i in range(19):f.b(-1.062+i*.118,0,2.232,.081,1.429,.046,'stOak','Soffit fin')
            for x in (-.541,.541):
                f.c(x,.122,2.195,.232,.074,'stSnow','Circular luminaire',20)
                f.c(x,.122,2.151,.216,.011,'opalWarm','Diffuser',20)
            f.b(0,.226,.737,2.229,.772,.059,'stIvory','Work surface')
            f.b(0,.583,1.114,.563,.064,.139,'stDark','Socket')
            for s in (-1,1):f.place('SC • chair charcoal',s*.507,-.453,0,s*.057)
            f.place('SC • study kit',-.525,.279,.768,.18);f.place('SC • laptop',.52,.177,.768,-.18)

def rooms():
    # All helpers below use the native Gordon St frame. Reset before returning.
    kit()
    layer('Ground / Entrance passage, display alcove and lounge')
    f=Frame(46.704,72,G,pi/2)
    for x,X in ((0,3.416),(3.416,8.016),(8.016,12.339),(12.339,15.918)):
        f.curtain((x+X)/2,.01,X-x,.663,6.774,3,'stTrim',mid=M-G,name='Undercroft screen')
        f.b((x+X)/2,0,.331,X-x,.217,.666,'concreteFine','Low screen wall')
        f.b((x+X)/2,0,.672,X-x,.264,.047,'oakLight','Capping board')
        f.b((x+X)/2,.061,6.918,X-x,.216,.33,'concreteFine','Transom')
        f.b(x,.023,3.445,.128,.282,6.892,'stTrim','Mullion')
    for y in (77.685,81.322,84.425):
        F.place('SC • planter',45.926,y,G,1.293)
    for y in (65.927,69.312,71.966):F.place('Study | conversation 2',40.8,y,G,pi*.5)
    F.b(39.051,69.011,G+.769,.094,7.761,1.525,'concreteFine','Seating screen')
    F.b(39.051,69.011,G+1.544,.153,7.774,.044,'oakLight','Ledge')
    for y in (65.927,69.312,71.966):
        F.light('Gallery seating',(40.693,y,G+2.623),97,1.233,1.315)
    for x,y,a in ((45.937,60.594,-pi*.5),(45.937,63.178,-pi*.5),(45.937,66.172,-pi*.5),(45.937,68.777,-pi*.5)):
        F.place('Study | carrel 0',x,y,G,a)
    F.light('Study alcoves',(44.878,63.447,2.55),221,2.743,5.577)
    for x in (23.594,25.836,28.122,30.289):
        F.b(x,76.372,1.464,2.215,.099,2.831,'stOak','Reception backing')
    layer('Level 1 / Student Support and Wellbeing Services')
    a=F.sub(36.151,79.236,L[0])
    a.b(0,2.254,1.624,9.52,.224,3.277,'stOak','Veneer wall')
    for i in range(20):
        a.b((i-9.5)*.466,2.133,1.621,.459,.087,3.245,'oakLight' if i%4==1 else 'stOak','Flush panel')
    a.b(0,2.077,1.991,7.939,.079,1.022,'stTeal','Wayfinding')
    a.text('Student Support and Wellbeing Services',0,2.032,2.073,.308,'stSnow')
    a.text('H E L P D E S K',0,2.031,1.744,.138,'stPaper')
    for s in (-1,1):
        b=a.sub(s*2.943,0)
        b.b(0,0,.494,2.984,.855,.934,'stOak','Service counter')
        for i in range(33):b.b((i-16)*.088,-.446,.493,.06,.069,.852,'oakLight','Flute')
        b.b(0,0,.984,3.023,.918,.067,'stSalt','Counter top',r=.012)
        for x in (-.734,.734):
            b.place('SC • terminal',x,0,1.02,pi)
            b.place('SC • chair charcoal',x,.925,0,pi)
            b.b(x,-.353,1.099,.232,.028,.171,'stTeal','Counter number')
            b.text(str(1+int(s>0)*2+int(x>0)),x,-.37,1.101,.106,'stSnow')
    a.b(0,0,.411,2.919,.826,.784,'stOak','Lowered desk')
    a.b(0,-.081,.812,2.936,1.014,.059,'stSalt','Countertop')
    a.place('SC • terminal',-.349,.046,.843,pi)
    a.place('SC • chair charcoal',-.349,.925,0,pi)
    a.b(0,-.49,.576,1.463,.021,.262,'stTeal','Desk sign')
    a.text('Student Centre',0,-.506,.578,.157,'stSnow')
    a.light('Helpdesk',(0,-.679,2.893),297,6.571,1.916)
    for x in (31.391,34.753,38.01,41.356):F.place('Study | shared station 1',x,84.945,L[0])
    # The long north-facing rooms have two parallel rows, with a circulation
    # strip at centre. Unenclosed bays are deliberate entrance gaps.
    for k,z in enumerate((L[1],L[2])):
        code='2.07'if not k else '3.03'
        layer('Level '+str(k+2)+' / '+code+' · quiet worktables')
        for x,X in ((21.963,29.655),(31.693,42.453),(44.556,55.294)):
            F.curtain((x+X)/2,78.583,X-x,z+.082,z+3.45,round((X-x)/1.482),'stTrim',name='Acoustic partition',th=.041)
            F.b((x+X)/2,78.582,z+1.231,X-x,.031,.067,'stSalt','Frit')
            F.b((x+X)/2,78.582,z+.042,X-x,.128,.084,'stOak','Skirting')
        for x in (30.674,43.505):
            F.sub(x,78.583,z).glazeddoor(1.849,2.546,'stBronze')
            F.b(x,78.581,z+3.06,2.045,.16,.909,'stOak','Header')
            F.b(x,78.487,z+2.927,1.716,.064,.417,'stTeal','Room label')
            F.text(code+'   Quiet Study',x,78.45,z+2.916,.171,'stSnow')
        for j,x in enumerate((24.38,27.719,33.682,37.014,40.347,46.162,49.535,52.921)):
            for y in (80.562,85.212):
                if (not k and x>49 and y>84) or (j==0 and y<81):continue
                F.place('Study | shared station '+str(int(k==1 and j>0)),x,y,z,pi if j%2 else 0)
        F.b(55.408,82.711,z+1.744,.117,8.017,3.451,'stOak','Timber lining')
        F.b(55.328,82.711,z+1.965,.06,3.786,.768,'stTeal','Quiet study sign')
        F.text('Quiet study',55.29,82.71,z+2.034,.309,'stSnow',-pi/2)
        F.text('Please keep voices low',55.29,82.71,z+1.767,.119,'stSnow',-pi/2)
        for x in (26.118,37.344,48.661):
            F.light('Quiet study worklight',(x,82.951,z+2.992),255,7.775,5.036)
        if not k:
            for x in (26.241,33.481,39.801):sc.raft(x,82.901,z+3.349,5.767,7.45)
        for x in (25.2,32.633,36.558,43.799,50.342):
            F.b(x,87.764 if x<47 else 86.75,z+.511,4.127,.089,.973,'stWarm','Perimeter duct')
    layer('Level 2 / Computing room 2.04 and small project rooms')
    z=L[1]
    for y in (59.641,63.19,68.436):F.place('Study | shared station 1',16.968,y,z)
    F.b(14.479,63.636,z+1.785,.169,16.091,3.555,'concreteFine','Inside face')
    F.b(16.843,71.674,z+1.78,5.088,.097,3.542,'stOak','End grain backing')
    for j in range(42):F.b(14.523+j*.111,71.566,z+1.783,.061,.103,3.529,'oakLight','Rib')
    F.b(18.06,71.465,z+1.852,2.114,.069,.771,'stTeal','Identity panel')
    F.text('2.04',18.061,71.412,z+1.971,.271,'stSnow')
    F.text('Computer study',18.061,71.412,z+1.721,.177,'stSnow')
    for j in range(3):
        a=F.sub(14.685,62.586+1.906*j,z+1.382,pi/2)
        a.b(0,0,0,1.289,.033,1.022,'stOak','Illustration frame')
        a.b(0,-.023,0,1.247,.019,.977,'stIvory','Mount')
        a.b(0,-.036,0,1.092,.012,.827,('stTeal','stPine','stBurgundy')[j],'Print')
        for k in range(15):
            t=k*pi/14
            a.bar((-.484,-.047,.33*cos(t)),(.492,-.047,.317*sin(j+t)),.008,.009,'stSnow','Line')
            a.rod((-.481+.061*k,-.057,.116*sin(t*3)),(-.481+.061*k,-.061,.116*sin(t*3)),.013,'stOcher','Points',7)
    F.place('SC • planter',15.248,70.59,z)
    F.b(14.613,63.843,z+.113,.13,15.588,.2,'stSteel','Low power rail')
    for k in range(8):
        F.b(14.61,56.867+k*1.906,z+1.313,.11,1.833,1.989,'stFibre'if k%3 else 'stLinen','Fabric panel')
    sc.partition(19.269,55.799,19.269,71.723,z,3.51,'clearPane',[(9.124,10.961)])
    F.b(19.349,64.045,z+1.652,.073,1.374,.381,'stTeal','Identity panel')
    F.text('2.04   PC Study',19.393,64.045,z+1.649,.126,'stSnow',pi/2)
    F.light('PC suite',(17.33,65.296,z+2.94),257,3.599,8.937)
    # Four-person glazed group rooms on the flank of the gallery.
    for y,number in ((65.727,'2.02'),(70.121,'2.03')):
        f=Frame(28.471,y,z,-pi/2)
        for s in (-1,1):f.b(2.151*s,-.094,1.763,.092,3.341,3.526,'stOak','Acoustic lining')
        f.b(0,-1.728,1.763,4.394,.149,3.526,'stIvory','Rear lining')
        for x in (-1.448,1.448):
            f.curtain(x,1.633,1.365,.013,3.485,1,'stTrim')
            f.b(x,1.641,1.142,1.318,.041,.113,'stIvory','Frit band')
        f.b(0,1.637,2.916,1.578,.147,1.168,'stOak','Head')
        f.b(1.496,1.707,1.657,.789,.083,.34,'stTeal','Room ID')
        f.text(number,1.496,1.754,1.663,.165,'stSnow',pi)
        f.place('Study | shared station 2',0,0)
        f.b(0,-1.624,1.674,2.351,.067,1.356,'stSnow','Dry erase board')
        f.b(0,-1.556,1.734,1.392,.069,.811,'stShadow','Monitor')
        f.b(0,-1.519,1.734,1.306,.013,.759,'screenBlue','Presentation')
        f.b(0,.079,3.235,2.61,.116,.063,'opalGlow','Linear diffuser')
        f.light('Group study',(0,.041,3.151),191,2.814,1.903)
    layer('Level 3 / Café · counter equipment and display')
    z=L[2]
    f=Frame(31.236,60.933,z)
    f.b(0,0,1.135,1.632,.447,.033,'stSteel','Bakery case')
    for s in (-1,1):
        f.b(s*.797,0,1.357,.014,.444,.428,'clearPane','Sides')
        f.b(0,s*.22,1.357,1.605,.014,.428,'clearPane','Front')
        for t in (-1,1):f.b(.798*s,t*.224,1.357,.018,.018,.433,'stSteel','Glass shoe')
    for h in (1.344,1.566):f.b(0,0,h,1.62,.471,.011,'clearPane','Shelf')
    for h in (1.158,1.354):
        for j in range(5):
            x=(j-2)*.295
            f.b(x,0,h,.265,.296,.014,'stSalt','Plate')
            for t in (-1,1):
                f.bulb(x+t*.058,-.02,h+.045,(.055,.081,.044),'stReed','Pastry',7)
        f.b(0,-.228,h-.016,1.628,.027,.037,'stSteel','Frame')
    for j in range(9):
        f.b(-.707+j*.185,-.248,1.268,.165,.012,.046,'stPaper','Label')
    for x in (32.364,36.777,41.378,45.481):
        F.c(x,56.477,z+.63,.032,1.232,'stBronze','Counter post')
    F.b(38.751,56.447,z+1.052,14.113,.594,.084,'oakLight','Window counter')
    for j in range(10):
        x=32.718+j*1.34
        F.c(x,57.144,z+.366,.034,.714,'stDark','Stool leg')
        F.c(x,57.144,z+.727,.197,.077,'stMoss','Seat',15)
        F.c(x,57.144,z+.018,.191,.032,'stSteel','Foot',11)
        if j%3==1:F.place('SC • laptop',x,56.493,z+1.095,pi)
    sc.raft(24.721,58.516,z+3.235,3.115,3.99)
    layer('Level 4 / Social study and terrace')
    z=L[3]
    for i,x in enumerate((32.977,36.089,39.164,42.307,45.323)):
        F.place('Study | conversation '+str(1+i%2),x,79.75,z)
    for x in (34.641,40.507,43.931):
        F.place('SC • planter',x,82.656,z)
    for x in (30.556,37.693,43.806):
        F.place('Study | shared station 2',x,84.97,z)
        F.light('Window table',(x,84.95,z+2.858),142,3.116,1.254)
    F.b(46.349,76.835,z+1.592,.047,5.862,3.185,'stOak','Reeded wall')
    for i in range(65):F.b(46.296,73.983+.089*i,z+1.592,.073,.041,3.185,'oakLight','Acoustic fin')
    F.b(46.236,77.022,z+1.575,.089,2.873,.743,'stTeal','Sign')
    F.text('4   Social study',46.184,77.022,z+1.575,.322,'stSnow',-pi/2)
    F.place('SC • planter',45.751,75.476,z)
    F.light('Social room',(41.092,76.89,z+2.898),261,5.973,1.831)
    for y in (57.117,59.148):
        for x in (22.529,26.816,31.321,38.253,42.575):
            F.b(x,y,z+.232,1.897,.483,.441,'concreteFine','Terrace bench')
            for j in range(4):F.b(x,y+(j-1.5)*.112,z+.468,1.959,.103,.034,'oakLight','Bench slat')
    for i in range(35):F.b(14.897+i*.911,58.108,z+.002,.005,4.694,.004,'stGrout','Paver joint')
    for i in range(6):F.b(30.813,55.991+i*.856,z+.002,32.349,.005,.004,'stGrout','Paver joint')
    layer('Basement / B1.01 study and B2 contemplation')
    z=-3.72
    for i,x in enumerate((35.094,39.493,44.051)):
        for j,y in enumerate((62.624,67.013,71.793,78.126,82.702)):
            F.place('Study | shared station '+str(int((i+j)%3!=0)),x,y,z)
    sc.partition(32.674,59.934,32.674,85.907,z,3.464,'clearPane',[(3.488,5.337),(14.513,16.568)])
    F.b(32.572,66.156,z+1.497,.082,1.736,.593,'stTeal','Room sign')
    F.text('B1.01',32.526,66.156,z+1.58,.214,'stSnow',-pi/2)
    F.text('Study space',32.526,66.156,z+1.387,.129,'stSnow',-pi/2)
    for k in (0,1,2,3):F.place('Study | carrel '+str(k%2),22.837,61.591+2.682*k,z,pi/2)
    for y in (63.638,70.389,78.713,83.521):
        F.light('B1 worklight',(39.477,y,z+2.949),246,8.984,4.211)
    for i in range(13):
        y=61.366+i*1.904
        F.b(46.22,y,z+1.515,.09,1.882,3.03,'stFibre' if i%3 else 'stTeal','Absorber')
        F.b(46.164,y,z+.167,.023,1.888,.163,'stSteel','Dado')
    for x in (34.663,40.02,44.473):
        F.b(x,85.859,z+1.748,3.729,.107,1.53,'stTeal','Perforated wall')
        for i in range(25):F.b(x-1.811+i*.151,85.788,z+1.749,.052,.074,1.393,'stOak','Battens')
    z=-7.41
    for u in range(3):
        F.place('Study | carrel 1',22.798,62.083+u*3.311,z,pi/2)
    for x in (35.169,39.419,43.728):
        F.b(x,65.208,z+3.182,3.838,6.217,.071,'stCord','Acoustic raft')
        for j in range(28):F.b(x+(j-13.5)*.134,65.208,z+3.11,.072,6.144,.126,'stOak','Acoustic batten')
    for y in (60.837,69.289):
        F.b(39.48,y,z+3.013,12.363,.069,.037,'opalWarm','Indirect light')
    F.b(40.281,75.034,z+1.713,2.573,.061,.414,'stTeal','Room plate')
    F.text('Quiet Contemplation',40.321,75.069,z+1.714,.18,'stSnow',pi)

def tours():
    for i,name,eye,aim,mm in (
        (906,'Support and Wellbeing',(32.117,76.281,L[0]+1.576),(36.323,79.903,L[0]+1.439),23),
        (907,'2.04 • PC desks',(18.612,65.773,L[1]+1.54),(16.492,69.422,L[1]+1.274),22),
        (908,'2.07 • individual desks',(33.007,83.294,L[1]+1.516),(40.192,80.589,L[1]+1.231),24),
        (909,'3.03 • quiet computer room',(43.477,82.724,L[2]+1.62),(35.019,84.062,L[2]+1.197),23),
        (910,'Study booth in B1',(25.554,62.503,-2.207),(22.845,61.846,-2.458),22),
        (911,'B1.01 • computer cluster',(33.424,64.978,-2.14),(42.911,66.66,-2.587),24),
        (912,'Room for contemplation',(37.691,73.936,-5.797),(39.33,62.663,-5.851),24),
        (913,'Refreshments above the garden',(33.58,58.136,L[2]+1.521),(30.128,60.874,L[2]+1.185),25),
        (914,'Social room',(32.361,76.671,L[3]+1.543),(41.533,79.188,L[3]+1.264),24),
        (915,'Fourth floor terrace',(36.623,58.966,L[3]+1.58),(25.014,58.225,L[3]+.955),26),
        (916,'Glazed study room 2.03',(30.872,70.193,L[1]+1.589),(28.261,69.884,L[1]+1.179),18),
        (917,'View over grand stairs',(36.211,63.041,4.677),(35.211,74.915,1.628),19),
        (918,'Gordon Street • north lights',(33.165,105.041,3.825),(35.272,88.21,10.828),14.5),
        (919,'Undercroft',(50.866,88.632,1.553),(47.24,75.096,2.619),22)):
        F.shot(i,'Student Centre | '+name,eye,aim,mm)
    def walk(title,pts,z):F.walk('Student Centre | '+title,[(x,y,z) for x,y in pts])
    walk('Open lounge and reading steps',[(35.182,85.564),(35.22,81.292),(37.524,80.612),(41.338,80.594),(42.82,80.348),(43.177,77.746),(42.812,75.011),(40.226,75.88),(36.364,75.719),(35.182,74.206)],G)
    walk('Student Support and Wellbeing',[(42.923,75.68),(40.296,76.311),(36.679,76.503),(36.175,78.106)],L[0])
    walk('2.04 • computing room',[(33.327,63.757),(31.986,63.114),(29.708,62.967),(25.401,62.978),(24.633,63.474),(24.563,65.376),(24.154,65.881),(19.162,65.851),(17.543,65.934)],L[1])
    walk('2.03 • project tables',[(33.327,63.757),(31.649,63.338),(30.874,63.858),(30.826,65.307),(30.78,69.686),(30.26,70.117)],L[1])
    walk('2.07 • north reading tables',[(42.923,63.679),(45.613,63.508),(45.691,67.683),(45.741,73.544),(45.585,75.651),(43.531,76.769),(43.531,82.521),(42.781,82.893),(33.112,82.935),(30.674,82.626),(30.674,78.013),(32.156,76.142),(33.328,75.68)],L[1])
    walk('3.03 • computing and individual study',[(42.923,75.857),(43.501,77.06),(43.501,82.319),(43.021,82.926),(32.011,82.926),(30.673,82.311),(30.674,78.41),(32.211,76.061),(33.327,75.677)],L[2])
    walk('Social study at roof level',[(33.327,63.561),(30.822,63.833),(30.953,70.233),(31.056,75.64),(32.149,76.837),(39.273,76.935),(43.873,76.867)],L[3])
    walk('B1 • from the landing to B1.01',[(27.597,63.336),(30.036,63.336),(31.638,64.213),(32.807,64.353),(34.191,64.758),(40.83,64.833),(41.997,65.45),(41.995,70.651)],-3.72)

