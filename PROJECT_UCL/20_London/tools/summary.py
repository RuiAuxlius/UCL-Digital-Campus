from pathlib import Path
from collections import Counter
import json,sys
q=json.load(open(Path(__file__).absolute().parents[1]/'logs'/(sys.argv[1]+'_walk.json')))
for t,v in q['traces'].items():
 if not v['flags']:continue
 print(t,len(v['flags']),Counter(i['ob'][:83]for i in v['flags']).most_common(4))
 if '--more' in sys.argv:print(v['flags'][:3])
print('cameras',[(i,a[0],a[1][:51])for i,a in q['shots'].items()if a[0]<.166]); print('flags',q['events'])
