"""TeamUCL Gym in the sports volume over the Bloomsbury Theatre auditorium.
Set behind the existing fly tower as in Survey of London, fig. 169.
Only unoccupied volumes of the 008 context are cut. See research/Gym.md.
"""
import geo as g
from campus_api import camera, route, area, excavate
from random import Random
from math import pi,tau,cos,sin,hypot,ceil
from bartlett_parts import Frame
from shapely.geometry import box
from bartlett_ssees import extrude
import theatre
K='56 TeamUCL Gym / '
EXCLUDE={383553353}
GROUND=theatre.G
LEVEL=15.125
RISE=(LEVEL-GROUND)/3
TREAD=.289;RISER=RISE/26
LAND=80.691
MID=LAND-13*TREAD
F=Frame();G=Frame(z=LEVEL)
STAIR=box(15.842,MID-1.683,20.464,LAND)
PALETTE=dict(gySteel='484D53',gyBlue='273846',gyMetal='8B9099',gyAsh='B4B5B8',gyRubber='272930',
    gyDeck='3B3B40',gyForm='4B4A4F',gyCharcoal='181A22',gyChest='302B37',gySilver='BDC2C9',
    gyGloss='32333B',gyCarbon='202027',gyAir='EDECEA',gyFrost='CAE2ED',gyWhite='FEFEFF',
    gyAqua='5ECADA',gyLCD='2789B7',gyBlueLight='A2ABFF',gyRose='A62947',gyTeal='2B6669',
    gyPurple='532470',gyOchre='FAA71D',gyLime='BDB2A0',gyCloud='92948F',gySepia='918371',
    gyPaint='F0EBDB',gyBlack='1B1A21',gyPly='C59564',gyPale='D8C9AD',gySignal='FF553A',
    gyRed='C62C43',gyYellow='F2BA2E',gyGreen='289168',gyAtlantic='2352B7',gyCalm='657283',
    gySea='DBDFDF',gyTar='575457',gyBronze='69635F',gyTowel='6D6286')
def prepare():
    O=theatre.O
    # The door is in the existing gap between the bar and ticket desk.
    excavate(O,(13.429,82.828,1.514,16.497,84.954,5.651))
    excavate(O,(15.536,74.307,1.405,20.801,85.407,18.166))
    # Landing, reception and entrance corridor behind the Gordon St front.
    excavate(O,(9.827,72.461,14.939,20.948,85.582,18.614))
    # Keep the auditorium ceiling at 14.913 m intact. Daylight comes from the west.
    excavate(O,(-15.622,58.479,14.939,14.083,74.246,20.061))
    excavate(O,(-7.337,55.319,16.431,6.728,58.567,19.29))
def apply_materials():
    import bpy,finishes
    carpets={'gyDeck','gyRubber','gyForm','gyCalm','gyTar','gyChest','gyCloud','gySepia'}
    metal={'gySteel','gyMetal','gySilver','gyAsh','gyBlue','gyBronze'}
    lamps={'gyWhite':4.13,'gyAqua':1.376,'gyLCD':1.28,'gyFrost':1.33,'gyBlueLight':3.17}
    for k,c in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        nt=m.node_tree;s=nt.nodes.get('Principled BSDF')
        if not s or nt.nodes.get('Fitness • mapping'):continue
        def add(t,name,x,y):
            v=nt.nodes.new('ShaderNode'+t);v.name=v.label=name;v.location=x,y;return v
        def put(v,n,t):nt.links.new(v,n.inputs[t])
        def hue(f):return tuple(min(1.,a*f)for a in finishes.rgb(c)[:3])+(1.,)
        if k in lamps:
            s.inputs['Emission Color'].default_value=hue(1.)
            s.inputs['Emission Strength'].default_value=lamps[k]
        if k=='gySea':
            s.inputs['Metallic'].default_value=.991;s.inputs['Roughness'].default_value=.062
        if k in metal or k in ('gyBlack','gyGloss','gyCarbon'):
            s.inputs['Metallic'].default_value=.697 if k in metal else .388
            s.inputs['Roughness'].default_value=.233 if k in ('gyGloss','gySilver')else .354
            s.inputs['Coat Weight'].default_value=.281
        if k in carpets or k=='gyPly' or k in ('gyLime','gyPaint'):
            vec=add('NewGeometry','Fitness • mapping',-1047,283)
            scale=add('VectorMath','Grain',-863,275);scale.operation='MULTIPLY';put(vec.outputs['Position'],scale,0)
            scale.inputs[1].default_value=(.132,1.,1.) if k=='gyPly'else (1.,1.,1.)
            n=add('TexNoise','Texture',-637,318);n.inputs['Scale'].default_value=26.1 if k=='gyPly' else 4.38
            n.inputs['Detail'].default_value=5.;put(scale.outputs[0],n,0)
            ramp=add('ValToRGB','Tone',-379,329);put(n.outputs[0],ramp,0)
            for elem,p,f in zip(ramp.color_ramp.elements,(.237,.691),(.762,1.163)):elem.position=p;elem.color=hue(f)
            put(ramp.outputs[0],s,'Base Color')
            detail=add('TexNoise','Fine rubber pores',-567,-105);put(vec.outputs['Position'],detail,0)
            detail.inputs['Scale'].default_value=164.
            b=add('Bump','Surface',-302,-72);put(detail.outputs[0],b,'Height')
            b.inputs['Strength'].default_value=.33;b.inputs['Distance'].default_value=.0017 if k in carpets else .0006
            put(b.outputs[0],s,'Normal')
            s.inputs['Roughness'].default_value=.432 if k in carpets else .618
            if k in ('gyChest','gyDeck','gyForm'):s.inputs['Coat Weight'].default_value=.156
def block(q,x,X,y,Y,z,Z,m,n='Lining',r=.0):
    q.b((x+X)*.5,(y+Y)*.5,(z+Z)*.5,X-x,Y-y,Z-z,m,n,r=r)
