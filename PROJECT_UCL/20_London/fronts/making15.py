"""015. Malet Place Engineering Building and Institute of Making, Bloomsbury.

Local origin on the Engineering entrance, x along Malet Place towards the
Science Library, y into the building and z in the master campus datum.
Only adjust() touches the original scene. Build, inspect and re-route
without Blender using making15_check.py in this folder.
"""
from making15_parts import *
from making15_lobby import S0,S1,XLOW,XHIGH,DECK

name='Institute of Making'
base='Malet Workshop'
ang=pi
# 27703019, OpenStreetMap contributors ODbL. The first point is the datum.
foot=[SPINE,(171.377,-45.504),(199.312,-45.757),(199.620,-18.218),
 (199.633,-17.488),(199.645,-16.622),(199.695,-11.968),(198.087,-11.955),
 (189.4,-11.877),(189.426,-9.668),(185.518,-9.631),(181.689,-9.598),
 (181.659,-12.149),(171.765,-12.062)]
REPLACE=['Malet Place elevation','Roof equipment','External stair and link',
 'Entrance and ground foyer','Malet Place roller entrance','Materials Library','Gantry and workshop']
# The earlier road-light array put one column through the projecting
# Institute fascia, precisely where wheelchairs turn off the glazed ramp.
CUTS=[dict(objects=['Street standard • iron','Luminaire • glow'],
           box=(6.22,-1.396,1.7,7.075,-.591,6.51))]
HIDE_OBJECTS=[]
REROUTE=(337,338)
REFRAME={211:((9.012,-5.331,1.529),(9.203,1.153,2.164),20.6),
         214:((7.634,11.848,LOW+1.633),(8.361,19.104,1.123),21.)}
# Under the pre-existing core, clear only the workshop volume, within its
# new slab. The cut extends a few centimetres behind the wall linings.
EXCAVATE=(3.857,13.532,10.489,25.406)

def adjust(scene):
 from gordon_cut import ground
 from shapely import box as rectangle
 import bpy
 x,X,y,Y=EXCAVATE
 aperture=rectangle(SPINE[0]-X,SPINE[1]-Y,SPINE[0]-x,SPINE[1]-y)
 edits=[]
 for n in ('London ground • aggregate','North side yards • sidewalk'):
  ob=bpy.data.objects[n]
  data=ground(ob,aperture)
  if data:
   ob['015 • below Materials Library']=data['source']
   edits.append(data)
 return dict(footprint_m2=round(aperture.area,4),floor=LOW,depth=round(G-LOW,3),datum=edits)

def build():
 import making15_elevation as skin
 import making15_lobby as hall
 import making15_portal as portal
 import making15_library as library
 import making15_shop as shop
 import making15_machines as machines
 import making15_loft as loft
 RNG.seed(27703019)
 for part in (skin,hall,portal,library,shop,machines,loft):part.build()

def reroute_eyes(k,v):
 # Old entry and exit points are maintained in plan. Walk 337 now finishes
 # 0.644 m lower at workshop level, walk 338 uses the wide open barrier.
 if k==337:
  z=LOW+1.63
  return [*v[:8],(7.691,8.453,G+1.63),(LANE,9.879,G+1.63),
   (LANE,DOWN-.071,G+1.63),(LANE,DOWN+1.019,z),(LANE,11.829,z),
   (7.938,12.289,z),(8.438,12.732,z),(8.729,13.387,z),(8.842,17.733,z),
   (8.789,18.842,z),(8.539,19.143,z),(8.069,19.213,z),
   (7.586,19.205,z),(v[-1][0],v[-1][1],z)]
 if k==338:
  z=RAMP+1.63;w=G+1.63
  return [v[0],(-.14,3.569,z),(-.14,.66,z),(-.084,-.374,z),(.065,-.806,z),
   (.398,-1.09,z),(.846,-1.173,z),(3.609,-1.172,z),(4.656,-1.131,1.688),
   (5.476,-.919,w),(6.307,-.857,w),(7.861,-1.038,w),(8.487,-.916,w),
   (8.922,-.669,w),(9.101,-.311,w),(9.139,.475,w),v[-2],v[-1]]
 raise ValueError(k)

def walks():
 a=RAMP+1.63;b=DECK+1.63;c=F1+1.63;j=c+.016
 # The bending approach enters from the side of the handrail. The 85 mm
 # offsets from each riser make the interpolated eye follow the stair pitch.
 p=[(-4.933,-3.619,1.638),(-4.698,-2.836,1.651),(-4.591,-2.236,1.682),
    (-4.339,-1.693,1.695),(-3.867,-1.214,1.708),(-3.321,-1.104,a),
    (-1.288,-1.101,a),(-.739,-.986,a),(-.384,-.744,a),(-.194,-.429,a),
    (-.133,.073,a),(-.14,1.268,a+.016),(-.14,2.193,a),(-.14,4.656,a),
    (-.046,5.287,a),(.236,5.752,a),(.899,5.989,a),(2.276,6.011,a),
    (2.676,5.895,a),(2.911,5.677,a),(XLOW,5.328,a),(XLOW,S1+.098,a),
    (XLOW,S0+.111,b),(XLOW,1.087,b),(2.912,.849,b),(2.683,.713,b),
    (2.462,.679,b),(2.217,.713,b),(2.,.862,b),(XHIGH,1.083,b),
    (XHIGH,S0-.099,b),(XHIGH,S1-.138,c),(XHIGH,5.346,j),
    (1.764,5.71,j),(1.423,5.957,j),(1.016,6.021,j),
    (-1.529,6.015,j),(-3.244,5.879,j),(-4.623,5.477,j)]
 return [(2511,'Malet Place Engineering • Entrance to level one',p,23.)]

