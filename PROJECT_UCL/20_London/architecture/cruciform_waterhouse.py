"""Waterhouse, the side facing the College gates. Roof/light studies for shot 16.

Read with research/cruciform_waterhouse.md. All sizes are in local metres,
referenced to the extant 008 model. Only installed by cruciform_detail.
"""
from cruciform_parts import *
P='Waterhouse | '
STUDY=D+'16 • '
PI8=pi/8
S8,C8=sin(PI8),cos(PI8)

def refit(uch):
    """Limit the new eaves to the Gower slopes of the two main ward ridges.

    u is the signed along-ridge station from the 008 crossing. v points
    towards Gower on both diagonals. The back eaves, hips and end ridges
    are preserved. The old continuous 6.75 m lip hung far over the actual
    wall in the central courts, obscuring both ranks of attic windows.
    """
    import cruciform_lodge
    court_lattice(cruciform_lodge)
    original=uch.roof
    if getattr(original,'_waterhouse',False):return
    def profile(name,x,y,z,w,d,h,tw,td,mat='slate',rot=0,hips=True):
        previous=geo.GROUP
        if (name!='Long ridge' or previous!='06 Cruciform / Diagonal ward ranges'
                or (w,d,tw,td)!=(83,13.5,77,.24)):
            return original(name,x,y,z,w,d,h,tw,td,mat,rot,hips)
        group(STUDY+'Ward eaves')
        try:
            # 27432119. At the forward pavilions the ridge joins the rear
            # of the gabled cap. Gradual setback under each return roof.
            if rot>0:
                front=[(11.22,4.67),(18.17,4.49),(19.82,5.85),(28.77,5.91),
                       (30.39,4.19),(39.36,4.21),(39.94,5.05)]
            else:
                front=[(10.89,4.32),(18.21,4.18),(19.31,5.61),(28.77,5.57),
                       (30.06,4.04),(39.59,3.92),(39.96,5.26)]
            rows=[(-w/2,d/2),(6.37,d/2)]+front+[(w/2,front[-1][1])]
            if rot<0:rows=[(-u,v)for u,v in rows[::-1]]
            # Ring order around the X axis. Split the changing-pitch
            # panels explicitly to avoid non-planar quads on the hips.
            pts=geo.rotate([p for u,v in rows for p in ((u,-d/2,0),(u,v,0),
                (u*tw/w,td/2,h),(u*tw/w,-td/2,h))],(x,y,z),rot)
            last=len(pts)-4
            faces=[(3,2,1,0),tuple(range(last,last+4))]
            for i in range(0,last,4):
                for a in range(4):
                    j,k=i+a,i+(a+1)%4
                    faces.extend(((j,k,k+4),(k+4,j+4,j)))
            mesh('Recessed ward slopes',pts,faces,mat)
            if hips:
                for i in (0,last):
                    for j in (0,1):beam('Lead hip',pts[i+j],pts[i+3-j],.049,'lead',6)
            return [pts[i]for i in (0,last,last+1,1,3,last+3,last+2,2)]
        finally:
            group(previous)
    profile._waterhouse=True
    uch.roof=profile

def flues():
    """Paired open shelters visible just outside the staircase lantern."""
    group(STUDY+'Louvred flue heads')
    key=P+'Capped flue'
    with prototype(key):
        f=Face(0,0)
        f.l(0,0,-.04,3.541,2.176,1.199,'whRedBrick','Flue')
        for z,w,d,h,m in [(1.527,2.198,1.223,.086,'whStone'),
                (1.737,2.198,1.223,.076,'whStone'),(2.729,2.254,1.261,.102,'whMouldTerracotta'),
                (2.839,2.271,1.273,.064,'whStone'),(3.139,2.269,1.319,.086,'whStone'),
                (3.342,2.265,1.291,.133,'whMouldTerracotta'),(3.451,2.326,1.355,.087,'whSmutBrick'),
                (3.516,2.399,1.424,.082,'whMouldTerracotta'),(3.581,2.397,1.417,.062,'whWetLead')]:
            f.b(0,0,z,w,d,h,m,'Flue band')
        # The openings run across the width. Daylight passes through
        # both the short and long faces beneath a dark oversailing cap.
        for t in (-.469,.469):
            for u in (-.934,0,.934):
                f.l(u,t,3.596,4.917,.291,.286,'whRedBrick','Brick pier')
                for z,h,b in ((3.669,.091,.328),(4.812,.097,.343)):
                    f.b(u,t,z,b,b,h,'whMouldTerracotta','Cap moulding')
        f.b(0,0,4.901,2.299,1.344,.126,'whSmutBrick','Soffit')
        f.b(0,0,4.984,2.414,1.444,.077,'whMouldTerracotta','Coping')
        f.b(0,0,5.046,2.489,1.527,.052,'whWetLead','Folded lead')
        for s in (-1,1):
            f.rod((-1.233,.739*s,5.059),(1.233,.739*s,5.059),.026,'whOxideLead',7)
        for u in (-.91,0,.91):f.rod((u,-.717,5.084),(u,.717,5.084),.023,'whWetLead',6)
    # Re-seat only the two existing instances made by wards.cupola().
    # Keep the remote chimneys as they are. Never edit the shared library.
    for i,(parent,parent_group,n,loc,rot,scale) in enumerate(geo.REFS):
        if parent or parent_group!=D+'12 • Stair projection and belfry' or n!='UCH | stack':continue
        if abs(loc[1]+107.67)>.001:continue
        p=(5.44,-109.83,20.776)if loc[0]>0 else(-6.87,-109.46,20.776)
        geo.REFS[i]=(None,geo.GROUP,key,p,rot,scale)

