"""Working interpretation of the Natural Sciences common room, drawing on
the visual vocabulary of the refurbished building's learning spaces."""
from maps_earth import *
from maps_earth_wing import NATS,DIV,timber
def group_tables():
    f=E
    for j,x in enumerate((-28.661,-32.087)):
        q=f.at(x,6.802)
        q.col('Top',0,0,.758,.853,.071,W,31)
        q.col('Stem',0,0,.379,.074,.698,S,12)
        q.col('Plate',0,0,.046,.379,.072,S,17)
        q.col('Cable',0,0,3.582,.007,1.686,IRON,6)
        q.col('Pendant',0,.0,2.766,.314,.192,W,19,.239)
        q.col('Light',0,0,2.676,.302,.041,GLOW,24)
        q.light('Natural Sciences | round table',0,0,2.566,37.,1.227,1.267)
        for i in range(5):
            p=q.at(a=.176*j+.341+i*tau/5)
            p.ins('KLB • lounge tub '+str((2*j+i)%3),0,1.091,0,.064*sin(i))
            if i%2:
                p.b('Notebook',0,.523,.812,.224,.287,.032,('erSienna',PAPER)[j])
                for k in(-1,1):p.b('Note',0,.561+.021*k,.829,.14,.008,.004,INK)
            else:
                p.b('Laptop',0,.489,.801,.347,.232,.016,S)
                p.b('Keyboard',0,.449,.812,.303,.126,.003,INK)
                p.b('Display lid',0,.366,.923,.347,.019,.244,S)
                p.b('Display',0,.379,.926,.312,.007,.204,'mpIce')
        q.ins('ASCR | coffee',0,0,.796)
    q=f.at(-31.957,11.319)
    q.b('Pigeonhole backing',0,-.017,1.554,5.611,.176,1.193,ASH)
    for j in range(5):
        z=1.007+j*.222
        q.b('Shelf',0,-.195,z,5.522,.379,.038,ASH)
        for i in range(17):
            x=(i-8)*.322
            q.b('Divider',x,-.194,z+.109,.019,.358,.217,ASH)
            if j<4 and (i+j)%3==1 and i<16:
                q.b('Book',x+.147,-.277,z+.049,.232,.279,.048,(S,W,WO)[(i+j*j)%3])
                q.b('Page',x+.147,-.419,z+.049,.216,.008,.034,W)
    q.b('Cabinet',0,-.183,.477,5.611,.42,.94,PAPER)
    q.b('Shelf',0,-.318,.944,5.717,.686,.073,W)
    q.b('Board',0,-.022,2.827,5.819,.117,1.214,W)
    q.b('Face',0,-.096,2.857,5.682,.052,1.091,BLUE)
    q.txt('Natural Sciences',0,-.131,2.912,.329)
    q.txt('Common Room     /     G25',0,-.131,2.569,.151,'erFrost')
    q=f.at(-27.839,11.32)
    notice(q,'Upcoming events',1.985,2026,BLUE)
