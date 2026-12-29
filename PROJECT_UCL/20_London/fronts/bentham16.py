"""Wilkins Building, Jeremy Bentham Room and Whistler landing.
Install in UCL_015 using fronts/install.py. Sources and limits in bentham16.md.
The local origin is the unchanged Wilkins datum, the Z values in cameras
and lights are in metres above that datum.
"""
from bentham16_parts import *
from bentham16_edit import CUTS,adjust
from bentham16_landing import NORTH,VISITOR
from bentham16_hall import ROWS,COLS,BOWL

name='Jeremy Bentham Room'
base='Bentham Hall'
ang=0.
foot=[(0.,0.),(11.62,24.63),(12.12,55.345),(-12.12,55.345),(-12.12,T+1.36),
      (-13.49,T+1.36),(-13.49,T-1.36),(-12.12,T-1.36),(-11.62,24.63)]
REPLACE=['Approach and Whistler Room','Concert and lecture hall',
         'Projection, piano and lectern','Terrace threshold']

def build():
    import bentham16_windows,bentham16_hall,bentham16_seats
    import bentham16_platform,bentham16_landing,bentham16_plants
    RAND.seed(1939)
    for item in (bentham16_windows,bentham16_hall,bentham16_seats,bentham16_platform,bentham16_landing,bentham16_plants):
        item.build()

def cameras():
    return [
        (2640,'JBR | Reading by the fanlights',(-4.991,44.604,2.872),(-11.47,45.156,3.436),21.45),
        (2641,'JBR | From the rostrum',(2.608,52.291,3.178),(-2.655,42.66,3.057),19.71),
        (2642,'JBR | Cross aisle',(-5.247,43.935,2.895),(.711,52.351,3.292),22.27),
        (2643,'Wilkins | Bronze and walnut',(-2.432,30.6386,2.8378),(-5.441,29.2915,2.8378),24.32),
        (2644,'JBR | From Wilkins Terrace',(-16.69,49.736,2.438),(-11.823,T,3.238),20.08),
        (2645,'Wilkins | Terrace photo axis',(-20.78,43.682,2.961),(-11.794,43.682,2.961),24.81),
        (2646,'Wilkins | Whistler photo axis',(VISITOR,NORTH-.046,2.898),(6.328,NORTH-.046,2.898),21.018),
        (2647,'JBR | Doorway to lecture',(.164,37.086,2.818),(.024,44.431,3.172),23.17),
        (2648,'JBR | Window table',(-9.45,44.096,2.657),(-10.548,44.981,2.458),34.81),
        (2649,'JBR | Waiting for the speaker',(3.419,53.085,3.091),(4.27,51.971,2.696),28.34),
        (2650,'JBR | Modes and resonance',(-.203,47.74,2.409),(.0,54.188,3.443),33.19),
        (2651,'JBR | Rear supports',(-.916,40.268,2.621),(3.743,44.137,3.001),24.25),
        (2652,'JBR | Garden fanlights',(-8.985,48.287,2.874),(-11.59,43.165,3.172),20.33),
        (2653,'JBR | Interval bookstall',(7.762,47.624,2.581),(8.784,48.515,2.081),27.32),
        (2654,'JBR | White shells',(4.87,45.787,2.218),(1.312,48.133,1.982),36.39),
        (2655,'JBR | Evening lecture',(5.417,41.614,2.886),(-1.716,50.24,3.062),19.51),
        (2656,'JBR | South aisle',(8.476,40.404,2.834),(9.201,47.9,3.048),23.24),
        (2657,'JBR | The handrail',(-2.644,30.132,2.873),(-5.184,28.427,2.264),36.01),
        (2658,'Wilkins | Before the exhibition',(-.821,27.833,2.819),(3.362,30.029,2.776),23.79),
        (2659,'JBR | Rolled nickel and glass',(-4.138,45.611,2.863),(-5.023,44.72,5.614),31.83),
        (2660,'JBR | Panelling and fanlights',(4.949,49.906,2.695),(7.709,44.755,3.031),23.36),
        (2661,'JBR | Student market',(5.362,47.859,2.843),(8.057,49.13,2.624),30.11)
    ]

def lights():
    """Area emitters beneath each bowl, with cooler, neutral-white
    accents on the projection wall and warm indirect landing light.
    Window light stays in the daylight system and can change with it.
    """
    a=[]
    def put(label,x,y,z,w,t,p,c=(1.,.915,.785)):
        a.append((label,(x,y,Z+z),w,t,p,c))
    for i,y in enumerate(ROWS):
        for j,x in enumerate(COLS):
            if x>8 and i==3:continue
            put('Reflector %02d'%(i*6+j+1),x,y,BOWL-.237,.655,.655,
                57.0 if abs(x)<8 else 47.,(1.,.928,.834))
    for i,x in enumerate((-3.84,3.84)):
        put('Spot %d'%(1+i),x,52.374,4.259,.67,.62,69.5,(1.,.929,.822))
    put('Screen wash',0.,53.478,3.731,4.1,.659,115.,(.935,.957,1.))
    for i in range(5):
        put('Vestibule %d'%(i+1),0.,26.599+i*2.514,3.393,.682,.682,49.)
    for i,y in enumerate((NORTH-1.219,NORTH+.837)):
        put('Lift lobby %d'%(i+1),-3.722,y,2.922,.554,.554,54.)
    put('Handrail',-4.86,28.673,1.845,.591,.503,9.2,(1.,.669,.367))
    put('Whistler landing',3.329,NORTH+.199,3.382,2.183,2.801,88.,(1.,.867,.723))
    put('Cove over display',5.788,NORTH,2.491,.321,2.303,47.,(1.,.897,.751))
    put('Museum case',6.393,NORTH,2.096,.061,.842,6.5,(1.,.93,.789))
    return a