def clipped_slates(x,y,z,r,Z,R,n,width,tones,rng):
    """Octagonal, diminishing courses with a 16 mm overhang at the tail."""
    # The solid shell and the principal lead rolls are already present.
    # Lay real shallow laps, with a narrow returned underside at each butt.
    for j in range(8):
        f=Face(x,y,pi-.021+j*pi/4)
        for k in range(n):
            a=z+(Z-z)*k/n+.002;b=z+(Z-z)*(k+1)/n-.002
            p=r+(R-r)*(a-z)/(Z-z);q=r+(R-r)*(b-z)/(Z-z)
            count=max(2,round(2*S8*p/width))
            offset=.5*(k%2) if count>2 else 0
            for i in range(count+int(offset>0)):
                u=max(0,(i-offset)/count);v=min(1,(i+1-offset)/count)
                left=2*u-1;right=2*v-1
                projection=.021+rng.uniform(-.002,.003)
                verts=[f.p(h*S8*t+eps,t*C8+d,z0) for t,d,z0 in (
                        (p,projection,a),(q,.004,b),(p,-.008,a))
                        for h,eps in ((left,.002),(right,-.002))]
                mesh('Staggered slate',verts,[(0,1,3,2),(4,5,1,0)],rng.choice(tones))

def capping(f,u,t,z,r,m):
    for h,d,s in ((-.083,r*.71,.042),(-.021,r*.83,.043)):
        cyl('Plinth',f.p(u,t,z+h),d,s,m,8)
    sphere('Terracotta stop',f.p(u,t,z+r*.63),r,m,11,7)
def staircase():
    group(STUDY+'Stair lantern')
    rng=Random(1905)
    x,y=-1.669,-113.31
    clipped_slates(x,y,22.203,5.411,26.965,2.098,25,.321,
        ('whPewterSlate','whPewterSlate','whPewterSlate','whHazeSlate','whOxideSlate'),rng)
    # A roof vent on the front facet of the smaller stair turret.
    f=Face(x,y,pi-.021)
    cheek=[(-1.623,26.792),(1.623,26.792),(0,29.602)]
    f.poly(cheek,1.812,2.211,'whRedBrick','Vent cheek')
    verts=[f.p(u,v,z)for v,w in ((2.166,1.623),(.072,1.433))for u,z in (
             (-w,26.787),(w,26.787),(0,29.587))]
    mesh('Vent ridge',verts,[(0,1,2),(5,4,3),(1,4,5,2),(2,5,3,0),(0,3,4,1)],'whSmutBrick')
    for s in (-1,1):
        f.rod((s*1.709,2.212,26.712),(0,2.212,29.649),.078,'whMouldTerracotta',8)
        f.rod((s*1.433,2.24,26.814),(0,2.24,29.338),.037,'whSmutBrick',6)
        f.rod((s*1.647,2.114,26.914),(0,2.114,29.736),.041,'whWetLead',7)
    f.rod((0,2.237,29.643),(0,-.053,29.648),.083,'whSmutBrick',8)
    capping(f,0,2.188,29.693,.103,'whMouldTerracotta')
    for u in (-.256,0,.256):
        f.b(u,2.228,27.24,.159,.043,.413,'whDeep','Vent')
        curve(f.offset(u),2.294,27.444,.081,.084,.046,.089,'whMouldTerracotta',8)
        for s in (-1,1):f.b(u+s*.104,2.263,27.226,.048,.121,.435,'whMouldTerracotta','Vent frame')
    for z,w,h,m in ((26.968,.985,.091,'whMouldTerracotta'),(27.532,.904,.069,'whMouldTerracotta'),
                    (27.596,.947,.042,'whWetLead'),(26.826,3.107,.058,'whSmutBrick')):
        f.b(0,2.289,z,w,.189,h,m,'Vent sill')
    for i in (-1,1):
        ring(f,i*.223,2.258,27.832,.183,.039,'whMouldTerracotta',13)
        boss(f,i*.211,2.29,27.823,.075,.112,'whSmutBrick')
    ring(f,0,2.257,28.149,.179,.033,'whMouldTerracotta',12)
    boss(f,0,2.293,28.147,.112,.113,'whRedBrick',8)
    # The belfry is seen in silhouette. Maintain the existing louvres
    # and caps. Narrow stiles receive lead facings with rolled edges.
    x,y=-1.57,-118.081
    group(STUDY+'Bell tower')
    grey=('whPewterSlate','whGreySlate','whGreySlate','whGreySlate','whWelshSlate','whWelshSlate')
    clipped_slates(x,y,33.05,3.298,35.138,2.106,11,.304,grey,rng)
    clipped_slates(x,y,35.45,2.334,40.331,.133,22,.294,grey,rng)
    for j in range(8):
        g=Face(x,y,pi-.021+j*pi/4)
        for u in (-1.164,-.386,.386,1.164):
            g.l(u,3.047,29.644,32.591,.104,.053,'whWetLead','Stile facing')
            for s in (-1,1):g.rod((u+s*.053,3.052,29.678),(u+s*.053,3.052,32.624),.016,'whOxideLead',6)
            g.b(u,3.012,32.572,.147,.17,.068,'whOxideLead','Weather fillet')
        for z,w,t,m in ((29.341,2.516,3.07,'whWetLead'),(32.726,2.521,3.078,'whOxideLead'),
                        (33.047,2.494,3.034,'whWetLead'),(35.445,1.779,2.119,'whOxideLead')):
            g.rod((-w/2,t,z),(w/2,t,z),.045,m,7)

