"""Read-only check of the exposed negatives. Can run while a shot is being rendered."""
import argparse,datetime,json,statistics,shutil
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def report(take):
 count=0;seconds=0.;space=0;period=24
 for p in sorted((P/'tmp/cut'/take).glob('*/negative.json')):
  doc=json.loads(p.read_text());s=doc['setup'];period=s['period'];r=doc['frames']
  times=[a['time'] for a in r.values()]
  if not times:continue
  count+=len(r);seconds+=sum(times);space+=sum(a['bytes'] for a in r.values())
  n=s['last']-s['first']+1-len(r)
  dt=statistics.median(times[-9:])
  print(f"{s['shot']:02d} {s['title']} {len(r)}/{len(r)+n} · {s['samples']} spp · median {dt:.1f}s · {n*dt/60:.2f}min to go · {sum(times)/60:.1f}min elapsed · {s['source']}")
 print(f'{count}/1440 {count/period:.3f}s. Exposed {seconds/3600:.2f} h, {space/1e9:.3f} GB. Available {shutil.disk_usage(P).free/1e9:.3f} GB')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('take',nargs='?',default='rain');args=parser.parse_args();report(args.take)
