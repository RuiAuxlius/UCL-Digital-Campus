"""London Block reception. Desk, doors, service counter and waiting nook."""
from ramsay14_parts import *

def aluminium(p,width,height,z,door=False):
    p.frame(0,0,z+height/2,width,height,.068,.069,'white','Powder-coated aluminium')
    a=z+1.005
    p.b(0,0,a,width-.136,.071,.062,'white','Push rail')
    for l,u in [(z+.064,a-.03),(a+.03,z+height-.062)]:
        p.frame(0,0,(l+u)/2,width-.134,u-l,.011,.031,'steel','Seal')
        p.b(0,-.002,(l+u)/2,width-.155,.011,u-l-.021,'glaze','Toughened glass')
    if door:
        pull(p,(width/2-.092)*door,.036,z+1.035,.488,'nickel')
        pull(p.sub(0,0,pi),(.092-width/2)*door,.036,z+1.035,.488,'nickel')
        p.b(0,.036,z+1.559,.13,.0015,.153,'blue','Door mark')
        p.title(0,.037,z+1.555,'Pull',.03,'vellum',lim=.105,depth=.001)
        p.b(0,-.039,z+.114,width-.099,.011,.111,'nickel','Kick')

def glassdoor(p,edge=G,h=2.205,w=1.656):
    # Open leaves preserve the animated route. Door modules remain editable.
    for s in (-1,1):
        p.b(s*(w/2+.03),0,edge+h/2,.06,.136,h,'white','Jamb')
        q=p.sub(s*(w/2-.029),.074,s*pi/2)
        aluminium(q.sub(-s*(w-.092)/4),(w-.092)/2,h-.035,edge+.016,s*-1)
        for z in (.233,1.111,1.951):
            q.post(0,0,edge+z,edge+z+.103,.013,'steel','Hinge',10)
    p.b(0,0,edge+h+.032,w+.122,.136,.064,'white','Head')
    p.b(0,0,edge+.006,w,.127,.012,'nickel','Threshold',.002)
    for d in (-.042,.042):p.b(0,d,edge+.013,w,.014,.003,'steel','Strip')

