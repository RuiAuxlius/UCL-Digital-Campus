"""The public sequence at 20 Bedford Way at the time of the spring 2025 survey."""
from ioe14_parts import *
import ioe14_stair as stair

def windows(l,r,y,z,h,N,back=False,upper=False):
    s=-1 if back else 1
    pitch=(r-l)/N
    m='DarkBronze'
    b((l+r)/2,y,z+.062,r-l,.139,.119,m,'Lower drainage channel')
    b((l+r)/2,y,z+h-.047,r-l,.133,.094,m,'Glazing track')
    if upper and h>1.:
        b((l+r)/2,y,z+.283,r-l,.115,.566,'Bronze','Thermal spandrel')
        b((l+r)/2,y,z+.566,r-l,.167,.066,'Cap','Pressed sill')
    for i in range(N+1):
        x=l+i*pitch
        b(x,y,z+h*.5,.052,.119,h,'Black','Bronze jambs')
        b(x,y+s*.061,z+h*.5,.027,.028,h,'Cap','Cover strip')
    for j in range(N):
        x=l+(j+.5)*pitch
        end=.57 if upper and h>1. else .117
        b(x,y,z+(h-.095+end)*.5,pitch-.052,.021,h-.095-end,'Clear','Laminated glazing')
        if upper:
            if h>1. and j%9 in (4,5,6):
                for i in range(13+(j%3)*4):
                    b(x,y-s*.103,z+h-.143-i*.047,pitch-.112,.046,.017,'Sheet','Venetian blind',rot=(s*.51,0,0))
        else:
            b(x,y,z+1.023,pitch-.033,.127,.057,m,'Lower transom')
            if (back and 359<x<374) or (not back and 375<x<388):
                for t in (.967,1.452):
                    for i in range(max(1,round(pitch/.177))):
                        X=x+pitch*((i+.5)/max(1,round(pitch/.177))-.5)
                        b(X,y+s*.012,z+t,.048,.005,.119,'Paper' if i%2 else 'Alloy','Manifestation strips')
    if h<1.:return
    b((l+r)*.5,y,z+2.221 if upper else z+h-.507,r-l,.123,.048,m,'Top lights')
