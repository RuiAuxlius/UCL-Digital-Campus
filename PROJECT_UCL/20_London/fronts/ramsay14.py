"""Ramsay Hall, Maple / Whitfield / Fitzroy. Cycles and walk installation.
Standard staging import. All geometry is in metres in one rigid local frame.
"""
from form import *
from ramsay14_parts import *
import ramsay14_arrival as arrival
import ramsay14_foyer as foyer

name='Ramsay Hall'
base='Maple'
ang=pi/2-.015402
origin=(31.672,-390.323)
foot=[origin]+[tuple(P(*origin,ang).p(x,-y)[:2]) for x,y in
                ((-33.32,.01),(33.65,.33),(32.87,40.05),(33.48,72.85),
                 (22.56,72.85),(22.7,11.48),(-22.91,10.15),(-23.50,37.06),(-33.41,37.06))]
MATERIALS=MA
REPLACE=['London • original concrete frame','London • perforated sun screen',
         'London • white painted base','Main entrance • 20 Maple Street',
         'Foyer and reception','Stairs to the lower ground','London • the courtyard stair',
         '1971','1980s infill']
HIDE_OBJECTS=[]
CUTS=[]

# Retain the shot index in the original visitor cameras. In particular the
# old Ian Baker viewpoint would now be underneath the new overhang.
REFRAME={
    742:((-3.411,-7.26,1.64),(-4.771,.102,2.656),21.),
    744:((-44.128,-8.313,1.634),(-30.89,7.449,7.918),17.6),
    749:((-11.976,12.747,2.611),(-16.52,12.189,3.944),18.8),
    752:((-8.164,14.057,2.568),(1.629,23.111,8.792),16.42),
    757:((44.089,-12.386,10.376),(26.341,3.747,10.281),18.65),
}

def build_inside():
    arrival.main_stair()
    arrival.porch()
    arrival.ramp()
    foyer.foyer_wall()
    foyer.counter()
    foyer.waiting()
    foyer.refectory()
    foyer.courtyard_stair()
    foyer.passage()

def build():
    import ramsay14_shell
    build_inside()
    ramsay14_shell.build()

def cameras():
    return [
        (2320,'Whitfield and Maple',(40.,-12.,11.57),(21.84,5.34,11.01),17.3),
        (2321,'Maple Street',(-10.71,-12.235,1.705),(-16.007,.06,7.575),17.5),
        (2322,'Ramsay Hall entrance',(-4.5,-8.285,1.675),(-4.771,.102,2.656),21.),
        (2323,'Entrance passage',(-4.851,.167,2.517),(-4.657,8.967,2.298),21.8),
        (2324,'Reception entrance',(-6.243,12.917,2.567),(-8.834,10.258,2.368),18.9),
        (2325,'London reception',(-8.116,8.367,2.491),(-9.971,4.437,2.31),21.9),
        (2326,'Courtyard stair',(-16.288,11.762,4.184),(-12.707,11.701,5.17),19.7),
        (2327,'First floor passage',(-14.213,5.146,5.859),(-16.292,8.775,5.596),20.65),
        (2328,'Lower landing',(-13.977,5.259,2.373),(-14.434,9.537,.684),18.8),
    ]

def lights():
    c=(1.,.895,.795); neutral=(1.,.963,.919)
    return [
        ('Entrance',(-4.708,-1.466,3.593),2.47,.278,31.,c),
        *[('Porch',(-4.865,y,3.562),.487,1.325,29.,c) for y in (1.425,3.789,6.141,8.472)],
        ('Court landing',(-8.001,11.714,3.657),3.888,.315,52.,neutral),
        ('Reception counter',(-9.383,4.833,3.421),3.585,.573,78.,c),
        ('Reception doors',(-9.383,8.235,3.42),3.577,.55,52.,c),
        ('Reception',(-9.462,6.467,3.516),2.936,.593,54.,neutral),
        ('Back office',(-10.108,3.221,3.58),1.14,.2,38.,c),
        ('Waiting',(-7.721,2.732,3.577),.571,.351,25.,neutral),
        ('Dining stair',(-14.65,8.132,3.78),1.01,1.853,41.,c),
        ('Lower landing',(-16.271,7.934,.769),.176,1.024,29.,neutral),
        ('London stairs',(-14.865,12.171,6.78),1.175,.417,76.,neutral),
        ('London stair lobby',(-12.424,11.183,3.945),.539,.284,34.,neutral),
        ('London landing',(-13.21,9.344,6.617),.963,.672,59.,neutral),
        ('London corridor',(-15.98,7.04,6.617),1.359,.667,66.,c),
        ('Kitchen threshold',(-13.61,5.303,6.617),1.207,.284,39.,neutral),
        ('Room threshold',(-18.895,5.303,6.617),1.548,.291,40.,neutral),
    ]

