"""Bath Street • a lower-ground study of the Joint Library, pre-transfer, 2023.
See research/L06.md. The long case, reception and stack aisle are the three
photographic controls. No hospital, office or real records are modelled.
"""
from math import pi,tau,cos,sin
import random
from l06_joinery import (F,materials,kit,entrance,ceiling,tiles,perimeter,desk,pc,seat,seq,
                         curve,shelf,placard,diffused,vent,sockets,folio,printer)
TITLE='Joint Library of Ophthalmology · Bath Street 2023'
ZH='眼科联合图书馆 · 2023 年巴斯街旧藏'
ADDRESS='Lower ground floor, UCL Institute of Ophthalmology, 11–43 Bath Street, London EC1V 9EL'
LONLAT=(-.09110,51.52734)
DATUM='2023 interpretation. Z=0 at the library entrance, +Y into the library. Address centroid only. Print collections relocated in 2026.'
PALETTE,STYLE=materials('L06',{
    'Wall':'f2f3f2','Oak':'d8a756','Maple':'dfb585','Plinth':'b9b9ba',
    'Lobby':'bda88e','Rug':'a09da3','Rug2':'9d9ca2','Rug3':'a6a3a7',
    'Pink':('c53679','fabric'),'Seat':'952754','Burgundy':('502736','paint'),
    'Case':('d9dace','paint'),'Trim':'63635e','Edge':('4a6c64',('glass',.173)),
    'CaseDoor':('e5f1f0',('glass',.031)),'GlassShelf':('dfecea',('glass',.044)),
    'Filter':('dc846e','paint'),'Vintage':('a8916d','paper'),
    'Patina':('786450',('metal',.4)),'Varnish':('622d19','wood'),
    'Bookcloth':('bd463e','fabric'),'Sepia':('d4b777','paper'),
    'Drum':('4a3239','paint'),'Copper':('bd7548','metal'),
    'Inlay':('ddc581','metal'),'Drop':('b8aec2','fabric'),
    'Gate':('a7b685','plastic'),'Wallpaper':('c7cbd6','paper'),
})
H=2.779
def finish(key,mat):
    # Coated, low-iron exhibition glazing and distinct cut edges. Ordinary
    # clear panes elsewhere deliberately keep the room finish defaults.
    weight={'l6CaseDoor':.14,'l6GlassShelf':.073,'l6Edge':.687}.get(key)
    if weight is None:return
    for n in mat.node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=weight
        elif n.type=='BSDF_PRINCIPLED':n.inputs['IOR'].default_value=1.46

PAPER='03 Bookstacks / Pre-transfer collection 2023'
ROUTES=['L06 • Vitrines and the joint collections','L06 • The central aisle to silent study',
        'L06 • A desk beyond the museum']
LOOK_END={ROUTES[0]:(-2.74,3.8,.964), ROUTES[1]:(3.164,13.16,1.074), ROUTES[2]:(-4.292,10.544,.796)}

# Museum studies. Shapes refer to the public display as seen through its glazing.
# The small objects are stationary, stylised optical silhouettes only.
def polar(f,a,x,z):return (x*cos(a),x*sin(a),z)
def specimen_base(f):
    f.rnd('Mahogany mount',0,.026,.021,.362,.204,.042,.015,'Varnish',.004)
    f.rnd('Rebate',0,.022,.041,.334,.183,.012,.011,'Patina',.002)
    for side in (-1,1):
        f.col('Brass support',side*.136,.054,.052,.017,.013,'Brass')
        f.col('Stem',side*.136,.054,.169,.005,.236,'Patina')
    f.b('Rail',0,.052,.265,.319,.021,.014,'Patina',.003)
    for x in (-.17,-.128,.106):
        f.tube('End cap',(x,.054,.265),(x+.019,.054,.265),.017,'Brass',20)
    f.col('Stand',.011,.054,.327,.011,.137,'Patina')
    f.tube('Pillar',(.016,.054,.248),(.016,.054,.474),.006,'Brass')
    for r,h in ((.066,.464),(.037,.51)):
        f.ring('Adjuster',.016,.041,h,r,.0038,'Brass',21,7)
        f.tube('Facing',(.016,.038,h),(.016,.049,h),.97*r,'Frost',21)
    f.b('Carrier',.016,.042,.467,.153,.018,.011,'Patina',.003)
    f.tube('Decorative balance',(-.086,.042,.247),(-.086,.038,.176),.009,'Brass')
    f.col('Counterweight',-.086,.042,.173,.027,.075,'Patina',16,.021)
    f.path('Scroll',curve((-.085,.043,.13),(-.117,-.02,.115),(-.096,.007,.052),(-.146,-.002,.047)),.003,'Varnish')