def cylinder_pair():
    layer('01 • Bedford Way / paired automatic doors')
    l,r=377.954,385.648
    windows(354.692,l,233.39,L3,3.426,16)
    windows(r,390.86,233.39,L3,3.426,4)
    windows(354.692,390.86,233.418,L4,3.519,29,upper=True)
    span(354.699,390.849,233.198,233.496,3.489,3.934,'Cast','Cast downstand',.008)
    for s in (-1,1):
        x=X0+s*3.82
        b(x,234.63,1.547,.018,2.479,2.897,'BlueGlass','Clear side return')
        for Y in (233.411,235.83):
            b(x,Y,1.541,.069,.081,2.894,'Black','Frameless junction')
        b(x,234.648,.134,.094,2.472,.079,'Graphite','Drain shoe')
        b(x-s*.077,235.823,1.55,.094,.065,2.885,'Bronze','Return edge')
        windows(min(x,X0+s*2.425),max(x,X0+s*2.425),235.814,.093,2.887,1)
    # Flat double steel band and 21 slats visible beyond the two drums.
    b(X0,235.001,3.217,7.866,3.624,.433,'DarkBronze','Folded canopy',.018)
    for i in range(3):
        x=X0+(i-1)*2.625
        b(x,236.821,3.252,2.618,.033,.426,('Cap','Bronze','Cap')[i],'Powder coat front',.005)
    b(X0,236.831,3.014,7.865,.048,.051,'Graphite','Folded drip')
    b(X0,236.823,3.484,7.883,.043,.034,'Alloy','Weathering strip')
    b(X0,234.993,2.988,7.842,3.59,.037,'Black','Dark entrance soffit')
    for j in range(25):
        b(X0,233.227+j*.146,2.962,7.78,.121,.024,'Graphite','Pressed metal slats')
    span(l,r,233.444,236.812,.062,.095,'Carpet','Recess entrance mat')
    b(X0,235.682,1.523,.151,.831,2.849,'Black','Paired automatic transoms')
    for j,x in enumerate((380.566,383.036)):
        y=235.414
        c(x,y,.092,1.248,.029,'Graphite','Curved shoe',44)
        c(x,y,.109,1.19,.009,'Coal','Recessed floor disc',44)
        c(x,y,2.899,1.228,.106,'Black','Automatic head',44)
        c(x,y,2.834,1.198,.025,'Bronze','Transom drum',44)
        for a in (-2.53,-1.58,-.607,.607,1.58,2.53):
            dotlight(x+cos(a)*.816,y+sin(a)*.816,2.819,.039)
        for a in (0,pi):
            for R,q,z,Z,m,k in [(1.209,.92,.111,2.824,'BlueGlass',15),
                                (1.217,.92,.111,.157,'Black',15),(1.214,.92,2.76,2.823,'Black',15),
                                (1.163,.814,.115,2.806,'Clear',12),
                                (1.17,.821,.112,.161,'Graphite',12)]:
                bent(x,y,R,a-q,a+q,.018 if 'Glass' in m or m=='Clear' else .042,z,Z,m,'Bent sliding panel',k)
            for q in (-.92,0,.92):
                b(x+1.191*cos(a+q),y+1.191*sin(a+q),1.471,.072,.039,2.711,
                  'Lacquer','Radiused stile',.003,a+q)
            for i in range(13):
                v=a+(i-6)*.143
                for h in (1.05,1.538):
                    b(x+1.211*cos(v),y+1.211*sin(v),h,.006,.063,.117,
                      'Paper' if i%2 else 'LightSteel','Glass markings',rot=v)
    for x in (X0-2.627,X0,X0+2.627):
        b(x,234.701,1.48,.163,.93,2.814,'Graphite','Pivot cabinet',.024)
    for x in (375.773,387.544):
        ucl(x,233.409,1.578,1.174,'BlackInk')
        letter(x,233.412,1.067,'Institute of Education',.141,'Paper',lim=1.512)
    # Street thresholds are three millimetres above the retained pavement.
    span(354.69,390.884,233.407,239.018,-.072,.069,'Recess','Stone bed')
    for i in range(39):
        for j in range(8):
            x=354.697+(i+.5)*.928
            y=233.769+j*.699
            if 378.<x<385.7 and y<236.77: continue
            b(x,y,.0795,.922,.693,.031,('Flag','Flag','Flag3','Flag2','Flag','Pale')[(19*i+j*j*7)%6],'Sawn flags')
    # Carry the sawn paving beyond the original curb to meet the approach.
    # Five London plane tree centres are retained from the projected OSM survey.
    pits=[]
    for xx,yy in ((356.883,242.054),(365.353,242.744),(375.712,241.483),
                  (382.771,241.289),(389.761,242.788)):
        a,d=xx-.703,xx+.703
        f,t=yy-.668,min(242.946,yy+.668)
        pits.append((a,d,f,t))
        span(a,d,f,t,.067,.079,'Mute','Tree-pit gravel')
        for u in (a,d):
            b(u,(f+t)*.5,.084,.031,t-f,.021,'Iron','Galvanized edging')
        for v in (f,t):
            b(xx,v,.084,d-a,.031,.021,'Iron','Tree-pit angle')
        for i in range(11):
            A=i*2.41;rr=.442+.116*cos(i*1.43)
            u=xx+rr*cos(A);v=yy+rr*sin(A)
            if f+.064<v<t-.064:
                orb(u,v,.079,(.051,.047,.016),('Pewter','Recess','Mute')[i%3],'Pebbles',6,4)
    span(354.69,390.885,239.018,242.955,-.072,.069,'Recess','Stone bed')
    for i in range(39):
        for j in range(6):
            x=354.697+(i+.5)*.928
            y=239.012+(j+.5)*.657
            pieces=[(x-.461,x+.461,y-.3255,y+.3255)]
            for a,d,f,t in pits:
                if abs(x-(a+d)*.5)>1.2:continue
                result=[]
                for u,v,p,q in pieces:
                    if u>=d or v<=a or p>=t or q<=f:
                        result.append((u,v,p,q))
                    else:
                        result.extend(((u,a,p,q),(d,v,p,q),(max(u,a),min(v,d),p,f),
                                       (max(u,a),min(v,d),t,q)))
                pieces=[cell for cell in result if cell[1]-cell[0]>.003 and cell[3]-cell[2]>.003]
            for u,v,p,q in pieces:
                span(u,v,p,q,.069,.095,('Flag','Flag','Flag3','Flag2','Flag','Pale')[(i*17+j*j*11)%6],'Sawn flags')
    for x in (379.409,383.554):
        b(x,237.554,.098,.412,.299,.009,'Iron','Recessed grille')
        for k in range(17):
            b(x+(k-8)*.022,237.554,.104,.014,.273,.005,'Shadow','Drain slots')

