"""16 Taviton Street / Short & Associates, 2005.

Plate 205 of the Survey of London depicts the 2002 proposal. Note the
important change to straight runs across the library after the published
proposal (Pitman, pp.17–20). Dimensions not verified on site are estimates.
"""
from bartlett_parts import *
from bartlett_studio import booklet
from shapely.geometry import Polygon,box as rect
from shapely import constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

S=Frame(18.196,164.905,0,pi)
P='42 SSEES / '
G=.697; LG=-2.749
L=(G,4.157,7.412,10.647,13.92,17.194,20.814)
# Normalized to the width of the OSM frontage. Rear hemicycle and lightwell share a centre line.
CY=12.251
VOID=[(-2.242,8.426),(2.242,8.426),(3.606,10.831),(1.388,14.744),(-1.388,14.744),(-3.606,10.831)]
SHAFT=[(-2.803,9.646),(2.803,9.646),(0,14.728)]
SLOT=rect(4.626,12.032,7.716,16.982)
Y0=12.032;Y1=15.021;Y2=15.858;X1=5.372;X2=6.961
BAY=2.339
STAIR_START=2.427;STAIR_END=8.003;STAIR_Y=1.424;STAIR_D=1.454
EXCAVATION=(9.445,144.902,-3.406,26.949,161.473,.371)

def carve_surface(func):
    """Wrap only the existing 010 axis-aligned background. Split the city
    slab into four solid strips to keep the basement open to the lightwell.
    Decoupled from landscaping, roads, and all other project geometry.
    """
    if getattr(func,'ssees_split',False):return func
    def split(n,c,size,m,*args,**kw):
        if n not in ('Paved city','Test ground'):return func(n,c,size,m,*args,**kw)
        x,y,z=c;w,d,h=size
        a,b,_,A,B,_=EXCAVATION
        if not(x-w/2<a<A<x+w/2 and y-d/2<b<B<y+d/2):return func(n,c,size,m,*args,**kw)
        for u,v,U,V in ((x-w/2,y-d/2,a,y+d/2),(A,y-d/2,x+w/2,y+d/2),(a,y-d/2,A,b),(a,B,A,y+d/2)):
            func(n,((u+U)/2,(v+V)/2,z),(U-u,V-v,h),m,*args,**kw)
    split.ssees_split=True
    return split

def extrude(f,n,shape,a,b,m,vertical=False):
    # All rooflights, floors and the front wall have actual open geometry.
    if shape.is_empty:return
    if shape.geom_type!='Polygon':
        for p in getattr(shape,'geoms',()):extrude(f,n,p,a,b,m,vertical)
        return
    q=orient(shape,sign=1)
    v=[];faces=[];lookup={}
    def idx(point,h):
        x,y=point;k=(x,y,h)
        if k not in lookup:
            lookup[k]=len(v);v.append(f.p(x,h,y) if vertical else f.p(x,y,h))
        return lookup[k]
    for part in constrained_delaunay_triangles(q).geoms:
        ring=list(orient(part,sign=1).exterior.coords)[:-1]
        faces.append(tuple(idx(p,a) for p in reversed(ring)))
        faces.append(tuple(idx(p,b) for p in ring))
    for ring in [q.exterior]+list(q.interiors):
        points=list(ring.coords)
        for u,w in zip(points,points[1:]):faces.append((idx(u,a),idx(w,a),idx(w,b),idx(u,b)))
    if vertical:faces=[tuple(reversed(face)) for face in faces]
    g.mesh(n,v,faces,m)

def plan(lightwell=True,floor=0):
    if floor==-1:
        return rect(-8.744,3.427,8.744,20.004)
    if floor==0:
        p=[(-9.143,.312),(9.121,.312),(9.121,11.221)]
        p.extend([(9.131*cos(i*pi/44),11.221+9.234*sin(i*pi/44)) for i in range(1,45)])
    else:
        p=[(-15.955,.347),(15.382,.347),(15.382,4.471),(13.497,4.471),(13.497,11.935),(14.779,11.935)]
        p.extend([(-.39+15.169*cos(i*pi/36),11.935+15.507*sin(i*pi/36)) for i in range(1,37)])
        p.extend([(-15.559,4.229),(-15.955,4.229)])
    q=Polygon(p)
    return q.difference(Polygon(VOID)) if lightwell else q

def arch(x,z,width,spring,rise,n=17):
    return [(x-width*.5,z),(x+width*.5,z)]+[(x+width*(.5-i/n),spring+rise*4*i/n*(1-i/n)) for i in range(n+1)]
def archhead(f,x,y,w,H,rise,d,mat,n=18,stone='btBrindle'):
    # Radial skewbacks and a thin lead drip.
    def arc(j,h=0):
        u=j/n
        return x+(w+2*h)*(u-.5),H+rise*4*u*(1-u)+h
    for i in range(n):
        f.section([arc(i+.023),arc(i+.976),arc(i+.976,d),arc(i+.023,d)],y-.082,y+.032,mat if i%4 else stone,'Segmental arch')
        a,b=arc(i),arc(i+1);f.bar((a[0],y-.072,a[1]),(b[0],y-.072,b[1]),.056,.035,'btOxide','Drip')
def slit(f,x,z,w,H,mat='btMill',glass='clearPane',pair=False):
    f.b(x,.297,z+H/2,w,.026,H,glass,'Recessed punched light')
    for s in (-1,1):
        f.b(x+s*(w/2-.024),.286,z+H*.5,.049,.129,H,mat,'Rebate')
    f.b(x,.292,z+H-.03,w,.117,.06,mat,'Head')
    f.b(x,.124,z+.013,w+.055,.348,.055,'btZinc','Pressed sill')
    f.b(x,-.048,z-.017,w+.024,.035,.052,'btOxide','Drip')
    if pair:f.b(x,.222,z+H/2,.051,.213,H,'btDull','Post')
def portal_rail(f,x,w,H,rise):
    # Open ironwork in the two carriage arches and around the central fanlight.
    for i in range(1,38):
        u=i/38;z=H+rise*4*u*(1-u)
        f.c(x+(u-.5)*w,.127,z/2,.013,z-.061,'btMill','Gate picket',6)
    for j in (.187,1.501,H-.046):f.b(x,.14,j,w,.114,.076,'btMill','Gate rail')
    f.b(x,.141,H*.5,.092,.115,H,'btSmoke','Meeting stile')
