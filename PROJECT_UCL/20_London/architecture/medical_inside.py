"""Double-height teaching hall and mezzanine. Ground route is public-room interpretation.
See research/medical.md for observed finishes and inferred dimensions.
"""
from medical_lib import *
H=HALL;F=FIRST
C=ZONE+'02 Institute / '
def oakwall(f,w,z,Z,dado=True):
    f.l(0,-.064,z,Z,w,.125,'wallIvory','Plaster')
    if not dado:return
    f.b(0,.008,z+.629,w,.021,1.264,'msMoss','Mosaic')
    f.b(0,.021,z+1.251,w,.059,.092,'oakEspresso','Chair rail',.005)
    f.b(0,.019,z+.064,w,.041,.132,'oakEspresso','Skirting')
    for side in (-1,1):
        f.b(0,.021,z+.682+side*.528,w,.011,.053,'msRim','Ivory border')
        f.b(side*(w/2-.044),.019,z+.682,.051,.014,1.113,'msRim','Ivory border')
def oak(f,w,z,Z,hole=None):
    if not hole:oakwall(f,w,z,Z);return
    u,b,h=hole
    for side in (-1,1):
        d=w/2-side*u-b/2
        if d>0:oakwall(f.offset(u+side*(b+d)/2),d,z,Z)
    f.l(u,-.061,z+h,Z,b,.124,'wallIvory','Lintel')
    for s in (-1,1):f.l(u+s*b/2,.006,z,z+h,.073,.176,'oakDark','Door frame')
    f.b(u,.021,z+h,b+.082,.174,.089,'oakDark','Door head')
def pend(x,y,z,h,w=71):
    bell(Face(x,y),0,0,z,.201);cyl('End plate',(x,y,h-.029),.081,.042,'brushedMetal',10)
    cyl('Rod',(x,y,(h+z+.48)/2),.008,h-z-.48,'brushedMetal',6)
    area('Physiology • pendant',(x,y,z-.244),w,.57,color=(1,.849,.678))
def pause_seat(f):
    cyl('Round oak table',f.p(0,0,H+.761),.462,.045,'oakLight',28)
    cyl('Pedestal',f.p(0,0,H+.373),.052,.732,'iron',9)
    for j in range(4):
        a=pi/2*j+.57
        f.rod((0,0,H+.17),(.372*cos(a),.372*sin(a),H+.022),.021,'iron',6)
    for s in (-1,1):
        q=f.offset(.524*s,.277,.397*s)
        q.b(0,0,H+.455,.399,.434,.073,'msBottle','Upholstery',.026)
        q.b(0,-.207,H+.687,.409,.047,.411,'msBottle','Upholstery',.016)
        for v in (-1,1):
            q.rod((v*.201,-.174,H+.033),(v*.201,.184,H+.03),.014,'ironInk')
            for k in (-1,1):q.rod((v*.202,k*.18,H+.016),(v*.177,k*.148,H+.439),.014,'brushedMetal')