def lettering(q,x,y,z,h=1.,m='gyPurple'):
    # Individually editable lettering with an original geometry chevron.
    q.text('TEAM UCL',x,y,z+.281*h,h*.361,m)
    q.text('GYM',x+.209*h,y,z-.156*h,h*.543,m)
    u=x-.594*h
    q.section([(u+a*h,z+b*h)for a,b in ((-.21,.035),(0,.035),(.144,-.163),(0,-.361),(-.21,-.361),(-.066,-.163))],y-.002,y+.012,'gyOchre','Chevron')
def frame(q,x,y,z,w,h,m='gyBlack'):
    for v in (-1,1):
        q.b(x+w*.5*v,y,z,.061,.141,h+.028,m,'Frame')
        q.b(x,y,z+h*.5*v,w+.061,.134,.068,m,'Transom')
def flights():
    g.group(K+'01 / South stair and foyer threshold')
    f=F
    # Level 0 access doorway to the east of the bar. Existing exterior stair untouched.
    block(f,13.824,15.981,82.823,84.921,GROUND-.154,GROUND,'terrazzo','Threshold')
    u=F.sub(13.929,83.849,GROUND,-pi/2)
    u.glazeddoor(1.763,2.444,'gyCharcoal')
    u.b(0,-.074,2.803,2.038,.212,.606,'gyPurple','Portal')
    u.text('TeamUCL Gym',0,-.191,2.883,.182,'gyAir')
    u.text('Level 3',0,-.191,2.662,.147,'gyOchre')
    u.b(0,0,3.44,2.061,.273,.681,'gyPaint','Door head')
    for v in (-1,1):u.b(.968*v,0,1.245,.094,.254,2.511,'gyPaint','Return')
    for y in (82.797,84.956):block(f,13.919,15.706,y-.065,y+.065,GROUND,5.644,'gyPaint')
    block(f,13.952,15.812,82.783,85.018,5.55,5.668,'gyPaint','Ceiling')
    # Three switchback flights. Half landings remain open above the turn.
    for j in range(4):
        base=GROUND+RISE*j;t=Frame(z=base);h=RISE-.218 if j<3 else 3.117
        if j<3:
            extrude(t,'Landing',box(15.613,74.407,20.791,85.397).difference(STAIR) if j else box(15.611,74.407,20.789,85.397),-.219,0,'gyLime')
            block(t,15.633,15.816,74.381,82.767,0,RISE,'gyPaint','West wall')
            block(t,15.633,15.816,82.767,85.369,2.963 if j==0 else 0,RISE,'gyPaint','Door wall')
            if j==0:block(t,15.633,15.816,84.963,85.369,.0,RISE,'gyPaint','Door return')
            block(t,20.569,20.798,74.421,85.381,0,RISE,'gyPaint')
            block(t,15.631,20.721,85.257,85.383,0,RISE,'gyPaint')
            for y in ((82.057,84.063)if j else (82.125,)):
                a=t.sub(15.872,y,0,pi/2)
                a.b(0,0,1.182,1.551,.134,2.379,'gyBronze','Door')
                a.b(0,-.091,1.475,.491,.037,.931,'gySea','Vision panel')
                a.c(.613,-.14,1.033,.021,.547,'gySilver','Handle',8)
                a.text('Level '+str(j),0,-.054,2.639,.227,'gyPurple')
            block(t,15.814,20.592,MID-1.686,MID,RISE*.5-.213,RISE*.5,'gyCloud','Half landing')
            for lane in (0,1):
                cx=16.996+lane*2.323
                for k in range(13):
                    z=(13*lane+k+1)*RISER
                    y=LAND-TREAD*(k+.5 if not lane else 12.5-k)
                    t.b(cx,y,z-.117,2.266,TREAD+.006,.234,'gyCloud','Stair')
                    t.b(cx,y+(.107 if not lane else -.107),z+.002,2.193,.051,.012,'gyBlack','Nosing')
                    t.b(cx,y+(.047 if not lane else -.047),z+.002,2.187,.016,.012,'gyOchre','Edge')
                for sign in(-1,1):
                    x=cx+1.024*sign
                    t.balustrade(x,MID if lane else LAND,x,LAND if lane else MID,RISE*.5*lane+.105,RISE*.5*(lane+1),'gySteel',True,.997)
            t.light('Gym | half landing',(18.053,MID-.867,RISE+1.014),121,3.698,1.261)
            t.b(18.079,MID-1.612,RISE+.764,2.041,.077,.089,'gyWhite','LED')
        block(t,15.612,20.793,74.407,MID-1.674,0,h+.238,'gyPaint')
        t.b(18.149,MID-1.694,2.416,4.547,.109,3.834,'gyPurple'if j%2 else 'gyCalm','Stair colour')
        t.text(str(min(3,j+1)),18.159,MID-1.632,3.299,1.288,'gyAir',pi)
        if j!=3:
            t.b(20.526,82.772,1.611,.077,2.141,1.577,'gyPurple','Panel')
            a=t.sub(20.48,82.772,0,-pi/2)
            lettering(a,0,0,1.586,.894,'gyAir')
            for i in range(3):a.b(0,-.014,.996+i*.031,1.408,.009,.012,'gyAir','Guide')
        t.b(18.081,83.946,h-.077,2.134,.171,.048,'gyWhite','Light')
        t.light('Gym | stair',(18.1,83.171,h-.12),103.,3.322,2.612)
    # Guard at the upper end of the final open flight. Leave exit into reception clear.
    G.balustrade(15.877,LAND,18.138,LAND,0,0,'gyBlack')
    G.balustrade(15.877,LAND,15.877,MID-1.563,0,0,'gyBlack')
    G.balustrade(18.138,LAND,18.138,MID,0,0,'gyBlack')
    G.balustrade(20.492,LAND,20.492,MID-1.563,0,0,'gyBlack')
