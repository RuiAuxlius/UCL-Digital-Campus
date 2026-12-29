"""25 Gordon Street | Union threshold, former hotel and Mathematics approach.

This retrofit leaves the neighbouring Harrie Massey auditorium, all the
public stair flights and all upper room interiors in their original frame.
Use the host's component cuts, then add these groups to a copy of the scene.
"""
from form import *
from maths14_parts import *
name='Mathematics'
base='Gordon 25'
ang=azimuth
foot=[origin]+[(origin[0]+x*cos(ang)-y*sin(ang),origin[1]+x*sin(ang)+y*cos(ang))for x,y in outline]

# All three groups belong to no.25. The first includes the existing return
# wall backing and is rebuilt round the retained projecting E28 auditorium.
REPLACE=['Union','07 Ribbed footbridge and kerb','07 Students’ Union portal']
HIDE_OBJECTS=[
    # Existing plugged-in street-return prototypes on the ground floor.
    *['University Hotel • light '+e for e in
      ('1.012','2.011','0.011','1.013','2.012','0.012','1.016','2.016','0.016')],
    'Fall pipe • nIron',
    # Interior face of the former square shop windows and pseudo-fanlights.
    'Glass • suSky','Stone sill • suLime','Glass • suSky.001','Stone sill • suLime.001',
    'Fanlight • suPaper',
    # Door now on the measured central axis. Furniture relocated to right.
    'Hinged door / glass • clearPane','Door pull • brushedMetal.002',
    'Manifestation • wallIvory','Mat • suSlate',
    'Counter • suElm','Register • suBlack','Stem • suSteel','Display • suBlack',
    'Copy • suSky','Card reader • suBlack','LCD • suTV','Desk panel • suPearl',
    'Leaflet • suUcl',
    *['Wayfinding.%03d'%i for i in range(15,27)],
    'SU poster',*['SU poster.%03d'%i for i in range(1,6)],
]
CUTS=[
    # Connected interior wall loop on ground floor only. Restore with true
    # openings. Midpoint of the entire L is (-.24,13.49,1.8055).
    dict(objects=['Lining • suPaper'],box=(-.37,13.27,1.75,-.12,13.71,1.86)),
    # Merged rail finish also contains ground entrance jambs + desk blocks.
    # The upper landings, structural stair support and stair-wall masses
    # are deliberately outside this box.
    dict(objects=['Lining • suPaper','Half landing • suGrey','Handrail • suBlack',
                  'Landing colour • suBlue','Linear • suGreyLamp','Landing colour • suMango',
                  'Lining • suNavy','Acoustic ceiling • suCoal'],
         box=(-1.095,-1.40,-.02,5.85,10.70,3.59)),
    dict(objects=['Panel • suPaper','Panel • suPaper.001'],
         box=(-13.96,.26,.45,13.96,.69,3.53)),
    # Old continuous stripes on the returns crossed the actual arch openings.
    dict(objects=['Band • nStone','Band • nCast.001','Downpipe • nIron.001'],
         box=(12.,.01,-.02,14.41,26.6,4.37)),
]
def build():
    import maths14_inside as inside
    import maths14_front as front
    RNG.seed(251836)
    front.build()
    inside.build()

def cameras():
    # 2340 is a 16:9 crop of the corner study, with full-frame horizontal fit.
    return [
       (2340,'Gordon Street and Gower Place',(28.73,-20.83,1.64),(6.29,4.44,14.04),16.4),
       (2341,'Cafe fans and ironwork',(-3.85,-4.54,1.69),(1.03,0.,2.478),20.),
       (2342,'Steps into number 25',(-2.62,-6.47,1.61),(.1,.1,2.15),27.5),
       (2343,'Through the vestibule',(.02,.52,1.61),(.96,4.18,1.49),18.5),
       (2344,'The Welcome desk',(-.50,4.62,1.60),(2.93,3.37,1.41),24.5),
       (2345,'Hanger to cafe',(-.56,3.33,1.63),(2.97,6.18,1.48),18.8),
       (2346,'Public passage',(2.72,6.78,1.62),(2.41,11.56,1.48),22.),
       (2347,'Maths lifts',(4.57,10.34,1.59),(.97,11.24,1.52),24.),
       (2348,'Leaving the Union',(.57,5.42,1.65),(.12,.13,1.39),22.),
       ]
def lights():
    # The old linear lobby lights survive in the host. Additional sources
    # are only for bays and alcoves. Each is under an actual opal diffuser.
    return [('Vestibule',(.0,1.23,2.624),.89,.32,27.,(1.,.929,.854)),
            ('Union reception',(3.49,3.32,2.932),.51,1.24,42.,(1.,.925,.872)),
            ('Low section',(1.57,4.31,2.98),.49,.49,29.,(1.,.953,.897)),
            ('Gordon wayfinding',(3.11,6.36,2.953),1.398,.36,32.,(1.,.959,.921)),
            ('Maths lifts',(1.99,11.63,2.813),.39,1.39,35.,(1.,.94,.895)),
            ('Street vestibule',(.0,-.77,3.444),.7,.498,25.,(1.,.883,.703))]

