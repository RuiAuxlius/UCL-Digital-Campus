"""Fixed optical probes, in Blender world metres at a walkable height.
The last element controls the box projection used for nearby rough metal.
The 224 x 160 RG8 volume has 371 irradiance slices and 19 reflection slices.
"""
import math
def maths(x,y,z,r):
 a=3.0660554933135824
 return (round(-75.89064027880877+x*math.cos(a)-y*math.sin(a),4),
         round(93.45626763546267+x*math.sin(a)+y*math.cos(a),4),round(z,4),r)
ROOM=[
 (380.566,233.009,1.712,3.7),(388.621,222.593,.812,3.5),
 (373.901,212.17,5.53,3.1),(382.642,222.804,.812,3.5),
 (18.66,-396.366,2.567,2.7),(23.181,-398.309,2.491,2.1),
 (19.661,-406.428,4.184,2.4),(26.308,-404.455,5.859,2.2),
 (-75.741,88.812,1.60,2.4),maths(2.173,11.955,1.32,2.58),maths(.43,11.285,1.419,1.431),
 *[maths(2.211,12.345,z+1.304,2.34)for z in (3.650,7.219,10.788,15.051,18.526,21.986,25.381,28.487)]]
def shader():
 return ',\n'.join('float4('+','.join('%.5ff'%v for v in p)+')' for p in ROOM)
assert len(ROOM)==19