def facade():
    f=S;holes=[]
    g.group(P+'01 Taviton Street / Fourteen chimneys and layered cornice')
    for i in range(-6,7):
        x=i*BAY
        holes.append(rect(x-.799,13.074,x+.799,15.841))
        slit(f,x,13.074,1.598,2.767,'btDull','btFacade')
        holes.append(rect(x-.377,11.115,x+.377,12.11))
        slit(f,x,11.115,.754,.995,glass='btGlaze')
        if abs(i)<=2:
            holes.append(rect(x-.499,8.355,x+.499,10.066))
            slit(f,x,8.355,.998,1.711,'btDull','btGlaze')
            archhead(f,x,.025,1.03,10.065,.057,.162,'btStock',10)
        if i==0:continue
        # The split pairs track the sweep of the stairs. Outer pane is taller.
        j=abs(i)-1;s=1 if i>0 else -1
        H=(5.94,6.348,7.345,8.533,9.82,9.131)[j]
        bottom=(3.761,4.204,5.229,6.385,7.608,6.983)[j]
        for side in (-1,1):
            u=x+side*.319*s;z=bottom+(.626 if side<0 else -.073)
            holes.append(rect(u-.312,z,u+.312,H))
            slit(f,u,z,.624,H-z,'btDull','clearPane' if j<3 else 'btGlaze')
        f.b(x,.297,(H+bottom)*.5,.037,.184,H-bottom+.19,'btOxide','Split mullion')
        f.b(x,.081,H-.697,.042,.087,1.662,'brushedMetal','Mullion fin')
        archhead(f,x,.022,1.298,H,.078,.197,'btStock',13)
        z=(1.245,1.938,2.986,4.008,4.67,3.99)[j]
        holes.append(rect(x-.351,z,x+.351,z+.998))
        slit(f,x,z,.702,.998,glass='clearPane' if j<3 else 'btFacade')
    for sign in (-1,1):
        x=sign*11.344;w=4.6;H=3.39;r=.68
        holes.append(Polygon(arch(x,-.116,w,H,r)))
        archhead(f,x,0,w,H,r,.325,'btBrindle',31,'btStock')
        archhead(f,x,-.008,w+.658,H+.336,r,.173,'btStock',35)
        portal_rail(f,x,w,H,r)
        # Foot access at the base of each stair.
        u=sign*7.367
        holes.append(Polygon(arch(u,-.104,2.14,2.109,.385)))
        archhead(f,u,-.01,2.14,2.109,.385,.245,'btBrindle',17,'btStock')
        f.b(u,.263,1.194,2.143,.165,2.523,'btSmoke','Side door recess')
        f.b(u,.179,1.146,1.806,.049,2.15,'btDull','Service door')
        for k in range(18):f.b(u-.841+.1*k,.136,.78,.038,.053,1.372,'btMill','Louvre')
        x=14.743*sign
        holes.append(rect(x-.441,1.172,x+.441,2.114))
        slit(f,x,1.172,.882,.942,glass='btDull')
        for k in range(7):f.b(x-.34+.114*k,.103,1.625,.018,.078,.898,'btSmoke','Grille')
    holes.append(Polygon(arch(0,-.103,2.064,5.401,.245)))
    archhead(f,0,-.018,2.067,5.401,.246,.213,'btStock')
    # Soffits give genuine views through the 45 cm brick facade.
    wall=rect(-16.107,-.086,15.471,16.098).difference(unary_union(holes))
    extrude(f,'Self-supporting stock facade',wall,.004,.471,'btStock',True)
    for x,s in [(-15.896,-1),(15.282,1)]:
        f.b(x,2.164,8.085,.398,4.346,16.246,'btStock','Brick cheek')
    for j in range(4):
        h=15.931+j*.366
        f.b(-.32,.039,h,31.75,.586,.138,'btPennant','Cornice course')
        if j<3:
            f.b(-.326,.106,h+.188,31.64,.353,.269,'btSmoke','Ventilation slot')
            for i in range(93):
                f.b(-15.875+i*.3385,-.089,h+.18,.146,.356,.237,'btSand' if (i+j)%5 else 'btSienna','Dentil')
    f.b(-.338,.058,17.168,31.901,.756,.139,'btMarble','Projecting cornice')
    f.b(-.336,.068,17.278,31.989,.767,.099,'btDull','Lead flashing')
    # The central high grille and banner are separate from the operable entrance.
    for k in range(13):
        x=-.977+k*.162
        h=2.123+.245*(1-(x/1.032)**2)
        f.b(x,.162,3.263+h/2,.026,.119,h,'btSmoke','Fanlight grille')
    f.curtain(0,.391,2.061,3.16,5.479,2,'btMill',name='Fanlight')
    f.b(0,.38,5.514,1.922,.058,.214,'btDull','Arch spandrel')
    f.b(0,-.046,4.431,1.699,.044,1.042,'ucl','UCL sign')
    f.text('UCL',.358,-.078,4.67,.357)
    f.text('S S E E S',0,-.078,4.294,.217)
    f.text('16 Taviton Street',0,-.078,4.061,.115)
    f.b(0,.363,G-.038,2.125,.365,.078,'btDull','Door saddle')
    f.b(0,.163,3.196,2.045,.371,.181,'btMill','Header')
    f.sub(0,.245,G).glazeddoor(1.661,2.371,'btMill',True)
    f.sub(0,2.317,G).glazeddoor(1.601,2.339,'btMill',True)
    f.b(1.221,-.034,1.687,.132,.149,.273,'btMill','Reader')
    f.b(1.226,-.117,1.735,.078,.014,.062,'btLeaf','Light')
    f.b(-1.593,-.048,2.353,.671,.082,.992,'btMill','Estate sign')
    f.text('UCL',-1.477,-.102,2.672,.153)
    f.text('School of Slavonic',-1.589,-.102,2.382,.065)
    f.text('and East European',-1.589,-.102,2.271,.065)
    f.text('Studies',-1.589,-.102,2.158,.065)
    f.text('16',-1.582,-.103,1.994,.111)

def stair_approach():
    g.group(P+'02 Threshold / Four rises and return ramp')
    f=S;street=.065;rise=(G-street)/4
    f.b(0,-.825,(G+street)*.5,3.54,2.304,G-street,'btGBand','Upper landing')
    f.b(0,-1.089,G-.021,3.628,1.772,.042,'btFlagstone','Landing slab')
    # Four external risers plus tactile top strip.
    for i in range(4):
        y=-3.408+(i+.5)*.362;z=street+(i+1)*rise
        f.b(0,y,(street+z)*.5,3.163,.362,z-street,'granite','Entrance steps',r=.004)
        f.b(0,y-.132,z+.003,3.14,.063,.006,'btCream','Contrasting inset')
    for x in (-1.429,0,1.429):
        f.balustrade(x,-3.694,x,-3.395,street,street,'brushedMetal',False,.915)
        f.balustrade(x,-3.395,x,-1.945,street,G,'brushedMetal',False,.915)
        f.balustrade(x,-1.945,x,-1.561,G,G,'brushedMetal',False,.915)
        if x==0:
            # Centre rail terminates before the door landing.
            f.b(x,-1.857,G+.121,.108,.113,.251,'btDull','Base shoe')
    for i in range(18):
        for j in range(3):
            f.c(-1.341+i*.157,-1.838+.119*j,G+.006,.018,.012,'btGBand','Guidance stud',6)
    # Return ramp to the right, plus the separate short stepped left approach.
    for j in range(4):
        a=-5.816+.362*j
        f.b(a,-.918,street+(j+1)*rise/2,.362,1.454,rise*(j+1),'btGBand','Side riser')
        f.b(a-.145,-.918,street+(j+1)*rise+.004,.058,1.449,.008,'btCream','Marked nosing')
    f.b(-3.02,-.918,street+(G-street)/2,2.724,1.453,G-street,'granite','Landing')
    for y in (-.192,-1.603):
        f.balustrade(-5.991,y,-4.321,y,street,G,'brushedMetal',False,.921)
        f.balustrade(-4.321,y,-1.71,y,G,G,'brushedMetal',False,.921)
    a=2.363;b=8.376;mid=(G+street)*.5
    for x,X,y,z,Z in [(a,b,-2.654,street,mid),(b,a,-.891,mid,G)]:
        f.bar((x,y,z-.058),(X,y,Z-.058),1.414,.116,'granite','Ramp deck')
        for d in (-1,1):
            v=y+.681*d
            f.bar((x,v,z+.015),(X,v,Z+.015),.084,.193,'btGBand','Upstand')
            f.balustrade(x,v,X,v,z,Z,'brushedMetal',False,.917)
    f.b(2.071,-.894,(G+street)*.5,.638,1.438,G-street,'granite','Ramp turn')
    f.b(8.976,-1.781,street+(mid-street)*.5,1.421,3.174,mid-street,'btGBand','Return landing')
    for x,y,X,Y in ((8.34,-3.352,9.599,-3.352),(9.599,-3.352,9.599,-.188),(9.599,-.188,8.34,-.188)):f.balustrade(x,y,X,Y,mid,mid,'brushedMetal',False,.918)
    for j in (-1,1):
        f.b(4.516*j,-3.622,.324,1.196,.356,.542,'btStock','Area wall')
        f.b(4.516*j,-3.622,.638,1.264,.423,.089,'btGBand','Wall coping')
        f.c(4.516*j,-3.622,1.01,.088,.695,'btMill','Marker',12)
        f.c(4.516*j,-3.622,1.403,.068,.118,'opalWarm','Path fitting',12)

