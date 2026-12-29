"""Gordon Street double entrance, sheltered canopy and reception.
Door clearances and counter heights refer to AccessAble, Student Centre London.
Positions and the detailing of the door assemblies are fitted from photographs.
"""
from student16_parts import *
from student16_gordon import glazed,HEAD

WIDTH=1.700
MARK=1.200
COUNTER=1.060
LOW=.760
OUTER=86.865
INNER=84.521
HEIGHT=2.486
PLINTH=G+.013

def canopy():
    grp('02 Gordon Square / Two-storey reveal')
    for s in (-1,1):
        u=X+s*(W/2-.069)
        box(u,87.512,(G+HEAD)/2,.139,1.731,HEAD-G,'Cast','Precast reveal')
        box(u-s*.073,88.334,3.365,.016,.117,6.609,'Milk','Eased arris')
        for z in (2.464,4.073,6.374):
            box(u-s*.070,87.553,z,.005,1.552,.009,'Joint','Horizontal pour')
        box(u-s*.076,87.024,2.574,.022,.093,4.972,'Frame','Glazing jamb')
        for y in (87.171,87.933):
            for z in (.297,2.181,4.315,6.045):
                rod((u-s*.064,y,z),(u-s*.072,y,z),.018,'Joint','Tie',12)
                rod((u-s*.072,y,z),(u-s*.073,y,z),.011,'Clay','Recessed plug',10)
    box(X,87.629,HEAD-.019,W-.119,1.588,.041,'Fossil','High soffit')
    box(X,87.644,4.012,W-.241,1.784,.131,'Anodised','Canopy')
    box(X,87.669,3.928,W-.237,1.725,.069,'Matte','Underside')
    for j in range(7):
        u=X+(j-3)*.849
        box(u,87.684,3.891,.844,1.641,.034,'Patinated' if j%2 else 'Manganese','PPC soffit panel')
    for j in range(4):
        u=X+(j-1.5)*1.397
        cyl(u,87.772,3.869,.073,.02,'Deep','Aperture',18)
        cyl(u,87.772,3.857,.055,.018,'Glow','Recessed downlight',18)
        torus(u,87.772,3.857,.064,.0065,'Brass')
    box(X,88.552,4.012,W-.202,.126,.254,'Anodised','Folded canopy edge')
    for z in (3.896,4.131):
        box(X,88.608,z,W-.233,.036,.017,'Hot','Returned edge')
    for i in (-2,-1,1,2):
        box(X+i*1.073,88.615,4.014,.006,.006,.214,'Seal','Cover joint')
    # Letters are raised meshes, also present in the stand-alone glTF.
    front(X,88.617,3.939,'Student Centre',.196,'Letter','Brushed lettering',.008,.041)
    for a,b,count in ((G+HEIGHT+.206,3.891,4),(4.082,HEAD-.039,5)):
        for j in range(count):
            u=X+(j/count-.5)*(W-.268)
            glazed(u,u+(W-.268)/count,a,b,86.834,'Neutral','Door overlight')
            if count==5:
                box(u+.043,86.943,(a+b)/2,.092,.245,b-a,'Hot','High transom rib')
    # Level marker and tactile lettering are arranged near the intercom.
    for s in (-1,1):
        x=X+s*(W/2-.154)
        p=Plane(x,87.428,G,-s*pi/2)
        p.b(0,0,1.493,.447,.031,.75,'Chief','Entry sign')
        p.b(0,-.018,1.285,.367,.007,.007,'Hot','Rule')
        for txt,size,h in [('UCL',.131,1.706),('Student',.076,1.503),('Centre',.076,1.421)]:
            front(*p.p(0,-.019,h),txt,size,'Enamel','Entry lettering',.002,.021,p.a)
        for j in range(7):
            u=-.105+.034*j
            for k in (0,2 if j%2 else 1):
                p.dot(u,-.023,1.222-.012*k,.004,'Dove','Tactile dots',6,3)