def foyer_wall():
    group('05   Reception  •  vestibule and splayed entrance')
    # Continuous edges retained to meet the original games room and raised court.
    sl(-23.474,-16.549,.006,10.386,G-.248,G,'linoleum','London vinyl')
    sl(-13.068,-11.739,.006,10.386,G-.248,G,'linoleum','London vinyl')
    sl(-16.549,-13.068,.006,5.711,G-.244,G,'linoleum','London vinyl')
    sl(-11.739,-6.672,.006,10.386,G-.212,G,'linoleum','London vinyl')
    sl(-23.454,-11.793,.001,10.385,3.914,H-.144,'skim','Games room ceiling')
    sl(-11.794,-6.668,.003,10.383,3.725,H-.144,'skim','Foyer ceiling')
    sl(-23.473,-6.659,.005,.334,-.287,G-.246,'deck','Substructure')
    sl(-6.923,-6.837,.121,10.389,G,3.781,'skim','Inner lining')
    heel(P(-6.923,5.225,-pi/2),10.204)
    # The oblique return is tucked behind the second door into the stair.
    p=P(-8.189,10.397,pi)
    glassdoor(p)
    for i in (-1,1):
        aluminium(p.sub(i*1.186),.593,2.26,G)
    tray(p,0,0,3.454,2.966,.481,3,1,'white','glaze')
    sl(-9.751,-6.674,10.262,10.482,3.691,4.044,'warm','Head')
    sl(-6.949,-6.691,10.266,10.492,G,3.694,'fired','Nib')
    # Real angled glass wall, spanning x=-9.69..-11.46, y=10.40..11.74.
    f=P(-9.687,10.402,pi-atan2(1.339,1.768))
    for i in range(2):aluminium(f.sub(.564+i*1.099),1.097,2.266,G)
    tray(f,1.108,0,3.462,2.218,.47,2,1,'white','glaze')
    sl(-11.497,-9.684,10.389,11.755,G-.142,G-.01,'kerb','Approach')
    sl(-11.564,-11.334,10.203,11.86,G,3.753,'fired','Corner pier')
    # Sunken mat with an aluminium perimeter. Individual ribs read at eye height.
    sl(-9.614,-6.984,8.924,10.362,G,G+.007,'mat','Entry mat')
    for i in range(35):
        A.b(-8.299,-(8.938+.0415*i),G+.008,2.61,.004,.002,'slip','Mat rib')
    A.frame(-8.3,-10.397,2.295,2.965,2.778,.028,.063,'mullion')
    for x in (-9.626,-6.978):A.b(x,-9.639,G+.009,.013,1.466,.007,'zinc','Mat surround')
    A.b(-8.302,-8.921,G+.008,2.648,.018,.006,'zinc','Mat surround')
    # Compact lobby with a dropped perimeter and warm light in front of the counter.
    soffit(-11.787,-6.923,4.39,10.329,3.642,'skim',.603)
    for y in (4.837,8.233):
        A.b(-9.338,-y,3.575,4.918,.731,.169,'warm','Dropped strip')
        for x in (-11.003,-9.328,-7.659):downlight(x,y,3.489,.109)
    for x in (-10.71,-8.225):tubes(x,6.473,3.64,.603,.578)
    tubes(-8.194,9.675,3.639,.604,.581)
    sl(-12.079,-11.763,.116,4.514,G,3.915,'skim')
    # Mahogany internal window contiguous with the original double swing doors.
    sl(-12.064,-11.767,4.514,6.784,G,1.927,'warm')
    sl(-12.064,-11.767,4.514,6.785,3.481,3.898,'skim')
    sl(-12.062,-11.765,8.427,10.385,G,3.915,'skim')
    sl(-12.062,-11.763,6.783,8.432,3.502,3.916,'skim')
    for side in (-1,1):
        p=P(-11.91+side*.154,5.65,side*pi/2)
        heel(p,2.265)
        p.b(0,.025,1.943,2.333,.107,.064,'walnut','Borrowed-light cill',.006)
        p.frame(0,.02,2.709,2.354,1.625,.059,.098,'stain','Architrave')
        p.b(0,0,3.136,2.21,.079,.059,'walnut','Transom')
    p=P(-11.833,5.65,pi/2)
    tray(p,0,0,2.532,2.295,1.188,4,1,'walnut','glaze',.063,.127)
    tray(p,0,0,3.292,2.295,.383,4,1,'walnut','glaze',.06,.127)
    heel(P(-11.766,9.433,pi/2),1.937)
    double(P(-11.901,7.604,pi/2),G,1.644,'Dining Room')
    # A shallow rail on the plain wall supports a small framed print.
    p=P(-6.924,6.802,-pi/2)
    p.b(0,.019,G+1.481,1.894,.033,.849,'oak','Print frame',.005)
    p.b(0,.037,G+1.481,1.86,.006,.815,'linen','Mount')
    p.b(0,.041,G+1.481,1.741,.003,.701,'blush','Ground')
    for i in range(6):
        x=-.831+.257*i
        p.poly([(x,G+1.134),(x+.221,G+1.134),(x+.455,G+1.819),(x+.218,G+1.819)],.041,.044,('signal','dust','sage','copper','navy','ash')[i],'Print')
    # Keep the leaflets by the entrance and off the axis of the open doors.
    q=P(-10.966,9.853,-.563)
    q.b(0,.015,G+.409,.698,.341,.817,'plum','Leaflet stand',.011)
    q.b(0,.046,G+.823,.715,.419,.028,'paper','Top')
    q.b(0,-.127,G+1.255,.691,.042,.897,'paper','Display')
    q.title(0,.192,G+.539,'UCL',.152,'paper')
    q.b(0,-.102,G+1.448,.689,.017,.422,'cyan','Poster')
    q.title(0,-.089,G+1.479,'Welcome',.071,'paper')
    for i in (-1,0,1):
        q.b(i*.207,.01,G+.856,.182,.229,.038,'paper','Stack')
        q.b(i*.207,.01,G+.877,.18,.226,.004,('lime','rose','cyan')[i+1],'Cover')

