"""Four freestanding ensembles for an unoccupied orchestra pit.

No seating, lighting, performer, backdrop or room is included here. XY is
the footprint in metres, Z=0 the floor and -Y the audience. Parts are
drawn in local millimetres, then baked in metres into their own collection
prototype. Materials have no image dependencies. See research/PitStrings.md.
"""
from math import cos,sin,pi,tau,sqrt,hypot
from bisect import bisect_right
import geo as g
__all__=('PALETTE','kits','apply_materials')

PALETTE=dict(
    psFiddle='b65920',psCello='a5431c',psFiddleRib='874021',psCelloRib='77321b',
    psFiddleBack='ad5323',psCelloBack='99431f',
    psMaple='ce8448',psBridge='eec181',psReed='dba460',psAmber='d68e3e',
    psRose='622919',psScroll='813214',psBow='78301c',psEbony='241917',
    psHair='eed6a8',psCord='352523',psEcru='eee1be',psPearl='d8d9ce',
    psGold='e3b452',psLacquer='d89b41',psBell='ecbc63',psBellShade='975521',
    psCopper='c57b48',psNickel='c9c4b6',psSteel='999c9f',psSilver='e5e5e3',
    psGun='454449',psWire='b7a696',psBlack='231f23',psKeys='292728',
    psRoyal='26314c',psVelvet='343e63',psPiping='596682',psSatin='3a3743',
    psLeather='211d20',psSeal='18171b',psRubber='201d20',psFelt='251625',
    psInterior='190f0f',psSlot='100d0e',psWine='84263a',psLeaf='36524d',
    psRosin='ae5c26',psWax='cd8f46',psPad='976446',psGranadilla='201815')

NAMES=('Pit • Violin','Pit • Cello','Pit • Horn','Pit • Reeds')
X=(1.,0.,0.);Y=(0.,1.,0.);Z=(0.,0.,1.);ZERO=(0.,0.,0.)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    n=hypot(*a)
    if n<1e-8:raise ValueError(('No tangent',a))
    return mul(a,1/n)
def align(t,n):
    r=sub(n,mul(t,dot(n,t)))
    if dot(r,r)<1.e-7:
        a=min([X,Y,Z],key=lambda p:abs(dot(t,p)))
        r=sub(a,mul(t,dot(t,a)))
    return unit(r)

def path(a,*controls):
    """Piecewise cubic curve. A segment is (handle, handle, end, samples)."""
    points=[a]
    for b,c,d,n in controls:
        for i in range(1,n+1):
            t=i/n;u=1.-t
            points.append(tuple(float(x*u**3+3*y*u*u*t+3*z*u*t*t+w*t**3)
                            for x,y,z,w in zip(a,b,c,d)))
        a=d
    return points

def shape_2d(poly,rev=False):
    # Explicit triangulation preserves the narrow wings and all holes when
    # these nearly planar surfaces are later deformed into a curved belly.
    import shapely as sh
    v=[];faces=[];seen={}
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
        line=list(tri.exterior.coords)[:-1]
        if len(line)!=3 or tri.area<.00001:continue
        ids=[]
        for c in line:
            if c not in seen:seen[c]=len(v);v.append(c)
            ids.append(seen[c])
        if bool(tri.exterior.is_ccw)==rev:ids.reverse()
        faces.append(tuple(ids))
    return v,faces

class Local:
    """Right-handed, orthogonal, millimetres. Map the same scroll onto
    both instruments without a negative scale or a linked hierarchy."""
    def __init__(self,o=ZERO,x=X,y=Y,z=Z):
        self.o=o;self.x=x;self.y=y;self.z=z
    def vec(self,p):
        a,b,c=p;u=self.x;v=self.y;w=self.z
        return (a*u[0]+b*v[0]+c*w[0],a*u[1]+b*v[1]+c*w[1],a*u[2]+b*v[2]+c*w[2])
    def mm(self,p):return add(self.o,self.vec(p))
    def p(self,p):return mul(self.mm(p),.001)
    def at(self,o,x=X,y=Y,z=Z):return Local(self.mm(o),self.vec(x),self.vec(y),self.vec(z))
    def along(self,o,d,guide=X):
        z=unit(d);x=align(z,guide)
        return self.at(o,x,cross(z,x),z)
    def mesh(self,name,v,faces,mat,smooth=False):
        g.mesh(name,[self.p(p)for p in v],faces,mat,smooth)
    def ruled(self,name,rows,mat,loop=True,flip=False,smooth=True,caps=False,cyclic=False):
        n=len(rows[0]);f=[]
        assert n>1 and len(rows)>1 and all(len(row)==n for row in rows)
        assert not (caps and cyclic)
        for j in range(len(rows)if cyclic else len(rows)-1):
            a=j*n;b=(j+1)%len(rows)*n
            for k in range(n if loop else n-1):
                u=(k+1)%n
                f.append((a+k,a+u,b+u,b+k))
        v=[p for row in rows for p in row]
        if caps:
            # Split normals around end grain, the flat lining of the case,
            # and the ends of turned fittings. Do not round a planar cap.
            i=len(v);v.extend(rows[0]);v.extend(rows[-1])
            f.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])
        if flip:f=[tuple(reversed(face))for face in f]
        self.mesh(name,v,f,mat,smooth)
    def box(self,name,p,size,m,bevel=0):
        a,b,c=mul(size,.5)
        v=[add(p,q)for q in ((-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),
                              (-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c))]
        g.mesh(name,[self.p(q)for q in v],g.CUBE,m,False,.001*bevel*hypot(*self.x))
    def rod(self,name,a,b,r,m,n=8,R=None):
        s=.001*hypot(*self.x)
        g.beam(name,self.p(a),self.p(b),r*s,m,n,None if R is None else R*s)
    def col(self,name,p,r,h,m,n=12,R=None):
        self.rod(name,add(p,(0,0,-h/2)),add(p,(0,0,h/2)),r,m,n,R)
    def ball(self,name,p,r,m,n=10,k=6):
        if isinstance(r,(int,float)):r=(r,r,r)
        x,y,z=r
        pts=[];faces=[]
        for j in range(1,k):
            a=j*pi/k
            pts.extend(add(p,(x*cos(i*tau/n)*sin(a),y*sin(i*tau/n)*sin(a),
                              -z*cos(a)))for i in range(n))
        t=len(pts);pts.extend((add(p,(0.,0.,-z)),add(p,(0.,0.,z))))
        for i in range(n):
            b=(i+1)%n
            faces.extend(((t,b,i),(t+1,t-n+i,t-n+b)))
            for j in range(k-2):
                a=j*n
                faces.append((a+i,a+b,a+b+n,a+i+n))
        self.mesh(name,pts,faces,m,True)
    def ring(self,name,p,r,d,m,n=16,k=5):
        rows=[]
        for i in range(n):
            a=i*tau/n;rr=[]
            for j in range(k):
                b=tau*j/k
                u=r+d*cos(b)
                rr.append(add(p,(u*cos(a),u*sin(a),d*sin(b))))
            rows.append(rr)
        self.ruled(name,rows,m,flip=True,cyclic=True)
    def turned(self,name,p,section,m,k=14,cap=False,flip=False):
        # Axial station and radius. The profile can continue down the inside
        # of a mouthpiece or ornament without closing its bore.
        rows=[[add(p,(r*cos(i*tau/k),r*sin(i*tau/k),z))for i in range(k)]
                for z,r in section]
        self.ruled(name,rows,m,flip=flip,caps=cap)
    def spoon(self,name,p,rx,ry,h,m,k=14):
        # A flat spoon key with a rolled edge and shallow thumb hollow.
        # A little more width at one end keeps a bank of keys directional.
        rows=[]
        for t,z in ((.413,-1.),(.841,-.774),(.969,-.37),(1.,.19),
                    (.968,.681),(.871,.763),(.532,.436),(.236,.397)):
            rows.append([add(p,(rx*t*cos(i*tau/k)*(1.+.173*t*sin(i*tau/k)),
                              ry*t*sin(i*tau/k),h*z))for i in range(k)])
        self.ruled(name,rows,m,caps=True)
    def tube(self,name,pts,r,m,n=8,guide=Y,caps=False):
        # Parallel transport the radial frame. The same vertices are shared
        # through every bend, also along the horn's tapering bell.
        rows=[];last=guide
        rad=[r]*len(pts)if isinstance(r,(int,float))else r
        assert len(rad)==len(pts)
        # Finish closed piping at its starting section, using a centred
        # tangent on both sides of the seam. Keep the specular line intact.
        cyclic=len(pts)>3 and pts[-1]==pts[0]
        if cyclic:pts=pts[:-1]
        for j,p in enumerate(pts):
            if cyclic:t=unit(sub(pts[(j+1)%len(pts)],pts[j-1]))
            else:t=unit(sub(pts[min(j+1,len(pts)-1)],pts[max(0,j-1)]))
            a=align(t,last);b=cross(t,a)
            last=a
            rows.append([add(p,add(mul(a,rad[j]*cos(k*tau/n)),
                        mul(b,rad[j]*sin(k*tau/n)))) for k in range(n)])
        self.ruled(name,rows,m,caps=caps,cyclic=cyclic)
        return rows
    def extrude(self,name,poly,lo,hi,mat,taper=None):
        import shapely as sh
        if not hasattr(poly,'exterior'):poly=sh.Polygon(poly)
        if poly.is_empty:return
        if poly.geom_type!='Polygon':
            for p in sh.get_parts(poly):self.extrude(name,p,lo,hi,mat,taper)
            return
        if not poly.is_valid:raise ValueError((name,sh.is_valid_reason(poly)))
        poly=sh.orient_polygons(poly)
        V,F=shape_2d(poly)
        def point(x,y,z):return x,y,z if taper is None else z*taper(y)
        vs=[point(x,y,z)for z in (lo,hi)for x,y in V];n=len(V)
        faces=[q[::-1]for q in F]+[tuple(i+n for i in q)for q in F]
        self.mesh(name,vs,faces,mat)
        for curve in [poly.exterior,*poly.interiors]:
            pts=list(curve.coords)[:-1]
            self.ruled(name,[[point(x,y,z)for x,y in pts]for z in (lo,hi)],mat,smooth=False)
ROOT=Local()
def contour():
    # Lower block upwards. Plateau corners and concave C bouts need their
    # own curves; a single spline on each side makes a guitar waist instead.
    left=path((0,0), ((57,0),(102,21),(103.2,79),10),
        ((103.9,103),(88,118),(87.7,131),5),
        ((87.3,137),(90,141),(93.1,145.72),4),
        ((83,146.17),(76.2,147.3),(68.1,156.2),5),
        ((57,168),(54.3,186.6),(55.2,201),6),
        ((55.7,216.6),(64,225.5),(76.8,228.7),5),
        ((71.1,232.1),(69.8,238.9),(73.7,245.4),4),
        ((79.1,256),(84.9,265),(83.4,280),5),
        ((80,331.8),(43.5,356),(0,356),10))
    return left+[(-x,y)for x,y in left[-2:0:-1]]

def f_slot(sign):
    """Two scroll eyes, bevelled wings and opposed nicks at the bridge line."""
    pts=path((27,198),
        ((20,199),(17,191),(21,187),5),
        ((25,183),(32,188),(27.2,193.3),5),
        ((34.3,193.7),(36.2,180.8),(36.5,165.2),6))
    pts.extend([(32.5,163.5),(36.7,162.8)])
    pts+=path(pts[-1],((37.2,144),(42.8,130.1),(54.5,127.2),6),
        ((66,124.2),(68.7,137),(60.3,140.6),7),
        ((53,143.4),(48.9,135),(55,132),5),
        ((47.7,134),(43.7,144.6),(42.8,159.2),5))[1:]
    pts.extend([(47,161.3),(42.6,161.7)])
    pts+=path(pts[-1],((42,182.2),(36.4,197.1),(27,198),8))[1:-1]
    return [(sign*x,y)for x,y in pts]