def reception():
    g.group(K+'02 / TeamUCL Gym • reception')
    q=G
    p=box(9.877,72.774,20.891,85.554).difference(STAIR).difference(box(9.677,72.048,14.061,74.07))
    extrude(q,'Concourse',p,-.167,.001,'gyPale')
    extrude(q,'Ceiling',box(9.876,72.694,20.887,85.572).difference(box(9.667,72.111,14.061,74.048)),2.972,3.119,'gyAir')
    block(q,9.847,10.024,74.064,85.531,.0,3.164,'gyAir','Reception wall')
    block(q,10.02,20.899,85.386,85.547,0,3.113,'gyAir')
    block(q,20.724,20.919,72.826,85.361,.0,3.119,'gyPaint')
    block(q,13.957,20.909,72.734,72.932,0,3.12,'gyPaint')
    # Closed return to adjoining studios.
    panel=q.sub(19.131,85.303)
    panel.b(0,0,1.121,1.431,.104,2.272,'gyPurple','Studios')
    panel.b(0,-.082,1.549,.429,.073,.91,'gySea','Inset')
    panel.text('Studios',0,-.024,2.501,.163,'gyPurple')
    for x in (11.644,15.464,17.338,19.448):
        for y in (81.467,83.964):
            q.c(x,y,2.911,.182,.115,'gyWhite','Light',12)
    q.b(12.529,85.229,1.603,4.471,.133,1.924,'gyAir','Reception sign')
    lettering(q,12.521,85.127,1.647,1.561)
    for y in (75.274,78.12):
        q.b(10.93,y,2.964,.143,2.161,.117,'gyWhite','Strip')
        q.b(14.511,y,2.964,.131,2.177,.119,'gyWhite','Strip')
    # Travel in -Y. The white staffed desk faces east across the approach.
    q.b(10.613,79.598,.555,1.123,3.772,1.11,'gyAir','Reception')
    q.b(10.616,79.603,1.129,1.213,3.837,.063,'gyCloud','Quartz')
    q.b(10.624,79.656,2.091,1.117,.116,1.951,'clearPane','Glazing')
    q.b(10.623,77.722,2.074,1.231,.104,1.841,'clearPane','Glazing')
    a=q.sub(10.738,80.537,1.168,pi/2-.271)
    a.b(0,0,.256,.518,.081,.341,'gyGloss','Monitor',r=.021)
    a.b(0,-.037,.233,.273,.075,.136,'gyBlack','Housing')
    a.b(0,.042,.255,.477,.003,.306,'gyLCD','Display')
    a.b(0,-.048,.132,.074,.047,.23,'gySteel','Stand')
    a.b(0,-.018,.012,.293,.191,.026,'gySteel','Foot')
    a.b(0,.249,.012,.316,.146,.027,'gyGloss','Keyboard')
    for i in range(11):
        for j in range(4):a.b((i-5)*.028,.211+j*.027,.034,.024,.024,.013,'gyAsh','Keys')
    a=q.sub(11.089,79.537,1.151,pi/2)
    a.b(0,0,.179,.252,.078,.361,'gyPurple','Display')
    a.b(0,0,.016,.257,.176,.036,'gySteel','Base')
    a.text('TEAM UCL',0,-.043,.289,.043,'gyAir')
    a.text('GYM',0,-.041,.235,.062,'gyOchre')
    for i in range(5):a.b(0,-.041,.072+i*.023,.147*(1. if i else .78),.009,.006,'gyAir','Lettering')
    for i in range(8):
        q.b(10.804,78.077,1.168+i*.009,.294,.209,.009,'gyAir'if i!=7 else 'gyPurple','Brochures',a=i*.033)
    for x in (10.931,10.837):
        q.c(x,81.167,1.272,.041,.211,'gyTowel','Water bottle',12)
        q.c(x,81.167,1.392,.033,.041,'gyBlack','Cap',12)
    lettering(q.sub(11.187,79.659,.548,pi/2),0,-.012,0,.687)
    q.b(10.02,80.288,1.841,.037,1.724,1.841,'gyPurple','Wall')
    a=q.sub(10.084,80.307,0,pi/2)
    lettering(a,0,0,2.221,.79,'gyAir')
    a=q.sub(10.024,76.486,0,pi/2)
    a.b(0,0,1.617,1.256,.062,1.18,'gySilver','Pinboard')
    for i in range(3):
        for j,m in enumerate(('gyPurple','gyOchre')):
            x=i*.369-.369;z=1.364+.502*j
            a.b(x,-.042,z,.338,.022,.482,'gyAir','Poster',a=i*.011)
            a.b(x,-.057,z+.114,.311,.015,.194,m if i!=1 else 'gyCalm','Poster block')
            for k in range(6):a.b(x,-.062,z-.026-k*.029,.268 if k else .165,.009,.006,'gyCalm','Poster rule')
    a=q.sub(11.983,74.309,0,pi)
    a.b(0,0,2.674,2.627,.096,.514,'gyPurple','Gym sign')
    a.text('Training floor',0,-.061,2.677,.235,'gyAir')
    for i in range(7):
        q.b(10.443+i*.788,79.802,.002, .004,11.483,.003,'gyCloud','Joint')
    for i in range(14):
        q.b(12.918,74.426+i*.792,.002,5.818,.004,.003,'gyCloud','Joint')
    q.b(10.04,79.753,.079,.062,11.264,.156,'gySteel','Skirting')
    # Static entry gate in the open position for the virtual walkthrough.
    for x in(11.528,13.092,14.532):
        q.c(x,77.81,.543,.226,1.079,'gySilver','Post',24)
        q.c(x,77.81,1.106,.227,.057,'gySteel','Lens',18)
        q.c(x,77.81,1.139,.167,.017,'gyAqua','Top',16)
        q.b(x,77.398,.687,.041,.876,.794,'clearPane','Leaf')
    q.curtain(14.487,77.181,1.14,.142,.962,1,'gySilver','clearPane')
    for i in range(4):
        q.b(14.162+i*.221,77.196,.689,.086,.011,.096,'gyPurple','Band')
    q.light('Gym | desk',(12.817,81.138,2.81),169.,4.41,4.596,colour=(.924,.953,1.))
    q.light('Gym | lobby',(12.63,75.747,2.773),125.,4.125,3.274,colour=(.891,.934,1.))
    # Existing front wall remains intact below the rooftop mass. Set back from Gordon Street.
    extrude(q,'Roof',box(9.863,72.765,20.903,85.552).difference(box(9.632,72.113,14.061,74.051)),3.107,3.457,'gyMetal')
    block(q,8.476,20.933,77.035,88.334,3.392,8.767,'lodgebrick','Sports volume • south')
    block(q,-22.308,-12.334,77.226,89.968,3.395,8.684,'lodgebrick','Sports volume • north')
    for w,x,y,z in ((12.751,14.747,82.821,8.813),(10.187,-17.383,83.599,8.736)):
        q.b(x,y,z,w,11.712 if x>0 else 12.973,.165,'gySteel','Coping')
        for j in range(6):
            q.b(x-w*.441+j*w*.179,y,z+.147,.037,10.803,.083,'gyAsh','Standing seam')