def shell():
    f=S
    # No slab across the lightwell. Cut functional runs individually.
    for i in range(-1,6):
        z=LG if i<0 else L[i]
        g.group(P+'03 Frame / '+('Lower ground' if i<0 else 'Level %d'%i))
        plate=plan(floor=i)
        if 0<=i<=2:plate=plate.difference(SLOT)
        if i>0:
            for j in (-1,1):
                x=j*(STAIR_END+STAIR_START)/2
                sy=STAIR_Y+(5.91 if i==5 else 0.)
                plate=plate.difference(rect(x-(STAIR_END-STAIR_START)/2,sy-STAIR_D*.51,x+(STAIR_END-STAIR_START)/2,sy+STAIR_D*.51))
        if i==5:plate=plate.intersection(rect(-18,1.997,18,31))
        extrude(f,'Reinforced plate',plate,z-.252,z-.032,'concreteFine')
        extrude(f,'Finish',plate,z-.032,z,'btMarble' if i==0 else 'carpetGrey' if i in (-1,1,2) else 'btGBand')
        if i==0:
            # The LG envelope extends slightly beyond the smaller public hemicycle.
            infill=plan(False,-1).difference(plan(False,0))
            extrude(f,'Concrete road deck',infill,-.381,.021,'asphalt')
            for j in range(32):
                a=j*pi/32;b=(j+1)*pi/32
                x,y=9.131*cos(a),11.221+9.234*sin(a)
                u,v=9.131*cos(b),11.221+9.234*sin(b)
                f.wall(x,y,u,v,.018,L[1]-.186,.259,'btStock','Undercroft wall')
                if j%4==0:f.c(x,y,2.146,.177,3.987,'btBrindle','Pier',12)
            for j in (-1,1):
                f.b(j*9.058,5.769,2.083,.217,11.111,4.158,'btStock','Entrance return')
                for y in (4.894,11.079,16.559):
                    f.b(j*12.688,y,2.047,.414,.422,4.072,'concreteFine','Loading court column')
                for y in (4.499,6.011,7.489,8.978,10.47,11.957):
                    f.b(j*11.274,y,.051,.117,.822,.015,'btCream','Vehicle marking')
            for j in range(10):
                a=pi*(j+.5)/10;x=-.39+13.706*cos(a);y=11.935+13.706*sin(a)
                f.b(x,y,1.94,.374,.378,3.957,'concreteFine','Hemicycle support',a)
            continue
        if i<0:
            for j in (-1,1):
                f.b(j*8.722,11.703,-1.521,.174,16.724,2.911,'wallIvory','Lower ground lining')
            for y in (3.492,19.946):f.b(0,y,-1.421,17.434,.154,2.889,'wallIvory','Lower ground lining')
            continue
        Z=L[i+1];h=Z-z
        for j in (-1,1):
            sw=4.376 if i==5 else 7.992
            a=f.sub(-15.484 if j<0 else 13.422,12.029-sw/2,z,(pi/2)*j)
            a.curtain(0,0,sw,.528,h-.356,4,'btDull','btGlaze',mid=h-.986,name='Side windows')
            a.b(0,0,.241,sw+.09,.319,.583,'btStock','Apron')
            a.b(0,0,h-.239,sw+.09,.318,.526,'btStock','Return spandrel')
            if i<5:
                f.b(j*13.663,4.243,z+h/2,4.474,.176,h,'btStock','Front return')
        # Faceted hemicycle. Ten outer stack flues are integrated with the perimeter.
        for k in range(36):
            a=k*pi/36;b=(k+1)*pi/36
            x,y=-.39+15.169*cos(a),11.935+15.507*sin(a)
            u,v=-.39+15.169*cos(b),11.935+15.507*sin(b)
            q=f.sub((x+u)/2,(y+v)/2,z,atan2(v-y,u-x))
            w=hypot(u-x,v-y)
            q.b(0,0,.424,w+.011,.299,.848,'btBrindle','Window apron')
            q.b(0,0,h-.25,w+.01,.252,.509,'btZinc','Spandrel')
            q.curtain(0,0,w,.846,h-.469,1,'btDull','clearPane' if i<3 else 'btGlaze',name='Office sash')
            q.b(0,-.095,.827,w+.021,.307,.086,'btZinc','Drip')
            if k%2==1:q.b(-w*.5,.109,h*.5,.195,.296,h,'btDull','Window post')
            if k%4==1:q.b(-w*.5,.526,h*.5,.248,.243,h,'concreteFine','Perimeter column')
        if i>2:
            # Only massing and the public gallery edge are interpreted on the upper floors.
            for j in range(10):
                a=pi*j/10;b=pi*(j+1)/10
                x,y=9.832*cos(a),CY+9.925*sin(a);u,v=9.832*cos(b),CY+9.925*sin(b)
                f.wall(x,y,u,v,z,Z,.171,'wallIvory','Office edge')
                f.wall(x,y,14.796*cos(a),CY+14.889*sin(a),z,Z,.141,'wallIvory','Office wall')
                f.b((x+u)*.5,(y+v)*.5,z+1.091,.833,.224,2.179,'oakMid','Office door',atan2(v-y,u-x))
            f.b(-.201,5.973 if i==5 else 4.614,z+1.215,23.337,.167,2.439,'wallIvory','Upper lobby')
        for x in (-10.346,-5.511,0,5.511,10.346):
            f.c(x,7.918 if i==5 else 5.915,z+h*.5,.117,h,'btMill','Round support',16)
    # Roof plate follows the hemicycle with a sloped zinc front.
    g.group(P+'04 Roof / Zinc, ETFE and vents')
    roof=plan().intersection(rect(-17.1,7.351,16.6,32.))
    extrude(f,'Roof deck',roof,20.672,21.104,'btZinc')
    f.bar((-.31,.133,17.232),(-.31,7.453,20.899),31.515,.313,'btZinc','Raked roof')
    for j in range(49):
        x=-15.919+.649*j
        f.bar((x,.133,17.403),(x,7.453,21.075),.029,.041,'btDull','Standing seam')
    for x in (-15.752,15.267):
        f.sub(x,0,0,pi/2).section([(.21,16.162),(7.501,16.162),(7.501,20.914),(.21,17.23)],-.088,.087,'btGBand','Raked cheek')
    # Panels of the ETFE cushion are shaped, rather than a flat ceiling texture.
    center=(0,11.428)
    for i,(a,b) in enumerate(zip(VOID,VOID[1:]+VOID[:1])):
        ax,ay=a;bx,by=b
        def q(r,t):
            x,y=ax+(bx-ax)*t,ay+(by-ay)*t
            return (center[0]+r*(x-center[0]),center[1]+r*(y-center[1]),21.124+.992*(1-r*r)+.1*sin(t*pi)*r)
        f.bar(q(1.,0),q(0,0),.103,.119,'btDull','ETFE spoke')
        f.rod(q(1.,0),q(1.,1),.087,'btZinc','Edge drain')
        for j in range(4):
            for k in range(5):
                ps=[q((j+u)*.25,(k+v)*.2) for u,v in ((0,0),(1,0),(1,1),(0,1))]
                if j==0:ps=ps[:3]
                g.mesh('ETFE pillow',[f.p(*p) for p in ps],[tuple(range(len(ps)))],'clearPane')
        for v in (1/3,2/3):f.rod(q(v,0),q(v,1),.022,'btZinc','Roof hoop')
    with g.prototype('GS • SSEES wind stack'):
        a=Frame()
        a.b(0,0,2.545,1.23,1.213,5.096,'btZinc','Zinc-covered flue')
        for j in range(4):
            p=a.sub(0,0,0,j*pi/2)
            for k in range(9):
                z=.904+k*.442
                for d in (-1,1):p.bar((-.601,-.612,z),(.601,-.612,z+.425*d),.019,.026,'btGBand','Diagonal seam')
            for k in range(9):p.b(-.653+k*.16,-.688,5.884,.046,.114,1.649,'btDull','Exhaust fin')
        a.b(0,0,5.856,1.226,1.229,1.673,'btSmoke','Open louvre')
        for j in (4.77,5.019,6.738):a.b(0,0,j,1.507,1.495,.104,'btDull','Folded flashing')
    for x in (-10.181,-6.147,6.147,10.181):
        f.place('GS • SSEES wind stack',x,4.439,18.412,0,(1,1,1.007))
    for j in range(10):
        a=(j+.53)*pi/10
        f.place('GS • SSEES wind stack',-.39+13.687*cos(a),11.935+13.923*sin(a),20.751,a,(1.167,1.151,.874))
    ac_pods(f,-10.186,8.266,21.112,3);ac_pods(f,7.711,8.261,21.112,3)

