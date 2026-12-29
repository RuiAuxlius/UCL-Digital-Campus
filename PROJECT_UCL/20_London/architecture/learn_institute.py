"""Students’ Union UCL / The Institute Bar at 20 Bedford Way."""
from learn_parts import *
import ioe_arch as io
from ioe_arch import L4
from shapely.geometry import Polygon,box
from bartlett_ssees import extrude

F=Frame()
R=Frame(412.922,185.469,L4,atan2(1,.00714))
ways={}
def layer(name):io.edu('09 • Institute Bar / '+name)

def envelope():
    layer('Lasdun stair wing / lower returns')
    # Preserve the OSM L-shaped plan above and below the occupied storey.
    # The two-level southern strip includes the mapped open terrace.
    p={k:Polygon(w['xy']).buffer(0)for k,w in ways.items()}
    b=p[557159363];s=p[557159368];t=p[557159370]
    extrude(F,'Podium',b,-.092,L4-.016,'bwTrim')
    extrude(F,'Floor',b,L4-.016,L4,'bwLinoleum')
    extrude(F,'Upper offices',b,L4+3.321,10.115,'ioeGunmetal')
    extrude(F,'Cap',b,10.115,10.228,'bwSlab')
    # Cut the rear band of the two-storey wing and leave the south and east
    # roof terrace accessible from the actual exterior double flight.
    fore=s.intersection(box(395,160,420,193.413))
    back=s.intersection(box(395,193.413,420,216))
    extrude(F,'External deck solid',fore,-.086,L4-.038,'ioeGunmetal')
    extrude(F,'Street podium',t,-.083,L4-.038,'ioeGunmetal')
    for q in (fore,t):extrude(F,'Stone terrace',q,L4-.038,L4,'bwSlab')
    extrude(F,'Return',back,-.051,7.064,'ioeGunmetal')
    extrude(F,'Roof',back,7.064,7.158,'bwSlab')
    def skin(f,x,X,z,Z,n):
        step=(X-x)/n
        h=Z-z
        f.b((x+X)*.5,-.026,(z+Z)*.5,X-x,.032,h-.067,'bwIron','Panelling')
        f.b((x+X)*.5,-.053,(z+Z)*.5,X-x-.056,.048,h*.692,'glass','Ribbon')
        for i in range(n+1):
            u=x+i*step
            f.b(u,-.089,(z+Z)*.5,.056,.138,h-.011,'bwBlack','Joint')
            f.b(u,-.167,(z+Z)*.5,.024,.033,h-.098,'bwPewter','Cap')
        for h1 in(.241,.654,.878):f.b((x+X)*.5,-.107,z+h1*h,X-x,.083,.044,'bwBlack','Sill')
    for j in (0,1):
        skin(Frame(416.341,201.039,0,pi/2),-6.911,10.267,j*3.516,(j+1)*3.516,11)
        skin(Frame(416.371,193.396,0),-3.483,.007,j*3.511,(j+1)*3.511,3)
    skin(Frame(418.341,164.454,0,pi/2),0,10.564,.247,3.634,8)
    skin(Frame(397.881,160.598),0,24.198,.023,3.716,18)
    skin(R,-16.528,8.489,3.353,6.215,16)
    skin(R.sub(-16.549,.055,0,-pi/2),-15.617,0,3.357,6.226,10)
    f=R
    layer('Bronze framing / glazed doors')
    f.b(-3.809,.048,3.089,25.006,.196,.486,'bwIron','Outer fascia')
    for x,X in ((-16.559,-1.182),(1.182,8.51)):
        N=round((X-x)/1.577)
        f.curtain((x+X)*.5,0,X-x,.059,2.961,N,'bwBlack',mid=1.472,name='Slim bronze glazing',th=.074)
        for j in range(N+1):
            u=x+j*(X-x)/N
            f.b(u,-.067,1.744,.021,.042,2.941,'bwPewter','Bronze bead')
            if j%2==0:
                f.b(u,.174,1.67,.296,.274,3.351,'bwSlab','Exposed column')
                f.b(u,.316,1.527,.166,.013,2.916,'bwPewter','Board joint')
        f.b((x+X)/2,-.087,.129,X-x,.184,.214,'bwIron','Sill')
    f.curtain(-16.531,0,.16,.048,3.021,1,'bwBlack')
    f.sub(-16.528,0,0,-pi/2).curtain(-7.819,0,15.635,.018,3.22,10,'bwIron',mid=1.472)
    f.glazeddoor(2.229,2.481,'bwIron')
    f.b(0,0,2.807,2.481,.166,.448,'bwBlack','Header')
    f.text('THE INSTITUTE',0,-.091,2.815,.192,'bwPale')
    f.b(-4.019,3.104,3.312,24.824,6.031,.132,'bwSoot','Exposed soffit')
    f.b(-1.321,6.128,1.614,19.123,.138,3.357,'stSalt','Lining')
    f.b(8.352,3.073,1.622,.163,6.076,3.392,'bwSlab','Rear wall')
    f.b(-13.821,10.58,1.613,5.63,.234,3.314,'bwIron','Rear return')
    f.b(-10.998,8.334,1.613,.129,4.477,3.303,'stSalt','Return wall')
    f.b(-13.804,12.721,1.666,5.509,4.153,3.37,'stIvory','Non-public')
    # Suspended acoustic rafts alternating with cable baskets and track spots.
    for j in range(9):
        x=-15.007+j*2.724
        for v in (1.074,3.132,5.174):
            f.b(x,v,3.041,2.156,1.282,.078,'stSalt','Raft')
            for s in(-1,1):
                f.c(x+s*.799,v,3.164,.009,.241,'stSteel','Support',5)
        f.b(x,3.089,2.989,.067,5.853,.069,'bwBlack','Track')
        for v in (1.961,4.288):
            f.c(x+.792,v,2.912,.067,.191,'bwBlack','Lamp',10,.089)
            f.c(x+.792,v,2.811,.061,.021,'opalWarm','Spot',10)
    for i,y in enumerate((1.951,4.294)):
        for j in range(3):f.rod((-16.326,y+j*.068,3.031),(8.237,y+j*.068,3.031),.031,'bwIron'if j!=1 else 'bwPewter','Cable tray',7)
        f.rod((-16.246,y-.229,3.148),(8.219,y-.229,3.148),.123,'bwAluminium','Extract',10)
        for j in range(14):
            u=-15.322+j*1.708
            f.rod((u,y-.229,3.148),(u+.049,y-.229,3.148),.131,'bwBlack','Tie',10)
    for u in(-15.023,-10.725,-5.898,-1.197,3.326,6.791):
        f.light('IOE • Institute',(u,2.907,2.683),89,3.742,2.117,None,(1,.877,.724))
    # Seen in the venue photos: large alternating linoleum wedges.
    for i in range(9):
        x=-16.246+i*2.628
        f.slab([(x,.193),(x+2.617,.193),(x+2.617,3.582)],.001,.012,'bwIron' if i%2 else 'bwFloor','Linoleum')
        f.slab([(x,3.582),(x,6.038),(x+2.563,6.038)],.002,.011,'bwFloor' if i%2 else 'bwBlack','Linoleum')
    for x in (-11.227,-4.712,2.114):
        f.b(x,3.464,1.605,.293,.316,3.278,'bwSlab','Shuttered post')
        f.b(x,3.447,.116,.311,.338,.209,'bwIron','Skirting')