def gutter(f,w,t,z):
    """Rainwater channel with a hollow throat and a rolled outside lip."""
    half=w*.5
    # Section is an extruded open return, not a solid cylinder.
    section=[(-.103,.068),(-.103,-.051),(-.058,-.103),(.055,-.103),
             (.109,-.048),(.109,.041),(.085,.041),(.085,-.039),
             (.043,-.083),(-.045,-.083),(-.083,-.044),(-.083,.068)]
    g=f.offset(0,t,pi/2)
    # u in the turned frame is -t in the original one.
    g.poly([(-v,z+h)for v,h in section],-half,half,'whIron','Rainwater channel')
    for d,h in ((.098,.039),(-.092,.068)):
        f.rod((-half,t+d,z+h),(half,t+d,z+h),.025,'whWetLead',8)
    n=max(2,round(w/1.367))
    for j in range(n+1):
        u=(j/n-.5)*(w-.054)
        for a,b in zip(section[:5],section[1:6]):
            f.rod((u,t+a[0],z+a[1]),(u,t+b[0],z+b[1]),.024,'whFilletIron',6)

def rainhead():
    with prototype(P+'Rainwater head'):
        f=Face(0,0)
        # Half-round external soil pipe, coupled at cast sockets.
        path=[(-.205,20.473),(.202,20.473),(.202,20.396),
              (.171,20.384),(.151,20.224),(.084,20.157),
              (-.084,20.157),(-.151,20.224),(-.171,20.384),(-.205,20.396)]
        f.poly(path,.071,.425,'whIron','Rainwater head')
        f.b(0,.276,20.408,.413,.347,.045,'whFilletIron','Hopper rim')
        f.b(0,.266,20.229,.323,.342,.034,'whFilletIron','Hopper rim')
        for s in (-1,1):
            f.b(.217*s,.184,20.333,.108,.162,.109,'whIron','Ear')
            boss(f,.227*s,.283,20.336,.029,.103,'whFilletIron',7)
        t=.282
        f.rod((0,t,1.813),(0,t,20.216),.064,'whIron',12)
        for k,z in enumerate((2.39,4.62,6.641,8.469,10.791,13.287,15.413,17.732,20.048)):
            cyl('Pipe socket',f.p(0,t,z),.078,.123,'whIron',10,.091)
            cyl('Socket bead',f.p(0,t,z+.053),.095,.029,'whFilletIron',10)
            cyl('Socket bead',f.p(0,t,z-.069),.082,.024,'whFilletIron',10)
            if k in (0,2,4,6,8):
                f.b(0,t-.089,z,.265,.142,.067,'whIron','Saddle')
                for s in (-1,1):boss(f,s*.103,t-.005,z,.019,.067,'whFilletIron',7)
        cyl('Shoe',f.p(0,t,1.914),.109,.199,'whIron',10,.077)
        f.rod((0,t,20.421),(0,.318,20.726),.065,'whIron',8)
        f.b(0,.271,20.681,.239,.261,.111,'whIron','Outlet')
def rooflight():
    with prototype(P+'Ward dormer'):
        f=Face(0,0)
        # Existing arched window in a little red-brick gabled dormer.
        f.poly([(-.985,22.914),(.985,22.914),(0,23.692)],.127,.339,'whRedBrick','Gable end')
        for s in (-1,1):
            f.l(s*.826,.242,20.961,22.956,.182,.169,'whRedBrick','Cheek')
            for z in (21.094,22.118,22.189,22.838):
                f.b(s*.797,.293,z,.278,.172,.061,'whMouldTerracotta','String')
            f.poly([(s*1.083,22.813),(s*1.083,22.942),(0,23.744),(0,23.618)],
                   .234,.384,'whMouldTerracotta','Raking coping')
            f.rod((s*1.092,.315,22.949),(0,.315,23.763),.039,'whWetLead',7)
            f.rod((s*1.091,.387,22.895),(0,.387,23.709),.018,'whIron',7)
            f.b(s*.813,.344,22.813,.161,.125,.223,'whMouldTerracotta','Console')
        arch(f,0,.408,22.193,.628,.619,.111,.174,'whMouldTerracotta',13,True)
        arch(f,0,.408,22.193,.744,.732,.029,.119,'whSmutBrick',16)
        f.b(0,.369,20.978,1.676,.307,.118,'whMouldTerracotta','Cill')
        f.b(0,.407,21.047,1.668,.243,.027,'whWetLead','Drip')
        boss(f,0,.374,23.134,.139,.103,'whSmutBrick',13)
        ring(f,0,.393,23.137,.098,.024,'whMouldTerracotta',13)
        for s in (-1,1):
            f.b(.197*s,.321,21.691,.021,.047,1.134,'cuGlaze','Sash bar')
        f.b(0,.333,22.189,1.162,.056,.036,'cuGlaze','Blind box')

