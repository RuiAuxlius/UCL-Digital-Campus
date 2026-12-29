"""Quantitative comparison of the static WebGL views against the
independently rendered Cycles cameras in the same models. Differences
measure agreement between two renderers. They do not establish the
dimensions of any real building. Never send colour data back to WebGL.
"""
from geometry17 import *
from match import rgb,measurements,details17
import argparse,statistics
OMIT={3006,3002,3004,3108,3204}
def summary(group):
 def field(side,m):return round(statistics.mean(r[side][m]for r in group),5)
 return dict(count=len(group),improved=sum(s['before']['mae']>s['after']['mae'] for s in group),
   **{metric:[field(a,metric)for a in ['before','after']] for metric in ['mae','rmse','edges']})
def run(arg):
 name='Rehearsal'if arg.trial else'HouseKey'
 baseline=T/'Final';render=T/name
 release=read(baseline/'Preserved.json')
 report=render/('Exposure-'+arg.mode+'.json')
 recorded=read(report)if arg.check else {}
 records={}
 assert release['photos']==31
 for index,(key,group)in enumerate(zip(NAMES,details17.ORDER,strict=True)):
  rec=read(render/(key+'.json'));img=rec['image']
  assert rec['asset']['script']==sha(D/'tools/lightproof17.cjs')
  assert rec['asset']['renderer']==sha(TMP/'beam.js'if arg.trial else W/'echo.js')
  assert rec['asset']['cam']==sha(W/'travel.js') and rec['asset']['index']==sha(W/'index17.js')
  assert rec['asset']['geometry']==sha((TMP/'StreetExtension/banks'if arg.trial and index==0 else W/'banks')/(key+'.js'))
  assert rec['asset']['indirect']==sha(W/'banks'/(key+'Field.js'))
  for attr,suffix in [('direct','Direct'),('reflections','Silver')]:
   assert rec['asset'][attr]==sha((TMP if arg.trial else W/'banks')/(key+suffix+'.js'))
  for j in group:
   ident=str(j);f=ident+'.png';ref=details17.selected(j,key,arg.mode)
   old=baseline/f;new=render/f
   assert img[ident]['mode']==index and img[ident]['png']==sha(new)
   assert sha(old)==release['stills'][f]
   if ref is None or (arg.mode=='draft'and j in OMIT):continue
   entry=dict(room=key,files=[sha(old),sha(new),sha(ref)])
   if arg.check:
    item=recorded['views'][ident]
    assert all(item[k]==v for k,v in entry.items())
   else:
    a=rgb(old);b=rgb(new)
    assert a.shape==b.shape
    c=rgb(ref,b.shape[:2][::-1])
    item=dict(**entry,before=measurements(a,c),after=measurements(b,c))
   records[ident]=item
  print(key,summary([r for r in records.values()if r['room']==key]),flush=True)
 total=summary(list(records.values()))
 assert len(records)==dict(draft=22,pilot=31).get(arg.mode,len(records)) and len(records)>=16
 print('Total',total,flush=True)
 doc=dict(earlier=release['before'],program=rec['asset']['renderer'],render=name,mode=arg.mode,
     measurements=sha(W/'match.py'),script=sha(Path(__file__)),observed=total,views=records)
 if arg.check:assert recorded==doc
 else:put(report,doc)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--mode',choices=['draft','pilot','print'],required=True);p.add_argument('--trial',action='store_true')
 p.add_argument('--check',action='store_true');run(p.parse_args())