def cushion(f,x,y,z,w,d,h,r,m,t=0.,name='Leather cushion'):
    # Shared vertices at each turn of a padded, double-curved upholstered panel.
    # Edge stations support the rolling seam. One mesh is instanced per colour.
    verts=[];polys=[];index={}
    cuts=(-1,-.93,-.69,0,.69,.93,1)
    def v(ids):
        if ids in index:return index[ids]
        unit=[cuts[k] for k in ids]
        a,b,c=[u*e*.5 for u,e in zip(unit,(w,d,h))]
        hub=[max(-e*.5+r,min(e*.5-r,p))for p,e in zip((a,b,c),(w,d,h))]
        vec=[p-p0 for p,p0 in zip((a,b,c),hub)]
        mag=sqrt(sum(q*q for q in vec))
        a,b,c=[p+q*r/mag for p,q in zip(hub,vec)]
        # Slight stuffing at both faces and a reclined back.
        u,vv,zz=unit
        b+=.018*vv*(1-u*u)*(1-zz*zz)+t*c
        c+=.012*zz*(1-u*u)*(1-vv*vv)
        a+=.009*u*(1-zz*zz)*(1-vv*vv)
        index[ids]=len(verts)
        verts.append(f.p(x+a,y+b,z+c))
        return index[ids]
    for axis in range(3):
        for side in (0,6):
            for j in range(6):
                for k in range(6):
                    quad=[]
                    for j1,k1 in((j,k),(j+1,k),(j+1,k+1),(j,k+1)):
                        ix=[0]*3;ix[axis]=side;ix[(axis+1)%3]=j1;ix[(axis+2)%3]=k1
                        quad.append(v(tuple(ix)))
                    polys.append(tuple(quad if side else reversed(quad)))
    g.mesh(name,verts,polys,m,True)