def lensset(f):
    f.rnd('Ebonised stand',0,0,.023,.393,.251,.036,.028,'Dark',.004)
    f.b('Chamfer',0,.028,.045,.327,.167,.019,'Varnish',.003)
    f.col('Pedestal',0,.013,.18,.025,.285,'Patina',16)
    f.col('Collar',0,.013,.131,.043,.043,'Brass',18)
    f.b('Display frame',0,0,.376,.325,.059,.338,'Drum',.009)
    f.b('Inset',0,-.034,.376,.285,.012,.302,'Black',.002)
    f.b('Inner strip',0,-.042,.414,.29,.005,.192,'Varnish')
    for x in (-.072,.072):
        f.tube('Pink filter',(x,-.044,.424),(x,-.051,.424),.059,'Filter',24)
        f.ring('Bezel',x,-.053,.424,.062,.004,'Brass')
        f.ring('Cap ring',x,-.054,.424,.056,.0016,'Copper',32,6)
        for j in range(30):
            a=tau*j/30
            f.tube('Calibration tick',(x+.061*cos(a),-.058,.424+.061*sin(a)),
              (x+(.069 if j%5==0 else .065)*cos(a),-.058,.424+(.069 if j%5==0 else .065)*sin(a)),.00072,'Inlay',5)
        f.tube('Pink scale',(x,-.045,.298),(x,-.052,.298),.028,'Red',21)
        f.ring('Rim',x,-.053,.298,.029,.002,'Brass')
        f.col('Post',x,.022,.581,.004,.114,'Polish',8)
        f.ring('Filter',x,.013,.636,.056,.003,'Patina',21,7)
        f.tube('Optical glass',(x,.014,.636),(x,.02,.636),.053,'Clear',22)
        f.tube('Brass saddle',(x-.04,.017,.585),(x+.04,.017,.585),.004,'Brass',8)
        f.tube('Clasp',(x,.007,.585),(x,.024,.585),.0072,'Polish',13)
    for x in (-.142,.142):
        for z in (.228,.524):
            f.tube('Washers',(x,-.028,z),(x,-.045,z),.007,'Copper',16)
            f.b('Slot',x,-.046,z,.008,.001,.001,'Patina')
    f.b('Number plate',0,-.044,.235,.114,.003,.021,'Brass')
    f.txt('No. 3',0,-.047,.236,.014,'Ink')
    f.b('Stop',0,0,.563,.371,.039,.024,'Brass',.004)
    for k in (-1,1):
        f.tube('Pillar',(k*.163,.013,.226),(k*.163,.013,.567),.009,'Patina')
        f.ball('Finial',k*.163,.013,.578,.016,'Inlay')

def microscope(f):
    f.rnd('Black plinth',0,.013,.018,.183,.192,.029,.034,'Dark',.003)
    f.rnd('Foot',0,.022,.034,.152,.15,.012,.021,'Patina',.002)
    f.path('Arch',curve((0,.046,.04),(0,.122,.21),(0,.068,.228),(0,.024,.22),13),.018,'Brass',12)
    f.b('Table',0,-.018,.127,.141,.087,.009,'Dark',.002)
    f.tube('Main barrel',(0,-.039,.159),(0,.024,.3),.025,'Brass',18)
    f.tube('Eye barrel',(0,.024,.3),(0,.045,.354),.0128,'Patina',19)
    f.tube('Lip',(0,.042,.346),(0,.045,.356),.022,'Patina',18)
    f.tube('Bezel',(-.037,.028,.229),(.037,.028,.229),.015,'Patina')
    for x in (-.045,.045):
        f.tube('Adjuster',(x-.004,.028,.229),(x+.004,.028,.229),.024,'Brass',19)
        for a in seq(0,1.996*pi,11):
            f.tube('Grip',(x-.004,.028+.024*cos(a),.229+.024*sin(a)),
                (x+.004,.028+.024*cos(a),.229+.024*sin(a)),.001,'Inlay',5)
    f.col('Mirror pivot',0,-.021,.058,.005,.061,'Patina')
    f.tube('Mirror',(0,-.021,.082),(0,-.024,.087),.029,'Polish',16)

def glasses(f):
    for sign in (-1,1):
        x=sign*.045
        f.ring('Frame',x,-.014,.044,.035,.0017,'Brass',24,6)
        f.tube('Lens',(x,-.014,.044),(x,-.012,.044),.034,'Clear',24)
        f.path('Bent temple',[(x*1.734,-.011,.055),(x*1.734,.093,.041),(x*1.594,.127,.004)],.0019,'Varnish')
        f.tube('Prop',(x,-.012,0),(x,-.012,.01),.002,'Brass')
    f.path('Bridge',curve((-.012,-.014,.059),(-.009,-.014,.067),(.009,-.014,.068),(.012,-.014,.059),7),.0019,'Brass')

def optical_plate(f):
    f.b('Antique mount',0,-.009,0,.662,.02,.47,'Varnish',.004)
    f.b('Mount bevel',0,-.022,0,.64,.009,.447,'Gilt',.002)
    f.b('Paper',0,-.029,0,.631,.005,.44,'Paper')
    for n in range(11):
        x=(n-5)*.052
        f.tube('Historic optical rays',(x,-.033,.141),(-x*.42,-.033,-.08),.0012,'Oat',6)
        f.tube('Historic optical rays',(-x*.42,-.033,-.08),(-x*.91,-.033,-.14),.0012,'Oat',6)
    for x in (-.171,-.058,.058,.171):
        f.ring('Lens print',x,-.034,.066,.041,.0019,'Patina',21,6)
        f.ring('Lens rim print',x,-.034,.066,.033,.0012,'Oat',21,6)
    f.txt('O P T I C S',0,-.035,-.181,.022,'Ink')

