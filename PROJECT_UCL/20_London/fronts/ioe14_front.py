"""Bedford Way street elevation and the exposed crowns to the west.
World coordinates from the Bloomsbury footprint survey. Heights interpreted
from the sections and photo grid, not a as-built measured elevation.
"""
from ioe14_parts import *

CORES=[(247.29,258.82,215.44,232.05,247.60,258.79,236.46,240.17),
       (295.05,306.72,215.39,231.51,295.32,306.46,236.22,239.92),
       (343.19,354.70,215.165,231.463,343.20,353.96,235.98,239.58),
       (390.85,402.137,214.98,231.17,391.10,401.80,235.73,239.43)]
BAYS=[(233.581,247.29,218.63,233.92),
      (258.82,295.05,218.46,233.869),
      (306.72,343.19,218.12,233.72),
      (354.70,390.85,217.78,233.43),
      (402.137,420.34,217.52,233.10)]
basez=7.749
storey=3.633
rng=random.Random(197601)

def screens(l,r,y,z,count,side=1,vertical=False,open_lights=True):
    # One vertical over two window lights: square pressed cassettes infilled
    # with bronze anodized aluminium, projecting split bars and recess gaskets.
    # Separate window and solid spandrel planes, no office box seen in the glass.
    def slab(x,f,h,w,d,H,m,n):
        if vertical:b(y+side*f,x,h,d,w,H,m,n)
        else:b(x,y+side*f,h,w,d,H,m,n)
    w=r-l;nt=max(2,round(w/1.233));p=w/nt
    slab((l+r)/2,-.08,z+storey*count/2,w,.135,storey*count,'Gasket','Spandrel recess')
    for level in range(count):
        a=z+storey*level
        for i in range(nt):
            x=l+p*(i+.5)
            tint=rng.choices(('Film','Cool','Tint','Dusk','Mirror','Day','Office'),(41,13,18,7,15,1,5))[0]
            sh=rng.choice(('Graphite','Anodised','Anodised','DarkBronze','Bronze','Anodised'))
            slab(x,.036,a+1.824,p-.057,.039,2.473,tint,'Tinted double-glazed lights')
            slab(x,.096,a+.287,p-.026,.123,.568,sh,'Lower metal panel')
            slab(x,.096,a+3.339,p-.026,.123,.563,sh,'Upper metal panel')
            j=rng.randint(0,21)
            if open_lights and j<5:
                h=(.332,.528,.917,1.293,1.589)[j]
                slab(x,.066,a+3.063-h/2,p-.111,.014,h,('Office','Blind','Office','Tint','Blind')[j],'Dropped blind')
                slab(x,.075,a+3.072-h,p-.085,.021,.03,'Sill','Weighted hem')
                if j>=3 and i%5==2:
                    for t in range(9):
                        slab(x,.08,a+3.021-t*h*.109,p-.133,.021,.022,'Cap','Roller slats')
            if open_lights and j in (5,6,7):
                slab(x,.079,a+2.711,p*.564,.011,.033,'Sheet','Desk light internal reflection')
        for h,t,d,m in ((.571,.042,.102,'Cap'),(1.847,.059,.091,'DarkBronze'),(3.059,.035,.051,'Anodised')):
            slab((l+r)*.5,.116,a+h,w,d,t,m,'Mullion transom')
        slab((l+r)*.5,.151,a+.558,w,.059,.022,'Sill','Pressed drip')
    for i in range(nt+1):
        x=l+p*i
        slab(x,.112,z+.5*storey*count,.056,.152,storey*count,'Black','Recess gasket')
        slab(x,.196,z+.5*storey*count,.027,.02,storey*count,'Bronze','Snap-on cover')
    slab((l+r)*.5,.075,z+storey*count+.043,w,.234,.081,'Anodised','Parapet flashing')
