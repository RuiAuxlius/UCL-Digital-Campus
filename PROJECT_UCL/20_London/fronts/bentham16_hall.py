"""JBR shell. Four bays under Donaldson and two smaller back piers.
The meeting room is dressed separately from the permanent fabric.
"""
from bentham16_parts import *

COVERS=('Acoustic','Acoustic2','Acoustic3')
ROWS=(40.95,44.72,48.44,52.16)
COLS=(-9.084,-5.023,-1.723,1.723,5.023,9.084)
BOWL=4.483

def boards():
    group('01 • Polished maple and thresholds')
    rng=Random(5612)
    x=11.421
    slab(-x,x,ENTRY,END,-.013,-.004,'Splice','Recessed joints')
    w=2*(x-.179)/197
    for i in range(197):
        u=-x+.179+(i+.5)*w
        y=ENTRY+.16
        while y<END-.164:
            length=rng.choice((.968,1.21,1.452,1.694,1.936,2.178))
            if y==ENTRY+.16:length=rng.uniform(.342,1.92)
            if END-.16-y-length<.306:length=END-.16-y
            y2=min(y+length,END-.16)
            mat=rng.choices([f'Floor{k}' for k in range(1,8)],weights=(2,3,5,1,1,4,3))[0]
            # An embedded underlayer, rather than a black groove, preserves the
            # surface at glancing angles in real-time and offline renderers.
            box(u,(y+y2)/2,-.0024,w-.00078,y2-y-.0012,.0048,mat,'Maple strip')
            y=y2
    for j in sides():
        box(j*(x-.091),(ENTRY+END)*.5,-.0029,.173,END-ENTRY,.0058,'Floor5','Perimeter boards')
        box(j*(x-.174),(ENTRY+END)*.5,-.0024,.008,END-ENTRY,.0056,'Walnut','Dark inlay')
    for y in (ENTRY+.08,END-.08):
        box(0,y,-.0026,2*x-.344,.159,.0052,'Floor4','End boards')
    for x,y in ((5.387,46.94),(-6.086,40.62),(7.74,49.36),(-4.184,50.91),(-.873,49.996),
                (5.73,40.17),(6.143,44.85),(-7.853,46.192)):
        # Cable trap with flush hinges and a recessed white contact lip.
        box(x,y,.001,.358,.267,.004,'Steel','Floor service panel')
        box(x,y,.003,.333,.243,.003,'Floor3','Flush lid')
        box(x,y-.089,.0047,.093,.042,.005,'Grommet','Cord relief')
        for s in sides():box(x+.1*s,y+.12,.006,.052,.008,.004,'Nickel','Hinge')
    for i in range(106):
        x,y=rng.uniform(-10.6,10.6),rng.uniform(39.,51.)
        if abs(x)<.89 and i%3:continue
        a=rng.uniform(-.09,.09)
        size=rng.uniform(.028,.192)
        box(x,y,.00054,rng.uniform(.0014,.0042),size,.00047,rng.choice(('Floor5','Floor4','Splice','Endgrain')),'Shoe scuff',0,a)

def pad(f,u,d,z,w,h,m):
    # Fabric-wrapped wall pads with corner pinheads, 40–70 mm off the wall.
    f.b(u,d+.022,z,w-.036,.043,h-.036,'Frame','Subframe')
    f.b(u,d+.044,z,w,.049,h,m,'Acoustic pad',.005)
    for s in sides():
        f.b(u+s*(w*.5-.003),d+.068,z,.0032,.003,h-.006,'Cloth','Folded seam')
        for t in sides():f.button(u+s*(w*.5-.027),d+.0699,z+t*(h*.5-.032),.0052,.004,'Nickel','Retainer',7)

def socket(f,u,d,z):
    f.b(u,d+.006,z,.14,.016,.086,'Cloud','Twin socket',.002)
    for i in sides():
        p=f.at(u+i*.031,d+.015,z)
        for a,b in ((-.012,-.006),(.012,-.006),(0,.011)):
            p.b(a,.002,b,.004,.003,.007,'Carbon','Socket aperture')
        p.b(i*.018,.004,.022,.011,.006,.018,'Bone','Switch')
        p.b(i*.017,.008,.032,.012,.002,.0026,'Red','Live indicator')

