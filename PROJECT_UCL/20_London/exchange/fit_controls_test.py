"""Compare independent JS quaternion and Python SVD solvers on synthetic observations."""
import json, subprocess
from pathlib import Path
import align
import numpy as np
rng=np.random.default_rng(36791)
cases=[]
for i in range(64):
    rotation,_=np.linalg.qr(rng.normal(size=(3,3)))
    if np.linalg.det(rotation)<0:rotation[:,2]*=-1.
    t=rng.uniform(-500,500,size=(3,))
    points=rng.uniform(-10,10,size=(12,3))
    if i%6==1:points[:,2]=.4
    x=points+rng.uniform(-800.,800.,size=(3,))
    scale=rng.choice([1.,1.,.001,3.45,1000.])
    y=(x@rotation.T)*scale+t
    if i%3==2:y+=rng.normal(0,.04,size=y.shape)
    n=int(rng.integers(3,12))
    rows=[dict(point='corner'+str(j),role='fit' if j<n else 'check',scan=u.tolist(),model=v.tolist())
          for j,(u,v) in enumerate(zip(x,y))]
    cases.append((rows,bool(i%2)))
source="""const {solve}=require('./fit_controls.js');
const batch=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(batch.map(([rows,scale])=>solve(rows,scale))));"""
out=json.loads(subprocess.check_output(['node','-e',source],cwd=Path(__file__).resolve().parent,input=json.dumps(cases).encode()))
worst=0.
for (rows,scale),js in zip(cases,out):
    converted=[]
    for item in rows:
        row=dict(point=item['point'],role=item['role'])
        for field in ('scan','model'):
            for axis,t in zip('xyz',item[field]):row[field+'_'+axis]=t
        converted.append(row)
    py=align.analyze(converted,scale)
    for key in ('bestUniformScale','blenderMatrixRows','inverseBlenderMatrixRows','glTFMatrixColumnMajor'):
        assert np.allclose(py[key],js[key],atol=8.e-6,rtol=5e-8),(key,py[key],js[key])
    err=max(abs(a['errorM']-b['errorM'])for a,b in zip(py['controls'],js['controls']))
    worst=max(worst,err)
    assert err<8.e-7,err
print('PASS',len(cases),'synthetic pairs, largest difference in residual metres',worst)
