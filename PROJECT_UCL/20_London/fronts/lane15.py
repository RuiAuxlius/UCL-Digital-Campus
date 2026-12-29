"""The pedestrian route, from the lamp standards through to the barrel vault.
Axes in lane15_parts. Names refer to the new pieces, not entire buildings.
"""
from lane15_parts import *
import lane15_gate as gates,lane15_vault as vault,lane15_foster as foster,lane15_incline as incline
name='Malet Place Gates'
base='Lanterns'
ang=pi/2
foot=[ORG,(235.245,-2.874),(116.31,-2.143),(108.654,-1.935),
      (108.816,-10.069),(112.13,-10.146),(112.384,-11.394),(235.075,-12.344)]
REPLACE=['Malet Place • pavement']
HIDE_OBJECTS=['Inset paving joint • stoneDamp','Gate standard • iron','Post collar • lead','Opal diffuser • glow.001',
 'Finial • iron.001','Low coping • granite.001','Tilia • 0.015','Tilia • 0.016',
 'Street standard • iron.001','Luminaire • glow.001']+vault.HIDE+foster.HIDE
CUTS=vault.CUTS
def build():
 from lane15_ground import route
 from lane15_front import efb,furniture
 from lane15_trees import planting
 gates.entry()
 vault.build()
 incline.build()
 foster.build()
 route()
 efb()
 planting()
 furniture()
def lights():
 return gates.lights()+[('Medical Sciences return',vault.q.p(0,-.304,4.554),.371,.189,21.7,(1.,.84,.67))]
def cameras():
 return [
 (2460,'The lanterns',(-.827,-11.748,1.631),(.457,-1.032,2.516),25.81),
 (2461,'West wicket',(-1.766,-5.371,1.477),(-3.167,-1.958,1.671),23.2),
 (2462,'A single lantern',(-.143,-5.412,3.684),gates.FACE.p(-gates.HALF,.068,3.905),42.3),
 (2463,'Torrington corner',(-8.687,-9.752,1.653),(.117,-1.407,2.539),25.69),
 (2464,'Aperture',(.667,6.501,1.653),(.673,-1.381,2.308),23.83),
 (2465,'Four bollards',(.065,9.978,1.628),(.473,19.517,2.154),21.5),
 (2466,'Engineering',local(231.965,-4.712,1.653),local(225.672,-12.486,2.095),22.4),
 (2467,'Canopy and steps',local(216.234,-6.314,1.579),local(229.448,-10.693,2.25),21.7),
 (2468,'Beyond the stands',local(200.85,-6.777,1.644),local(181.74,-10.686,4.041),26.3),
 (2469,'From south to north',local(227.794,-7.864,1.601),local(192.871,-6.651,4.295),35.6),
 (2470,'Toward the street',local(209.673,-7.684,1.594),local(238.762,-7.929,3.754),33.65),
 (2471,'Coursework',local(159.392,-7.139,1.654),local(188.985,-9.451,4.782),25.21),
 (2472,'The long way',local(181.673,-5.686,1.63),local(153.813,-7.287,4.883),29.16),
 (2473,'Science entrance',local(159.851,-5.653,1.694),local(155.064,-11.946,1.943),23.1),
 (2474,'At the arch',local(111.077,-6.531,1.318),local(157.23,-6.169,6.17),26.6),
 (2475,'The turning',local(132.251,-7.675,1.532),local(102.716,-6.249,4.395),26.2),
 (2476,'At the mouth of Malet Place',(-.777,-7.281,1.666),(.389,4.481,3.073),24.6),
 (2478,'Foster Court north range',local(115.482,-6.058,1.639),local(137.292,-2.74,5.415),22.436),
 (2479,'Through Foster Court',local(148.012,-10.436,1.631),local(148.876,-2.593,3.719),24.52),
 (2497,'Foster Court street lights',local(178.064,-9.431,1.631),local(152.116,-2.785,4.326),26.54),
 (2498,'The deep sills',local(131.74,-9.322,1.594),local(126.596,-2.656,2.401),24.46),
 (2499,'The last bay',local(117.636,-7.204,1.712),local(109.269,-7.128,2.423),22.45),
 (2477,'South gatehouse in rain',(-4.566,-9.637,1.51),(-1.14,-.054,2.577),28.7)]+vault.cameras()
def routes_from(info):
 route={v['id']:info['routes'][title]for title,v in info['tracks'].items()}
 # The old Foster Court turn is beyond the northern Malet Place meeting point.
 north=route[353][:27]
 assert abs(north[-1][0]-143.497)<.08
 z=1.648
 south=[(150.519,-7.421,z),(158.916,-7.223,z),(168.394,-7.277,z),(170.112,-7.223,z),(174.659,-6.117,z),(177.838,-6.121,z),
         (185.38,-6.39,z),(197.532,-6.855,z),(209.646,-7.155,z),(215.86,-7.527,z),
         (220.501,-7.563,z),(225.239,-7.59,z),(231.353,-7.857,z),(235.236,-7.883,z),(237.41,-7.88,1.637),(239.595,-7.94,1.618)]
 back=list(reversed(south))
 return [(2500,'South Gate • Gower Street to Torrington Place',north+south,24.5),
 (2501,'Malet Place • iron gates to the Institute of Making',back[:-6]+[(183.617,-6.853,z)]+route[337],23.),
 (2502,'South Gate • through to Darwin Walk and B40',north+south[:2]+[(166.373,-6.961,z),(168.273,-7.013,z)]+route[340],22.)]