def double(p,z,w,title,h=2.155):
    for i in (-1,1):
        p.b(i*(w/2-.028),0,z+h/2,.067,.22,h,'walnut','Door lining')
        p.b(i*(w/2+.013),.136,z+h/2,.073,.066,h+.062,'stain','Casing')
        p.b(i*(w/2+.013),-.136,z+h/2,.073,.066,h+.062,'stain','Casing')
        q=p.sub(i*(w/2-.093),.115,i*pi*.50)
        leaf=(w-.172)/2
        # Held towards reception. Tall vision panel is a real opening.
        x=-i*leaf/2
        q.b(x,0,z+.248,leaf,.047,.457,'pale','Door')
        q.b(x,0,z+1.966,leaf,.047,.35,'pale','Door')
        for j in (-1,1):q.b(x+j*(leaf+.222)/4,0,z+1.133,(leaf-.222)/2,.047,1.316,'pale','Door')
        q.frame(x,0,z+1.132,.247,1.363,.021,.062,'bead','Glazing bead')
        q.b(x,0,z+1.132,.211,.01,1.322,'glaze','Vision panel')
        for k in (-1,1):
            q.b(x,k*.026,z+.083,leaf-.009,.007,.129,'nickel','Kickplate')
            q.b(x*1.68,k*.027,z+1.122,.094,.008,.186,'steel','Finger plate')
        pull(q,x*1.68,.03,z+1.128,.303,'nickel',.012)
        q.b(x*.523,.048,z+2.017,.231,.046,.051,'steel','Closer',.005)
        q.rod((x*.46,.063,z+2.036),(0,.083,z+2.115),.009,'nickel','Link')
        for v in (.198,1.053,1.92):q.post(0,0,z+v,z+v+.081,.012,'nickel','Hinge',8)
    p.b(0,0,z+h+.039,w+.141,.247,.085,'stain','Head')
    ht=min(.359,3.526-(z+h+.078))
    if ht>.051:tray(p,0,0,z+h+.077+ht/2,w+.033,ht,1,1,'walnut','glaze')
    board(p.sub(0,.067),z+h+.233,1.037,.185,title,'paper','char',.067)
    p.b(0,0,z+.004,w-.054,.167,.009,'bead','Saddle')

def counter():
    group('06   Reception  •  counter and back office')
    # Six metres back from the outer door. Right-of-centre service opening.
    p=P(-10.078,4.382,pi)
    w=3.171
    p.b(0,0,G+.363,w,.171,.726,'warm','Apron')
    p.b(0,.128,G+.853,w+.086,.351,.27,'stain','Veneer apron',.008)
    p.b(0,.104,G+1.015,w+.121,.454,.059,'walnut','Counter edge',.009)
    p.b(0,.097,G+1.049,w+.112,.46,.018,'oak','Top',.006)
    p.b(0,.097,G+.045,w,.022,.09,'stain','Plinth')
    # The four unequal bays follow the photographic service hatch proportions.
    studs=[-1.541,-.844,-.159,.767,1.534]
    for x in studs:p.b(x,0,G+1.766,.087,.139,1.43,'walnut','Varnished stanchion',.004)
    p.b(0,0,G+2.459,w,.165,.097,'oak','Head',.005)
    p.b(0,0,G+2.285,w-.067,.118,.061,'walnut','Fanlight rail')
    for i,(l,r) in enumerate(zip(studs,studs[1:])):
        q=p.sub((l+r)/2)
        q.b(0,-.01,G+2.382,r-l-.087,.008,.13,'glaze','Fanlight')
        if i==2:
            q.b(0,-.036,G+2.115,r-l-.074,.033,.238,'oak','Raised sash')
            q.b(0,.021,G+2.126,r-l-.066,.101,.081,'walnut','Sash rail')
            board(q.sub(0,.056),G+2.245,.713,.135,'Reception','paper','blue',.059)
            q.b(0,-.005,G+1.071,r-l-.073,.113,.015,'nickel','Runner')
        else:
            q.b(0,-.002,G+1.656,r-l-.087,.012,1.198,'glaze','Fixed glazing')
            q.frame(0,.007,G+1.654,r-l-.087,1.214,.018,.033,'oak','Beading')
            for j in range(2 if i==0 else 1):
                paper(q,.092*j-.037,.022,G+1.62+j*.334,.202,.286,('cyan','plum','lime','blue')[i],i+j)
        if i in (0,3):q.b(0,.067,G+2.324,r-l-.139,.021,.18,'paper','Service strip')
    p.b(0,0,G+2.606,w+.029,.209,.199,'warm','Bulkhead')
    # Small desk fittings, wall clock, monitor, paperwork and a depth cue behind glass.
    paper(p,1.107,.107,G+1.315,.242,.327,'blue')
    p.b(1.104,.078,G+1.234,.263,.04,.364,'dust','Literature holder')
    p.post(-1.376,.211,G+1.059,G+1.202,.064,'lime','Pen pot',16,.073)
    for i in range(6):
        p.rod((-1.376+.04*sin(i),.206,G+1.148),(-1.368+.079*sin(i),.211+.061*cos(i),G+1.291+.018*cos(i)),.005,('blue','cherry','navy')[i%3],'Pen',6)
    p.b(0,-.572,G+.778,w,.84,.064,'maple','Work top',.008)
    for i in (-1,1):p.b(i*1.447,-.578,G+.364,.061,.792,.749,'white','Return support')
    for x in (-.895,.484):
        q=p.sub(x,-.712,.146*x)
        q.b(0,0,G+.825,.259,.195,.025,'tar','Foot',.004)
        q.b(0,0,G+1.011,.073,.044,.355,'rubber','Stand')
        q.b(0,.051,G+1.152,.447,.058,.292,'rubber','Monitor',.009)
        q.b(0,.082,G+1.152,.421,.01,.263,'char','Display')
        q.b(0,-.172,G+.829,.435,.149,.024,'tar','Keyboard',.005)
    for i in range(4):
        p.b(.984,-.481,G+.824+.036*i,.226,.309,.035,'paper','Forms')
        p.b(.984,-.481,G+.841+.036*i,.231,.316,.003,('dust','signal','cherry','sage')[i],'File')
    sl(-11.784,-8.374,1.879,2.031,G,3.675,'warm','Office wall')
    sl(-8.412,-8.303,1.972,4.383,G,3.719,'warm','Office side')
    sl(-8.482,-8.316,4.258,4.493,G,3.644,'stain','Tall post')
    q=P(-10.134,2.037,pi)
    for z in (.733,1.269,1.756):q.b(0,.143,G+z,2.177,.292,.03,'maple','Shelf')
    for x in (-1.094,1.094):q.b(x,.146,G+1.157,.038,.303,1.586,'maple','Cabinet side')
    for i in range(19):
        x=-.98+i*.081;h=.303+.013*sin(i)
        q.b(x,.162,G+1.285+h/2,.073,.241,h,('blue','signal','walnut','ash','cyan','navy')[i%6],'Spine')
        q.b(x,.284,G+1.462,.054,.004,.101,'paper','Spine label')
    q.rod((1.383,.008,2.731),(1.383,.065,2.731),.173,'rubber','Clock case',32)
    q.rod((1.383,.065,2.731),(1.383,.069,2.731),.154,'paper','Dial',32)
    for i in range(12):
        t=i*pi/6
        q.rod((1.383+.13*sin(t),.074,2.731+.13*cos(t)),(1.383+.145*sin(t),.074,2.731+.145*cos(t)),.003,'char','Hour mark')
    for t,r in [(.88,.1),(-1.36,.132)]:q.rod((1.383,.075,2.731),(1.383+sin(t)*r,.075,2.731+cos(t)*r),.005,'char','Hand')
    tubes(-10.106,3.224,3.727)
    # Belt posts are clear of the existing sideways route to the lounge.
    for y in (4.996,7.104):
        A.post(-9.737,-y,G,G+.041,.182,'rubber','Queue base',24,.148)
        A.post(-9.737,-y,G+.034,G+.918,.026,'rubber','Queue post',12)
        A.post(-9.737,-y,G+.883,G+1.007,.041,'tar','Belt housing')
        A.post(-9.737,-y,G+.907,G+.911,.042,'steel','Ring')
    A.b(-9.737,-6.05,G+.954,.014,2.081,.048,'tar','Retractable belt')