class Instrument:
    """The face, bridge and board share one set of local shape functions."""
    def __init__(self,q,cello=False):
        import shapely as sh
        self.cello=cello
        self.s=2.126 if cello else 1.
        self.half=26.82 if cello else 15.28
        self.frame=q
        self.f=q.at((0,0,self.half*self.s),mul(X,self.s),mul(Y,self.s),mul(Z,self.s))
        self.face='psCello'if cello else 'psFiddle'
        self.rib='psCelloRib'if cello else 'psFiddleRib'
        self.back='psCelloBack'if cello else 'psFiddleBack'
        self.edge=contour()
        self.outline=sh.Polygon(self.edge)
        # A radial contraction about the bridge would put the inner ribs
        # *outside* at both of the sharp projecting corners. Use parallel
        # offsets along the true outline, including the mitred points.
        self.mitres=[]
        for i,b in enumerate(self.edge):
            u=unit(sub(b,self.edge[i-1]));v=unit(sub(self.edge[(i+1)%len(self.edge)],b))
            a=mul(add(u,v),1./(1.+u[0]*v[0]+u[1]*v[1]))
            self.mitres.append((-a[1],a[0]))
        # The arch runs out a little before the rim. Ignore the sharp
        # projecting corners when interpolating the transverse section.
        self.right=path((0.,0.),((51.,0.),(100.,24.),(100.46,79.),14),
            ((100.93,115.),(72.34,134.61),(60.71,158.81),10),
            ((48.31,184.61),(52.17,208.12),(62.33,229.321),11),
            ((69.21,243.67),(82.73,262.),(80.94,280.),8),
            ((75.21,337.62),(35.47,356.),(0.,356.),14))
        self.stations=[v for x,v in self.right]
        self.holes=[f_slot(i)for i in(-1,1)]
    def arch(self,x,y):
        # Smooth violin section. The plate edges are level, even through
        # the projecting corners. The two covers do not share their apex.
        j=min(len(self.right)-1,max(1,bisect_right(self.stations,y)))
        a,u=self.right[j-1];b,v=self.right[j]
        w=a+(b-a)*(y-u)/(v-u)
        t=max(0.,1-(x/max(.001,w))**2)
        return 3.6+(12.35 if self.cello else 13.86)*t**1.26*max(0.,sin(pi*y/356))**.756
    def plate(self,top):
        import shapely as sh
        f=self.f
        h=self.half
        edge=self.edge
        holes=self.holes if top else []
        # Inlay replaces the outer band of the actual table. A decorative
        # strip laid over an independently tessellated arch would dip below
        # the coarse spruce faces at the waist and appear to break.
        inlays=[self.outline.buffer(-v,join_style='mitre')
                for v in (2.885,3.593,4.423,5.054)]
        skin=sh.Polygon(inlays[-1].exterior,holes)
        assert skin.is_valid
        def p(x,y):
            z=self.arch(x,y)
            return x,y,z if top else -2*h-z*.918
        # Join consecutive grid patches to obtain a single smooth shell,
        # with the actual sound holes subtracted from the triangulation.
        vs=[];faces=[];seen={}
        rows,cols=(37,20) if top else(27,14)
        for j in range(rows):
            y=356*j/rows;ymax=356*(j+1)/rows
            for k in range(cols):
                x=-108+216*k/cols;xmax=-108+216*(k+1)/cols
                q=skin.intersection(sh.box(x,y,xmax,ymax))
                if q.area<.0001:continue
                pts,tris=shape_2d(q,not top)
                refs=[]
                for a,b in pts:
                    key=(round(a,5),round(b,5))
                    if key not in seen:
                        seen[key]=len(vs);vs.append(p(a,b))
                    refs.append(seen[key])
                for t in tris:
                    face=tuple(refs[i]for i in t)
                    if len(set(face))==3:faces.append(face)
        f.mesh('Carved spruce table'if top else'Figured maple back',
               vs,faces,self.face if top else self.back,True)
        # A real shaded cavity seen through either f-hole from above and
        # from low grazing angles. The back and ribs also face into it.
        f.mesh('Unvarnished lining',[(x,y,z+(-3.4 if top else 3.48))for x,y,z in vs],
               [t[::-1]for t in faces],'psInterior',True)
        # Retain the cuts that the grid made in the very innermost line
        # of purfling, so both pieces meet exactly in three dimensions.
        centres=sh.points([(x,y)for x,y,z in vs])
        def seam(boundary):
            ids=sh.dwithin(boundary,centres,1.e-5).nonzero()[0]
            seq=ids[sh.line_locate_point(boundary,centres[ids]).argsort()]
            return [vs[j][:2]for j in seq]
        inlays[-1]=sh.Polygon(seam(inlays[-1].exterior))
        assert inlays[-1].is_valid
        points,faces=shape_2d(self.outline.difference(inlays[-1]),top)
        f.mesh('Underside of edge',[(x,y,p(x,y)[2]+(-3.4 if top else 3.48))
                 for x,y in points],faces,'psInterior',True)
        # Edge roll, overhang, and purfling with two narrow black fillets.
        z0=0 if top else -2*h
        s=1 if top else -1
        def line(a,d):
            return [(*add(v,mul(n,a)),z0+s*d)for v,n in zip(edge,self.mitres)]
        f.ruled('Thumb edge',[line(2.94,.0),line(.0,.178),line(-.65,.903),
                 line(-.53,2.596),line(.0,3.6 if top else 3.3048)],self.face,flip=not top)
        p0=self.outline
        for inset,m in zip(inlays,(self.face if top else self.back,'psRose','psAmber','psRose')):
            points,faces=shape_2d(p0.difference(inset),not top)
            f.mesh('Purfling',[p(x,y)for x,y in points],faces,m,True)
            p0=inset
        if not top:
            join=[]
            for j in range(36):
                v=5.791+j*9.472
                join.append((0.,v,p(0.,v)[2]-.037))
            f.tube('Maple joint',join,.182,'psRose',5,X)
            return
        for hole in self.holes:
            # Edge of a real aperture, down to the inner lining. Place the
            # dark interior below the slit, away from the polished top.
            pts=seam(sh.LinearRing(hole))
            f.ruled('Cut sound aperture',[[(x,y,self.arch(x,y)+d)for x,y in pts]
                    for d in(-3.4,-.25,.0)],'psRose',flip=sh.Polygon(hole).exterior.is_ccw)
    def corpus(self):
        import shapely as sh
        q=self.f;h=self.half
        self.plate(True);self.plate(False)
        def bent(d,heights):
            inner=sh.orient_polygons(self.outline.buffer(-d,join_style='mitre'))
            return [[(x,y,z)for x,y in list(inner.exterior.coords)[:-1]]for z in heights]
        q.ruled('Bent ribs',bent(2.714,(-2*h-.24,-2*h+1.3,-1.3,.24)),self.rib)
        q.ruled('Inside face of ribs',bent(4.19,(-2*h-2.3,2.3)),'psInterior',flip=True)
        for z in(-2*h+1.,-.86):
            q.ruled('Lining',bent(2.527,(z-.677,z+.677)),'psAmber')
        q.box('Bass bar',(-12,172,-1.),(5.,218.,9.),'psMaple')
        q.rod('Sound post',(17,155,-2*h-5),(17,155,14.),2.9,'psBridge',10)
    def board_height(self,x,y):
        return 5.89+.121*(486-y)-x*x/84.
    def neck(self):
        f=self.f
        abacus=[(344,21.8,-self.half*1.988,13.2),(354,18.2,-self.half*1.866,13.51),
                (361,16.6,-self.half*1.371,13.31),(369,15.9,-10.93,12.19),
                (383,15.2,-5.33,11.09),(465,11.98,-11.39,.969),
                (484,11.64,-13.6,-1.14),(493,11.26,-14.75,-1.87)]
        rows=[]
        for v,w,d,z in abacus:
            rows.append([(w*cos(i*tau/18),v,(d+z)*.5+(z-d)*.5*sin(i*tau/18))
                         for i in range(18)])
        f.ruled('Dressed neck',rows,'psMaple',flip=True,caps=True)
        # Fingerboard has a convex radius across the strings and widens at
        # the bridge. The two ends are closed independently of the playing face.
        rows=[]
        for v,w in ((206,21.89),(241,20.596),(332,17.222),(419,14.027),(486,11.76)):
            top=[(x,v,self.board_height(x,v))for x in (w*(j/6-1)for j in range(13))]
            rows.append(top+[(w,v,top[-1][2]-5.61),(-w,v,top[0][2]-5.61)])
        f.ruled('Cambered fingerboard',rows,'psEbony',caps=True)
        for s in(-1,1):
            a=[(s*21.89,206,self.board_height(21.89,206)-.477),
               (s*11.76,486,self.board_height(11.76,486)-.477)]
            f.rod('Polished arris',*a,.427,'psKeys',5)
        f.box('Nut',(0,487.26,3.146),(23.77,4.1,6.36),'psEbony',.612)
        # Open channel with dark floor, two tapering cheeks and four pegs.
        profile=[(486,11.7,-14.,4.91),(499.,12.05,-18.67,-.467),
                 (518.,11.41,-22.93,-5.89),(542.,9.631,-23.88,-6.114),
                 (555.,9.17,-21.14,-.674),(562.,11.6,-18.37,3.117)]
        for s in(-1,1):
            rows=[]
            for v,w,b,z in profile:
                rows.append([(s*u,v,d)for u,d in ((w,b),(w,z),(w-3.121,z-.17),(w-3.121,b))])
            f.ruled('Pegbox cheek',rows,'psScroll',flip=s>0,caps=True)
            f.tube('Cheek edge',[(s*(w-.117),v,z-.12)for v,w,b,z in profile],
                   .731,'psMaple',6,Z,True)
        f.ruled('Channel',[ [(-w,v,b),(w,v,b),(w,v,b+3.26),(-w,v,b+3.26)]for v,w,b,z in profile],
                'psRose',flip=True,caps=True)
        for k,(s,v,d) in enumerate(((-1,500,-8.),(1,514,-12.44),(-1,529,-15.29),(1,543,-14.46))):
            p=f.along((0,v,d),(s,0,0),Y)
            p.turned('Friction peg',ZERO,[(-13.73,2.22),(-12.094,2.83),(13.42,3.429),
                      (14.7,4.92),(16.28,4.93),(17.26,3.71),(21.84,3.977),
                      (24.34,5.84)],'psEbony',12,True)
            p.ring('Gold collar',(0,0,15.71),4.6,.558,'psGold',12,5)
            p.ball('Thumbpiece',(0,0,29.52),(8.413,3.894,8.69),'psEbony',12,7)
            p.col('Pip',(0,0,37.68),1.872,1.116,'psPearl',10)
            for a in range(3):
                p.ring('Winding',(0,0,-.46+.86*a),3.218,.483,
                       ('psWine','psRoyal','psLeaf','psAmber')[k],10,4)
        # Tangent scroll profile, eyes on both cheeks and a scooped spiral.
        axis=f.along((0.,569.,-10.19),X,Y)
        flute=[(.54,18.172),(1.196,17.811),(2.716,17.349),(4.755,17.031),
               (6.391,17.217),(8.224,17.771),(9.149,18.391),(10.418,18.132),
               (11.01,17.634)]
        axis.turned('Twin grooves of the scroll',ZERO,
                    [(-x,r)for x,r in reversed(flute)]+flute,'psScroll',28,True)
        axis.ring('Ridge',ZERO,18.111,.424,'psAmber',26,5)
        for s in(-1,1):
            axis.ring('Scroll edge',(0.,0.,s*9.412),18.146,.311,'psAmber',26,5)
            h=f.along((s*10.617,569,-10.19),(s,0,0),Y)
            h.turned('Scroll eye',ZERO,[(0,17.721),(1.423,17.45),(2.11,15.83),
                (3.268,14.69),(3.478,9.426),(4.437,6.73),(5.23,5.037)],self.face,22,True)
            pts=[]
            for j in range(48):
                t=j/47
                a=-.511+tau*1.753*t
                r=16.663*(1-.934*t)
                pts.append((r*cos(a),s*r*sin(a),2.162+t*3.57))
            h.tube('Fluted volute',pts,[2.41-.979*j/47 for j in range(48)],
                   'psAmber',7,Z,True)
            h.col('Turned eye',(0,0,5.851),3.38,2.521,'psRose',12,2.27)
    def crown(self,x):return (49.22 if self.cello else 51.624)-x*x/86.43
    def bridge(self):
        import shapely as sh
        f=self.f
        # Saw-cut maple bridge with shaped feet and pierced heart and kidneys.
        q=f.at((0,161.,0),X,Z,(0,-1,0))
        foot=self.arch(17.,161)-.626
        half=[(0,26.366),(8.,25.88),(13.831,22.336),(14.243,foot+.687),
            (11.31,foot+.711),(11.9,foot),(21.56,foot-.418),(21.74,foot+1.394),
            (18.57,foot+2.421),(18.45,22.376),(16.02,26.447),(10.19,30.943),
            (8.793,32.67),(15.502,31.171),(21.41,28.871),(21.67,32.189),
            (19.95,38.41),(21.467,self.crown(21.467))]
        poly=half+[(x,self.crown(x))for x in range(20,-21,-2)]+[(-x,y)for x,y in half[:0:-1]]
        heart=sh.Polygon(path((0.,35.118),((-4.767,36.71),(-7.23,44.361),(0,41.467),7),
                                  ((7.23,44.361),(4.767,36.71),(0,35.118),7)))
        hole=[(10.7,34.61),(10.28,38.78),(13.465,41.44),(16.364,39.738),
              (16.81,37.52),(14.318,35.064)]
        body=sh.Polygon(poly).difference(heart)
        for s in (-1,1):
            body=body.difference(sh.Polygon([(s*x,y)for x,y in hole]))
        q.extrude('Bridge',body,-2.241,2.241,'psBridge',
                  lambda y:1.-.017741*(y-foot))
        for s in (-1,1):
            q.box('Foot',(s*16.3,foot+.71,0.),(9.42,1.45,5.24),'psBridge',.161)
    def strings(self):
        f=self.f
        anchors=[(4,6.2,6.017),(11,8.114,13.77),(17,8.613,21.477),
                 (43,6.383,25.425),(62,7.557,28.946),(78,11.225,32.074),
                 (97,17.59,34.286),(105,18.271,35.939),(110,18.471,36.881)]
        rows=[]
        for v,w,d in anchors:
            row=[(w*(i/5-1),v,d-3.21*(i/5-1)**2)for i in range(11)]
            row.extend(((w,v,d-6.67),(-w,v,d-6.67)))
            rows.append(row)
        f.ruled('Tailpiece',rows,'psEbony',caps=True)
        fret=[(x,106.,36.281-3.21*(x/18.371)**2)for x in
              (18.416*(i/6.-1.)for i in range(13))]
        f.tube('Fret',fret,.671,'psPearl',7,Z,True)
        for i in range(4):
            s=i-1.5
            x=8.06*s
            p=f.along((x,94.72,33.829-1.127*s*s),(0,-.225,1))
            p.turned('Adjuster',ZERO,[(-4.124,1.28),(.911,1.323),(1.623,2.427),
                 (2.211,2.481),(2.83,1.61),(4.613,1.47),(5.167,2.78),
                 (6.918,2.88),(7.38,2.173)],'psGold',10,True)
            p.ring('Wheel',(0,0,6.26),2.733,.294,'psSteel',10,4)
            for j in range(10):
                a=j*tau/10;u=2.82*cos(a);v=2.82*sin(a)
                p.rod('Knurl',(u,v,5.409),(u,v,6.878),.184,'psGold',4)
            d0=37.071-3.21*(x/18.417)**2
            f.rod('Fine tuner arm',(x,96.391,32.293),(x,111.266,d0-.219),1.083,'psSteel',7)
            d=11.314*s
            nut=(5.728*s,486.166,6.512-(5.728*s)**2/84)
            bridge=(d,161,self.crown(d)+.326)
            a=(x,108.639,d0)
            b=(0.,(500.,529.,543.,514.)[i],(-8.,-15.29,-14.46,-12.44)[i]+2.7)
            gauge=(.529,.449,.369,.299)[i]
            f.tube('Four strings',[a,bridge,nut,b],gauge,'psSilver' if i else'psWire',6,Y,True)
            f.rod('Silk binding',a,mix(a,bridge,.133),gauge*1.58,('psWine','psRoyal','psAmber','psLeaf')[i],7)
        h=self.half
        f.rod('End button',(0,3.8,-h),(0,-6.64,-h),4.427,'psEbony',12,5.441)
        for s in (-1,1):
            f.tube('Tailgut',[(s*5.2,16,18),(s*5.12,1.1,6.),(s*4.412,-4.,3.),
                              (s*4.167,-3.6,-h)],.94,'psCord',7)
        if self.cello:return
        # Hollow concave chinrest offset toward the bass shoulder.
        pts=path((18.,5.),((17,34),(4,48),(-22,55),8),((-46,63),(-80,68),(-86,53),7),
                 ((-96,29),(-58,-9),(-17,-6),12),((7,-6),(17,-7),(18,5),5))[:-1]
        rows=[]
        for k,z in ((.2,23.441),(.73,23.728),(.95,25.783),(1.,28.827),
                    (.961,30.798),(.794,30.16),(.511,28.216),(.216,27.361)):
            rows.append([(-32+(x+32)*k,26+(y-26)*k,z-.0238*x+.0413*y)for x,y in pts])
        f.ruled('Chinrest',rows,'psEbony',caps=True)
        for x in (-16.,12.):
            f.box('Chin pad',(x,7,14.056),(9.17,13.613,22.64),'psRose',.773)
            f.rod('Chinrest clamp',(x,-4.47,-34.),(x,-4.47,27.1),1.41,'psNickel',7)
            f.rod('Sleeve',(x,-4.47,-30.),(x,-4.47,-6.),2.381,'psSteel',8)
            f.rod('Saddle',(x,-4.47,-34.),(x,8.47,-34.),1.8,'psNickel',7)
    def build(self):
        self.corpus();self.neck();self.bridge();self.strings()

