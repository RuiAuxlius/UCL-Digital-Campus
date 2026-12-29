import gzip,json,math,sys
from collections import Counter
p=json.load(gzip.open('survey/city.json.gz'))
c=json.load(open('logs/Rain06_context.json'))['records'];idx={i['id']:i for i in c}
old={i['id'] for i in json.load(open('../19_Campus/geo/ways.json'))if i.get('building') and not i.get('building:part')}
ls=p['buildings']
print(len(c),len(old),len(ls),Counter('bg' if b['id'] in idx else 'omit' if b['id'] in old else 'new' for b in ls))
print('diff',list((set(idx)-{b['id'] for b in ls}))[:30])
for b in sorted(ls,key=lambda b:b['xy'][0]):
 x,y=b['xy']
 if (abs(x-60)<264 and abs(y)<160 and (b['id']<0 or b['id'] not in old or b['name'])) or (len(sys.argv)>1 and int(sys.argv[1])==b['id']):
  print(b['id'],b['name']or b['number'],b['street'],' '.join([b['kind'],b['material']]),round(x),round(y),b['h'],b['levels'],len(b['raised']),'BACKGROUND'if b['id']in idx else 'EXIST'if b['id'] in old else 'NEW')
print(Counter(b['kind']for b in ls).most_common(25));print(Counter(b['material']for b in ls).most_common(22));print(Counter(b['roof']for b in ls).most_common(18))
