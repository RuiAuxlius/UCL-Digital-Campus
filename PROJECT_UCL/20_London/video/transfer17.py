"""Exercise the three output paths on a small independent signal.
These are calibration shots, not a metric on the finished feature. Compare
the two untitled encodes against the full-width graded signal before AVC.
The 2K encode is fitted back to the same display size only in this check.
No image created by this test is used in an edit.
"""
import math,argparse
from seven17 import *
PANEL=TEST/'Encoder'
TEMP=T/'Optics'
MAP=TEST/'Resolution.json'
def layout(seq,j):
 r=next(q for q in seq if q['shot']==j)
 if j==3:
  movie=[negative(j,k)for k in range(27,39)]
  return [dict(r,start=27,n=12,stop=38,end=r['begin']+11)],movie
 rows=[dict(r,n=8,stop=r['start']+7,end=r['begin']+7)]
 if j==6021:rows+=[dict(rows[0],begin=r['begin']+8,end=r['begin']+15,shot=6014,vertical=.39)]
 return rows,[A.V/'Between Lectures 4K.mp4']
def compare(j,rows,signal,clips,label):
 n=sum(a['n']for a in rows)
 feed=j==3
 if feed:
  inp=['-f','image2pipe','-c:v','png','-threads','1','-framerate','24','-i','pipe:0']
  head=''
 else:
  first=(rows[0]['begin']-1)/24
  inp=['-threads','1','-ss',str(first),'-i',str(signal[0])]
  head='scale=3840:-2:in_color_matrix=bt709:in_range=limited:out_range=full,format=rgba,'+crop(rows,3840)+','
 for f in clips:inp+=['-threads','1','-i',str(f)]
 prep=f'trim=end_frame={n},settb=1/24,setpts=N'
 base=f'[0:v]{head}format=gbrp16le,{prep},'+colour(rows,3840,1608)+',split=2[aa][bb]'
 a=f'[1:v]{prep},zscale=w=3840:h=1608:f=lanczos:rin=limited:r=limited:min=709:m=709,setsar=1[mini]'
 b=f'[2:v]{prep},setsar=1[unscaled]'
 graphs=[base,a,b]
 for prefix,v,u in [('small','mini','aa'),('wide','unscaled','bb')]:
  graphs.append(f'[{v}][{u}]ssim=stats_file=Optics/{label}-{prefix}.ssim:shortest=1[{prefix}]')
 cmd=[*BEG,*inp,'-filter_complex_threads','1','-filter_complex',';'.join(graphs),
      '-map','[small]','-map','[wide]','-an','-sn','-threads','1','-f','null','-']
 if feed:
  sp.run(cmd,cwd=T,input=b''.join(f.read_bytes()for f in signal),check=True,timeout=210)
 else:sp.run(cmd,cwd=T,check=True,timeout=240)
def audit(seq,stage,test,check):
 j=stage['shot'];rows,signals=layout(seq,j)
 n=sum(a['n']for a in rows);label=f'Test-{j}'
 clips=[PANEL/(label+f'-{i}.mp4')for i in (0,2)]
 assert all(s['frames']==n and s['dimensions']==list(size)for s,size in zip(stage['print'],GATES,strict=True))
 assert all(sha(f)==stage['print'][k]['sha256']for k,f in zip((0,2),clips))
 if not check:compare(j,rows,signals,clips,label)
 output={}
 for variant in ('small','wide'):
  p=TEMP/f'{label}-{variant}.ssim';text=p.read_text()
  parts=re.findall(r'n:(\d+) Y:([.0-9-]+).*? All:([.0-9-]+)',text)
  assert [int(o[0])for o in parts]==list(range(1,n+1)),parts[:1]
  y=np.array([float(o[1])for o in parts])
  a=np.array([float(o[2])for o in parts])
  output[variant]=dict(avg=round(float(a.mean()),7),luma=round(float(y.mean()),7),min=round(float(a.min()),7),sha256=sha(p))
 print(j,n,output['small']['avg'],output['wide']['avg'],'minimum',output['wide']['min'],flush=True)
 assert output['wide']['min']>.947
 if j!=3:assert output['wide']['avg']>output['small']['avg']
 return dict(frames=n,stats=output,signal=[test['source4K']]if j!=3 else[sha(p)for p in signals],source_width=2048 if j==3 else 3840)
def main():
 args=argparse.ArgumentParser(description=__doc__)
 args.add_argument('--check',action='store_true');a=args.parse_args()
 TEMP.mkdir(exist_ok=True);test=read(TEST/'Encoding.json')
 seq=read_gate(False)
 assert test['script']==sha(D/'video/seven17.py')
 test['source4K']=sha(A.V/'Between Lectures 4K.mp4')
 v={str(rec['shot']):audit(seq,rec,test,a.check)for rec in test['records']}
 left=[v[str(n)]for n in [6021,6127]]
 sums={key:round(sum(e['stats'][key]['avg']*e['frames']for e in left)/24,7)for key in ('small','wide')}
 report=dict(version=sha(Path(__file__)),inputs=sha(TEST/'Encoding.json'),raster=v,source4K=sums,grade=look(seq),
   scope='24 4K pipeline test frames and 12 2K inserts. Compares the clean outputs on a 3840 pixel display. Not a measure of scene accuracy.')
 print('Test only, 24 4K inputs',sums)
 dump(MAP,report,a.check)
if __name__=='__main__':main()