def curtain():
    layer('11 • Ribbon / three oversailing floors')
    # Follow the subtle skew of the surveyed street-front panels. The first
    # bank passes IN FRONT of all concrete cores, not merely between them.
    xs=(233.581,252.842,276.741,300.882,324.883,348.783,372.785,396.564,420.34)
    for l,r in zip(xs,xs[1:]):
        y=236.576-((l+r)*.5-233.581)*.00509
        screens(l,r,y,basez,3)
        span(l,r,y-4.95,y-.151,basez-.044,basez+3*storey,'Roof','Bridge backing')
        span(l,r,y-2.806,y-.022,basez-.302,basez-.051,'Cast','Smooth soffit')
        b((l+r)/2,y-.167,basez-.03,r-l,.306,.094,'DarkBronze','Spandrel base')
        for j in range(20):
            b(l+(r-l)*(j+.5)/20,y-1.329,basez-.302,.012,2.531,.011,'Tie','Board joint')
    for i,(l,r,west,east) in enumerate(BAYS):
        w=r-l; x=(l+r)*.5
        span(l,r,west+.201,east-.162,basez,basez+storey*5,'Roof','Occupancy mass')
        screens(l,r,west,basez,5,-1)
        screens(l,r,east,basez+storey*3,2)
        span(l,r,west-.034,east+.079,basez+storey*5,basez+storey*5+.122,'ColdCast','Roof cap')
        for s in (-1,1):
            xx=x+s*w*.281
            b(xx,west+7.216,26.649,3.443,2.864,1.167,'Steel','Air intake')
            for t in (-1,1):
                cx=xx+t*.763
                c(cx,west+7.216,27.256,.671,.113,'DarkBronze','Roof fan',20)
                c(cx,west+7.216,27.321,.168,.137,'Alloy','Spindle',12)
                for k in range(5):
                    b(cx,west+7.216,27.329,1.298,.032,.035,'Steel','Fan cage',rot=k*pi/5)
            for j in range(6):
                b(xx,west+5.785,26.32+.127*j,3.254,.093,.054,'Graphite','Air blades')
        if i in (0,4):
            side=-1 if i==0 else 1;u=r if side>0 else l
            screens(west,east+2.693,u,basez,3,side,True)
            screens(west,east,u,basez+3*storey,2,side,True)
            screens(west,east,u,0.126,2,side,True)
    # Low wing forming the west threshold visually closes the plinth.
    span(354.715,390.69,209.262,217.948,7.722,9.964,'Roof','Entrance block roof')
    b(372.603,213.751,10.021,35.802,9.022,.127,'PaleCast','Copings')
    span(354.581,354.846,209.044,217.911,7.54,10.011,'Cast','Close return')
def cores():
    layer('12 • Stair towers / cantilevers and louvres')
    for i,(l,r,u,v,a,d,front,end) in enumerate(CORES):
        h=33.561
        x=(l+r)*.5
        # A long west slot in each core, held between paired blades. At the
        # opposite end the two projecting upper boxes are separated by a shorter
        # bronze slot. The underslung section is strongly undercut on both sides.
        span(x-.891,x+.891,u+.627,v-.961,-.105,h-.33,'Graphite','Light slot')
        for k in range(8):
            b(x,u+.592,1.676+k*3.117,1.654,.078,3.025,'Tint','Core windows')
            b(x,u+.539,2.289+k*3.117,1.687,.123,.054,'Lacquer','Slot glazing bar')
        for k in range(51):
            b(x,u+.314,24.33+k*.17,1.686,.396,.073,'DarkBronze','High-level louvre',rot=(.23,0,0))
        for s in (-1,1):
            w=(r-l)*.5-.827;cx=x+s*(.827+w*.5)
            span(cx-w/2,cx+w/2,u,v-.371,-.141,h,'Cast','Core / board-marked wall',.014)
            span(cx-w/2,cx+w/2,v-.375,front+.163,25.139,h,'PaleCast','Cantilever crown',.012)
            span(cx-w/2,cx+w/2,v-.375,v+.291,18.64,25.138,'Cast','Support neck')
            span(cx-w*.35,cx+w*.35,v+.292,front-1.672,21.583,25.141,'Recess','Dark recess')
            # High negative detail between the projecting return and plant.
            b(cx,front+.161,h-.143,w,.026,.114,'Tie','Runoff shadow')
            for j in range(1,9):
                z=.507+j*3.638
                b(cx,u-.005,z,w-.033,.016,.014,'Tie','Cast lift line')
                b(cx+s*w*.5,(u+v-.37)*.5,z,.014,v-u-.396,.016,'Tie','Formwork lift')
                if z>25.2:
                    b(cx,front+.167,z,w-.044,.018,.02,'Tie','Crown seam')
            for k in (1,2,3):
                xx=cx+(k-2)*w/4.
                b(xx,u-.005,h*.5,.007,.015,h-.038,'Tie','Boarding joint')
                b(xx,front+.168,29.352,.009,.017,8.391,'Tie','Joint return')
            for k in range(6):
                xx=cx+rng.uniform(-w*.432,w*.432)
                run=rng.uniform(.14,.68)
                b(xx,u-.008,h-run*.5,.026,.018,run,'ColdCast','Weather streak')
                b(xx,front+.169,h-run*.5,.03,.016,run,'ColdCast','Runoff')
            b(cx,front-.553,25.135,w-.047,1.43,.03,'ColdCast','Cantilever soffit')
        b(x,(u+v)*.5,h+.057,r-l,v-u,.131,'ColdCast','Plant cover')
        b(x,front-.663,29.372,1.709,.207,8.148,'Graphite','Slot reveal')
        for k in range(40):
            b(x,front-.488,25.693+k*.175,1.686,.214,.091,'DarkBronze','Bronze top vent',rot=(.171,0,0))
        b(x,front-1.431,h-.234,1.704,3.115,.469,'Cast','Closed top return')
        b(x,u+4.192,h+.292,3.236,2.732,.411,'Steel','Access hatch')
        if i%2:
            c(x,u+5.71,h+1.189,.024,2.405,'Alloy','Aerial',7)
        # Projecting concrete ground-level returns to the outer corners.
        # These four box ends show distinctive horizontal board marks.
        span(a,d,v-.448,front,-.094,7.442,'Cast','Bedford ground pier')
        span(a,d,front,end,-.088,6.983,'PaleCast','Outboard return',.011)
        side_prism(((a+d)/2,front),((a+d)/2,end),6.822,6.948,.518,d-a,'Board','Sloping concrete cap',.009)
        for j in range(46):
            b((a+d)*.5,end+.004,.219+j*.154,d-a-.018,.012,.011,'Tie' if j%5==0 else 'Cast','Shuttering board')
        for k in range(1,5):
            xx=a+(d-a)*k/5.
            b(xx,end+.014,3.725,.026,.021,7.375,'ColdCast','Board break')
            for j in range(5):
                rod((xx+.121,end-.014,.458+1.346*j),(xx+.121,end+.011,.458+1.346*j),.018,'Recess','Plug',8)
        b((a+d)*.5,end+.137,.495,d-a-.108,.507,.829,'ColdCast','Concrete planter')
        for j in range(32):
            xx=a+(d-a)*(j+.5)/32
            orb(xx,end+.181,.939+rng.uniform(-.037,.073),(.212,.208,.162),('Sage','Ivy','Moss')[j%3],'Trailing foliage',6,4)
