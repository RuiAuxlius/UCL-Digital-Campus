"""The inner dome in Flaxman Gallery. Primary evidence, not applied textures.

Survey of London monograph 19, University College London, fig. 39 (2024),
https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=88
(local comparison tests/gallery_detail87.jpg). The western painting and
both diagonal panes give the register of the small order against the
larger one. The red squares sit above the columns, not over each arch.
Burwell Architects, Oculus and Octagon Gallery, 2011–12, views 001 and 002
https://www.burwellarchitects.com/content-item/oculus-and-octagon-gallery-ucl
The view through the glass below the statue shows the tight red garland,
deep centre with three closely spaced rings and broad cream panels.
The lines across that photograph are the glass dais beneath the statue.
No bar crosses the plaster at the crown. The level view shows the
reflections, three fanlight rays, paired heavy frames, wire-thin cross
bars and the lights beside the columns. Cross-check before the intervention
https://victorianweb.org/art/architecture/london/98c.html (J. Banerjee).

High confidence on eight facets, alternating wide and narrow panels, two
rows of isolated red grounds and a close-set third ring. Four close-set
flowers per bay are inferred by aligning the visible red bands in those
three photos. Widths, curve, colour temperature, mirrors as silver backing
and foliage are interpretations. The closed centre represents the plaster
surface visible from the gallery. Its shallow dishing is inferred from
the shading. The brownish cast in 001 also reflects the lower gallery.
No change to the outer lantern, access, lower casts or upper library bridge.
"""
from gallery_common import g,O,Room,Y,tau,pi,sin,cos,hypot,T
from gallery_flaxman import R,WID,ZONE,tableaux
from gallery_ornament import ribbon,turning,patera,plant,capital

SPRING=14.736
RAD=5.692
RISE=4.341
BAY=pi/4
CELL=BAY*.25
BIG='Flaxman • foliate boss'
BUD='Flaxman • garland blossom'
FIELD='Flaxman • eighth of inner cupola'
SHAFT='Flaxman • upper order'
FRAME='Flaxman • semicircular sash'
KEY='Flaxman • scrolled key'
REVEAL='Flaxman • architrave'
DENTIL='Flaxman • impost'
# Comparison against the 490 x 367 Banerjee plate, 4+4 isolated centres
# and 20 close-set ones. At fixed shell radius and rise, a radial pinhole
# fit placed the flowers at u ≈ .20, .95, 1.06 rad. The later UCL view is
# shallower in the middle (≈ .91). Split the difference. The aperture
# sizes also use the visible 23 x 18, 12 x 12 and 10 x 10 px red squares.
A0=.088;A1=.312;A2=.872;A3=.992;A4=1.101
ANGLE0=-BAY*.5
SPRING_LIP=.562
CENTRE_EDGE=.499
SAG=.139

def normal(u):
    r=RISE*cos(u);z=RAD*sin(u);l=hypot(r,z)
    return r/l,z/l

def surface(a,u,d=0):
    nr,nz=normal(u);r=RAD*cos(u)-nr*d
    return r*cos(a),r*sin(a),SPRING+RISE*sin(u)-nz*d

def panel(a,b,lo,hi,n,k,style):
    # A ruled recess, not a decal adhered to the facing. Corners on both
    # sides share the same azimuth. Heights are angular, strokes are metric.
    du=.5*(lo+hi)
    rho=RAD*cos(du)
    arc=hypot(RISE*cos(du),RAD*sin(du))
    red=style in ('ruby','bud','seed')
    inset=style=='wide'
    scale=dict(ruby=1.532,bud=.998,seed=.855,wide=1.096,narrow=.851,
               long=.893,short=.774)[style]
    def rect(w):
        da=w*scale/rho;dv=w*scale/arc
        x=a+da;U=b-da;y=lo+dv;V=hi-dv
        assert x<U and y<V
        return x,U,y,V
    def boundary(w,d):
        x,X,y,V=rect(w)
        p=[(x+(X-x)*i/n,y)for i in range(n)]
        p.extend((X,y+(V-y)*i/k)for i in range(k))
        p.extend((X-(X-x)*i/n,V)for i in range(n))
        p.extend((x,V-(V-y)*i/k)for i in range(k))
        return [surface(u,v,d)for u,v in p]
    profile=[(.0,.07,'gcPutty'),(.05,.07,'gcPutty'),(.058,.079,'gcPearl'),
             (.073,.077,'gcMarl'),(.079,.044,'gcRim'),(.102,.019,'gcTorus'),
             (.114,.014,'gcMarl')]
    if inset:
        profile.extend([(.193,.014,'gcStucco'),(.21,.037,'gcPearl'),
                        (.232,.034,'gcPutty'),(.239,.013,'gcRim'),(.254,.0,'gcTorus')])
    if red:
        profile.extend([(.129,.02,'gcMarl'),(.135,.002,'gcSlot')])
    p=boundary(.0,.07)
    for w,d,m in profile[1:]:
        q=boundary(w,d)
        ribbon('Rebate',[p,q],m,True,True,False)
        p=q
    x,X,y,V=rect(w)
    ribbon('Vermilion ground' if red else 'Sunken plaster',
           [[surface(x+(X-x)*i/n,y+(V-y)*j/k,d) for i in range(n+1)]
              for j in range(k+1)],'gcCarmine' if red else 'gcStucco',reverse=True)

