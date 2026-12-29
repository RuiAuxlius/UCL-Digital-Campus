"""Display-referred DI for the mixed renders. The creative transforms are
written as reviewable 33-point .cube files. No edge or temporal filter.
Use --proof to see the art on the pre-existing camera tests. Only the raw
render master supplies frames for the films and the final title tests.
"""
from seven_gate17 import *
import io
from collections import defaultdict
from PIL import ImageFont
PROFILES={
 'Portland':(.032,1.047,.952,1.15),
 'Shadow':(.092,1.028,.993,1.04),
 'Ivory':(.012,1.058,.939,1.20),
 'Water':(.032,1.052,.925,.66),
 'Piano':(.078,1.027,.964,1.32),
 'Late':(-.049,1.039,1.082,.69),
 'Oak':(.008,1.033,.991,.55)}
def recipe(r):
 i=r['shot']
 if i in (6126,):return 'Late'
 if i<10:return 'Oak'
 if i in (6014,6012,6016,6017,6035,6044,6052,6054,6063,6071,6074,6078,6081,6082,6083,6056,6055):return 'Shadow'
 if i in (6111,6112,6113,6115,6124,6123):return 'Piano'
 if i in (6025,6034,6036,6037,6047,6075,6076):return 'Ivory'
 if i in (6102,6103,6104,6105,6085,6095):return 'Water'
 return 'Portland'
def transform(name,values):
 a,b,s,col=PROFILES[name];luma=values@np.array([.2126,.7152,.0722])
 L=luma[...,None];chroma=values-L
 toe=(L*(1-L)*4)**.83
 # Lift exposed exterior shadows and roll chalky stone through the shoulder.
 z=L+a*toe*(1.23-.76*L)+(b-1.)*(L-.5)*toe
 k=col*np.array([-.0065,.0052,.015])*(1.-L)**2
 k=k+col*np.array([.013,.002,-.014])*np.sin(math.pi*L)*L
 # A quiet curve around paper white, kept away from signed chroma clipping.
 z=.013+.971*z+k
 sat=s*(1.-.097*np.clip(np.linalg.norm(chroma,axis=-1,keepdims=True)-.22,0.,.5))
 rgb=z+sat*chroma
 roll=np.maximum(rgb-.959,0.)
 rgb=np.minimum(rgb,.959)+.041*np.tanh(roll/.041)
 assert float(np.max(rgb))<=1.
 return np.clip(rgb,0.,1.)
def cubes(check=False):
 basis=np.linspace(0.,1.,33,dtype='d')
 c=np.stack(np.meshgrid(basis,basis,basis,indexing='ij'),axis=-1).reshape(-1,3)[:,::-1]
 for name in PROFILES.keys():
  out=T/(name+'.cube');v=transform(name,c)
  assert (np.diff(v[::1123],axis=0)>0).all()
  f=io.StringIO()
  f.write('# Half Past Seven   /   '+name+'   /   display RGB\nLUT_3D_SIZE 33\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n')
  np.savetxt(f,v,fmt='%.7f')
  if check:assert out.read_text()==f.getvalue()
  else:out.write_text(f.getvalue())
def set_type():
 a=Frame(*SIZES[1])
 # Imprint on the darker plane tree. The paper colour and the two rules
 # at opposite ends are taken from the printed ticket design.
 cream='FFF4DF';gold='F3D6A6'
 shadow=r'\4c&H15110C&\4a&H64&\shad1.27\blur.35'
 a.at(.075,4.18,576,634)
 a.block(-213,145,783,915,'15100A',121,164)
 a.at(.234,4.02,335,563)
 a.print('BLOOMSBURY    /    UCL',112,292,25,cream,'caption',3.,4,fx=shadow)
 a.at(.32,4.14,381,588)
 a.print(r'{\i1}Half Past',101,382,123,cream,'display',-.45,4,fx=shadow)
 a.at(.457,4.21,395,590)
 a.print('Seven',106,492,137,cream,'display',-.65,4,fx=shadow)
 a.at(.698,4.04,410,517)
 a.rule(116,598,64,gold)
 a.print('七 点 半',203,598,38,gold,'zh',4.,4,fx=shadow)
 a.at(141.13,143.85,474,607)
 a.block(1269,448,904,690,'121311',119,143)
 a.print(r'Music    /    {\i1}Evening Bell',1807,640,53,cream,'display',.2,6,fx=shadow)
 a.print('PROJECT UCL     /     A BLENDER FILM',1805,708,22,cream,'caption',2.75,6,fx=shadow)
 return '\n'.join(a.lines)+'\n'