def lenscase(f):
    f.rnd('Morocco travelling case',0,0,.017,.254,.153,.031,.011,'Varnish',.002)
    f.b('Velvet lining',0,0,.031,.238,.132,.006,'Drum')
    for j in range(2):
        for i in range(4):
            x,y=-.083+i*.055,-.032+j*.058
            f.col('Glass disc',x,y,.037,.023,.005,'Clear',17)
            f.tor('Circular setting',x,y,.039,.023,.0017,'Brass',20,6)
    f.b('Lid',0,.079,.097,.252,.012,.142,'Varnish',.003,(-.148,0,0))
    f.b('Lining',0,.072,.098,.229,.006,.123,'Sepia',.001,(-.148,0,0))
    f.ring('Seal',0,.064,.1,.036,.002,'Varnish',18,5)
    f.txt('LENSES',0,.059,.091,.012,'Ink')

def library_case(f):
    """Five linked glass bays. Offsets follow the angled photograph."""
    w=.956
    f.b('Low curb',0,-.247,.084,5*w+.04,.487,.168,'Case',.003)
    f.b('Foot shadow',0,-.492,.022,5*w+.033,.004,.035,'Liner')
    f.b('Back',0,-.021,1.151,5*w+.04,.042,2.278,'Soft')
    f.b('Header',0,-.24,2.324,5*w+.05,.517,.117,'Case',.004)
    for x in seq(-w*2.5,w*2.5,6):
        f.b('Divider',x,-.263,1.216,.011,.414,2.096,'GlassShelf')
        f.b('Trim',x,-.471,1.211,.003,.009,2.082,'Edge')
        f.b('Shelf track',x,-.05,1.23,.017,.012,2.09,'Steel')
    for i in range(5):
        q=f.at((i-2)*w)
        q.b('Display door',0,-.482,1.213,w-.006,.008,2.09,'CaseDoor')
        q.b('Socket trim',0,-.481,2.24,w-.004,.021,.037,'Satin',.002)
        q.b('Lighting rail',0,-.301,2.258,w-.033,.019,.019,'Tube')
        for x in seq(-.394,.394,5):q.tube('Glass bolt',(x,-.498,2.24),(x,-.511,2.24),.009,'Steel',14)
        q.tube('Round latch',(.453,-.485,1.144),(.453,-.498,1.144),.012,'Steel',12)
        q.b('Latch inset',.453,-.499,1.144,.002,.001,.009,'Trim')
        zs=([.168,1.22],[.168,.657,1.116,1.538,1.938],
            [.168,1.018,1.46,1.842],[.168,.766,1.245,1.72],[.168,.925,1.49,1.96])[i]
        for z in zs[1:]:
            q.b('Shelf',0,-.249,z-.005,w-.012,.409,.01,'GlassShelf')
            q.b('Glass edge',0,-.455,z-.005,w-.012,.002,.01,'Edge')
            for x in (-.459,.459):
                for y in (-.072,-.399):
                    q.b('Shelving pin',x,y,z-.015,.021,.016,.011,'Steel')
        for j,z in enumerate(zs):
            q.b('Card mount',-.156,-.409,z+.004,.151,.033,.007,'Patina',.001)
            q.b('Caption',-.156,-.416,z+.032,.149,.003,.057,'Paper',0,(-.45,0,0))
            for k in (-1,0,1):
                q.b('Card text',-.161,-.419-.005*k,z+.032-.011*k,.116-abs(k)*.013,.002,.003,'Patina')
        if i!=1:
            for v,(x,z) in enumerate(((-.221,1.813),(.205,1.516),(.188,.527),(-.237,.884))):
                if i==0 and z>1.03:continue
                placard(q.at(x,-.043,z),.217,.274,'Patina','COLLECTION',v%2)
        n=('EARLY OPTICS','SPECTACLES','LENSES','MICROSCOPY','REFRACTION')[i]
        q.sign(n,-.204,-.044,(1.106,1.894,2.112,2.098,1.89)[i],.442,.065,'Sepia','Ink',.66)
        if i==0:
            q.ins('Optical stand',.093,-.241,.169,.31,s=1.47)
            q.ins('Framed study',-.02,-.041,1.813)
            q.ins('Eyewear',-.221,-.262,1.22)
            q.ins('Lens box',.175,-.227,1.22,-.136)
        elif i==1:
            for j in range(2):
                q.ins('Lens box',.016,-.259,zs[j],-.177+.18*j,1.52)
                q.ins('Monograph 2',-.298,-.235,zs[j],.27)
            for j in (2,3,4):
                for k in (-1,0,1):
                    q.ins('Eyewear',k*.3,-.235,zs[j],k*.29,1.18)
        elif i==2:
            q.ins('Disc stand',0,-.2,.17,-.107,1.16)
            q.ins('Lens box',-.16,-.217,1.018,.23)
            q.ins('Eyewear',.203,-.231,1.018,-.11)
            for j in (2,3):
                for k in (-1,1):
                    q.ins('Lens box'if j==2 else'Eyewear',k*.207,-.247,zs[j],k*.189)
        elif i==3:
            q.ins('Optical stand',-.029,-.274,.17,.1,.95)
            for j in (1,2,3):
                for k in (-1,1):q.ins('Microscope',k*.185,-.237,zs[j],k*.7,.93+j*.064)
        elif i==4:
            q.ins('Disc stand',-.118,-.25,.169,.344,.85)
            q.ins('Microscope',.221,-.179,.169,-.72)
            q.ins('Lens box',-.2,-.178,.925,.31)
            q.ins('Microscope',.177,-.297,.925,-.31)
            for z in (1.49,1.96):
                q.ins('Lens box',-.203,-.28,z,-.127)
                q.ins('Eyewear',.13,-.275,z,.19)
        q.area('Cabinet strips',0,-.394,2.217,4.3,.814,.093,(0,-.146,.58),(1.,.944,.844))
        for k in (-1,1):
            q.b('Brushed retaining band',k*.465,-.433,1.198,.006,.007,2.054,'Steel')
        if i in (0,2,4):
            q.area('Recess wash',.011,-.468,1.442,1.7,.756,.077,(.011,-.176,.55),(.845,.901,1.))