def lathe(section,material,steps=20,name='Crown'):
    # From the spring upwards, then inwards to the central disc.
    ribbon(name,[[ (r*cos(i*BAY/steps),r*sin(i*BAY/steps),z)
                 for i in range(steps+1)]for r,z in section],
           material,reverse=True,smooth=False)

def wedge():
    # Clockwise quarter-step register is shared by both rings of large roses.
    # Polynomial segmentation is denser in the broader central fields.
    h=CELL*.5
    with g.prototype(FIELD):
        for bottom,top,na,nu,face,band in (
             (A0,A1,3,5,'ruby','long'),(A1,A2,3,12,'narrow','wide'),
             (A2,A3,3,3,'bud','short')):
            panel(ANGLE0-h,ANGLE0+h,bottom,top,na,nu,face)
            panel(ANGLE0+h,ANGLE0+BAY-h,bottom,top,9,nu,band)
        for j in range(4):
            a=ANGLE0+j*CELL
            panel(a-h,a+h,A3,A4,3,3,'seed')
        # Twelve radial strips per bay align at the edge of the disc.
        # The seams between outer rings carry their own short return.
        def arc(u,delta):
            r,_,z=surface(0,u,.07)
            return r+delta,z
        def collar(profile,m):
            # All four rings start at the same angular offset as the panels.
            rows=[]
            for r,z in profile:
                rows.append([(r*cos(ANGLE0-h+k*BAY/12),r*sin(ANGLE0-h+k*BAY/12),z)
                              for k in range(13)])
            ribbon('Cavetto',rows,m,reverse=True,smooth=False)
        collar([(6.043,14.322),(5.93,14.333),(5.817,14.397),(5.71,14.43),
                (5.633,14.457),(5.61,14.477)],'gcMarl')
        collar([(5.61,14.477),(5.577,14.503),(5.569,14.531),(5.566,14.591),
                (5.65,14.613),(5.688,14.687),(5.705,14.751)],'gcPutty')
        collar([(5.705,14.751),(5.701,14.814),(5.679,14.834),(5.65,14.837)],'gcTorus')
        collar([(5.65,14.837),(5.618,14.846),(5.608,14.876),(5.672,14.928)],'gcSlot')
        collar([(5.672,14.928),(5.681,15.019),(5.639,15.061),arc(A0,0)],'gcMarl')
        r,z=arc(A4,0)
        collar([(r,z),(r-.084,z+.025),(r-.128,z+.052),
                (r-.139,z+.064),(r-.147,z+.092)],'gcPutty')
        collar([(r-.147,z+.092),(r-.154,z+.125),(r-.195,z+.144)],'gcRim')
        # Recessed reveal with concentric beads and a dark return between
        # the two innermost rolls. The lip meets the dished infill exactly.
        collar([(r-.195,z+.144),(r-.217,z+.175),(r-.226,z+.208),
                (r-.233,z+.256),(r-.264,z+.276)],'gcMarl')
        collar([(r-.264,z+.276),(r-.272,z+.302),(r-.294,z+.313)],'gcRim')
        collar([(r-.294,z+.313),(r-.313,z+.295),(r-.339,z+.301),
                (r-.352,z+.321),(r-.352,z+.355)],'gcPutty')
        collar([(r-.352,z+.355),(r-.364,z+.377),(r-.391,z+.384)],'gcTorus')
        collar([(r-.391,z+.384),(r-.419,z+.371),(r-.438,z+.377),
                (r-.451,z+.398),(r-.455,z+.437)],'gcMarl')
        collar([(r-.455,z+.437),(r-.461,z+.45),(r-.479,z+.454)],'gcRim')
        collar([(r-.479,z+.454),(r-.496,z+.445),(r-.522,z+.45),
                (r-.534,z+.462),(r-.55,z+.491),
                (r-SPRING_LIP,z+CENTRE_EDGE)],'gcPutty')
        # Pair of fine horizontal sunk beads at the foot of the dome.
        lathe([(5.692,14.415),(5.646,14.409),(5.613,14.43),
               (5.608,14.453),(5.647,14.476)],'gcPearl')
        lathe([(5.716,14.596),(5.587,14.59),(5.578,14.616),
               (5.59,14.64),(5.691,14.659)],'gcMarl')