def capsule(p,x,d,z,w,l,h,m,n):
    # Rounded upholstery in plan, two raised stitched seams.
    r=min(.141,w*.206,l*.39)
    def roundrect(rr=0):
        return [p.p(x+(w/2-r)*sx+(r-rr)*cos(a*pi/2+j*pi/14),
                    d-(l/2-r)*sy-(r-rr)*sin(a*pi/2+j*pi/14),0)[:2]
                for a,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(8)]
    g.prism(n,roundrect(),z,z+h,'ra14'+m,.017)
    # Piping along the upholstered seat edge.
    if 'Seat' in n:g.prism('Piping',roundrect(-.003),z+h-.031,z+h-.025,'ra14'+m)

def waiting():
    group('07   Reception  •  waiting nook')
    # One through path along the side of the service hatch to the booth.
    p=P(-7.611,4.366,pi)
    p.b(0,0,3.334,1.398,.13,.366,'warm','Head')
    for i in (-1,1):p.b(i*.646,0,2.033,.052,.103,2.213,'stain','Trim')
    tray(p,0,0,3.319,1.36,.356,2,1,'walnut','glaze')
    for q,w,tab in [(P(-7.28,2.737,-pi/2),1.627,1),(P(-8.363,.724,pi),2.083,-1),
                    (P(-10.977,.85,pi),.984,1)]:
        capsule(q,0,0,G+.019,w-.103,.569,.061,'rubber','Foot')
        capsule(q,0,.023,G+.074,w,.628,.216,'lime','Cushion')
        capsule(q,0,.045,G+.291,w+.012,.631,.165,'lime','Seat cushion')
        capsule(q,0,-.268,G+.074,w,.162,1.216,'felt','Back')
        capsule(q,0,-.175,G+.457,w-.137,.129,.466,'felt','Lumbar')
        for i in (-1,1):capsule(q,i*(w/2-.034),-.029,G+.073,.08,.641,1.195,'felt','Wing')
        x=tab*(w/2-.047)
        q.post(x,.328,G+.145,G+.633,.019,'rail','Pivot')
        q.post(x-tab*.092,.415,G+.626,G+.66,.17,'white','Writing tablet',24)
    tubes(-10.17,1.027,3.722)
    tubes(-7.715,2.735,3.723,.559,.353)