def bow(f,heavy=False):
    """Pernambuco bow with a sprung camber, frog, ferrule and flat hair."""
    thick=1.18 if heavy else 1.
    def camber(x):
        t=max(0,min(1,(x-78.)/644.))
        return 21.197-12.784*sin(t*pi)**1.107
    stick=[(x,camber(x),0)for x in range(18,730,14)]
    f.tube('Bowed stick',stick,[thick*(4.032-x*.00174)for x,y,z in stick],
           'psBow',10,Z,True)
    # Flat, subtly ribbed ribbon of hair. Individual light-catching edge
    # fibres leave the whole tape readable without thousands of cylinders.
    f.box('Ribbon',(399.,.0,.0),(658.,1.04,8.67*thick),'psHair',.17)
    for j in(-4,-2,1,3,4):
        f.rod('Hair',(71.,.349,j*thick),(724.5,.349,j*thick),.291,'psEcru',5)
    f.extrude('Frog',[(24.,.082),(76.,.082),(76.,6.18),(70.,6.47),(64.,7.91),
        (60.48,11.24),(61.47,14.17),(69.46,17.913),(79.38,19.),
        (79.1,22.379),(23.39,22.379)],-5.471*thick,5.471*thick,'psEbony')
    f.box('Slide',(45.91,-.044,0.),(39.13,.971,8.66*thick),'psPearl')
    f.box('Ferrule',(73.66,2.89,.0),(7.881,7.911,11.861*thick),'psSilver',.517)
    for s in(-1,1):
        f.col('Eye',(43,10.641,s*5.663*thick),4.556,.714,'psNickel',12)
        f.col('Inset',(43,10.641,s*6.078*thick),3.631,.567,'psEbony',12)
        f.col('Shell',(43,10.641,s*6.364*thick),2.626,.433,'psPearl',12)
    p=f.along((.0,21.197,0),X,Z)
    p.turned('Button',ZERO,[(0,4.12),(.53,4.84),(14.46,4.84),(16.,4.37),(23.39,3.912)],
             'psEbony',10,True)
    for a,b in ((.436,4.143),(9.818,13.991),(17.01,21.63)):
        p.col('Plate',(0,0,(a+b)*.5),5.156,b-a,'psSilver',10)
    p.col('Pearl button',(0,0,.037),3.246,.12,'psPearl',10)
    f.tube('Leather grip',[(x,camber(x),0.)for x in(81.,86.,113.,123.)],
           [4.36,5.32,5.147,4.192],'psLeather',10)
    f.tube('Wire winding',[(x,camber(x),0.)for x in(123.,152.,174.,186.)],
           4.156*thick,'psSilver',9)
    for j in range(15):
        x=126+3.927*j
        p=f.along((x,camber(x),0),(1,-.036,0))
        p.ring('Wrapping',ZERO,4.17*thick,.211,'psSteel',8,4)
    head=[(712.28,21.09),(726.448,23.448),(733.28,20.32),(739.87,3.45),
          (734.,4.16),(728.,.46),(718.26,.02),(718.313,7.91),
          (716.77,12.621),(711.72,16.57),(706.211,17.217)]
    f.extrude('Bow head',head,-4.77*thick,4.77*thick,'psBow')
    f.extrude('Face plate',[(717.635,-1.11),(728.407,-.845),(736.28,3.91),
              (728.,1.4),(717.635,1.4)],-4.916*thick,4.916*thick,'psEcru')

def round_box(w,d,r,k=6):
    pts=[]
    for j,(x,y)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(k+1):
            a=(j+i/k)*pi/2
            pts.append((x*(w/2-r)+r*cos(a),y*(d/2-r)+r*sin(a)))
    return pts

def welt(f,x,y,z,w,d,r,a,mat):
    pts=[(x+u,y+v,z)for u,v in round_box(w,d,r)]
    f.tube('Waxed piping',pts+[pts[0]],a,mat,6,Z)

def shell(f,sections,m):
    rows=[[(x,y,z)for x,y in round_box(w,d,r)]for z,w,d,r in sections]
    f.ruled('Pressed leather shell',rows,m,caps=True)

def latch(q):
    for w,h,Y,Z,m in ((32.4,20.9,0.,0.,'psGun'),(29.,18.,-1.98,1.,'psGold'),
                       (21.8,26.2,-3.48,4.29,'psNickel'),(14.16,12.26,-4.51,6.,'psGun')):
        q.box('Catch',(0,Y,Z),(w,3.681,h),m,1.032)
    q.box('Snap',(0,-7.754,7.16),(11.72,3.926,7.194),'psGold',.842)
    q.rod('Pin',(-14.06,-3.,-5.86),(14.06,-3.,-5.86),2.12,'psGold',7)
    for s in(-1,1):
        q.rod('Rivet',(s*12.56,0.,-6.69),(s*12.56,-3.639,-6.69),1.45,'psSilver',8)

def stitch(f,width,material='psPiping'):
    """Tiny raised running stitches on straight lengths of piping."""
    for j in range(int(width/5.612)):
        x=width*-.5+j*5.612
        rows=[]
        for at,wide,h in ((.16,.166,-.107),(.83,.447,.321),(3.711,.447,.321),(4.37,.166,-.107)):
            rows.append([(x+at,y,h)for y in (wide,-wide)])
        f.ruled('Saddle stitch',rows,material,False)

def meter(f):
    # A little ivory-faced hygrometer. The divisions are individual inlays,
    # not a painted-on instrument dial or a logo.
    f.turned('Gauge',ZERO,[(-.713,23.821),(.741,24.719),(1.717,25.142),
             (3.718,24.911),(4.437,23.619)],'psRoyal',32,True)
    f.turned('Bezel',ZERO,[(3.972,22.791),(4.371,23.642),(6.984,23.361),
             (7.51,22.731),(7.751,20.267),(7.11,19.813),(5.912,19.631)],
             'psGold',36)
    f.ring('Outer step',(0.,0.,5.67),23.492,.397,'psCopper',32,5)
    f.ring('Inner step',(0.,0.,7.381),21.842,.41,'psSilver',32,5)
    f.col('Dial',(0.,0.,5.479),20.641,1.422,'psEcru',36)
    f.ring('Scale',(0.,0.,6.233),12.589,.128,'psGun',32,4)
    for j in range(41):
        a=pi*(1.19-1.38*j/40.)
        v=(cos(a),sin(a),0.)
        p=f.at((0.,0.,6.231),v,(-v[1],v[0],0.),Z)
        large=(j%5==0)
        m='psWine'if j<6 or j>35 else'psLeaf'if 15<j<25 else'psGun'
        p.box('Scale division',(16.03 if large else 16.816,0,0),
                (4.614 if large else 2.738,.784 if large else .411,.174),m)
        if large:p.col('Pip',(10.72,0.,0.),.621,.221,m,8)
    f.extrude('Needle',[(-1.361,-4.571),(.224,-4.98),(4.17,16.771)],6.397,6.718,'psWine')
    f.col('Boss',(0.,0.,6.828),1.88,1.361,'psNickel',12)
    f.col('Pivot',(0.,0.,7.491),.795,.37,'psGun',10)

def silk(f):
    # The folded wiping cloth is tucked on the small compartment cover.
    # Its edge turns down and back over two loose folds.
    f.extrude('Fold',round_box(56.,111.92,3.74,3),-.681,2.191,'psWine')
    def weave(x,y):
        v=x+.082*y+1.71*sin(.034*y+.671)+.73*sin(.093*y)
        u=y+.067*x+.93*sin(x*.123)
        h=4.629+1.287*sin(.317*x+.037*y)+.484*cos(.159*y-.147*x)
        h+=.728*cos(.044*y+1.041)
        return v,u,h
    rows=[[weave(-27.+54.*k/21,-55.+5.5*j)for k in range(22)]for j in range(21)]
    f.ruled('Shifting silk',rows,'psWine',False)
    rim=rows[0]+[a[-1]for a in rows[1:-1]]+rows[-1][::-1]+[a[0]for a in rows[-2:0:-1]]
    f.ruled('Folded hem',[[(x*.979,y*.978,1.482)for x,y,z in rim],
            [(x*1.012,y*1.007,z-.88)for x,y,z in rim],rim],'psWine')
    for j in (1.,1.927):
        f.tube('Woven selvage',[weave(-27.+54*k/21.,-52.221+2.41*j)for k in range(22)],
                    .353,'psAmber',5,Z)