def rear():
    layer('02 • Thornhaugh Street / rear threshold')
    l,r=361.353,368.619
    windows(354.575,l,209.04,L4,3.619,5,True)
    windows(r,390.63,209.04,L4,3.619,17,True)
    # Retain both wheelchair-accessible door alignments in the project grid.
    for a,d in ((l,363.678),(366.227,r)):
        windows(a,d,209.059,L4,2.816,2,True)
    windows(l,r,209.045,L4+2.816,.796,5,True,True)
    b(364.986,209.029,L4+2.748,7.314,.298,.256,'Bronze','Automatic lintel')
    for sign in (-1,1):
        x=364.95+sign*1.251
        b(x,209.023,L4+1.373,.112,.196,2.754,'Bronze','Sliding jambs')
        b(x+sign*.56,209.171,L4+1.319,1.076,.019,2.617,'Clear','Open slider')
        b(x+sign*1.072,209.163,L4+1.31,.043,.042,2.617,'Sill','Brush seal')
    b(372.61,209.056,8.776,36.106,.516,2.553,'Cast','Cantilever concrete visor',.018)
    b(372.61,208.868,7.513,36.106,.32,.038,'Recess','Soffit shadow')
    for i in range(31):
        x=354.62+i*1.2
        b(x,208.793,8.776,.011,.012,2.535,'Tie','Form joint')
        for z in (7.829,9.636):rod((x+.148,208.781,z),(x+.148,208.803,z),.016,'Tie','Form plug',8)
    b(372.61,208.791,8.724,36.106,.013,.019,'Tie','Lift seam')
    b(372.61,208.791,9.944,36.106,.014,.081,'Tie','Runoff')
    ucl(367.807,208.784,8.751,2.064,'Indigo',(0,-1))
    letter(370.016,208.779,8.73,'IOE',.729,'Indigo',(0,-1),.027)
    letter(370.28,208.779,8.339,'Faculty of Education and Society',.124,'Indigo',(0,-1),.012)
    for a,d in ((354.695,361.299),(368.665,390.531)):
        for z in (.774,1.272):
            b((a+d)*.5,209.003,L4+z,d-a,.079,.045,'DarkBronze','Rear band')
    for x in (359.392,373.147):
        b(x,208.348,L4+.294,2.039,.633,.594,'End','Raised planter',.017)
        for i in range(4):
            b(x,208.015,L4+.103+.128*i,2.07,.055,.117,'Oak','Planter boards',.004)
        for i in range(22):
            orb(x+.919*sin(i*11.527),208.307+.194*cos(i*2.5),L4+.632+.095*sin(i),(.13,.109,.138),('Ivy','Moss','Sage')[i%3],'Clipped evergreen',7,4)

def turnstiles(centres,y,z,sgn):
    # A wider lane at each accessible entrance. Blades drawn in their open pose.
    # The walk-through path traverses only the clear opening.
    for i,x in enumerate(centres):
        for s in (-1,1):
            a=y+s*.534
            b(x,a,z+.511,.174,.224,.998,'Graphite','Reader housing',.023)
            b(x,a,z+1.013,.179,.235,.048,'Black','Sensor cap',.012)
            b(x,a+s*.112,z+.893,.128,.007,.053,'Black','Arrow window')
            for j in (-1,1):
                for t in (-1,1):
                    b(x+j*.025,a+s*.119,z+.893+t*.011,.008,.008,.032,'Green','Entry chevrons',rot=(0,-sgn*t*.78,0))
            if (i+1)%3==0:
                b(x,a+s*.119,z+.707,.115,.012,.109,'BlackInk','Contactless tile')
                b(x,a+s*.125,z+.714,.056,.009,.035,'Paper','Card mark',rot=(0,.28,0))
        b(x,y,z+1.009,.168,1.071,.062,'Black','Satin black rail',.012)
        b(x,y,z+.08,.158,1.073,.106,'Black','Continuous plinth')
        b(x,y,z+.559,.015,.976,.887,'BlueGlass','Side screen')
        for s in (-1,1):
            j=y+s*.389
            b(x+s*.082,j,z+.743,.014,.519,1.189,'Clear','Open gate leaf')
            b(x+s*.082,j-s*.252,z+.742,.024,.023,1.195,'Alloy','Rounded glass edge')
            for p in (-.175,0,.175):
                b(x+s*.092,j+p,z+1.166,.007,.053,.162,'Paper','White manifestation mark')
            c(x+s*.068,j-s*.218,z+.166,.035,.181,'Lacquer','Glass pivot',12)
def mat(x,y,z,w,d):
    b(x,y,z+.005,w,d,.013,'Coal','Recess mat')
    for i in range(round(d/.039)):
        b(x,y-d*.5+(i+.5)*.039,z+.013,w-.015,.014,.005,'Stripe','Ribbed matting')
    for s in (-1,1):
        b(x,y+s*d*.5,z+.009,w,.026,.014,'Steel','Mat channel')
        b(x+s*w*.5,y,z+.009,.025,d,.014,'Steel','Mat channel')
def equipment():
    layer('03 • Security lanes / readers and gate leaves')
    mat(381.369,232.049,L3,7.264,2.688)
    mat(364.842,209.963,L4,6.532,1.847)
    turnstiles([377.86,378.58,379.30,380.038,381.094,381.825,382.557,383.515,384.718],230.858,L3+.012,1)
    turnstiles([361.792,362.598,363.413,364.339,365.617,366.475,367.279,368.047],210.492,L4+.013,-1)
    for x,y,z in ((377.893,231.994,L3),(361.803,209.742,L4),(368.053,209.74,L4)):
        b(x,y,z+.714,.023,1.238,1.41,'BlueGlass','Side panel')
        b(x,y,z+1.421,.038,1.239,.026,'Steel','Polished edge')
        for k in (-1,1):
            b(x,y+k*.589,z+.71,.047,.047,1.411,'Graphite','Glass post')

