"""Details from the postgraduate handbooks, and a small mathematical
history exhibition in the corridors. The exhibition design is interpretive.
"""
from maps_math import *
from maps_graphics import stroke,panel
def lockers():
    g.group(D+'23a Student services / 503 lockers')
    f=floor(5)
    a=f.at(1.039,9.166)
    a.b('Cabinet',0,-.277,.998,2.464,.424,1.889,INK)
    for j in range(6):
        for k in range(3):
            z=.399+k*.615;x=.402*(j-2.5)
            a.b('Locker',x,-.508,z,.39,.046,.603,'mpSlate'if(j+2*k)%4 else'mpHague',.006)
            a.b('Number plate',x-.081,-.534,z+.112,.162,.019,.071,PAPER)
            a.txt(str(j+1+6*k).zfill(2),x-.083,-.546,z+.111,.046,'nIron')
            for l in(-1,0,1):a.b('Vent',x,-.535,z+.209+.021*l,.242,.013,.008,INK)
            a.rod('Lock',(x+.117,-.517,z+.053),(x+.117,-.556,z+.053),.024,METAL,8)
            a.b('Keyway',x+.117,-.557,z+.053,.007,.004,.027,INK)
            a.b('Pull',x+.116,-.559,z-.046,.018,.043,.113,METAL,.003)
    a.b('Side rail',0,-.281,1.957,2.507,.492,.079,'mpRail',.004)
    signs(a,'Student lockers',0,1.862,2.286,'mpHague',.136)
    # Pigeonholes have been part of 502 for years. On the wall to the left,
    # index cards suggest the staff display without any identifying portraits.
    g.group(D+'23b Student services / 502 display')
    q=f.at(10.698,11.651,pi)
    q.panel(.0,-.019,1.674,2.338,1.478,'mpSlate',INK)
    q.txt('DEPARTMENT  OF  MATHEMATICS',-.058,-.062,2.281,.091)
    with g.prototype('Maths | staff card'):
        O.b('Mount',0,-.064,0,.164,.021,.237,PAPER)
        O.b('Image',0,-.081,.029,.128,.016,.141,'mpLine')
        O.rod('Silhouette',(0,-.091,.047),(0,-.096,.047),.033,'mpSlate',11)
        O.shape('Silhouette',[(-.057,-.033),(.057,-.033),(.032,.004),(-.025,.004)],-.096,-.091,'mpSlate')
        O.b('Rule',0,-.079,-.073,.113,.014,.008,INK)
    for j in range(10):
        for k in range(4):
            x=.216*(j-4.5)
            q.ins('Maths | staff card',x,0,1.114+.284*k)
            q.b('Colour',x,-.081,1.022+.284*k,.086,.019,.008,('mpBell','mpOxford','mpHague','tPlum')[k])
    a=f.at(6.293,11.661,pi)
    a.b('Event notice',0,-.044,1.667,.642,.062,.993,'mpOxford',.004)
    a.txt('502',0,-.084,1.962,.132)
    a.txt('STUDENT',0,-.083,1.752,.079)
    a.txt('COMMON ROOM',0,-.083,1.644,.072)
    a.txt('Departmental events',0,-.083,1.366,.041,'mpCorn')