def well():
    g.group(P+'05 Lightwell / Faceted screen')
    f=S
    # Three rounded lightwell corners have continuous vertical stiles.
    for x,y in SHAFT:
        f.c(x,y,10.91,.137,20.587,'btDull','Corner post',16)
        for k in range(9):
            a=tau*k/9
            f.c(x+.537*cos(a),y+.537*sin(a),10.899,.026,20.582,'brushedMetal','Lightwell rod',8)
        for h in L:
            f.c(x,y,h+.036,.602,.121,'btZinc','Corner shoe',18)
    for i,(p,q) in enumerate(zip(VOID,VOID[1:]+VOID[:1])):
        x,y=p;u,v=q;w=hypot(u-x,v-y)
        a=f.sub(x,y,0,atan2(v-y,u-x))
        a.b(w/2,0,10.895,w,.021,20.743,'clearPane','Clear well glazing')
        a.b(w/2,-.038,.824,w,.106,.317,'btSmoke','Kick panel')
        n=round(w/.704)
        for j in range(n+1):
            t=w*j/n
            a.b(t,0,10.945,.068,.192,20.698,'btDull','Primary mullion')
            a.b(t,-.104,10.945,.029,.054,20.698,'brushedMetal','Cap strip')
            if j%2==1 and j<n:
                for z,Z in ((1.29,6.119),(7.257,15.337),(16.295,20.877)):
                    a.b(t+.217,.022,(z+Z)/2,.034,.091,Z-z,'btZinc','Off-centre glazing bar')
                    for h in (z,Z):a.b(t+.114,.022,h,.231,.098,.03,'btZinc','Glazing return')
            if j<n:
                for k,z in enumerate(L[1:]):
                    if (j+k)%3==1:a.b(t+w/(2*n),.026,z+.252,w/n,.12,.042,'btDull','Transom')
        for k,z in enumerate(L[1:]):
            a.b(w/2,.052,z-.073,w,.206,.152,'btDull','Deck capping')
            a.b(w/2,.012,z-.238,w,.185,.151,'btZinc','Spandrel')
            if k<=2:a.rod((0,-.171,z+.953),(w,-.171,z+.953),.025,'brushedMetal','Guard',9)
    # The rail terminates above a real lower-ground reading space.
    for x,y in [(0,15.716),(-3.306,8.885),(3.306,8.885)]:
        f.c(x,y,8.462,.106,21.919,'btMill','Well support',16)
    f.light('SSEES / roof lantern',(0,11.453,20.26),1186,4.33,4.58,colour=(.796,.918,1))
    for h in (2.87,9.337,16.37):f.light('SSEES / reflected light',(0,11.461,h),284,3.489,4.091,colour=(.864,.924,1))