def carts(f):
    for z in (.157,.524,.887):
        f.b('Return shelf',0,-.023,z,.717,.338,.018,'Plinth',.003)
        f.b('Lip',0,.139,z+.047,.717,.015,.095,'Grey',.002)
    for sign in (-1,1):
        x=sign*.368
        f.b('End shield',x,-.027,.52,.023,.344,.787,'Plinth',.004)
        f.path('Handle',[(x,-.18,.087),(x,-.18,.991),(x,-.145,1.043),
            (x,.11,1.043),(x,.146,.98),(x,.146,.092)],.014,'Steel')
        for y in (-.134,.113):
            f.col('Wheel pin',x,y,.098,.014,.101,'Steel')
            f.tube('Wheel',(x-.018,y,.044),(x+.018,y,.044),.044,'Neoprene',13)
            f.tube('Hub',(x-.021,y,.044),(x+.021,y,.044),.02,'Grey',13)
    for i,z in enumerate((.167,.534)):
        f.ins('Books %02d'%(13+i),0,-.163,z,0,(.775,1,1))
    f.ins('Monograph 5',.144,-.034,.898,.11)
    f.ins('Monograph 2',.087,-.063,.944,-.083)

def quiet_pod(f,j):
    w=1.528;h=2.305;d=1.841
    f.b('Damped head',0,d/2,h-.053,w,d,.106,'Liner',.009)
    f.b('Ceiling liner',0,d/2,h-.111,w-.08,d-.107,.016,'Drop',.004)
    f.b('Carpet',0,d/2,.009,w-.073,d-.08,.018,'Rug2')
    f.b('Kick',0,.051,.011,w-.054,.094,.021,'Brass',.002)
    for x in (-.733,.733):
        f.b('Side wall',x,d/2,h/2,.057,d,h,'Case',.01)
        f.b('Absorber',x*.955,d*.5,1.106,.022,d*.89,2.076,'Drop',.005)
        f.b('Jamb',x,.015,1.117,.057,.055,2.227,'Steel',.003)
    q=f.at(.0,.0)
    q.b('Side pane',-.485,.011,1.114,.434,.009,2.185,'Clear')
    for z in (.835,1.396):
        q.b('Manifestation strip',-.484,.003,z,.43,.003,.035,'Frost')
    q.b('Door post',-.263,.009,1.133,.029,.044,2.262,'Satin',.002)
    q.b('Door rail',0,-.012,2.211,1.465,.055,.063,'Satin',.003)
    # Pod 2 is open, door folded out parallel to the side wall.
    if j==1:
        leaf=f.at(.693,-.024,0,pi*.494).at(-.461)
    else:leaf=f.at(.233,-.016)
    leaf.b('Acoustic glass leaf',0,0,1.104,.914,.009,2.148,'Clear')
    for z in (.876,1.39):
        for x in seq(-.409,.409,12):leaf.tube('Acid dots',(x,-.006,z),(x,.006,z),.012,'White')
    for x in (-.458,.458):leaf.b('Reveal',x,0,1.109,.019,.027,2.154,'Satin',.002)
    for z in (.063,2.154):leaf.b('Shoe',0,0,z,.912,.029,.042,'Satin',.002)
    for y in (-.073,.069):
        leaf.tube('Handle',(-.402,y,.889),(-.402,y,1.242),.01,'Steel',12)
        for z in (.928,1.202):leaf.tube('Pin',(-.402,y,z),(-.402,0,z),.009,'Steel')
    f.sign('POD  0'+str(j+1),-.46,-.026,1.612,.328,.108,'Burgundy')
    f.b('Wall pad',0,d-.036,1.198,1.43,.068,2.052,'Drop',.009)
    f.b('Desk',0,d-.394,.761,1.385,.624,.026,'Maple',.006)
    for x in (-.521,.521):
        f.b('Bracket',x,d-.21,.711,.026,.304,.067,'Satin',.004)
        f.tube('Stiffener',(x,d-.302,.69),(x,d-.066,.556),.011,'Steel')
    sockets(f.at(y=d-.081),1.308,.932,n=1)
    f.ins('Task',-.129,.859,.018,pi-.166*(-1)**j)
    if j in (0,1):f.ins('Reading',-.162,1.47,.774,-.138)
    if j in (1,2):f.ins('Pad',.275,1.429,.774,.107)
    f.b('Opal strip',0,1.3,2.176,.714,.078,.016,'Tube',.003)
    f.area('Quiet pod',0,1.302,2.147,11,.686,.199)