def foyer():
    group(C+'Vestibule')
    block('Ground-floor slab',94.458,108.658,-9.634,24.821,3.496,H,'terrazzo')
    block('Threshold',94.175,95.476,-7.806,-5.374,H-.106,H+.004,'stoneWindow')
    block('Entry ceiling',94.921,99.274,-9.666,-3.384,F-.309,F-.03,'wallIvory')
    for side in (-1,1):
        p=Face(96.718,-6.59+1.655*side,0 if side>0 else pi)
        oakwall(p,3.967,H,F)
        q=Face(98.684,-6.59+side*2.173,pi/2)
        oakwall(q,1.049,H,F)
        for x in (95.534,97.62):
            plaque_board(p,side*(x-96.718),.037,H+1.753,.56,.849)
        g=Face(99.903,-6.59+side*2.679,0 if side>0 else pi)
        box('Terrazzo inlay',(97.634,-6.59+1.443*side,H+.0018),(5.961,.049,.004),'msBrown')
        box('Return',(100.514,-6.59+side*2.022,H+.0018),(.052,1.16,.004),'msBrown')
        if side<0:
            oakwall(g.offset(-1.044),4.711,H,F)
            plaque_board(g,-1.844,.043,H+1.744,.928,.932)
            plaque_board(g,.072,.041,H+1.628,.717,.752)
        else:
            oakwall(g.offset(1.954),1.428,H,F)
            plaque_board(g,1.882,.037,H+1.707)
        for x in (97.114,98.051,98.381):
            p.b((x-96.718)*side,.033,H+1.767,.179,.027,.241,'sash','Poster')
    # Wind lobby, both original leaves open.
    for s in (-1,1):
        q=Q.offset(0,-2.498)
        q.b(s*1.324,0,H+1.423,.622,.117,2.846,'oakEspresso','Lobby surround')
        grid(q.offset(s*1.326),.517,2.215,H+1.549,.09,2,4,'oakCoffee','clearPane')
    q.b(0,0,H+3.604,3.338,.152,1.829,'wallIvory','Fan over')
    q.b(0,0,H+2.393,2.071,.128,.143,'oakEspresso','Door head')
    grid(q,2.011,.399,H+2.616,.013,6,1,'oakEspresso','clearPane')
    for s in (-1,1):
        p=q.offset(1.012*s,0,s*pi/2)
        grid(p.offset(-s*.491),.976,2.252,H+1.156,.009,2,3,'oakEspresso','clearPane',.097,.041,.087)
        p.b(-s*.491,.042,H+.362,.914,.087,.655,'oakEspresso','Panel')
        barrel(p,-s*.768,.041,H+1.207,.069,.363)
    q.b(0,.118,H+.007,1.976,.811,.014,'gCoir','Coir mat')
    pend(96.291,-6.618,6.858,F-.327,99)
    pend(99.469,-6.659,6.875,F-.264,127)
    # Historical table and resting area next to the lower flight.
    p=Face(102.818,-5.67,-pi/2)
    oakwall(p,3.499,H,H+2.539)
    ar=Face(102.777,-5.925,-pi/2)
    ar.b(0,.02,H+1.045,1.102,.091,2.062,'oakEspresso','Under-stair door')
    roundtop(ar,0,.064,H+2.042,.546,.211,.131,'oakEspresso')
    arch(ar,0,.093,H+2.039,.544,.213,.059,.141,'oakCoffee',16)
    grid(ar,.893,1.026,H+1.507,.084,3,3,'oakEspresso','msLinen',.051,.021)
    relief(ar,0,.076,H+.541,.799,.711,'oakCoffee',.034,.041)
    ar.b(0,.102,H+.936,.411,.029,.055,'brass','Slot')
    def window(q):
        grid(q,.94,1.557,H+1.98,.077,2,4,'sash','msPale',.071,.039)
        reveal(q,.94,1.557,H+1.98,.083,'sash',.053)
    window(p.offset(-.984))
    pause_seat(Face(102.022,-4.886,-pi/2))
    area('Hall • sidelight',(102.188,-4.514,H+2.116),51,.891,1.277,(100.612,-5.574,H+1.419),(.831,.913,1))
    camera(575,'Institute • the mosaic stair hall',(98.317,-6.615,H+1.419),(102.858,-6.523,H+1.541),17.1)
def flight(a,b,w,z,Z,n,hand=0,support=True):
    f,d=line(a,b);t=d/n;h=(Z-z)/n
    for i in range(n):
        u=-d/2+(i+.5)*t;v=z+h*(i+1)
        depth=v-z+.029 if support else .226
        f.b(u,0,v-depth/2,t+.004,w,depth,'msBrown','Riser')
        f.b(u-.011,0,v-.02,t+.024,w-.041,.042,'terrazzo','Stone tread',.005)
        f.b(u-.5*t+.018,0,v+.002,.043,w-.051,.006,'ironInk','Strip')
        if hand:
            f.rod((u,hand*(w/2-.043),v-.017),(u,hand*(w/2-.043),v+.901),.015,'ironInk')
    if hand:
        for j,r,m in ((.092,.021,'ironInk'),(.908,.035,'oakEspresso')):
            f.rod((-d/2,hand*(w/2-.042),z+j+h/2),(d/2,hand*(w/2-.042),Z+j+h/2),r,m,9)
        for side in (-1,1):
            q=f.p(side*(d/2-.033),hand*(w/2-.042),z+h if side<0 else Z)
            cyl('Oak post',(q[0],q[1],q[2]+.492),.061,1.029,'oakEspresso',9)
            sphere('Finial',(q[0],q[1],q[2]+1.022),(.074,.074,.074),'oakEspresso',9,6)
    return [at(*a,z),at(*b,Z)]