def strip(p,length,z,m='steel'):
    for u in [-.403*length,.403*length]:
        p.b(u,.042,z-.052,.026,.085,.033,m,'Handrail bracket')
        p.b(u,.074,z-.033,.025,.027,.054,m,'Bracket')
    p.b(0,.076,z,length,.045,.044,m,'Dado rail',.008)

def flight(p,z0,z1,w,count,run,wall=(True,False),shade='tar'):
    """Straight flight. Local x along ascent. Local d is transverse."""
    riser=(z1-z0)/count
    L=count*run
    for i in range(count):
        x=run*(i+.5);z=z0+riser*(i+1)
        p.b(x,0,z-riser/2-.088,run,w,riser+.134,'terrazzo','Cast concrete step')
        p.b(x,0,z-.019,run-.0005,w-.015,.037,'cream','Tread',.004)
        p.b(x-run/2+.012,0,z-.038,.036,w-.017,.073,shade,'Riser nosing',.003)
        for k in range(2):p.b(x-run/2+.012+k*.017,0,z+.001,.008,w-.029,.003,'tar','Groove')
    p.poly([(0,z0-.112),(L,z1-.112),(L,z1-.354),(0,z0-.354)],-w/2+.009,w/2-.009,'skim','Raking soffit')
    for k,j in enumerate((-1,1)):
        d=(w/2-.068)*j
        if wall[k]:
            p.poly([(0,z0+.166),(L,z1+.166),(L,z1-.103),(0,z0-.103)],
                   j*(w/2)-.017,j*(w/2)+.017,'pale','Skirt')
            for i in range(3):
                x=(.114+.389*i)*L; a=z0+(z1-z0)*x/L+.89
                p.rod((x,d,a),(x,d,a-.085),.011,'steel','Wall bracket')
                p.rod((x,d,a-.085),(x,d+.087*j,a-.085),.011,'steel','Wall bracket')
                p.rod((x,d+.062*j,a-.085),(x,d+.09*j,a-.085),.036,'zinc','Plate',12)
        else:
            for i in range(count):
                x=(i+.411)*run;z=z0+riser*(i+1)
                p.b(x,d,z+.378,.026,.03,.842,'white','Upright')
                p.b(x,d,z+.007,.057,.081,.014,'bead','Foot')
            for level in (.307,.547,.798):
                p.rod((.038,d,z0+level),(L-.017,d,z1+level),.013,'enamel','Infill')
        p.rod((0,d,z0+.908),(L,d,z1+.908),.028,'rail','Rounded handrail',14)
        for x,z,s in [(0,z0,-1),(L,z1,1)]:
            p.rod((x,d,z+.908),(x+s*.147,d,z+.908),.028,'rail','Landing grip',12)
            p.rod((x+s*.147,d,z+.908),(x+s*.147,d,z+.795),.026,'rail','Return',12)

def radiator(p,w,z):
    p.b(0,.081,z+.362,w,.121,.496,'white','Radiator body',.013)
    n=round(w/.037)
    for j in range(n):
        p.b((j-(n-1)/2)*w/n,.146,z+.363,.024,.016,.439,'warm','Radiator corrugation',.005)
        p.b((j-(n-1)/2)*w/n,.086,z+.613,.015,.081,.005,'nickel','Grille')
    for i in (-1,1):
        x=i*(w/2+.072)
        p.rod((x,.079,z+.009),(x,.079,z+.19),.012,'white','Tail')
        p.rod((x,.079,z+.19),(x-i*.084,.079,z+.19),.012,'nickel','Union')
        p.post(x,.079,z+.167,z+.217,.026,'steel','Valve',8)
        p.post(x,.079,z+.216,z+.298,.024,'white','Cap',14)