def fanlight(f,w,closed):
    """Two different heads above the forward projections, as seen from Gower."""
    r=.242*w
    if closed:
        roundtop(f,0,.252,21.027,r,2.183,.057,'whRedBrick',36)
        arch(f,0,.292,21.038,r-.049,2.119,.058,.057,'whSmutBrick',25)
        # North: the small flanking recesses also have brick returns.
        for s in (-1,1):
            g=f.offset(s*w*.36)
            g.b(0,.249,21.784,.892,.097,1.623,'whSmutBrick','Blind recess')
            g.b(0,.298,21.739,.679,.018,1.461,'whRedBrick','Recessed infill')
            for a in (-1,1):g.b(a*.391,.322,21.782,.117,.129,1.694,'whMouldTerracotta','Return')
            g.b(0,.331,22.617,1.029,.16,.184,'whRedBrick','Soldiers')
            g.b(0,.306,22.724,1.081,.241,.071,'whMouldTerracotta','Hood')
    else:
        arch(f,0,.251,21.046,r-.112,2.043,.081,.112,'cuGlaze',28)
        for i in range(-2,3):
            u=i*w*.089
            h=2.099*sqrt(1.-(u/(r-.061))**2)
            for t in (-1,1):
                f.l(u+t*.054,.188,21.073,21.071+h,.023,.051,'cuGlaze','Sash moulding')
        for i in (-3,-2,-1,0,1,2):
            u=(i+.5)*w*.089
            h=2.128*sqrt(max(.01,1.-(u/(r-.049))**2))
            f.l(u,.167,21.073,21.092+h,.028,.052,'sash','Glazing bar')
        for v in (.311,1.246,1.715):
            width=2*(r-.052)*sqrt(1-(v/2.094)**2)
            f.b(0,.183,21.046+v,width,.043,.031,'sash','Glazing bar')
        for s in (-1,1):
            g=f.offset(s*w*.36)
            arch(g,0,.286,22.19,.394,.589,.105,.171,'whMouldTerracotta',17,True)
            for a in (-1,1):g.b(a*.428,.192,21.581,.094,.151,1.272,'whRedBrick','Return')
            g.b(0,.219,22.177,.738,.049,.044,'sash','Head rail')
    # Recessed architrave, banded corners and flat-rubbed brick ridges.
    arch(f,0,.362,21.05,r+.155,2.308,.129,.212,'whMouldTerracotta',29,True)
    arch(f,0,.396,21.05,r+.294,2.441,.046,.167,'whSmutBrick',29)
    f.b(0,.364,21.124,2*r+.391,.196,.045,'whWetLead','Sill flashing')
    for s in (-1,1):
        u=s*(w/2-.231)
        f.b(u,.166,23.287,.471,.363,1.033,'whRedBrick','Corner quoin')
        for z,h,d,m in ((22.913,.084,.426,'whMouldTerracotta'),(23.467,.094,.436,'whSmutBrick'),
                (23.616,.183,.428,'whRedBrick'),(23.788,.107,.455,'whMouldTerracotta'),
                (23.858,.053,.466,'whWetLead')):
            f.b(u,.181,z,d+.083,d,h,m,'Quoin course')
        f.rod((.421*w*s,.233,23.746),(0,.233,26.502),.051,'whWetLead',7)
        f.rod((.405*w*s,.325,23.742),(0,.325,26.392),.039,'whMouldTerracotta',7)
        f.rod((s*(w/2-.103),.308,23.853),(s*.41*w,.308,23.853),.033,'whWetLead',7)
        f.b(s*(w/2-.415),.205,23.771,.719,.219,.154,'whMouldTerracotta','Shoulder')
        f.b(s*.304,.354,25.542,.107,.154,.418,'whMouldTerracotta','Corbel')
    f.b(0,.326,25.763,.873,.239,.128,'whMouldTerracotta','Keystone')
    f.b(0,.349,25.852,.931,.197,.059,'whSmutBrick','Drip')