def reception(f):
    # Front panel looks down the stack aisle. The desk has a staff-side stool
    # but ends against an opaque run of white doors, no back office.
    w=3.147;h=.853
    f.b('Brushed kick rail',0,-.133,.049,w-.046,.552,.091,'Satin',.004)
    f.b('Burgundy face',0,-.386,.452,w,.066,.719,'Burgundy',.003)
    for x in (-w/2+.026,w/2-.026):
        f.b('End',x,0,.441,.052,.843,.758,'Burgundy',.004)
    f.b('Panels',0,-.417,.103,w-.073,.007,.014,'Drum')
    f.rnd('Oak laminate counter',0,0,h-.025,w+.067,.899,.049,.019,'Maple',.003)
    f.rnd('Transaction ledge',.891,-.491,.969,1.369,.288,.033,.022,'Maple',.004)
    for x in (.31,1.469):
        f.col('Support',x,-.344,.899,.021,.128,'Steel')
    f.sign('Enquiries',1.247,-.422,.532,.434,.117,'Burgundy','White',.743)
    f.ins('Desktop',-.498,.102,h,1.709)
    f.ins('Librarian',.448,.865,0,-1.234)
    f.b('Paper cradle',-.728,-.17,h+.173,.093,.233,.342,'Pearl',.004,(0,-.081,-.063))
    for i,k in enumerate(('Paper','Wallpaper','Vintage','White')):
        f.b('Pamphlet',-.321+i*.014,-.044,h+.089,.012,.228,.167+i*.018,k,.001,(0,-.05,0))
    f.b('Bifold',-.284,-.042,h+.019,.11,.24,.015,'Soft')
    for j in range(3):
        f.b('Information sheet',.077,-.283,h+.003+j*.003,.293,.214,.002,'Paper',.0003,.03*j)
    f.ins('Pad',.332,.047,h,-.13)
    f.b('Paper holder',.819,.12,h+.129,.019,.274,.258,'Pearl',.002)
    for i in range(5):
        f.b('Leaflet',.847+i*.021,.126,h+.118,.016,.245,.227+.009*i,'Oat' if i%2 else'White')
    f.b('Rack',.91,.106,h+.013,.199,.29,.026,'Grey',.002)
    f.ins('Monograph 1',-1.16,-.114,h,.072)
    f.ins('Monograph 2',-1.145,-.13,h+.025,-.085)
    f.b('Scanner support',-.041,.182,h+.291,.024,.022,.572,'Black')
    f.tube('Slide bar',(-.042,.179,h+.412),(-.042,-.043,h+.423),.009,'Black')
    f.b('Sensor',-.041,-.037,h+.418,.072,.083,.051,'Mask',.004)
    for x in (-1.09,-.306,.478,1.262):
        f.b('Panelled return',x,2.045,1.165,.779,.119,2.33,'Soft',.002)
        f.b('Door stop',x-.277,1.982,.951,.018,.028,.207,'Satin',.003)
        f.b('Toe rail',x,1.984,.049,.776,.052,.09,'Steel')
    # Narrow palette block from the rear view of the study photograph.
    f.b('Infill panel',-1.774,2.043,1.173,.562,.108,2.339,'Oak',.002)
    f.b('Trim',-1.471,2.022,1.173,.034,.111,2.341,'Soft',.002)
    f.b('Escutcheon',-1.578,1.981,.951,.044,.028,.207,'Steel',.003)
    f.b('Lever',-1.622,1.951,.975,.139,.038,.028,'Polish',.004)
    f.b('Pale pier',1.681,1.302,1.356,.131,1.43,2.712,'Wall')
    f.area('Enquiries',0,.106,2.618,24,2.321,1.531,(0,-.193,.742),(.889,.93,1.))
    for x in (-1.247,1.248):
        f.ins('End guard',x,-.887)

def group_table(f,j):
    f.rnd('Island',0,0,.741,2.596,1.261,.037,.132,'Maple',.004)
    f.rnd('Oak edge',0,0,.722,2.601,1.268,.037,.137,'Cut',.004)
    for x in (-1.048,0,1.048):
        for y in (-.421,.421):
            f.col('Leg',x,y,.352,.034,.701,'Steel')
            f.col('Foot',x,y,.009,.04,.018,'Neoprene')
    f.b('Central cable strip',0,0,.765,1.226,.141,.011,'Pearl',.003)
    for i in (-1,1):
        f.b('Cable port',i*.46,0,.772,.151,.104,.004,'Grey')
        for k in (-1,1):
            f.ins('Task',i*.645,k*.95,0,pi*(k<0)+k*(i*.158+.041))
    if j:
        f.ins('Reading',-.521,.361,.76,pi+.04)
        f.ins('Monograph 4',-.927,.328,.76,pi+.148)
        f.ins('Pad',.511,-.419,.76,.074)
    else:
        f.ins('Monograph 3',.677,-.267,.76,-.192)
        f.ins('Monograph 2',.668,-.274,.795,-.062)
        f.ins('Pad',-.69,.416,.76,pi+.12)