def refectory():
    group('08   London  •  lower ground stair')
    # Keep the approach through the games room and the existing undercroft opening.
    sl(-16.558,-13.035,9.,10.297,S-.257,S,'carpet','Half landing')
    sl(-16.576,-13.038,10.146,10.325,B-.083,G+1.013,'warm','Landing wall')
    sl(-16.687,-16.511,5.662,10.157,B,G+.866,'warm')
    sl(-13.119,-12.925,5.702,10.22,B,G+.869,'warm')
    sl(-16.512,-14.917,5.641,5.714,B+3.084,G+.862,'warm')
    sl(-14.844,-14.757,5.711,8.958,B,G-.19,'skim')
    for x in (-16.617,-13.013):
        A.b(x,-7.963,G+.911,.214,4.565,.097,'oak','Wall capping',.006)
    A.b(-15.717,-5.671,G+.911,1.635,.186,.097,'oak','Wall capping',.007)
    flight(P(-13.927,9, -pi/2),S,G,1.658,11,.299)
    flight(P(-15.655,5.711,pi/2),B,S,1.649,11,.299)
    # Blue-grey landing, restrained directional cues and a small clerestory.
    p=P(-14.82,10.141)
    heel(p,3.381,S,'tar')
    strip(p,3.324,S+.906)
    board(p.sub(.843,.01),S+1.587,.866,.221,'Dining Room','paper','char',.058)
    board(P(-15.725,5.628),G+.546,1.078,.249,'Dining Room','slip','paper',.078)
    radiator(p.sub(-.827),.98,S)
    # A low opal fitting and the blue-grey skirting follow the lower landing.
    p.b(0,.042,S+2.078,.812,.094,.106,'warm','Landing fitting',.013)
    p.b(0,.096,S+2.074,.739,.026,.073,'opal','Strip lens',.009)
    board(p.sub(.672,.004),S+1.321,.621,.135,'Lower ground','navy','vellum',.046)
    tubes(-14.659,8.132,3.913,.957,.211)
    # Recessed strip light on the return. The low stair end opens to the old refectory.
    A.b(-16.469,-7.933,.895,.102,.657,.143,'white','Batten',.006)
    A.b(-16.404,-7.933,.895,.038,.617,.102,'opal','Opal cover',.008)
    # The centre landing divider is capped on its rake, below the rail.
    q=P(-14.788,5.711,pi/2)
    q.poly([(0,G-.125),(3.233,G-.125),(3.233,G+.827),(0,G+.827)],-.048,.048,'skim','Well screen')
    q.b(1.634,0,G+.874,3.317,.144,.094,'oak','Well handrail',.007)


def courtyard_stair():
    group('09   London  •  court stairs, landing and stair window')
    # The original centreline of the two flights is retained. Upper and lower
    # thresholds are independent, so neither can clip the ascending person.
    sl(-16.991,-15.757,10.426,13.643,T-.211,T,'terrazzo','Half landing')
    sl(-13.092,-11.566,10.226,12.026,H-.194,H,'linoleum','Head landing')
    sl(-17.078,-16.939,10.307,13.777,G,7.164,'stock','Stair cheek')
    sl(-17.073,-11.493,13.633,13.796,G,3.788,'stock','Cill wall')
    sl(-17.071,-11.49,13.63,13.792,6.412,7.211,'stock','Head')
    sl(-17.047,-16.807,13.639,13.792,3.786,6.414,'stock')
    sl(-12.904,-11.456,13.636,13.798,3.786,6.413,'stock')
    p=P(-14.856,13.706,pi)
    tray(p,0,0,5.103,3.921,2.648,5,3,'mullion','glaze',.061,.101)
    p.b(0,0,3.786,4.047,.37,.089,'cream','Cill',.007)
    p.b(0,-.07,6.375,3.829,.112,.033,'steel','Top rail')
    sl(-11.637,-11.494,10.221,12.056,G,7.218,'stock','Lift wall')
    sl(-11.636,-11.49,12.03,13.631,3.278,7.22,'stock')
    sl(-17.004,-11.557,10.383,13.698,6.924,7.194,'soffit','Stair ceiling')
    # Vestibule: the second set of doors is 1.4 m wide.
    glassdoor(P(-11.511,12.839,pi/2),G,2.222,1.39)
    board(P(-11.481,12.822,pi/2),3.425,.928,.214,'LONDON','ink','paper',.092)
    sl(-17.022,-13.027,10.205,10.417,G,7.115,'skim')
    sl(-11.891,-11.437,10.242,10.436,G,7.118,'skim')
    sl(-13.027,-11.883,10.229,10.394,G,H,'skim')
    sl(-13.027,-11.888,10.221,10.412,6.483,7.122,'skim')
    # Pad the window wall internally below the cill, leaving the upper red-stock returns.
    sl(-16.939,-11.636,13.605,13.632,G,3.044,'warm','Painted dado')
    sl(-11.677,-11.635,10.434,12.026,H,6.941,'skim','Lobby lining')
    sl(-11.675,-11.633,12.017,13.633,3.276,6.929,'skim')
    sl(-13.129,-11.658,12.029,12.189,H-.039,H+.946,'warm','Stair guard')
    sl(-13.139,-11.649,12.01,12.199,H+.946,H+1.018,'oak','Guard capping',.006)
    flight(P(-13.092,12.842,pi),G,T,1.491,10,.267,(False,True))
    flight(P(-15.762,11.186),T,H,1.489,10,.267,(False,True))
    # Handrails continue around the return wall across the wall light and skirting.
    p=P(-16.936,12.004,pi/2)
    strip(p,3.09,T+.912)
    heel(p,3.075,T,'tar')
    p.b(0,.052,T+1.778,.226,.101,.489,'white','Bulkhead',.024)
    p.b(0,.126,T+1.788,.19,.06,.403,'opal','Opal diffuser',.021)
    for z,t in [(G+.94,'G'),(H+.94,'1')]:
        q=P(-11.679,11.21,-pi/2)
        if z<H:q=P(-12.239,13.602)
        q.b(0,.018,z+.642,.463,.029,.551,'navy','Floor plate',.004)
        q.title(0,.034,z+.691,t,.239,'paper')
        q.title(0,.034,z+.487,'LONDON',.038,'paper',.05,.002)
    q=P(-12.51,10.416,pi)
    q.frame(0,0,H+1.121,1.178,2.269,.058,.198,'stain','Door stop')
    q.b(0,0,H+.007,1.011,.155,.014,'steel','Threshold')
    board(q.sub(0,.123),H+2.393,.903,.158,'First floor','paper','navy',.071)
    tubes(-14.863,12.173,6.923,1.116,.293)
    tubes(-12.46,12.876,6.923,.705,.283)
    downlight(-12.42,11.185,H-.195,.127)