def equipment():
    q=Frame()
    # Cardio equipment is modelled in its own frame. The belt and side rails
    # project towards the user at the front of the module and climb to the console.
    with g.prototype('Gym | belt drive'):
        q.b(0,0,.148,.939,2.061,.204,'gySteel','Carriage',r=.035)
        q.b(0,-.082,.258,.641,1.715,.045,'gyRubber','Belt')
        for v in(-1,1):
            q.b(v*.401,-.081,.273,.131,1.827,.08,'gyGloss','Running rail',r=.019)
            q.bar((.411*v,.672,.223),(.386*v,.541,1.292),.104,.127,'gySteel','Post')
            q.rod((.416*v,.596,1.194),(.412*v,-.146,1.057),.047,'gyBlack','Handle',8)
            q.rod((.412*v,.142,1.101),(.412*v,.311,1.134),.051,'gySilver','Grip',8)
            q.c(v*.311,.612,1.219,.071,.093,'gyRubber','Cup',9)
            for j in range(7):q.b(v*.399,j*.201-.674,.32,.087,.012,.009,'gyAsh','Ribs')
        q.b(0,.753,.337,.941,.573,.223,'gyCarbon','Motor',r=.034)
        q.b(0,.522,1.215,.92,.314,.088,'gyCarbon','Control deck',r=.013)
        q.b(0,.554,1.461,.549,.113,.388,'gyBlack','Monitor',r=.014)
        q.b(0,.487,1.464,.489,.029,.292,'gyLCD','Display')
        q.b(0,.468,1.425,.461,.021,.133,'gyBlue','Graph')
        for j in range(12):
            h=.035+.071*abs(sin(j*.716))
            q.b((j-5.5)*.034,.454,1.375+h*.5,.021,.008,h,'gyAqua','Telemetry')
        for j in range(7):q.b((j-3)*.079,.421,1.271,.054,.067,.034,'gySignal'if j==3 else 'gyCalm','Button')
        q.c(0,.314,1.218,.037,.018,'gySignal','Clip',8)
    with g.prototype('Gym | steps'):
        q.b(0,.077,.142,.876,1.532,.136,'gyGloss','Foot')
        for j in range(4):
            q.b(0,-.498+.251*j,.279+.184*j,.731,.255,.142,'gyBlack','Step')
            q.b(0,-.617+.251*j,.363+.184*j,.682,.037,.03,'gySteel','Nosing')
        for v in(-1,1):
            q.rod((.391*v,.492,.106),(.391*v,.492,1.386),.062,'gySteel','Tube',8)
            q.rod((.391*v,.514,1.469),(.401*v,-.451,1.143),.043,'gyBlack','Handle',8)
            q.rod((.401*v,-.451,1.143),(.406*v,-.578,.538),.041,'gyBlack','Post',8)
            q.rod((.321*v,.21,.61),(.461*v,.21,.61),.421,'gyCarbon','Housing',14)
            q.rod((.462*v,.21,.61),(.475*v,.21,.61),.312,'gySteel','Flywheel',12)
        q.b(0,.512,1.414,.896,.227,.102,'gySteel','Deck')
        q.b(0,.514,1.617,.493,.119,.362,'gyBlack','Screen',r=.018)
        q.b(0,.448,1.624,.446,.021,.288,'gyLCD','Graph')
        for j in range(8):q.b(.047*(j-3.5),.432,1.611,.031,.013,.061+.112*abs(sin(j*.882)),'gyAqua','Gauge')
    with g.prototype('Gym | stationary bike'):
        for v in(-1,1):q.b(0,v*.503,.067,.617,.112,.133,'gySteel','Stand')
        q.bar((0,.481,.112),(0,-.253,1.03),.087,.123,'gyGloss','Frame')
        q.bar((0,-.495,.153),(0,.191,.632),.086,.108,'gyGloss','Frame')
        q.rod((0,.339,.205),(0,.483,1.189),.046,'gyBlack','Stem',8)
        q.b(0,.477,1.188,.462,.189,.083,'gyRubber','Handles',r=.021)
        q.rod((-.077,.282,.387),(.077,.282,.387),.261,'gyAsh','Flywheel',18)
        q.b(0,-.261,1.061,.26,.319,.089,'gyChest','Saddle',r=.027)
        q.b(0,.486,1.314,.258,.027,.165,'gyLCD','Console')
        for v in(-1,1):
            q.rod((v*.118,-.087,.406),(v*.118,-.087+v*.113,.406+.105*v),.021,'gySteel','Crank',6)
            q.b(v*.178,-.087+v*.113,.406+.111*v,.151,.123,.059,'gyRubber','Pedal')
    for k in range(2):
        with g.prototype('Gym | bench '+str(k)):
            for v in(-1,1):
                q.b(0,.548*v,.076,.559,.114,.103,'gySteel','Base')
                q.rod((0,v*.554,.144),(0,v*.315,.383),.062,'gySteel','Support',6)
                for u in(-1,1):q.b(.246*u,.541*v,.058,.069,.137,.116,'gyRubber','Toe')
            q.b(0,-.439,.482,.321,.389,.094,'gyChest','Seat',r=.032)
            q.b(0,0,.127,.131,1.174,.081,'gySteel','Beam')
            q.bar((0,-.193,.477),(0,.711-.34*k,.482+.687*k),.317,.103,'gyChest','Backrest')
            q.bar((0,-.132,.386),(0,.597-.31*k,.39+.581*k),.089,.074,'gySteel','Adjustment')
            q.bar((0,.579,.18),(0,.39-.217*k,.442+.378*k),.071,.061,'gySteel','Diagonal')
            q.c(0,.243,.194,.021,.159,'gyOchre','Pin',7)
    with g.prototype('Gym | tower'):
        q.b(0,.042,.086,.812,.557,.162,'gyBlack','Base',r=.071)
        q.b(0,.069,.928,.751,.422,1.689,'gySteel','Body',r=.063)
        q.b(0,.111,.888,.689,.491,1.689,'gyGloss','Panel',r=.066)
        q.b(0,-.173,.918,.541,.139,1.477,'gyBlack','Well',r=.026)
        q.b(0,.077,1.774,.786,.517,.138,'gyGloss','Cap',r=.052)
        for v in(-1,1):
            q.c(.142*v,-.229,.854,.014,1.436,'gySilver','Guide',6)
            q.c(.321*v,-.184,.964,.033,1.618,'gyCarbon','Shell',7)
        for j in range(14):
            q.b(0,-.247,.267+.054*j,.436,.091,.046,'gyCarbon','Weight plate')
            q.b(-.161,-.299,.271+.054*j,.061,.012,.016,'gyAsh','Mark')
        q.b(0,-.241,1.438,.333,.036,.221,'gyCalm','Instructions')
        q.b(0,-.269,1.518,.305,.019,.041,'gyRose','Image')
        q.b(0,-.331,.432,.071,.076,.038,'gyOchre','Pin')
    with g.prototype('Gym | pulldown'):
        q.place('Gym | tower',0,0)
        q.b(0,-.697,.106,.198,1.355,.159,'gySteel','Beam')
        q.b(0,-1.351,.128,.661,.104,.151,'gySteel','Foot')
        q.b(0,-1.057,.527,.462,.421,.119,'gyChest','Seat',r=.044)
        q.c(0,-1.061,.313,.071,.388,'gySteel','Adjustment',7)
        for v in (-1,1):
            q.rod((v*.294,.142,1.18),(v*.269,-.033,2.259),.046,'gySteel','Frame',8)
            q.rod((v*.269,-.033,2.259),(v*.138,-.98,2.125),.042,'gySteel','Header',7)
            q.rod((.093*v,-.842,1.886),(.541*v,-.931,1.717),.037,'gyBlack','Pull',7)
        q.rod((-.207,-.694,.654),(.214,-.694,.654),.081,'gyChest','Knee pad',9)
        q.rod((0,-.272,.839),(0,-.082,2.254),.009,'gySteel','Cable',5)
        q.rod((0,-.082,2.254),(0,-.874,2.142),.009,'gySteel','Cable',5)
        q.rod((0,-.874,2.142),(0,-.874,1.874),.009,'gySteel','Cable',5)
        q.rod((-.104,-.871,1.883),(.104,-.871,1.883),.029,'gySilver','Handle',7)
    with g.prototype('Gym | leg extension'):
        q.place('Gym | tower',.48,0)
        q.b(-.183,-.811,.107,.771,1.331,.132,'gySteel','Run')
        q.b(-.308,-.587,.487,.514,.531,.143,'gyChest','Seat',r=.043)
        q.c(-.308,-.542,.274,.062,.438,'gySteel','Pin',7)
        q.bar((-.307,-.371,.498),(-.318,-.194,1.313),.498,.136,'gyChest','Back')
        q.bar((.019,-.776,.629),(.031,-1.311,.346),.083,.051,'gySteel','Lever')
        q.rod((-.626,-1.309,.35),(.067,-1.309,.35),.109,'gyBlack','Pad',12)
        for v in(-1,1):
            q.rod((-.319+.403*v,-.409,.521),(-.319+.403*v,-.883,.611),.033,'gyBlack','Grip',7)
            q.c(-.319+.389*v,-.911,.615,.047,.117,'gyOchre','Knob',8)
    with g.prototype('Gym | cable station'):
        for a in (0,pi/2,pi,pi*1.5):
            t=q.sub(a=a)
            t.place('Gym | tower',0,-.882)
            for v in (-1,1):
                t.rod((.29*v,-.666,1.618),(.497*v,-.552,2.289),.051,'gySteel','Head',7)
                t.rod((.497*v,-.552,2.289),(.581*v,-1.525,2.173),.044,'gySteel','Beam',7)
                t.rod((.581*v,-1.523,2.182),(.684*v,-1.64,1.887),.013,'gySteel','Cable',6)
                t.rod((.684*v,-1.64,1.887),(.486*v,-1.536,1.751),.034,'gyRubber','Handle',7)
                t.b(.583*v,-.69,.137,.137,1.682,.193,'gySteel','Strut')
            t.b(0,-.002,2.221,.139,1.106,.116,'gySteel','Hub')
    with g.prototype('Gym | dumbbell'):
        q.rod((-.178,0,0),(.178,0,0),.018,'gySilver','Handle',7)
        for v in(-1,1):
            q.rod((.081*v,0,0),(.181*v,0,0),.089,'gyBlack','Bell',9)
            q.rod((.183*v,0,0),(.188*v,0,0),.051,'gySteel','Badge',8)
    with g.prototype('Gym | weights'):
        for i in range(3):
            h=.279+i*.332;y=(i-1)*.13
            q.b(0,y,h,2.152,.302,.077,'gySteel','Rack')
            for j in range(5):
                x=(j-2)*.402
                q.place('Gym | dumbbell',x,y,h+.116,0,1.-i*.134)
        for v in(-1,1):q.bar((1.085*v,-.19,.049),(1.085*v,.173,1.037),.117,.089,'gyGloss','Foot')
    with g.prototype('Gym | lifting platform'):
        q.b(0,-.731,.009,2.791,2.446,.027,'gyBlack','Drop mat')
        q.b(0,-.789,.029,1.486,2.307,.031,'gyPly','Platform')
        g.label('TeamUCL','TEAM UCL',q.p(0,-1.665,.049),.143,'gyBlack',(0.,0.,pi),extrude=.001)
        for v in (-1,1):
            q.b(.616*v,-.582,.103,.122,1.663,.173,'gySteel','Rail')
            for y in (0,-1.047):
                q.b(.614*v,y,1.26,.094,.097,2.456,'gySteel','Upright')
                for i in range(15):q.b(.616*v,y-.056,.47+.102*i,.031,.007,.029,'gyBlack','Slot')
            q.b(.614*v,-.53,2.416,.094,1.149,.114,'gySteel','Header')
            q.b(.616*v,-.639,1.054,.123,.95,.091,'gyGloss','Safety rail')
            for i,k in enumerate(('gyRed','gyAtlantic','gyYellow','gyGreen')):
                h=.352+i*.483
                q.rod((.611*v,-.051,h),(1.007*v,-.051,h),.027,'gySilver','Pin',8)
                for j in range(2):
                    a=.714+.084*j
                    q.rod((a*v,-.051,h),((a+.074)*v,-.051,h),.218,k,'Disc',14)
                q.rod((.894*v,-.051,h),(.901*v,-.051,h),.063,'gySilver','Centre',9)
            q.rod((.773*v,-1.099,1.381),(.94*v,-1.099,1.381),.189,'gyBlack','Weight',12)
        q.rod((-1.079,-1.099,1.38),(1.079,-1.099,1.38),.023,'gySilver','Bar',9)
        q.rod((-.63,-1.047,2.373),(.63,-1.047,2.373),.023,'gyBlack','Pull-up',9)
        q.place('Gym | bench 0',0,-.949,.058)


