"""South Gate | reinstate the Anatomy sash and the link to Chadwick.
Above-ground wing massing is checked against the DSM and the street elevation.
Interior trunking, secondary doors and bay spacing are a visual interpretation.
"""
from south15_parts import *

def structure():
    grp('05 | Chadwick end bay')
    # Slab edges, classroom lining, soffit and return walls at the 014 cut.
    # Highest ground-floor furnishing in G08 is the original projector beam.
    local_box(73.28,73.759,-64.86,-48.55,-.23,.5,'plinth','Footing')
    local_box(73.296,73.77,-65.106,-64.598,.004,5.16,'ivory','G08 front return')
    local_box(73.287,73.794,-48.913,-48.491,.0,5.21,'warm','G08 east return')
    local_box(73.711,73.953,-64.688,-48.81,.46,5.281,'ivory','G08 partition')
    local_box(73.689,73.744,-64.55,-48.915,.62,.772,'ash','G08 skirting')
    local_box(73.285,73.94,-65.313,-64.87,-.16,4.648,'ashlar','Backing')
    # Floor-to-floor depths retained where they meet the classroom block.
    local_box(73.31,76.23,-65.088,-48.345,4.495,5.106,'cob','Transfer slab')
    local_box(73.283,76.241,-65.256,-64.665,4.48,16.317,'ashlar','Piedroit')
    local_box(73.28,76.236,-48.821,-48.411,4.21,16.806,'stock','End wall')
    local_box(75.92,76.135,-64.814,-48.492,4.284,16.87,'stock','Anatomy return')
    local_box(73.17,76.209,-65.22,-48.34,16.191,16.814,'lead','Roof upstand')
    local_box(73.25,76.236,-65.177,-48.34,16.802,16.914,'lead','Sheet roof')
    for j in range(7):
        B(-1.563+j*.431,-8.492,16.935,.023,16.571,.031,'zinc','Roll seam')
    # Four levels above the portal (Survey of London, printed p.171).
    local_box(73.322,73.522,-64.748,-48.788,13.417,16.835,'stock','Link flank')
    for y,h in ((9.938,1.653),(13.905,2.153)):
        B(-.199,-y,16.906+h/2,2.221,3.369,h,'lead','Screened services')
        B(-.199,-y,16.927+h,2.312,3.476,.103,'zinc','Rooftop cap')
        for j in range(10):
            B(-1.32,-y,17.069+j*(h-.284)/9,.066,3.24,.065,'casing','Baffle')
    # Anatomy in 014 continued to full height across a low occupied wing.
    # Two convex prisms replace the single stepped mass and retain its
    # street and Doctors' Commons returns; the back block is built separately.
    local_box(76.018,120.59,-65.025,-48.527,4.643,17.544,'stock','Anatomy upper')
    local_box(76.021,95.672,-65.175,-48.522,-.092,4.644,'stock','Anatomy ground')
    local_box(110.404,121.618,-49.306,-46.477,4.642,17.544,'stock','East head')
    local_box(120.56,120.675,-65.035,-49.253,4.645,17.554,'stock','Anatomy return')