def doorway(y,outer):
    grp('02 Gordon Square / Sliding doors and weather mat')
    z=PLINTH;h=HEIGHT
    for s in (-1,1):
        # 1.70 m measured clear between the two retracted leading edges.
        ledge=X+s*WIDTH/2
        centre=ledge+s*.464
        start=X+s*.919;edge=X+s*2.916
        win=Plane(centre,y+.124,z)
        win.b(0,0,h/2,.912,.026,h-.106,'LowIron','Retracted sliding leaf')
        for a in (-1,1):
            win.b(a*.438,0,h/2,.052,.085,h-.019,'Anodised','Meeting stile')
            win.b(a*.459,.012,h/2,.008,.044,h-.083,'Seal','Seal')
            win.b(a*.408,.042,h/2,.012,.019,h-.082,'Hot','Raised nib')
        for q in (.077,h-.066):
            win.b(0,0,q,.863,.107,.111,'Matte','Door rail')
            win.b(0,.058,q+.022,.819,.015,.016,'Brushed','Door edge')
        for q in (1.071,1.442):
            for i in range(8):
                win.b((i-3.5)*.097,.015,q,.043,.004,.045,'Letter','Manifestation')
        # Fixed sidescreens behind the moving leaves.
        for a,b in ((.938,1.854),(1.854,2.971)):
            u,v=sorted((X+s*a,X+s*b))
            glazed(u,v,z+.019,z+h,y,'Neutral','Fixed sidescreen')
            for q in (1.071,1.442):
                for i in range(7):
                    box(u+(i+.5)*(v-u)/7,y+.021,z+q,.041,.004,.043,'Enamel','Sandblast')
        box(start,y-.012,z+h/2,.093,.211,h,'Patinated','Fixed box jamb')
        box(edge+s*.034,y-.039,z+h/2,.121,.194,h,'Matte','Outer post')
        for q in (.092,h-.124):
            box(ledge+.164*s,y+.082,z+q,.378,.054,.036,'Pewter','Roller guide')
        for zz in (.094,.364,2.124,2.409):
            win.c(s*.423,-.053,zz,.008,.013,'Brushed','Roller stop',7)
    box(X,y+.052,z+h+.084,5.988,.387,.184,'Manganese','Operator lintel')
    for h0,d in ((-.016,.224),(.032,.252),(.152,.246)):
        box(X,y+d,z+h+h0,5.896,.043,.022,'Hot','Operator cover')
    for s in (-1,1):
        box(X,y+.058+s*.237,z+h+.108,.375,.102,.107,'Deep','Safety sensor')
        box(X,y+.058+s*.282,z+h+.087,.247,.028,.047,'Spandrel','Optical edge')
        if s>0:dot(X+.154,y+.351,z+h+.114,.006,'Indicator','Status light',8,4)
    box(X,y+.088,z-.006,2.111,.312,.011,'Inox','Threshold')
    for j in range(6):
        box(X,y-.025+j*.043,z+.001,1.995,.009,.004,'Mat','Guide groove')
    if not outer:
        for s in (-1,1):
            x=X+s*2.892
            box(x,(INNER+OUTER)/2,z+h/2,.028,OUTER-INNER,h-.086,'LowIron','Lobby return')
            for q in (.084,h-.052):
                box(x,(INNER+OUTER)/2,z+q,.119,OUTER-INNER,.095,'Anodised','Lobby channel')
            x=X+s*1.787
            box(x,y-.211,z+h+.021,.439,.051,.169,'Chlorophyll','Exit sign')
            front(x,y-.239,z+h-.018,'EXIT',.104,'Letter','Exit lettering',.003,.03,0)
        box(X,(INNER+OUTER)/2,z+h+.187,5.946,OUTER-INNER,.063,'Matte','Lobby lid')
        for i in range(4):
            u=X+(i-1.5)*1.362
            box(u,(INNER+OUTER)/2,z+h+.147,1.357,OUTER-INNER-.197,.024,'Patinated','Metal lining')
            cyl(u,85.74,z+h+.132,.062,.026,'Fresh','Mat light',14)
        # A weather-protected walk. Leave the narrow guide recesses exposed.
        box(X,85.672,G+.004,4.893,1.942,.012,'Rubber','Matting')
        for j in range(44):
            v=84.741+.043*j
            box(X,v,G+.011,4.857,.034,.007,'Mat','Tufted rib')
            box(X,v+.018,G+.012,4.869,.005,.007,'Brushed','Scraper')
        for x in (X-2.449,X+2.449):
            box(x,85.684,G+.009,.034,1.964,.016,'Pewter','Mat trim')

def bollards():
    # AccessAble records an intercom at 1.20 m. Its controls are represented
    # only as unlabelled architectural joinery, a grille and push plate.
    grp('02 Gordon Square / Protective posts')
    for s in (-1,1):
        x=X+1.282*s;y=87.912;h=G+MARK
        cylinder=.079
        box(x,y,G+.622,.206,.151,1.244,'Brushed','Intercom post',b=.007)
        box(x,y+.074,h-.062,.172,.011,.241,'Chief','Inset panel')
        box(x,y+.082,h-.051,.138,.008,.186,'Matte','Flush face')
        box(x,y+.076,h-.619,.148,.009,.032,'Hot','Joint')
        box(x,y+.076,h-.784,.148,.009,.032,'Hot','Joint')
        box(x,y,h+.038,.219,.162,.024,'Silver','Cap',b=.003)
        for i in range(4):
            box(x,y+.087,h-.113+i*.012,.077,.006,.005,'Void','Perforations')
        rod((x,y+.081,h),(x,y+.096,h),.031,'Inox','Button rim',16)
        rod((x,y+.096,h),(x,y+.099,h),.022,'Matte','Button',16)
        dot(x+.056,y+.086,h,.006,'Indicator','Confirmation',6,4)
        box(x,y,G+.031,.242,.189,.051,'Pewter','Foot')
        for i in (-1,1):
            for j in (-1,1):cyl(x+i*.091,y+j*cylinder,G+.057,.011,.014,'Inox','Fixing',6)
    for j in range(5):
        u=X+(j-2)*1.168
        for i in range(3):
            v=87.354+i*.422
            box(u,v,G+.005,1.163,.418,.011,'Grey' if (i+j)%2 else 'Ivory','Sheltered floor')
    for x in (X-2.981,X+2.981):
        box(x,87.628,G+.008,.087,1.644,.012,'Matte','Drain channel')
        for j in range(25):
            box(x,86.857+j*.064,G+.016,.071,.011,.006,'Brushed','Channel grille')

