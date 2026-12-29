"""South Junction lower ground floor and Graduate Hub. Build after gallery and
medical. Interpreted public approach opposite the Print Room Café. The exact
internal alignment and room sizes are unmeasured. See research/graduate.md.
"""
from maps_parts import *
from maps_faculty import PALETTE as C
import functools
EXCLUDE=set()
PALETTE=dict(C,hubRose='792031',hubSeat='252633',hubFelt='2e2e3b',hubBirch='d5a468',
             hubAsh='ae7d49',hubWhite='efefed',hubIvory='ede6dd',hubStainless='aaa8a6',
             hubScreen='273749',hubTag='52284d',hubBlue='384563',hubWood='8b592f',
             hubSand='c9b397',hubLime='839763',hubBronze='655146',hubShell='744451')
K='62 Wilkins / 13 Graduate Hub / '
FG=.054;CG=.032;G=.704;X=62.212;Y=-.494
F=Room(X,Y,.0,FG)
WALL='hubIvory';WHT='hubWhite';CARPET='hubFelt';CHROME='hubStainless';CHAIR='hubSeat';RED='hubRose';BIRCH='hubBirch'
LEFT=-4.987;RIGHT=4.729;BACK=23.068
A=1.498;B=8.576;D=13.292
WEST=1.837
def prepare():
    import medical_cafe as cafe,gallery_prints as prints
    if getattr(cafe,'graduate_door',False):return
    cafe.graduate_door=True
    # The 2024 account identifies both the South Junction and the corridor
    # shared with the café. Neither front of the South Wing is displaced.
    cap.excavate('04 Quadrangle / South Wing',(56.746,-2.846,-.122,67.051,4.505,3.839))
    cap.excavate('04 Quadrangle / South Wing',(56.182,-2.455,.682,57.039,-.684,3.253))
    cap.excavate('03 Wilkins / South Junction',(57.043,4.101,-.122,67.052,22.813,3.844))
    # A narrow temporary filter confined to *newly emitted* objects. The core
    # campus API is normally inactive once the legacy exterior has been built.
    def cut(fn,group,cutter,decor=False):
        @functools.wraps(fn)
        def patched(*args,**kw):
            old=cap.active,cap.OMIT,cap.VOIDS
            nr=len(g.REFS);nt=len(g.TEXT)
            def omit(gr,n,m,c,s):
                if not decor or not gr.startswith(group):return False
                x,y,z=c
                return abs(x-X)<1.183 and -3.599<y<-2.897 and z<2.64 and s[0]<1.362
            cap.active=True
            cap.OMIT=[omit]if decor else []
            cap.VOIDS=[(group,cutter)]
            try:result=fn(*args,**kw)
            finally:cap.active,cap.OMIT,cap.VOIDS=old
            if decor:
                # Two bench modules and one table make way for the inner door.
                def leave(entry):
                    if not entry[1].startswith(group):return True
                    x,y,z=entry[3]
                    return not(abs(x-X)<1.31 and -5.331<y<-2.805 and z<2.719)
                g.REFS[nr:]=[q for q in g.REFS[nr:]if leave(q)]
                g.TEXT[nt:]=[q for q in g.TEXT[nt:]if not(q[1].startswith(group)and abs(q[4][0]-X)<1.31 and -3.491<q[4][1]<-2.811)]
            return result
        return patched
    c=(X-.917,-3.126,.023,X+.917,-2.601,2.457)
    cafe.entrance=cut(cafe.entrance,cafe.K+'Glass lobby',c)
    cafe.decor=cut(cafe.decor,cafe.K+'Banquettes',c,True)
    prints.south=cut(prints.south,prints.ZONE+'Corridor',(56.191,-2.455,G-.009,57.044,-.683,3.235))