def herringbone(l,r,f,t):
    # Individual clay pavers. Clip only the perimeter ones to each adjoining
    # slab. Each top is 2.6mm proud of the structural grout plane.
    a=.108; o=.0029
    centsq=a/math.sqrt(2.)
    mats=('Paver','Paver','Russet','Paver','Quarry','Paver','Quarry','Paver','Paver','Russet')
    def crop(poly,axis,s,boundary):
        new=[]
        for q,p in zip(poly[-1:]+poly[:-1],poly):
            xi=(p[axis]-boundary)*s;xo=(q[axis]-boundary)*s
            if xi*xo<0:
                u=xo/(xo-xi)
                new.append(tuple(i+(j-i)*u for i,j in zip(q,p)))
            if xi>=0:new.append(p)
        return new
    z=L4+.0006
    for iy in range(int((f-209.04)/centsq)-4,int((t-209.04)/centsq)+2):
        for ix in range(int((l-354.7)/centsq)-3,int((r-354.7)/centsq)+4):
            if (ix-iy)%2 or ix%4 not in (0,3):continue
            dx,dy=((2*a,a) if ix%4==0 else (a,2*a))
            x=354.7+ix*centsq;y=209.04+iy*centsq
            poly=[(x+(h-k)/sqrt(2),y+(h+k)/sqrt(2))for h,k in
                  ((o,o),(dx-o,o),(dx-o,dy-o),(o,dy-o))]
            if x<l+.165 or x>r-.165 or y<f or y>t-.25:
                for axis,s,boundary in ((0,1,l),(0,-1,r),(1,1,f),(1,-1,t)):
                    if not poly:break
                    poly=crop(poly,axis,s,boundary)
            if len(poly)<3 or abs(sum(x1*y2-x2*y1 for (x1,y1),(x2,y2)in zip(poly,poly[1:]+poly[:1])))<.000015:continue
            g.mesh('Herringbone laid quarry', [xyz0(u,v,z)for u,v in poly],
                   [tuple(range(len(poly)))],'io14'+mats[(ix*iy+13*ix+71*iy+ix*ix*11)%len(mats)])
def shell(split=False):
    layer('04 • Split levels / structural deck and bridges')
    # The floor under the opening is intentionally absent on both superposed
    # levels. All dimensions agree with retain14's 13.70 x 7.58 m ground cut.
    for l,r,f,t in [(354.70,377.02,209.036,233.407),(377.02,390.72,209.036,215.04),
                    (377.02,390.72,227.05 if split else 219.76,233.407),(390.72,390.85,209.036,233.407)]:
        span(l,r,f,t,L3-.272,L3,'Terrazzo','Bedford terrazzo')
        for i in range(1,round((r-l)/1.65)):
            x=l+(r-l)*i/round((r-l)/1.65)
            b(x,(f+t)*.5,L3,.007,t-f,.002,'Chip2','Thin brass trim')
        for i in range(1,round((t-f)/1.65)):
            y=f+(t-f)*i/round((t-f)/1.65)
            b((l+r)*.5,y,L3,r-l,.007,.0018,'Chip2','Lift joint')
    # Room side beyond the reception stair continues as a raised west gallery.
    span(354.60,390.80,208.997,209.182,-.14,3.738,'Cast','Terrace plinth')
    span(354.62,354.815,209.056,215.28,-.14,3.629,'Chalk','Library lower return')
    span(390.63,390.824,209.028,215.246,-.14,7.62,'Chalk','Plant wall')
    span(351.608,354.55,208.989,209.206,3.628,7.58,'Cast','West jamb')
    span(351.604,351.787,209.071,210.181,3.631,7.575,'Cast','Portal nib')
    # A cut-out exposes the double-height stair approach beyond the security line.
    deck=[(351.672,354.7,209.036,215.08),(354.7,377.02,209.036,233.407),
          (377.02,390.85,209.036,215.04),(377.02,380.034,219.76,222.62),
          (377.02,390.85,222.62,233.407)]
    for l,r,f,t in deck:
        span(l,r,f,t,L4-.328,L4-.111,'Cast','Upper concourse')
        span(l,r,f,t,L4-.111,L4-.002,'Grout' if f<222.62 else 'Rubber','Floor bed')
        span(l,r,f,t,L4-.548,L4-.327,'Chalk','White suspended soffit')
        if f<222.62:herringbone(l,r,f,min(222.62,t))
        if t>222.62:span(l,r,222.62,t,L4-.006,L4,'Rubber','Study floor')
    # The end of the U opens over the full-height internal bay.
    span(390.71,390.85,215.04,222.62,3.597,L4,'Chalk','Edge to core')
    # Skylight wells are boxed recesses with a blue luminous top rather than
    # cutting through the office floors. Positions follow the surveyed stair.
    span(351.64,390.84,209.036,215.039,7.476,7.724,'Cast','Terrace soffit')
    span(354.68,390.85,215.039,233.432,7.476,7.733,'Cast','Office soffit')
    for a,d,y1,y2 in ((351.64,390.84,209.036,215.039),(354.68,390.85,215.039,233.432)):
        span(a,d,y1,y2,7.317,7.483,'Chalk','Lime plaster ceiling')
    for z in (3.356,7.314):
        for x in (356.429,359.666,362.909,366.206,369.45,372.698,375.958,379.204,382.458,385.732,388.868):
            for y in (212.001,214.364,217.258,220.681,223.726,226.933,230.16):
                if z<4 and 377<x<390.75 and 215.05<y<222.60:continue
                if z>7 and 377.2<x<390 and 215<y<221:continue
                if z>7 and x<374.1 and y>225.:continue
                if z<4 and x>378.9 and y>226.8:continue
                dotlight(x,y,z,.242 if y<223.1 else .197)
    for z in (3.349,7.291):
        baffle(381.9,231.515,z,13.242,3.623,True)
    baffle(371.093,210.123,7.304,36.94,2.103,True)
    baffle(383.881,213.641,7.308,13.429,1.384,True)
    for i in range(5):
        x=378.637+2.568*i
        b(x,216.877,7.269,1.831,1.387,.109,'White','Deep rectangular reveal',.01)
        b(x,216.877,7.209,1.776,1.335,.022,'Wash','Blue sky lightwell')
        for y in (215.631,218.352,220.83):dotlight(x,y,7.31,.258)
    # Retained cafe, entries, door axes and stairs all sit clear of this grid.
    for x in (358.092,363.081,368.194,372.307,376.396):
        for y in (218.905,224.094):
            b(x,y,3.722,.508,.621,7.479,'Cast','Cast rectangular column',.008)
            for z in (.268,2.733,3.886,6.426):
                b(x,y,z,.511,.624,.012,'Tie','Pour line')
    for x in (381.645,386.291):
        b(x,224.89,5.632,.486,.584,3.566,'PaleCast','Upper pier',.008)
    for x in (357.34,361.255,365.092,369.110,373.084):
        for y in (226.868,230.862):
            c(x,y,7.136,.836,.062,'White','Acoustic sail',30)
            c(x,y,7.176,.111,.214,'Alloy','Ceiling support')
            c(x+.91,y+.184,6.988,.287,.083,'Opal','Floating roundels',24)
            c(x+.91,y+.184,7.15,.006,.32,'Steel','Support',7)