def lid_details(p):
    for s in (-1,1):
        stitch(p.at((0.,s*99.516,8.642)),718.291)
        x=s*313.
        # Vacant second bow keeper and a strap secured on a square boss.
        p.box('Vacant bow pad',(x,-26.,13.492),(26.,37.644,10.41),'psRoyal',2.29)
        turn=.412 if s<0 else -.266
        v=(cos(turn),sin(turn),0.)
        k=p.at((x,-26.,18.783),v,(-v[1],v[0],0.),Z)
        k.extrude('Second keeper',round_box(11.421,35.611,4.57,3),
               -.419,3.761,'psLeather')
        k.col('Stud',(0.,0.,4.094),3.789,1.34,'psGold',10)
        k.box('Stud slot',(0.,0.,4.863),(4.493,.819,.286),'psBellShade')
    # The stored bow alone carries hair. The thin cylindrical tube by the
    # upper edge of the lid is a storage sleeve for straight spare strings.
    p.rod('String tube',(-343.,71.914,15.76),(343.,71.914,15.76),6.234,'psSatin',12)
    p.rod('Glint',(-342.,70.03,21.583),(342.,70.03,21.583),.489,'psPiping',6)
    for s in(-1,1):
        p.rod('Plug',(s*337.,71.914,15.76),(s*346.,71.914,15.76),7.17,'psEbony',12)
        p.rod('Plug edge',(s*337.,71.914,15.76),(s*339.,71.914,15.76),7.31,'psGold',12)
        rows=[]
        for a in range(13):
            theta=pi*a/12.
            rows.append([(s*256.+w,71.914+8.181*cos(theta),15.76+8.181*sin(theta))
                         for w in (-9.441,9.441)])
        for j in (0,-1):
            base=[(x,y,8.481)for x,y,z in rows[j]]
            if not j:rows.insert(0,base)
            else:rows.append(base)
        p.ruled('Sleeve strap',rows,'psRoyal',False,True)
    meter(p.at((-349.,-63.853,8.593)))
    p.box('Ribbon',(22.,-66.472,9.467),(369.,17.412,2.163),'psRoyal',.981)
    for s in(-1,1):
        p.rod('Ribbon edging',(-162.,-66.472+s*6.473,10.49),
                 (206.,-66.472+s*6.473,10.49),.494,'psPiping',6)
        p.col('Ribbon fastener',(22.+s*180.,-66.472,10.773),2.526,1.257,'psGold',10)

def case(q):
    import shapely as sh
    shell(q,[(4.,817.,267.,26.),(6.6,829.,279.,31.),(11.3,836.,286.,34.),
             (63.8,836.,286.,34.),(71.2,839.,289.,35.),(71.2,821.,271.,32.),
             (13.,821.,271.,32.)],'psLeather')
    # The return goes down to the cushion and caps the tray floor.
    # A leather seam and a blue piping roll meet under the lid.
    for z,w,d,a,m in ((9.,835.,285.,1.93,'psSatin'),(59.,837.,287.,1.31,'psSeal'),
          (66.,839.,289.,1.62,'psPiping'),(69.9,839.,289.,1.34,'psLeather')):
        welt(q,0.,0.,z,w,d,34.,a,m)
    stitch(q.at((0.,-143.076,54.126),X,Z,(0.,-1.,0.)),754.,'psSatin')
    for s in(-1,1):
        for t in(-1,1):
            q.col('Foot',(s*367.,t*99.,2.5),12.,5.,'psRubber',12)
        latch(q.at((s*241.,-144.,49.261)))
        q.box('Handle lug',(s*81.,-144.,34.),(31.,8.,26.),'psLeather',2.)
        for j in(-1,1):
            q.rod('Stud',(s*81.+j*9.,-145.,29.),(s*81.+j*9.,-149.,29.),2.81,'psGold',8)
            q.rod('Hanger',(s*81.+j*8.,-145.,34.),(s*81.+j*8.,-153.,39.),2.918,'psGold',8)
        q.rod('Pivot',(s*81.-10.6,-153.,39.),(s*81.+10.6,-153.,39.),3.4,'psGold',9)
        q.box('Back plate',(s*246.,144.,52.),(48.,5.42,26.),'psGold',1.1)
        q.rod('Hinge pin',(s*246.-27.,145.,72.),(s*246.+27.,145.,72.),3.,'psSteel',10)
        for j in(-2,0,2):
            q.rod('Knuckle',(s*246.+j*9.6-4.8,145.,72.),
                 (s*246.+j*9.6+4.8,145.,72.),4.31,'psGold',10)
    curve=path((-81.,-152.,39.),((-81.,-177.,39.),(-71.,-184.,39.),(-50.,-184.,39.),6),
               ((-24.,-185.,39.),(24.,-185.,39.),(50.,-184.,39.),7),
               ((71.,-184.,39.),(81.,-177.,39.),(81.,-152.,39.),6))
    q.tube('Leather handle',curve,6.65,'psLeather',10,Z)
    q.rod('Padded grip',(-54.,-184.,39.),(54.,-184.,39.),9.441,'psSatin',12)
    for j in(-1,1):
        q.rod('Ferrule',(j*48.,-184.,39.),(j*56.,-184.,39.),9.681,'psGold',10,8.421)
    # Contoured velvet blocks. The pinched waist and corners remain visible
    # all the way round the lower plate, rather than floating on a flat mat.
    lining=sh.Polygon(round_box(817.,267.,26.))
    footprint=sh.Polygon([(v-295.,-u)for u,v in contour()])
    neck=sh.box(24.,-22.,266.,22.)
    head=sh.box(195.,-40.,297.,40.)
    hollow=footprint.union(neck).union(head).buffer(9.3,quad_segs=4)
    q.extrude('Cushion',lining,12.8,20.1,'psRoyal')
    q.extrude('Velvet cradle',lining.difference(hollow),19.6,44.4,'psVelvet')
    profile=[(x,y,44.247)for x,y in hollow.exterior.coords]
    q.tube('Sewn edge',profile,1.263,'psPiping',6,Z)
    q.extrude('Padded rail',sh.Polygon(round_box(831.,281.,30.)).difference(
              sh.Polygon(round_box(803.,253.,23.))),13.9,70.71,'psRoyal')
    welt(q,0.,0.,71.,815.,265.,28.,5.431,'psVelvet')
    welt(q,0.,0.,74.,803.,253.,23.,1.211,'psPiping')
    q.box('Neck pad',(137.,0.,39.142),(43.,61.73,38.271),'psRoyal',6.)
    q.box('Scroll pad',(268.,0.,28.962),(75.823,42.719,18.661),'psRoyal',4.)
    for s in(-1,1):
        q.box('Bolster',(136.,s*29.496,53.29),(47.761,28.473,26.77),'psVelvet',5.)
        q.box('Accessory cover',(177.,s*89.73,47.31),(211.03,62.18,6.53),'psRoyal',1.6)
        welt(q,177.,s*89.73,51.,204.,54.,10.,.981,'psPiping')
        q.box('Pull',(174.3,s*61.66,51.6),(19.571,18.347,3.121),'psSatin',.78)
        q.col('Snap',(174.3,s*68.83,53.58),3.141,1.92,'psGold',10)
    # Small rosin tin and spare strings in the end compartments.
    q.box('Spare compartment',(-348.796,0.,47.483),(77.697,211.8,9.314),'psRoyal',3.)
    welt(q,-348.796,0.,52.3,71.,204.,12.,1.2,'psPiping')
    silk(q.at((-348.182,-24.616,52.28),(.9961,-.0882,0.),(.0882,.9961,0.),Z))
    q.box('Spare pull',(-352.,93.961,53.547),(21.212,19.717,3.742),'psLeather',.741)
    q.col('Spare press stud',(-352.,92.712,56.136),3.397,1.977,'psGold',10)
    # The neck restraint is undone and folded away from the strings.
    tab=[(26.,65.78),(29.,68.244),(38.,68.423),(44.,67.321),(48.,63.422),
         (52.,58.379),(59.,53.12),(68.,51.712),(78.,51.323)]
    q.ruled('Restraint',[[(138.+x,y,z+t)for x,t in
             ((-8.,1.133),(8.,1.133),(8.,-.628),(-8.,-.628))]for y,z in tab],
             'psLeather',caps=True)
    q.col('Restraint stud',(138.,72.421,52.719),3.891,1.73,'psNickel',12)
    q.col('Rosin tin',(350.27,-27.31,48.711),26.193,8.622,'psGold',20)
    q.col('Cork',(350.27,-27.31,53.423),24.186,1.22,'psPad',20)
    q.col('Rosin',(350.27,-27.31,58.654),20.091,10.033,'psRosin',20,19.051)
    q.ring('Buffed edge',(350.27,-27.31,63.336),18.656,.776,'psWax',20,5)
    q.box('Packet',(351.,63.,47.),(68.,68.,5.),'psEcru',1.1)
    for j in range(3):
        q.ring('Spare strings',(351.-j*.619,63.+j*.416,50.14+j*.61),
               24.741+1.111*j,.509,('psCopper','psSilver','psWire')[j],24,4)
    q.box('Binding',(351.,38.933,51.147),(7.234,12.8,3.112),'psWine',.81)
    # Raised lid. Its normal points into the pit and a pair of webbing
    # stays runs from the upper rail down to the sides of the tray.
    theta=1.0512;v=(0.,cos(theta),sin(theta));d=(0.,-sin(theta),cos(theta))
    lid=q.at((0.,144.,72.2),X,v,d)
    p=lid.at((0.,143.,0.))
    shell(p,[(-35.,819.,269.,27.),(-32.,831.,281.,29.),(-24.,836.,286.,34.),
             (-2.81,836.,286.,34.),(0.,839.,289.,35.)],'psLeather')
    p.extrude('Velvet lining',round_box(819.,269.,26.),-.06,3.961,'psRoyal')
    p.extrude('Lid pad',round_box(781.,219.,23.),3.76,8.57,'psVelvet')
    lid_details(p)
    for z,w,h,m,d0 in ((-2.,839.,289.,'psSatin',2.06),(1.38,821.,271.,'psPiping',2.23),
          (5.27,790.,232.,'psRoyal',6.681),(10.12,775.,213.,'psPiping',1.123)):
        welt(p,0.,0.,z,w,h,30.,d0,m)
    for s in(-1,1):
        lid.box('Hinge',(s*246.,16.241,3.),(49.,29.7,3.98),'psGold',1.2)
        lid.box('Hasp',(s*241.,277.,3.471),(31.71,16.741,3.741),'psNickel',.91)
        lid.rod('Catch lip',(s*241.-9.731,281.339,6.721),(s*241.+9.731,281.339,6.721),
                1.717,'psGold',8)
        for j in(-1,1):
            lid.col('Rivet',(s*246.+j*14.812,19.6,5.21),2.753,1.63,'psSteel',8)
        a=lid.mm((s*390.,126.,10.091))
        b=q.mm((s*389.,28.641,55.2))
        t=ROOT.along(b,sub(a,b),X)
        t.box('Stay',(0.,0.,hypot(*sub(a,b))*.5),(13.415,1.612,hypot(*sub(a,b))),'psSatin')
        p.box('Velvet block',(s*313.,24.,11.61),(25.,38.,6.241),'psRoyal',1.7)
        p.box('Keeper',(s*313.,24.,26.),(12.,41.,4.873),'psLeather',1.09)
        for k in(-1,1):
            p.box('Keeper foot',(s*313.,24.+k*18.891,19.4),(12.94,4.171,14.637),
                  'psLeather',.736)
            p.col('Stud',(s*313.,24.+k*16.,28.721),3.017,1.83,'psGold',8)
    bow(p.at((-369.81,12.,19.25)))

def violin():
    q=ROOT.at((0.,-71.,0.))
    case(q)
    Instrument(q.at((-295.,0.,51.431),(0.,-1.,0.),X,Z)).build()

def foot(f,p,r,high=14.781):
    x,y,_=p
    f.turned('Rubber foot',(x,y,.0),[(0.,r*.92),(1.,r),(high*.761,r),
             (high,r*.872)],'psRubber',10,True)
    f.col('Plug',(x,y,high),r*.733,high*.314,'psSteel',10)

def clamp(f,p,r,h):
    f.col('Clamp',p,r,h,'psGun',12)
    for s in (-1,1):
        f.ring('Seam',add(p,(0.,0.,h*.391*s)),r,.586,'psSteel',10,4)
    x,y,z=p
    f.rod('Screw',(x,y,z),(x+r+11.,y,z),2.761,'psNickel',7)
    f.rod('Lock',(x+r+6.094,y,z),(x+r+14.88,y,z),6.11,'psBlack',9,5.527)