def centre():
    """Shallow saucer centred on the gallery, continuous up to its pole.
    Keep the azimuth grid of the eight bays, including their half-bay
    offset. A circular cylinder with a flat cap can leave the two grids
    half a segment apart along the last step of the plaster moulding.
    """
    r,_,z=surface(0,A4,.07)
    lip=r-SPRING_LIP
    steps=96
    vs=[];faces=[]
    for j in range(12):
        ratio=1.-j/12.
        h=z+CENTRE_EDGE+SAG*(1.-ratio**2)
        for k in range(steps):
            a=ANGLE0-CELL*.5+k*tau/steps
            vs.append((lip*ratio*cos(a),Y+lip*ratio*sin(a),h))
            p=j*steps+k;q=j*steps+(k+1)%steps
            if j:faces.append((p-steps,p,q,q-steps))
    last=len(vs);vs.append((0.,Y,z+CENTRE_EDGE+SAG))
    for k in range(steps):
        a=last-steps+k;b=last-steps+(k+1)%steps
        faces.append((a,last,b))
    g.mesh('Deep centre',vs,faces,'gcSoffit',True)

def dome():
    g.group(ZONE+'Inner dome • recessed coffers and garland')
    patera(BIG,10,True,backing=True)
    patera(BUD,6,compact=True,backing=True)
    wedge()
    centre()
    # Octagon to circle. The outer edge is entirely inside the wall lining.
    for j in range(8):
        phi=j*BAY
        O.ins(FIELD,0,Y,0,phi)
        row=[];lining=[]
        for k in range(13):
            a=phi+ANGLE0-CELL*.5+k*BAY/12
            u=(a+ANGLE0)%BAY+ANGLE0
            row.append((R*cos(a)/cos(u),Y+R*sin(a)/cos(u),14.32))
            lining.append((6.043*cos(a),Y+6.043*sin(a),14.322))
        ribbon('Octagonal cove',[row,lining],'gcMarl',reverse=True)
        for name,u,n,radius,depth in (
            (BIG,.5*(A0+A1),1,.271,1.333),
            (BIG,.5*(A2+A3),1,.152,1.279),
            (BUD,.5*(A3+A4),4,.124,1.417)):
            nr,nz=normal(u)
            for k in range(n):
                a=phi+ANGLE0+k*CELL
                x,y,h=surface(a,u,.016)
                plant(name,(x,y+Y,h),nr,nz,a,radius,depth)
    # Existing exposure retained. Separate dome modelling light into a
    # grazing, cool patch and broad warm bounce to keep the projections legible.
    O.light('Flaxman | diffuse skylight',0,Y,18.475,183.,2.597,2.597,c=(.854,.905,1.))
    O.light('Flaxman | reflected east',.847,Y+3.891,14.545,107.,3.348,1.516,
            (-1.12,Y-.61,17.778),(.802,.878,1.))
    O.light('Flaxman | reflected west',-.837,Y-2.761,13.267,65.,3.291,1.98,
            (.239,Y+1.385,17.724),(1.,.858,.687))

CLEAR=1.044
HEAD=2.719
SILL=.085

def archivolt(f,title,rings,mat,k=36):
    rows=[]
    for r,y in rings:
        rows.append([f.p(r*cos(i*pi/k),y,HEAD+r*sin(i*pi/k))for i in range(k+1)])
    ribbon(title,rows,mat,reverse=False,smooth=False)
    for s in(-1,1):
        ribbon('Respond',[[f.p(s*r,y,z)for z in (SILL-.03,HEAD)]for r,y in rings],
               mat,reverse=s<0,smooth=False)