def desk(x,y,z,L,sgn=1):
    # Return of stepped counter, lower wheelchair surface on the public approach.
    b(x,y,z+.036,.801,L,.072,'Black','Plinth')
    b(x,y,z+.429,.849,L,.759,'Graphite','Desk rake',.005)
    N=max(2,round(L/.662))
    for i in range(N):
        b(x-sgn*.436,y+(i+.5)*L/N-L/2,z+.439,.031,L/N-.007,.704,'Black','Matte lacquer panels',.004)
    b(x,y,z+.834,.926,L+.045,.055,'Oak','Oak desk top',.007)
    y0=y-sgn*.19*L
    b(x-sgn*.26,y0,z+1.0,.39,.631*L,.286,'Oak','Enquiry ledge',.006)
    b(x-sgn*.26,y0,z+1.159,.428,.644*L,.038,'Ash','Solid return edge',.005)
    for side in (-1,1):
        l=1.513 if side<0 else .994
        u=x+sgn*(.418+l*.5)
        v=y+side*sgn*(L*.5-.368)
        b(u,v,z+.428,l,.712,.81,'Black','Desk return')
        b(u,v,z+.835,l+.021,.778,.054,'Oak','Return top',.004)
        if side<0:
            b(u-sgn*.518,v-.169*sgn,z+.998,.802,.352,.30,'Oak','Raised corner',.004)
            b(u-sgn*.516,v-.169*sgn,z+1.159,.819,.381,.039,'Ash','Ledge cap',.004)
    for i in (-1,1):
        v=y+i*.468
        b(x+sgn*.224,v,z+.877,.193,.298,.023,'Black','Screen foot')
        b(x+sgn*.169,v,z+1.057,.037,.077,.348,'Steel','Screen support')
        b(x+sgn*.136,v,z+1.246,.041,.539,.335,'Black','Monitor housing',.007)
        b(x+sgn*.16,v,z+1.249,.012,.512,.316,'Slate','Terminal display')
        b(x+sgn*.296,v,z+.874,.144,.398,.017,'Graphite','Keyboard')
        for j in range(5):
            b(x+sgn*(.242+.025*j),v,z+.887,.017,.382,.009,'Black','Key rows')
        u=x+sgn*1.140
        c(u,v,z+.308,.039,.543,'Graphite','Swivel column',12)
        b(u,v,z+.502,.469,.531,.107,'Coal','Desk seat',.024)
        b(u+sgn*.187,v,z+.758,.059,.528,.514,'Coal','Office chair back',.012)
        for j in range(5):
            a=j*tau/5
            rod((u,v,z+.193),(u+cos(a)*.263,v+sin(a)*.263,z+.082),.02,'Steel','Chair base',6)
            orb(u+cos(a)*.263,v+sin(a)*.263,z+.048,.041,'Black','Castor',7,5)
    # Additional forms and leaflets, at original object scale.
    for k in range(3):
        b(x,y+sgn*(L*.32+k*.014),z+.871+.006*k,.284,.205,.005,'Paper','Visitor registration sheets',rot=.043*k)
    b(x,y+sgn*L*.33,z+.895,.136,.012,.011,'Blue','Pen',rot=.23)
    b(x+sgn*.068,y-sgn*(L*.376),z+1.018,.034,.249,.312,'Graphite','Information stand',.006)
    b(x+sgn*.045,y-sgn*(L*.376),z+1.041,.015,.201,.241,'Paper','Visitor leaflet')