def undercroft():
    layer('13 • Exposed blade frame / raised brink')
    for i,(l,r,west,east) in enumerate(BAYS):
        x=(l+r)*.5;w=r-l
        edge=236.54-(x-233.581)*.00509
        if i!=3:
            span(l,r,west+.194,east-.18,-.041,basez,'Shadow','Set-back bays')
            screens(l,r,east,.131,2,1,False,False)
            screens(l,r,west,.131,2,-1,False,False)
        # Hollow two-storey arcade open to the door pair. Each fin is itself a
        # load-bearing deep blade with cast lines, plugging and side returns.
        n=max(2,round(w/4.6))
        blades=[l+.429+j*(w-.846)/n for j in range(n+1)]
        if i==3:blades=[355.031,359.599,364.024,368.487,372.959,377.671,385.979,390.37]
        for j,xx in enumerate(blades):
            if i==0 and 240.37<xx<246.78:continue
            thick=.384 if j%2==0 else .319
            y=(edge+east)*.5
            b(xx,y+.044,3.753,thick,edge-east-.053,7.412,'Cast','Cast blade',.007)
            for z in (2.485,4.892):
                b(xx,y+.044,z,thick+.009,edge-east-.039,.015,'Tie','Lift seam')
            for z in (.396,2.19,2.792,4.583,5.209,7.107):
                for side in (-1,1):
                    yy=y+side*.794
                    for s in (-1,1):
                        rod((xx+s*(thick*.5-.009),yy,z),(xx+s*(thick*.5+.007),yy,z),.019,'Recess','Tie mark',7)
            if j<len(blades)-1:
                dotlight((xx+blades[j+1])*.5,y,basez-.313,.118)
        b(x,y,7.433,w,edge-east,.043,'Board','Soffit between bays')
        if i not in (3,0):
            # The plinth is raised / screened with dark lower windows north of
            # the entrance and has a continuous planter and stainless guard.
            b(x,edge-.859,1.419,w,1.816,.641,'Cast','Planter fascia')
            b(x,edge-1.476,.543,w,.097,1.094,'Tint','Stall riser')
            for v in range(round(w/1.321)):
                xx=l+.53+v*1.321
                b(xx,edge-.227,.555,.264,1.169,1.12,'ColdCast','Low support')
                if v%2:
                    orb(xx,edge-.156,1.738,(.256,.206,.179),'Ivy','Trailing plants',7,4)
            for j in range(round(w/2.11)+1):
                xx=l+j*w/round(w/2.11)
                c(xx,edge+.271,.578,.019,1.061,'Steel','Guard post',8)
            for z in (.621,1.102):rod((l,edge+.271,z),(r,edge+.271,z),.018,'Nickel','Guard',8)
    # Northern secondary entrance to no.26 belongs to this long row.
    for k in range(5):
        h=.73-.138*k
        b(243.804,234.01+.331*k,h*.5,4.232,.335,h,'Cast','Entrance steps')
    b(243.804,235.242,3.413,6.339,3.23,.386,'PaleCast','Secondary canopy')
    letter(243.804,236.869,3.344,'26  Bedford Way',.214,'Ink')
def main():
    rng.seed(197601)
    curtain()
    cores()
    undercroft()