def architecture(f):
    f.group('01 Shell / Lower ground library')
    # One continuous carpet. Hard flooring around vitrines.
    tiles(f,-6.02,7.605,2.311,14.055)
    tiles(f,-6.02,7.605,-.02,2.311,.0,.6,('Lobby',))
    tiles(f,-1.726,1.726,-2.123,-.02,.0,.6,('Lobby',))
    ceiling(f,-6.1,7.68,-.071,14.115,H)
    ceiling(f,-1.794,1.794,-2.142,-.071,H)
    perimeter(f.at(.8,14.047),13.7,H)
    perimeter(f.at(7.6,7.022,0,-pi/2),14.15,H)
    perimeter(f.at(-6.,7.022,0,pi/2),14.15,H)
    for x,t,width in ((-6.,-.836,5.164),( .836,7.6,6.764)):
        perimeter(f.at((x+t)*.5,-.002,0,pi),width,H)
    f.b('Header',0,-.071,(H+2.196)*.5,1.672,.14,H-2.196,'Wall')
    # Two narrow sidelights, one open leaf.
    for sign in (-1,1):
        x=sign*.689
        f.b('Door sidelight',x,-.067,1.103,.257,.012,2.17,'Clear')
        for z in (.1,1.492,2.125):
            f.b('Aluminium rail',x,-.064,z,.27,.046,.043,'Satin',.002)
        f.b('Jamb',sign*.827,-.062,1.099,.036,.05,2.198,'Satin',.003)
    entrance(f.at(0,-.067),1.108,2.202,frame='Grey',face='Oak',side=-1,open_angle=89)
    for x in (-1.69,1.69):perimeter(f.at(x,-1.124,0,pi/2 if x<0 else -pi/2),2.086,H)
    f.sign('Joint Library of Ophthalmology',0,-.149,2.448,2.687,.245,'Burgundy','Soft',.784)
    f.sign('LOWER  GROUND',1.268,-.147,1.499,.622,.106,'Blue')
    for x in seq(1.046,6.933,6):
        f.b('Fascia',x,.045,1.962,.016,.062,1.521,'White')
    f.group('01 Shell / Signage and notice board')
    q=f.at(4.071,.019,0,pi)
    q.b('Notice board',0,-.032,1.416,3.827,.064,1.19,'Oak',.004)
    q.b('Notice liner',0,-.066,1.416,3.768,.014,1.134,'Drop',.002)
    for i,tl in enumerate(('EXPLORE','STUDY','JOURNALS','HOURS','SUPPORT','PRINT')):
        placard(q.at(-1.562+i*.621,-.081,1.451),.464,.672,('Blue','Burgundy','Teal')[i%3],tl, i%2)
    f.at(7.594,10.444,0,-pi/2).sign('Quiet study',0,0,1.752,.941,.144,'Blue')
    f.group('01 Shell / Ceiling grid and luminaires')
    for ii,x in enumerate((-4.608,-1.211,2.12,5.874)):
        for jj,y in enumerate((1.372,4.052,6.828,9.193,11.144,13.094)):
            if jj==5 and ii>=2:continue
            diffused(f.at(x,y,H,pi/2 if ii==0 else 0),1.193,.328,33.5,
                  (.943,.962,1.)if y>2.1 else(.964,.973,1.))
    diffused(f.at(0,-1.15,H),.591,.331,13)
    for x,y in [(-3.428,1.347),(3.038,2.623),(1.553,8.32),(-2.869,10.424),(-3.43,5.37),(5.017,12.021)]:
        vent(f.at(x,y,H))


def tablelight(f):
    f.col('Rubber foot',0,0,.008,.083,.014,'Trim',24)
    f.col('Varnished rim',0,0,.019,.081,.013,'Black',24,.078)
    f.col('Base',0,0,.026,.078,.011,'Wire',24,.071)
    f.tube('Flared stem',(0,0,.031),(0,0,.105),.019,'Wire',14,.009)
    f.path('Flexible neck',curve((0,0,.104),(-.035,.024,.429),(-.091,-.034,.477),(-.163,-.055,.473),22),.008,'Steel',11)
    f.b('Task shade',-.239,-.055,.478,.233,.042,.019,'Wire',.005)
    f.b('Opal',-.239,-.055,.468,.205,.027,.009,'Tube',.002)
    f.col('Button',-.033,-.034,.033,.009,.006,'Black',14)
    f.path('Mains lead',curve((0,.065,.01),(.006,.169,.012),(.033,.187,-.006),(.073,.199,-.012)),.002,'Lead',6)

def prismprint(f):
    """Original geometric study of light and glass. Not a reproduced poster."""
    f.b('White oak frame',0,-.016,0,1.267,.032,.843,'Oak',.004)
    f.b('Paper mount',0,-.035,0,1.223,.009,.811,'Paper')
    f.b('Optics illustration',0,-.043,0,1.054,.009,.582,'Navy')
    outline=[(-.177,-.049,-.136),(.021,-.049,.186),(.197,-.049,-.127),(-.177,-.049,-.136)]
    f.path('Prism',outline,.0036,'Card',8)
    cols=('Rose','Amber','Gilt','Olive','Glow','Teal','Greyblue')
    for j,m in enumerate(cols):
        f.path('Spectrum',[(-.492,-.051,.014),(-.083,-.051,.025),(.093,-.051,.038-j*.006),
            (.499,-.051,.139-j*.046)],.0034,m,8)
    for k in range(4):
        f.b('Ink line',-.352,-.052,.199-k*.017,.226-k*.025,.001,.003,'Paper')
    f.txt('S P E C T R U M',0,-.051,-.345,.031)
    f.b('Glazing',0,-.055,0,1.227,.004,.793,'Clear')