NOTE=CREDITS+' Independent campus film. Original score Evening Bell. 3D renders from Bloomsbury and Stratford. Fictional ticket and performance.'
def titles(check=False):
 f=T/'Seven.txt';s=T/'Seven.ass'
 a=[';FFMETADATA1','title=Half Past Seven   /   七点半','album=Campus Films   ·   Project UCL',
        'comment='+NOTE,'artist=Project UCL','composer=PROJECT UCL / '+SUITE]
 for j,v in enumerate(MOTIONS):
  a+=['[CHAPTER]','TIMEBASE=1/24',f'START={j*PART}',f'END={(j+1)*PART}','title='+v.replace('|','   /   ')]
 for p,content in [(f,'\n'.join(a)+'\n'),(s,set_type())]:
  if check:assert p.read_text()==content,p
  else:p.write_text(content)
 return f,s

def crop(rows,iw):
 assert iw%16==0
 box=2*round((iw*1608/3840)/2)
 y=None
 for r in reversed(rows):
  pos=crop_box((iw,iw*9//16),r['vertical'])[1]
  count=r['end']+1-rows[0]['begin']
  y=str(pos)if y is None else f'if(lt(n,{count}),{pos},{y})'
 return f"crop={iw}:{box}:0:'{y}'"
def colour(rows,w,h):
 groups=defaultdict(list)
 first=rows[0]['begin']
 frames=rows[-1]['end']-first+1
 for r in rows:groups[recipe(r)].append((r['begin']-first,r['end']-first))
 ops=[f'zscale=w={w}:h={h}:f=lanczos:rin=full:r=full:min=gbr:m=gbr,format=gbrp16le']
 for c,runs in groups.items():
  cmd=f'lut3d=file={c}.cube:interp=tetrahedral'
  if len(groups)>1:cmd+=":enable='"+'+'.join(f'between(n,{u},{v})' for u,v in runs)+"'"
  ops.append(cmd)
 ops+=['zscale=rin=full:r=limited:min=gbr:m=709:d=ordered,format=yuv420p,setsar=1']
 return ','.join(ops)
def lettering(i,rows,still=None):
 if i==0 or rows[0]['take']not in (1,17):return ''
 n=rows[0]['begin']-1 if still is None else still-1
 return f',settb=1/24,setpts=N+{n},ass=Seven.ass,setpts=N'
def process(i,rows,iw,still=None,shape=SIZES):
 head='' if rows[0]['site']=='Cycles'else crop(rows,iw)+','
 graph=head+'format=gbrp16le,'+colour(rows,*shape[i])+lettering(i,rows,still)
 return graph
TO_RGB='scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24'
def still(p,r,i,n,out):
 with Image.open(p)as im:width=im.width
 flt=process(i,[r],width,n)
 sp.run([*BEG,'-threads','2','-framerate','24','-i',p,'-filter_threads','1','-vf',flt+','+TO_RGB,
  '-frames:v','1','-threads','2','-update','1',out],check=True,cwd=T)
def proof_card(seq):
 batches=(6021,6127,6014,6037,6063,6076,6085,6103,6057,6115,6124,6126,1,3,5,8)
 grid=Image.new('RGB',(3*385,math.ceil(len(batches)/3)*163),(31,28,25))
 for index,j in enumerate(batches):
  r=next(q for q in seq if q['shot']==j)
  # Pre-production camera tests come from the untrimmed 16:9 lens. Render
  # them according to the matching editorial gate, before the optical pass.
  if j>10:
   r=next(q for q in edit() if q['shot']==j)
   f=next((A.W/'compare3840').glob(f'London-{j}-*.png'))
  else:f=contact(r)
  t=TEST/f'Still-{j}.png'
  still(f,r,int(j in (6021,6127)),(r['begin']+r['end'])//2,t)
  with Image.open(t)as im:
   grid.paste(im.resize((382,160),Image.Resampling.LANCZOS),(index%3*385,index//3*163))
 grid.save(TEST/'Look.jpg',quality=92)
def binding(seq,check):
 cubes(check);u,t=titles(check)
 body=dict(script=sha(Path(__file__)),data=sha(SPLIT),curves={k:sha(T/(k+'.cube'))for k in PROFILES},
  metadata=sha(u),type=sha(t),names={str(r['shot']):recipe(r)for r in seq})
 dump(L/'Grade.json',body,check)
 print('Transforms',len(PROFILES),len(seq),'views',flush=True)
if __name__=='__main__':
 seq=read_gate()
 binding(seq,'--check'in sys.argv)
 if '--proof'in sys.argv:proof_card(seq)
