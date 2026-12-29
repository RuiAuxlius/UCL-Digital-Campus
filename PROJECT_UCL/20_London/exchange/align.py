"""Fit hand-picked pairs of landmarks in local Blender-space XYZ metres.
    python align.py controls.csv -o my_fit.json
Positive unit scale only, no mirroring. Check points stay out of the fit.
Outputs a world-space matrix and residuals. Original scans are never altered.
"""
import argparse,csv,json,os,hashlib
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import numpy as np
A=np.array([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,-1.,0.,0.],[0.,0.,0.,1.]])

def rigid(X,Y,estimate):
    xm=X.mean(0);ym=Y.mean(0)
    P=X-xm;Q=Y-ym
    for caption,points in (('scan',P),('model',Q)):
        values=np.linalg.svd(points,compute_uv=False)
        if values[0]<1.e-7 or values[1]<values[0]*.005:
            raise ValueError('Nearly collinear '+caption+' controls. Use points distributed over a wall and adjacent return.')
    U,S,Vt=np.linalg.svd(P.T@Q)
    sign=np.ones(3)
    if np.linalg.det(Vt.T@U.T)<0:sign[2]=-1.
    R=(Vt.T*sign)@U.T
    scale=float((S@sign)/np.sum(P*P))
    if scale<=1.e-10:raise ValueError('No reliable alignment.')
    factor=scale if estimate else 1.
    M=np.eye(4)
    M[:3,:3]=factor*R;M[:3,3]=ym-M[:3,:3]@xm
    return M,scale

def analyze(rows,estimate=False):
    names=[q['point'].strip() for q in rows]
    if len(names)!=len(set(names)) or any(not name for name in names):raise ValueError('Use unique, non-empty point IDs.')
    purpose=[q['role'].lower().strip() for q in rows]
    if any(v not in ('fit','check') for v in purpose):raise ValueError('Use role fit or check.')
    fit=np.array([v=='fit' for v in purpose],bool)
    if fit.sum()<3:raise ValueError('At least three fit controls are needed.')
    def table(prefix):
        q=np.array([[float(row[prefix+'_'+axis]) for axis in 'xyz'] for row in rows])
        if not np.isfinite(q).all():raise ValueError('Coordinates must be finite.')
        return q
    src=table('scan');dst=table('model')
    M,scale=rigid(src[fit],dst[fit],estimate)
    predicted=src@M[:3,:3].T+M[:3,3]
    residual=predicted-dst
    d=np.linalg.norm(residual,axis=1)
    def stats(mask):
        if not mask.any():return None
        q=d[mask]
        return dict(count=len(q),rmsM=float(np.sqrt(np.mean(q**2))),maxM=float(q.max()),
                    largest=names[int(np.argmax(np.where(mask,d,-1)))])
    checks=[]
    if not (~fit).any():checks.append('No independent check controls supplied.')
    if fit.sum()==3:checks.append('Only three fit controls. Use more points at different heights and depths.')
    if not estimate and abs(scale-1.)>.02:checks.append('Scale difference >2%. Check units, model dimensions and correspondences.')
    if estimate:checks.append('A single scale was applied. Do not use the transformed scan as independent measurement evidence.')
    if np.linalg.matrix_rank(dst[fit]-dst[fit].mean(0))<3:checks.append('Fit controls are coplanar. Check depth with points on another surface.')
    return dict(inputFrame='Local Blender world space, XYZ metres, +Z up. Apply to the scan root once.',
                blenderMatrixRows=M.tolist(),inverseBlenderMatrixRows=np.linalg.inv(M).tolist(),
                glTFMatrixColumnMajor=(A@M@A.T).T.ravel().tolist(),
                appliedScale=scale if estimate else 1.,bestUniformScale=scale,
                fit=stats(fit),check=stats(~fit),notes=checks,
                controls=[dict(point=name,role=role,errorM=float(error),deltaXYZM=delta.tolist())
                          for name,role,error,delta in zip(names,purpose,d,residual)])

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('csv',type=Path)
    p.add_argument('-o','--output',required=True,type=Path)
    p.add_argument('--similarity',action='store_true',help='Fit one uniform scale as well as rotation and translation.')
    a=p.parse_args()
    try:
        with a.csv.open('r',newline='',encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
        result=analyze(rows,a.similarity)
    except (KeyError,ValueError,TypeError) as e:p.error('Review CSV headings and fill all coordinates. '+str(e))
    result['sourceSHA256']=hashlib.sha256(a.csv.read_bytes()).hexdigest()
    result['synthetic']=any(r['point'].strip().startswith('SIM_') for r in rows)
    if result['synthetic']:result['notes'].append('Synthetic demo correspondences. Not field measurements.')
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,ensure_ascii=False,allow_nan=False);f.write('\n')
    print(a.output)
    for key in ('fit','check','appliedScale','bestUniformScale','notes'):print(key,result[key])
if __name__=='__main__':main()