def tripod(f,p,tips,r=9.126,hub=86.):
    x,y=p
    f.col('Swivel',(x,y,hub),r*2.86,38.668,'psGun',12)
    for u,v in tips:
        pt=(u,v,13.652);mid=(x,y,hub)
        foot(f,pt,r*1.733)
        f.rod('Leg',mid,pt,r,'psBlack',10,r*.819)
        f.rod('End ferrule',mix(mid,pt,.901),pt,r*.957,'psGun',10)
        t=mix(mid,pt,.211)
        f.rod('Reinforcement',mid,t,r*1.092,'psGun',10,r*1.247)
        f.rod('Fold brace',(x,y,hub+44.67),mix(mid,pt,.436),r*.371,'psSteel',6)
        q=f.along(t,sub(pt,mid),Z)
        q.rod('Pin',(0.,-r*1.445,0.),(0.,r*1.445,0.),r*.356,'psNickel',8)

def cello():
    theta=.1387
    q=ROOT.at((-14.,-32.,110.9),X,(0,sin(theta),cos(theta)),
              (0,-cos(theta),sin(theta)))
    c=Instrument(q,True)
    c.build()
    # Adjustable endpin and floor protector.
    q.rod('Socket',(0.,4.,0.),(0.,-21.,0.),14.31,'psEbony',14,12.612)
    q.rod('Collar',(0.,-16.79,0.),(0.,-21.96,0.),13.21,'psNickel',14)
    q.rod('Endpin',(0.,-19.776,0.),(0.,-105.,0.),4.17,'psSteel',10)
    q.rod('Adjuster',(0.,-14.63,0.),(18.824,-14.63,0.),2.27,'psNickel',8)
    q.ball('Grip',(20.478,-14.63,0.),(4.4,7.114,5.33),'psGun',9,5)
    x,y,z=q.mm((0.,-104.,0.))
    ROOT.turned('Cello spike rest',(x,y,0.),[(0.,9.94),(.826,10.754),(3.482,9.526),
                (8.941,6.983),(11.41,5.911)],'psRubber',12,True)
    # Folding steel cello stand. The low padded arms wrap the lower bout
    # below its corners, with a third cushion under the centre of the back.
    pole=(-14.,172.4,.0)
    tripod(ROOT,pole[:2],[(-218.,-162.),(181.,-162.),(-23.,222.)],10.761,92.)
    u=ROOT.at(pole)
    u.col('Main tube',(0.,0.,307.341),13.047,464.656,'psBlack',14)
    u.col('Sliding extension',(0.,0.,734.),9.931,445.223,'psGun',12)
    for h,r in ((131.,16.),(297.,15.92),(526.,17.),(902.,13.51)):
        clamp(u,(0.,0.,h),r,24.574)
    u.col('Plug',(0.,0.,955.824),11.526,14.025,'psRubber',12)
    ROOT.rod('Saddle rail',(-176.,136.,134.),(148.,136.,134.),11.519,'psBlack',10)
    ROOT.rod('Stem bracket',(-14.,172.,134.),(-14.,136.,134.),12.5,'psGun',10)
    for s in (-1,1):
        x=s*143.
        # The instrument frame is also the jig for the rubber-covered ends.
        p=q.mm((x,19.64,-119.))
        ROOT.rod('Crosspiece',(x-14.,136.,134.),p,10.616,'psBlack',10)
        curved=path((x,19.64,-121.),((x,19.64,-82.),(x,19.64,26.),(x,19.64,66.),3),
                    ((x,19.64,78.),(x,28.391,84.),(x,43.,84.),5),
                    ((x,51.,84.),(x,57.,84.),(x,63.,84.),2))
        q.tube('Cradle',curved,10.741,'psRubber',10,X,True)
        q.ball('Cap',(x,63.,84.),(10.521,9.91,10.521),'psBlack',9,5)
        u.rod('Gusset',(0.,0.,286.),(x,-36.4,134.),5.479,'psGun',8)
        # Two pivoting ears on the padded neck fork.
        fork=path((0.,0.,934.),((s*38.,0.,934.),(s*48.,-8.,934.),(s*49.,-29.,934.),5),
                  ((s*49.,-68.,934.),(s*49.,-126.,934.),(s*49.,-148.,943.),4))
        u.tube('Neck rest',fork,9.151,'psRubber',10,Z,True)
        u.ball('Keeper',(s*49.,-147.711,943.),9.891,'psGun',8,5)
    a=q.mm((0.,386.,-98.721))
    ROOT.rod('Back support',(-14.,172.,a[2]),a,12.,'psBlack',10)
    q.rod('Back cushion',(-63.,386.,-98.721),(63.,386.,-98.721),11.391,'psRubber',12)
    # The bow rides in a separate clip. It does not touch the varnish.
    ROOT.rod('Bow rail',(-14.,172.,283.),(237.,152.,283.),7.323,'psGun',10)
    ROOT.rod('Bow strut',(237.,152.,277.),(237.,152.,913.),6.318,'psBlack',9)
    for h in (279.,876.):
        ROOT.rod('Link',(237.,152.,h),(237.,91.,h),4.72,'psGun',8)
        ROOT.rod('Yoke',(217.,91.,h),(257.,91.,h),4.17,'psBlack',8)
        for s in(-1,1):
            x=237.+s*16.8
            ROOT.rod('Hook',(x,91.,h),(x,63.,h),3.339,'psRubber',8)
        ROOT.rod('Stop',(220.,63.,h),(254.,63.,h),3.34,'psLeather',8)
    ROOT.box('Bow shoe',(237.,77.,234.),(46.,34.,12.),'psBlack',3.)
    ROOT.rod('Shoe arm',(237.,152.,279.),(237.,77.,234.),5.421,'psGun',9)
    scale=.963
    bow(ROOT.at((224.,76.,240.),mul(Z,scale),mul(X,scale),mul(Y,scale)),True)