def reception():
    grp('03 The forum / Reception')
    # The support-service desk on level 1 is a separate piece of furniture.
    # Here the original screen, signs and computer terminals stay in place.
    x=28.929;y=78.362
    box(x,y,G+.074,3.935,.726,.148,'Matte','Shadow plinth')
    box(x,y,G+.568,4.063,.824,.867,'Umber','Reception carcass')
    for j in range(47):
        u=x+(j-23)*.086
        box(u,y+.417,G+.574,.069,.064,.839,'Sawn' if j%4 else 'Flax','Oak fluting')
    for s in (-1,1):
        box(x+s*2.026,y,G+.576,.052,.826,.892,'Sawn','End panel')
    box(x,y,G+COUNTER-.03,4.154,.986,.06,'Milk','Solid surface worktop',b=.008)
    box(x,y+.444,G+COUNTER-.075,4.046,.027,.014,'Tape','Low counter light')
    box(x,y+.462,G+.567,2.081,.04,.374,'Frame','Desk name panel')
    front(x,y+.484,G+.489,'Reception',.203,'Letter','Reception lettering',.004,.028)
    # Lower end with knee clearance and modesty panel.
    x=31.627
    box(x,y,G+LOW-.026,1.219,.981,.052,'Milk','Lowered counter',b=.006)
    box(x+.561,y,G+.355,.089,.929,.711,'Sawn','Counter gable')
    box(x,y-.368,G+.404,1.066,.057,.579,'Flax','Back panel')
    box(x+.561,y,G+.056,.103,.942,.111,'Matte','Metal shoe')
    box(x+.491,y+.411,G+.414,.069,.057,.576,'Edge','Oak stile')
    for i in range(2):
        box(x-.303+i*.317,y+.029,G+LOW+.006,.229,.301,.012,'Paper','Information leaflet',r=.107*i)
        # Original embossed information cards. A simplified campus diagram
        # and registration bars are legible at the reception close-up.
        f=Plane(x-.303+i*.317,y+.029,G+LOW+.0121,pi+.107*i)
        f.b(0,.084,.00032,.213,.083,.00049,'SteelBlue'if not i else 'Teal','Flyer header')
        print_face(f,.067,.080,.00069,'UCL',.024,'Letter','Flyer',.00031)
        for j in range(3):
            f.b(-.051,.074+j*.009,.00073,.076+j*.007,.0048,.00049,'Enamel','Flyer heading')
        for j in range(6):
            f.b(-.057,-.009-j*.017,.00042,.062+.014*sin(j*1.57),.0033,.00066,
                'Pencil'if j%3 else 'Wine','Flyer text')
        if i==0:
            for j in range(6):
                f.b(.021+j*.012,-.048,.00041,.0054,.043,.00062,'AzureInk','Portico')
            for v in (-.076,-.081,-.022):
                f.b(.051,v,.00039,.086,.0034,.00058,'BlueGrey','Plinth')
            for s in (-1,1):
                f.bar((.051+s*.044,-.021,.00039),(.051,-.009,.00039),.003,.0006,'AzureInk','Pediment')
        else:
            for j in range(4):
                for r in range(3):
                    f.b(.024+r*.028,-.008-j*.029,.00038,.017,.018,.00054,
                        ('Blue','Honeybee','Mint','SteelBlue')[(j+r)%4],'Plan symbol')
        for j in range(4):
            f.b(0,-.1507,-.0015-j*.00233,.207,.0015,.00061,'Teal','Binding')
    # A shallow lipped tray behind the leaflets and a loose graphite pen.
    box(x-.133,y-.243,G+LOW+.0022,.514,.078,.0045,'Canvas','Pen rest')
    for v in (y-.284,y-.203):box(x-.133,v,G+LOW+.008,.517,.005,.015,'Frame','Tray lip')
    for i in (0,1):
        u=x-.269+i*.232
        rod((u-.066,y-.244,G+LOW+.01),(u+.067,y-.226,G+LOW+.01),.0053,'SteelBlue','Pen',8)
        rod((u+.058,y-.227,G+LOW+.01),(u+.073,y-.225,G+LOW+.01),.0057,'Inox','Pen clip',9,.0011)
    # Paired downlights under the gallery above the desk.
    for i in range(3):
        u=27.337+i*1.447
        cyl(u,y+.723,2.578,.097,.035,'Matte','Desk downlight',16)
        cyl(u,y+.723,2.558,.072,.011,'Glow','Desk lens',16)
        cyl(u,y+.723,2.633,.025,.101,'Matte','Stem',8)

def build():
    canopy();doorway(OUTER,True);doorway(INNER,False);bollards();reception()