def lights():
 warm=(1.,.889,.749);neutral=(1.,.933,.851);soft=(.875,.962,1.)
 out=[('Entrance recess',(6.028,-1.053,2.937),.484,.214,17.,neutral),
      ('Reader line',(-.169,1.551,4.274),.617,2.461,86.,neutral),
      ('Lobby',(-2.278,1.545,4.271),.425,2.416,66.,neutral),
      ('G circulation',(-.34,4.416,3.116),1.955,.951,54.,neutral),
      ('G lifts',(-4.439,5.927,3.131),1.044,1.151,52.,neutral),
      ('Stair foot',(2.618,5.952,3.124),1.163,1.139,52.,neutral),
      ('Raking stair',(2.264,2.523,7.914),.388,2.376,97.,neutral),
      ('Level one',(.142,5.953,7.961),2.581,.895,81.,neutral),
      ('Level one lifts',(-4.218,5.919,7.966),1.927,.891,81.,neutral)]
 for j,y in enumerate((1.573,4.655,7.811)):
  out.append(('Library %02d'%j,(8.859,y,3.357),1.834,1.989,59.+8.*j,warm))
  # Recess lighting in separate registers, concealed against front lip.
  for t,z in enumerate((1.487,2.101,2.719,3.334)):
   x=11.407 if y>4. else 11.367
   out.append(('Oak %02d-%02d'%(j,t),(x,y,z),.099,2.302,13.5 if t!=3 else 16.,warm))
 for j in range(2):
  out.append(('Phial bank %d'%j,(6.511,2.238+2.629*j,2.924),.243,2.381,23.,neutral))
 for j,(x,y)in enumerate(((5.898,10.93),(8.659,13.351),(5.947,16.107),
                           (11.436,13.451),(11.471,16.723),(8.695,18.703))):
  out.append(('Work strip %d'%j,(x,y,4.042),.481,1.899,118.,soft))
 for j,x in enumerate((5.716,8.731,11.149)):
  out.append(('Under loft %d'%j,(x,22.847,MEZ-.379),.482,3.716,59.,neutral))
  out.append(('Above loft %d'%j,(x,22.509,4.209),.461,3.683,72.,soft))
 return out

def cameras():
 return [
  (2416,'Through the roller door',(7.268,-3.342,1.683),(9.334,1.337,1.791),23.),
  (2417,'The illuminated cases',(7.421,4.914,1.623),(11.527,4.963,1.715),17.1),
  (2418,'Magnifier and hand tools',(8.217,20.446,MEZ+1.54),(8.826,21.747,MEZ+1.371),21.432),
  (2419,'Printers and filament',(5.526,22.439,MEZ+1.482),(4.493,21.934,MEZ+1.313),15.24),
  (2440,'East gallery from Malet Place',(-38.722,-7.482,1.674),(-1.978,-.112,17.36),18.1),
  (2441,'Towards Roberts from the library',(18.053,-4.052,1.704),(6.112,.019,4.478),21.),
  (2442,'Clay fins and spandrels',(-9.652,-6.793,11.964),(-4.195,-.203,12.647),24.5),
  (2443,'UCL Engineering and the ramp',(-3.412,-7.085,1.601),(.348,.103,2.26),23.),
  (2444,'Gates from the street',(-.09,-1.632,1.594),(-.641,3.761,1.541),19.8),
  (2445,'Readers and formed soffit',(-2.589,1.016,1.653),(.174,3.132,1.891),18.8),
  (2446,'Right hand stair from the lift hall',(-2.977,6.532,1.714),(2.279,4.792,2.001),22.),
  (2447,'Half landing towards Malet Place',(1.923,4.816,F1+1.548),(2.337,.624,DECK+.998),19.2),
  (2448,'Engineering upper landing',(2.932,6.413,F1+1.683),(-3.79,5.264,F1+1.53),23.),
  (2449,'Blade above the glass doors',(-.939,-3.751,1.677),(6.905,-.969,3.181),26.),
  (2450,'Institute of Making from the lane',(7.733,-6.023,1.548),(8.972,.5,2.172),21.8),
  (2451,'Under the shutter',(9.13,-.761,1.541),(9.091,8.795,1.691),24.),
  (2452,'The Materials Library',(8.716,2.008,1.562),(8.916,8.789,1.743),22.),
  (2453,'Ladder and turquoise gloves',(9.508,4.018,1.473),(11.399,5.198,1.392),37.),
  (2454,'Specimen phials',(8.388,1.511,1.483),(6.527,3.263,1.483),32.),
  (2455,'Bridge crane to lower hall',(7.642,7.756,1.634),(8.739,12.482,2.006),18.3),
  (2456,'Workshop floor',(8.674,13.119,LOW+1.685),(8.581,19.959,1.175),17.9),
  (2457,'Bandsaw and lathe',(6.974,18.941,LOW+1.647),(4.496,16.513,LOW+1.267),22.),
  (2458,'Ceramics and hoist',(9.068,13.777,LOW+1.556),(12.348,12.296,LOW+1.218),21.),
  (2459,'Electronics and the printers',(11.777,20.612,MEZ+1.592),(7.959,21.815,MEZ+1.228),23.),
 ]

