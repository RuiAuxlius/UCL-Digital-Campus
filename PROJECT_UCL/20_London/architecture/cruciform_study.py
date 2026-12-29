"""Library-route connections in the Burwell conversion."""
from cruciform_parts import *
from cruciform_tiles import paneltext
def build():
    group(D+'16 • Library links')
    # Retain both legacy routes and their endpoints. Pass 61 mm further
    # from the plaster columns in the silent reading room.
    silent='Cruciform • silent reading wing'
    for v in ROUTES[silent][1:4]:v[0]=27.797
    ROUTES[silent].insert(1,[27.797,-108.443,F+1.61])
    f=Face(-1.041,-110.965,pi-.024)
    for i in (-1,1):
        f.b(i*.948,-.061,F+1.162,.091,.163,2.353,'oakLight','Portal')
    f.b(0,-.062,F+2.503,2.119,.159,.385,'wallIvory','Portal')
    paneltext(f,0,.033,F+2.467,1.569,.261,['Lecture Theatres    |    Quiet study'])
    for i in (-1,1):
        f=Face(24.406,-111.159,.898)
        # Low contrasting fin at the junction on the approach to quiet study.
        f.b(i*.921,.021,F+1.267,.061,.057,2.537,'oakLight','Reading room frame')
    # An inset information rail with the collection and services.
    for i,x in enumerate((4.014,7.612,10.172)):
        f=Face(x,-120.282,pi)
        paneltext(f,0,.055,F+1.644,1.671,.378,[
            ['Quiet study  >','No calls in this area'],['Medical collections','Anatomy and physiology'],['Individual desks','Library services']][i])
    f=Face(13.369,-116.516,pi*.75)
    paneltext(f,0,.048,F+1.694,.963,.357,['Cruciform Hub','Quiet study'])
    f=Face(-8.858,-96.495,0)
    ucl(f,-.811,1.184,F+2.346,1.367,'Seminar Rooms',.341)
    # Individual oak ribs around the light well at the quiet end.
    for k in range(7):
        y=-106.954-k*3.41
        for i in range(6):
            box('Daylight lining',(33.784,y+.043*i,F+1.671),(.212,.026,2.034),'oakLight')
        box('Daylight ledge',(33.735,y+.118,F+.58),(.386,.411,.061),'cuWarm')
    # Blue and red fabric, narrow desks, journals and trim in the
    # lower-ground seminar gallery and its approach.
    for i in range(3):
        x=-10.03-i*5.35
        q=Face(x,-93.241)
        for u in (-2.457,-1.635,-.837,-.022,.803):
            q.b(u,.012,F+1.359,.038,.057,2.721,'cuSilver','Mullion')
        q.b(-.857,.018,F+1.274,3.357,.028,.106,'cuDove','Safety etch')
        q.b(1.611,.014,F+2.444,1.752,.137,.448,'wallIvory','Return')
        ucl(q,1.588,.1,F+2.424,1.397,'Seminar Room',.314,cap='Cruciform Hub')
        q=Face(x,-86.731)
        for j in range(9):
            q.b(-.267,.079,F+1.95-.081*j,1.117+(j%5)*.187,.012,.016,'cuSnow','Notes')
        for j in range(8):ring(q,.998,.091,F+1.613,.311-j*.034,.008,'cuDove',19)
        for j in range(3):
            box('Course reader',(x,-90.684+(j-1)*.766,F+.801),(.336,.24,.049),('cuJade','cuBole','cuMist')[j],rot=.155*(j-1))
    for x,y in [(2.731,-118.85),(6.663,-118.798),(10.279,-118.707),(13.225,-117.643),(17.081,-114.722),(20.219,-112.768),(23.378,-111.509),(26.308,-110.194),(-7.667,-107.776),(-9.186,-102.713),(-9.844,-94.151)]:
        spot(Face(x,y),0,0,C-.129,3.237,2.326,127,.121)
    route('Cruciform • reading room via the central gallery',[at(x,y,F)for x,y in [(-1.194,-118.643),(9.731,-118.911),(11.636,-118.899),(12.883,-118.119),(15.53,-116.209),(18.962,-113.561),(19.366,-112.714),(19.722,-111.237),(21.421,-110.188),(22.483,-110.052),(23.437,-110.572),(24.44,-111.15),(25.713,-110.664),(26.56,-109.114),(27.736,-106.922)]])
    route('Cruciform • glass seminar rooms',[at(x,y,F)for x,y in [(-4.588,-107.576),(-5.007,-108.466),(-6.499,-108.746),(-8.678,-106.658),(-9.187,-104.974),(-9.123,-97.554),(-9.487,-95.321),(-8.551,-93.57),(-8.317,-92.718),(-8.042,-89.16),(-9.107,-88.047)]])
    for i,name,x,y,X,Y,l in [
        (886,'Cruciform • seminar corridor',-9.192,-94.483,-15.333,-92.736,21),
        (887,'Cruciform • small-group learning',-8.008,-87.495,-10.61,-91.256,19),
        (888,'Cruciform • upper light and oak',27.777,-126.336,31.481,-122.011,21),
        (889,'Cruciform • island computing',22.859,-98.679,19.864,-104.57,20),
        (890,'Cruciform • journals and daylight',28.012,-115.353,33.169,-118.196,22),
        (891,'Cruciform • collection beside the Hub',7.171,-105.041,10.462,-110.414,20)]:
        camera(i,name,at(x,y,F),(X,Y,F+1.434),l)