def public_stairs():
    # Two longitudinal galleries with brick arches rising behind the swept windows.
    f=S
    for i in range(5):
        g.group(P+'06 Twin stair halls / Storey %d'%i)
        f=S.sub(0,5.91 if i==4 else 0.)
        z,Z=L[i:i+2];n=21 if i==0 else 20;rise=(Z-z)/n
        run=(STAIR_END-STAIR_START)/n
        for sign in (-1,1):
            # Rear side of the gallery returns to the next flight.
            f.b(5.204*sign,2.284,(z+Z)*.5,5.735,.173,Z-z,'wallIvory','Stair cheek')
            f.b(5.204*sign,2.162,z+.101,5.73,.095,.202,'btBrindle','Skirting')
            f.b(5.209*sign,2.187,Z-.112,5.729,.093,.229,'btDull','Landing flash')
            for y,d in ((.728,1),(2.118,-1)):
                f.rod((sign*STAIR_START,y,z+.856),(sign*STAIR_END,y,Z+.856),.019,'brushedMetal','Wall-mounted handrail',10)
                for j in range(6):
                    u=(j+.5)/6;x=sign*(STAIR_START+u*(STAIR_END-STAIR_START))
                    h=z+.84+u*(Z-z)
                    f.rod((x,y,h),(x,y-.149*d,h-.043),.011,'brushedMetal','Fixing')
                for x,h,k in [(STAIR_END,Z,1),(STAIR_START,z,-1)]:
                    f.rod((sign*x,y,h+.856),(sign*(x+k*.183),y,h+.856),.019,'brushedMetal','Return',10)
            for j in range(n):
                x=sign*(STAIR_START+(j+.5)*run);h=z+(j+1)*rise
                f.b(x,STAIR_Y,h-.045,run+.008,STAIR_D,.09,'btRiser','Carpet-covered tread')
                f.b(x-sign*(run*.5-.026),STAIR_Y,h-rise/2-.035,.056,STAIR_D,rise+.023,'btBrickSoffit','Riser')
                f.b(x-sign*(run*.5-.027),STAIR_Y,h+.006,.056,STAIR_D,.013,'btFlagstone','Aluminium contrast strip')
            f.bar((sign*STAIR_START,STAIR_Y,z-.144),(sign*STAIR_END,STAIR_Y,Z-.144),STAIR_D+.023,.265,'btBrickSoffit','Vault soffit')
            for j in range(4):
                u=.096+j*.269;x=sign*(STAIR_START+u*(STAIR_END-STAIR_START))
                h=z+u*(Z-z)
                q=f.sub(x,STAIR_Y,h,pi/2)
                # Triangular brick openings with oversailing radial voussoirs.
                for d in (-1,1):
                    q.b(.731*d,0,1.084,.175,.298,2.201,'btStock','Brick arch leg')
                    q.section([(0,2.812),(.669*d,1.954),(.784*d,1.954),(.784*d,2.886),(0,2.886)],-.149,.149,'btStock','Pointed arch')
                    for k in range(10):
                        a=(k+.029)/10;b=(k+.973)/10
                        q.section([(.664*d*a,2.809-.855*a),(.664*d*b,2.809-.855*b),(.664*d*b+.125*d,2.926-.855*b),(.664*d*a+.125*d,2.926-.855*a)],-.163,.163,'btBrindle' if k%3==0 else 'btBrickSoffit','Voussoir')
                if j>0:
                    q.c(0,0,2.677,.009,.217,'btMill','Suspension',7)
                    q.bulb(0,0,2.419,.117,'opalWarm','Opal globe',14)
            landing=f.sub(8.893*sign,STAIR_Y,Z,pi/2)
            landing.b(0,0,1.306,1.738,.191,2.613,'btStock','Landing wall')
            tip=[(-.551,.212),(.551,.212),(.551,.994),(0,1.984),(-.551,.994)]
            landing.section(tip,.096*sign,.118*sign,'opalWarm','Pointed landing light')
            landing.b(0,.137*sign,1.109,.034,.031,1.808,'btMill','Window mullion')
            for side in (-1,1):
                landing.bar((side*.551,.142*sign,.994),(0,.142*sign,1.984),.035,.057,'btDull','Splayed head')
            # Clear headroom beyond the last rise. The internal return passage is behind it.
            f.b(5.237*sign,2.391,z+1.148,4.455,.107,1.608,'btStock','Returning gallery')
            if i<=1:f.light('SSEES / stair %s %d'%(sign,i),(5.16*sign,1.449,z+3.689),84,1.55,1.061,colour=(1,.807,.57))
        # Floor identity behind the stair entry.
        f.b(2.209,2.276,z+1.541,.272,.072,.436,'btIndigo','Floor sign')
        f.text('G' if i==0 else str(i),2.198,2.322,z+1.531,.196,'btCream',pi)
        for side in (-1,1):
            f.b(side*1.216,1.703,z+1.466,.233,2.412,2.927,'btStock','Entry reveal')
    f=S
    for i in range(3,6):
        f.light('SSEES / stair landing %d'%i,(0,4.329,L[i]+2.571),137,4.94,2.024)

def lift(f,i,sign):
    x=sign*7.598;y=9.423
    a=f.sub(x,y,0,-sign*pi/2)
    a.b(0,0,1.589,2.442,2.392,3.178,'wallIvory','Lift shaft')
    a.b(0,-1.211,1.211,1.144,.113,2.426,'btDull','Landing jamb')
    for j in (-1,1):
        a.b(.226*j,-1.277,1.081,.445,.038,2.153,'brushedMetal','Lift door')
    a.b(.802,-1.246,1.066,.149,.106,.438,'btDull','Control panel')
    a.b(.803,-1.307,1.064,.072,.022,.065,'opalWarm','Call')
    a.b(0,-1.284,2.316,.258,.026,.127,'black','Indicator')
    if i<3:a.text('G' if i==0 else 'LG' if i<0 else str(i),0,-1.305,2.321,.095,'btSun')
def libpath(i):
    z=LG if i==-1 else L[i];Z=L[i+1];h=(z+Z)/2
    return [(X1,Y0,z),(X1,Y1,h),(X1,Y2-.236,h),(X1+.288,Y2,h),(X2-.361,Y2,h),(X2,Y2-.247,h),(X2,Y1,h),(X2,Y0,Z)]
def library_stair():
    g.group(P+'07 Library / Curved stair')
    # Radius the landing of the returning rear stair. The landing has its own outline.
    f=S;xc=(X1+X2)*.5
    for i in range(-1,2):
        z=LG if i==-1 else L[i];Z=L[i+1];M=(z+Z)/2
        n=11 if i<=0 else 10;run=(Y1-Y0)/n;rise=(Z-z)*.5/n
        for x,a,b,d in ((X1,z,M,1),(X2,M,Z,-1)):
            for k in range(n):
                u=k+.5;y=Y0+u*run if d>0 else Y1-u*run;h=a+(k+1)*rise
                f.b(x,y,h-.069,1.493,run+.003,.138,'btGBand','Tread')
                f.b(x,y-d*(run*.5-.015),h-.091,1.494,.038,.173,'btRiser','Edge')
                f.b(x,y-d*(run*.5-.023),h+.004,1.475,.046,.009,'btCream','Strip')
            y=Y0 if d>0 else Y1
            f.bar((x,y,a-.131),(x,y+d*(Y1-Y0),b-.131),1.501,.222,'concreteFine','Soffit')
            for side in (-1,1):
                X=x+.683*side
                f.balustrade(X,y,X,y+d*(Y1-Y0),a,b,'btZinc',True,.926)
        flat=[(xc+1.557*cos(k*pi/24),Y1+1.831*sin(k*pi/24)) for k in range(25)]
        f.slab(flat,M-.198,M,'btGBand','Rounded landing')
        for k in range(24):
            def pt(u):return xc+1.514*cos(u*pi/24),Y1+1.807*sin(u*pi/24)
            x,y=pt(k);X,Y=pt(k+1)
            f.rod((x,y,M+.926),(X,Y,M+.926),.023,'brushedMetal','Curved handrail')
            f.c(x,y,M+.465,.012,.921,'btZinc','Guard',7)
            if k%2==0:f.c((x+X)*.5,(y+Y)*.5,M+.467,.009,.923,'btDull','Guard',6)
        f.light('SSEES / reading stair %d'%i,(6.183,14.041,M+1.942),137,2.081,2.086)
    f.balustrade(4.671,Y0,6.143,Y0,L[2],L[2])
    # Vertical glazing around the rounded end, visible on the first floor.
    for k in range(18):
        a=k*pi/18;b=(k+1)*pi/18
        x=xc+1.61*cos(a);y=Y1+1.923*sin(a);X=xc+1.61*cos(b);Y=Y1+1.923*sin(b)
        f.wall(x,y,X,Y,LG-.018,L[3],.014,'clearPane','Library stair glazing')
        f.c(x,y,(LG+L[3])/2,.029,L[3]-LG,'btDull','Stair screen',8)
    f.b(4.609,13.492,(LG+L[3])/2,.073,2.962,L[3]-LG,'btDull','Stair lining')
    f.b(7.733,13.495,(LG+L[3])/2,.068,2.98,L[3]-LG,'wallIvory','Stair lining')

