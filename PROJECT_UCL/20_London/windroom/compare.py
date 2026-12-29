"""Like-for-like checks against the fixed 2026-06-22 native reference.
No fitting to the native results. Report differences in all channels at 8 probes.
"""
from pathlib import Path
import csv,json,math,sys
D=Path(__file__).resolve().parent
def data(f):
 with f.open(encoding='utf-8-sig') as h:
  return {(r['key'],int(r['minute_UTC'])):r for r in csv.DictReader(h)}
def run():
 run=None if len(sys.argv)<2 or sys.argv[1].startswith('--')else sys.argv[1]
 W=D.parent/'tmp/Wind'
 a=data(W/(run+'.csv')if run else D/'stations.csv');b=data(D.parent/'observatory/stations.csv')
 assert set(a)==set(b)and len(a)==392,(len(a),len(b))
 units={'temperature':'temp_C','sw':'solar_Wm2','rear':'rear_Wm2','wind':'speed_ms','sky':'sky_fraction'}
 v=json.loads((D/'site.json').read_text())
 assert v['source']=='UCL_011'
 sums={}
 for station in ['all',*v['pins']]:
  use=sorted(k for k in a if (station=='all'or k[0]==station))
  def delta(g):
   lo=len(g)
   assert all(map(math.isfinite,g))
   return dict(bias=sum(g)/lo,rms=math.sqrt(sum(x*x for x in g)/lo),mae=sum(abs(x)for x in g)/lo,maximum=max(abs(x)for x in g))
  row={k:delta([float(a[i][k])-float(b[i][val])for i in use])for k,val in units.items()}
  row.update(n=len(use))
  if station!='all':
   k=station,840
   row['at_1400']={label:[float(a[k][label]),float(b[k][n])]for label,n in units.items()}
   row['day_kWh_m2']=[sum(float(s[i][field])*(.25 if i[1]in (0,1440)else .5)for i in use)*.001 for s,field in [(a,'sw'),(b,'solar_Wm2')]]
  sums[station]=row
  print(station,*['%.4f'%row[k]['rms']for k in units])
 assert sums['all']['sky']['maximum']<.002
 assert max(abs(float(r['imbalance']))for r in a.values())<1.e-6
 out=json.dumps(sums,indent=1)+'\n';target=W/(run+'.compare.json')if run else D/'compare.json'
 if '--check'in sys.argv:assert out==target.read_text()
 else:target.write_text(out)
if __name__=='__main__':run()