def apply_materials():
    import bpy,finishes
    for k,c in PALETTE.items():
        if not k.startswith('hub'):continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
        if not bs or nt.nodes.get('Hub | grain'):continue
        def node(kind,x,y,name):
            n=nt.nodes.new('ShaderNode'+kind);n.name=n.label=name;n.location=x,y;return n
        link=nt.links.new
        textile=k in (RED,CHAIR,CARPET,'hubShell')
        timber=k in (BIRCH,'hubAsh','hubWood')
        p=node('TexCoord',-964,213,'Hub | grain')
        d=node('VectorMath',-741,267,'Direction');d.operation='MULTIPLY'
        d.inputs[1].default_value=(.186,2.174,1.959) if timber else(1.,1.,1.)
        link(p.outputs['Object'],d.inputs[0])
        base=finishes.rgb(c)
        t=node('TexNoise',-492,234,'Stain')
        link(d.outputs[0],t.inputs[0])
        t.inputs['Scale'].default_value=26.71 if timber else 67.48 if textile else 7.219
        t.inputs['Roughness'].default_value=.648;t.inputs['Distortion'].default_value=.376 if timber else .0167
        tint=node('ValToRGB',-223,183,'Tint')
        delta=.45 if timber else .314 if textile else .061
        for e,pos,mul in zip(tint.color_ramp.elements,(.218,.806),(1.-delta,1.+delta)):
            e.position=pos;e.color=(*(min(1.,v*mul)for v in base[:3]),1.)
        link(t.outputs[0],tint.inputs[0]);link(tint.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump',46,-71,'Close grain')
        bump.inputs['Strength'].default_value=.25 if textile else .12
        bump.inputs['Distance'].default_value=.00235 if textile else .00087
        link(t.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.834 if textile else .442 if timber else .624
        if timber or k in (WHT,'hubScreen'):bs.inputs['Coat Weight'].default_value=.142
        if textile:bs.inputs['Sheen Weight'].default_value=.106 if k==CARPET else .158
        if k==CHROME:
            bs.inputs['Roughness'].default_value=.243;bs.inputs['Metallic'].default_value=.884
def leaf(q,width=1.451,h=2.199,oak=True,screened=False):
    # Hinged leaves in the open position with a real passage between them.
    m='hubAsh'if oak else'nIron';c='hubWood' if oak else'nIron'
    frame(q,0,0,h*.5,width+.157,.186,h+.086,.074,m,.004,'Door frame',False)
    for s in(-1,1):
        a=q.at(s*width*.5,0,-s*1.541)
        x=-s*width*.249
        a.b('Kick',x,0,.218,width*.5-.01,.067,.42,m)
        frame(a,x,0,h*.5,width*.5-.012,.072,h-.017,.118,m,.003)
        a.b('Glazing',x,0,.5*h+.147,width*.5-.182,.014,h-.482,'clearPane')
        a.b('Rail',x,.0,.889,width*.5-.026,.074,.106,c)
        for side in (-1,1):
            a.b('Kick plate',x,side*.037,.144,width*.5-.063,.008,.228,METAL)
            u=-s*(width*.5-.073)
            a.rod('Pull',(u,.107*side,.909),(u,.107*side,1.258),.017,CHROME)
            for z in(.947,1.207):a.rod('Stud',(u,.046*side,z),(u,.11*side,z),.012,CHROME)
        if screened:
            for j in range(5):a.b('Manifestation',x+(j-2)*.076,-.008,1.421,.047,.009,.036,WHT)
        for j in range(3):q.col('Hinge',s*width*.501,-.041,.324+j*.743,.021,.126,METAL,7)
def corridor():
    g.group(K+'01 South Wing lower corridor')
    f=O
    # The gallery floor is 0.672 m above the Print Room. The transfer has a
    # shallow upper landing, four real treads and a contrast nosing to each.
    a=Room(56.241,-1.568,-T)
    a.slab('Top landing',-.889,.89,.103,.816,.531,G,'glTerrazzo')
    gap=(G-FG)/4
    for j in range(4):
        z=G-(j+1)*gap;y=.815+.316*j
        a.b('Tread',0,y+.158,z-.099,1.816,.317,.198,'nThreshold',.002)
        a.b('Contrast band',0,y+.286,z+.002,1.817,.057,.014,'mpCorn')
    for s in(-1,1):
        a.b('Shoulder',s*.897,1.315,1.602,.131,2.279,3.189,WALL)
        a.b('Reveal',s*.885,.249,G+1.209,.132,.197,2.529,'glAsh')
        rail=[(s*.762,.306,G+.942),(s*.762,.77,G+.942),(s*.762,2.123,FG+.952),(s*.762,2.461,FG+.952)]
        a.path('Wall rail',rail,.029,METAL,9)
        for _,y,z in rail:a.rod('Bracket',(s*.756,y,z),(s*.898,y,z-.055),.019,CHROME)
    a.b('Lintel',0,.264,3.211,1.849,.213,.155,'glAsh')
    a.b('Soffit',0,1.646,3.204,1.868,2.719,.114,WALL)
    signs(a.at(y=.123),'Graduate Hub   /   Print Room',0,2.193,3.512,'glBlue',.133)
    a.light('Hub | South Junction stair',0,1.611,2.926,38.1,1.416,2.041)
    u=Room(X,-1.588)
    u.slab('Lower floor',-3.922,4.773,-1.163,1.109,-.116,FG,'terrazzo')
    u.slab('Soffit',-4.248,4.811,-1.168,1.117,3.063,3.228,WALL)
    u.b('End wall',4.739,0,1.653,.162,2.271,3.272,WALL)
    u.wall(-4.169,4.834,-1.145,.032,3.131,WALL,[(0,1.834,2.441)],.133)
    u.b('End filler',-4.707,-1.034,1.645,1.218,.358,3.246,WALL)
    u.b('End filler',-4.759,1.055,1.647,1.16,.291,3.248,WALL)
    q=Room(X,-2.803,pi,CG)
    leaf(q,1.694,2.324,False,True)
    signs(q.at(0,-.213),'Print Room Café',0,2.379,2.662,'msBottle',.178)
    signs(Room(X,-3.015,.0,CG),'SOUTH WING    /    GRADUATE HUB',0,2.294,2.658,'msBottle',.105)
    f.b('Threshold',X,-2.806,.039,1.823,.246,.017,CHROME)
    for x in(-2.619,0,2.717):
        cove(u,x,0,3.004,1.541,.197)
        u.light('Hub | lower corridor',x,0,2.871,55.,2.168,1.561)
    for i,(x,title)in enumerate(((-2.469,'Library Services'),(2.72,'UCL Students’ Union'))):
        notice(u.at(x,-1.048,pi),title,1.849,1720+i,'hubTag'if i==0 else'msBottle')
        p=u.at(x,.924)
        p.b('Wall panel',0,.012,1.683,1.879,.081,1.316,'hubBlue',.007)
        p.txt('UCL',.639,-.041,2.145,.211)
        p.txt(('Postgraduate spaces','Graduate Hub')[i],0,-.044,1.796,.145)
        p.txt(('South Wing','South Junction')[i],0,-.045,1.482,.124,'mpCorn')
        for j in range(18):
            t=j/17
            p.b('Diagram',1.395*t-.704,-.039,1.268,.027,.012,.073+.118*sin(t*9.404)**2,'mpIce')
    a=u.at(4.614,.0,-T)
    a.b('Wall board',0,-.012,1.748,1.411,.117,1.691,'hubTag')
    a.txt('SOUTH  WING',0,-.084,2.242,.174)
    a.txt('Lower Ground',0,-.081,1.942,.149,'mpIvory')
    a.txt('UCL',0,-.086,1.407,.326)
def floorplate():
    g.group(K+'02 Rooms and fittings')
    f=F
    f.slab('Slab',-5.112,4.853,-.078,23.172,-.164,-.012,'concreteFine')
    f.slab('Soffit',-5.163,4.851,-.143,23.159,3.062,3.224,'hubWhite')
    f.slab('Plaster',LEFT-.106,LEFT+.03,-.136,BACK+.082,-.033,3.109,WALL)
    f.slab('Plaster',RIGHT-.018,RIGHT+.143,-.109,BACK+.141,-.053,3.101,WALL)
    f.slab('Plaster',LEFT,RIGHT,BACK-.016,BACK+.137,-.091,3.156,WALL)
    f.wall(LEFT-.139,RIGHT+.123,0,.0,3.167,WALL,[(0,1.709,2.337)],.183)
    f.wall(LEFT,WEST,A,.0,3.161,WALL,[(-.746,1.426,2.267)])
    f.wall(LEFT,WEST,B,.0,3.146,WALL)
    f.wall(LEFT,RIGHT,D,.0,3.148,WALL,[(3.116,1.641,2.267)])
    f.b('Seminar wing',WEST,(A+B)*.5,1.537,.167,B-A,3.101,WALL)
    for x in (LEFT+.053,RIGHT-.04):
        f.b('Skirting',x,BACK*.5,.082,.037,BACK,.166,'mpIvory')
    f.b('Cable race',0,BACK-.056,.416,9.714,.106,.152,WHT)
    for a,b,y in((LEFT,-1.56,A),(.062,1.799,A),(LEFT,WEST,B),(LEFT,2.224,D),(4.009,RIGHT,D),(LEFT,RIGHT,BACK)):
        f.dado(a,b,y-.073,'mpIvory',.153)
    for x,y in((0,0),(-.746,A),(3.116,D)):
        w=1.597 if y==0 else 1.294 if y==A else 1.493
        q=f.at(x,y)
        leaf(q,w,2.211 if y==0 else 2.163,True,y==0)
        q.b('Sill',0,.0,.009,w+.121,.249,.016,CHROME)
        title='Graduate Hub' if y==0 else 'Seminar room' if y==A else 'Study room'
        signs(q.at(y=-.151),title,0,w+.517,2.576,'hubTag',.162)
        q.b('Door closer',.311,-.127,2.265,.339,.074,.076,METAL)
        if y==0:
            roomid(q.at(1.263,-.109),'UCL','GRADUATE HUB',.557,.448,1.638,'hubTag')
            q.b('Reader',1.137,-.122,1.198,.161,.098,.239,'mpCharcoal',.004)
            q.b('Strip',1.133,-.186,1.211,.079,.019,.011,'mpWave')
    for i in range(20):
        for j in range(46):
            x=LEFT+.271+(RIGHT-LEFT-.062)*i/20
            y=.318+j*.498
            f.b('Carpet tile',x,y,-.014,.481,.496,.028,'hubFelt' if y<8.583 or y>13.291 else'mpGrey')
    for x,X,y,Y in ((LEFT+.036,WEST-.082,A+.104,B-.096),(WEST+.091,RIGHT-.029,A,B),(LEFT+.039,RIGHT-.032,B+.092,D-.107),(LEFT+.046,RIGHT-.036,D+.087,BACK-.043)):
        for i in range(1,round((X-x)/.604)):f.b('Grid',x+i*.602,(y+Y)/2,3.047,.016,Y-y,.034,'mpIvory')
        for i in range(1,round((Y-y)/.604)):f.b('Grid',(x+X)/2,y+i*.602,3.047,X-x,.016,.034,'mpIvory')
    for u,v in ((-2.632,.657),(2.782,.687),(3.282,3.039),(3.282,6.749)):
        cove(f,u,v,3.014,1.266,.197)
        f.light('Hub | passage',u,v,2.9,67.,1.576,2.336)
    for j,(x,y) in enumerate(((-3.957,1.344),(.76,8.493),(-2.568,13.177))):
        for s in(-1,1):switch(f.at(x,y),.149*s,1.251)
    f.at(1.943,4.698,T).dado(-3.051,3.716)
    notice(f.at(1.951,5.844,T),'Graduate Hub',2.311,1219,'hubTag')
    notice(f.at(4.657,3.626,-T),'Postgraduate study',2.194,1235,'hubBlue')
    f.b('Header',3.146,8.614,2.938,2.925,.219,.37,WALL)
    f.txt('Breakout and study',3.246,8.477,2.924,.147,'hubBlue')
def lights(f,coords,energy,title):
    for x,y in coords:
        a=f.at(x,y)
        a.b('Panel',0,0,3.014,1.163,.558,.052,'hubWhite')
        a.b('Frame',0,0,2.985,1.131,.529,.027,CHROME)
        a.b('Diffuser',0,0,2.963,1.092,.493,.027,'mpGlow')
        a.light('Hub | '+title,0,0,2.872,energy,2.736,2.475,c=(1.,.929,.855))
def kit():
    """2019 refit. Bench-height computers, chrome stack chairs, wing chairs,
    pull-up tables. The furniture family is unique to these three rooms."""
    import maps_life
    if not any(k[0]=='Maths | kettle' for k in g.DATA):maps_life.kit()
    g.group(K+'03 Refurbishment • kit')
    f=O
    with g.prototype('Hub | chair'):
        cushion(f,0,0,.412,.436,.424,.061,.043,CHAIR)
        cushion(f,0,.183,.448,.431,.066,.356,.028,CHAIR,True)
        for s in(-1,1):
            a=s*.206
            f.path('Sled',[(a,.202,.021),(a,-.198,.021),(a,-.202,.37),(a,-.169,.421),(a,.176,.421),(a,.196,.668)],.012,CHROME)
            for i in(-1,1):f.b('Glide',a,i*.179,.01,.027,.043,.018,INK)
        f.rod('Cross rail',(-.216,.115,.391),(.216,.115,.391),.015,CHROME)
    with g.prototype('Hub | stool'):
        cushion(f,0,0,.675,.395,.359,.051,.04,CHAIR)
        cushion(f,0,.158,.701,.395,.046,.171,.021,CHAIR,True)
        for s in(-1,1):
            a=s*.174
            f.path('Sled',[(a,.174,.676),(a,-.158,.676),(a,-.171,.024),(a,.178,.024),(a,.168,.734)],.01,CHROME)
            for t in(-1,1):f.b('Glide',a,t*.145,.012,.027,.029,.023,INK)
        f.rod('Toe rail',(-.179,-.169,.251),(.179,-.169,.251),.014,CHROME)
    with g.prototype('Hub | reading chair'):
        cushion(f,0,0,.358,.788,.729,.111,.054,RED)
        cushion(f,0,-.048,.414,.693,.579,.119,.057,CHAIR)
        cushion(f,0,.31,.377,.816,.141,1.026,.062,RED,True)
        for k in range(3):
            cushion(f,0,.186+k*.024,.514+.291*k,.671,.158,.295,.051,CHAIR,True)
        # A moulded wing sweeps forward and in across the arm. Four almost
        # coincident rings soften the side reveal and make the seam visible.
        for s in(-1,1):
            edge=[(-.34,.413),(-.362,.464),(-.366,.571),(-.357,.616),(-.321,.637),(-.108,.641),(-.069,.655),(-.04,.702),(-.032,.787),(-.035,1.31),(-.016,1.368),(.019,1.394),(.308,1.397),(.364,1.379),(.388,1.321),(.386,.464),(.361,.418),(.313,.39),(-.297,.39)]
            verts=[];faces=[];n=len(edge)
            for j,(x,h)in enumerate(((.323,.943),(.33,.987),(.337,1.),(.383,1.),(.404,.962),(.406,.911))):
                verts.extend(f.p(s*x,.02+(y-.02)*h,.806+(z-.806)*h) for y,z in edge)
                if j:faces.extend(((j-1)*n+i,(j-1)*n+(i+1)%n,j*n+(i+1)%n,j*n+i)for i in range(n))
            faces.extend((tuple(reversed(range(n))),tuple(range(n*5,n*6))))
            if s>0:faces=[tuple(reversed(row))for row in faces]
            g.mesh('Wing',verts,faces,RED,True)
            for t in(-1,1):f.rod('Leg',(s*.334,t*.305,.007),(s*.27,t*.247,.392),.016,'nIron')
        f.b('Pull tab',.389,-.027,.737,.024,.017,.028,'hubShell')
    with g.prototype('Hub | tray'):
        # Steam bent birch, a true quarter-cylinder with a tangent flare.
        pts=[(.042,.691),(-.328,.691)]
        pts.extend((-.328-.18*sin(t*T/11),.511+.18*cos(t*T/11))for t in range(1,12))
        def ply(poly,w,x,m,d=.031):
            verts=[];faces=[]
            for j,(y,z) in enumerate(poly):
                Y,Z=poly[max(0,j-1)];u,v=poly[min(len(poly)-1,j+1)]
                a,b=v-Z,Y-u;L=hypot(a,b)
                a*=d/L;b*=d/L
                verts.extend(f.p(x+i*w*.5,y+a*k,z+b*k)for i,k in ((1,0),(-1,0),(-1,1),(1,1)))
                if j:
                    i=4*(j-1);faces.extend((i+k,i+(k+1)%4,i+4+(k+1)%4,i+4+k)for k in range(4))
            faces.extend(((3,2,1,0),tuple(range(len(verts)-4,len(verts)))))
            g.mesh('Bent plywood',verts,faces,m)
        ply(pts+[(-.529,.439)],.451,0,BIRCH)
        for s in (-1,1):
            ply([(-.526,.444),(-.654,.045),(-.654,.016),(-.611,.013),(-.067,.013)],.052,.199*s,'hubAsh')
            f.rod('Pin',(s*.201,-.534,.486),(s*.201,-.547,.486),.006,CHROME)
    with g.prototype('Hub | study pod'):
        # Lower acoustic sides with an attached white tablet and plug strip,
        # held separately from the two high lounge chairs on the same floor.
        cushion(f,0,.306,.139,.838,.147,1.205,.056,CHAIR)
        cushion(f,0,-.022,.221,.757,.702,.293,.047,CHAIR)
        cushion(f,0,.188,.531,.736,.117,.698,.048,CHAIR,True)
        for side in(-1,1):
            cushion(f,side*.381,0,.151,.09,.762,1.194,.041,RED)
            for v in (-.291,.271):f.rod('Foot',(side*.333,v,.013),(side*.333,v,.281),.018,'nIron')
        f.b('Arm',-.344,-.373,.601,.059,.038,.224,CHROME)
        f.b('Tablet support',-.156,-.401,.711,.416,.041,.029,CHROME)
        f.b('Tablet',-.104,-.427,.748,.515,.371,.049,WHT,.008)
        f.b('Power',-.243,-.356,.776,.174,.071,.014,INK,.004)
        f.b('Power and USB',-.236,-.356,.784,.144,.061,.012,WHT)
        for x,y in ((-.273,-.339),(-.293,-.365),(-.253,-.365)):
            f.b('Contact',x,y,.791,.009,.008,.004,INK)
        for x in(-.206,-.189):f.b('USB',x,-.352,.794,.009,.023,.005,INK)
    with g.prototype('Hub | PC'):
        f.b('Foot',0,.057,.016,.253,.177,.025,INK,.006)
        f.b('Arm',0,.097,.174,.059,.044,.309,'hubBronze',.004)
        f.b('Bezel',0,.058,.321,.534,.064,.342,INK,.01)
        f.b('LCD',0,.022,.325,.506,.011,.286,'hubScreen')
        f.b('Logo',0,.015,.165,.023,.005,.009,CHROME)
        f.b('Power',.251,.015,.162,.011,.004,.008,'mpWave')
        f.b('Keyboard',0,-.227,.021,.427,.142,.042,INK,.006)
        for j in range(5):f.b('Keys',0,-.281+.027*j,.045,.408,.022,.012,'mpFelt')
        f.ball('Mouse',.315,-.219,.031,(.032,.047,.024),INK)
        f.path('Mouse lead',[(.299,-.181,.031),(.215,-.089,.028),(.234,.118,.011),(.112,.173,.009),(.065,.165,.012),(.064,.123,.205)],.0035,INK,4)
    with g.prototype('Hub | power'):
        f.b('Floor box',0,0,.042,.151,.133,.083,'mpFelt')
        for s in(-1,1):
            f.path('Lead',[(0,s*.031,.031),(.015,s*.023,.119),(.022,s*.054,.348),(.044,s*.106,.494),(.058,s*.109,.548)],.012,INK)
            f.col('Socket',.056,s*.11,.565,.029,.089,'mpBell')
            f.col('Recess',.056,s*.11,.61,.023,.004,INK)
            for x in(-.009,.009):
                f.b('USB socket',.056+x,s*.11,.613,.012,.024,.004,CHROME)
                f.b('USB socket',.056+x,s*.11,.615,.007,.019,.002,INK)
def tables(q,n):
    width=n*.711
    for s in(-1,1):
        w=width*.499
        x=s*width*.25
        q.b('Laminate',x,0,.745,w,1.208,.041,WHT,.004)
        q.b('Tray',x,0,.728,w,.221,.081,CHROME,.004)
        for i in range(2):
            a=x+w*(i-.5)*.473
            q.b('Recess',a,0,.771,.244,.149,.009,'hubBronze')
            q.b('Powder coat',a,0,.779,.237,.142,.011,CHROME,.003)
            q.b('Outlet',a,-.011,.786,.198,.052,.005,INK)
            for t in(-1,1):q.b('USB',a+t*.065,-.011,.79,.022,.012,.007,WHT)
            for t in(-1,1):
                b=x+t*(w*.5-.091)
                q.b('Table leg',b,(.431 if i else -.431),.368,.052,.053,.732,CHROME)
                q.b('Levelling pad',b,(.431 if i else -.431),.017,.063,.066,.034,CHAIR)
        for j in range(n):
            q.ins('Hub | chair',(j-.5*(n-1))*.709,.853*s+.023*sin(j),0,(0 if s>0 else pi)+.059*sin(7.343*j))
        q.b('Apron',0,.384*s,.686,width-.05,.04,.075,'hubStainless')
def seminar():
    from maps_life import photocopier
    g.group(K+'04 Seminar room • 24')
    f=F
    photocopier(f.at(-3.423,1.387))
    f.txt('print@UCL',-3.422,1.409,1.581,.134,'hubBlue')
    f.ins('Maths | pot plant',-4.528,.76)
    for j in range(4):
        x=1.67+j*.42
        f.b('Coat rail',x,.163,1.819,.419,.072,.096,'hubAsh')
        f.path('Hook',[(x,.163,1.821),(x,.252,1.786),(x,.271,1.874)],.012,CHROME)
    for y in(3.742,6.449):tables(f.at(-1.564,y),6)
    f.ins('Maths | mug',-.462,3.313,.766)
    f.ins('Maths | marked notebook',-.17,3.282,.767,-.142)
    f.ins('Maths | water bottle',-3.228,6.666,.767)
    f.ins('Maths | journal',-2.442,6.716,.767,2.516)
    f.ins('Maths | pencil cup',-2.728,3.617,.767)
    f.ins('Maths | backpack',-3.671,5.441,0,.323)
    # A writing surface and portable screen infer a teaching use.
    f.panel(-1.629,B-.117,1.613,3.431,1.416,WHT,METAL)
    f.b('Pen tray',-1.629,B-.196,.924,3.408,.129,.049,METAL)
    for j,m in enumerate((INK,NAVY,'mpBell')):f.rod('Pen',(-.673+.16*j,B-.204,.964),(-.538+.16*j,B-.219,.964),.012,m)
    clock(f.at(.761,B-.076))
    f.b('Bracket',-1.603,5.167,2.932,.094,.095,.319,CHROME)
    f.b('Projector',-1.603,5.164,2.717,.371,.273,.137,WHT,.01)
    f.rod('Lens',(-1.714,5.278,2.714),(-1.714,5.316,2.714),.046,INK,16)
    for i in range(6):f.b('Grille',-1.524,5.305,2.676+i*.016,.121,.012,.007,'hubBronze')
    for i in range(7):
        f.b('Folding panel',WEST-.117,A+.577+i*.986,1.556,.065,.958,2.708,'hubSand',.003)
    f.at(LEFT+.04,5.238,T).panel(0,.0,1.599,4.785,1.443,WHT,METAL)
    lights(f,[(x,y)for x in(-3.32,.196)for y in(2.716,5.167,7.386)],71.,'seminar')
def kitchen():
    g.group(K+'05 Kitchen • 3 fridges, 3 microwaves')
    f=F
    # North worktop, water and tea point, integrated ventilation above.
    q=f.at(-1.582,B+.079,pi)
    q.b('Splashback',0,-.018,1.254,6.442,.033,.738,'hubSand')
    for x,X,y,Y in ((-3.225,-1.835,-.7085,-.0095),(-1.321,3.225,-.7085,-.0095),(-1.835,-1.321,-.7085,-.5515),(-1.835,-1.321,-.1405,-.0095)):
        q.slab('Counter',x,X,y,Y,.8685,.9375,WHT)
    q.b('Plinth',0,-.318,.067,6.289,.519,.131,'mpSlate')
    q.b('Shelf',0,-.196,2.322,6.383,.36,.047,WHT)
    q.b('Casing',0,-.339,2.156,6.442,.076,.312,WHT)
    for i in range(11):
        x=(i-5)*.583
        q.b('Door',x,-.337,.471,.58,.623,.778,WHT,.003)
        q.b('Side',x-.24,-.18,1.963,.037,.326,.672,WHT)
        q.b('Handle',x,-.692,.738,.175,.023,.027,CHROME)
        q.b('Handle supports',x,-.659,.738,.149,.064,.016,'hubBronze')
        q.b('Door',x,-.417,1.965,.58,.073,.701,WHT,.003)
        q.b('Pull',x,-.46,1.653,.126,.033,.028,CHROME)
        if i%2==0:switch(q.at(y=-.035),x,1.356)
    cove(q,0,-.332,1.589,6.355,.058)
    q.light('Hub | tea counter',0,-.394,1.491,31.,5.903,.269)
    for j in range(3):
        a=q.at(.809+.706*j,-.037,0,.936)
        a.b('Microwave',0,-.24,.166,.569,.437,.336,WHT,.016)
        a.b('Front',-.056,-.464,.166,.416,.044,.307,CHAIR,.008)
        a.b('Glass',-.052,-.489,.161,.326,.013,.191,'hubScreen')
        a.b('Handle',.147,-.512,.163,.027,.047,.242,CHROME,.004)
        a.b('LCD',.219,-.472,.266,.094,.016,.048,INK)
        a.txt(('12 32','0 00','0 00')[j],.219,-.484,.266,.026,'mpWave')
        for k in range(4):
            for t in(-1,1):a.b('Key',.219+t*.021,-.458,.143+k*.023,.035,.037,.018,CHROME)
        a.rod('Dial',(.215,-.46,.076),(.215,-.504,.076),.037,CHROME,16)
        for k in range(12):a.b('Air',-.13+.019*k,-.12,.336,.007,.071,.012,'mpSlate')
    a=q.at(-1.578,-.346)
    for i in (-1,1):
        a.b('Rim',0,.222*i,.945,.583,.049,.015,CHROME,.002)
        a.b('Rim',.269*i,0,.945,.036,.418,.015,CHROME,.002)
        a.b('Bowl side',0,.2*i,.871,.51,.008,.155,CHROME)
        a.b('Bowl side',i*.251,0,.871,.008,.412,.155,CHROME)
    a.b('Bowl',0,0,.793,.512,.409,.013,CHROME)
    a.col('Strainer',0,0,.802,.04,.007,'hubBronze',18)
    for i in range(6):a.col('Holes',.023*sin(i*pi/3),.023*cos(i*pi/3),.807,.007,.004,INK,6)
    q.b('Drainer',-.954,-.351,.942,.67,.491,.015,CHROME)
    for i in range(10):q.b('Drainer',-1.217+.054*i,-.351,.958,.021,.417,.016,CHROME)
    q.path('Tap',[(-1.589,-.103,.957),(-1.589,-.103,1.256),(-1.589,-.107,1.288),(-1.589,-.141,1.31),(-1.589,-.272,1.31),(-1.589,-.29,1.293),(-1.589,-.29,1.237)],.016,METAL,12)
    for t in (-1,1):q.col('Valve',-1.589+t*.118,-.137,.999,.028,.119,'mpBell'if t<0 else NAVY)
    q.ins('Maths | kettle',-.206,-.338,.94)
    for x in(-.606,.193,.362):q.ins('Maths | mug',x,-.45,.939)
    q.b('Soap',-2.119,-.098,1.221,.147,.166,.292,'hubLime',.006)
    q.b('Outlet',-2.119,-.128,1.041,.042,.052,.086,INK)
    q.b('Boiler',-2.706,-.181,1.327,.497,.297,.501,WHT,.016)
    q.txt('HOT WATER',-2.7,-.335,1.439,.053,'mpBell')
    q.b('Hot water draw-off',-2.7,-.352,1.161,.121,.155,.152,CHROME)
    q.b('Indicator',-2.706,-.417,1.313,.046,.043,.108,'mpBell')
    # Counter-height fridges on the return.
    a=f.at(LEFT+.079,11.314,T)
    a.b('Worktop',0,-.347,.897,3.213,.686,.051,WHT)
    a.b('Splashback',0,-.024,1.128,3.211,.046,.406,'hubSand')
    for j in range(3):
        p=a.at((j-1)*.657)
        p.b('Fridge',0,-.295,.437,.614,.543,.826,WHT,.012)
        p.b('Fridge door',0,-.614,.456,.615,.079,.782,WHT,.018)
        p.b('Handle',-.234,-.676,.68,.027,.059,.219,CHROME)
        p.b('Badge',.141,-.66,.746,.161,.016,.066,CHROME)
        p.txt('0'+str(j+1),.141,-.671,.744,.044,INK)
        for i in range(3):p.b('Vent',0,-.59,.021+i*.017,.548,.037,.011,'mpSlate')
        switch(p.at(y=-.053),0,1.117)
    for s in (-1,1):a.b('End panel',s*1.574,-.318,.431,.058,.64,.863,WHT)
    for x in (-1.282,1.282):
        a.b('Cupboard',x,-.337,.477,.532,.602,.754,'hubSand')
        a.b('Pull',x,-.649,.761,.137,.047,.021,CHROME)
        a.b('Base',x,-.264,.064,.538,.502,.128,'hubBronze')
    notice(a.at(y=-.014),'Kitchen',2.145,845,'hubBlue')
    for i,x in enumerate((-3.261,-2.788,-2.314)):
        f.b('Bin',x,D-.364,.423,.429,.417,.822,'mpSlate',.021)
        f.b('Edging',x,D-.364,.827,.451,.43,.073,(RED,'hubLime','mpWave')[i],.01)
        f.b('Lid',x,D-.364,.866,.233,.177,.019,INK)
        f.txt(('Waste','Food','Recycling')[i],x,D-.58,.649,.071,WHT)
    f.ins('Maths | pot plant',1.409,D-.59)
    a=f.at(.331,11.426)
    a.col('Bistro top',0,0,.731,.607,.05,BIRCH,28)
    a.col('Support',0,0,.363,.054,.719,CHROME)
    a.col('Disc',0,0,.019,.317,.039,'mpSlate',24)
    for r in(0.,2.094,4.187):a.ins('Hub | chair',-.817*sin(r),.817*cos(r),0,r)
    a.ins('Maths | mug',.336,-.09,.761)
    a.ins('Maths | journal',-.228,.046,.76,.082)
    clock(f.at(RIGHT-.07,10.977,-T))
    lights(f,[(x,y)for x in(-3.468,-.418,2.834)for y in(10.185,12.177)],64.,'kitchen')
def study():
    g.group(K+'06 Study room • 15 PCs')
    f=F
    def bank(q,n,pitch):
        w=n*pitch
        q.b('Laminate',0,-.389,1.021,w,.729,.058,WHT,.005)
        q.b('Apron',0,-.117,.714,w,.092,.611,'hubWhite')
        q.b('Cable management',0,-.193,.871,w,.092,.131,WHT)
        for i in range(n+1):
            x=(i-n/2)*pitch
            if i%2==0 or i==n:q.b('Side',x,-.376,.5,.054,.678,1.0,WHT)
            if i<n:
                x+=.5*pitch
                q.ins('Hub | PC',x,-.331,1.053)
                q.ins('Hub | stool',x+.044*cos(i),-.961+.077*sin(1.261*i),0,.088*sin(i*9.18))
                switch(q.at(y=-.05),x+.302,1.167)
                q.b('Number',x+.242,-.761,1.021,.096,.018,.031,'hubTag')
                q.txt('PC   %02d'%((1 if n==8 else 9)+i),x+.242,-.773,1.021,.017,WHT)
    bank(f.at(-.462,BACK-.058),8,.946)
    bank(f.at(RIGHT-.08,18.229,-T),7,.959)
    clock(f.at(2.649,BACK-.022))
    f.ins('Maths | backpack',2.552,21.986,0,.336)
    g.group(K+'07 Individual and group study')
    tables(f.at(-.316,19.043),4)
    f.ins('Maths | marked notebook',.462,18.665,.766,.159)
    f.ins('Maths | journal',-.318,19.426,.766,3.014)
    f.ins('Maths | water bottle',-.111,18.692,.766)
    for i in range(5):
        y=17.497+i*.925
        a=f.at(LEFT+.462,y,T)
        a.ins('Hub | study pod',0,0)
        if i==0:a.ins('Maths | mug',.044,-.394,.775)
        a=f.at(LEFT+.033,y,T)
        switch(a,.36,1.692)
    for i,(x,y,r)in enumerate(((-3.748,14.254,2.582),(-1.73,14.172,3.451))):
        a=f.at(x,y,r)
        a.ins('Hub | reading chair',0,0)
        a.ins('Hub | tray',.063,-.053,0,.041)
        switch(f.at(x,D+.102,pi),.28,1.597)
        if i==0:a.ins('Maths | marked notebook',.002,-.271,.696,2.611,.784)
    for x in(-2.827,-1.026):f.ins('Hub | power',x,14.859)
    for x in(-.551,.391,1.333):
        a=f.at(x,16.688)
        a.ins('Hub | study pod',0,0)
        if x<0:a.ins('Maths | mug',.004,-.394,.777)
    f.ins('Maths | pot plant',LEFT+.698,16.134)
    lights(f,[(x,y)for x in(-3.193,.079,2.969)for y in(15.299,18.617,21.385)],94.,'study')
def build():
    kit()
    corridor()
    floorplate()
    seminar()
    kitchen()
    study()
    fittings()
    views()
    walks()
def views():
    cam(O,1720,'South Wing  /  junction with the lower corridor',(53.721,-.218,2.376),(56.841,-1.728,2.119),21.2,.108)
    cam(O,1721,'South Junction  /  descending from the museum corridor',(56.162,-1.56,2.295),(61.23,-1.498,1.232),22.)
    cam(O,1722,'Print Room Café  /  through to the Graduate Hub',(62.212,-5.95,1.613),(62.193,-.452,1.473),24.6,.076)
    cam(O,1723,'South Wing  /  view towards the café',(65.967,-1.335,1.587),(62.018,-2.847,1.486),18.3)
    cam(O,1724,'Graduate Hub  /  entrance',(59.615,-1.939,1.667),(62.197,-.461,1.522),18.6,.05)
    f=F
    for i,name,eye,target,lens in (
      (1725,'print@UCL',(-2.299,.382,1.463),(-3.551,.973,1.188),20.9),
      (1726,'Seminar room • from the doorway',(-.781,1.98,1.554),(-1.664,5.294,1.285),20.3),
      (1727,'Writing surfaces and folding partition',(-4.27,2.144,1.68),(-1.177,5.354,1.197),20.3),
      (1728,'Seminar room • 24 places',(1.334,7.833,1.597),(-1.856,4.555,1.123),20.8),
      (1729,'Seminar room • stationery',(.567,2.189,1.267),(-.382,3.34,.81),42.8),
      (1730,'To the study room',(3.372,4.49,1.591),(2.996,9.227,1.446),22.85),
      (1731,'Kitchen • hot drinks and microwaves',(3.621,10.745,1.678),(-1.266,10.134,1.147),21.3),
      (1732,'Kitchen • return units',(-.728,12.46,1.671),(-2.836,9.715,1.124),21.8),
      (1733,'Microwaves',(-3.824,10.349,1.572),(-2.984,9.079,1.119),31.7),
      (1734,'Group and individual study',(2.999,14.041,1.661),(-1.062,18.659,1.16),21.5),
      (1735,'High counter and PCs',(-2.321,20.819,1.431),(.259,22.316,1.002),24.9),
      (1736,'Wing chairs and plywood tables',(-3.439,16.422,1.234),(-2.744,14.461,.774),21.4),
      (1737,'Study room • from the counters',(2.624,20.582,1.643),(-1.691,18.341,1.095),22.8),
      (1738,'Individual study',(-1.902,17.271,1.456),(-4.409,18.498,.936),28.31),
      (1739,'Table and power fittings',(-2.983,15.68,1.048),(-1.967,14.512,.631),28.2)):
        cam(f,i,'Graduate Hub  /  '+name,eye,target,lens)
def walks():
    name='Graduate Hub • '
    O.walk(name+'from the South Junction',[(54.487,6.208,G),(54.487,.018,G),(54.759,-.998,G),(55.296,-1.515,G),(56.441,-1.568,G),(57.035,-1.568,G),(58.281,-1.568,FG),(59.476,-1.568,FG),(61.294,-1.527,FG),(61.958,-1.239,FG),(62.205,-.817,FG),(X,.11,FG)])
    O.walk(name+'from the Print Room Café',[(67.373,-5.755,.047),(65.849,-5.796,.047),(63.119,-5.846,.047),(62.517,-5.722,.047),(62.191,-5.327,.047),(62.212,-4.217,CG),(X,-2.496,CG),(X,-1.588,FG),(X,.11,FG)])
    def w(t,pts):F.walk(name+t,[(x,y,0)for x,y in pts])
    # Through the open bay at right, around the kitchen table, past the
    # computer counters and to the reading chairs along the far wall.
    w('passage to the study room',[(0,.604),(.239,.947),(.655,1.039),(1.444,1.057),(2.414,1.028),(2.952,1.322),(3.186,1.973),(3.246,2.554),(3.246,7.633),(3.141,9.979),(3.137,12.518),(3.116,14.133),(2.83,14.633),(2.57,15.441),(2.48,17.464)])
    w('quiet study and computers',[(2.48,17.464),(2.446,19.515),(2.232,20.472),(1.559,20.869),(.24,20.938),(-1.776,20.922),(-2.467,20.697),(-2.696,20.113),(-2.693,18.29),(-2.998,17.833),(-3.372,17.692)])
    w('tea point and kitchenette',[(3.191,10.476),(2.658,10.287),(1.594,10.017),(.706,9.958),(-1.299,10.102),(-2.093,10.235),(-2.789,10.56),(-3.215,11.237),(-3.714,11.518)])
    w('seminar room and projector',[(0,.604),(-.136,.898),(-.426,1.129),(-.677,1.337),(-.746,2.097),(-.551,2.343),(.14,2.343),(.774,2.356),(1.052,2.754),(1.139,3.713),(1.178,5.076),(1.142,7.143),(.917,7.647),(.437,7.842),(-1.318,7.894)])
def fittings():
    g.group(K+'08 Fixtures and stationery')
    f=F
    # Permanent fittings on the ceiling and the dividing walls.
    for x,y in ((.541,4.225),(-2.576,5.728),(.391,10.167),(-3.727,12.024),(-2.569,16.31),(1.041,17.519),(2.239,19.927)):
        f.b('Extract frame',x,y,3.019,.523,.494,.034,CHROME)
        f.b('Extract',x,y,3.001,.494,.471,.016,'hubBronze')
        for i in range(13):f.b('Louvre',x,y+.034*(i-6),2.993,.491,.021,.015,WHT)
    for x,y in ((3.125,6.188),(-2.611,2.027),(-1.07,10.371),(-.813,16.171),(-2.634,21.018)):
        f.col('Detector',x,y,3.021,.073,.051,WHT,13,.086)
        f.col('Band',x,y,2.988,.067,.016,INK,13)
        f.col('Cap',x,y,2.966,.044,.039,WHT,13,.061)
        f.col('LED',x+.044,y,2.954,.007,.013,'mpBell',7)
    a=f.at(-2.442,A-.083)
    for i in range(2):
        q=a.at(-.272*i)
        q.b('Mount',0,0,1.48,.248,.024,.37,('hubTag','hubBlue')[i])
        q.b('Sheet',0,-.016,1.48,.213,.011,.312,'hubWhite')
        q.txt(('Print','Scan')[i],0,-.023,1.581,.046,'hubTag')
        for j in range(6):q.b('Detail',-.013,-.026,1.51-.023*j,.109+.023*(j%3),.003,.006,'mpFelt')
    # Reusable mobile writing surface with original, non-institutional
    # discussion prompts. Preserve a large blank white area for the user.
    a=f.at(LEFT+.069,5.238,T)
    a.txt('POSTGRADUATE  SEMINAR',-.762,-.023,2.104,.106,'hubBlue')
    a.b('Line',-.802,-.023,1.991,2.371,.007,.011,'mpSlate')
    for i,name in enumerate(('01     Introduction','02     Research methods','03     Discussion')):
        a.txt(name,-.801,-.023,1.838-.258*i,.103,INK)
    for j in range(4):
        x=.659+.391*j
        a.b('Sticky note',x,-.022,1.944-.102*(j%2),.182,.008,.179,(GOLD,'mpIce')[j%2])
        a.b('Ink',x,-.029,1.966-.102*(j%2),.101,.006,.009,INK)
    for x in (-3.745,-2.994,-1.333,-.598):
        a=f.at(x,BACK-.067)
        a.b('Outlet',0,0,1.224,.129,.057,.081,'hubWhite')
        for j in (-1,1):a.b('Socket',.031*j,-.027,1.225,.023,.018,.022,INK)
    # Corridor map and kitchen reminder beside the study room.
    q=f.at(RIGHT-.066,7.063,-T)
    q.b('Interpretation panel',0,-.037,1.591,1.523,.047,1.131,'hubTag',.01)
    q.txt('Graduate Hub',0,-.067,1.981,.138,WHT)
    for i,(text,w) in enumerate((('Study room   >',1.09),('Kitchen   >',.77),('Seminar room',1.108))):
        q.b('Inset',0,-.063,1.727-.187*i,w,.014,.123,'hubWhite')
        q.txt(text,0,-.072,1.721-.187*i,.092,'hubTag')
    q=f.at(.31,D-.091)
    q.b('Panel',0,-.022,1.786,1.19,.06,.463,'hubBlue')
    q.txt('Shared facilities',0,-.061,1.843,.104,'mpWhite')
    q.txt('Please leave the kitchen tidy',0,-.062,1.684,.057,'mpWhite')