def hall():
    g.group(K+'03 / Double-height training floor')
    q=G
    block(q,-15.608,14.061,58.471,74.241,-.173,-.009,'gyDeck','Subfloor')
    r=Random(2025)
    nx=30;ny=16;w=29.373/nx;d=15.397/ny
    for i in range(nx):
        for j in range(ny):
            x=-15.451+(i+.5)*w;y=58.673+(j+.5)*d
            q.b(x,y,-.016,w-.004,d-.004,.036,r.choices(('gyDeck','gyForm','gyTar','gyRubber'),(67,21,7,5))[0],'Rubber tile',r=.0013)
    # Recessed mirror apron and full-height viewing wall behind the lifting platforms.
    block(q,-15.661,-15.431,58.527,74.181,0,4.174,'gyPaint')
    block(q,13.844,14.121,58.426,74.131,0,4.11,'gyPaint')
    block(q,-15.562,9.998,73.964,74.254,0,4.212,'gyPaint')
    block(q,-15.513,13.973,58.431,58.649,0,1.319,'gyPaint')
    for x,X in ((-15.572,-7.318),(6.727,14.053)):
        block(q,x,X,58.442,58.634,1.31,3.953,'gyPaint')
    block(q,-7.334,6.765,58.407,58.686,3.61,4.157,'gySteel')
    # West-facing opening, sealed to the shoulders of the old shell.
    q.curtain(-.294,58.535,14.117,1.318,3.649,7,'gySteel','clearPane',2.98,'Daylight',.081)
    for v in(-1,1):
        x=6.756 if v>0 else -7.336
        q.b(x,56.928,1.942,.124,3.243,1.194,'gySteel','Return')
    q.b(-.289,56.947,1.301,14.178,3.291,.057,'gySteel','Flashing')
    for x,X in ((-15.435,-7.308),(6.762,13.87)):
        n=4
        for i in range(n):
            s=(X-x)/n;u=x+s*(i+.5)
            q.b(u,58.666,2.739,s-.049,.086,1.655,'gyFrost','High light')
            frame(q,u,58.696,2.718,s,1.741,'gySteel')
    for side in (-1,1):
        a=q.sub(-15.377 if side<0 else 13.773,66.432,0,pi/2 if side<0 else -pi/2)
        n=7 if side<0 else 6
        for j in range(n):
            u=-6.526+2.131*j
            a.b(u,.0,1.386,2.122,.056,2.348,'gySea','Mirror')
            a.b(u,-.006,3.022,2.092,.043,.776,'gyFrost','Clerestory')
            frame(a,u,-.032,3.022,2.129,.821,'gySteel')
            a.b(u,-.058,2.583,2.125,.112,.073,'gySteel','Head')
        a.b(.012 if side<0 else -.976,.108,2.941,14.684 if side<0 else 12.966,.242,.131,'gyBlack','Cill')
    for i in range(13):
        x=-14.333+i*1.937
        q.b(x,73.952,1.336,1.929,.065,2.372,'gySea','Mirror')
        q.b(x,73.898,2.889,1.881,.063,.607,'gyFrost','Transom')
        q.b(x-.978,73.857,2.918,.064,.111,.738,'gySteel','Mullion')
    q.b(-2.785,73.828,2.522,25.261,.143,.089,'gySteel','Head')
    # South door from the new reception corridor into the gym.
    u=q.sub(11.961,74.093,0,pi)
    for v in(-1,1):
        u.b(v*1.586,.014,1.968,.756,.223,3.939,'gyAir','Return')
        u.b(v*1.246,-.034,1.219,.121,.257,2.418,'gySteel','Door trim')
    u.b(0,0,3.168,2.591,.247,1.501,'gyAir','Head')
    u.text('GYM',0,-.14,2.709,.246,'gyPurple')
    # Geometry above the acoustic ceiling. The public reference shows a corrugated
    # roof, pendant lines and the white circular luminaires around the posts.
    block(q,-15.631,14.168,58.362,74.362,4.371,4.593,'gyBlue','Ceiling')
    for j in range(90):
        q.b(-.763,58.461+j*.176,4.367,29.579,.102,.141,'gyBlue','Fold')
    for i in range(6):
        x=-14.884+i*5.671
        q.b(x,66.283,4.209,.192,15.799,.273,'gyBlue','Beam')
        q.b(x,66.277,4.051,.261,15.749,.062,'gySteel','Flange')
    for y in (59.039,65.341,70.126,73.771):
        q.b(-.901,y,4.049,28.967,.165,.285,'gySteel','Girder')
    for x in(-9.247,-3.318,2.253,7.911):
        q.b(x,66.528,2.093,.196,.212,4.205,'gyAir','Column')
        for v in(-1,1):q.b(x+v*.095,66.518,.653,.069,.273,1.305,'gyBlack','Rubber padding')
        q.b(x,66.527,1.767,.236,.231,1.033,'gyBlueLight','Illuminated sleeve')
        g.torus('Ring light',q.p(x,66.521,2.988),.739,.032,'gyWhite',30,7)
        for j in range(3):
            a=tau*j/3
            q.c(x+.743*cos(a),66.521+.743*sin(a),3.631,.009,1.304,'gySilver','Suspension',6)
        q.light('Gym | ring',(x,66.524,2.711),55,1.726,1.572,colour=(.727,.766,1.))
    for i in range(4):
        y=60.741+i*3.939
        for j in range(6):
            x=-12.886+j*4.832
            q.b(x,y,3.619,4.317,.069,.067,'gyWhite','LED strip')
            for v in(-1,1):q.c(x+v*1.887,y,3.943,.006,.698,'gySteel','Wire',5)
        for j in range(3):
            x=-10.326+9.717*j
            q.light('Gym | overhead',(x,y,3.338),179.,7.288,2.361,colour=(1.,.904,.785))
    q.light('Gym | north skylight',(-12.373,66.313,3.246),372.,2.934,9.271,colour=(.736,.847,1.0))
    q.light('Gym | far window',(5.326,72.61,3.017),214.,7.821,1.999,colour=(.794,.887,1.0))
    # Ceiling drops, rail channels and surface cable runs
    for y in (59.022,69.884,72.774):
        for j in range(2):
            q.rod((-15.36,y+j*.155,3.841),(13.89,y+j*.155,3.841),.037,'gySteel','Conduit',8)
        for j in range(17):
            q.b(-14.344+j*1.686,y+.077,3.961,.035,.288,.317,'gyMetal','Drop')
    # White gable and lettering behind the free weights.
    a=q.sub(-15.21,66.511,0,pi/2)
    a.b(0,-.017,2.462,6.375,.18,2.293,'gyAir','Gable')
    a.b(0,-.093,2.479,5.157,.103,1.922,'gyPaint','Brand panel')
    lettering(a,.217,-.155,2.577,1.419)
    a.text('STUDENTS’ UNION UCL',0,-.157,1.801,.124,'gyPurple')
    for v in(-1,1):
        a.bar((3.282*v,-.193,1.853),(1.428*v,-.191,3.521),.18,.157,'gySteel','Angle brace')
        a.b(2.431*v,-.112,2.847,.681,.046,.349,'gySteel','Vent')
        for j in range(5):a.b(2.43*v,-.137,2.734+.057*j,.637,.026,.028,'gyBlack','Grille')
    a.b(0,.018,3.899,7.557,.304,.957,'gyPaint','High gable')
    for v in(-1,1):
        a.bar((2.026*v,-.11,3.034),(.685*v,-.11,4.212),.216,.157,'gySteel','Angle brace')
    for y in (58.55,74.083):
        q.b(-.803,y,4.067,29.639,.248,.879,'gySteel','Upstand')
    for x in(-15.524,13.94):q.b(x,66.342,4.113,.17,15.68,.868,'gySteel','Upstand')
    # Flashing around the new roof and a shallow ridge below the EA plant silhouette.
    for y in (58.427,74.242):q.b(-.749,y,4.701,29.891,.229,.267,'gyMetal','Flashing')
    for x in(-15.575,14.014):q.b(x,66.324,4.705,.178,15.941,.277,'gySteel','Edge')
    for i in range(25):q.b(-15.36+i*1.192,66.294,4.637,.061,15.737,.107,'gySteel','Seam')
    for i in range(4):
        x=-4.263+3.263*i
        q.b(x,68.709,5.494,2.893,2.967,1.796,'gyMetal','Rooftop vent')
        for j in range(8):q.b(x,67.226,4.858+.182*j,2.916,.119,.107,'gySteel','Fins')
        q.c(x,68.704,6.408,.788,.092,'gyCharcoal','Fan',16)
        for j in range(5):g.torus('Ring',q.p(x,68.704,6.462),.174+.131*j,.019,'gySilver',20,5)
