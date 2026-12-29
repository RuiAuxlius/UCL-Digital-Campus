"""British Museum exterior and explorable public spaces, in the shared London frame."""
from museum_parts import *
import museum_court as court,museum_reading as reading
from museum_court import F,START,LAND,RUN,GROUP,STEP,END,RAD,RISE,polar
EXCLUDE={-177044,40405915,424202354,37909796,1389773613,1389773617}
EXCLUDE.update(i for i,a in W.items() if 1389773608<=i<=1390726433 and a.get('building:part') and all(615<x<871 and -49<y<159 for x,y in a['xy']))
def omit(group,name,mat,center,size):
    return group.startswith('11 Malet Street / British Museum •')
def court_views():
    F.shot(436,'Queen Elizabeth II Great Court',(0,-44.931,1.657),(0,-16.222,10.349),16)
    F.shot(437,'Knidos • west stairs',(-23.571,-39.617,1.705),(-10.422,-17.472,8.186),22)
    F.shot(438,'Great Court • the grid beyond the drum',(28.48,-21.989,1.672),(20.781,3.613,17.831),19)
    F.shot(439,'South portico from the west gallery',(-13.038,-21.447,2.664),(-.36,-47.331,9.48),19)
    F.shot(440,'The reading room stair',polar(RAD,START+GROUP*5-.015,4.5+1.602,-1),(-22.466,11.991,8.772),19.5)
    F.shot(441,'Williams lattice • looking north',(0,-44.163,8.796),(0,3.619,11.679),14.45)
    F.shot(442,'The court restaurant',(14.913,38.243,RISE+1.601),(3.2,27.213,RISE+1.652),20)
    F.shot(443,'Radial desks from the visitor bay',(.4,-16.322,1.728),(0,3.619,7.429),15.8)
    F.shot(444,'Round Reading Room • upper galleries',(-14.19,11.663,9.172),(-.691,.632,6.041),17)
    F.shot(445,'Copper, plaster and iron',(.029,-4.586,2.632),(.013,.521,30.773),17)
    F.shot(446,'Lantern over the library',(-39.17,-56.792,54.988),(0,.0,18.881),25)
    F.walk('British Museum • from Great Court to the Reading Room viewing bay',
           [(0,-41.778,0),(.123,-34.73,0),(-.231,-28.204,0),(0,-24.219,0),(0,-19.493,0),(.197,-16.,0),(.493,-13.227,0),(.596,-11.042,0)])
    for v,side in ((1,'east'),(-1,'west')):
        pts=[(13.043*v,-35.147,0),(10.004*v,-29.846,0),polar(RAD,START-.029,0,v)]
        for j in range(10):
            a=START+GROUP*j
            pts.extend([polar(RAD,a-.004,j*6*STEP,v),polar(RAD,a+RUN*.54,(j*6+1)*STEP,v),polar(RAD,a+RUN*5.49,(j*6+6)*STEP,v)])
        pts.extend([polar(RAD,END+.048,RISE,v),polar(RAD,END+.196,RISE,v),polar(RAD,END+.344,RISE,v),
                    (1.485*v,25.377,RISE),(.416*v,28.04,RISE),(.431*v,36.474,RISE),(.579*v,41.631,RISE)])
        F.walk('British Museum • '+side+' stair to the restaurant and north bridge',pts)
def build(only='all'):
    props()
    if only in ('all','court'):
        court.build();reading.build();court_views()
    if only in ('all','wings'):
        import museum_wings as wings
        wings.build()