class DoubleHorn:
    """The main wrap, detachable bell, leadpipe and tuning loops lie in
    separate planes. Local x and v follow a side elevation. d is projection
    toward the front. A small backward rake exposes the screw collars.
    """
    def __init__(self):
        a=.1223;k=1.286
        self.f=ROOT.at((-269.,-14.,61.),mul(X,k),(0.,k*cos(a),-k*sin(a)),
                       (0.,k*sin(a),k*cos(a)))
        self.centres=[(220+22.84*i,193.+12.15*i)for i in range(4)]
    @staticmethod
    def p(x,v,d):return x,-d,540.-v
    def pipe(self,points,r=4.491,m='psLacquer',n=10,name='Drawn brass',close=True):
        pts=[self.p(*p)for p in points]
        return self.f.tube(name,pts,r,m,n,Y,caps=close)
    def socket(self,a,b,r=5.473,m='psNickel',k=11):
        p=self.p(*a);q=self.p(*b)
        t=self.f.along(p,sub(q,p),Y)
        h=hypot(*sub(p,q))
        t.turned('Slide sleeve',ZERO,[(0.,r*.93),(.493,r),(h-.461,r),(h,r*.917)],m,k)
        for z in(1.122,h-1.193):
            t.ring('Ferrule',(0,0,z),r,.437,'psGold',k,4)
    def brace(self,a,b,m='psNickel'):
        p=self.p(*a);q=self.p(*b)
        f=self.f.along(p,sub(q,p))
        h=hypot(*sub(p,q))
        f.turned('Bridge brace',ZERO,[(0.,3.97),(2.164,3.548),(4.123,1.661),
                     (h-4.123,1.661),(h-2.164,3.548),(h,3.97)],m,8,True)
    def body(self):
        # Two concentric courses, joined behind the first valve. One continues
        # into a conical receiver, the other meets the lower tuning branch.
        first=path((224.,193.,-18.),((222.,146.,-16.),(193.,114.,-17.),(145.,161.,-13.),16),
            ((99.,206.,-13.),(121.,291.,-11.),(182.,313.,-10.),20),
            ((236.,337.,-9.),(309.,305.,-12.),(316.,235.,-6.),20),
            ((321.,181.,-6.),(274.,125.,-7.),(213.,128.,-8.),16),
            ((174.,128.,-8.),(155.,138.,-8.),(135.,156.,-2.),9))
        self.pipe(first,[4.068+1.45*i/(len(first)-1)for i in range(len(first))],n=11)
        wrap=path((282.,226.,-1.),((318.,209.,-1.),(310.,149.,1.),(245.,123.,0.),19),
             ((190.,101.,.0),(110.,142.,0.),(109.,225.,0.),22),
             ((108.,307.,0.),(183.,344.,1.),(244.,331.,1.),19),
             ((288.,321.,1.),(300.,291.,5.),(291.,261.,6.),13),
             ((288.,243.,8.),(279.,234.,10.),(265.,218.,9.),8))
        self.pipe(wrap,5.121,'psGold',12)
        slope=path((220.,193.,-18.),((206.,192.,-18.),(199.,189.,-18.),(197.,177.,-18.),7),
             ((191.,129.,-18.),(215.,97.,-12.),(279.,135.,-6.),16),
             ((316.,157.,-5.),(342.,194.,-3.),(327.,254.,-3.),16),
             ((317.,294.,-3.),(291.,316.,-1.),(269.,332.,2.),12))
        self.pipe(slope,[5.423+2.713*(i/(len(slope)-1))**2 for i in range(len(slope))],
                  'psLacquer',14,'Bell branch',False)
        receiver=path((108.,73.,6.),((161.,93.,6.),(214.,113.,5.),(256.,129.,5.),12),
                ((330.,158.,6.),(310.,212.,5.),(286.,222.,4.),18))
        self.pipe(receiver,[3.1+1.338*i/(len(receiver)-1)for i in range(len(receiver))],
                  'psGold',11,'Leadpipe')
        a=self.p(98.,69.,6.)
        vec=sub(self.p(154.,90.,6.),a)
        t=self.f.along(a,vec,Y)
        t.turned('Mouthpiece',ZERO,[(-1.,6.51),(-.95,7.639),(-.04,8.24),(1.461,8.111),
               (1.731,7.126),(4.416,6.469),(9.232,4.353),(13.84,2.751),
               (21.371,2.39),(29.26,3.59),(31.644,4.116),(46.2,3.891)],'psSilver',18)
        t.turned('Cup',ZERO,[(-1.,6.51),(1.,5.689),(4.939,4.711),(9.,1.917)],
                 'psSteel',18,flip=True)
        t.col('Bore',(0.,0.,9.36),1.91,.721,'psSlot',12)
        for h,r in((1.,7.74),(29.416,3.882),(45.,3.816)):
            t.ring('Bead',(0.,0.,h),r,.661,'psNickel',16,5)
        self.pipe(path((171.,96.7,6.),((187.,104.,6.),(190.,118.,2.),(176.,123.,1.),9)),1.481,'psNickel',7)
        for p,q in (((140.,149.,2.),(176.,172.,22.)),((110.,214.,2.),(144.,233.,26.)),
                    ((121.,177.,1.),(194.,213.,22.)),((244.,332.,1.),(238.,350.,10.)),
                    ((277.,143.,2.),self.project(1,-5.,-32.,20.77)),
                    ((317.,174.,-2.),(267.,214.,-14.))):
            self.brace(p,q)
    def bell(self):
        import math
        # The bore continues right through the rolled rim. Build the inner
        # flare from the transported outer rings so both sides match there.
        pts=path((269.,332.,2.),((230.,360.,5.),(161.,399.,45.),(112.,426.,63.),43))
        rad=[]
        for i in range(len(pts)):
            t=i/(len(pts)-1)
            rad.append(8.136+104.831*(.071*t+.929*(math.exp(5.081*t)-1)/(math.exp(5.081)-1)))
        centres=[self.p(*q)for q in pts]
        outer=self.pipe(pts,rad,'psLacquer',64,'Handspun bell',False)
        inner=[]
        for j,(p,ring,r)in enumerate(zip(centres,outer,rad)):
            wall=.598+.441*(j/(len(centres)-1))**4
            inner.append([mix(p,v,1-wall/r)for v in ring])
        self.f.ruled('Bell throat',inner,'psBell',flip=True)
        self.f.ruled('Lip',[outer[-1],inner[-1]],'psGold')
        rim=self.f.along(centres[-1],sub(centres[-1],centres[-2]),Y)
        rim.ring('Rolled edge',ZERO,rad[-1]-.37,1.381,'psGold',64,8)
        # Detachable flare collar and narrow chased bead.
        j=19
        p=self.f.along(centres[j],sub(centres[j+1],centres[j-1]),Y)
        p.turned('Detachable flare',ZERO,[(-6.,rad[j]-.029),(-5.93,rad[j]+1.633),
                  (-3.,rad[j]+2.139),(3.,rad[j]+2.139),(5.481,rad[j]+2.541),
                  (5.638,rad[j]-.129)],'psNickel',32)
        for v,d in ((-4.,2.06),(.0,2.28),(4.,2.43)):
            p.ring('Fine bead',(0.,0.,v),rad[j]+d,.549,'psGold',32,4)
        # Fine concentric lines pressed onto the outer face of the flare.
        for j,k,tone in ((40,.42,'psCopper'),(40,.67,'psGold'),(41,.37,'psGold')):
            ring=[mix(a,b,k)for a,b in zip(outer[j],outer[j+1])]
            self.f.tube('Engine turning',ring+[ring[0]],.303,tone,5,unit(sub(centres[j+1],centres[j])))
        # Spun dark return inside the receiver, never a solid cap at the lip.
        self.f.ruled('Throat liner',[inner[0],outer[0]],'psCopper')
    def project(self,i,u,v,d):
        x,y=self.centres[i]
        return x+.8828*u-.4697*v,y+.4697*u+.8828*v,d
    def valves(self):
        f=self.f
        for i,(x,y) in enumerate(self.centres):
            p=f.along(self.p(x,y,0),(0.,-1.,0.),(.8828,0.,-.4697))
            p.turned('Rotary valve',ZERO,[(-24.,9.271),(-21.,10.673),
                    (11.1,10.673),(11.72,10.039),(20.,10.03),(22.,9.114),
                    (29.401,9.114)],'psLacquer',16,True)
            for z in(-22.,6.,17.,26.):
                p.ring('Ferrule',(0,0,z),10.36 if z<18 else 9.307,.814,'psNickel',14,5)
            p.turned('Cap',ZERO,[(26.512,9.741),(27.11,10.017),(29.97,10.141),
                   (30.167,9.971),(31.249,8.514)],'psSilver',18,True)
            for z,r in ((31.32,7.776),(31.51,4.149)):
                p.ring('Cap band',(0,0,z),r,.43,'psSteel',16,5)
            p.col('Locknut',(0.,0.,31.91),3.447,1.698,'psGold',12)
            p.box('Slot',(0,0,32.799),(4.322,.653,.152),'psBellShade')
            p.col('Bearing',(0,0,-24.83),5.427,2.918,'psCopper',10)
            if i<3:
                p.rod('Bridge',(.0,0.,-9.),(26.,0.,-9.),4.621,'psLacquer',10)
            # Finger paddles, yokes, linkage rod, ball sockets, bumper and
            # visible return spring. The fourth, shorter paddle is a thumb rest.
            if i<3:
                u=4.41;end=51.678+2.8*i
                # The spring shaft sits on an arched saddle rooted in the
                # valve casing. A continuous rail ties all three saddles.
                p.rod('Saddle',(0.,8.,-2.),(u,18.,-2.),2.321,'psGold',9,2.731)
                p.rod('Saddle rail',(-9.28,18.,-2.),(16.787,18.,-2.),1.953,'psLacquer',9)
                p.rod('Pull rod',(0.,8.841,14.),(u,37.59,22.),1.271,'psSilver',7)
                for a,b in ((0.,8.841),(u,37.59)):
                    p.ball('Swivel',(a,b,14. if not a else 22.),2.329,'psNickel',8,4)
                p.rod('Lever',(u,32.,20.77),(u,end-.61,26.37),2.01,'psNickel',8,1.521)
                p.spoon('Spatula',(u,end,28.2),5.866,13.147,2.291,'psSilver',18)
                p.rod('Axle',(-10.,32.,20.77),(17.44,32.,20.77),1.677,'psSteel',7)
                for s in(-1,1):
                    p.rod('Support',(u+7.371*s,32.,20.),(u+7.371*s,18.,-2.),1.72,'psNickel',7)
                    p.col('Collet',(u+7.371*s,18.,-2.341),2.734,4.321,'psNickel',8)
                    p.col('Screw',(u+7.371*s,18.,-4.621),1.568,1.171,'psGold',7)
                    p.box('Notch',(u+7.371*s,18.,-5.23),(2.11,.462,.151),'psBellShade')
                    p.rod('Spring collar',(u+4.386*s,32.,20.77),(u+6.281*s,32.,20.77),3.14,'psGold',9)
                coils=[(u-4.+.1818182*j,32.+2.618*cos(5*tau*j/44),
                              20.77+2.618*sin(5*tau*j/44))for j in range(45)]
                coils.extend(((u+4.31,35.19,23.039),(u+2.931,39.4,23.371),
                              (u+.11,41.819,23.367)))
                p.tube('Return spring',coils,.593,'psNickel',5,X,True)
            else:
                p.tube('Thumb key',[(0.,8.,-11.),(4.,23.,-17.),(3.,38.,-23.),
                   (-2.,49.,-21.),(-7.,58.,-16.)],2.761,'psNickel',9,X,True)
                p.at((-8.,61.,-14.),X,(0.,-1.,0.),(0.,0.,-1.)).spoon(
                    'Thumb key',ZERO,8.694,14.288,2.813,'psSilver',18)
    def tuning(self):
        # Three parallel return tubes at the valve bank. Separate outer tune
        # bends and back slides keep air between the silver and brass runs.
        for i,L in enumerate((76.933,61.349,97.36)):
            r=6.721;d=11.434
            p=lambda a,b:self.project(i,a,b,d)
            u=[p(-r,4.6),p(-r,L)]
            u+=[p(-r*cos(pi*t/11),L+r*sin(pi*t/11))for t in range(1,12)]
            u.append(p(r,4.6))
            self.pipe(u,4.339,'psGold',10,'Tuning slide')
            for s in(-r,r):
                self.socket(p(s,13.481),p(s,L-11.417),5.138)
                self.pipe([p(s,L-12.),p(s,L-7.)],4.78,'psCopper',9)
            u=[self.project(i,-r,4.,-15.),self.project(i,-r,L*.78,-19.)]
            u+=[self.project(i,-r*cos(pi*t/8),L*.78+r*sin(pi*t/8),-19.)for t in range(1,9)]
            u.append(self.project(i,r,4.,-15.))
            self.pipe(u,4.213,'psLacquer',9,'Rear slide')
        # Longer F side slide and main slides, photographed from the cap side.
        branch=path((214.,190.,22.),
             ((208.,157.,23.),(183.,153.,24.),(172.,179.,24.),10),
             ((162.,197.,24.),(147.,225.,24.),(138.,241.,24.),5),
             ((131.,255.,24.),(160.,269.,24.),(170.,253.,24.),9),
             ((187.,228.,24.),(193.,214.,24.),(205.,194.,24.),5),
             ((209.,185.,24.),(211.,183.,22.),(218.,187.,21.),5))
        self.pipe(branch,4.119,'psGold',10)
        self.socket((170.,182.6,24.),(140.,237.3,24.),5.154)
        self.socket((202.,199.3,24.),(173.6,247.9,24.),5.154)
        for s in(-1,1):
            self.brace((147.+s*7.,224.-s*12.,24.),(178.+s*7.,241.-s*12.,24.))
        left=path((211.,196.,-3.),((177.,237.,1.),(173.,272.,5.),(149.,254.,5.),13),
              ((122.,236.,5.),(97.,274.,5.),(128.,292.,5.),14),
              ((160.,310.,5.),(180.,270.,3.),(208.,220.,2.),13),
              ((212.,213.,2.),(212.,207.,2.),(219.,200.,2.),4))
        self.pipe(left,4.61,'psLacquer',11)
        fore=path((285.,232.,26.),((283.,250.,32.),(252.,236.,36.),(237.,260.,36.),12),
                  ((218.,288.,36.),(196.,309.,36.),(220.,330.,36.),13),
                  ((248.,353.,36.),(283.,326.,36.),(285.,297.,36.),14),
                  ((287.,276.,36.),(273.,254.,36.),(293.,241.,32.),10),
                  ((323.,228.,26.),(323.,260.,12.),(297.,302.,8.),13),
                  ((285.,324.,8.),(268.,329.,6.),(245.,330.,2.),9))
        self.pipe(fore,5.34,'psGold',12,'Fourth valve slide')
        inside=path((268.,220.,23.),((244.,282.,24.),(212.,302.,24.),(236.,316.,24.),14),
                  ((258.,328.,24.),(253.,281.,24.),(266.,256.,24.),14),
                  ((273.,239.,24.),(292.,246.,18.),(296.,235.,18.),8))
        self.pipe(inside,4.371,'psLacquer',10)
        self.brace((114.,263.,7.),(140.,252.,23.))
        self.brace((216.,290.,35.),(251.,306.,24.))
        self.brace((284.,299.,36.),(308.,283.,12.))
        self.socket((249.71,258.34,23.),(226.419,292.53,23.473),5.084)
        # Small solder collars, water key and stop screw.
        for a,b in (((124.,286.,6.),(117.,304.,7.)),
                  ((237.,332.,38.),(238.,348.,39.))):
            p=self.p(*a);v=self.p(*b)
            self.f.rod('Water key',p,v,1.213,'psNickel',7,1.714)
            self.f.ball('Stop',v,(3.721,1.238,2.77),'psSilver',8,4)
    def stand(self):
        q=ROOT
        tripod(q,(19.,102.),[(-177.,-137.),(182.,-128.),(47.,185.)],7.14,65.)
        q.col('Stem',(19.,102.,207.4),10.1,298.314,'psBlack',12)
        q.col('Sliding rail',(19.,102.,409.39),7.433,154.3,'psGun',12)
        for h,r in ((105.,13.),(264.,12.),(346.,14.),(461.,10.)):
            clamp(q,(19.,102.,h),r,18.561)
        q.col('Bumper',(19.,102.,482.811),10.271,15.324,'psRubber',12)
        # Rear branch and two rubber-coated hooks under the circular wrap.
        for x,y,z in ((-97.962,19.824,353.348),(134.804,28.559,356.23)):
            q.rod('Saddle strut',(19.,102.,263.),(x,82.,z),7.861,'psGun',10)
            q.rod('Hinge',(x-9.17,82.,z),(x+9.17,82.,z),8.019,'psBlack',10)
            q.rod('Pivot screw',(x-9.917,82.,z),(x+9.917,82.,z),4.883,'psNickel',8)
            arc=path((x,82.,z),((x,64.,z),(x,y+3.,z),(x,y-16.,z),3),
                    ((x,y-33.,z),(x,y-34.,z+9.),(x,y-34.,z+23.),6))
            q.tube('Crook',arc,7.753,'psRubber',10,X,True)
            q.ball('Shoe',arc[-1],8.91,'psBlack',8,4)
        q.rod('Back pad',(19.,99.,470.),(19.,73.57,478.),8.516,'psBlack',9)
        q.rod('Back pad',(-38.,73.57,478.),(79.,73.57,478.),10.139,'psRubber',10)
    def model(self):
        self.body();self.bell();self.valves();self.tuning();self.stand()

def horn():DoubleHorn().model()