def welcome(split=False):
    layer('07 • Reception / joinery and fittings')
    desk(385.263,230.162,L3,5.84,1)
    desk(361.262,210.284,L4,2.266,-1)
    for x,y in ((386.16,228.931),(385.972,230.134),(386.247,231.372)):
        c(x,y,3.032,.005,.581,'Steel','Pendant wire',6)
        orb(x,y,2.668,(.163,.163,.168),'Polish','Chrome pendant',24,12)
        c(x,y,2.533,.097,.037,'Lamp','Reflector lamp',20)
    # Brushed concrete supports and level sign as seen beside the gates.
    if not split:b(378.471,225.93,3.708,.557,.61,7.418,'Cast','Lift landing pier',.009)
    for z,level in ((L3,'3'),(L4,'4')):
        directory(380.416 if split else 378.471,226.518 if split else 226.246,z+1.501,level,(0,1),'20 Bedford Way')
    # The small orange and cognac seating bay along the glazed wall.
    span(390.40,390.62,226.84,233.35,L3,3.358,'Chalk','Waiting area')
    b(389.878,230.235,.344,.836,2.291,.234,'Leather','Leather sofa frame',.047)
    for side in (-1,1):
        b(389.822,230.235+side*.487,.525,.71,.963,.155,'Saddle','Leather cushion',.056)
        b(390.128,230.235+side*.485,.742,.181,.951,.454,'Leather','Seat back',.042)
        b(389.883,230.235+side*1.095,.571,.793,.266,.355,'Leather','Arm roll',.051)
        b(388.801,230.235+side*.428,.439,.768,.849,.128,'Cocoa' if side<0 else 'Oat','Low ottoman',.023)
        for t in (-1,1):
            c(388.801+t*.318,230.235+side*.737,.263,.027,.362,'Oak','Ottoman leg',10)
            c(389.879+t*.311,230.235+side*1.01,.178,.024,.226,'Steel','Sofa foot',9)
        lounge(389.481,230.235+side*1.923,L3,side)
    wallface(390.391,230.235,2.012,2.072,1.118,.053,'Black','Lobby display',(-1,0))
    wallface(390.336,230.235,2.012,2.022,1.073,.014,'Blue','Exhibition panel',(-1,0))
    wallface(390.315,230.599,2.323,1.288,.336,.008,'Mustard','Anniversary ribbon',(-1,0))
    letter(390.296,230.604,2.263,'1975',.19,'Ink',(-1,0))
    letter(390.296,230.402,1.897,'IOE at 20 Bedford Way',.111,'Paper',(-1,0))
    for i in range(9):
        wallface(390.302,230.979-i*.187,1.49+.025*i,.181,.13+.052*i,.007,'Indigo','Stepped emblem',(-1,0))
def lounge(x,y,z,s):
    for i in (-1,1):
        for j in (-1,1):
            rod((x+i*.287,y+j*.232,z+.026),(x+i*.198,y+j*.17,z+.433),.018,'Oak','Splayed ash leg',10,.025)
    b(x,y,z+.424,.542,.491,.125,'Cocoa' if s<0 else 'Leather','Lounge upholstery',.034)
    for i in range(10):
        a=-1.208+i*.24
        x1=x+.32*sin(a);y1=y+s*.227*cos(a)
        b(x1,y1,z+.697,.086,.033,.619,'Maple','Bent plywood back',.004,-s*a)
        b(x1,y1-s*.023*cos(a),z+.749,.089,.044,.514,'Cocoa' if s<0 else 'Leather','Winged back',.009,-s*a)

def directory(x,y,z,level,out,title):
    X,Y=out
    wallface(x,y,z,.538,.694,.014,'Ink','Enamel directory',out)
    letter(x+.008*X+Y*.061,y+.008*Y-X*.061,z+.227,title,.044,'Paper',out,.009,lim=.38)
    letter(x+.018*X-Y*.198,y+.018*Y+X*.198,z+.151,level,.169,'Paper',out,.002)
    for i in range(8):
        wallface(x+.014*X,y+.014*Y,z+.107-i*.049,.527,.003,.003,'Alloy','Rule',out)
        for s in (-1,1):
            d=(.129+.073*sin(i+s))
            x1=.137*s
            wallface(x+.015*X-Y*x1,y+.015*Y+X*x1,z+.081-i*.049,d,.007,.004,'Linen','Wayfinding keys',out)
    wallface(x+.015*X,y+.015*Y,z-.324,.531,.043,.002,'Alloy','UCL baseline',out)
