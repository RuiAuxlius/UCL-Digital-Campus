"""Petrie Museum and Anatomy Yard. Retain the working upper galleries."""
from lane15_parts import *
from petrie15_front import p
name='Petrie and Anatomy'
base='Petrie Passage'
ang=pi/2
foot=[ORG,(136.35,-11.679),(135.863,-42.6),(118.205,-42.366),(118.691,-11.446)]
REPLACE=['Petrie Museum of Egyptian Archeology']
HIDE_OBJECTS=['Transom • pBoard','Visitor board • pBoard','Rebated lining • pDark','Street standard • iron.002',
              'Luminaire • glow.002','Engraved legend']+['Engraved legend.%03d'%i for i in range(1,6)]
REROUTE=(110,)
def build():
 import petrie15_front as front,petrie15_yard as yard
 front.build()
 yard.build()
def lights():
 return [('Outer lobby',p.p(.04,-.193,2.621),1.186,.552,28.,(1.,.803,.674)),
         ('Street Slice',p.p(-3.627,-.343,2.33),1.821,.402,21.,(1.,.811,.537)),
         ('Bulkhead 1',p.p(2.27,-.493,4.099),.332,.211,18.,(1.,.83,.76)),
         ('Bulkhead 2',p.p(11.91,-.49,4.106),.312,.212,18.,(1.,.83,.76))]
def cameras():
 return [(2480,'The museum',local(119.086,-4.307,1.667),local(128.968,-11.419,3.568),20.6),
 (2481,'Street Slice',local(140.221,-6.88,1.713),local(132.156,-10.831,3.321),20.9),
 (2482,'Museum door',local(129.623,-7.239,1.58),local(131.374,-11.662,1.965),23.7),
 (2483,'A stair on the right',local(131.189,-10.068,1.671),local(131.373,-13.612,1.779),17.6),
 (2484,'Assembly point',local(116.282,-8.06,1.664),local(120.971,-12.312,2.179),21.44),
 (2485,'Anatomy Yard',local(114.397,-13.415,1.659),local(113.702,-36.984,3.241),21.8),
 (2486,'Towards Malet Place',local(114.069,-34.863,1.672),local(115.882,-13.221,3.041),26.47),
 (2487,'Anatomy screen',local(114.073,-39.418,1.656),local(114.536,-45.786,1.986),22.92),
 (2488,'Brick and iron',local(125.921,-4.033,2.112),local(125.796,-11.447,4.179),21.6),
 (2489,'Above the entrance',local(131.471,-6.366,5.021),local(135.742,-10.633,5.991),26.3),
 (2490,'Up to the galleries',local(131.163,-12.208,1.673),local(131.329,-17.477,3.242),19.3),
 (2491,'Low roof, tall flank',local(109.319,-3.514,13.66),local(127.353,-16.178,6.67),23.12),
 (2492,'The last lamp',local(119.143,-6.739,1.61),local(119.917,-11.392,3.904),25.5)]
def reroute_eyes(k,v):
 assert k==110
 return [v[0],p.p(.817,-3.184,1.647),p.p(1.696,-2.774,1.65),p.p(2.008,-2.361,1.654),
 p.p(2.106,-1.84,1.659),p.p(2.107,-1.351,1.663),p.p(1.948,-.955,1.673),p.p(1.619,-.707,1.688),
 p.p(1.023,-.673,1.696),p.p(.47,-.662,1.698),p.p(.176,-.534,1.7),p.p(.04,-.307,1.7),p.p(.009,-.011,1.7),
 *v[2:]]
def routes_from(info):
 route={v['id']:info['routes'][title]for title,v in info['tracks'].items()}
 return [(2503,'Malet Place • the arch to the Petrie galleries',route[353][21:24]+[(129.727,-6.431,1.651),(130.677,-7.203,1.65)]+route[110],21.),
         (2504,'Anatomy Yard • from the arch to the screen',
          [(111.72,-6.597,1.451),(114.352,-6.597,1.65),(115.103,-6.833,1.65),(115.499,-7.408,1.65),
           (115.621,-8.299,1.65),(115.678,-11.19,1.65),(115.441,-15.62,1.651),(114.552,-23.668,1.664),
           (114.584,-28.71,1.661),(113.648,-33.46,1.66),(113.218,-38.079,1.664),(112.975,-41.627,1.664),
           (112.948,-44.59,1.666)],23.)]