def window_kit():
    with g.prototype(SHAFT):
        O.b('Stylobate',0,0,.093,.728,.731,.177,'gcMarl',.007)
        O.b('Die',0,0,.175,.66,.657,.064,'gcPearl',.003)
        turning(O,'Spira',[(.318,.193),(.312,.225),(.276,.242),(.258,.277),
                           (.232,.296),(.22,.331),(.22,.345)],'gcTorus')
        O.tor('Torus',0,0,.26,.252,.031,'gcMarl')
        O.tor('Listel',0,0,.32,.225,.013,'gcPearl')
        turning(O,'Unfluted shaft',[(.221,.329),(.217,.452),(.213,1.221),
                 (.205,2.358),(.19,3.479),(.19,3.612)],'glRelief',24)
        O.tor('Astragal',0,0,3.541,.194,.014,'gcMarl')
        capital(O.at(z=3.604))
    with g.prototype(DENTIL):
        # The square block straddles two mitred cornice runs below the upper shaft.
        for z,w,h,m in ((-.292,.542,.231,'gcPutty'),(-.157,.604,.046,'gcMarl'),
                        (-.094,.647,.091,'gcPearl'),(-.038,.682,.029,'gcRim'),
                        (.012,.739,.072,'gcMarl'),(.049,.771,.026,'gcPearl')):
            O.b('Plinth',0,0,z,w,w,h,m,.004)
        # Downlights on the arris, represented by housings and a small warm lens.
        for s in (-1,1):
            t=O.at(s*.403,-.138,s*pi/7.68,.107)
            t.b('Base',0,0,-.034,.109,.112,.056,'glGalvanized',.004)
            t.rod('Yoke',(0,0,-.012),(0,-.072,.036),.017,'glInk',8)
            t.rod('Spot',(0,-.02,.083),(0,-.112,.104),.058,'glGalvanized',12)
            t.rod('Rim',(0,-.11,.104),(0,-.129,.109),.062,'gcBrass',12)
            t.rod('Lens',(0,-.13,.109),(0,-.132,.11),.048,'glStrip',12)
    with g.prototype(KEY):
        # Leaf scroll with a pinched middle and a rolled foot on the arch crown.
        spans=[(.097,.012,-.132),(.083,.042,-.162),(.079,.123,-.204),
               (.114,.184,-.262),(.121,.215,-.267),(.112,.245,-.208)]
        ribbon('Cyma',[[(-w,y,z),(w,y,z)] for w,z,y in spans],
               'gcMarl',smooth=True)
        O.shape('Wedge',[(.092,.0),(.079,.11),(.116,.24),(-.116,.24),
                         (-.079,.11),(-.092,0)],-.132,-.068,'gcPutty')
        for side in (-1,1):
            for u in(.25,.82):
                O.path('Keystone rib',[(side*u*w,y,z)for w,z,y in spans],.009,'gcPearl',5)
        O.rod('Rolled foot',(-.104,-.149,.026),(.104,-.149,.026),.039,'gcTorus',12)
        O.rod('Volute',(-.13,-.232,.211),(.13,-.232,.211),.052,'gcMarl',14)
        O.b('Block',0,-.134,.263,.233,.267,.05,'gcPearl',.003)
    with g.prototype(REVEAL):
        r=CLEAR
        # The arched linings are sculpted out of the wall. At the jamb a
        # succession of narrow fillets separates wall, reveal and timber.
        for pair,mat in (
            (((r+.224,-.121),(r+.218,-.133),(r+.196,-.135)),'gcRim'),
            (((r+.196,-.135),(r+.186,-.152),(r+.164,-.159)),'gcPearl'),
            (((r+.164,-.159),(r+.131,-.15),(r+.075,-.098),
              (r+.06,-.064),(r+.047,-.037)),'gcMarl'),
            (((r+.047,-.037),(r+.041,-.008),(r+.004,.015),
              (r+.004,.073),(r+.233,.13)),'gcTorus')):
            archivolt(O,'Moulded archivolt',pair,mat)
        O.b('Plaster sill',0,-.084,.073,2.648,.337,.092,'gcMarl',.007)
        O.b('Window board',0,-.101,.115,2.391,.368,.039,'gcPearl',.004)
    with g.prototype(FRAME):
        r=CLEAR
        h=HEAD-SILL
        archivolt(O,'Outer frame',((r+.05,.033),(r+.035,-.054),(r,-.068),
                  (r-.035,-.046),(r-.035,.062)),'gcPearl')
        archivolt(O,'Inner glazing bead',((r-.032,-.06),(r-.047,-.064),
                   (r-.055,-.052),(r-.055,.039)),'gcMarl',32)
        archivolt(O,'Inner fanlight',((.571,.027),(.565,-.091),(.548,-.092),
                   (.532,-.107),(.467,-.107),(.449,-.088),(.442,.022)),'gcPutty')
        O.b('Transom',0,-.067,HEAD,2*r,.133,.078,'gcPearl',.004)
        O.b('Transom fillet',0,-.135,HEAD+.023,2*r,.024,.029,'gcMarl',.002)
        O.b('Central glazing bar',0,-.033,SILL+.5*h,.019,.034,h,'gcMarl')
        for i in range(1,4):
            O.b('Horizontal glazing bar',0,-.043,SILL+i*h*.25,
                2*r-.087,.037,.021,'gcMarl')
        for j in range(1,4):
            a=j*pi*.25
            O.tilt('Ray',(.543*cos(a),HEAD+.543*sin(a)),
                   (cos(a),HEAD+sin(a)),-.047,.037,.027,'gcMarl')