class Winds:
    """A B-flat clarinet and a silver concert flute on a folding twin peg.

    The mechanisms are individual solid fittings around a turned tube. A
    tangent frame at the tone chimney keeps a key stack in its own plane.
    Heights and angles serve a silhouette, not a working mechanism.
    """
    def __init__(self,f,flute=False):
        self.f=f;self.flute=flute
        self.body=9.62 if flute else 14.759
        self.shine='psSilver' if flute else 'psNickel'
    @staticmethod
    def radial(a,r,z):return r*sin(a),-r*cos(a),z
    def pad(self,a,z,r,open_,pivot,small=False):
        f=self.f
        axis=(sin(a),-cos(a),.0)
        t=f.along((.0,.0,z),axis,(cos(a),sin(a),.0))
        h=self.body
        m=self.shine
        gap=.519 if open_ else .768
        n=10 if small else 14
        # Silver chimney, leather pad, rolled cup and a second inner roll
        # on ring keys. The centre remains dark on an open ring.
        t.turned('Chimney',ZERO,[(h-r*.484,r*.791),(h+.387,r*.793),
                      (h+.891,r*.816),(h+1.94,r*.821)],m,n)
        t.col('Shadow',(0,0,h+1.91),r*.803,.316,'psSlot',n)
        if not open_:
            t.col('Leather pad',(0,0,h+2.462),r*.936,1.056,'psPad',n)
        d=h+2.+gap
        t.turned('Cup',ZERO,[(d,r*.934),(d+.392,r),(d+2.471,r),
                 (d+3.294,r*.913),(d+3.717,r*.81)],m,n)
        t.ring('Rolled edge',(0,0,d+3.011),r*.891,.514,'psSilver',n,4)
        if open_:
            ir=r*(.427 if self.flute else .689)
            t.turned('Perforation',ZERO,[(d+3.717,r*.81),(d+3.816,ir+.32),
                     (d+3.26,ir),(d-1.538,ir)],m,n)
            t.ring('Inner lip',(0,0,d+3.661),ir+.113,.327,'psSilver',n,4)
        else:
            t.turned('Pad top',ZERO,[(d+3.717,r*.81),(d+4.112,r*.49),
                      (d+4.39,r*.19)],'psSilver',n,True)
        if pivot is not None:
            x,y=pivot
            s=1. if x*cos(a)+y*sin(a)>0. else -1.
            q=add(self.radial(a,d+1.781,z),(s*cos(a)*r*.897,s*sin(a)*r*.897,0.))
            f.rod('Arm',q,(x,y,z),1.52 if small else 1.911,m,7,1.284)
            f.col('Pivot',(x,y,z),2.489,5.72,m,9)
            if self.flute:
                t.rod('Point arm',((s*r*.521 if open_ else 0.),0.,d+3.772),
                     (s*r*.893,0.,d+3.674),.391,m,6,1.119)
                t.rod('Point return',(s*r*.893,0.,d+3.674),
                     (s*r*.929,0.,d+1.737),1.119,m,7)
    def rail(self,x,y,points):
        q=self.f;m=self.shine
        q.rod('Hinge rod',(x,y,points[0]-2.66),(x,y,points[-1]+2.66),
               .984 if self.flute else 1.083,'psSteel',8)
        for i,z in enumerate(points):
            v=(x,y,z)
            a=unit((x,y,0.))
            q.rod('Post',add(mul(a,self.body-2.147),(0,0,z)),v,2.417,m,8,1.519)
            q.ball('Key pillar',v,(2.731,2.731,3.197),'psSilver',8,4)
            if not i:continue
            start=points[i-1]+3.014
            q.rod('Pivot sleeve',(x,y,start),(x,y,z-3.01),
                   1.701 if self.flute else 1.92,m,8)
            if z-start>17.:
                a=start+4.039
                q.col('Stop ring',(x,y,a),2.114,1.316,'psNickel',8)
                q.rod('Needle spring',(x,y,a),(x*.871,y-.526,z-3.),.311,'psSteel',5)
        for s,z in ((-1,points[0]),(1,points[-1])):
            q.col('Screw',(x,y,z+s*3.16),1.82,1.841,'psSilver',8)
            q.box('Screw slot',(x,y,z+s*4.106),(2.024,.49,.191),'psGun')
    def spatula(self,p,q,stem,r):
        # Bent auxiliary key. p is the pivot and q the centre of the paddle.
        f=self.f
        # Turn the linkage into the underside so that its end never breaks
        # through the concave polished playing surface.
        t=path(p,(add(p,(0.,-5.471,stem*.61)),add(q,(1.627,3.486,-stem*.547)),
                  add(q,(0.,1.389,0.)),6))
        f.tube('Bent link',t,1.216,self.shine,7,X)
        f.col('Pivot',p,2.174,4.927,'psNickel',8)
        t=f.along(q,(0.,-1.,0.),X)
        t.spoon('Paddle',ZERO,r*.711,r*1.391,1.921,'psSilver',12)
    def blackwood(self):
        q=self.f;m='psGranadilla'
        # Goblet foot, flowing throat and narrow silver joint bands.
        q.turned('Bell',ZERO,[(0.,38.14),(1.41,39.049),(3.492,39.47),
            (6.63,37.28),(9.21,34.19),(13.1,30.539),(17.871,28.28),
            (24.147,25.52),(34.1,22.449),(46.06,20.116),(68.05,17.8),
            (92.47,16.911),(100.98,17.16),(105.6,17.066)],m,26)
        q.turned('Bell bore',ZERO,[(0.,38.14),(.28,34.312),(3.1,32.114),
            (14.29,25.711),(32.,18.291),(66.,10.67)],'psEbony',22,flip=True)
        q.ring('Bell rim',(0,0,2.201),39.11,1.28,'psSilver',26,5)
        for z,r in ((8.791,34.27),(12.432,31.014),(23.26,25.93),(93.475,16.781)):
            q.ring('Turning',(0,0,z),r,.567,'psEbony',18,4)
        q.turned('Lower joint',ZERO,[(102.8,16.75),(107.3,16.651),(151.47,15.314),
                     (196.711,14.86),(279.78,14.72),(339.7,15.495),(349.32,15.91)],m,18)
        q.turned('Upper joint',ZERO,[(345.7,15.661),(358.22,15.487),(388.74,14.738),
                     (493.65,14.717),(543.446,14.971),(555.97,15.243)],m,18)
        for z,r,w in ((103.617,17.553,5.711),(347.415,16.67,5.991),(353.44,16.71,3.174),
                       (554.88,16.43,5.812),(595.511,15.823,5.837)):
            q.turned('Joint ferrule',ZERO,[(z-w/2,r-.421),(z-w*.412,r),
                  (z+w*.449,r),(z+w*.5,r-.537)],'psSilver',18)
            q.ring('Bead',(0,0,z+.233*w),r,.336,'psSteel',16,4)
        q.turned('Barrel',ZERO,[(554.94,15.759),(561.947,16.934),(567.178,17.73),
                   (578.761,17.87),(590.374,16.301),(597.3,15.14)],'psEbony',18)
        # Asymmetric beak. The flat reed seat is visible round its edge.
        rows=[]
        for z,w,r,a in ((596.21,14.78,14.78,0.),(612.,14.41,14.37,.0),
              (629.,12.386,13.549,.0),(648.,10.74,12.479,.156),
              (659.,9.91,10.97,1.61),(668.,8.113,7.82,3.48),
              (673.03,6.928,5.131,6.27),(675.44,6.18,2.879,7.541)):
            rows.append([(w*cos(j*tau/18),min(10.643,r*sin(j*tau/18)+a),z)for j in range(18)])
        q.ruled('Beak',rows,'psKeys',caps=True)
        q.box('Reed',(0.,11.212,642.65),(12.671,1.17,64.112),'psReed',.246)
        q.box('Bark',(0.,11.671,622.29),(12.411,.869,27.23),'psAmber',.317)
        for z,r in ((610.321,14.621),(625.113,13.961)):
            q.turned('Ligature',ZERO,[(z-2.44,r),(z-2.131,r+.521),
                     (z+2.113,r+.521),(z+2.439,r)],'psGold',16)
            q.rod('Ligature screw',(9.,-6.,z),(19.147,-6.,z),1.211,'psNickel',7)
            q.rod('Thumb wheel',(17.034,-6.,z),(20.761,-6.,z),2.329,'psGold',9)
        q.box('Buckle',(12.867,-5.97,617.137),(3.13,4.74,17.418),'psGold',.53)
        # Six exposed rings and separate low-register, throat and trill keys.
        A=(14.07,-10.014);B=(-14.071,-10.73)
        self.rail(*A,[117.,184.,236.,276.,319.,341.])
        self.rail(*B,[191.,236.,288.77,334.947])
        self.rail(*A,[359.,392.56,447.,495.,537.])
        self.rail(*B,[363.,405.,456.,503.])
        for a,z,r,post in ((-.04,261.39,7.63,A),(.051,284.13,7.13,A),(.047,307.91,7.86,A),
                 (-.12,381.31,7.318,B),(-.059,402.911,7.633,B),(.038,424.372,7.109,B)):
            self.pad(a,z,r,True,post)
        for a,z,r,post in ((-.31,130.39,7.84,A),(-.36,199.94,7.472,B),
                   (.0,217.47,7.93,A),(.28,238.217,7.142,A),(.162,332.12,7.441,B),
                   (.21,363.926,6.261,A),(.164,442.46,5.7,A),(.429,462.833,5.512,A),
                   (-.471,473.33,5.163,B),(.29,490.7,5.418,A)):
            self.pad(a,z,r,False,post,small=True)
        for k,z in enumerate((151.2,211.06,229.13)):
            self.spatula((*A,z),(17.+k*4.6,-16.+4.8*k,229.+k*9.),32.,7.613)
        for i,z in enumerate((199.073,237.827,324.223)):
            self.spatula((*B,z),(-17.-(i%2)*9.,-16.473,224.+i*17.),23.,6.342)
        for k in range(4):
            z=428.+k*16.493
            self.spatula((*A,z),(19.823+1.789*k,-10.262+k,406.249+k*15.318),-22.,5.842)
        self.spatula((*B,452.),(-5.143,-17.46,452.166),8.,5.04)
        # The back has its own thumb ring and a long register lever.
        self.rail(8.209,14.567,[382.227,439.47,482.16])
        self.pad(pi+.124,396.817,7.686,True,(8.209,14.567))
        self.pad(pi-.14,477.27,5.366,False,(8.209,14.567),True)
        q.tube('Register lever',[(8.209,14.567,465.111),(6.338,18.411,456.771),
               (4.115,18.681,439.28),(1.347,19.148,423.741)],1.626,'psSilver',8,X)
        q.along((1.347,20.633,423.741),Y,X).spoon('Thumb touch',ZERO,
               6.41,11.274,1.847,'psSilver')
        q.rod('Thumb rest',(0.,13.931,282.471),(0.,23.481,282.471),2.357,'psNickel',8)
        q.box('Thumb rest',(0.,23.741,284.171),(21.167,7.621,3.674),'psBlack',.729)
        q.rod('Bridge key',(14.614,-8.76,329.1),(14.614,-8.79,366.),
               1.282,'psSilver',8)
        q.box('Connector',(15.374,-10.149,351.289),(4.512,5.38,7.117),
               'psNickel',.721)
    def silver(self):
        q=self.f
        for lo,hi,r in ((0.,134.14,10.312),(132.29,483.82,9.673),(482.47,672.238,9.966)):
            q.turned('Silver tube',ZERO,[(lo,r+.467),(lo+.933,r+.516),
                  (lo+3.21,r),(hi-4.,r),(hi-1.795,r+.53),(hi,r+.391)],'psSilver',20)
        for z,r,h in ((1.071,10.911,1.885),(130.88,10.542,3.661),(136.032,10.978,3.71),
                      (447.431,10.071,3.44),(484.04,10.344,3.697),(489.486,10.74,3.981),
                      (672.44,10.446,3.167)):
            q.turned('Collar',ZERO,[(z-h*.5,r),(z-h*.38,r+.518),
                     (z+h*.43,r+.518),(z+h*.5,r)],'psNickel',18)
            q.ring('Chased line',(0.,0.,z+.243*h),r+.494,.211,'psSilver',18,4)
        q.turned('Head screw',ZERO,[(671.,10.319),(674.079,11.269),
                 (676.391,11.412),(677.71,9.64),(679.204,7.244),(679.776,3.7)],'psSilver',20,True)
        q.ring('Crown',(0.,0.,676.218),11.39,.713,'psNickel',18,5)
        q.col('Crown disc',(0.,0.,679.733),3.842,.442,'psGold',12)
        # The lip plate is a curved perforated flange, with its own chimney.
        # The shadow just below the opening cuts out the reflected tube.
        t=q.along((0.,0.,603.462),(0,-1.,0.),X)
        rows=[]
        for w,h,z in ((8.45,23.12,10.03),(11.942,23.69,12.22),
                      (11.71,23.266,13.071),(9.421,16.763,13.649),
                      (6.539,7.06,13.544),(5.917,6.461,12.853),(5.86,6.39,10.349)):
            rows.append([(w*cos(k*tau/24),h*sin(k*tau/24),
                         z-(.02319 if w>7. else .011)*w*w*cos(k*tau/24)**2)
                         for k in range(24)])
        t.ruled('Embouchure plate',rows,'psSilver')
        t.col('Embouchure',(0.,0.,10.271),6.379,.582,'psSlot',20)
        # Offset G and parallel rod work under the cups of the main body.
        A=(11.88,-4.16);B=(-9.41,-6.196)
        self.rail(*A,[17.819,62.07,103.14,125.817])
        self.rail(*A,[141.,186.79,241.97,298.78,355.12,411.19])
        self.rail(*B,[100.43,137.95,225.,253.81,309.18,348.97])
        self.rail(13.48,.783,[141.,217.42,274.037,326.31,414.262])
        for i,z in enumerate((41.55,74.78,111.49,143.21,169.63,197.87,
                              228.33,252.79,273.66,296.74,318.38,339.172,370.466)):
            small=i==12
            a=(.088,-.201,.179,.036,.021,.086,.078,-.548,-.563,.0,.0,-.033,.055)[i]
            self.pad(a,z,6.024 if small else 9.276 if i<7 else 8.694,
                      i in (3,4,5,9,10),B if i in(7,8)else A,small)
        for i,z in enumerate((64.,98.17,154.)) :
            self.spatula((*A,z),(17.971,-9.83,84.081+15.131*i),23.,5.442)
        for j,z in enumerate((196.44,229.88,261.774)):
            self.spatula((*A,z),(17.148,-8.713,181.211+23.636*j),-19.,4.091)
        self.spatula((*B,251.),(-17.961,-8.432,260.63),11.,6.281)
        self.spatula((*B,322.),(-11.847,-13.17,330.13),9.,6.41)
        q.rod('Long F-sharp link',(15.039,-.419,164.312),(15.039,-.419,397.577),
               .661,'psSteel',7)
        for i in range(5):
            q.rod('Trill rod',(11.63,-4.213,176.+i*48.78),(15.03,-.45,180.+i*48.78),
                   1.16,'psSilver',6)