def layout():
    q=G;g.group(K+'04 / Cardio, resistance and free weights')
    for i in range(9):q.place('Gym | belt drive',-10.048+i*1.416,60.261,.002,pi-.207)
    for i in range(4):q.place('Gym | steps',3.069+i*1.317,60.367,.002,pi)
    for i in range(4):q.place('Gym | stationary bike',8.887+i*1.223,60.213,.002,pi)
    for j,x in enumerate((-6.201,-.496,5.087)):
        q.place('Gym | cable station',x,66.599 if j!=1 else 65.739,.002)
        for v in(-1,1):
            if j!=1:q.place('Gym | leg extension',x+v*1.712,65.299,.002)
            q.place('Gym | pulldown',x+v*1.672,67.788,.002,pi)
    for j in range(3):
        q.place('Gym | leg extension',9.941+j*1.479,65.261,.002)
        q.place('Gym | pulldown',9.833+j*1.328,67.268,.002,pi)
    for i in range(6):q.place('Gym | lifting platform',-8.602+i*3.121,73.229,.0)
    for i in range(6):q.place('Gym | weights',-14.627,60.364+i*2.312,0,pi/2)
    for i in range(5):
        q.place('Gym | bench '+str((i+1)%2),-12.092,61.01+i*2.585,.0,-pi/2)
    # Wipes, a small clock and water station just inside the door.
    f=q.sub(8.933,73.343)
    for v in(-1,1):
        f.c(v*.207,-.254,.387,.181,.741,'gySteel','Recycling',14)
        f.c(v*.207,-.254,.747,.178,.143,'gyGloss','Rim',14)
        f.c(v*.207,-.254,.829,.089,.039,'gyBlack','Opening',12)
    f.b(0,-.123,1.411,.513,.378,.533,'gyAir','Wipes',r=.026)
    f.b(0,-.314,1.342,.244,.012,.057,'gyBlack','Slot')
    f.b(0,-.331,1.279,.166,.017,.11,'gyPaint','Tissue')
    f.b(0,-.431,2.462,1.026,.122,.345,'gyBlack','Timer')
    f.text('08  24',0,-.503,2.475,.236,'gyAqua')