def anatomy_sash():
    grp('06 | Sixth sash and link')
    # Sixth opening north of the Anatomy entrance. The former gate occupied
    # this entire module. Pick up the 398 mm stone coursing from next door.
    x=77.879-X;w=1.628;z=2.353;h=2.332
    for l,r,a,b in ((1.504,x-w/2,0,4.778),(x+w/2,80.4-X,0,4.778),
                    (x-w/2,x+w/2,0,z-h/2),(x-w/2,x+w/2,z+h/2,4.778)):
        for j in range(12):
            lo=max(j*.398+.009,a)
            hi=min((j+1)*.398-.009,b)
            if hi>lo:W(l,r,-.69,.085+(l-1.5)*.002,lo,hi,
                         ('portland','ashlar','portland','cool')[j%4],'Rustication',.003)
    B(x,-.118,z,w,.062,h,'smoke','Sixth light')
    for j in (-1,1):
        B(x+j*w/4,-.081,z-.38,w*.462,.027,h*.625,'glass'if j>0 else 'dusk','Lower glass')
        B(x+j*w/4,-.087,z+.77,w*.46,.029,.659,'greyglass','Upper glass')
    for hh,ww,dd,r,t,m in ((h,w,-.044,.072,.08,'sash'),(h+.162,w+.139,.073,.081,.203,'cool'),
                           (h+.289,w+.29,.142,.074,.138,'pale'),(h+.347,w+.337,.183,.034,.046,'portland')):
        for j in (-1,1):
            B(x+j*ww/2,dd,z,r,t,hh+r,m,'Sash surround',.002)
            B(x,dd,z+j*hh/2,ww-r,t,r,m,'Sash surround',.002)
    B(x,-.007,z,.09,.065,h-.061,'sash','Meeting stile',.002)
    B(x,-.014,z+.388,w-.09,.061,.095,'sash','Meeting rail',.002)
    B(x,.167,z-h/2-.105,w+.476,.439,.115,'pale','Canted sill',.005)
    # Straightened face over the 1923 tablet, small panes in deep, plain
    # recesses rather than a fourth imitation monumental bay.
    for j,(sill,head)in enumerate(((5.495,6.94),(8.673,10.113),(11.641,13.072),(14.549,15.976))):
        low=(4.556,7.72,10.742,13.526)[j];high=(7.72,10.742,13.526,16.303)[j]
        for u,v,a,b in ((-1.663,-.618,low,high),(.618,1.251,low,high),
                       (-.618,.618,low,sill),(-.618,.618,head,high)):
            W(u,v,-.175,.006,a+.004,b-.004,'ashlar'if j==1 else 'portland','1964 infill',.003)
        B(-.207,-.041,(head+sill)/2,.584,.026,head-sill,'smoke','Stair pane')
        B(.318,-.047,(head+sill)/2,.573,.026,head-sill,'sky','Stair pane')
        B(0,-.058,(head+sill)/2,1.23,.025,head-sill,'greyglass','Recess')
        for k in (-1,0,1):
            B(.586*k,-.01,(head+sill)/2,.067,.07,head-sill-.011,'sash','White casement')
        for z in (sill+.028,head-.03):
            B(0,-.008,z,1.213,.065,.062,'sash','Frame')
        B(0,.044,sill-.044,1.365,.264,.09,'grey','Stair sill',.006)
        B(0,.048,sill+.006,1.382,.263,.027,'cool','Stair sill nosing')
        B(0,.029,head+.077,1.382,.093,.146,'portland','Flat arch')
    for j in range(4):
        z=(4.76,7.76,10.756,13.527)[j]
        for x in (-1.23,.978):
            B(x,.037,z+1.347,.132,.067,2.708,'pale','Fillet',.002)
    B(-.21,.065,4.664,2.992,.385,.142,'ashlar','Return cornice',.005)
    B(-.21,.133,4.77,2.989,.392,.08,'pale','Return cornice',.005)
    B(-.21,.121,4.826,2.996,.416,.032,'drip','Sooty nosing')
    B(-.21,.053,16.222,2.96,.28,.24,'ashlar','Copestone')
    B(-.21,.095,16.38,2.98,.39,.103,'pale','Copestone')
    B(-.207,-.018,16.632,2.937,.236,.476,'cool','Parapet')
    B(-.207,.02,16.895,2.98,.341,.112,'flint','Parapet coping',.008)
    # Absorb the mismatched nineteenth- and twentieth-century rustications.
    for i in range(10):
        a=.23+i*.376
        B(-1.599,-.003,a+.184,.775,.334,.359,'portland'if i%4 else 'ashlar','Chadwick end block',.004)
    B(-1.63,-.004,4.233,.816,.343,.507,'portland','Wreath ground')
    for i in range(11):
        B(-2.042+i*.072,.155,3.95,.049,.091,.05,'ashlar','End dentils',.003)
    B(-1.64,.149,3.991,.899,.106,.047,'pale','String')
    B(-1.641,.03,4.543,.857,.396,.189,'cool','Return cap',.008)
    B(-1.642,-.007,.121,.857,.323,.241,'grey','Chadwick plinth')
    # Small stone repairs and weathered joints on the inner return.
    for j in range(11):
        s=.285+j*.398
        B(1.56,.086,s+.132,.171,.026,.364,'cool','Return block',.003)


def service_door(s,y,leaf,light):
    # Simple inset door with a narrow high light. It stays closed. The
    # egress path through the passage itself is unobstructed.
    for i in (-1,1):
        B(s*.956,-y-.515*i,1.145,.114,.073,2.238,'ivory','Painted door frame',.004)
        B(s*.888,-y-.514*i,1.14,.029,.026,2.206,'ash','Stop',.002)
    B(s*.956,-y,2.261,.118,1.105,.088,'ivory','Head',.004)
    B(s*.941,-y,1.132,.069,.972,2.18,leaf,'Flush leaf',.004)
    B(s*.898,-y,.193,.018,.958,.276,'zinc','Kick plate',.002)
    for j in (-1,1):
        B(s*.892,-y-j*.172,1.729,.032,.046,.545,'cream','Light bead')
        B(s*.89,-y,1.729+j*.263,.034,.351,.041,'cream','Light bead')
    B(.898*s,-y,1.73,.021,.318,.509,light,'Reeded glass')
    for j in range(6):B(.884*s,-y-.135+j*.051,1.728,.012,.008,.478,'lead','Glazing wire')
    B(.892*s,-y+.384,1.104,.029,.067,.201,'zinc','Plate')
    R((.887*s,-y+.38,1.127),(.815*s,-y+.38,1.127),.018,'alum','Spindle')
    R((.816*s,-y+.38,1.127),(.816*s,-y+.248,1.127),.012,'alum','Lever')
    B(.941*s,-y,.05,.175,1.023,.018,'zinc','Door saddle')
    for j in range(3):
        R((.88*s,-y-.466,.251+j*.861),(.88*s,-y-.466,.357+j*.861),.012,'greyiron','Hinge')
    B(.905*s,-y+.034,2.117,.066,.268,.073,'greyiron','Closer',.006)
    R((.886*s,-y+.083,2.127),(.848*s,-y+.273,2.22),.012,'casing','Closer arm',6)
    B(.896*s,-y+.244,2.216,.086,.113,.041,'zinc','Bracket')