def foyer():
    g.group(P+'08 Taviton Street / Reception and issue point')
    f=S.sub(0,0,G)
    # Midnight and cream floor set diagonally, based on the view down the well.
    plan0=plan(floor=0).intersection(rect(-8.933,.318,8.926,19.791)).difference(SLOT)
    for j in range(19):
        for k in range(-9,10):
            x=.996*k;y=.753+.996*j
            if not (-8.51<x<8.51 and y<20.143):continue
            # Alternate rotated checks share one continuous pale ground.
            diamond=Polygon([(x-.49,y),(x,y-.49),(x+.49,y),(x,y+.49)])
            q=plan0.intersection(diamond)
            if not q.is_empty:extrude(f,'Checkered floor',q,0,.006,'btCheck')
    # Each service lobby has a low desk and rounded reveal.
    for side in (-1,1):
        for k in range(8):
            a=k*pi/2/8;b=(k+1)*pi/2/8
            x=side*(1.261+1.124*(1-cos(a)));y=3.182+1.114*sin(a)
            X=side*(1.261+1.124*(1-cos(b)));Y=3.182+1.114*sin(b)
            f.wall(x,y,X,Y,0,3.179,.218,'btStock','Rounded fire lobby')
        f.b(side*7.637,6.478,1.571,2.797,.138,3.147,'wallIvory','Office cheek')
    f.b(0,1.722,.012,2.009,2.686,.023,'btSmoke','Entry mat')
    for j in range(12):f.b(0,.59+j*.195,.027,1.971,.019,.011,'btGBand','Mat rib')
    f.b(-5.886,5.226,.368,3.481,.84,.716,'oakMid','Reception')
    f.b(-5.894,5.235,.745,3.542,.891,.039,'oakLight','Countertop',r=.004)
    f.b(-4.419,4.632,.365,.626,1.176,.706,'oakMid','Return')
    f.b(-4.421,4.642,.747,.703,1.247,.042,'oakLight','Return')
    f.b(-4.981,5.234,1.047,.469,.091,.299,'btSmoke','Display')
    f.c(-4.981,5.234,.839,.032,.163,'brushedMetal','Stand',9)
    f.b(-6.116,4.476,1.568,2.036,.097,.888,'btIndigo','School directory')
    f.text('S S E E S',-6.113,4.411,1.768,.213)
    f.text('UNIVERSITY COLLEGE LONDON',-6.113,4.411,1.502,.094,'btCream')
    f.text('Reception',-5.912,4.807,.486,.136)
    f.b(-4.173,4.886,1.047,.046,.552,.186,'ucl','Sign')
    f.text('INFORMATION',-4.136,4.873,1.051,.056,'btCream',pi/2)
    f.b(4.731,5.873,1.601,3.31,.141,3.214,'btStock','Exhibition wall')
    f.b(4.666,5.785,1.724,2.623,.076,1.133,'plasterWhite','Notice board')
    for n in range(3):f.place('GS • drawing %d'%n,3.876+n*.758,5.731,1.717,0,(1.27,1,1.588))
    f.b(3.739,5.147,.438,2.412,.499,.132,'oakMid','Bench')
    for x in (2.765,4.732):f.b(x,5.153,.203,.079,.435,.397,'btDull','Bench frame')
    # Library, to the left of the hexagonal lightwell.
    f.curtain(-2.934,7.984,2.479,0,3.187,2,'btDull',name='Library lobby')
    f.curtain(.242,7.984,3.848,0,3.187,3,'btDull',name='Library lobby')
    f.sub(-5.091,7.984).glazeddoor(1.65,2.327,'btMill',True)
    f.b(-5.129,7.982,2.857,2.234,.195,.687,'btIndigo','Library header')
    f.text('SSEES LIBRARY',-5.091,7.874,2.865,.146)
    f.curtain(-6.084,7.984,.212,0,3.179,1,'btMill')
    f.b(-4.386,9.983,.525,.082,.682,1.047,'btMilk','Reader portal')
    f.b(-5.491,9.983,.525,.082,.682,1.047,'btMilk','Reader portal')
    for x in (-4.392,-5.496):
        f.b(x,9.982,1.081,.112,.69,.087,'btMill','Cap')
        f.b(x,9.823,1.126,.076,.169,.013,'btWillow','Status light')
    # Curved issue counter on the ground floor. The library proper starts at the door.
    f.b(-6.409,13.099,.359,1.249,3.309,.712,'btBrindle','Issue desk')
    f.b(-6.408,13.087,.736,1.342,3.428,.048,'btMarble','Low issue point',r=.007)
    f.b(-6.183,12.64,1.081,.069,.501,.328,'btDull','Monitor')
    f.c(-6.179,12.633,.864,.028,.202,'btMill','Support',8)
    f.text('ISSUE DESK',-5.774,13.012,.465,.16,'btCream',pi/2)
    for j in range(3):booklet(f,'btGrape',-6.197,13.697,.764+.031*j,h=.027,a=.05*j)
    for k in range(3):
        f.place('GS • chair %d'%(1+k),-7.567,11.781+k*.97,0,pi/2)
    # Loose seating in the conversation area behind the well.
    for i in range(6):
        x=-3.842+i*1.332;y=18.86-.063*x*x
        q=f.sub(x,y,0,-.13*x)
        q.b(0,0,.328,.944,.818,.494,'fabricTeal' if i%3 else 'btRiser','Lounge seat',r=.024)
        q.b(0,.314,.742,.933,.19,.542,'fabricTeal' if i%3 else 'btRiser','Back',r=.019)
        for d in (-1,1):q.b(d*.435,-.04,.489,.124,.717,.481,'btSeat','Armrest',r=.019)
    for x in (-2.985,.477,2.583):
        f.c(x,17.281,.489,.387,.052,'oakLight','Low table',20)
        f.c(x,17.281,.23,.049,.463,'btMill','Pedestal',10)
        f.c(x,17.281,.035,.237,.067,'btDull','Foot',16)
        booklet(f,'btRuby',x-.092,17.281,.516)
    for x,y,w,h,W in [(0,3.833,3.106,5.551,248),(-4.786,6.449,5.013,3.269,267),(-5.276,12.019,3.814,5.026,263),(1.127,17.044,6.781,3.172,323),(4.193,8.051,4.511,5.661,216)]:
        f.light('SSEES / ground',(x,y,2.849),W,w,h,colour=(1,.838,.668))
        f.c(x,y,3.022,.011,.356,'btDull','Pendant line',6)
        f.bulb(x,y,2.792,.161,'opalWarm','Globe',14)