def courts():
    outline=next(w['xy']for w in json.loads((ROOT/'02_GIS/campus_context.json').read_text())['polygons']if w['id']==27432119)
    rainhead()
    rooflight()
    for j in (0,3,6,110,113,116,117):
        f,w=line(outline[(j+1)%len(outline)],outline[j])
        if w<2.9:continue
        projected=j in (3,113)
        central=j in (0,116,117)
        group(STUDY+('North gable' if j==113 else 'South gable') if projected else STUDY+'Court returns')
        gutter(f,w-.061,.333,20.844)
        for s in (-1,1):
            if not central:instance(P+'Rainwater head',f.p(s*(w/2-.2),0,0),f.a)
        if projected:
            fanlight(f,w,j==113)
        elif w>=6.2:
            n=max(1,round(w/3.31))
            for i in range(n):
                u=(i-(n-1)*.5)*w/n
                instance(P+'Ward dormer',f.p(u,0,0),f.a)


def vault(f,t0,t1,m):
    """Join the two openings at a proper groin, above the through route.
    For every q the soffit is the higher of the main elliptical arch and
    the transverse arch. Keep the existing profile at the street face.
    """
    old=geo.GROUP
    group(STUDY+'Intersecting vault')
    try:
        verts=[];faces=[]
        rows=[t0]+[.609-.599*cos(i*pi/20)for i in range(21)]+[t1]
        for j,t in enumerate(rows):
            cut=2.335+.604*sqrt(max(0.,1.-((t-.609)/.599)**2))
            base=max(2.766,cut)
            prof=[(-1.223,base)]
            for i in range(65):
                angle=i*pi/64
                prof.append((-1.121*cos(angle),max(cut,2.766+.961*sin(angle))))
            prof.extend(((1.223,base),(1.223,4.078),(-1.223,4.078)))
            n=len(prof);start=len(verts)
            verts.extend(f.p(x,t,z)for x,z in prof)
            if not j:faces.append(tuple(reversed(range(n))))
            else:
                for i in range(n):
                    a=start+i;b=start+(i+1)%n
                    faces.append((a-n,b-n,b,a))
        faces.append(tuple(range(start,start+n)))
        mesh('Intersecting soffits',verts,faces,m)
    finally:
        group(old)

def court_lattice(lodge):
    """Four diagonal openings per coping bay, as on the ramp photograph.
    Pass a derived local facade to this one function only. All dimensions
    of the court and the ramp itself remain untouched.
    """
    original=lodge.courts
    portico=lodge.portico
    if getattr(original,'_waterhouse',False):return
    class LodgeFace(Face):
        def offset(self,u,t=0,a=0):
            q=super().offset(u,t,a)
            return LodgeFace(q.x,q.y,q.a)
        def l(self,u,t,bot,top,w,d,m='stone',name='Ashlar'):
            # A narrow metal guard sits on the low plinth opposite the
            # ramp. Recess two coplanar pier faces behind the capitals.
            if name in ('Pier','Impost'):
                if (bot,top,w,d)==(1.385,3.57,.573,1.331):return
                if (bot,top,w,d)==(2.942,3.882,.577,1.927):w=.563
            super().l(u,t,bot,top,w,d,m,name)
        def poly(self,path,t0,t1,m='stone',name='Arch stone'):
            if name=='Arch soffit' and len(path)==35 and path[0]==(-1.121,4.078):
                return vault(self,t0,t1,m)
            if name!='Lattice':
                return super().poly(path,t0,t1,m,name)
            if abs(self.x)<6:return  # The solid panels at the lodge carry the nameboard.
            a,b,c,d=path
            mid=(a[0]+c[0])*.5
            old=geo.GROUP
            group(STUDY+'Pierced parapet')
            try:
                for l,r in ((a[0],mid),(mid,c[0])):
                    super().poly([(l,a[1]),(l,b[1]),(r,c[1]),(r,d[1])],
                                 t0,t1,'whMouldTerracotta','Lattice')
                    u=(l+r)/2
                    if a[1]<c[1]:
                        boss(self,u,t1+.015,(a[1]+c[1])/2,.044,.046,'whSmutBrick',4)
            finally:
                group(old)
    def install(f):
        original(LodgeFace(f.x,f.y,f.a))
    install._waterhouse=True
    lodge.courts=install
    lodge.portico=lambda f:portico(LodgeFace(f.x,f.y,f.a))

def short_returns():
    # 008 skipped the short, angled changes in wall line. The chalky strings
    # should still make the turn at either end of each projected bay.
    group(STUDY+'Ward returns')
    outline=next(w['xy']for w in json.loads((ROOT/'02_GIS/campus_context.json').read_text())['polygons']if w['id']==27432119)
    for j in (1,5,7,8,108,109,111,115):
        f,w=line(outline[j+1],outline[j])
        for z,h,d,m in ((6.65,.133,.115,'whMouldTerracotta'),(10.845,.084,.073,'whStone'),
                (15.19,.118,.081,'whStone'),(15.6,.103,.077,'whStone'),(18.972,.103,.127,'whStone'),
                (19.336,.098,.11,'whStone'),(19.76,.099,.117,'whStone'),(20.251,.151,.181,'whMouldTerracotta'),
                (20.535,.114,.277,'whMouldTerracotta'),(20.714,.111,.453,'whSmutBrick')):
            f.b(0,.056,z,w+.106,d,h,m,'Return course')
        for i in range(max(1,round(w/.319))):
            u=w*((i+.5)/max(1,round(w/.319))-.5)
            f.b(u,.156,20.37,.132,.258,.161,'whMouldTerracotta','Modillion')
        if j in (5,111):
            gutter(f,w+.137,.284,20.828)
            v=w*.33 if j==111 else -w*.33
            f.b(v,.093,11.164,.14,.261,17.831,'whSmutBrick','Angle brick')
            for z in (3.564,8.011,12.358,16.68):
                f.b(v,.159,z,.159,.167,.142,'whMouldTerracotta','Corbel')
