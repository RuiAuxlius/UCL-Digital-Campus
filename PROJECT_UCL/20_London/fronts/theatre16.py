"""Bloomsbury Theatre, 15 Gordon Street. In-place restoration of the UCL_015 venue.

Run through fronts/install.py from the London project. This layer occupies
the same world-space coordinates as the street, seating rake and orchestra.
No source file, camera path, performance channels or occupied seats are moved.
"""
from theatre16_parts import *
from form import D
name='Bloomsbury Theatre'
base='Theatre 16'
ang=0.
# World-space datum then an outline for the scope of *this* edit. The 015
# volume includes other university and student-union facilities in this block.
foot=[(0.,0.),(-13.09,55.44),(-13.09,61.51),(-12.77,75.48),(3.71,75.48),
      (3.71,94.037),(8.31,94.037),(8.31,95.29),(14.62,95.29),
      (14.62,93.78),(17.83,93.78),(17.83,84.9),(13.9,84.9),
      (13.9,73.635),(8.74,73.635),(8.74,56.54)]
REPLACE=[]
# In the legacy mesh some of the metalwork shares geometry with a sky light
# or an adjacent door closer. Cut the connected pieces by their local centres.
CUTS=[
    # A generic lamp from the equal-spacing street pass in central.py lands
    # *on* tread one. Isolate just that standard and its matching lamp head.
    dict(objects=['Street standard • iron','Luminaire • glow'],
         box=(9.479,94.91,2.97,9.53,94.96,6.094)),
    # 1960s auditorium and the newer Wilkins Terrace garden screen overlap.
    # Select only the 229 mm wall return that stood across the closed west
    # circle doors, then dog-leg it behind the acoustic lining in sidewalls().
    dict(objects=['Left return • stock'],box=(-12.362,58.47,7.476,-12.35,58.479,7.489)),
    dict(collections=['vestibule.001'],box=(13.37,91.30,.845,17.80,91.453,3.541)),
    dict(objects=['Profile • weBrass.002'],box=(-12.756,58.01,2.45,-12.398,70.652,10.58)),
    dict(objects=['Profile • weBrass.002'],box=(8.396,58.48,8.41,8.796,59.89,10.58)),
    dict(objects=['Under nosing • btLight'],box=(13.38,94.223,1.304,13.409,94.502,1.426)),
    dict(objects=['Profile • brushedMetal.048'],box=(8.23,93.649,.01,13.49,95.265,1.89)),
    dict(collections=['doors'],box=(9.60,82.49,4.591,13.918,82.992,6.17)),
    dict(collections=['box office'],box=(13.609,85.211,3.7,13.764,85.548,5.81)),
    # Isolate the office glass and its five timber posts from the shared
    # materials, leaving the hall balustrade and louvred soffit in place.
    dict(objects=['Ticket window • clearPane','Hardwood slat • weWalnut'],
         box=(13.967,85.21,3.48,13.995,88.49,3.622)),
    dict(collections=['box office'],box=(13.80,86.202,2.851,13.934,87.548,3.076)),
    dict(collections=['box office'],box=(8.13,85.402,5.414,13.69,88.369,5.727)),
    dict(collections=['curved gallery'],box=(9.744,76.98,1.789,13.819,82.595,6.102)),
    dict(collections=['curved gallery'],box=(9.65,75.420,5.529,13.858,82.555,6.039)),
    dict(objects=['Lobby outer wall • weCream'],box=(11.70,80.0,6.01,11.90,80.32,6.25))
]
HIDE_OBJECTS=[
    'Enamel plaque • weCharcoal','Signwriting.978',
    'Handrail end • brushedMetal','Profile • weBrass.003',
    'Black recess • weNearBlack','Downlight • weDay',
    'Panel joint • weNearBlack','Sapwood fin • weWalnut',
    *[title+suffix for title in(
      'Beading • weTeak','Beading • weBronze','Beading • weCedar','Aisle pearl • weGlow',
      'Profile • weBrass','Cap • weAlder','Profile • weCream','End cheek • weCharcoal')
      for suffix in ('','.001')],
    *['Signwriting.'+str(i) for i in range(865,899)]]
