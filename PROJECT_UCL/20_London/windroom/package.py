"""Assemble a directly openable, single-file weather chamber.
No CDN, network access, executable add-on or remote licence key is required.
"""
from pathlib import Path
import base64,zlib,json,hashlib,sys,shutil,os
D=Path(__file__).resolve().parent;R=D.parent;W=R/'tmp/Wind'
def read(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(b):return base64.b64encode(b).decode()
def asjs(o):return json.dumps(o,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
def data(run):
 site=read(D/'site.json')
 grid=read(W/'detail.grid.json')if run=='detail'else {}
 air=read(W/(run+'.flow.json'));spin=read(W/(run+'.spin.json'))
 raw=(W/'grid.bin').read_bytes()
 assert sha(raw)==site['archive']['sha']
 if run=='detail':assert sha((W/'detail.flags').read_bytes())==grid['sha256']
 snap=read(W/(run+'.compare.json'))
 meta=dict(site,**grid)
 meta.update(tau=air['tau'],base_s=air['spin']*air['dt'],spin=spin['temperatureSteps'],stationRMS={k:[x[n]['rms'] for n in ['wind','sw','temperature','rear']]for k,x in snap.items()})
 geometry=(W/'chamber.js').read_text()
 obs=json.loads(geometry.split('=',1)[1].strip().rstrip(';'))
 assert sha(zlib.decompress(base64.b64decode(obs['data'])))==obs['sha256']
 parts={'site':raw,'temp':(W/(run+'.solar.bin')).read_bytes(),'restart':(W/(run+'.bin')).read_bytes()}
 if run=='detail':parts['flags']=(W/'detail.flags').read_bytes()
 manifest=dict(grid=run,source=site['source'],sha256=site['master'],mesh={k:obs[k]for k in ('vertices','triangles','source','sha256')},raw={k:dict(bytes=len(v),sha256=sha(v))for k,v in parts.items()})
 payload='const SITE='+asjs(meta)+', PAYLOAD='+asjs({k:encode(zlib.compress(v,6))for k,v in parts.items()})+';\n'+geometry
 return payload,manifest
def bundle(run='detail',check=False):
 payload,report=data(run)
 page=(D/'template.html').read_text()
 scripts=lambda keys:'\n;\n'.join((D/(k+'.js')).read_text() for k in keys.split())
 worker='"use strict";\n'+scripts('kernel wind sun heat stream live transfer')+'\nboot();'
 ui='"use strict";\n'+scripts('light renderer desk')
 font=R/'data/type'
 for key,value in dict(worker=worker,interface=ui,payload=payload,css=(D/'studio.css').read_text().replace('@FONT@',encode((font/'DM_Sans.ttf').read_bytes())),licence=(font/'OFL.txt').read_text().replace('--','–')).items():
  marker='@@'+key.upper()+'@@'
  assert page.count(marker)==1
  assert '</script' not in value
  page=page.replace(marker,value)
 raw=page.encode()
 report.update(file='index.html',bytes=len(raw),sha=sha(raw),worker=sha(worker.encode()))
 dest=D/'index.html';ledger=D/'sources.json'
 if check:
  assert sha(dest.read_bytes())==report['sha'] and read(ledger)==report
 else:
  tmp=W/'studio.html';tmp.write_bytes(raw);os.replace(tmp,dest)
  ledger.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
 print(report['mesh']['triangles'],'triangles ·',len(raw),'bytes',report['sha'])
if __name__=='__main__':bundle('matched'if '--fast'in sys.argv else 'detail','--check'in sys.argv)
