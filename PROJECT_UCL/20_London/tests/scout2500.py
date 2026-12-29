import sys,json,subprocess as sp
from pathlib import Path
sys.path.insert(0,'video')
import one_take15 as o
where=o.D/'tests/Sight2500';where.mkdir(exist_ok=True)
framekeys=sorted({1,34,60,67,82,130,940,1150,1182,1448,1869,1914,3100,3321,3428,4320,4397,4413,*range(10,4413,71)})
data=[{**o.job(i,i,1),'path':str(where/f'{n:03d}.png')} for n,i in enumerate(framekeys)]
(where/'tasks.json').write_text(json.dumps(data))
sp.run([o.B/'London015','--job',o.M,o.B/'london015.metal','672',where/'tasks.json'],check=True)
for n in range(0,len(data),20):
 sp.run([o.FF,'-v','error','-y','-start_number',str(n),'-i',where/'%03d.png','-vf','scale=248:140,tile=4x5:padding=2:color=222222','-frames:v','1','-q:v','1',where/f'index{n//20}.jpg'],check=True)
print(framekeys)
