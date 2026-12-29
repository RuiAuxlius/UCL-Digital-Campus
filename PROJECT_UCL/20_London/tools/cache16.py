"""Copy-on-write storage of identical render caches on APFS.

Only old, detached build checkpoints in tmp/base32 to tmp/base35 are
eligible. Leave every path, file contents and all installed applications
in place. Ignore nonmatches. Default mode is strictly a dry run.
"""
import argparse,hashlib,json,os,stat,subprocess,shutil,sys,uuid
from pathlib import Path
D=Path(__file__).resolve().parents[1];B=D/'viewer/build'
def sha(f):
 with f.open('rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def identity(st):return (st.st_size,st.st_mode,st.st_uid,st.st_gid,st.st_flags)
def integrity(app):
 p=subprocess.run(['/usr/bin/codesign','--verify','--deep',str(app)],capture_output=True)
 return p.returncode==0
def snapshot(p):
 s=p.stat()
 return [s.st_dev,s.st_ino,s.st_mtime_ns,s.st_nlink,*identity(s)]
def xattrs(f):
 return set(subprocess.check_output(['/usr/bin/xattr',str(f)],text=True).splitlines())
def cache(app):
 src=B/('UCL_013' if app.parent.name=='base35' else '')
 for region,folder in [('Stratford',B/'east'),('Bloomsbury',src/'bloomsbury')]:
  res=app/'Contents/Resources'/region
  for dst in sorted(res.glob('*.ucl')):
   f=folder/dst.name
   if not(dst.is_file()and f.is_file() and f.resolve()==f and dst.resolve()==dst):continue
   a,b=dst.stat(),f.stat()
   if a.st_size<(1<<20) or a.st_nlink!=1 or os.path.samestat(a,b) or identity(a)[:-1]!=identity(b)[:-1] or (b.st_flags&~64):continue
   if a.st_flags or a.st_dev!=b.st_dev or not stat.S_ISREG(a.st_mode):continue
   if xattrs(dst)-{'com.apple.provenance'} or xattrs(f)-{'com.apple.provenance'}:continue
   yield dst,f
def main():
 opt=argparse.ArgumentParser(description=__doc__)
 opt.add_argument('--share',action='store_true')
 opt.add_argument('--pending',default='')
 o=opt.parse_args()
 assert sys.platform=='darwin'and B.resolve()==B
 total=0;report=[];memo={};before=shutil.disk_usage(D).free
 for sub in ('base32','base33','base34','base35'):
  app=D/'tmp'/sub/'UCL London.app'
  if not app.is_dir()or app.resolve()!=app:continue
  valid=integrity(app);num=vol=0
  if not valid:print(sub,'skipping unsigned checkpoint');continue
  for dst,src in cache(app):
   pre=snapshot(dst);key=tuple(snapshot(src))
   if key not in memo:memo[key]=sha(src)
   h=memo[key]
   if sha(dst)!=h:continue
   num+=1;vol+=pre[4]
   print(sub,dst.name,pre[4],h[:8],flush=True)
   report.append(dict(target=str(dst.relative_to(D)),source=str(src.relative_to(D)),sha256=h,bytes=pre[4]))
   if not o.share:continue
   assert dst.is_relative_to(D/'tmp'/sub)and src.is_relative_to(B)
   prev=app.parent/Path(o.pending).name
   if o.pending and prev.name.startswith('share-')and prev.suffix=='.cache'and prev.is_file()and prev.stat().st_size==pre[4] and sha(prev)==h:
    assert prev.resolve()==prev and snapshot(prev)[3]==1
    t=prev
   else:
    t=app.parent/('share-'+uuid.uuid4().hex+'.cache')
    assert not t.exists()
    subprocess.run(['/bin/cp','-c',str(src),str(t)],check=True)
   # UF_TRACKED is a per-document bit that the system can set on a fresh clone.
   assert t.stat().st_flags & ~64 == 0
   os.utime(t,ns=(dst.stat().st_atime_ns,pre[2]))
   assert t.resolve()==t and sha(t)==h and t.stat().st_nlink==1 and not t.samefile(src)
   assert xattrs(t)==xattrs(dst) and identity(t.stat())[:-1]==identity(dst.stat())[:-1] and snapshot(t)[2]==pre[2],(t,identity(t.stat()),identity(dst.stat()),xattrs(t),xattrs(dst))
   assert snapshot(dst)==pre and tuple(snapshot(src))==key
   t.replace(dst)
   assert sha(dst)==h and not dst.samefile(src)
  assert integrity(app)
  print('PASS',sub,num,'identical files',vol,'signed',valid,flush=True)
  total+=vol
 print('matched',total,'APFS available delta',shutil.disk_usage(D).free-before)
 if o.share:(D/'logs/Checkpoints16.json').write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__':main()
