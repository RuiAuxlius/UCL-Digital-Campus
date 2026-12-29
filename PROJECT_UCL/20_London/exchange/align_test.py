"""Numerical regression test, with synthetic source observations only."""
from pathlib import Path
import csv
import numpy as np
import align
with Path(__file__).with_name('japan_monument.csv').open() as f:
    points=list(csv.DictReader(f))
R,_=np.linalg.qr(np.random.default_rng(617).normal(size=(3,3)))
if np.linalg.det(R)<0:R[:,0]*=-1
T=np.array([3.,41.,.2387])
def populate(scale):
    for row in points:
        y=np.array([float(row['model_'+a]) for a in 'xyz'])
        x=R.T@(y-T)/scale
        for v,a in zip(x,'xyz'):row['scan_'+a]=v
for s in (1.,.01,1.53):
    populate(s)
    result=align.analyze(points,s!=1.)
    assert result['check']['rmsM']<1e-10
    M=np.array(result['blenderMatrixRows'])
    assert np.allclose(M[:3,:3],R*s)
    assert np.allclose(M[:3,3],T)
    assert np.allclose(M@result['inverseBlenderMatrixRows'],np.eye(4))
    test=np.array([9.,2.,-31.,1.])
    assert np.allclose(align.A@M@test,np.array(result['glTFMatrixColumnMajor']).reshape(4,4).T@align.A@test)
populate(1.)
points[-1]['scan_z']+=.25
result=align.analyze(points)
assert result['fit']['maxM']<1e-9 and abs(result['check']['maxM']-.25)<1e-10
for j,row in enumerate(points):
    for a in 'xyz':row['scan_'+a]=j
try:align.analyze(points)
except ValueError as e:assert 'collinear' in str(e)
else:raise AssertionError('Collinear pairs should fail')
print('PASS · rigid pose, similarity scale, both axis conventions, independent check and degenerate controls')