def fittings():
    f=Frame()
    with g.prototype('IOE | yellow chair'):
        for s in(-1,1):
            filament(f,[(s*.246,-.234,0),(s*.185,-.119,.434),(s*.188,.151,.441),
                (s*.216,.208,.715),(s*.235,.243,.811)],.015,'bwHoney','Yellow tube')
            filament(f,[(s*.241,.258,0),(s*.169,.141,.351),(s*.19,.042,.4)],.014,'bwHoney','Leg')
        f.rod((-.181,-.074,.259),(.181,-.074,.259),.012,'bwHoney','Bend',7)
        f.b(0,-.02,.443,.424,.409,.044,'bwBeech','Ply seat',r=.018)
        for h in(.596,.712,.799):
            f.b(0,.18+h*.067,h,.458,.037,.076,'bwBeech','Ply back',r=.019)
            for x in(-.178,.178):f.bulb(x,.157+h*.067,h,.009,'bwIron','Rivet',6)
    with g.prototype('IOE | round table'):
        f.c(0,0,.734,.519,.054,'bwBeech','Circular table',24)
        f.c(0,0,.366,.057,.694,'bwBlack','Pedestal',9)
        f.c(0,0,.024,.276,.038,'bwIron','Base',14)
        for j in range(3):
            t=(j+.05)*tau/3;f.place('IOE | yellow chair',.763*sin(t),.768*cos(t),.006,-t)
    for name,m in (('red','bwClaret'),('green','bwViridian'),('lavender','bwLilac')):
        with g.prototype('IOE | sofa '+name):
            f.b(0,0,.216,1.724,.813,.166,'bwWalnut','Base',r=.034)
            for j in(-1,1):
                a=j*.84
                cushion(f,a,0,.486,.149,.793,.584,.041,m,name='Arm')
                cushion(f,j*.39,-.081,.386,.764,.641,.191,.051,m,name='Seat')
                cushion(f,j*.39,.292,.709,.763,.234,.561,.057,m,.111,'Back cushion')
                x=j*.39
                # Welt follows the front crease and the top of each loose back.
                filament(f,[(x-.364,-.393,.414),(x-.326,-.396,.422),
                    (x,-.413,.423),(x+.324,-.396,.422),(x+.365,-.393,.414)],.0047,m,'Seat piping',5)
                filament(f,[(x-.364,.169,.551),(x-.364,.214,.896),
                    (x-.333,.226,.963),(x,.232,.973),(x+.333,.226,.963),
                    (x+.364,.214,.896),(x+.364,.169,.551)],.005,m,'Back piping',5)
                for s in(-1,1):f.b(j*.763,s*.311,.086,.067,.067,.162,'bwBeech','Leg')
            f.b(0,.178,.417,1.62,.129,.218,m,'Under back')
    with g.prototype('IOE | steel tap'):
        f.c(0,0,.232,.041,.468,'bwAluminium','Font',12)
        f.rod((0,-.031,.378),(0,-.15,.342),.018,'bwAluminium','Spout',8)
        f.c(0,-.146,.31,.012,.084,'bwIron','Nozzle',7)
        f.rod((0,0,.418),(0,.081,.585),.018,'bwBlack','Handle',8)
        f.rod((0,-.04,.443),(0,-.103,.443),.069,'bwPewter','Badge',13)
        f.rod((0,-.107,.443),(0,-.116,.443),.056,'bwOcean','Label',13)
    with g.prototype('IOE | bar shelf'):
        for j in range(3):
            f.b(0,.053,.399*j,1.418,.278,.047,'bwBlack','Bar shelf')
            f.b(0,.061,.028+.399*j,1.281,.092,.021,'opalWarm','Lamp')
            for k in range(9):
                if (j+k)%7:f.place('IOE | drink '+str((j*2+k//2)%4),(k-4)*.151,.021,.03+.399*j,0,1.216)
    with g.prototype('IOE | picnic'):
        for s in(-1,1):
            for x in(-.613,.613):
                f.bar((x,.541*s,.0),(x,-.311*s,.716),.086,.099,'bwIron','Cross leg')
                f.b(x,.342*s,.344,.071,.648,.091,'bwBlack','Spreader')
            for j in range(2):f.b(0,s*(.486+.122*j),.428,1.736,.112,.069,'bwIron','Timber seat')
        for k in range(5):f.b(0,(k-2)*.138,.716,1.789,.127,.063,'bwIron','Top',r=.006)
        f.c(0,0,.751,.037,.019,'bwPewter','Umbrella socket')


def bar():
    layer('Fluted counter / draught, pizza and back bar')
    f=R
    x=-6.024;w=7.847
    a=f.sub(x,4.16,.01)
    a.b(0,.038,.483,w,.748,.947,'bwBlack','Dark counter')
    a.b(0,0,1.014,w+.043,.898,.103,'bwBlack','Worktop',r=.013)
    for i in range(101):
        a.b((i-50)*.077,-.363,.529,.038,.053,.84,'bwWalnut','Timber rib')
    a.b(0,-.337,.073,w+.008,.086,.134,'bwIron','Kick')
    a.b(0,1.693,.56,w,.438,1.046,'bwIron','Back counter')
    a.b(0,1.816,1.871,w,.067,1.659,'bwGlass','Mirror')
    for i in range(5):
        x=(i-2)*1.49
        a.place('IOE | bar shelf',x,1.588,1.093)
        a.b(x-.721,1.602,1.811,.062,.352,1.698,'bwBlack','Shelf post')
        a.b(x,1.431,.532,1.329,.068,.828,'bwBlack','Dark door')
        a.b(x,1.386,.533,1.277,.049,.748,'bwDoor','Cooler')
    for u in (-2.628,1.384):
        a.b(u,-.18,1.079,1.269,.272,.017,'bwAluminium','Drip tray')
        for j in range(6):a.place('IOE | steel tap',u+(j-2.5)*.194,-.018,1.089)
        for k in range(28):a.b(u+(k-13.5)*.043,-.187,1.094,.011,.226,.006,'bwBlack','Grille')
    for x in(-.959,2.848):a.place('IOE | terminal',x,.007,1.081)
    a.b(0,1.376,2.731,7.983,.918,.366,'bwIron','Soffit')
    a.b(0,1.218,2.539,7.289,.093,.031,'opalWarm','Backlight')
    a.b(-.033,-.019,1.076,.662,.404,.017,'bwWalnut','Serving board')
    a.place('IOE | pie',-.086,-.019,1.095)
    for t in(-1,1):
        p=a.sub(t*3.58,1.261,1.764)
        p.b(0,0,0,.737,.116,1.571,'bwIron','Frame')
        p.b(0,-.068,0,.681,.037,1.507,'bwBlack','Menu')
        p.text('INSTITUTE',0,-.101,.614,.109,'bwHoney')
        p.text('KITCHEN',0,-.096,.453,.097,'stSnow')
        p.text('Pizza',0,-.107,-.463,.118,'bwPale')
        p.rod((0,-.126,.038),(0,-.136,.038),.289,'bwPale','Chalk graphic',18)
        p.rod((0,-.141,.038),(0,-.151,.038),.252,'bwTangerine','Chalk graphic',18)
        for i in range(12):
            x=.189*sin(i*2.4);z=.031+.143*cos(i*2.4)
            p.rod((x,-.156,z),(x,-.166,z),.034,'bwPine' if i%2 else 'bwHoney','Topping',7)
    for x in(-2.311,1.572):a.light('IOE • bar',(x,.749,2.416),29,2.636,.535,(x,1.609,1.28),(1,.826,.604))
    layer('Lounge / music and pool')
    for j,x in enumerate((-10.346,-7.741,-5.209,-2.521,2.546)):
        f.place('IOE | round table',x,1.582,.017,pi*.127*(1+j%2))
    for j,(x,y,a) in enumerate(((3.079,5.536,0),(5.106,5.536,0),(-12.269,4.823,-pi/2),
                               (-15.433,4.835,pi/2),(-12.281,7.57,-pi/2),(-15.442,7.593,pi/2))):
        f.place('IOE | sofa '+('green' if j<2 else 'red' if j<4 else 'lavender'),x,y,.012,a)
    f.b(4.107,4.626,.566,2.959,.684,.059,'bwBeech','Coffee table',r=.011)
    for x in(3.078,5.209):f.c(x,4.626,.28,.076,.524,'bwIron','Pedestal')
    for y in (4.831,7.606):
        f.b(-13.863,y,.568,1.417,1.182,.046,'bwBeech','Coffee table')
        f.c(-13.863,y,.278,.092,.527,'bwIron','Pedestal')
    # The venue photos show an oak partition to the smaller seating bay,
    # alternating grey vinyl floor strips, dark trim and a society pinboard.
    for j in range(4):
        f.b(-13.827,6.199,.275+j*.227,5.211,.104,.208,'bwBeech','Slatted screen')
    for x in(-16.328,-13.841,-11.329):
        f.b(x,6.255,.55,.052,.082,1.086,'bwTrim','Post')
    f.b(-13.818,10.428,1.637,5.226,.063,3.153,'stIvory','Pale rear wall')
    f.b(-13.828,10.381,.104,5.279,.041,.156,'bwIron','Skirting')
    for i,x in enumerate((-15.392,-12.201)):
        a=f.sub(x,10.313,1.783)
        a.b(0,0,0,1.011,.041,1.247,'bwBeech','Frame')
        a.b(0,-.027,0,.961,.023,1.182,'bwSoot','Pinboard')
        for j in range(3):
            for k in range(3):
                p=a.sub((j-1)*.289,-.046,(k-1)*.359)
                p.b(0,0,0,.262,.012,.342,('bwTangerine','bwPale','bwHoney','bwMerlot','bwSky','bwFir')[(3*j+2*k+i)%6],'Flyer')
                p.rod((0,-.011,.033),(0,-.018,.033),.081,'stSnow','Badge',10)
                p.b(-.019,-.017,-.092,.19,.011,.019,'bwIron','Event')
                p.b(-.047,-.017,-.122,.129,.011,.009,'stIvory','Date')
    for k in range(2):
        for j in range(2):
            x=-15.047+k*2.332;y=6.541+j*1.924
            f.slab([(x-1.146,y),(x+1.157,y),(x-1.146,y+1.901)],.002,.012,'bwFloor','Vinyl inlay')
    for y in(4.805,7.677):
        for j in range(3):
            x=-14.263+j*.338;v=y+(-1)**j*.188
            f.c(x,v,.597,.057,.006,'bwHoney','Coaster',13)
            if j==1:continue
            f.c(x,v,.675,.028,.151,'clearPane','Pint glass',15,.046)
            f.c(x,v,.659,.027,.118,'bwUmber','Drink',13,.039)
            f.c(x,v,.721,.04,.014,'stIvory','Head',13)
    a=f.sub(8.183,3.466,.016,-pi/2)
    for i in range(3):
        for j in range(3):
            x=(i-1)*.362;z=.427+j*.579
            a.b(x,0,z,.359,.237,.573,'bwIron','Locker')
            a.b(x,-.122,z,.349,.022,.559,'bwHoney','Locker door')
            a.b(x-.102,-.151,z,.067,.038,.113,'bwPewter','Latch')
            for k in range(3):a.b(x,-.14,z+.137+k*.022,.163,.012,.007,'bwIron','Vent')
    for i in range(6):
        u=.862+.112*i
        a.rod((u,-.061,.021),(u,-.101,1.438),.021,'bwBeech','Cue',7,.008)
        a.c(u,-.067,.202,.021,.346,'bwWalnut','Handle',7)
    for z in(.083,1.097):a.b(1.148,-.102,z,.796,.191,.077,'bwTrim','Cue rack')
    # A quiet game of pool and a lecture-style setup for a student jazz night.
    q=f.sub(5.882,1.948,.012)
    q.b(0,0,.679,2.351,1.325,.344,'bwBlack','Pool table',r=.057)
    q.b(0,0,.866,2.219,1.189,.042,'bwPine','Cloth')
    for x in(-1.166,1.166):
        q.b(x,0,.879,.093,1.37,.079,'bwWalnut','Short cushion')
        for y in(-.618,.618):
            q.b(x*.787,y*.65,.338,.211,.179,.654,'bwBlack','Trestle')
    for y in(-.631,.631):
        q.b(0,y,.879,2.337,.093,.079,'bwWalnut','Long cushion')
        for x in(-1.097,0,1.097):q.c(x,y,.923,.068,.019,'bwBlack','Pocket',10)
    for j in range(5):
        for i in range(j+1):q.bulb(.332+.052*j,.063*(i-j/2),.917,.03,'bwColour' if (i+j)%2 else 'bwHoney','Ball',7)
    q.bulb(-.562,.178,.919,.031,'stIvory','Cue ball',7)
    q.rod((-.916,-.478,.918),(.581,-.401,.912),.016,'bwBeech','Cue',9,.006)
    for i,x in enumerate((-13.736,-8.732,6.441)):
        a=f.sub(x,10.401 if i==0 else .502,1.977,0 if i==0 else pi)
        a.b(0,.044,0,1.864,.138,1.074,'bwBlack','Digital display')
        a.b(0,-.038,0,1.782,.027,.991,'bwOcean','Display')
        for j in range(6):
            t=tau*j/6
            a.rod((.488+.216*sin(t),-.062,.227*cos(t)),(.488+.216*sin(t),-.069,.227*cos(t)),.156,'bwHoney'if j%2 else 'stSnow','Stage lights',11)
        a.text('JAZZ',-.301,-.084,.187,.312,'stSnow')
        a.text('JAM',-.348,-.089,-.162,.319,'bwHoney')
        a.text('THE INSTITUTE',-.341,-.092,-.382,.062,'bwLight')
    for y in (7.039,9.383):
        f.b(-13.817,y,3.023,3.836,1.741,.069,'stSalt','Acoustic cloud')
        f.b(-13.817,y-.785,2.934,4.423,.064,.066,'bwBlack','Track')
        for x in(-15.327,-13.827,-12.327):
            f.c(x,y-.785,2.839,.069,.138,'bwIron','Spot',10)
            f.c(x,y-.785,2.758,.067,.027,'opalWarm','Lamp',10)
    f.light('IOE • lounge',(-13.849,7.308,2.749),142,3.393,4.472)

def terrace():
    layer('Roof terrace / benches and awning')
    f=R
    for i in range(30):f.b(-10.171+i*.612,-2.782,.003,.011,5.36,.006,'bwTrim','Slab joint')
    for i in range(9):f.b(-1.343,-.251-i*.601,.003,17.729,.014,.005,'bwTrim','Slab joint')
    for j,x in enumerate((-9.019,-6.625,-4.186,2.502,5.369)):
        f.place('IOE | picnic',x,-1.212,.022,0)
        if j==2:
            f.c(x,-1.208,1.39,.022,2.778,'bwPewter','Parasol post',9)
            f.c(x,-1.208,2.413,1.441,.351,'bwIron','Parasol',10,.117)
            f.c(x,-1.208,2.667,.047,.118,'bwPewter','Finial',7)
    for i in range(5):
        x=-9.045+i*2.557
        f.b(x,-5.047,.393,2.376,.486,.793,'bwIron','Planter',r=.033)
        f.b(x,-5.047,.801,2.321,.449,.021,'stEarth','Soil')
        for j in range(5):f.place('Institute • trailing ivy',x+(j-2)*.432,-5.039,.819,j*.548,.931)
    f.balustrade(-10.241,-5.386,6.397,-5.386,.013,.013,'bwBlack')
    f.balustrade(-10.241,-5.386,-10.241,-.283,.013,.013,'bwBlack')
    for k in range(8):
        x=-15.181+k*3.072
        f.b(x,-.16,2.386,.383,.309,.159,'bwBlack','Sconce')
        f.b(x,-.25,2.288,.301,.177,.047,'opalWarm','Lens')
    # Two flights joining mapped points 868884109 / 110 / 105.
    layer('Thornhaugh Street / terrace stairs')
    F.b(420.333,184.721,.043,3.326,17.9,.085,'bwFloor','Lower walk')
    F.b(421.093,175.942,.046,4.818,1.431,.094,'bwSlab','Footway')
    F.b(423.428,166.651,.046,1.421,19.574,.094,'bwSlab','Walk')
    F.b(419.104,198.431,1.797,4.415,2.711,.369,'bwSlab','Turn')
    F.b(419.116,198.417,1.993,4.43,2.709,.033,'bwPavement','Treads')
    for ix,(x,y,Y,z,Z) in enumerate(((420.317,193.666,197.108,.087,2.007),(417.916,197.094,193.39,2.007,L4))):
        for i in range(12):
            v=y+(i+.5)*(Y-y)/12;h=z+(Z-z)*(i+1)/12
            F.b(x,v,h-.134,2.012,abs(Y-y)/12,.266,'bwSlab','Terrace step')
            F.b(x,v+.109*(1-2*ix),h+.003,1.997,.047,.006,'stSteel','Edge strip')
        F.bar((x,y,z-.116),(x,Y,Z-.116),2.014,.193,'bwSlab','Stair waist')
        for s in(-1,1):
            u=x+s*.987
            F.balustrade(u,y,u,Y,z+.048,Z+.064,'bwIron',h=.947)
            F.bar((u,y,z+.698),(u,Y,Z+.712),.046,.051,'bwPewter','Lower bar')
    F.balustrade(416.989,197.113,416.989,199.71,2.009,2.009,'bwIron')
    F.balustrade(416.989,199.71,421.269,199.71,2.009,2.009,'bwIron')
    F.balustrade(421.269,199.71,421.269,197.133,2.009,2.009,'bwIron')
    F.b(418.421,192.621,L4-.195,1.129,1.614,.393,'bwSlab','Top landing')
    F.b(418.588,192.834,L4-1.983,.514,1.156,3.769,'bwTrim','Return')
    F.b(419.413,191.754,1.639,.213,.214,3.258,'bwIron','Signpost')
    F.b(419.448,191.67,2.67,.702,.147,1.323,'bwBlack','Blade')
    F.text('THE',419.449,191.579,2.941,.112,'stSalt')
    F.text('INSTITUTE',419.453,191.579,2.727,.107,'bwHoney')
    F.text('BAR',419.449,191.579,2.488,.146,'stSalt')
    F.text('UPSTAIRS',419.449,191.579,2.187,.074,'bwLight')

def tours():
    path=[(420.383,157.335,.069),(422.366,156.464,.047),(423.228,157.013,.095),(423.493,175.045,.09),
        (423.328,175.681,.09),(422.831,175.863,.09),(419.649,175.862,.09),(419.44,176.312,.09),(419.521,177.318,.09),
        (420.216,177.646,.09),(420.315,183.268,.09),(420.331,193.671,.174),(420.302,197.127,2.011),
        (420.287,198.482,2.011),(419.997,198.77,2.011),(418.313,198.702,2.011),(417.992,198.429,2.011),
        (417.932,197.088,2.1),(417.863,193.411,L4),(417.576,190.473,L4)]
    F.walk('The Institute Bar | Thornhaugh Street to the roof terrace',path+[R.p(x,y,0)for x,y in (
        (3.382,-3.677),(1.09,-3.473),(.133,-2.668),(.012,-1.297),(.018,.442),(-.034,1.739),(-.688,2.794))])
    R.walk('The Institute Bar | kitchen, counter and sofas',[(x,y,.018)for x,y in (
        (-.688,2.794),(-2.211,2.904),(-4.057,2.866),(-5.118,2.827),(-9.107,2.856),(-11.554,2.722),(-13.807,2.645),(-13.828,3.249))])
    R.walk('The Institute Bar | through to the pool table',[(x,y,.018)for x,y in (
        (-.688,2.794),(.664,2.934),(1.416,2.826),(2.726,2.817),(4.211,3.289),(6.762,3.579))])
    F.shot(966,'Institute Bar | terrace stair',(421.17,189.545,1.782),(418.596,196.019,2.521),21)
    for i,n,e,t,l in (
        (967,'Roof terrace',(-8.081,-4.263,1.664),(.751,-1.384,1.521),21),
        (968,'Yellow chairs',(-.927,2.558,1.573),(-8.542,3.071,1.237),20),
        (969,'Back bar',(-7.462,2.731,1.602),(-6.619,5.412,1.564),20),
        (970,'Games room',(2.41,4.086,1.665),(6.113,1.913,1.044),22),
        (971,'Lounge',(-14.73,2.292,1.616),(-13.609,5.732,1.126),21)):
        R.shot(i,'Institute Bar | '+n,e,t,l)

def build():envelope();fittings();bar();terrace();tours()