def staircase():
    group(C+'Return stair and first floor')
    h=(F-H)/28
    a=H+12*h;b=H+16*h
    leg=flight((102.434,-8.298),(105.813,-8.298),1.727,H,a,12,-1)
    leg += [at(106.548,-8.298,a),at(106.776,-8.087,a)]
    leg += flight((106.812,-7.24),(106.812,-5.957),1.967,a,b,4,-1,False)
    leg += [at(106.78,-5.304,b),at(106.491,-5.047,b)]
    leg += flight((105.814,-4.985),(102.434,-4.985),1.794,b,F,12,-1,False)
    block('Landing',105.779,107.846,-9.242,-7.235,a-.298,a,'terrazzo')
    block('Landing',105.779,107.846,-5.96,-3.908,b-.287,b,'terrazzo')
    block('First floor',94.897,102.435,-9.546,-3.779,F-.251,F,'terrazzo')
    block('Header',102.793,105.707,-7.424,-4.002,H+2.544,H+2.623,'wallIvory')
    block('Above',95.22,108.567,-9.7,-3.812,12.545,12.756,'wallIvory')
    block('Gallery half-wall',100.962,103.761,-9.283,-9.214,H,12.851,'wallIvory')
    block('Stair wall',107.873,108.623,-9.461,-3.669,H,12.855,'wallIvory')
    block('Stair wall',102.725,108.143,-3.896,-3.766,H,12.955,'wallIvory')
    block('Stair wall',102.732,108.631,-9.392,-9.224,H,12.955,'wallIvory')
    # Rounded cove and stepped skirting follow the stone stair.
    for side in (-1,1):
        y=-6.589+side*2.581
        box('Cove',(103.774,y,12.444),(8.069,.204,.191),'plasterWhite')
        box('Cove roll',(103.774,y,12.303),(8.056,.131,.059),'wallIvory')
    block('Stair return',102.782,105.825,-7.481,-7.344,H,H+2.643,'msMoss')
    block('Skirting',101.565,102.644,-9.263,-9.175,H,H+.128,'oakEspresso')
    oakwall(Face(101.947,-9.157,pi),1.037,H,F)
    for j in range(3):
        q=Face(105.837,-6.659,-pi/2)
        q.b(0,0,H+1.34,j*.392+.951,.092,2.751,'wallIvory','Service recess')
    # Board-, stone- and ironwork follow the stair pitch.
    for s in (-1,1):
        p=Face(104.119,-6.59+s*2.604,0 if s>0 else pi)
        lo,hi=(F,b) if s>0 else (a,H)
        for mat,v,V,t in [('msMoss',-.048,1.248,.006),('oakEspresso',1.232,1.303,.036),('msRim',1.156,1.212,.026)]:
            p.poly([(-1.698,lo+v),(1.698,hi+v),(1.698,hi+V),(-1.698,lo+V)],t,t+.051,mat,'Raked dado')
        oakwall(p.offset(s*2.723),2.051,b if s>0 else a,12.165)
    p=Face(107.854,-6.59,-pi/2)
    grid(p,2.047,3.184,9.076,.091,3,4,'sash','msPale',.082,.041)
    relief(p,0,.085,9.076,2.247,3.369,'stoneChalk',.12,.188)
    p.b(0,.128,7.439,2.366,.391,.098,'sash','Sill')
    for j in range(2):p.b(0,.144,7.051-.197*j,.842,.089,.128,'concreteFine','Vent')
    area('Stair • daylight',(107.522,-6.589,9.294),261,1.866,2.896,(102.387,-6.82,7.434),(.761,.891,1))
    pend(105.229,-6.47,11.293,12.493,209)
    pend(99.754,-6.52,11.067,12.518,174)
    brassrail(Face(102.33,-7.509,-pi/2),3.133,0,F+1.01,F)

    # Room side of the principal arched window.
    p=Face(95.16,-6.59,pi/2)
    oakwall(p,5.582,F,12.858)
    grid(p,3.102,1.851,9.576,.11,8,4,'ironInk','msJade')
    p.b(0,.123,10.861,3.112,.146,.733,'oakEspresso','Bronze rail')
    barfan(p,1.531,1.224,11.18,.103,6,'ironInk','msJade')
    area('First floor • window',(95.564,-6.552,10.424),184,2.711,2.264,(99.812,-5.541,9.375),(.791,.928,1))
    oakwall(Face(98.865,-9.121,pi),7.307,F,12.82)
    plaque_board(Face(98.865,-9.121,pi),-.569,.046,F+1.76,.873,1.044)
    camera(576,'Institute • return stair and globe pendant',(106.663,-6.567,b+1.47),(101.091,-7.106,F+.336),17)
    return [at(96.12,-6.603,H),at(99.906,-6.612,H),at(100.971,-6.928,H),at(101.475,-7.943,H),at(101.966,-8.264,H)]+leg+[at(101.637,-4.965,F),at(101.105,-4.823,F)]