def alarm(f,u,d,z):
    f.b(u,d+.013,z,.102,.037,.114,'Red','Call point',.003)
    f.b(u,d+.035,z,.064,.009,.038,'Cloud','Reset cover')
    f.b(u,d+.041,z,.033,.003,.011,'Ink','Caption')
    f.b(u,d+.036,z-.041,.088,.011,.006,'Berry','Latch')
    f.button(u+.028,d+.035,z+.036,.004,.004,'Signal','Test light',8)

def extinguisher(f):
    f.post(0,0,.384,.082,.516,'Red','Extinguisher',18)
    f.post(0,0,.631,.082,.056,'Red','Shoulder',18,.024)
    f.post(0,0,.669,.024,.044,'Bronze','Valve',10)
    f.post(0,0,.145,.087,.043,'Grommet','Foot',18)
    f.post(0,0,.538,.083,.033,'Black','Band',18)
    f.b(-.049,0,.709,.152,.041,.016,'Red','Lever')
    f.run([(.02,0,.664),(.083,0,.686),(.126,0,.631),(.128,0,.541),(.116,.021,.452)],.009,'Cable','Hose')
    f.post(.116,.021,.398,.026,.119,'Carbon','Horn',9,.015)
    f.b(0,.08,.405,.104,.014,.177,'Letter','Instructions')
    f.lines(.001,.088,.421,.081,.106,6,seed=22)
    f.b(0,-.136,.379,.204,.069,.122,'Steel','Wall bracket')