def origins():
    g.group(D+'23c UCL200 / a corridor history')
    # Each panel gives a real date, a brief caption and an original illustration.
    topics=(
        ('1828','Augustus De Morgan','The first mathematics lecture','5 November',0),
        ('1902','The Astor Chair','Pure Mathematics','M. J. M. Hill',1),
        ('1938','Harrie Massey','Applied Mathematics','Goldsmid Chair',2),
        ('1958','25 Gordon Street','Mathematics moves into','the former University Hotel',3),
        ('2019','The fourth floor','New rooms for teaching','and research',4))
    for i,(year,title,subtitle,text,kind)in enumerate(topics):
        n=i+4
        f=floor(n)
        x=-13.423 if n<=6 else -11.908
        y=10.409 if n<=6 else 10.038
        q=f.at(x,y,T)
        q.b('Backing',.0,-.022,1.562,1.601,.071,2.263,'mpHague' if n%2 else 'mpOxford',.007)
        q.b('Mount',0,-.064,1.597,1.481,.031,2.047,'mpIvory')
        q.txt('UCL200',-.4,-.091,2.416,.142,'mpOxford')
        q.txt(year,.428,-.091,2.418,.129,'mpBell')
        q.b('Rule',0,-.091,2.277,1.234,.009,.009,'mpSlate')
        q.txt(title,0,-.092,1.198,.103,'mpOxford')
        q.txt(subtitle,0,-.089,.961,.078,'mpCharcoal')
        q.txt(text,0,-.089,.826,.078,'mpCharcoal')
        tone=('mpHague','mpCorn','mpBell','mpSlate')
        for j in range(22):
            a=tau*j/22
            if kind==0:
                pts=[(.437*cos(a)*cos(t)+.213*sin(a)*sin(t),1.799+.305*sin(t))for t in(tau*k/38 for k in range(39))]
            if kind==1:
                pts=[(.47*cos(a),1.781+.341*sin(a)),(.47*cos(4*a),1.781+.341*sin(4*a))]
            if kind==2:
                pts=[(.398*cos(t+a),1.776+.278*sin(t-a))for t in(tau*k/32 for k in range(33))]
            if kind==3:
                x0=(j-10.5)*.043
                pts=[(x0,1.437),(x0,1.982+.046*cos(16*x0)),(x0+.086,2.101)]
            if kind==4:
                pts=[(.488*cos(a),1.448),(.488*cos(a+2.258),2.118)]
            stroke(q,pts,-.095-.0004*j,.007,tone[j%4])
        if n in(7,8):
            a=f.at(11.451,10.097,-T)
            panel(a,n+1,1.278,1.676)
            a.dado(-.941,.971)
            marker=f.at(.661,11.978,T)
            marker.txt('UCL',.345,-.151,2.509,.246,'mpIce')
            f.at(.754,11.089).dado(.0,.613)
            f.at(5.579,11.177).dado(.0,5.866)
            if n==8:panel(f.at(5.573,12.608,-T),6,1.632)
            else:notice(f.at(-4.157,11.159),'MATHEMATICS',2.396,253,'mpSlate')
    # Portraits and page facsimiles are intentionally omitted.
    q=floor(6).at(-2.223,9.203)
    panel(q,3,1.84,1.653)
    notice(floor(6).at(2.831,9.195),'STUDENT INFORMATION',2.11,217,'mpOxford')
def tea():
    from maps_physics import floor,AREA
    f=floor(0)
    g.group(AREA[0]+' / 03 E3 and E7 kitchenette')
    a=f.at(7.579,4.045,T)
    a.b('Plinth',0,-.252,.127,3.581,.491,.254,INK)
    a.b('Base unit',0,-.251,.538,3.531,.497,.761,'mpFelt')
    for j in range(6):
        x=(j-2.5)*.586
        a.b('Door',x,-.503,.486,.579,.047,.782,'mpIvory',.003)
        a.b('Pull',x,-.548,.782,.142,.042,.023,METAL)
    a.b('Counter',0,-.311,.927,3.647,.659,.074,'mpSmoke',.009)
    a.b('Splashback',0,-.046,1.102,3.641,.096,.297,METAL)
    a.b('Basin',.332,-.34,.964,.677,.452,.037,METAL,.013)
    a.b('Sink',.333,-.34,.986,.564,.34,.008,'mpCharcoal',.002)
    a.path('Tap',[(.382,-.129,.959),(.382,-.138,1.274),(.382,-.211,1.316),(.381,-.312,1.265),(.381,-.312,1.223)],.019,METAL,7)
    a.ins('Maths | kettle',-.632,-.301,.966,.171)
    for j in range(5):a.ins('Maths | mug',.852+.141*j,-.388+.113*cos(1.923*j),.966,.169*j)
    for j in range(3):
        q=a.at(-1.479+.186*j,-.32)
        q.col('Canister',0,.0,1.098,.078,.265,'mpSlate',17)
        q.col('Lid',0,.0,1.229,.081,.033,METAL,17)
        q.txt(('TEA','COFFEE','SUGAR')[j],0,-.091,1.089,.032)
def build():
    lockers();origins();tea()