def bulkhead(s,y,z):
    B(s*.927,-y,z,.117,.196,.278,'greyiron','Cast shell',.016)
    B(s*.843,-y,z,.064,.157,.226,'opal','Prismatic glass',.012)
    for k in (-1,0,1):
        R((s*.806,-y+k*.062,z-.128),(s*.806,-y+k*.062,z+.128),.0058,'iron','Guard')
        R((s*.801,-y+.088,z+k*.09),(s*.801,-y-.088,z+k*.09),.0058,'iron','Guard')
    for j in (-1,1):
        B(s*.86,-y,z+j*.129,.125,.184,.029,'greyiron','Guard return',.005)
    R((s*.958,-y,z+.113),(s*.958,-y,3.145),.014,'casing','Feeder')

def passage():
    grp('07 | Covered walk and inner doorway')
    W(-1.116,1.115,-16.987,-.314,-.167,.027,'seam','Concrete bed')
    # Recesses in the 1960s infill. The back of each oak leaf opens into
    # a shallow pocket, with a wider aisle behind it.
    for s in (-1,1):
        run(1.091*s,-.573,-.048,4.507,.651,.706,'cool','Door cheek')
        run(1.109*s,-1.157,-.048,4.508,.568,.517,'ashlar','Rebate')
        run(1.077*s,-9.061,-.043,4.578,.19,15.821,'stock','Passage wall')
        run(1.08*s,-16.716,-.041,4.503,.387,.608,'ashlar','Rear jamb')
        for i in range(7):
            z0=.221+i*.392
            run(.949*s,-16.881,z0,z0+.381,.174,.37,'ashlar' if i%2 else 'portland','Return stone',.005)
        B(.937*s,-16.862,.114,.197,.382,.224,'grey','Foot')
        B(.927*s,-16.87,2.937,.248,.448,.103,'drip','Jamb cap',.003)
        B(.927*s,-16.87,3.024,.29,.476,.092,'pale','Jamb cap',.003)
        # Lower hard-wearing dark skirting and painted dado.
        run(.978*s,-8.883,.012,.265,.079,15.623,'greyiron','Rub strip',.005)
        run(.984*s,-8.881,.249,1.182,.047,15.625,'olive','Dado')
        run(.97*s,-8.884,1.171,1.224,.056,15.63,'cream','Dado cap',.003)
        run(.976*s,-8.887,1.228,3.374,.042,15.573,'ivory','Overpaint')
        # Some worn paint reveals individual stock bricks. Use isolated
        # repairs and horizontal mortar shadows, not an all-over noise grid.
        for i in range(12):
            y=RAND.uniform(1.67,16.1);z=1.324+RAND.choice(range(0,16))*.097
            for j in range(RAND.randint(1,7)):
                v=y+RAND.choice((0,.119,-.238,.357,-.713))
                if 1.33<v<16.55:
                    B(.955*s,-v+.115*((j//2)%2),z+.087*(j//2),.0052,.211,.077,
                      RAND.choice(('salt','ash','warm','ivory','cream')),'Spot repair',.002)
        for y in (1.447,5.68,9.884,14.065,16.231):
            B(.959*s,-y,1.746,.058,.149,2.948,'cream','Pilaster',.004)
            B(.933*s,-y,.717,.09,.161,.941,'olive','Dado return',.003)
            B(.929*s,-y,1.188,.102,.18,.069,'cream','Dado cap',.002)
            B(.919*s,-y,2.867,.126,.229,.195,'warm','Haunch',.003)
            B(.918*s,-y,2.971,.156,.238,.075,'cream','Cornice',.003)
    W(-1.195,1.195,-16.736,-.653,3.205,4.543,'beam','Soffit')
    W(-1.213,1.213,-1.1,-.601,2.987,4.517,'groove','Lintel back')
    W(-1.19,1.19,-17.109,-16.436,3.041,4.675,'ashlar','Rear lintel',.006)
    W(-1.266,1.256,-17.214,-16.428,3.487,3.597,'pale','Rear drip',.004)
    for j in range(7):
        B((j-3)*.314,-17.142,3.28,.306,.136,.421,'ashlar' if j%2 else 'cool','Stone lintel',.002)
    # Ceiling rafts terminate before the lighting and conduit lines.
    for i in range(6):
        B(-.643+i*.257,-8.603,3.192,.25,15.65,.027,'warm' if i%2 else 'ivory','Soffit boards')
    for y in (1.447,5.68,9.884,14.065,16.231):
        B(0,-y,3.115,1.98,.192,.162,'warm','Beam',.004)
        B(0,-y,3.018,1.97,.231,.046,'cream','Beam return')
    # Paving with shallow threshold channels and intermittent brass stops.
    for j in range(27):
        a=.491+j*.608
        cols=(-1.013,-.518,.174,1.018)if j%2 else (-1.018,-.212,.497,1.016)
        for l,r in zip(cols,cols[1:]):
            B(.5*(l+r),-a-.303,.023,(r-l)-.004,.603,.037,
              RAND.choice(('tile','flag','grey','kerb','grit')),'Stone flag',.002)
    for y in (1.409,16.117):
        B(0,-y,.042,1.773,.132,.007,'drain','Threshold channel')
        for j in range(41):
            B((j-20)*.043,-y,.045,.021,.131,.004,'casing','Grate')
    # Doors remain shut and have no invented department/room identifiers.
    service_door(1,4.016,'olive','smoke')
    service_door(-1,8.404,'navy','greyglass')
    service_door(1,12.486,'olive','dusk')
    for s,y in ((1,2.236),(-1,5.191),(1,9.216),(-1,13.489)):
        bulkhead(s,y,2.31)

def fixtures():
    grp('08 | Conduits and lighting')
    for s in (-1,1):
        for j,r in enumerate((.031,.017,.021) if s>0 else (.027,.019)):
            x=s*(.751-.083*j);z=2.956-j*.012
            R((x,-.958,z),(x,-16.436,z),r,('zinc','copper','greyiron')[j],'Surface mains',10)
            for k in range(11):
                y=1.277+k*1.477
                R((x,-y-.024,z),(x,-y+.024,z),r+.006,'casing','Coupling',9)
        for i in range(8):
            y=1.89+i*1.946
            B(s*.704,-y,2.883,.369,.035,.031,'lead','Pipe bracket')
            R((s*.53,-y,2.871),(s*.53,-y,3.19),.006,'iron','Hanger',7)
            R((s*.871,-y,2.871),(s*.871,-y,3.19),.007,'iron','Hanger',7)
    for y in (1.737,5.935,10.133,14.331):
        B(0,-y,3.021,.249,1.286,.102,'casing','Fluorescent housing',.006)
        B(0,-y,2.965,.221,1.272,.031,'ivory','Reflector',.003)
        for s in (-1,1):
            R((s*.052,-y-.591,2.941),(s*.052,-y+.591,2.941),.017,'lamp','Tube',12)
            B(.0,-y+s*.606,2.951,.213,.051,.059,'pearl','End cap',.003)
        R((.14,-y-.196,3.037),(.532,-y-.196,3.037),.012,'lead','Electrical feed')
        B(.532,-y-.194,3.037,.14,.103,.091,'lead','Junction box',.003)
        B(.103,-y+.508,2.932,.017,.036,.008,'pilot','Power indicator')
    B(-.163,-17.139,2.982,.57,.354,.117,'greyiron','Porch light',.012)
    B(-.163,-17.14,2.926,.529,.323,.041,'opal','Diffuser',.006)
    # Rainwater conductor and fall to trapped outlet.
    for j,m in [(-1,'lead'),(1,'greyiron')]:
        R((j*.881,-15.735,.219),(j*.881,-15.735,2.922),.044,m,'Riser',10)
        for i in range(4):
            R((j*.881,-15.735,.314+i*.728),(j*.881,-15.735,.389+i*.728),.054,'zinc','Collar',9)
            B(.94*j,-15.736,.368+i*.728,.114,.121,.038,'casing','Bracket')
        R((j*.881,-15.734,.229),(j*.738,-15.736,.098),.042,m,'Elbow',9)
        B(.742*j,-15.734,.051,.25,.256,.018,'drain','Riser gully')
        for k in range(6):B(.74*j,-15.829+k*.038,.066,.239,.019,.012,'casing','Gully bars')

def build():
    structure()
    anatomy_sash()
    passage()
    fixtures()