def water_station():
    f=E
    q=f.at(-36.626,7.527,T)
    q.b('Cabinet',0,-.341,.421,4.967,.682,.847,W)
    q.b('Top',0,-.353,.879,5.036,.766,.082,'erGrain')
    for i in range(7):
        x=(i-3)*.684
        q.b('Door',x,-.684,.469,.667,.053,.739,PAPER)
        q.b('Handle',x,-.719,.744,.168,.036,.027,IRON)
    for i in(-1,1):
        x=1.239*i
        q.b('Sink',x,-.398,.933,.729,.478,.026,S)
        q.b('Bowl',x,-.398,.951,.67,.397,.023,IRON)
        q.path('Spout',[(x,-.173,.957),(x,-.173,1.239),(x,-.199,1.314),(x,-.266,1.346),(x,-.353,1.323),(x,-.381,1.224)],.019,IRON)
    q.b('Water',0,-.317,1.234,.441,.491,.634,INK)
    q.b('Panel',0,-.57,1.343,.373,.071,.204,IRON)
    q.b('LED',0,-.611,1.399,.277,.016,.053,GLOW)
    for i in(-1,1):
        q.ins('ASCR | coffee',i*1.839,-.512,.929)
        q.b('Wall unit',i*1.328,-.178,2.33,2.221,.357,1.164,W)
        for j in(-1,1):q.b('Door',i*1.328+j*.541,-.368,2.392,1.069,.046,1.017,PAPER)
    # A simple whiteboard with a phase portrait, stools tucked under.
    q=f.at(-23.023,7.573,-T)
    q.b('High desk',0,-.353,.952,4.434,.714,.061,ASH)
    for j in range(4):
        x=(j-1.5)*1.087
        for a in(-1,1):
            q.b('Leg',x+.337*a,-.361,.481,.038,.531,.902,W)
        q.b('Foot',x,-.904,.03,.46,.413,.049,IRON)
        q.col('Leg',x,-.904,.342,.042,.631,IRON,10)
        q.b('Stool',x,-.875,.689,.452,.418,.118,(MOSS,GREEN,RED,FLOOR)[j],.008)
    q.b('Board',0,-.027,2.093,4.096,.069,1.671,S)
    q.b('Panel',0,-.075,2.094,4.014,.041,1.589,W)
    q.b('Trough',0,-.144,1.299,4.169,.184,.053,IRON)
    q.txt('G25',1.617,-.109,2.621,.23,BLUE)
    for i in range(7):
        pts=[(-.328+1.286*cos(k*.19+.141*i),-.105,2.096+.413*sin(k*.37+.451*i))for k in range(35)]
        q.path('Marker',pts,.007,BLUE if i%2 else GREEN,4)
def views():
    for i,t,a,b,l in (
       (1834,'Landing',(-25.454,13.876,1.743),(-25.873,10.789,2.057),17.39),
       (1835,'Common Room',(-25.704,10.201,1.618),(-30.464,6.801,1.369),20.177),
       (1836,'Hanging baffles',(-26.327,5.132,1.485),(-33.712,7.671,1.997),21.355),
       (1837,'Tables and pigeonholes',(-34.437,5.607,1.551),(-30.833,8.53,1.296),20.494),
       (1838,'Services',(-33.577,8.769,1.625),(-36.046,6.769,1.572),20.32),
       (1839,'Standing desk',(-26.994,6.264,1.49),(-23.231,7.651,1.365),21.88)):
        shot(E,i,'KLB | Natural Sciences / '+t,a,b,l)
    E.walk('KLB | G25 Natural Sciences from the Wilkins link',[(x,y,.008)for x,y in ((JOINT,13.176),(-21.827,12.863),(-24.023,12.81),(-24.985,12.756),(-25.426,12.454),(-25.628,11.961),(-25.663,10.084),(-26.073,9.557),(-26.656,9.175),(-27.402,9.047),(-32.915,9.041),(-34.141,8.873),(-34.577,8.371),(-34.684,7.429))])
    E.walk('KLB | G25 front windows',[(x,y,.008)for x,y in ((-34.684,7.429),(-34.545,5.823),(-34.217,5.182),(-33.712,4.91),(-33.101,4.837),(-31.762,4.794),(-28.379,4.781),(-26.661,4.835),(-26.073,5.185),(-25.737,5.668),(-25.667,6.687),(-25.656,10.116))])
def build():
    group(STUDY);f=E
    timber(f,-36.748,-22.94,3.899,11.536)
    f.slab('Ceiling',-36.816,-22.941,3.811,11.548,4.112,4.269,W)
    # Long suspended acoustic fins follow the architect's common room photo.
    for j in range(28):f.b('Baffle',-35.828+.426*j,7.619,3.837,.059,5.367,.54,'erPaper')
    for y in(5.238,7.548,9.851):f.b('Track',-30.087,y,4.021,11.691,.089,.081,IRON)
    for x in(-34.992,-32.169,-28.626,-25.581):
        f.light('Natural Sciences | diffuse',x,8.351,3.441,103.,2.633,3.857)
    water_station();group_tables();views()