def passage():
    group(C+'Ground and upper galleries')
    for x,ang in ((99.076,pi/2),(101.441,-pi/2)):
        for i in range(4):
            p=Face(x,-1.961+i*3.913,ang)
            oakwall(p,3.916,H,F)
            q=p.offset(.273)
            q.b(0,.047,H+1.118,.994,.077,2.227,'oakDark','Door')
            relief(q,0,.096,H+1.129,1.111,2.313,'wallIvory',.094,.068)
            grid(q,.199,.727,H+1.45,.112,1,2,'oakLight','msLinen',.031,.015)
            boss(q,.375,.176,H+1.018,.036,.07,'brass')
            plaque(q,.775,.042,H+1.49,.388,.213,'G %02d'%(i+39+(3 if x>100 else 0)),.067,'msCard')
    block('Gallery floor',95.521,108.755,-3.908,13.516,F-.228,F,'terrazzo')
    for x in (99.292,101.192):block('Inlay',x,x+.043,-3.922,11.684,H,H+.003,'msBrown')
    for p in (Face(98.945,-3.888),Face(102.628,-3.879)):
        p.b(.011,0,H+2.802,.783,.221,.224,'wallIvory','Wall')
    for y in (-2.568,1.72,5.749,9.794):
        pend(100.248,y,6.941,F-.258,112)
    # Open east end and turn in the lower corridor.
    p=Face(103.779,11.961,pi)
    oakwall(p,4.929,H,F)
    oakwall(Face(102.462,14.478),6.697,H,F)
    oakwall(Face(98.935,13.171,pi/2),2.814,H,F)
    oakwall(Face(107.964,15.145,-pi/2),6.541,H,F)
    block('Ceiling',95.516,108.664,13.474,14.864,F-.231,F,'wallIvory')
    block('Corridor ceiling',105.836,108.722,14.335,24.94,8.296,8.514,'wallIvory')
    plaque(p,.877,.056,H+1.773,.941,.361,'H O Schild',.095,'msCard','inkwhite','Lecture Theatre   G46')
    p=Face(100.138,14.388)
    plaque_board(p,-.239,.057,H+1.701)
    for x,y in ((102.087,13.431),(106.963,13.264),(106.993,16.077)):
        pend(x,y,7.279,F-.232,96)
    z=H+.178*7
    d=flight((103.18,13.033),(105.279,13.033),1.462,H,z,7,-1)
    block('Lobby platform',105.26,108.026,12.075,24.639,H-.039,z,'terrazzo')
    block('Vestibule floor',105.12,105.994,15.152,16.824,H-.017,z,'carpetGrey')
    # Two short return walls and a door to the upper landing.
    p=Face(106.903,16.837)
    oakwall(p,2.161,z,8.368)
    p.b(0,.113,z+1.14,1.453,.153,2.281,'msMarine','Blue doors')
    for j in (-1,1):
        p.b(j*.37,.208,z+1.551,.236,.033,.548,'msPale','Frosted glass')
        p.b(j*.127,.234,z+1.134,.048,.076,.188,'brass','Pull')
        p.b(j*.371,.203,z+.148,.719,.032,.281,'brushedMetal','Protection plate')
    gf=[at(96.261,-6.585,H),at(99.265,-6.611,H),at(100.017,-6.226,H),at(100.21,-5.506,H),at(100.258,-3.143,H),at(100.242,4.205,H),at(100.223,11.421,H),at(100.403,12.671,H),at(100.975,12.983,H),at(102.874,13.029,H)]+d+[at(106.271,13.058,z),at(106.691,13.428,z),at(106.805,14.253,z),at(106.828,15.546,z),at(106.631,15.996,z),at(105.775,16.089,z)]
    # Upper landing under the fanlight, turning east to AV Hill.
    p=Face(98.792,-3.807)
    oak(p,7.54,F,12.713,(2.16,1.891,2.647))
    plaque(p,.543,.059,F+1.491,1.047,.369,'A V Hill',.117,'msCard','inkwhite','Lecture Theatre   131')
    for x,s in ((99.913,1),(101.993,-1)):
        oakwall(Face(x,-1.93,s*pi/2),3.838,F,12.724)
    pend(100.95,-1.971,11.258,12.474,113)
    block('Ceiling',97.218,106.615,-4.024,.108,12.488,12.628,'wallIvory')
    return gf,[at(100.969,-4.316,F),at(100.963,-2.379,F),at(100.961,-.071,F)]
def build():
    foyer()
    stair=staircase()
    gf,up=passage()
    route('Medical Sciences • terrazzo hall to first floor',stair)
    route('Medical Sciences • from the ground gallery to G46',gf)
    route('Medical Sciences • the gallery at 131',stair+up)