def lifts(x,sgn,base,where,centres):
    for j,y in enumerate(centres):
        b(x+sgn*.189,y,base+1.229,.191,1.826,2.458,'ColdCast','Lift head')
        b(x+sgn*.289,y,base+1.124,.024,1.431,2.242,'Iron','Lift gasket')
        for s in (-1,1):
            b(x+sgn*.316,y+s*.308,base+1.065,.051,.601,2.129,'Nickel','Honed stainless leaf',.005)
            b(x+sgn*.401,y+s*.786,base+1.645,.236,.368,3.291,'Cast','Raised core jamb',.005)
            b(x+sgn*.353,y+s*.633,base+1.106,.096,.047,2.217,'Steel','Guide and return')
        b(x+sgn*.377,y,base+2.248,.179,1.288,.237,'Nickel','Folded lintel')
        b(x+sgn*.483,y,base+2.267,.048,.309,.114,'Steel','Level indicator',.011)
        b(x+sgn*.511,y,base+2.268,.015,.108,.075,'Black','Storey display')
        level='3'if base<2 else '4'
        letter(x+sgn*.52,y,base+2.244,level,.064,'Coral',(sgn,0),.006)
        b(x+sgn*.382,y,base+.007,.223,1.314,.014,'Steel','Grooved threshold')
        if j<len(centres)-1:
            y1=(centres[j+1]+y)*.5
            b(x+sgn*.39,y1,base+1.673,.257,centres[j+1]-y-1.79,3.35,'Cast','Side pier')
            directory(x+sgn*.524,y1+.209,base+1.434,level,(sgn,0),where)
            b(x+sgn*.529,y1-.15,base+1.295,.024,.134,.465,'Nickel','Call panel')
            for h in (1.175,1.239):
                rod((x+sgn*.54,y1-.15,base+h),(x+sgn*.552,y1-.15,base+h),.019,'Black','Lift button',12)
            wallface(x+sgn*.544,y1-.15,base+1.404,.079,.079,.007,'Black','Touch reader',(sgn,0))
    b(x+sgn*.382,(centres[0]+centres[-1])*.5,base+2.846,.246,centres[-1]-centres[0]+1.881,.955,'PaleCast','Core beam')
def panelwall(split=False):
    layer('08 • Newsam route / oak wall and annunciators')
    # Level four west approach. Timber wainscot, inset screens, vending and
    # strip light opposite the turnstiles. The centre line y=212.173 stays open.
    span(354.725,373.619,214.489,214.725,L4,7.323,'Chalk','Gallery partition')
    for j in range(24):
        x=354.831+(j+.5)*.777
        b(x,214.47,5.597,.771,.067,3.211,('Oak','Maple','Heart','Oak','Ash','Oak')[j%6],'Vertical veneer',.003)
        b(x,214.423,4.264,.768,.029,.486,'Ash','Acoustic base')
        b(x,214.411,4.035,.767,.026,.045,'Opal','Toe light')
        for k in range(5):
            for h in range(3):
                rod((x+.084*(k-2),214.412,4.333-h*.071),(x+.084*(k-2),214.402,4.333-h*.071),.0064,'Shadow','Perforated plinth',5)
    b(364.143,214.41,7.163,18.642,.043,.028,'Lamp','Pelmet lighting')
    for x in (358.847,361.201,365.083):
        b(x,214.406,5.741,1.028,.098,1.683,'Graphite','Display niche',.008)
        b(x,214.348,5.731,.933,.022,1.604,'Film','Stainless display panel')
        b(x,214.298,6.499,.91,.062,.026,'Opal','Display light')
        for j in range(3):
            b(x,214.305,5.271+j*.369,.941,.13,.027,'Steel','Display shelf')
            for q in range(7):
                b(x+(q-3)*.098,214.281,5.404+j*.369,.08,.105,.199+.026*cos(q+j),
                  ('Sage','Cocoa','Coral','Navy','Indigo','Oak','Mustard')[(j*3+q)%7],'Book spines')
        b(x,214.21,5.684,.929,.012,1.559,'Clear','Cabinet glazing')
    screen(369.641,214.399,5.73,3.739,1.979)
    # The threshold of the library remains on the original frame at 351.75.
    b(356.54,212.171,6.673,.131,3.096,.543,'Ink','Direction blade',.006)
    for y in (211.197,213.145):
        c(356.54,y,7.131,.008,.375,'Steel','Sign rod',8)
    letter(356.609,212.217,6.641,'IOE Library',.23,'Paper',(1,0))
    arrow(356.615,211.111,6.741,1,0,.196,'Paper',(1,0))
    letter(356.609,212.257,6.477,'Newsam Reading Room',.094,'Paper',(1,0))
    lifts(354.7,1,L3,'Core B',[216.481,219.368,222.255])
    lifts(354.7,1,L4,'Core B',[216.481,219.368,222.255])
    # Within core A the measured six-step flight sits in front of the cores.
    # The return corridor continues along the flank rather than blocking it.
    for z in (section(split)[0],L4):
        b(390.735,223.713,z+1.685,.19,6.156,3.37,'Chalk','South corridor wall')
        b(390.589,224.823,z+1.168,.108,1.987,2.335,'DarkBronze','Pair door surround')
        for s in (-1,1):
            y=224.823+s*.481
            b(390.518,y,z+1.138,.072,.936,2.268,'Oak','Lift lobby pair')
            b(390.471,y+s*.17,z+1.417,.028,.221,1.142,'Tint','Vision slot')
            rod((390.39,y-s*.346,z+.841),(390.39,y-s*.346,z+1.284),.018,'Alloy','Pull')
        wallface(390.558,224.823,z+2.526,1.414,.237,.043,'Ink','Core blade',(-1,0))
        letter(390.506,224.823,z+2.477,'Core A    Lifts',.12,'Paper',(-1,0))
    # Large directional graphics along the upper route.
    b(373.522,214.827,5.589,.173,.792,3.317,'Chalk','Door blade')
    for h,txt in ((6.343,'Logan Hall'),(6.075,'Punnett Hall'),(5.807,'Jeffery Hall')):
        letter(384.164,215.025,h,txt,.179,'Ink',(0,-1))
        arrow(383.459,215.018,h+.063,-1,-1,.155,'Ink',(0,-1))
    span(376.961,390.714,214.944,215.032,5.175,7.322,'Chalk','Upper gallery face')
    for x in (357.565,361.501,365.537,369.571,372.842):
        b(x,221.029,L4+.759,2.413,.935,.082,'Oak','Study commons desk',.009)
        for s in (-1,1):
            for sign in (-1,1):
                b(x+s*1.098,221.029+sign*.36,L4+.367,.038,.038,.734,'Steel','Study desk foot')