def high():
    g.group(ZONE+'Drum • pilasters, reflecting lights and springing')
    window_kit()
    for i in range(8):
        a=i*BAY
        q=Room(-R*sin(a),Y+R*cos(a),a,10.313)
        op=CLEAR+.212
        for s in(-1,1):
            q.slab('Drum wall',*sorted((s*op,s*(WID/2+.042))),
                   -.121,.122,-.027,4.086,'glPutty')
        p=[(-op,4.11),(op,4.11)]+[(op*cos(k*pi/36),HEAD+op*sin(k*pi/36))for k in range(37)]
        q.shape('Spandrel',p,-.121,.122,'glPutty')
        q.ins(REVEAL,0,0)
        q.ins(KEY,0,-.071,HEAD+CLEAR+.067)
        if i==4:
            # Preserve the small geometric painting at the end of the room.
            q.shape('Wall behind painting',[(-op,.015),(op,.015)]+p[2:],-.03,.13,'glWalnut')
            tableaux(q.at(0,-.119),i)
            q.path('Framed reveal',[(.921*cos(j*pi/24),-.288,2.475+.953*sin(j*pi/24))
                                    for j in range(25)],.048,'glWalnut',8)
            q.light('Flaxman | lunette',0,-1.448,3.472,31.,1.619,.729,(0,-.379,1.446))
        else:
            q.ins(FRAME,0,0)
            a_top=[(CLEAR*cos(i*pi/36),HEAD+CLEAR*sin(i*pi/36))for i in range(37)]
            if i%2:
                q.shape('Silvered glass',[(-CLEAR,SILL),(CLEAR,SILL)]+a_top,
                        .019,.047,'gcMirror')
            else:
                # The east opening faces a real upper-library circulation route.
                # The clear lower lights stay open optically from *both* sides.
                q.b('Clerestory lights',0,.041,(SILL+HEAD)*.5,CLEAR*2,.015,HEAD-SILL,
                    'clearPane' if i==0 else 'glLit')
                q.shape('Light above the bridge',a_top,.031,.044,'gcSky')
                q.light('Flaxman | high window',0,-.596,2.208,154. if i else 51.,
                        1.521,3.024,(0,-6.102,-2.854),(.77,.896,1.))
        q.b('Dentil shadow',0,-.44,-.17,WID,.087,.159,'gcRim')
        for k in range(25):
            q.b('Dentil',(k-12)*.162,-.483,-.155,.083,.139,.137,'gcPearl',.002)
        for z,y,d,h,m in ((-.281,-.441,.11,.043,'gcMarl'),
                          (-.231,-.467,.098,.028,'gcPearl'),
                          (-.072,-.436,.222,.045,'gcPutty'),
                          (-.036,-.45,.231,.024,'gcRim'),
                          (.004,-.357,.449,.069,'gcPearl'),
                          (.044,-.333,.401,.029,'gcMarl')):
            q.b('Bed mould',0,y,z,WID-.184,d,h,m,.003)
        x=6.139*sin(pi/8)
        y=6.139*cos(pi/8)-R
        q.ins(SHAFT,x,y,0,-pi/8)
        q.ins(DENTIL,x,y,0,-pi/8)
