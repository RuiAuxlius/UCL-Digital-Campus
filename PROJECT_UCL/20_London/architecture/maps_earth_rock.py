"""The Rock Room, including an interpreted teaching collection.
Cabinet materials and the sample labels follow the department's gallery.
Minerals are deliberately illustrative; there are no accession numbers.
"""
from maps_earth import *
from maps_earth_wing import GATE,DIV
from math import exp
QUARTZ='erFrost';BLACK='erObsidian';GOLD='erCitrine'
GRANITE='erGranite';MARBLE='erFossil';PALE='erStone';MAUVE='erAmethyst'
def mineral(f,r,t):
    # A low solid form cut into unequal radial faces, with a small top
    # cluster. Every rock has a different facet pattern and surface colour.
    C=(GOLD,BLACK,'erSodalite',MAUVE,MOSS,GRANITE,'erMineral',ASH,QUARTZ,'erSienna')
    m=C[t%len(C)];R=r.uniform(.041,.088);h=r.uniform(.067,.135)
    if t%4==1:
        for k in range(9):
            x=r.uniform(-.055,.055);y=r.uniform(-.033,.033)
            n=5+t%4;w=r.uniform(.014,.031);v=r.uniform(.083,.156)
            a=(x*1.304,y*1.48,v)
            f.rod('Crystal',(x,y,0),a,w*.82,m,n,w)
            f.rod('Face',a,(x*1.401,y*1.612,v+w*1.247),w,m,n,.0008)
        return
    pts=[];faces=[];n=8
    for k,(z,s) in enumerate(((0,.733),(.38,1.),(.714,.856),(1.,.467))):
        for j in range(n):
            radius=R*r.uniform(.722,1.211)*s
            u=(j+.173*k)*tau/n
            pts.append(f.p(radius*cos(u),.94*radius*sin(u),h*(z+(r.uniform(-.109,.089) if k else 0))))
            if k:
                a=k*n+j;b=k*n+(j+1)%n
                faces.extend(((a-n,b-n,b),(b,a,a-n)))
    faces.extend((tuple(range(n-1,-1,-1)),tuple(range(n*3,n*4))))
    g.mesh('Rough mineral',pts,faces,m)
    if t%4==2:
        for i in range(6):
            x=r.uniform(-R*.56,R*.56);y=r.uniform(-R*.54,R*.73)
            f.ball('Concretion',x,y,h*r.uniform(.56,1.056),R*r.uniform(.28,.519),GOLD if t%3 else QUARTZ,7,4)
def label(f,t=''):
    f.b('Label foot',0,.016,.006,.132,.066,.009,PAPER)
    # The caption is lettered only on the nearest shelves.
    f.b('Label',0,.038,.033,.139,.008,.064,PAPER)
    if t:
        f.txt(t,0,.031,.037,.017,'mpCharcoal')
    else:
        for i in range(3):f.b('Print',.0,.031,.047-.013*i,.103-.018*i,.005,.004,S)
