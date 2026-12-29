"""Pack the physical day as one 16-bit linear data texture for Blender.
Per-tile row zero is the *bottom* row in Blender UV space. No photographs
or painted illumination are used. Every texel represents one model sample.
"""
from pathlib import Path
import hashlib,struct,json,zlib,numpy as np
C=Path(__file__).resolve().parent
L=C.parent
D=C/'checks/day'
TEX=D/'Solar clock.png'
W,H=832,576
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(handle,kind,data):
 if data:
  handle.write(struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(data,zlib.crc32(kind))))
def assembly():
 audit=json.loads((L/'observatory/audit.json').read_text())['domain']
 n=audit['samples']
 assert W*H>=n and n>300000 and sha(D/'series.bin')==audit['sources']['series.bin']
 assert sha(D/'points.bin')==audit['sources']['points.bin']
 src=np.memmap(D/'series.bin',mode='r',dtype='<i2',shape=(49,n,3))
 # Convert temperature, rear heat flux, shortwave to full UInt16, normalised.
 # T: -20..82.4 degrees. Rear: -128..128 W/m². SW: 0..2048 W/m².
 scale=np.array((10240.,25600.,20480.),'f8')
 bias=np.array((2000,12800,0),'f8')
 width,height=W*7,H*7
 out=TEX.with_suffix('.draft')
 z=zlib.compressobj(5)
 err=np.zeros(3)
 with out.open('wb')as f:
  f.write(b'\x89PNG\r\n\x1a\n')
  put(f,b'IHDR',struct.pack('>IIBBBBB',width,height,16,2,0,0,0))
  for top in reversed(range(7)):
   tile=np.zeros((H,width,3),dtype='>u2')
   for i in range(7):
    a=src[top*7+i]
    q=np.rint((a+bias)*(65535./scale))
    assert q.min()>=0. and q.max()<=65535.
    block=np.zeros((W*H,3),dtype='>u2')
    block[:n]=q
    tile[:,i*W:(i+1)*W]=block.reshape(H,W,3)
    err=np.maximum(err,np.max(np.abs((block[:n]*(scale/65535.)-bias)-a),axis=0))
   for r in range(H-1,-1,-1):
    b=tile[r].view('u1').reshape(-1)
    # PNG filter 1, subtract the six bytes of the previous sample.
    row=b.copy();row[6:]=b[6:]-b[:-6]
    put(f,b'IDAT',z.compress(b'\x01'+row.tobytes()))
  put(f,b'IDAT',z.flush())
  f.write(struct.pack('>I4sI',0,b'IEND',zlib.crc32(b'IEND')))
 out.replace(TEX)
 report={'file':TEX.name,'sha256':sha(TEX),'texture':[width,height],'frame':[W,H],
 'clock':[1,1153,24],'source':audit['sources']['series.bin'],'sample_count':n,'cells':n*49,
 'quantisation_error_C_rear_solar':(err/[100.,100.,10.]).tolist()}
 (L/'logs/clock_face.json').write_text(json.dumps(report,indent=1))
 print(report,flush=True)
if __name__=='__main__':assembly()