def path():
    # The first four coordinates coincide with the existing Theatre arrival.
    pts=[(11.952,96.708,.091),(11.952,94.991,.15),(11.952,91.604,GROUND),(11.877,90.39,GROUND),
         (11.022,87.721,GROUND),(11.022,85.381,GROUND),(11.187,84.492,GROUND),(11.773,83.961,GROUND),
         (12.922,83.82,GROUND),(14.913,83.814,GROUND),(16.312,83.689,GROUND),(16.811,83.182,GROUND),(16.962,82.239,GROUND)]
    for i in range(3):
        z=GROUND+RISE*i;h=z+RISE*.5
        if i:pts.extend([(19.282,81.683,z),(19.039,82.041,z),(18.622,82.199,z),(17.569,82.226,z),
                         (17.208,82.111,z),(17.041,81.727,z)])
        pts.extend([(16.998,80.778,z),(17.011,80.538,z+RISER),(17.002,76.993,h),(17.03,76.462,h),
                    (17.287,76.113,h),(17.688,76.002,h),(18.682,76.027,h),(19.035,76.157,h),
                    (19.297,76.501,h),(19.336,76.92,h),(19.325,77.079,h+RISER),(19.312,80.562,h+RISE*.5),(19.332,80.948,h+RISE*.5)])
    pts.extend([(19.242,82.299,LEVEL),(18.728,82.686,LEVEL),(17.958,82.784,LEVEL),(13.501,82.599,LEVEL),
        (12.729,82.283,LEVEL),(12.281,81.57,LEVEL),(12.305,79.716,LEVEL),(12.309,77.814,LEVEL),(12.306,75.199,LEVEL),
        (12.013,73.066,LEVEL),(11.768,71.488,LEVEL),(11.163,70.815,LEVEL),(10.021,70.353,LEVEL)])
    return pts
