"""Obtain selected public photogrammetry models. No source photographs or records of personal traits are requested."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request,json,zipfile,time,io,hashlib,sys
D=Path(__file__).resolve().parents[1]
rev="d4d8029fd97e4823573555a5812743d21553693a"
src='https://huggingface.co/datasets/digitalrealitylab/HSRD-100/resolve/'+rev+'/'
root=D/'data'/'performers'
root.mkdir(exist_ok=True,parents=True)
cases="""015009 023029 027006 028016 040012 042010 081010 102022 112018 161013
015032 023017 027025 028021 040023 042003 081004 102019 112007 161009""".split()
def fetch(key):
 assert key in cases
 p='HSR0'+key[:3]
 id=p+'-Body-'+key[3:]
 target=root/(key+'.zip')
 doc=root/(key+'.json')
 if target.is_file()and doc.exists()and zipfile.is_zipfile(target):return
 for prefix in ('-Scan-','-'):
  path=f'data/{p}/{id}/scans/{id}{prefix}LOD2.zip'
  for attempt in range(3):
   try:
    data=urllib.request.urlopen(src+path,timeout=52).read(46*1024*1024)
    box=zipfile.ZipFile(io.BytesIO(data))
    assert box.testzip() is None
    record=dict(pose=id,locator=src+path,archive=target.name,sha256=hashlib.sha256(data).hexdigest(),artist="Digital Reality Lab",work="HSRD-100",licence="CC BY 4.0",url="https://creativecommons.org/licenses/by/4.0/")
    if doc.exists():assert record['sha256']==json.loads(doc.read_text())['sha256']
    target.write_bytes(data);doc.write_text(json.dumps(record,indent=2))
    print(key,len(data),box.namelist()[:6],flush=True)
    return
   except Exception as exc:
    print('retry',key,str(exc)[:130],flush=True);time.sleep(.6)
 raise ValueError(key)
if __name__=='__main__':
 list(ThreadPoolExecutor(3).map(fetch,sys.argv[1:]or cases))
