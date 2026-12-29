"""Rebuild the walk clearances and low-frequency lighting.
Direct streaming keeps the whole scene out of a second memory image.
"""
from geometry17 import *
import argparse
def compile():
 exe=TMP/'optics'
 sp.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',str(W/'optics.cpp'),'-o',str(exe)],check=True)
 return exe
def constants(key):
 b=EXT[key][1];m=np.array(b,dtype=float)
 if key=='Mezzanine':m+=[-2,-1,-1,3,4,5]
 elif key=='Windows':m+=[-1,-1,-1,3,1,6]
 else:m+=[-1,-1,-1,1,1,3]
 return dict(bounds=b,pitch=.04,cell=.255 if key=='Windows'else .224,lightbox=m.tolist(),
   mode=0 if key=='Mezzanine'else 1 if key=='Windows'else 2)
def bake(key,exe):
 data=Model(key);settings=constants(key)
 floor=TMP/(key+'.floor');lamp=TMP/(key+'.light')
 box=settings['bounds'];limit=settings['lightbox'];mode=settings['mode']
 lamps=[v for v in data.lights if v['kind']!='SUN'and all(limit[j]-18<e<limit[j+3]+18 for j,e in enumerate(v['p']))]
 total=0
 with sp.Popen([str(exe),str(floor),str(lamp)],stdin=sp.PIPE)as p:
  send=p.stdin.write
  send(struct.pack('<6fif6ffi',*box,mode,settings['pitch'],*limit,settings['cell'],len(lamps)))
  for v in lamps:
   send(struct.pack('<12fi',*v['p'],*v['d'],*v['rgb'],v['watt'],math.sqrt(np.prod(v['size'])),
            math.cos(v['angle']*.5),dict(POINT=0,AREA=1,SPOT=2)[v['kind']]))
  for i,m in enumerate(data.meshes):
   mat=data.inside(i,limit).astype('<f4')
   if not len(mat):continue
   for prim in m['primitives']:
    xyz=data.attr(prim['attributes']['POSITION']);ids=data.attr(prim['indices']).astype('<u4')
    tint=data.materials[prim['material']]['pbrMetallicRoughness']['baseColorFactor']
    send(struct.pack('<4i3f',len(xyz),len(ids),len(mat),int(tint[-1]<.6),*tint[:3]))
    send(xyz.tobytes());send(ids.tobytes());send(mat.tobytes());total+=len(ids)*len(mat)
  send(struct.pack('<i',0));p.stdin.close()
  if p.wait():raise ValueError('Field generation failed')
 a=np.fromfile(floor,'<i2').reshape(-1,3)
 assert (a[:,:2]>=0).all() and len(a)>5000 and a[:,2].min()>=1000*box[2]-1
 sizes=np.fromfile(lamp,'<i4',3)
 assert sizes.min()>10 and 12+4*np.prod(sizes)==lamp.stat().st_size
 pixels=np.memmap(lamp,mode='r',dtype='u1',offset=12).reshape(-1,4)
 ct=Counter(a[:,2].tolist());q=np.percentile(pixels[::41],[10,50,80,90,99],axis=0)
 print(key,'elevations',ct.most_common(14),'\nColor',q)
 put(TMP/(key+'.bake.json'),dict(**settings,sha256=data.hash,walk=sha(floor),light=sha(lamp),
    samples=len(a),dims=sizes.tolist(),lamps=len(lamps),geometry=total,script=sha(W/'optics.cpp')))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('rooms',nargs='+',choices=list(NAMES))
 p.add_argument('--compiled',action='store_true')
 a=p.parse_args();exe=TMP/'optics'if a.compiled else compile()
 for key in a.rooms:bake(key,exe)