SEATS={'341 places • C–N':341,'split rows A–E':132,'slips and galleries':24}

def audit_old_seats(points):
    """Verify the datums independently before replacing even one old instance."""
    import numpy as np
    from theatre16_chairs import rows
    p=np.array([v[:3] for section,letter,start,q in rows()for v in q],float)
    q=np.array(points,float)
    assert p.shape==q.shape==(497,3),(p.shape,q.shape)
    d=((q[:,None]-p[None,:])**2).sum(axis=2)
    assert len(set(d.argmin(axis=1)))==len(p)
    maximum=float(d.min(axis=1).max()**.5)
    assert maximum<.0003,maximum
    return maximum

def adjust(scene):
    import bpy
    from theatre16_well import recut
    by_block={}
    chairs=[]
    for key,count in SEATS.items():
        group=bpy.data.collections[key]
        old=[ob for ob in group.objects if ob.instance_type=='COLLECTION'
             and ob.instance_collection and 'WE folding 'in ob.instance_collection.name]
        assert len(old)==count,(key,count,len(old))
        chairs.extend(old)
        by_block[key]=len(old)
    assert len(set(c.as_pointer() for c in chairs))==497
    mismatch=audit_old_seats([tuple(o.matrix_world.translation)for o in chairs])
    hole=recut()
    for ob in chairs:
        ob.hide_render=ob.hide_viewport=True
        ob['016 • replaced']=name
    return dict(old_chairs_retained_hidden=by_block,max_seat_shift_m=mismatch,shaft=hole)

def build():
    import theatre16_gordon as street
    import theatre16_foyer as foyer
    import theatre16_chairs as furniture
    import theatre16_house as house
    import theatre16_pit as pit
    import theatre16_music as music
    street.build()
    foyer.build()
    furniture.build()
    house.build()
    pit.build()
    music.build()

def lights():
    # Existing spots on the piano, individual music lamps and moving keys
    # remain in 015. These are rectangular practicals with local colour tints.
    warm=(1.,.753,.524)
    foyer=(1.,.833,.648)
    soft=(1.,.9,.798)
    blue=(.632,.733,1.)
    out=[
      ('Street sill',(10.829,93.403,3.459),4.882,.186,41.,blue),
      ('Gym marker',(15.234,91.965,3.499),2.486,.434,32.,soft),
      ('Amber counter',(13.655,86.836,4.31),.176,2.939,44.,warm),
      ('Ticket trough',(13.618,86.898,2.711),.126,2.989,12.,warm),
      ('Window north',(14.832,87.443,4.182),.284,.266,12.,soft),
      ('Window south',(14.832,86.234,4.182),.284,.266,12.,soft),
      ('Foyer lintel',(11.851,83.106,6.686),3.547,.524,81.,foyer),
      ('Door leaf',(11.681,81.171,6.705),2.28,.377,91.,soft),
      ('Gallery wall',(10.383,79.53,6.422),.292,4.128,81.,warm),
      ('Gallery turn',(12.029,76.703,6.581),2.981,1.32,99.,soft),
      ('Circle overhang',(X,63.448,6.371),5.66,.75,69.,foyer),
      ('Stalls centre',(X,67.684,10.533),4.838,2.312,176.,soft),
      ('Pit edge',(X,71.28,5.212),4.262,1.154,55.,blue),
      ('Keyboard lamp',(X+1.491,73.472,2.309),.28,.056,1.25,warm),
      ('Cello desk',(X-3.117,71.359,4.818),1.015,1.211,26.,foyer),
      ('Brass return',(X+3.413,71.556,4.982),1.213,1.137,24.,warm)]
    for s,side in [(-1,'West'),(1,'East')]:
        out+=[
          (side+' wall wash',(X+s*9.367,65.171,11.319),.379,3.175,56.,soft),
          (side+' stalls',(X+s*6.129,66.221,10.445),3.261,4.283,151.,foyer),
          (side+' circle',(X+s*4.266,62.061,10.889),4.854,2.366,118.,soft),
          (side+' stage door',(X+s*5.465,74.50,10.218),1.724,.392,99.,warm)]
    return out