def structure():
    group('02 • Piers and absorbers')
    for j,y in enumerate(MAIN):
        for s in sides():
            x=s*PIER
            w,t=.778,1.146
            box(x,y,HEIGHT/2-.005,w,t,HEIGHT+.01,'Lime','Main pier',.005)
            box(x,y,.066,w+.038,t+.038,.132,'Chalk','Painted plinth')
            box(x,y,.133,w+.059,t+.059,.031,'Bone','Reed')
            box(x,y,4.437,w+.053,t+.044,.036,'Chalk','Abacus')
            for i in (-1,1):
                if j==0 and i<0 or j==4 and i>0:continue
                p=Frame(x,y-i*.573,a=pi if i<0 else 0)
                for h in (1.55,2.874):
                    pad(p,0,.003,h,.614,1.226,COVERS[(j+int(h)+i)%3])
            if j in(1,2,3):
                p=Frame(x-s*.39,y,a=-s*pi/2)
                if j!=3:
                    for h in (1.55,2.874):pad(p,0,.001,h,.789,1.226,COVERS[(j+1)%3])
                socket(p,-.242,.001,.339)
                p.b(0,.014,.255,1.098,.028,.045,'Ivory','Service trunk')
    # The back transverse member has two extra supports on the 2023 plan.
    for s in sides():
        x=s*3.34
        y=MAIN[1]
        box(x,y,2.365,.546,.681,4.73,'Lime','Rear pier',.005)
        box(x,y,.069,.586,.716,.138,'Bone','Plinth')
        box(x,y,.137,.592,.721,.021,'Chalk','Reed')
        for j in sides():
            p=Frame(x,y-.3405*j,a=pi if j<0 else 0)
            for h in(1.55,2.874):pad(p,0,.002,h,.432,1.222,COVERS[(s+j)%3])
            socket(p,.023,.003,.337)
    group('03 • White walls and services')
    # Extend the plaster surface across the retained half-bay at the
    # approach. The original brickwork is 160 mm behind this lining.
    for s in sides():
        x,X=sorted((s*WALL,s*11.566))
        slab(x,X,ENTRY,BAY0,-.012,HEIGHT,'Lime','Corner return')
        q=Frame(s*WALL,.5*(ENTRY+BAY0),a=-s*pi/2)
        q.b(0,.019,.068,BAY0-ENTRY,.044,.136,'Chalk','Skirting')
        q.b(0,.023,.142,BAY0-ENTRY,.052,.019,'Ivory','Skirting bead')
    # A supported infill wall above the opening. The other return and
    # lining are made in the Whistler arrival layer.
    slab(-11.56,11.56,END,55.021,-.017,HEIGHT+.04,'Lime','Blind end wall')
    for s in sides():
        lo,hi=sorted((s*.873,s*11.55))
        slab(lo,hi,ENTRY-.116,ENTRY+.004,-.019,HEIGHT+.021,'Lime','Return to the corridor')
        f=Frame(s*3.691,ENTRY+.004,a=pi)
        for z,h,d,m in ((.104,.19,.035,'Chalk'),(.199,.021,.046,'Bone'),(.262,.084,.029,'Cloud')):
            f.b(0,d/2,z,5.69,d,h,m,'Painted rail')
        for j in range(5):
            u=(j-2)*1.034
            for i,h in enumerate((1.55,2.874)):
                pad(f,u,.003,h,.708,1.221,COVERS[(s*j+i)%3])
        for u in (-1.032,1.028):socket(f,u,.018,.305)
        alarm(f,s*2.593,.003,1.283)
    slab(-.873,.873,ENTRY-.116,ENTRY+.004,2.587,HEIGHT+.022,'Lime','Transom')
    for s in sides():
        x=s*8.972;f=Frame(x,ENTRY+.004,a=pi)
        for i in range(3):
            for j,h in enumerate((1.55,2.874)):pad(f,1.202*(i-1),.001,h,.756,1.221,COVERS[(s*i+j)%3])
        f.b(0,.017,.084,4.031,.038,.167,'Bone','Skirt')
    f=Frame(-9.261,END)
    for i in range(4):
        for j,h in enumerate((1.55,2.874)):
            pad(f,(i-1.5)*.91,.002,h,.699,1.221,COVERS[(j+i)%3])
    f.b(0,.019,.081,4.142,.039,.162,'Ivory','Skirting')
    for u in (-1.253,1.253):socket(f,u,0,.347)
    extinguisher(f.at(-1.45,.156))
    extinguisher(Frame(10.728,ENTRY+.149,a=pi))
    for s in sides():
        for j in (0,1,2):
            p=Frame(s*WALL,BAY0+(j+1)*PITCH,a=-s*pi/2)
            if not (j==2 and s>0):
                pad(p,0,.006,1.521,.564,1.219,COVERS[j])
                pad(p,0,.006,2.854,.564,1.219,COVERS[(j+1)%3])
                socket(p,.0,.001,.338)