def sashes():
    """The actual ward frames are shared. Give the two moving sashes
    different reflected sightlines, including over the old roller blind.
    """
    for i in range(4):
        with kit('Cruciform • moulded sash '+str(i)):
            group(P+'Sash furniture')
            g=Face(0,0)
            for j,(z,Z)in enumerate(((.048,1.355),(1.455,2.708))):
                a,b=(.278,.29)if not j else(.307,.291)
                # The glazed face is only one surface. The existing inset
                # and blind provide the reflected and transmitted backing.
                verts=[g.p(u,t,h)for u,t,h in ((-.561,a,z),(.561,a,z),(.561,b,Z),(-.561,b,Z))]
                mesh('Wavy sash glass',verts,[(0,1,2,3)],'clearPaneWHWard')
                for s in (-1,1):
                    g.rod((s*.555,a+.014,z),(s*.555,b+.014,Z),.009,'whStone',5)
            g.b(0,.367,1.411,.111,.059,.043,'whFilletIron','Sash fastener')
            g.b(-.024,.407,1.431,.095,.024,.022,'whWetLead','Lever')
            for s in (-1,1):
                g.b(s*.367,.347,.085,.113,.04,.031,'whFilletIron','Lift')
                g.b(s*.367,.369,.062,.141,.024,.014,'whWetLead','Lip')
            if i in (1,3):
                g.rod((.492,.292,2.04),(.492,.288,1.586),.006,'whIron',5)
                g.b(.492,.291,1.587,.017,.031,.076,'whFilletIron','Blind pull')
                g.b(0,.283,2.089,1.099,.006,.013,'whStone','Blind hem')
            g.b(0,.514,-.079,1.859,.091,.019,'whWetLead','Lead sill')
            for s in (-1,1):
                g.b(s*.873,.494,-.046,.041,.098,.071,'whSmutBrick','End dam')

def rail_lights():
    group(STUDY+'Court dressings')
    # The two stretcher-bond infills beside the accessible ramp occupy the
    # old openings behind the masonry reveals. No new protrusion on the path.
    a,b=3.469,27.485
    w=(b-a)/round((b-a)/2.748)
    for j in (0,1):
        f=A.offset(a+(j+.5)*w,-.076)
        f.b(0,.165,.933,1.202,.024,1.414,'whRedBrick','Infilled court light')
        for s in (-1,1):
            f.b(s*.605,.173,.948,.026,.042,1.407,'whSmutBrick','Brick return')
    # Rainwater scars below the three-step ledges of the apron.
    for s,a,b in ((-1,3.454,23.74),(1,3.469,27.485)):
        w=(b-a)/round((b-a)/2.748)
        f=A.offset(s*(a+b)*.5,-.076)
        for k in range(round((b-a)/w)):
            u=w*(k+.5)-(b-a)*.5
            g=f.offset(u)
            for x in (-.619,.619):g.b(x,.207,1.609,.15,.028,.07,'whSmutBrick','Upper stop')
            for i in range(-2,3):
                g.b(i*.306,.211,1.742,.012,.137,.173,'whSmutBrick','Lintel joint')
            # Recessed weather drip along the horizontal course.
            g.b(0,.211,2.001,w-.013,.041,.031,'whIron','Undercut')
            for i in range(3):
                g.b(w*(i/3-.333),.22,2.031,.016,.012,.077,'whSmutBrick','Coping joint')