def screen(x,y,z,w,h):
    b(x,y,z,w,.103,h,'Black','IOE display',.012)
    b(x,y-.051,z,w-.053,.02,h-.051,'Navy','Projection panel')
    ucl(x-w*.291,y-.066,z+h*.224,.692,'Blue',(0,-1))
    letter(x-w*.157,y-.077,z-.226,'Education',.305,'Paper',(0,-1))
    letter(x-w*.106,y-.077,z-.473,'At the heart of London',.137,'Paper',(0,-1))
    # Original geometric sketch: portico columns, low stylobate and dome.
    for j in range(8):
        b(x+w*.134+.141*j,y-.062,z,.059,.018,.714,'Paper','Portico')
    for j in range(3):
        b(x+w*.267,y-.063,z-.412-.047*j,1.179+.062*j,.019,.027,'Paper','Plinth')
    for side in (-1,1):
        b(x+w*.267+side*.298,y-.063,z+.467,.641,.019,.054,'Paper','Pediment',rot=(0,.323*side,0))
def upper_commons():
    layer('09 • Social learning / mezzanine')
    for x in (358.826,364.264,369.702,375.14,380.578,386.016):
        for y in (226.096,230.472):
            b(x,y,L4+.757,3.718,1.342,.068,'Ash','Double study desk',.009)
            for i in (-1,1):
                u=x+1.672*i
                b(u,y,L4+.362,.046,1.16,.73,'Alloy','Steel trestle')
                b(u,y,L4+.038,.163,1.186,.051,'White','Glide')
            b(x,y,L4+.818,3.41,.181,.063,'Alloy','Power spine')
            for i in (-1,0,1):
                u=x+1.147*i
                b(u,y,L4+1.097,.067,.053,.551,'Alloy','Flat panel stem')
                b(u,y,L4+1.229,.513,.068,.353,'Linen','Desktop display',.011)
                b(u,y+.037,L4+1.229,.49,.012,.303,'Dusk','Dark screen')
                for s in (-1,1):
                    m=('Cocoa','Felt','Leather','Azure')[(int(x)+i+int(y)+s)%4]
                    b(u,y+s*.91,L4+.442,.452,.467,.076,m,'Study chair',.021)
                    b(u,y+s*1.117,L4+.689,.461,.065,.485,m,'Chair back',.022)
                    for a in (-1,1):
                        rod((u+a*.185,y+s*.721,L4+.016),(u+a*.185,y+s*.821,L4+.449),.014,'Black','Bent steel',6)
                        rod((u+a*.185,y+s*1.165,L4+.016),(u+a*.185,y+s*1.018,L4+.449),.014,'Black','Bent steel',6)
    # Lounge bench behind reception. Seating arranged out of the library line.
    for i in range(3):
        x=379.776+i*3.347
        b(x,213.821,L4+.316,2.588,.814,.562,'Leather','Leather banquette',.052)
        b(x,214.105,L4+.799,2.588,.202,.528,'Saddle','Banquette back',.039)
        b(x,212.671,L4+.287,1.41,.589,.486,'Oat','Fabric footstool',.031)
        lounge(x-1.308,211.632,L4,-1)
def main(split=False):
    cylinder_pair()
    rear()
    equipment()
    shell(split)
    welcome(split)
    panelwall(split)
    if split:
        import ioe14_split
        ioe14_split.reception()
    upper_commons()

