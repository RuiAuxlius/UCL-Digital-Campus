"""Darwin Building. Gower Street stonework and accessible approach off Malet Place."""
from darwin15_parts import *
from darwin15_hall import LANE
from darwin15_walk import RAMP0,RAMP1,RAMP_BACK,RAMP_EDGE

name='Darwin Building'
base='Darwin 15'
ang=0.
foot=[(X0,Y0),(166.135,Y0),(166.132,-52.552),(133.421,-52.364),(133.477,-49.387),
      (120.554,-49.284),(120.554,-65.678),(195.811,-66.074),(203.668,-66.111),
      (203.668,-50.013),(172.747,-49.868),(171.636,-50.131),(171.636,Y0)]
REPLACE=['Corfiato range','Former entrance and display','Darwin Walk rear elevation',
         'Lane','Entrance court','Public foyer']
HIDE_OBJECTS=['Light well • screenBlue']
# Roberts also owns two former Corfiato lightwell walls and their caps.
# Remove just those islands, not a single pane or stone of the corner.
CUTS=[dict(objects=['Rusticated ashlar • stone','Band • stoneDoll.001','Drain bed • iron'],
           box=(-49.1,-14.1,-.001,26.679,-12.501,1.119))]
REROUTE=(340,)
def build():
 import darwin15_front as front
 import darwin15_walk as walk
 import darwin15_hall as hall
 RNG.seed(1954)
 front.build()
 walk.build()
 hall.build()

# The camera interpolation in street15.py consumes local coordinates.
# Preserve every point from the upper flight to B40 as well as both ends.
def approach():
 z=Z+1.63
 return [(169.979,-51.612,z),(169.922,-52.618,z),(169.693,-53.365,z),
         (169.432,-53.99,z),(LANE,-54.495,z),(LANE,-55.693,z),
         (169.245,-56.26,z)]
def reroute_eyes(k,v):
 if k!=340:return v
 p=[(168.997,-42.514,1.648),(168.904,TOE+.334,1.648),
    (168.903,TOE+.091,1.65),(168.907,TOP-.106,Z+1.634),
    (168.982,TOP-.685,Z+1.63),(169.426,-49.99,Z+1.63),
    (169.851,-50.811,Z+1.63)]
 return [*v[:3],*[xyz(*q)for q in p+approach()],*v[10:]]
def walks():
 y=(RAMP_EDGE+RAMP_BACK)/2
 z=Z+1.63
 p=[(RAMP1-.092,y,1.653),(RAMP0+.837,y,z-.031),(171.427,y-.014,z),
    (171.109,y-.119,z),(170.873,y-.327,z),(170.668,y-.622,z),
    (170.558,-47.712,z),(170.448,-49.214,z),(170.106,-50.711,z)]
 p+=approach()+[(X0,-56.593,z)]
 return [(2438,'Darwin Walk • ramp to split stair',[xyz(*q)for q in p],20.5)]
def point(p,q,mm):return xyz(*p),xyz(*q),mm
survey=point((167.742,-41.636,1.625),(167.907,-53.517,1.497),22.95)
REFRAME={
 218:point((174.658,-73.773,1.719),(171.007,-66.059,2.52),25.),
 410:point((167.925,-43.051,1.594),(168.891,-53.36,2.687),22.),
 411:point((169.325,-54.006,2.514),(169.223,-60.893,2.365),19.7),
}
def cameras():
 views=[
 (2420,'Darwin Walk • Malet Place',(169.358,-10.078,1.615),(168.535,-39.388,4.811),22.),
 (2421,'DMS Watson • service return',(169.983,-36.227,1.564),(167.515,-51.646,2.689),25.5),
 (2422,'Darwin Walk • survey court',None,None,0),
 (2423,'Darwin • under the canopy',(169.884,-49.373,2.533),(169.238,-53.575,2.537),21.3),
 (2424,'Entrance • through the gates',(169.867,-53.348,2.482),(169.39,-58.698,1.949),19.7),
 (2425,'Darwin • reception',(170.211,-54.104,2.401),(168.044,-54.766,2.251),16.9),
 (2426,'Darwin • paired lifts',(171.832,-54.243,2.363),(174.335,-55.108,2.199),20.1),
 (2427,'Darwin • clerestory',(169.298,-56.385,2.578),(169.184,-61.187,2.848),19.6),
 (2428,'Darwin Walk • gradient',(171.106,-46.724,2.481),(185.769,-46.752,1.479),22.),
 (2429,'Darwin Walk • back to Malet Place',(168.972,-49.273,2.537),(168.948,-26.696,3.118),22.),
 (2430,'Darwin • Corfiato range',(146.389,-83.134,1.727),(168.469,-66.154,8.669),21.),
 (2431,'Darwin • former porch',(171.128,-75.735,1.778),(171.143,-65.985,2.956),27.2),
 (2432,'Gower Street • incised letters',(173.666,-71.738,1.683),(171.152,-66.512,3.091),24.),
 (2433,'Stone and glass • the exhibit cases',(170.453,-69.505,1.704),(171.556,-65.748,1.883),24.5),
 (2434,'Gower Street • blue plaque',(147.178,-69.733,1.689),(148.454,-65.838,3.193),38.),
 (2435,'Darwin • stair detail',(168.682,-44.011,1.38),(168.743,-48.811,1.446),30.),
 (2436,'Darwin • window and corner',(170.899,-49.183,2.581),(168.67,-53.432,2.301),23.),
 (2439,'First flight off reception',(169.298,-56.385,2.578),(169.184,-61.187,-.229),19.6),
 (2437,'Darwin • visitor perspective',(169.351,-56.282,2.56),(169.849,-52.821,2.489),18.7)]
 return [(k,t,*(survey if not p else point(p,q,l)))for k,t,p,q,l in views]

def lights():
 a=[('Gower porch',171.052,-66.216,4.088,2.371,1.301,38,(1.,.875,.742)),
    ('Canopy',169.355,-52.579,3.844,3.105,1.135,47,(1.,.941,.862)),
    ('Office',166.424,-54.77,4.482,1.347,1.148,42,(1.,.928,.844)),
    ('Counter',169.518,-54.9,4.485,2.172,1.446,68,(1.,.961,.913)),
    ('Gates',171.385,-55.61,4.485,1.191,1.186,39,(.929,.964,1.)),
    ('Bottom return east',169.968,-64.338,.731,.286,.274,11.9,(.954,.98,1.)),
    ('Bottom return west',166.714,-64.338,.731,.286,.274,10.2,(.961,.97,1.)),
    ('Lift lobby',173.719,-55.13,4.485,1.211,1.338,32,(1.,.951,.855))]
 return [(n,xyz(x,y,z),w,h,p,c)for n,x,y,z,w,h,p,c in a]

