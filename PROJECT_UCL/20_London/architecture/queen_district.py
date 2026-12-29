"""The public elevations facing the garden. Context only outside 23 Queen Square."""
from queen_support import *
from queen_square import A,K
import json
EXCLUDE={27445198,28226924,800170200,125297704,800170202,800170201,800170203,800172165}
facts={
# front datum, south/north extent, height, bays, storeys, surface
27445198:(-13.613,2.421,22.338,20.726,5,5,'qsFired'),
28226924:(-14.247,-30.876,-17.51,22.009,5,6,'qsBuff'),
800170200:(-14.266,-69.026,-61.858,17.715,3,4,'qsBuff'),
125297704:(-14.341,-61.857,-30.871,26.967,9,6,'qsFired'),
800170202:(-14.309,-4.143,2.407,19.26,3,5,'qsBuff'),
800170201:(-14.279,-10.868,-4.137,19.12,3,5,'qsFired'),
800170203:(-14.191,-17.518,-10.868,20.15,3,5,'qsBrown')}
def walls(f,w,h,k,n,m,main=False,name='',dormer=False):
    r=Random(int(w*159))
    each=(h-1.383)/n;step=w/k
    if main:
        for y,Y,a,b,c in ((-.187,.117,.012,.522,'qsLead'),(-.153,.038,.526,1.091,'qsLime'),(-.236,.135,h-.379,h-.148,'qsSand'),(-.241,.082,h-.163,h+.083,'qsLime')):
            block(f,-w/2,w/2,y,Y,a,b,c,'Stringcourse')
    tall=name=='Alexandra House'
    for j in range(n):
        v=1.07+each*j
        h0=v+.341;h1=v+each-.522
        if main and j in(1,2,n-1):f.b(0,-.094,v-.123,w+.114,.216,.164,'qsLime','Cornice')
        if main and name and j==0:
            f.b(0,-.112,v+.433,w,.193,3.716,'qsLime','Rusticated base')
            for p in range(8):f.b(0,-.218,v-.885+p*.406,w+.009,.031,.026,'qsSand','Joint')
            h0=v+.124;h1=v+each-.398
        for i in range(k):
            x=step*(.5+i)-w*.5
            u=min(step*.574,1.913);f0=-.294 if main else -.034
            if main and j==0 and ((name and i==k//2)or(not name and i==k-1)):
                top=h1+.328
                f.b(x,-.258,top*.5,u+.407,.178,top,'qsLead','Door reveal')
                f.b(x,-.377,top*.5,u,.103,top,'oakDark','Timber')
                f.b(x,-.456,top-.52,u-.233,.041,.772,'qsMirror','Glass')
                for v in(-1,1):
                    f.b(x+v*(.5*u+.218),-.341,top*.5,.217,.468,top,'qsWhite','Surround')
                    f.b(x+v*.411*u,-.449,1.061,.073,.049,1.894,'qsSand','Stile')
                for h in(.234,.897,1.774):f.b(x,-.449,h,u-.123,.072,.059,'qsGold','Rail')
                f.c(x+.291,-.542,1.143,.021,.388,'qsGold','Pull',8)
                f.b(x,-.349,top+.223,u+.957,.549,.603,'qsLime','Lintel')
                if name:
                    f.text(name,x,-.636,top+.228,min(.206,(u+.62)*1.55/len(name)),'qsDark')
                    g.torus('Patina',f.p(x-.376,-.476,1.651),.114,.016,'qsGold',15,5)
                for t in range(3):f.b(x,-.913+.247*t,.125+.08*t,u+.451,.311,.129,'qsLime','Step')
                continue
            mid=(h0+h1)*.5
            f.b(x,f0+.033,mid,u+.169,.09,h1-h0+.134,'qsDark','Reveal')
            f.curtain(x,f0-.021,u,h0,h1,3 if u>1.44 else 2,'qsLight'if m!='qsBrown'else'qsDark','qsMirror',mid,th=.046)
            if main:
                for v in(-1,1):
                    f.b(x,f0-.094,mid+v*(h1-h0)*.25,u,.043,.023,'qsWhite','Glazing bar')
                    f.b(x+v*(u+.187)/2,f0+.057,mid,.112,.274,h1-h0+.251,'qsLime'if tall else m,'Reveal')
                f.b(x,f0-.016,h0-.067,u+.459,.363,.116,'qsWhite','Sill')
                f.b(x,f0+.03,h1+.093,u+.383,.343,.182,'qsSand'if tall else m,'Lintel')
                if tall and j in(1,2):
                    f.b(x,f0+.071,h1+.306,.341,.421,.287,'qsLime','Key')
                    for k0 in(-1,1):f.b(x+k0*u*.56,f0+.121,h1+.241,.268,.321,.171,'qsLime','Shoulder')
    if dormer:
        for x in(-w*.356,0,w*.356):
            f.b(x,1.161,h+.703,1.974,1.712,1.537,'qsZinc','Dormer')
            f.curtain(x,.273,1.148,h+.083,h+1.351,2,'qsWhite','qsMirror')
            f.section([(x-1.136,h+1.42),(x,h+2.092),(x+1.136,h+1.42)],.083,2.114,'qsLime','Pediment')
def tower(f):
    # Articulated pale concrete frame of Queen Square House, east of the library.
    p=Polygon([(43.1,13.61),(44.91,44.02),(73.38,43.91),(73.63,13.),(59.37,13.13)])
    extrude(f,'Queen Square House',p,-2.71,42.962,'qsSand')
    extrude(f,'Plant',p.buffer(-2.621,join_style=2),42.941,44.732,'qsZinc')
    for k in range(2):air(f,50.229+k*10.332,39.206,44.716,4)
    loop=list(p.exterior.coords)
    for j,((x,y),(X,Y)) in enumerate(zip(loop,loop[1:])):
        w=hypot(X-x,Y-y)
        q=f.sub(X,Y,0,atan2(y-Y,x-X))
        for i in range(5):
            x0=w*(i+.5)/5
            for u in (.11,1.226):q.b(x0-w*.1+u,-.222,21.628,.312,.651,42.795,'qsLime','Fins')
            for v in range(12):
                t=1.434+3.403*v
                q.b(x0+.376,-.231,t+1.422,w*.2-1.302,.22,3.431,'qsBuff','Infill')
                q.curtain(x0+.487,-.417,w*.2-1.468,t,t+2.032,3,'qsWhite','qsMirror',t+1.642,th=.061)
                q.b(x0+.51,-.337,t-.068,w*.2-1.287,.411,.086,'qsLime','Drip sill')
    u=f.sub(43.485,22.882,0,-pi/2-.0595)
    paving(u,-17.133,8.171,-5.132,.13,'qsSand',1.428,.101)
    u.b(0,-.667,1.716,6.129,.97,3.512,'qsLime','Porch')
    u.b(0,-1.72,3.522,7.213,2.758,.591,'qsWhite','Canopy')
    u.text('INSTITUTE OF NEUROLOGY',0,-3.117,3.531,.319,'qsInk')
    u.curtain(0,-1.231,4.682,.421,3.19,4,'qsDark','qsMirror',2.444)
    for i in range(3):u.b(0,-2.109+.298*i,.125+.115*i,5.213,.517,.194,'qsLime','Step')
def build():
    g.group(K+'05 / The west side of Queen Square')
    ws={w['id']:w for w in json.load(open(ROOT.parent/'19_Campus'/'geo'/'ways.json'))if w['id']in EXCLUDE}
    f=A
    for i,(x,y,Y,h,k,n,m) in facts.items():
        pts=[((a-f.x)*f.ca+(b-f.y)*f.s,(f.x-a)*f.s+(b-f.y)*f.ca)for a,b in ws[i]['xy']]
        plan=Polygon(pts)
        extrude(f,'Garden elevation',plan,-1.128,h,m)
        extrude(f,'Coping',plan.buffer(.163,join_style=2),h,h+.147,'qsZinc')
        extrude(f,'Roof',plan.buffer(-1.121,join_style=2),h+.115,h+1.212,'qsLead')
        title={27445198:'Alexandra House',28226924:"St John’s House",800170200:'7 Queen Square',125297704:'Charles Symonds House'}.get(i,'')
        walls(f.sub(x+.029,(y+Y)*.5,0,pi/2),Y-y-.061,h,k,n,m,True,title,i==27445198)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            w=hypot(b[0]-a[0],b[1]-a[1])
            if max(a[0],b[0])>x-.333 or w<8.372:continue
            if not plan.exterior.is_ccw:a,b=b,a
            u=f.sub((a[0]+b[0])*.5,(a[1]+b[1])*.5,0,atan2(b[1]-a[1],b[0]-a[0]))
            walls(u,w,h,round(w/3.662),n,m)
    u=f.sub(-14.35,-69.05,0,pi/2)
    paving(u,0,91.524,-4.912,.35,'qsLime',1.718,.091)
    for y in(-67.512,-43.793,-29.948,-12.833,3.451,19.383):f.place('QS | lantern',-9.899,y,.093)
    g.group(K+'06 / Queen Square House')
    tower(f)
    f.shot(622,'Alexandra House • Queen Square',(-.972,-4.121,2.061),(-14.122,10.433,8.553),17.4)
    f.shot(623,'The west side of Queen Square',(-4.691,-39.122,1.848),(-12.753,-18.963,6.324),20)
    f.shot(624,'Queen Square House',(34.741,18.308,1.987),(43.522,23.576,4.224),22)