def cabinet(q,r,id,rocks=True):
    w=1.853
    q.b('Backing',.0,.219,1.418,w-.043,.058,2.034,W)
    # Painted masonry courses visible behind the sparsely placed samples.
    for j in range(14):
        z=.521+.14*j
        q.b('Joint',0,.185,z,w-.081,.007,.006,'erSmoke')
        for i in range(5):q.b('Joint',.332*(i-2)+.081*(-1)**j,.186,z+.071,.008,.006,.136,'erSmoke')
    q.b('Base',0,.018,.243,w,.558,.471,BLACK)
    q.b('Cornice',0,0,2.49,w+.012,.622,.101,BLACK)
    q.b('Header',0,-.301,2.393,w-.06,.033,.093,S)
    q.b('Lamp',0,-.034,2.427,w-.171,.267,.031,GLOW)
    for i in(-1,1):
        x=(w*.5-.023)*i
        q.b('Pier',x,-.246,1.404,.039,.064,2.199,BLACK)
        q.b('Pier',x,.214,1.404,.041,.076,2.183,BLACK)
        q.b('End glass',x,.0,1.426,.009,.482,1.956,PANE)
        q.b('Case LED',x-.024*i,-.175,1.424,.018,.025,1.889,GLOW)
        q.b('Sliding door',i*.462,-.238-.014*i,1.433,.923,.011,1.97,PANE)
        q.b('Shoe',i*.041,-.262,1.244,.041,.033,.071,BLACK)
        q.rod('Lock',(i*.043,-.262,1.247),(i*.043,-.286,1.247),.012,BR,8)
    for j in range(5):
        z=.475+.387*j
        q.b('Shelf',0,0,z,w-.06,.421,.012,PANE)
        q.b('Glass arris',0,-.219,z,w-.071,.017,.012,'erMineral')
        for i in(-1,1):q.b('Shelf clip',i*.867,-.023,z-.024,.083,.348,.026,S)
        for i in range(6):
            x=(i-2.5)*.294
            p=q.at(x+r.uniform(-.019,.019),r.uniform(.014,.093),r.uniform(-.239,.217),z+.008)
            if rocks:
                mineral(p,r,11*id+6*j+i)
                title=('Sodalite','Amethyst','Malachite','Quartz','Fluorite','Gypsum')[i] if id==0 and j==2 else ''
            else:
                p.b('Polished slab',0,.0,.028,.199,.171,.05,(GRANITE,MARBLE,PALE,WO,MAUVE,BLACK)[(i+2*j)%6])
                for n in range(4):
                    X=r.uniform(-.061,.054)
                    p.rod('Inclusion',(X,-.062,.053),(X+r.uniform(-.032,.027),.071,.053),.0019,PAPER if i%2 else BLACK,4)
                title=('Porphyry','Slate','Granite','Marble','Travertine','Syenite')[i]if id==1 and j==2 else''
            label(q.at(x,-.169,z=z+.006),title)
    q.light('Rock Room | display lights',0,-.158,2.389,6.1,1.597,.266,c=(.864,.914,1.))
def collection():
    f=E
    f.slab('Carpet',-22.813,-9.173,3.967,11.444,-.114,.012,'erDeep')
    f.slab('Ceiling',-22.874,-9.163,3.923,11.473,4.009,4.269,'erPaper')
    r=Random(1923)
    for i in range(3):
        cabinet(f.at(-22.468,5.31+1.896*i,T),r,i,i!=1)
    # A full geological section drawn as ribbons of extruded coloured rock.
    q=f.at(-9.249,7.837,-T)
    q.b('Mount',0,-.011,2.392,5.142,.077,2.016,GREEN)
    q.txt('Rock Room',-1.179,-.066,3.037,.317,PAPER)
    q.txt('UCL',2.012,-.065,2.953,.377,W)
    q.txt('E A R T H    S C I E N C E S',-1.22,-.065,2.694,.123,W)
    for j in range(6):
        pts=[(-2.411,.0),(2.411,.0)]+[(2.411-4.822*k/48,.872-.115*j+.152*cos(k*.312-.276*j)+.064*cos(k*.873+.199*j)) for k in range(49)]
        q.at(z=1.528).shape('Bed',pts,-.076-.007*j,-.069-.007*j,('erCitrine',W,'erMineral',MARBLE,'erHemp',BLACK)[j])
    q.b('Credenza',0,-.264,.448,4.991,.544,.877,ASH)
    q.b('Top',0,-.258,.928,5.131,.617,.088,W)
    for j in range(7):
        x=(j-3)*.693
        q.b('Door',x,-.551,.487,.688,.053,.761,ASH)
        q.b('Handle',x,-.591,.741,.224,.043,.021,IRON)
    for i in range(4):
        a=q.at(-1.684+i*1.121,-.258,z=.977)
        a.b('Plinth',0,0,.029,.561,.377,.058,BLACK)
        for t in range(4):mineral(a.at(.103*(t-1.5),-.009,z=.061),r,7*t+i)