def prototypes():
    f=Frame()
    for i in range(4):
        with g.prototype('GS • stacks %d'%i):
            r=Random(1991+i)
            f.b(0,0,1.048,.979,.041,2.028,'btGBand','Bookcase back')
            for s in (-1,1):f.b(.483*s,0,1.059,.03,.589,2.111,'btZinc','Steel upright')
            for j in range(7):
                h=.122+.319*j
                f.b(0,0,h,.968,.596,.025,'btMilk','Shelf')
                if j==6:break
                for s in (-1,1):
                    x=-.462
                    while x<.396:
                        w=r.uniform(.017,.061);H=r.uniform(.203,.289);y=s*r.uniform(.176,.19)
                        m=r.choice(('btIndigo','btRuby','btBrickSoffit','btLeaf','btNotebook','btGold','btWorn','btMaroon','btBerryBlue','btGrape','btCream','btWillow','btDull','btCard','btCyan'))
                        f.b(x+w*.5,y,h+.016+H*.5,w-.0016,.198,H,m,'Library book')
                        if r.random()>.18:f.b(x+w/2,y+s*.101,h+.052,w*.818,.005,.033,'btSnow','Classmark')
                        if r.random()>.33:f.b(x+w/2,y+s*.101,h+H-.023,w*.72,.003,.006,'btGold','Foil title')
                        x+=w+r.uniform(.0004,.004)
            f.b(0,0,.043,.937,.541,.084,'btDull','Shoe')
    with g.prototype('GS • reader'):
        f.b(0,0,.737,1.028,.639,.049,'oakLight','Study top',r=.004)
        f.b(0,.304,.757,1.03,.045,.524,'btCork','Screen')
        f.b(-.485,.018,.514,.037,.587,1.013,'btPly','Carrel end')
        f.b(.476,0,.356,.041,.605,.698,'btPly','Carrel side')
        f.b(0,.232,.541,.94,.042,.308,'btGBand','Knee rail')
        f.c(.388,.188,.873,.016,.229,'btMill','Desk lamp',9)
        f.rod((.391,.191,.979),(.122,.093,1.134),.014,'btMill','Arm')
        f.b(.105,.079,1.118,.248,.084,.059,'btMill','Task light')
        f.b(.099,.077,1.078,.223,.072,.012,'opalWarm','Diffuser')
        booklet(f,'btGrape',-.229,-.017,.762,.208,.284,.034,.216)
        f.b(.176,-.066,.763,.239,.318,.002,'btSnow','Note')
    with g.prototype('GS • terminal'):
        f.b(0,0,.738,1.334,.713,.051,'btPly','Computer desk')
        for j in (-1,1):f.b(.627*j,0,.349,.051,.623,.699,'btGBand','Gable')
        f.c(0,.079,.905,.027,.312,'btDull','Stand',9)
        f.b(0,.089,.788,.218,.154,.036,'btMill','Foot')
        f.b(0,.106,1.134,.585,.063,.354,'btSmoke','Monitor',r=.004)
        f.b(0,.069,1.147,.553,.015,.314,'screenBlue','Windows')
        f.b(-.183,.054,1.161,.107,.013,.246,'btIndigo','Catalogue')
        f.b(.053,.055,1.169,.32,.009,.193,'btSnow','Catalogue')
        for k in range(6):f.b(.036,.049,1.103+k*.022,.237,.003,.004,'btGBand','Listings')
        f.b(-.045,-.176,.781,.411,.144,.022,'btSmoke','Keyboard')
        for k in range(4):f.b(-.05,-.227+k*.033,.794,.378,.022,.006,'btDull','Keys')
        f.b(.28,-.157,.788,.072,.121,.037,'btDull','Mouse',r=.009)
def stacks(f,y,x,n,label,seed,low=False):
    for j in range(n):f.place('GS • stacks %d'%((j+seed*3)%4),x+(j+.5)*.98,y,0)
    for j in (0,1):
        a=x+j*n*.98
        f.b(a,y,1.054,.052,.625,2.111,'oakLight','End board')
        f.b(a,y,1.606,.072,.441,.307,'btIndigo','Shelf label')
        f.text(label,a+(1 if j else -1)*.049,y,1.642,.102,'btSnow',(1 if j else -1)*pi/2)
        f.b(a,y,1.547,.074,.289,.007,'btCream','Rule')
        if low:
            f.b(a,y,.393,.072,.29,.286,'btDull','Mobile runner')
    if low:
        for v in (-.188,.188):f.b(x+.49*n,y+v,.019,n*.98,.059,.033,'btMill','Track')
def lights(f,x,y,w,D,h):
    f.b(x,y,h,.166,D,.068,'btMilk','Ceiling unit')
    f.b(x,y,h-.044,.119,D-.156,.021,'opalGlow','Diffuser')
    for j in (-1,1):f.c(x,y+j*(D*.5-.194),h+.085,.01,.183,'btZinc','Dropper',6)