def views():
    q=G
    F.shot(560,'Bloomsbury Theatre • upper sports entrance',(10.647,83.739,3.349),(14.31,83.878,3.433),18)
    F.shot(561,'Ascending to TeamUCL Gym',(16.667,82.179,GROUND+1.65),(17.623,76.334,GROUND+3.169),18)
    q.shot(562,'TeamUCL Gym • reception',(13.461,83.309,1.612),(11.913,78.313,1.454),19)
    q.shot(563,'TeamUCL Gym • from the cardio deck',(3.961,59.542,3.154),(-4.418,67.806,.976),18.9)
    q.shot(564,'Olympic platforms',(8.667,69.619,1.621),(-2.173,72.028,1.507),23)
    q.shot(565,'The cable stations',(5.877,63.169,1.617),(-2.166,67.725,1.342),18.5)
    q.shot(566,'Free weights',(-10.714,71.373,1.613),(-13.018,64.229,1.617),20)
    q.shot(567,'Cardio • the high windows',(-9.99,62.889,1.577),(-2.119,60.627,1.353),21.5)
    q.shot(568,'TeamUCL • white gable',(-8.985,63.325,1.676),(-15.228,66.321,1.614),20)
    q.shot(569,'Linear pendants and circular light',(10.879,69.783,1.551),(.588,64.058,2.086),23)
    F.walk('TeamUCL Gym • Gordon Street via the Theatre and third-floor reception',path())
    q.walk('TeamUCL Gym • weights, benches and cardio',[(10.021,70.353,0),(6.391,70.209,0),(1.26,70.254,0),
         (-6.357,70.256,0),(-9.195,70.19,0),(-10.081,69.994,0),(-10.328,69.538,0),(-10.359,67.027,0),
         (-10.317,63.441,0),(-10.007,62.869,0),(-9.629,62.612,0),(-8.831,62.464,0),(-1.378,62.413,0),
         (6.933,62.349,0),(11.321,62.388,0),(12.416,62.696,0)])
def build():
    equipment();flights();reception();hall();layout();views()