def canopy():
    group('04 • Suspended ceiling and ducts')
    slab(-11.46,11.46,ENTRY-.063,END+.022,HEIGHT+.021,HEIGHT+.107,'Putty','Suspended field')
    # Individual 1200 by 600 acoustic rafts and the narrow end cuts.
    width=2*WALL/19
    pitch=(END-ENTRY)/27
    for i in range(19):
        x=(i-9)*width
        for j in range(27):
            y=ENTRY+(j+.5)*pitch
            box(x,y,HEIGHT+.0115,width-.009,pitch-.008,.028,
                'Ceiling' if (i+53*j)%23 else 'Chalk','Mineral tile')
    for i in range(1,19):
        box((i-9.5)*width,(ENTRY+END)*.5,HEIGHT+.002,.014,END-ENTRY,.009,'Chalk','T grid')
    for j,y in enumerate(MAIN):
        box(0,y,4.613,22.784,.334,.294,'Lime','Cross beam')
        box(0,y,4.48,22.784,.345,.041,'Chalk','Beam soffit')
        for s in sides():box(0,y+s*.174,4.574,22.786,.013,.027,'Bone','Edge shadow')
    for s in sides():
        for x,t in ((s*PIER,.454),(s*11.267,.257)):
            box(x,(END+ENTRY)/2,4.583,t,END-ENTRY,.346,'Lime','North and south bearers')
            box(x,(END+ENTRY)/2,4.419,t+.019,END-ENTRY,.041,'Chalk','Fillet')
    # Supply grilles, four-way diffuser blades and extract slots.
    for i,y in enumerate(ROWS):
        for s in sides():
            gx=s*(7.895 if i%2 else 3.375)
            box(gx,y,4.73,.592,.584,.024,'Ivory','Supply rim')
            box(gx,y,4.711,.488,.483,.015,'Nickel','Supply opening')
            for j in range(4):
                a=.433-j*.091
                z=4.693-j*.014
                for k in sides():
                    box(gx+.5*a*k,y,z,.049,a+.049,.018,'Ivory','Diffuser vane')
                    box(gx,y+.5*a*k,z,a-.049,.049,.018,'Chalk','Diffuser vane')
            box(gx,y,4.643,.126,.127,.02,'Chalk','Centre')
            for d in sides():
                x=s*(8.921+.187*d)
                box(x,y+.727,4.714,.036,1.065,.019,'Putty','Ventilation slot')
                box(x,y+.73,4.702,.014,1.038,.011,'Nickel','Slot')
        for x in (-2.382,2.382):
            O.post(x,-y+.871,4.722,.101,.037,'Chalk','Safety cover',18)
            O.post(x,-y+.871,4.698,.065,.023,'WhiteMetal','Detector',14)
            O.post(x,-y+.871,4.675,.046,.03,'Ivory','Detector',12)
            O.post(x+.018,-y+.871,4.659,.005,.004,'Warning','Status LED',8)
    # The iris of a ceiling projector must stay clear of pendant lights.
    for i,x in enumerate((-4.211,4.211)):
        box(x,52.294,4.665,3.082,.043,.054,'SatinBlack','Lighting track')
        for j in range(3):
            p=Frame(x+(j-1)*1.272,52.294)
            p.post(0,0,4.608,.037,.16,'SatinBlack','Track post')
            p.wire((0,0,4.551),(0,-.103,4.384),.063,'Carbon','Spot',12)
            p.wire((0,-.103,4.384),(0,-.112,4.366),.052,'Opal','Spot lens',12)

def dishes():
    # Shallow, faceted suspended bowls visible in UCL Laws' dinner image.
    with kit('Opaline dish'):
        q=P
        q.post(0,0,.246,.103,.036,'Chalk','Rose',24)
        q.post(0,0,.203,.046,.099,'Nickel','Collar',16)
        q.post(0,0,.091,.008,.176,'Steel','Pendant stem',8)
        for i in range(3):
            a=tau*i/3
            q.wire((.050*cos(a),.050*sin(a),.219),(.315*cos(a),.315*sin(a),-.008),.0033,'Pewter','Wire',6)
        # A rolled chrome lip, up-lighting and fluted silver scallops around a warm diffuser.
        q.post(0,0,-.028,.396,.058,'Pewter','Rim',40,.412)
        q.post(0,0,-.004,.402,.014,'Chrome','Lip',40)
        q.post(0,0,.006,.371,.017,'Milk','Upper glass',36)
        q.post(0,0,-.081,.32,.079,'Steel','Spun housing',36,.399)
        q.post(0,0,-.126,.276,.033,'WhiteMetal','Reveal',36,.327)
        q.post(0,0,-.154,.211,.038,'Opal','Glass',28,.291)
        q.post(0,0,-.179,.122,.016,'Opal','Lens',28,.216)
        q.post(0,0,-.19,.056,.014,'Opal','Lens',26,.129)
        q.post(0,0,-.192,.031,.027,'Pewter','Nut',10)
        for j in range(36):
            a=tau*j/36;v=cos(a),sin(a)
            q.wire((.402*v[0],.402*v[1],-.049),(.306*v[0],.306*v[1],-.139),.0064,
                   'PolishedSteel','Flute',5,.004)
        q.ring(0,0,-.048,.405,.007,'Chrome','Rolled lip',32,5)
    group('05 • Ribbed bowl pendants')
    for i,y in enumerate(ROWS):
        for x in COLS:
            if x>8 and i==3:continue
            position('Opaline dish',x,y,BOWL)

def build():
    boards()
    structure()
    canopy()
    dishes()
