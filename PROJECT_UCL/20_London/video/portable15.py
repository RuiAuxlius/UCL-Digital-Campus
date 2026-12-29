"""A small, lossless transfer archive of only the posting copies.
No external upload and no private paths, development logs, or research photos.
"""
from pathlib import Path
import hashlib,zipfile,shutil,json,sys,os
from zipfile import ZipFile,ZipInfo
D=Path(__file__).resolve().parents[1];S=D/'video/Share';L=D/'logs'
target=S/'UCL Social.zip'
def sha(f):
 with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def files():
 r=read(L/'Social15.json')
 assert r['master']==read(L/'UCL_015.json')['sha256']
 out={i['bind']['name']:i['sha256']for i in r['files']}
 out.update({a['name']:a['sha256'] for a in r['covers'].values()})
 quick=read(L/'Crossing15.json')
 assert quick['master']==r['master'] and quick['source']==r['files'][0]['bind']['source']
 out[quick['file']]=quick['sha256']
 assert len(out)==8
 for f in ['发布文案.txt','发片指南.txt']:out[f]=sha(S/f)
 for name,digest in out.items():assert sha(S/name)==digest
 selected={k:S/k for k in out}
 for score in ('Refrain','Lanterns','Crossing'):
  song=score+'.m4a';selected[song]=D/'score'/song
  assert selected[song].stat().st_size>65000
 return selected
def build(check=False):
 entries=files()
 if not check:
  tmp=target.with_suffix('.new.zip')
  assert shutil.disk_usage(S).free>sum(p.stat().st_size for p in entries.values())+1e9
  with ZipFile(tmp,'w')as z:
   for name,path in entries.items():
    zi=ZipInfo(name,date_time=(2026,12,17,0,0,0));zi.create_system=3
    zi.external_attr=0o100644<<16
    with z.open(zi,'w')as w,path.open('rb')as f:shutil.copyfileobj(f,w,1024*1024)
 else:tmp=target
 hashes={}
 with ZipFile(tmp,'r')as z:
  assert z.namelist()==list(entries)
  for name,p in entries.items():
   with z.open(name)as f:stamp=hashlib.file_digest(f,'sha256').hexdigest()
   assert stamp==sha(p) and z.getinfo(name).file_size==p.stat().st_size
   hashes[name]=stamp
 info=dict(archive=target.name,sha256=sha(tmp),bytes=tmp.stat().st_size,files=hashes)
 report=L/'Phone15.json'
 if check:assert info==read(report)
 else:tmp.replace(target);report.write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
 print(target.name,len(hashes),round(info['bytes']/1e6,2),'MB',info['sha256'])
if __name__=='__main__':build('--check'in sys.argv)