def porch():
    group(STUDY+'Ramp arch')
    for s in (-1,1):
        # The side arch springs above the side access. Its inner face
        # carries the same alternating bands as the front arch.
        f=A.offset(s*1.516,.609,s*pi/2)
        round_opening(f,2.335,.599,.604,2.992,.279,.561,'whRedBrick',20)
        dressed(f,.313,2.335,.598,.602,.149,.606,'whMouldTerracotta','cuGranite',13)
        curve(f,.329,2.335,.751,.759,.043,.067,'whSmutBrick',19)
        for h,m in ((3.158,'cuGranite'),(3.316,'whMouldTerracotta'),(3.497,'cuGranite')):
            f.b(0,.288,h,1.276,.062,.117,m,'Return band')
        if s<0:
            # Wrought-iron screen beyond the upper landing.
            for u in (-.553,.553):
                f.l(u,.076,1.345,2.382,.041,.044,'ironInk','Post')
                f.b(u,.076,1.416,.081,.083,.079,'whIron','Foot')
            for z in (1.397,1.493,2.257,2.329):f.b(0,.076,z,1.121,.033,.027,'ironInk','Rail')
            for i in range(9):
                u=(i-4)*.113
                f.l(u,.076,1.378,2.392,.017,.019,'ironInk','Square bar')
                cyl('Spear',f.p(u,.076,2.424),.026,.109,'ironInk',5,.002)
            for i in (-1,1):
                for j in (1,2,3):
                    ring(f,i*.226,.074,1.403+.244*j,.106,.011,'ironInk',15)
        # The front pier carries a tapered iron hopper with a small
        # crook under its cornice. Both brackets sit outside the ramp.
        p=A.offset(s*1.816,1.342,s*pi/2)
        p.rod((0,.088,1.278),(0,.088,3.356),.052,'whFilletIron',10)
        for z in (1.381,2.107,3.223):
            cyl('Drain collar',p.p(0,.084,z),.071,.062,'whIron',9)
            p.b(0,.019,z,.188,.064,.047,'whFilletIron','Drain clamp')
            for v in (-1,1):boss(p,.074*v,.068,z,.014,.027,'whWetLead',7)
        p.poly([(-.076,3.278),(.076,3.278),(.149,3.512),(-.149,3.512)],-.034,.197,'whIron','Head')
        p.b(0,.094,3.508,.318,.259,.066,'whFilletIron','Hopper lip')
        p.rod((0,.083,3.497),(0,.083,3.589),.062,'whIron',9)
        p.rod((0,.083,3.589),(0,-.054,3.702),.062,'whIron',9)
        for v in (-1,1):
            p.b(v*.104,.207,3.457,.033,.026,.079,'whFilletIron','Casting rib')
        for j in range(5):
            z=2.345+j*.161
            f.b(-s*.735,.299,z,.289,.053,.094,'whMouldTerracotta'if j%2 else'cuGranite','Course end')

def glazing():
    group(STUDY+'Lodge roof')
    # Only these two batches of thin panes change. The front doors
    # and internal glazing keep their library clear glass.
    # Scope the old x+y bond correction to the ward shell only.
    for g,source,new in ((D+'02 • Lodge and inscription','clearPane','clearPaneWHLodge'),
                  (D+'03 • Slate, lead and parapet','clearPane','clearPaneWHDormer'),
                  ('06 Cruciform / Diagonal ward ranges','redbrick','whWardBrick')):
        key=(None,g,source,False,0)
        if key in geo.DATA:
            geo.DATA[(None,g,new,False,0)]=geo.DATA.pop(key)
    for s in (-1,1):
        g=A.offset(s*2.739,.114)
        # Zinc soakers beneath the cut slates. A thin return closes the
        # gap between tapered tile rows and the straight dormer cheek.
        for u,U in ((1.734,2.206),(3.267,3.557)):
            for j in range(15):
                a=7.043+j*.13;b=a+.129
                pts=[A.p(s*d,.061-.31*(z-7.032),z)for d,z in ((u,a),(U,a),(U,b),(u,b))]
                mesh('Cheek flashing',pts,[(0,1,2,3)if s>0 else(3,2,1,0)],'whGreySlate')
        for a in (-1,1):
            g.rod((a*.521,.132,7.165),(a*.521,.132,8.842),.017,'whWetLead',7)
            g.rod((a*.609,-.037,7.067),(a*.609,-.645,8.983),.031,'whWetLead',7)
            g.b(a*.48,.117,7.979,.024,.071,1.719,'whStone','Lining')
            g.b(a*.341,.067,7.213,.087,.042,.023,'whIron','Lift')
        g.b(0,.077,7.996,.901,.048,.047,'cuGlaze','Meeting rail')
        g.b(0,.119,7.998,.091,.049,.035,'whFilletIron','Sash catch')
        g.rod((-.642,.278,8.932),(.642,.278,8.932),.018,'whWetLead',7)
        # Separate textile shade and sill within the reveal. The two
        # landings are occupied differently at the end of the day.
        h=8.471 if s<0 else 8.131
        g.b(0,-.164,8.835,.973,.084,.097,'whWetLead','Roller')
        g.l(0,-.159,h,8.832,.907,.021,'whLinen','Roller blind')
        g.b(0,-.147,h,.938,.048,.029,'whWetLead','Weight')
        g.b(0,-.142,h+.041,.907,.008,.009,'whStone','Hem')
        g.rod((s*.434,-.137,8.812),(s*.434,-.137,7.979),.005,'whIron',5)
        g.b(0,-.286,7.119,.971,.732,.061,'cuGreige','Rebated sill')
        # Rolled verge, stepped cap and small standing joints
        for z,d,u,U in ((7.057,.239,2.344,3.767),(7.063,.106,3.762,4.467)):
            A.rod((s*u,d,z),(s*U,d,z),.031,'whWetLead',8)
        A.rod((s*3.817,-.522,9.078),(s*3.817,-7.276,9.078),.022,'whOxideLead',7)
        for u in (.464,1.046,1.672,2.208,2.896,3.513):
            A.rod((s*u,-.522,8.964),(s*u,-.522,9.097),.022,'whOxideLead',6)
    A.b(0,-.492,9.017,7.774,.103,.121,'whWetLead','Ridge welt')
    A.rod((-3.912,-.455,9.081),(3.912,-.455,9.081),.026,'whOxideLead',8)
    for x in (-2.646,-.881,.881,2.646):
        g=A.offset(x)
        g.b(0,-.073,5.26,.099,.051,.036,'whFilletIron','Catch')
        for s in (-1,1):
            g.b(s*.32,-.093,4.421,.093,.044,.031,'whFilletIron','Lift')
            g.b(s*.418,-.028,5.292,.021,.147,1.919,'whStone','Lining')
        g.b(0,.046,4.274,1.061,.262,.021,'whWetLead','Sill flashing')
        g.b(0,.183,4.254,1.063,.028,.052,'whIron','Sill return')