def studyprint(f,m):
    """An original radial composition for the classroom, not a medical chart."""
    rr=random.Random(444)
    f.b('Stained frame',0,-.017,0,.783,.034,.981,'Varnish',.003)
    f.b('Passe-partout',0,-.035,0,.748,.008,.945,'Soft')
    f.tube('Tint',(0,-.04,.057),(0,-.042,.057),.282,m,48)
    for r,col in ((.283,'Gilt'),(.253,'Oat'),(.161,'Slip'),(.109,'Oat')):
        f.ring('Engraving',0,-.043,.057,r,.0017,col,54,5)
    for i in range(153):
        a=i*tau/153
        r=rr.uniform(.12,.155);R=rr.uniform(.218,.266)
        b=rr.uniform(.03,.09)
        pts=[(r*cos(a),-.044,.057+r*sin(a)),(.196*cos(a+b),-.044,.057+.196*sin(a+b)),
             (R*cos(a+b*.4),-.044,.057+R*sin(a+b*.4))]
        f.path('Radial line',pts,rr.uniform(.0009,.0023),rr.choice(('Fern','Paper','Gilt','Greyblue','Ink')),5)
    f.tube('Circle',(0,-.042,.057),(0,-.044,.057),.101,'Ink',48)
    f.txt('L I G H T    I    V I S I O N',0,-.045,-.314,.024,'Ink')
    f.b('Number',0,-.044,-.362,.247,.002,.002,'Oat')
    f.b('Glass',0,-.054,0,.742,.003,.938,'Clear')

def journals(f):
    f.b('Stepped rack',0,.004,.716,.938,.362,1.435,'Grey',.002)
    for sign in (-1,1):
        f.b('End',sign*.475,-.051,.725,.022,.469,1.454,'Oak',.004)
    for i in range(4):
        z=.031+i*.349
        f.b('Holder',0,-.212,z,.929,.144,.021,'Oak',.002)
        f.b('Retainer',0,-.278,z+.023,.921,.012,.048,'Edge')
        for j in range(3):
            x=(j-1)*.298;m=('Blue','Plum','Greyblue','Olive','Sea','Mustard')[(4*i+j)%6]
            f.b('Cover',x,-.194,z+.16,.212,.022,.293,m,.001)
            f.b('Band',x,-.206,z+.247,.209,.002,.055,'Paper')
            f.b('Title bar',x,-.208,z+.252,.155,.002,.012,m)
            f.tube('Circular plate',(x,-.205,z+.139),(x,-.21,z+.139),.054,'Oat',22)
            f.ring('Diagram',x,-.211,z+.139,.038,.003,'Ink',19,5)
            for k in (0,1,2):
                f.b('Cover line',x,-.207,z+.071-.008*k,.149-.01*k,.001,.003,'Paper')

