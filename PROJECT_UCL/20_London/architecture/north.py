"""North campus plug-in for the 20_London assembly. Build after 19_Campus/wilkins_inside.
See ../research/north.md for source evidence, local camera guide and survey limits.
"""
import geo
from campus_api import excavate
from north_parts import PALETTE,apply_materials
EXCLUDE={40269405,847530492,50059491,40205767,847530475}
OLD={'10 Central Campus / '+i for i in ('Kathleen Lonsdale Building','Physics Building','Physics • Ramsay upper level','25 Gordon Street')}
SLADE='04 Quadrangle / North Wing'
JUNCTION='03 Wilkins / North Junction'
LINING='20 Wilkins / 10 Cloisters / North Cloisters'
def omit(group,name,mat,center,size):
    if group in OLD:return True
    x,y,z=center
    if group==SLADE and -42.35>x>-45.77 and abs(y+20.77)<1.562 and z<1.665:
        if name in ('Porch treads','Cheek coping') or (name=='Profile' and mat=='iron' and abs(abs(y+20.77)-1.4)<.023):return True
    if group==SLADE and -46.18<x<-45.123 and abs(y+20.77)<.93 and .74<z<3.218:
        if name in ('Entry reveal','Double door','Panel bolection','Fielded panel','Pull plate') or mat=='brass':return True
    if group==JUNCTION and -55.22<x<-52.27 and 22.51<y<28.933 and .71<z<4.69 and size[0]<3.27:return True
    return False

def prepare():
    # The original masonry is partitioned on creation, before windows and prototype instances compile.
    excavate(JUNCTION,(-55.362,14.177,.636,-52.176,29.348,4.682))
    excavate(JUNCTION,(-52.24,14.484,.636,-50.477,16.543,3.744))
    excavate('03 Wilkins / North Cloister',(-51.38,14.479,.636,-50.477,16.543,3.744))
    excavate(SLADE,(-74.47,-34.05,.546,-63.83,-11.57,10.926))
    excavate(SLADE,(-52.63,-22.632,.546,-46.776,-18.908,6.248))
    excavate(SLADE,(-65.446,-38.462,.546,-51.144,-10.107,6.248))
    excavate(SLADE,(-51.219,-21.588,.546,-45.295,-19.952,3.232))

def connect_wilkins():
    """Open just the existing 95 mm lobby lining without modifying the 009 source files.
    Identifies a known axis-aligned box by all eight corner coordinates and its collection.
    Other cuts belong in prepare(), which only runs during the old envelope build.
    """
    from north_parts import Frame
    y0,y1=14.514,16.498
    for (proto,group,mat,smooth,bevel),(positions,indices,starts,name) in list(geo.DATA.items()):
        if proto or group!=LINING or mat!='wallIvory':continue
        points=[(x,y,z)for z in (.704,5.024)for x,y in ((-50.588,6.97),(-50.493,6.97),(-50.493,22.776),(-50.588,22.776))]
        for i in range(0,len(positions)-23,3):
            if abs(positions[i]+50.588)>.00005:continue
            if all(abs(positions[i+3*j+k]-p[k])<.00005 for j,p in enumerate(points) for k in range(3)):
                for j in (2,3,6,7):positions[i+3*j+1]=y0
                geo.group('43 Physics / 04 North Cloister link')
                f=Frame()
                for y,Y,z in ((y1,22.776,.704),(y0,y1,3.711)):
                    f.slab('Retained lining',-50.588,-50.493,y,Y,z,5.024,'wallIvory')
                print('NORTH • Wilkins lining connected',flush=True)
                return True
    return False

def build():
    import north_klb,north_physics,north_slade
    north_klb.envelope();north_klb.outside_views();north_klb.inside()
    north_physics.build()
    north_slade.build()
    # Camera-specific exposure values for the narrow shaded court and white galleries.
    from campus_api import CAMERAS
    for i,ev in ((135,-.12),(136,-.27),(139,.55),(146,.58),(234,-.31),(235,-.15)):
        CAMERAS[i]['ev']=ev
    for i,focus,stop in ((135,3.27,6.3),(143,2.24,5.6),(235,2.12,6.3)):
        CAMERAS[i].update(focus=focus,aperture=stop)