def grating():
    """The shallow punched tread on the accessible ramp (photo 85).
    Leave the load-bearing dark deck and its original joints in place.
    The new top skin is 4 mm above the deck with open metal returns.
    """
    group(STUDY+'Ramp tread')
    key=P+'Punched tread'
    with prototype(key):
        # Six rows of short slots. Use one connected sheet of top and
        # return faces per repeated panel, sharing every edge on the rim.
        verts=[];faces=[];indexed={}
        def point(u,t,z=0):
            key0=(round(u,6),round(-t,6),z)
            i=indexed.get(key0)
            if i is None:
                i=indexed[key0]=len(verts)
                verts.append(key0)
            return i
        def skirt(c):
            for a,b in zip(c,c[1:]+c[:1]):
                faces.append((point(*a,-.005),point(*a),point(*b),point(*b,-.005)))
        x,y=.1052,.449
        u=[-x];v=[-y]
        for i in range(6):
            c=x*(2*(i+.5)/6-1)
            u.extend((c-.0069,c+.0069))
        for j in range(13):
            c=y*(2*(j+.5)/13-1)
            v.extend((c-.019,c+.019))
        u.append(x);v.append(y)
        for i,(a,b)in enumerate(zip(u,u[1:])):
            for j,(c,d)in enumerate(zip(v,v[1:])):
                path=[(a,c),(a,d),(b,d),(b,c)]
                if i%2 and j%2:skirt(path)
                else:faces.append(tuple(point(*p)for p in path))
        outer=[(-x,z)for z in v]+[(z,y)for z in u[1:-1]]+[(x,z)for z in v[::-1]]+[(z,-y)for z in u[-2:0:-1]]
        skirt(outer[::-1])
        mesh('Rolled tread',verts,faces,'whGalvSteel')
    def surface(x):
        return (G-.101*(x-2.26)/(4.485-2.26) if x<=4.485
                else G-.101-(G-.107)*(x-4.485)/(12.893-4.485))
    for i in range(46):
        x=2.425+i*.23
        angle=atan((surface(x-.105)-surface(x+.105))/.21)
        instance(key,A.p(x,.737,surface(x)+.004),(0,angle,A.a))
    for i in range(5):
        instance(key,A.p(1.26+i*.23,.737,G+.004),A.a)
    for side in (-1,1):
        v=.737+side*.459
        A.rod((1.152,v,G+.005),(2.301,v,G+.005),.009,'whIron',6)
        for a,b in ((2.301,4.485),(4.485,12.884)):
            A.rod((a,v,surface(a)+.005),(b,v,surface(b)+.005),.009,'whIron',6)

def cameras():
    # Frozen reference composition of the film at its first, central
    # and last samples. The independent route stays in reel.py.
    for number,k,title in ((2070,0,'Threshold'),(2071,36,'Waterhouse'),(2072,71,'Departure')):
        v=k/71;u=.591*v+.409*(.5-.5*cos(pi*v))
        def move(a,b):return tuple(x*(1-u)+y*u for x,y in zip(a,b))
        p=move((1.865,-65.949,1.682),(-.781,-66.276,2.319))
        q=move((-.614,-99.125,6.318),(-.316,-99.164,8.817))
        camera(number,'Cruciform • '+title,p,q,14.94)
        CAMERAS[number].update(shift=.065,ev=.24,focus=dist(p,q),aperture=6.23,fit_pixels=[1920,816])

    for n,title,p,q,l in [
            (2073,'Cruciform • the two lanterns',(-1.116,-80.326,22.316),(-1.57,-117.598,30.82),22.328),
            (2074,'Cruciform • north gable',(-5.831,-80.921,14.673),(-15.293,-95.443,21.494),19.43),
            (2075,'Cruciform • the lodge lights',(-2.164,-72.175,1.648),(.116,-84.48,4.24),18.3),
            (2076,'Cruciform • ramp arch',A.p(8.08,.86,1.74),A.p(1.597,.62,1.758),20.65)]:
        camera(n,title,p,q,l)
        CAMERAS[n].update(ev=.15)
    CAMERAS[2074].update(shift=.024)
def build():
    flues()
    staircase()
    courts()
    short_returns()
    sashes()
    rail_lights()
    porch()
    glazing()
    grating()
    cameras()