def cameras():
    # Each view is independent of the walking cameras. The editorial pair
    # 2678–2679 is composed for a 16:9 extraction.
    return [
      (2670,'Bloomsbury • Gordon Street',(14.651,100.61,1.877),(11.433,92.306,3.664),21.5),
      (2671,'Bloomsbury • the glass and cobalt',(8.958,97.869,2.417),(11.273,93.14,4.438),17.4),
      (2672,'Bloomsbury • four street steps',(14.571,95.842,1.681),(10.948,92.379,1.882),19.75),
      (2673,'Bloomsbury • under the canopy',(11.513,91.497,2.292),(10.634,87.433,2.874),18.65),
      (2674,'Bloomsbury • the ticket windows',(10.311,86.268,3.597),(13.823,86.64,3.855),17.5),
      (2675,'Bloomsbury • over the theatre doors',(10.823,86.913,3.353),(11.923,82.389,4.399),17.88),
      (2676,'Bloomsbury • to the stalls bar',(11.038,78.55,3.405),(11.809,70.033,3.877),19.711),
      (2677,'Bloomsbury • circle centre',(X+.136,64.714,8.693),(X-.016,74.978,5.758),18.7),
      (2678,'Bloomsbury • across the footlights',(X-3.21,74.263,4.913),(X+.684,63.217,6.372),16.15),
      (2679,'Bloomsbury • house from the high slips',(X-8.041,60.327,9.803),(X+.929,69.957,6.172),17.55),
      (2680,'Bloomsbury • gala night',(X-5.64,72.601,3.984),(X+1.783,64.31,6.371),17.61),
      (2681,'Bloomsbury • row C',(X-6.217,71.458,3.314),(X+1.436,68.504,3.647),30.7),
      (2682,'Bloomsbury • side slips',(X+9.068,68.666,8.583),(X-.361,73.112,5.276),19.1),
      (2683,'Bloomsbury • E on the circle',(X+.257,59.035,9.633),(X+3.919,62.787,8.009),21.2),
      (2684,'Bloomsbury • all the pit',(X+.217,66.439,9.792),(X,72.911,2.144),21.42),
      (2685,'Bloomsbury • cue at the keys',(X+1.044,74.348,2.412),(X+1.487,73.58,1.962),24.6),
      (2686,'Bloomsbury • string desk',(X-2.011,72.024,2.45),(X-2.821,71.264,1.72),23.5),
      (2687,'Bloomsbury • through the score',(X-.817,70.315,2.831),(X+.37,71.631,2.107),22.87),
      (2688,'Bloomsbury • music from the apron',(X-.982,74.226,5.372),(X+.198,64.208,5.681),17.51),
      (2689,'Bloomsbury • before doors',(X+.344,60.839,9.126),(X+.059,74.98,5.044),20.88),
      (2690,'Bloomsbury • changing level',(12.628,87.641,3.385),(10.09,90.427,2.367),19.88),
      (2691,'Bloomsbury • entry and signs',(8.788,87.364,3.51),(12.955,85.445,3.689),19.78),
      (2692,'Bloomsbury • framed by the doors',(10.809,83.53,3.417),(11.427,78.401,3.848),19.31),
      (2693,'Bloomsbury • velvet curve',(X-4.496,72.983,4.687),(X+.414,66.651,4.135),22.42),
      (2694,'Bloomsbury • back of the circle',(X+7.549,59.574,9.838),(X-.431,69.86,6.32),18.227),
      (2695,'Bloomsbury • light over the doors',(13.846,98.873,1.857),(11.03,91.959,3.2),19.8),
      # Match the staff's four Visual Story photographs at their principal
      # landmarks. Angles, eye heights and lens widths are fitted estimates.
      (2696,'Bloomsbury • looking along the stalls',(5.826,66.488,4.547),(-1.534,63.394,4.603),24.0),
      (2697,'Bloomsbury • looking along the circle',(5.833,62.676,9.346),(-1.102,65.984,7.385),18.22),
      (2698,'Bloomsbury • buying a ticket',(11.742,87.843,3.607),(13.796,86.604,3.871),18.02),
      (2699,'Bloomsbury • approaching No 15',(17.239,102.558,1.63),(11.06,92.343,3.84),25.66)]

