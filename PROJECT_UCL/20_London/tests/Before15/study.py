from pathlib import Path
import json,sys,subprocess,concurrent.futures
d=Path(sys.argv[1]);urls=json.loads((d/(sys.argv[2]+'.json')).read_text())
def read(key):
 f=d/key
 if f.is_file()and f.stat().st_size>1300:return
 assert Path(key).name==key and urls[key].startswith('https://')
 tmp=f.with_suffix(f.suffix+'.download')
 q=subprocess.run(['curl','-fsSL','--max-time','38','--connect-timeout','10','--retry','1','-o',tmp,urls[key]])
 if not q.returncode and tmp.stat().st_size>900:
  tmp.replace(f);print('obtained',key,f.stat().st_size,flush=True)
 else:print('unavailable',key,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as threads:list(threads.map(read,urls))