def bedroom_door(p,title,hand=0,w=1.,room=True):
    z=H
    for i in (-1,1):
        p.b(i*w/2,0,z+1.061,.06,.144,2.121,'stain','Lining')
        p.b(i*(w/2+.02),.085,z+1.074,.061,.031,2.152,'walnut','Architrave',.004)
    p.b(0,0,z+2.112,w+.063,.14,.066,'stain','Head')
    p.b(0,.084,z+2.145,w+.102,.031,.05,'walnut','Architrave',.003)
    if hand:
        # Open inwards. The free end is behind the wall, away from the path.
        # Local d=-y in the panel space.
        f=p.sub(hand*(w/2-.046),-.073,-hand*pi/2)
        x=-hand*(w-.089)/2
    else:f=p; x=0
    f.b(x,0,z+1.05,w-.089,.045,2.059,'maple','Veneered leaf',.004)
    for s in (-1,1):
        f.b(x,s*.025,z+.089,w-.1,.004,.132,'nickel','Kickplate')
        f.b(x,s*.026,z+1.038,w-.109,.005,.003,'ash','Veneer join')
    handle=x+(-hand if hand else 1)*(w*.5-.135)
    for s in (-1,1):
        f.b(handle,s*.027,z+1.004,.068,.018,.194,'steel','Escutcheon',.004)
        f.rod((handle,s*.035,z+1.036),(handle,s*.084,z+1.036),.011,'nickel','Lever')
        f.rod((handle,s*.084,z+1.036),(handle+(hand if hand else -1)*.119,s*.084,z+1.036),.012,'nickel','Lever')
    f.b(x,.024,z+1.534,.142,.016,.083,'warm','Plate',.002)
    if not room:f.title(x,.033,z+1.535,title,.041,'tar',lim=.129)
    else:board(p.sub(0,.091),z+2.311,.983,.145,title,'ink','paper',.069)
    for zz in (.273,1.069,1.828):f.post(x+(hand or -1)*(.5*w-.043),.015,z+zz,z+zz+.104,.012,'nickel','Butt hinge',8)
    p.b(0,.006,z+.006,w-.093,.113,.011,'bead','Threshold')