def reading():
    for i in range(-1,3):
        f=S.sub(0,0,LG if i==-1 else L[i])
        g.group(P+'07 Library / '+('LG periodicals' if i<0 else 'Floor %d'%i))
        for j in (-1,1):lift(f,i,j)
        if i==0:continue
        if i<0:
            # Full height reading room below the rooflight. The LG study is
            # truncated to the zone inside the building, with closed returns.
            for k in range(3):
                for x in (-7.46,.642):stacks(f,4.876+k*1.119,x,7,'P %d'%(k+1),k,True)
            for x in (-7.365,7.347):
                for y in (8.325,10.921):f.b(x,y,1.176,1.915,.128,2.352,'wallIvory','Lift return')
            for x in (-3.06,2.391):
                for k in range(4):
                    q=f.sub(x,9.546+1.177*k,0,pi/2 if x<0 else -pi/2)
                    q.place('GS • reader',0,0)
                    q.place('GS • chair 2',0,-.625,0,pi)
            for k in range(6):
                x=-6.462+k*1.139
                f.place('GS • reader',x,18.878);f.place('GS • chair 2',x,18.267,0,pi)
            for x in (1.219,2.766,4.404):f.place('GS • terminal',x,18.921);f.place('GS • chair 1',x,18.206,0,pi)
            for j in range(3):
                f.place('GS • reader',-6.872,12.472+j*1.224,0,pi/2)
                f.place('GS • chair 1',-6.202,12.472+j*1.224,0,-pi/2)
            # Periodical cabinet and reading tables at the foot of the well.
            f.b(-.279,14.839,.734,3.818,.931,.066,'oakLight','Reading table')
            for j in (-1,1):
                f.b(-.28+1.617*j,14.835,.359,.061,.819,.718,'btGBand','Leg')
                for k in range(3):
                    a=-1.418+k*1.244
                    f.place('GS • chair %d'%((k+j)%4),a,14.822+.708*j,0,0 if j>0 else pi)
                    booklet(f,'btMaroon',a,14.817+.221*j,.769,.214,.266,.034,.061*j)
            for x,y in [(-5.302,6.633),(4.574,6.634),(-5.395,14.518),(4.404,16.571)]:
                f.light('SSEES / LG',(x,y,2.579),235,3.742,4.132,colour=(1,.925,.782))
                lights(f,x,y,.16,3.119,2.894)
            f.light('SSEES / well seating',(0,11.799,3.538),329,3.248,3.686,colour=(.912,.977,1))
            continue
        # Long runs ACROSS the curve are what was installed after the 2002 plan.
        for j,(v,n) in enumerate(((17.893,7),(19.641,7),(21.389,6),(23.137,4))):
            for sign in (-1,1):
                x=1.073 if sign>0 else -1.073-.98*n
                stacks(f,v,x,n,('A' if i==1 else 'B')+str(j*2+(1 if sign<0 else 2)),j+i+sign)
        for j in range(4):
            y=11.995+j*1.507
            stacks(f,y,-10.717,5,('C' if i==1 else 'D')+str(j+1),j+1)
        # Computer clusters look out through a glazed wall at the front.
        for sign in (-1,1):
            u=sign*7.042
            for j in range(6):
                x=u+(j-2.5)*1.352
                f.place('GS • terminal',x,4.737,0,pi)
                f.place('GS • chair %d'%(1+j%2),x,5.368)
            f.curtain(u,7.349,8.133,0,2.893,5,'btDull',name='Computer suite')
            f.b(u,7.345,2.988,8.172,.144,.213,'btMill','Office head')
            f.curtain(u,4.112,8.133,0,2.893,5,'btDull',name='Computer suite rear')
            f.b(u,7.451,2.458,1.678,.07,.242,'btIndigo','Sign')
            f.text('COMPUTER CLUSTER' if i==1 else 'LIBRARY STAFF',u,7.506,2.461,.115,'btCream',pi)
            f.light('SSEES / study suite %d'%i,(u,5.752,2.622),198,6.862,2.055)
        for j in range(26):
            a=(j+.5)*pi/26;x=-.39+13.349*cos(a);y=CY+13.524*sin(a)
            q=f.sub(x,y,0,a-pi/2)
            q.place('GS • reader',0,0)
            q.place('GS • chair %d'%((j+i)%3),0,-.656,0,pi)
        for j in range(9):
            x=(j-4)*2.511
            lights(f,x,18.726,.14,8.648 if abs(j-4)<3 else 4.21,2.858)
        for x,y,w,d in ((-7.164,15.489,6.651,6.768),(6.82,18.704,6.781,6.289),(0,21.375,7.668,6.402),(0,7.542,7.221,3.567)):
            f.light('SSEES / books %d'%i,(x,y,2.688),392,w,d,colour=(1,.922,.796))
        # Interval signs, a network terminal and a reading place by the well.
        f.b(-9.103,9.652,1.831,.134,2.077,2.537,'btDull','Notice wall')
        f.place('GS • terminal',-4.959,14.676,0,pi/2)
        f.place('GS • chair 1',-4.293,14.594,0,-pi/2)
        for j in range(3):
            q=f.sub(9.908,11.644+j*1.311,0,-pi/2)
            q.place('GS • reader',0,0);q.place('GS • chair 1',0,-.669,0,pi)
        a=f.sub(5.563,8.456)
        a.b(0,0,1.235,.716,.211,2.464,'btDull','Index')
        a.text('0%d'%i,0,.112,1.686,.334,'btCream',pi)
        a.text('LIBRARY',0,.112,1.293,.112,'btCream',pi)
        a.b(0,.111,1.028,.426,.031,.031,'btSun','Band')

def cameras():
    f=S
    f.shot(158,'SSEES | Undulating brickwork',(-.472,-20.296,9.655),(-.38,1.464,10.436),15.3)
    f.shot(159,'SSEES | Taviton Street',(21.792,-18.215,3.279),(2.236,.422,10.875),14.4)
    f.shot(160,'SSEES | Pointed brick arches',(1.871,1.426,2.123),(6.935,1.471,4.862),18.6)
    f.shot(161,'SSEES | Daylight down seven levels',(-.476,10.129,LG+1.246),(.286,11.925,9.136),15)
    f.shot(162,'SSEES | Reading below the well',(1.91,12.859,17.377),(-.01,11.297,LG+1.061),15)
    f.shot(163,'SSEES | The long shelves',(8.536,18.856,5.689),(-4.619,18.561,5.538),23)
    f.shot(164,'SSEES | The library door',(-1.946,5.404,2.038),(-4.876,9.912,2.738),17)
    f.shot(165,'SSEES | Main door',(-3.194,-7.935,1.92),(.11,.37,2.411),22)
    access=[(-8.561,-4.844,.065),(-3.182,-4.857,.065),(-1.188,-4.519,.065),(-.714,-3.809,.065),(-.714,-3.407,.065),(-.714,-1.962,G),(-.539,-1.187,G),(-.094,-.587,G),(0,.863,G),(0,3.898,G),(0,4.752,G)]
    lobby=[(-.691,5.833,G),(-2.267,6.297,G),(-4.211,6.551,G),(-4.903,7.043,G),(-5.091,7.57,G),(-5.068,8.798,G),(-4.946,10.743,G),(-4.852,12.858,G),(-4.009,14.723,G),(-2.319,15.744,G),(-.603,16.246,G),(1.446,16.13,G),(2.431,15.646,G),(3.731,13.684,G),(4.108,12.017,G),(4.305,11.562,G),(4.976,11.272,G)]
    first=[(5.326,11.693,G)]+libpath(0)+[(7.043,11.413,L[1]),(7.719,11.096,L[1]),(8.394,11.308,L[1]),(8.489,12.596,L[1]),(8.461,17.86,L[1]),(8.293,18.541,L[1]),(7.781,18.787,L[1]),(1.023,18.785,L[1]),(.231,19.077,L[1]),(0,19.735,L[1]),(0,22.673,L[1])]
    f.walk('SSEES | Taviton Street to the first-floor collections',access+lobby+first)
    down=[(5.792,11.199,G),(6.687,11.336,G),(X2,11.688,G)]+list(reversed(libpath(-1)))+[(X1,11.389,LG),(4.789,10.961,LG),(3.388,10.962,LG),(3.169,10.366,LG),(2.965,9.068,LG),(2.71,8.618,LG),(1.011,8.681,LG),(.118,9.636,LG),(-.207,11.881,LG)]
    f.walk('SSEES | Lower-ground reading below the lightwell',lobby[-7:]+down)
    entry=[(.883,4.968,G),(2.654,4.709,G),(3.033,4.289,G),(3.065,3.392,G),(2.781,2.94,G),(1.967,2.81,G),(1.876,2.049,G),(1.969,STAIR_Y,G),(STAIR_START,STAIR_Y,G),(STAIR_END,STAIR_Y,L[1]),(8.391,STAIR_Y,L[1]),(8.471,2.917,L[1]),(7.885,3.437,L[1]),(2.263,3.486,L[1]),(1.795,4.297,L[1]),(1.774,6.811,L[1]),(.744,7.629,L[1])]
    f.walk('SSEES | Brick stair to the lightwell gallery',access[6:]+entry)
def build():
    prototypes();facade();stair_approach();shell();well();public_stairs();library_stair();foyer();reading();cameras()