def reeds():
    f=ROOT
    # Folding two-peg stand with a low centre of gravity and captive feet.
    for s in(-1,1):
        t=f.at((s*91.,0.,.0))
        t.box('Bracket',(0.,0.,19.2),(53.4,37.731,14.721),'psBlack',3.72)
        t.col('Socket',(0.,0.,31.7),15.83,14.761,'psGun',15)
        t.ring('Fitting',(0.,0.,37.916),15.918,1.211,'psSteel',16,5)
        for u in(-1,1):
            e=(s*91.6,u*106.621,11.841)
            t.rod('Leg',(s*6.,u*8.,19.81),e,7.986,'psGun',8,6.512)
            t.rod('Rubber sleeve',mix(e,(0.,0.,19.),.171),e,8.71,'psRubber',9)
            foot(t,e,10.421,12.391)
            t.col('Screw',(s*12.619,u*11.612,26.39),2.819,2.161,'psNickel',8)
        t.col('Spigot',(0.,0.,84.721),6.388,94.081,'psBlack',12,4.1)
        if s<0:
            t.turned('Bell rest',ZERO,[(37.771,14.991),(39.671,28.41),(40.02,32.77),
                  (42.88,32.761),(44.266,29.514),(61.04,16.321),
                  (83.09,10.271),(85.127,5.617)],'psFelt',18)
            t.ring('Washer',(0.,0.,41.5),33.96,2.467,'psBlack',18,6)
        else:
            t.col('Footrest',(0.,0.,40.879),12.73,4.9,'psRubber',15)
    f.box('Connecting bar',(0.,0.,19.361),(182.,24.712,12.791),'psGun',2.477)
    f.box('Grip',(0.,0.,24.46),(61.031,29.718,6.13),'psBlack',1.781)
    for x in(-17.,17.):f.col('Rivet',(x,0.,27.634),3.39,1.547,'psNickel',8)
    for s in(-1,1):
        a=-.216 if s<0 else .214
        t=f.at((s*91.,0.,42.761),(cos(a),sin(a),0.),(-sin(a),cos(a),0.),Z)
        w=Winds(t,s>0)
        if s<0:w.blackwood()
        else:w.silver()

_METALS={
    # metallic, roughness, lacquer cover
    'psGold':(.891,.227,.239),'psLacquer':(.841,.225,.442),
    'psBell':(.884,.196,.349),'psBellShade':(.847,.327,.114),
    'psCopper':(.832,.301,.133),'psNickel':(.884,.251,.19),
    'psSteel':(.849,.298,.078),'psSilver':(.917,.194,.179),
    'psGun':(.698,.341,.152),'psWire':(.816,.219,.112)}
_CLOTH={'psVelvet','psRoyal','psPiping','psCord','psWine','psLeaf','psFelt','psSatin'}
_VARNISH={'psFiddle','psCello','psFiddleRib','psCelloRib','psFiddleBack','psCelloBack'}
_BLACKWOOD={'psEbony','psRose','psScroll','psBow','psKeys','psGranadilla'}
_WOOD=_VARNISH|_BLACKWOOD|{'psBridge','psMaple','psReed','psAmber'}
_MATTE={'psSeal','psLeather','psRubber','psInterior','psSlot','psPad'}

def shader(key,mat,rgb):
    nt=mat.node_tree
    b=nt.nodes.get('Principled BSDF')
    if not b:return
    def socket(name,value):
        socket=b.inputs.get(name)
        if socket is not None:socket.default_value=value
    metal,rough,coat=0.,.436,.073
    if key in _METALS:
        metal,rough,coat=_METALS[key]
    elif key in _VARNISH:
        rough,coat=.327,.617
    elif key in _BLACKWOOD:
        rough,coat=.289,.221
    elif key in _CLOTH:
        rough,coat=.887,.0
        socket('Sheen Weight',.608 if key in ('psVelvet','psRoyal')else .251)
        socket('Sheen Roughness',.682)
    elif key in _MATTE:
        rough,coat=(.607,.079) if key=='psLeather'else (.821,.0)
    elif key in ('psPearl','psRosin','psWax'):
        rough,coat=.243,.441
        socket('Subsurface Weight',.094)
        socket('Subsurface Scale',.000719)
    elif key=='psBlack':
        metal,rough,coat=.316,.392,.197
    elif key=='psHair':
        rough,coat=.476,.0
        socket('Sheen Weight',.311)
    tint=rgb(PALETTE[key])
    mat.diffuse_color=tint
    if hasattr(mat,'metallic'):mat.metallic=metal
    if hasattr(mat,'roughness'):mat.roughness=rough
    socket('Base Color',tint)
    socket('Roughness',rough)
    socket('Metallic',metal)
    socket('Coat Weight',coat)
    socket('Coat Roughness',.166 if key in _VARNISH else .23)
    socket('IOR',1.494)
    socket('Specular IOR Level',.47)
    if key not in _WOOD|{'psRoyal','psVelvet','psLeather','psLacquer','psBell','psSilver','psNickel'}:
        return
    def node(kind,label,x,y):
        obj=nt.nodes.new('ShaderNode'+kind)
        obj.name=obj.label=label;obj.location=x,y
        return obj
    link=nt.links.new
    xyz=node('TexCoord','Instrument • local metres',-1628,284).outputs['Object']
    def scaled(source,mult,x,y):
        op=node('VectorMath','Texture spacing',x,y)
        op.operation='MULTIPLY'
        op.inputs[1].default_value=mult
        link(source,op.inputs[0])
        return op.outputs[0]
    def noise(vect,x,y,name,detail=3.61,warp=.167):
        n=node('TexNoise',name,x,y)
        n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.658
        n.inputs['Distortion'].default_value=warp
        link(vect,n.inputs['Vector'])
        return n.outputs['Fac']
    def stain(value,x,y,name,a,z):
        n=node('ValToRGB',name,x,y)
        for i,(e,w,r)in enumerate(zip(n.color_ramp.elements,(.263,.746),(a,z))):
            oil=((.979,.751,.638),(1.017,1.223,1.427))[i]if key in _VARNISH else (1.,1.,1.)
            e.position=w;e.color=tuple(c*r*k for c,k in zip(tint[:3],oil))+(1.,)
        link(value,n.inputs[0])
        return n.outputs['Color']
    def multiply(a,v,x,y,t):
        n=node('MixRGB','Glaze',x,y)
        n.blend_type='MULTIPLY'
        n.inputs[0].default_value=t
        link(a,n.inputs[1]);link(v,n.inputs[2])
        return n.outputs[0]
    def levels(a,lo,hi,x,y,name,bottom=.232,top=.747):
        n=node('MapRange',name,x,y)
        link(a,n.inputs[0])
        for i,v in enumerate((bottom,top,lo,hi),1):n.inputs[i].default_value=v
        return n.outputs[0]
    if key in _WOOD:
        # Spruce grain follows the string run. In the case the long axis is
        # X, while the cello rises on Z. The maple ribs carry a cross flame.
        horizontal=key.startswith('psFiddle')
        rib=key.endswith('Rib')
        back=key.endswith('Back')
        if key in _VARNISH:
            if horizontal:
                freq=(91.,8.711,27.) if rib else (6.741,581.,21.577)
            else:
                freq=(9.157,12.251,57.781) if rib else (394.,12.87,3.92)
        else:
            freq=(242.,317.,13.719)if key in _BLACKWOOD else(337.,98.7,31.33)
        if back:
            # Opposed V-shaped flame follows a bookmatched pair of maple
            # billets. Mirror the pattern about the actual joint, in metres.
            seam=node('VectorMath','Join',-2146,923)
            seam.operation='SUBTRACT'
            seam.inputs[1].default_value=(0.,-.059551,0.)if horizontal else(-.025676,0.,0.)
            link(xyz,seam.inputs[0])
            fold=node('VectorMath','Mirror the two halves',-1923,938)
            fold.operation='ABSOLUTE'
            link(seam.outputs[0],fold.inputs[0])
            across=node('VectorMath','Maple figuring',-1694,938)
            across.operation='DOT_PRODUCT'
            across.inputs[1].default_value=(.0,-.191,0.)if horizontal else(-.212,.0,.0)
            link(fold.outputs[0],across.inputs[0])
            angle=scaled(across.outputs['Value'],X if horizontal else Z,-1477,919)
            flame=node('VectorMath','Bookmatch',-1256,919)
            flame.operation='ADD'
            link(angle,flame.inputs[0])
            link(xyz,flame.inputs[1])
            freq=(79.33,6.734,13.146)if horizontal else(5.731,6.152,45.493)
            wood=scaled(flame.outputs[0],freq,-1393,449)
        else:
            wood=scaled(xyz,freq,-1393,449)
        flame=rib or back
        grain=noise(wood,-1178,439,'Flame'if flame else 'Growth lines',3.429,.372 if flame else .111)
        col=stain(grain,-917,462,'Tint in the grain',.633 if flame else .756,1.368 if flame else 1.248)
        micro=grain
        dist=.000081 if rib else .000036
        strength=.221
        if key in _VARNISH:
            rays=scaled(xyz,(12.781,28.37,31.148)if horizontal else
                        (21.6,24.1,9.16),-1384,76)
            flecks=noise(rays,-1179,69,'Hand rubbed oil varnish',4.613,.428)
            wear=levels(flecks,.683,1.338,-906,73,'Amber undercoat')
            col=multiply(col,wear,-546,438,.797)
            # Slow variation at the edges of the bouts without a UV seam
            # across the sound holes or a world-space change when instanced.
            shift=node('VectorMath','Centre of the bouts',-1386,-274)
            shift.operation='SUBTRACT'
            shift.inputs[1].default_value=(-.117,-.0595,.051)if horizontal else(-.025,.0,.486)
            link(xyz,shift.inputs[0])
            norm=scaled(shift.outputs[0],(5.39,8.593,1.117)if horizontal else
                        (4.211,.98,2.46),-1172,-288)
            l=node('VectorMath','Across the arch',-955,-293)
            l.operation='LENGTH';link(norm,l.inputs[0])
            perimeter=levels(l.outputs['Value'],1.29,.639,-726,-273,
                             'Darker edge stain',.296,1.038)
            col=multiply(col,perimeter,-268,321,.771)
            roughness=levels(flecks,rough+.074,rough-.078,-231,33,'Polished areas')
            link(roughness,b.inputs['Roughness'])
    else:
        textile=key in _CLOTH
        fine=938. if textile else 347. if key in _METALS else 791.
        vect=scaled(xyz,(fine,fine,fine),-1369,321)
        micro=noise(vect,-1101,320,'Nap'if textile else 'Wipe marks',2.66,.24)
        dist=.000234 if textile else .000017 if key in _METALS else .000154
        strength=.287 if textile else .127
        change=.246 if textile else .081 if key in _METALS else .18
        col=stain(micro,-781,353,'Finish variation',1.-change,1.+change)
        if key=='psBell':
            # Local projection approximately along the bell's final tangent.
            # This is continuous around and down the throat, with no hard
            # rings in a reflected light, even when instanced or rotated.
            axis=node('VectorMath','Bell axis',-1101,-246)
            axis.operation='DOT_PRODUCT'
            axis.inputs[1].default_value=(-.8316,-.3657,-.4181)
            link(xyz,axis.inputs[0])
            depth=levels(axis.outputs['Value'],.232,1.138,-794,-244,
                         'Depth of the throat',-.174,.032)
            col=multiply(col,depth,-236,331,.886)
        sole=levels(micro,rough+.056,rough-.047,-544,4,'Polish variation')
        link(sole,b.inputs['Roughness'])
    link(col,b.inputs['Base Color'])
    bump=node('Bump','Micro relief • m',413,-206)
    bump.inputs['Distance'].default_value=dist
    bump.inputs['Strength'].default_value=strength
    link(micro,bump.inputs['Height']);link(bump.outputs['Normal'],b.inputs['Normal'])

def apply_materials():
    import bpy,finishes
    for key in PALETTE:
        mat=bpy.data.materials.get(key)
        if not mat or not mat.node_tree or mat.get('Pit • instrument finish'):continue
        shader(key,mat,finishes.rgb)
        mat['Pit • instrument finish']=True

def make(k):
    name=NAMES[k]
    if any(key[0]==name for key in g.DATA):return
    with g.prototype(name):(violin,cello,horn,reeds)[k]()
    # Centre the *whole* assembly, including projecting handles and pegs.
    parts=[value[0] for key,value in g.DATA.items()if key[0]==name]
    for i in range(3):
        lo=min(min(v[i::3])for v in parts);hi=max(max(v[i::3])for v in parts)
        offset=lo if i==2 else .5*(hi+lo)
        for v in parts:
            for j in range(i,len(v),3):v[j]-=offset
def kits():
    for k in range(4):make(k)