def interpretation(f):
    f.group('05 Study aids / Optics prints')
    for i,x in enumerate((-4.823,-3.527,-2.231)):
        f.ins('Radial engraving '+str(i%2),x,14.041,1.576)
    f.ins('Prism study',-5.993,1.341,1.698,pi/2,.832)
    for i,y in enumerate((4.019,6.123,8.27)):
        if i==1:f.ins('Prism study',7.591,y,1.609,-pi/2,.81)
        else:f.ins('Radial engraving '+str(i//2),7.591,y,1.59,-pi/2,.821)
    for j,y in enumerate((7.671,11.776)):
        placard(f.at(-5.991,y,1.917,pi/2),.419,.526,'Teal'if j else 'Blue','PRINT'if j else 'LIBRARY',j)
    q=f.at(-5.98,4.002,0,pi/2)
    for j in range(4):
        q.b('Panel gap',-1.417+j*.782,-.113,1.866,.008,.012,.938,'Liner')
    q.b('Deep head',0,-.091,2.361,4.211,.199,.071,'Cove')
    f.group(PAPER)
    for j in range(2):
        f.ins('Display rack',7.335,11.058+j*1.017,0,-pi/2)
    f.group('05 Study aids / Task lights')
    for x in (1.202,2.802,4.402,6.002):f.ins('Task lamp',x+.473,13.786,.774)
    for j,y in enumerate((8.086,11.838)):
        for k in (-1,1):f.ins('Task lamp',-1.92+.971*k,y-.155*k,.76,pi if k<0 else 0)
    for m in (-1,1):
        f.b('Push plate',-1.548*m,-.155,1.584,.041,.009,.32,'Satin',.002)
    f.group('05 Study aids / Ceiling details')
    for x,y in [(-.11,1.031),(5.669,4.882),(-2.245,7.748),(2.465,11.355)]:
        f.col('Ceiling disc',x,y,H-.016,.089,.033,'White',24)
        f.col('Louvre',x,y,H-.041,.065,.037,'Pearl',24,.084)
        f.col('Pilot',x+.036,y,H-.06,.005,.003,'Red',9)


def build():
    f=F('L06')
    kit(f)
    with f.asset('Librarian'):seat(f,True,'Pink')
    with f.asset('End guard'):
        f.rnd('Sled',0,0,.028,.079,.432,.058,.025,'Satin',.002)
        for j in (-1,1):
            f.col('Upright',0,j*.183,.556,.018,1.079,'Satin',16)
            f.ball('Rounded top',0,j*.183,1.093,.018,'Steel')
        f.b('Panel',0,0,.615,.014,.332,.939,'Clear')
        f.b('Frosted edge',0,0,1.04,.015,.332,.035,'Frost')
    for title,maker in [('Optical stand',specimen_base),('Disc stand',lensset),('Lens box',lenscase),
            ('Task lamp',tablelight),('Prism study',prismprint),('Display rack',journals),
            ('Microscope',microscope),('Framed study',optical_plate),('Eyewear',glasses),('Book trolley',carts)]:
        with f.asset(title):maker(f)
    for j,colour in enumerate(('Teal','Plum')):
        with f.asset('Radial engraving '+str(j)):studyprint(f,colour)
    architecture(f)
    interpretation(f)
    f.group('02 Entry / Five linked exhibition cases')
    library_case(f.at(-3.447,.014,0,pi))
    f.group('02 Entry / Issue desk')
    reception(f.at(-3.941,4.011,0,pi/2))
    f.group('03 Bookstacks / Standards and shelving')
    for i,y in enumerate((2.938,5.068,7.198,9.328)):
        shelf(f.at(3.162,y),384+i*71,6,booklayer=PAPER)
    for i,(y,t)in enumerate(((2.938,'Anatomy'),(5.068,'Optics'),(7.198,'Journals'),(9.328,'History'))):
        for sign in (-1,1):
            q=f.at(3.162+2.682*sign,y,0,pi/2*sign)
            q.sign(t,0,0,1.574,.478,.118,'Burgundy')
            q.sign(str(1+2*i)+'    /    '+str(2+2*i),0,0,1.423,.481,.128,'Soft','Burgundy',.76)
            q.b('End card',0,-.01,1.163,.227,.021,.322,'Paper',.001)
            for j in range(11):q.b('Catalogue',0,-.023,1.271-.021*j,.174-j*.005,.001,.005,'Greyblue')
    f.group(PAPER)
    f.ins('Book trolley',.179,2.976,0,-pi*.429)
    f.ins('Book trolley',.164,5.02,0,pi/2-.025)
    f.ins('Book trolley',6.923,7.186,0,-pi*.355)
    f.group('04 Study / Silent glass rooms')
    for j,x in enumerate((1.204,2.804,4.404,6.004)):
        quiet_pod(f.at(x,12.158),j)
    f.group('04 Study / Reference and group tables')
    for j,y in enumerate((8.086,11.838)):group_table(f.at(-1.92,y),j)
    f.group('04 Study / Computer bench')
    q=f.at(-5.999,9.683,0,pi/2)
    sockets(q,6.532,n=5)
    q.b('Desk surface',0,-.404,.731,6.352,.802,.037,'Maple',.003)
    q.b('Front rail',0,-.793,.71,6.348,.041,.051,'Cut',.005)
    for j,x in enumerate(seq(-3.131,3.131,6)):
        q.b('End support',x,-.415,.362,.046,.716,.72,'Grey',.003)
        if j==5:continue
        q.ins('Desktop active'if j in (1,4) else'Desktop',x+.605,-.42,.751)
        q.ins('Task',x+.618,-1.121,0,pi+.137*(-1)**j)
    q.sign('Electronic resources',0,-.003,1.972,2.144,.188,'Burgundy')
    f.group('04 Study / Print services')
    f.ins('Multifunction',6.972,1.107,0,-pi/2)
    f.ins('Multifunction',6.972,2.197,0,-pi/2)
    q=f.at(7.591,1.693,0,-pi/2)
    q.sign('Print  •  Copy  •  Scan',0,0,1.862,1.877,.218,'Blue')
    q.b('Waste bin',1.36,-.517,.247,.347,.366,.494,'Greyblue',.015)
    q.b('Inner liner',1.36,-.517,.492,.324,.332,.017,'Dark',.003)
    # All cameras and paths remain in the library side of the threshold.
    f.cam(601,'From the lower ground threshold',(.235,-1.995,1.596),(-.168,4.023,1.928),19.2)
    f.cam(602,'Down the central stack aisle',(7.033,4.028,1.017),(-3.973,4.007,1.058),74.)
    f.cam(603,'Moorfields collection',(-1.411,2.683,1.51),(-3.681,.431,1.193),24.8)
    f.cam(604,'An optical study',(-2.837,1.878,1.073),(-3.314,.347,.648),32.84)
    f.cam(605,'The reading islands',(-.382,6.032,1.489),(-2.817,10.429,1.093),21.5)
    f.cam(606,'Pods beyond the shelves',(.238,10.291,1.629),(3.921,12.954,1.125),20.5)
    f.cam(607,'Inside a study pod',(2.504,12.537,1.559),(2.921,13.686,.966),23.2)
    f.cam(608,'Desk and trolleys',(-1.865,6.905,1.488),(-1.889,3.545,1.021),21.2)
    f.route(ROUTES[0],[(.087,-1.56),(.07,.691),(-.893,1.704),(-1.908,1.763),(-2.684,1.608),
                       (-2.846,1.899),(-2.361,2.511),(-1.673,3.094),(-1.698,4.008)])
    f.route(ROUTES[1],[(.082,-1.61),(.084,1.141),(-.927,2.057),(-1.054,3.512),(-.599,4.014),
                       (4.662,4.014),(6.409,4.049),(6.726,4.64),(6.589,5.739),(6.262,7.177),
                       (6.512,8.138),(6.589,10.45),(5.929,10.832),(3.161,10.863),(2.824,11.234),
                       (2.85,12.225),(2.942,12.388)])
    f.route(ROUTES[2],[(.073,-1.41),(.071,.986),(-.991,2.278),(-1.283,4.918),(-1.921,6.025),
                       (-3.729,6.12),(-4.016,6.615),(-4.003,9.387),(-3.597,10.007),(-2.867,10.114)])
