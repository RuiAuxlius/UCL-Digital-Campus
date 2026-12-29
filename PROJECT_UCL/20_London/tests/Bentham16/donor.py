from pathlib import Path
import numpy as np,struct,sys,csv
sys.path.insert(0,'fronts')
import bentham16_edit as e
from bentham16_parts import WINS,BAY0,PITCH
dir=Path('tests/Bentham16')
names=[]
with open('tests/Before15/source.tsv')as rows:
    for x in csv.DictReader(rows,delimiter='\t'):
        if x['collection']=='Donaldson range':names.append(x['name'])
        elif len(names)>5:break
start=1304
prisms=0;shifted=0
left=[]
with Path('viewer/build/UCL_015/bloomsbury/scene.ucl').open('rb')as f:
    f.seek(16)
    for i in range(start+len(names)):
        v,t,n,flag=struct.unpack('<4I',f.read(16));f.seek(16,1)
        if i<start:
            f.seek(16*v+64*n+(4*t+15)//16*16,1);continue
        name=names[i-start]
        vs=np.frombuffer(f.read(16*v),'<f4').reshape((-1,4))[:,:3];f.seek(n*64,1)
        tri=np.frombuffer(f.read(4*t),'<i4').reshape((-1,3));f.seek(-(4*t)%16,1)
        label=np.arange(v)
        for _ in range(16):
            q=np.min(label[tri],axis=1)
            for k in range(3):np.minimum.at(label,tri[:,k],q)
            label[:]=label[label]
        label=np.unique(label,return_inverse=True)[1]
        lo=np.full((len(np.unique(label)),3),np.inf);hi=-lo.copy()
        np.minimum.at(lo,label,vs);np.maximum.at(hi,label,vs)
        xyz=.5*(lo+hi)
        rule=e.CUTS[0];bounds=rule['box']
        take=np.all((xyz>=bounds[:3])&(xyz<=bounds[3:]),axis=1)&rule['filter'](name,lo,hi)
        present=[];splits=0;rain=0
        for j,(a,b)in enumerate(zip(lo,hi)):
            if take[j]:continue
            spans=e.section(a,b)if name.startswith(('Library wall','Cornice')) else None
            if spans is not None:
                splits+=1;present.extend(spans);continue
            x,y,z=xyz[j]
            if name.startswith(('Holder','Lead deck'))and abs(abs(x)-12.23)<.23 and abs(y-52.7986)<.086:
                rain+=1
                delta=BAY0+3*PITCH-(39.43+31.83*.42)
                a[1]+=delta;b[1]+=delta
            present.append((a,b))
        print(i,name,len(lo),int(take.sum()),'splits',splits,'shift',rain)
        prisms+=splits;shifted+=rain
        for a,b in present:
            if b[2]<1.637 or a[2]>5.377:continue
            if not 11.15<max(abs(a[0]),abs(b[0]))<13.4:continue
            for j,y in enumerate(WINS):
                u=max(0.,a[1]-y,y-b[1])
                if u>1.396:continue
                if a[2]>3.976+np.sqrt(1.396**2-u**2):continue
                left.append((i,j,name,a.round(4),b.round(4)))
                break
print('prisms',prisms,'rain',shifted,'obstacles',len(left))
for item in left[:30]:print(item)