def tables():
    f=E
    with g.prototype('KLB | side chair'):
        for i in(-1,1):
            for k in(-1,1):
                O.rod('Leg',(.224*i,.231*k,.006),(.189*i,.182*k,.411),.013,'erSteel',7)
            O.rod('Back',(.169*i,.18,.387),(.169*i,.25,.796),.014,'erSteel',7)
        cushion(O,0,0,.432,.481,.471,.091,.061,BLACK)
        cushion(O,0,.237,.678,.47,.082,.297,.034,BLACK,True)
    for j,x in enumerate((-17.632,-14.247)):
        a=f.at(x,6.192)
        a.b('Plank',0,0,.749,2.25,1.27,.067,ASH)
        for i in(-1,1):
            a.b('Frame',.853*i,0,.371,.066,.912,.712,S)
            for k in(-1,1):
                a.ins('KLB | side chair',k*.568,i*.913,.016,.033*i*k if i>0 else pi-.127*k)
                a.b('Field notebook',k*.521,i*.364,.795,.204,.312,.021,('erCitrine',PAPER)[int(i==k)],r=.217*i*k)
        a.b('Specimen tray',0,0,.808,.921,.258,.042,BLUE)
        a.ins('ASCR | coffee',.832,-.146,.796)
    for x in(-19.731,-12.349):
        q=f.at(x,10.851)
        q.b('Specimen drawers',0,0,.459,3.211,.793,.914,'erOrt')
        q.b('Cap',0,0,.942,3.292,.861,.082,WO)
        for i in range(4):
            X=(i-1.5)*.772
            for j in range(6):
                z=.184+.131*j
                q.b('Drawer',X,-.418,z,.747,.046,.118,WO)
                q.b('Escutcheon',X,-.472,z,.134,.037,.068,BR)
                q.b('Identification',X,-.493,z,.099,.006,.043,PAPER)
                for k in(-1,1):q.b('Pull',X+.262*k,-.481,z,.096,.09,.023,BR)
        notice(q.at(.0,.383),'Geology Collections' if x<-14 else 'Earth Sciences',2.633,1741 if x<-14 else 41,BLUE)
    for i in range(4):
        x=-10.872-3.331*i
        f.b('Beam',x,7.69,3.921,.286,7.476,.231,'erPaper')
        f.b('Lamp',x,7.69,3.787,.184,4.663,.106,GLOW)
        for y in(5.856,9.214):
            f.light('Rock Room | linear lighting',x,y,3.647,66.,2.951,2.432)
def views():
    for i,t,a,b,l in (
       (1827,'Entrance',(-15.964,12.612,1.621),(-15.83,6.478,1.466),20.44),
       (1828,'Collections',(-15.147,9.931,1.658),(-21.974,6.26,1.378),21.461),
       (1829,'Glass cases',(-20.857,10.422,1.511),(-22.341,6.217,1.149),26.811),
       (1830,'Minerals in section',(-21.726,6.384,1.447),(-22.507,5.256,1.227),35.38),
       (1831,'Polished stones',(-21.415,7.723,1.609),(-22.428,7.109,1.241),38.806),
       (1832,'Teaching tables',(-20.61,5.032,1.615),(-14.679,6.683,1.166),19.682),
       (1833,'Returning to the corridor',(-11.319,5.16,1.548),(-16.237,10.423,1.442),21.842)):
        shot(E,i,'KLB | Rock Room / '+t,a,b,l,.024 if i in(1830,1831)else -.132)
    E.walk('KLB | G01 and the geological collections',[(x,y,.012)for x,y in ((JOINT,13.176),(-17.641,12.969),(-16.665,12.922),(-16.202,12.705),(-15.928,12.083),(-15.928,10.174),(-16.102,9.652),(-16.66,9.271),(-17.632,9.166),(-20.31,9.182),(-21.026,8.963),(-21.301,8.558),(-21.386,7.939),(-21.337,5.751))])
    E.walk('KLB | G01 discussion area',[(x,y,.012)for x,y in ((-15.928,10.174),(-15.941,8.207),(-15.923,6.619),(-15.928,5.062),(-15.586,4.769),(-14.763,4.719),(-12.198,4.694),(-11.727,4.963),(-11.353,5.653),(-11.296,8.344))])
def build():
    group(ROCK)
    collection();tables();views()
