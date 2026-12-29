"""Local irradiance and specular charts for the southern walk.
Keep one RG8 volume lookup per pixel. The same ranges generate the CPU
bake list and the Metal selector. Unchanged stations in the first three
blocks make the existing 390 slice texture usable for 014 comparisons.
"""
from probes14 import ROOM
# display key, origin, pitch, layers, probes
SITES=[
 ('ioe',(347.,204.88,-4.10),.214,64,ROOM[:4]),
 ('ramsay',(11.5,-415.65,-4.18),.164,83,ROOM[4:8]),
 ('maths',(-94.,71.25,-1.87),.156,224,ROOM[8:]),
 ('south',(50.,-72.7,-1.91),.30,42,[
  (74.98,-65.83,1.673,2.09),(74.96,-60.385,1.669,1.38),(74.841,-51.942,1.614,1.719),
  (74.674,-43.008,1.65,2.391),(74.15,-31.228,1.684,2.44)]),
 ('quad',(65.717,-28.12,-2.13),.278,44,[
  (74.182,-15.402,1.667,4.167),(87.215,-6.414,1.371,3.93),(99.715,-6.612,1.061,2.03)]),
 ('petrie',(107.258,-47.82,-1.92),.315,41,[
  (113.324,-40.74,1.698,2.7),(115.34,-16.772,1.697,3.7),(123.21,-7.13,1.664,3.65),
  (131.223,-10.727,1.697,1.825),(131.251,-16.344,3.297,1.467),(154.864,-11.149,1.965,2.616)]),
 ('darwin',(131.764,-79.889,-5.117),.241,68,[
  (154.322,-73.748,1.663,4.5),(164.701,-62.97,-.981,2.8),(169.042,-56.304,2.516,1.97),
  (169.653,-53.676,2.564,2.23),(169.567,-49.972,2.576,2.21),(169.172,-44.271,1.645,3.05)]),
 ('making',(156.98,-41.231,-3.629),.238,64,[
  (169.14,-29.97,1.672,2.4),(176.188,-10.642,1.638,3.26),(176.583,-14.679,1.582,2.16),
  (177.97,-19.344,1.677,2.067),(177.166,-24.673,1.128,3.02),(179.359,-30.215,1.1,2.979),
  (174.139,-32.187,3.705,1.696),(185.79,-10.713,1.72,3.2),(186.212,-14.891,1.685,2.39),
  (188.562,-18.415,1.797,1.84),(185.548,-14.723,6.431,2.366)]),
 ('malet',(194.748,-32.009,-2.115),.235,53,[
  (205.628,-7.792,1.721,4.449),(215.21,-7.618,1.667,4.122),(220.478,-7.617,1.66,4.531),
  (225.662,-11.289,1.605,2.849),(228.939,-16.416,1.69,3.1),(234.718,-7.771,2.173,3.9),
  (237.977,-9.11,1.691,4.51)])]
def layout(n=None):
 cells=[];z=k=0
 for key,lo,pitch,layers,records in SITES[:n]:
  hi=tuple(t+pitch*n for t,n in zip(lo,[224,160,layers]))
  assert all(all(x<t<y for t,x,y in zip(q,lo,hi))for q in records),key
  cells.append(dict(key=key,at=z,start=k,end=k+len(records),origin=lo,scale=pitch,depth=layers,upper=hi))
  z+=layers;k+=len(records)
 return cells,z,k
def stations(n=None):return [q for row in SITES[:n]for q in row[4]]
def literal(x):return '%.5ff'%x
def triple(x):return 'float3('+','.join(map(literal,x))+')'
def selector():
 # When two boxes overlap, prefer the one with the larger margin. To
 # avoid a six-volume search at every pixel, use precomputed seams inside
 # the overlaps. Narrow camera motion near a boundary does not change
 # the light on a world-space vertex.
 cells,z,k=layout()
 seam=['p.y < -26.22f && p.x<110.f',
       'p.x<111.f',
       'p.x<163.6f && p.y> -44.1f',
       'p.y< -41.68f',
       'p.x<203.412f',
       'true']
 bits=['else if(cache.get_depth()>390 && p.x>49.f && p.x<248.f && p.y<17.f && p.y> -81.f){']
 for j,(row,criterion)in enumerate(zip(cells[3:],seam)):
  bits+=['  '+('if'if not j else'else if')+'('+criterion+'){',
         '    lo='+triple(row['origin'])+';h='+literal(row['scale'])+';z='+literal(row['at'])+';d='+literal(row['depth'])+';',
         '    first='+str(row['start'])+';last='+str(row['end'])+';',
         '  }']
 bits.append('  else return;\n}')
 return '\n'.join(bits)
def shader(text):
 cells,z,k=layout();assert z+k<1024
 text=text.replace('roomSpec14[19]',f'roomSpec14[{k}]')
 text=text.replace('/*UCL_LAMP_STATIONS*/',',\n'.join('float4('+','.join(map(literal,q))+')'for q in stations()))
 text=text.replace('/*SOUTH_VOLUMES*/',selector())
 return text
if __name__=='__main__':
 cells,z,k=layout()
 print(z,k,z+k,round((z+k)*224*160*2/1048576,2),'MiB')
 for a in cells:print(a['key'],a['at'],a['start'],a['end'])