def passage():
    group('10   London  •  first floor passage')
    # Branch to the retained study-bedroom and kitchen. The slab-to-wall
    # junction follows the previous fitted furniture, not a generic floorplate.
    sl(-21.476,-11.837,.026,10.31,H-.127,H,'carpet','Corridor carpet')
    sl(-21.474,-11.83,0,10.384,6.846,7.136,'skim','Ceiling')
    sl(-20.969,-13.024,10.255,10.418,H,6.923,'skim')
    sl(-12.012,-11.839,.012,10.406,H,6.967,'skim')
    sl(-21.133,-17.243,5.985,10.386,H,6.91,'skim')
    sl(-20.939,-12.44,.028,.183,H,5.095,'stock')
    sl(-20.939,-12.44,.028,.183,6.476,7.112,'stock')
    for x in (-20.741,-17.9,-12.486):sl(x-.063,x+.064,.13,4.544,H,6.879,'skim')
    # Exactly the three real openings. Curtain returns inside the bedroom remain.
    xx=[-16.626+(i-6)*33.282/13 for i in (5,6,7)]
    L=-20.939
    for x in xx:
        sl(L,x-.634,.03,.184,5.095,6.476,'stock')
        L=x+.634
        tray(P(x,.102),0,0,5.786,1.269,1.383,2,1,'mullion','glaze',.056,.085)
        A.b(x,-.049,5.069,1.405,.369,.084,'white','Window board',.004)
        A.b(x,-.026,6.476,1.301,.11,.02,'white','Drip')
    sl(L,-12.438,.03,.184,5.095,6.476,'stock')
    for l,r in ((-20.911,-19.693),(-18.618,-15.125),(-14.009,-12.412)):
        sl(l,r,4.426,4.575,H,6.859,'skim')
        heel(P((l+r)/2,4.575,pi),r-l,H,'slip')
    sl(-20.931,-12.375,4.426,4.575,6.318,6.878,'skim')
    bedroom_door(P(-19.156,4.506,pi),'Study bedroom',-1,1.055)
    bedroom_door(P(-14.563,4.507,pi),'Shared kitchen',1,1.084)
    for i in range(3):
        q=P(-17.237,6.71+i*1.355,pi/2)
        bedroom_door(q.sub(0,.036),str(101+i),0,1.02,False)
    for y in (6.024,7.388,8.743,10.009):
        q=P(-17.243,y,pi/2)
        heel(q,.21,H,'slip')
        q.b(0,.019,H+1.08,.085,.026,.086,'warm','Switch',.004)
        q.b(0,.036,H+1.084,.037,.008,.052,'white','Rocker',.002)
    # Ceiling trunking with a right-angled return and spaced joint collars.
    A.b(-17.198,-8.124,6.693,.077,4.229,.078,'white','Trunking',.003)
    A.b(-14.623,-10.209,6.695,5.119,.077,.081,'white','Trunking',.003)
    for y in (6.088,7.36,8.632,10.142):A.b(-17.198,-y,6.69,.087,.033,.094,'pale','Join')
    A.b(-17.17,-6.045,H+1.111,.099,.114,2.222,'maple','Corner guard',.008)
    # Lengthen the visual axis beyond the last open bedroom. Small end wall
    # with an inset cork notice panel and the characteristic radiator below.
    p=P(-14.964,10.253)
    heel(P(-15.136,10.253),4.136,H,'slip')
    radiator(p,1.337,H)
    p.b(0,.028,H+1.497,1.536,.051,.956,'cork','Notice board')
    p.frame(0,.052,H+1.497,1.553,.967,.031,.024,'maple','Frame')
    for i,x in enumerate([-.581,-.351,-.108,.137,.37,.596]):
        for j in range(1+(i%2)):
            z=H+1.708-.361*j+.037*sin(i)
            paper(p,x,.056,z,.184,.268,('plum','blue','cyan','sage','cherry','ink')[(i+3*j)%6],i+j)
            p.rod((x,.053,z+.113),(x,.069,z+.113),.008,'gold','Drawing pin')
    q=P(-12.018,7.194,-pi/2)
    heel(q,5.982,H,'slip')
    strip(q,5.736,H+.916)
    q.b(0,.019,H+1.512,1.193,.033,.263,'navy','Sign')
    q.title(0,.037,H+1.517,'Kitchen',.094,'white')
    q.poly([(-.531,H+1.511),(-.451,H+1.568),(-.451,H+1.454)],.037,.041,'paper','Arrow')
    p=P(-18.965,5.985)
    heel(p,3.444,H,'slip')
    strip(p,3.238,H+.916)
    # Add a cap to the west end of the little branch, not through the door.
    sl(-21.068,-20.927,4.428,6.027,H,6.856,'skim')
    sl(-12.497,-11.966,.126,4.575,H,6.84,'skim')
    soffit(-17.214,-12.016,6.021,10.227,6.776,'warm')
    soffit(-20.913,-12.028,4.587,6.017,6.774,'warm')
    for x in (-19.488,-16.655,-13.622):tubes(x,5.306,6.769,1.12,.232)
    for y in (7.046,9.349):
        for x in (-15.986,-13.216):tubes(x,y,6.771,.681,.229)

