"""Low-memory CPU preflight. Use one separate Python process per assembly.
No Blender, mesh export, temporary files, browser, or whole-campus build.
"""
import argparse,json,os,sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
for key in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
from showcase import check_layout,source_summary,quantize,matrix

def instruments(code,geo):
    import numpy as np
    from topology import topology,shading,material_type
    from bloomsbury_materials import FINISH
    if code=='keys':
        import pit_keys as module
        expect={'Pit • Keys','Pit • Drums','Pit • Guitar'}
    else:
        import pit_strings as module
        expect={'Pit • Cello','Pit • Violin','Pit • Horn','Pit • Reeds'}
    module.kits()
    stats=Counter();tris=Counter()
    for (pr,g,key,smooth,b),record in geo.DATA.items():
        assert key in FINISH,key
        result=topology(record,stats)
        assert result is not None,(pr,key)
        V,T,N,UV=shading(*result,smooth,material_type(key)[1])
        assert len(T)>0 and T.min()>=0 and T.max()<len(V)
        if N is not None:assert abs(np.linalg.norm(N,axis=1)-1).max()<1.e-5
        tris[pr]+=len(T)
    assert set(tris)==expect and min(tris.values())>20000
    print('PASS',len(geo.DATA),'batches',stats,'triangles',tris)

def transforms(geo):
    import random
    from exchange_glb import matrix_list
    rng=random.Random(143)
    def triple(a,b):return [rng.uniform(a,b) for _ in range(3)]
    for i in range(2048):
        args=triple(-984,984),triple(-3.2,3.2) if i%2 else .37,.814 if i%3 else triple(.1,1.4)
        assert quantize(matrix(geo,*args))==quantize(matrix_list(*args))
    print('PASS 2048 axis, pose and scale conversions')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('part',choices=('pit','union','keys','strings','matrix'))
    p.add_argument('--master',type=Path)
    args=p.parse_args()
    london=Path(__file__).resolve().parents[1];root=london.parent
    sys.path[:0]=list(map(str,(london/'architecture',london,root/'04_Scripts',root/'19_Campus')))
    if args.master:
        from sets import LONDON
        ledger=json.loads(args.master.read_text(encoding='utf-8'))
        check_layout(ledger['orchestra_pit'])
        if ledger['modules'][9:]!=LONDON.split(','):raise ValueError('Assembly order differs from master')
        del ledger
    import geo
    if args.part in ('keys','strings'):return instruments(args.part,geo)
    if args.part=='matrix':return transforms(geo)
    if args.part=='pit':
        import westend_house,pit_play
        westend_house.pit();westend_house.circle();pit_play.music()
        code='B13';first='Eng · WE folding ';glass='pitShield'
    else:
        import unionlife
        unionlife.build('L')
        code='B11';first='Huntley • two sliding boxes';glass='ubEtch'
    data=source_summary(code,geo)
    def reject(refs,geometry,tag):
        try:source_summary(code,SimpleNamespace(REFS=refs,DATA=geometry,matrix=geo.matrix))
        except ValueError:return
        raise RuntimeError('Failed to detect a missing '+tag)
    idx=next(i for i,row in enumerate(geo.REFS) if row[2].startswith(first))
    reject(geo.REFS[:idx]+geo.REFS[idx+1:],geo.DATA,first)
    reject(geo.REFS,{k:v for k,v in geo.DATA.items() if k[2]!=glass},glass)
    if args.part=='pit':
        reject([r for r in geo.REFS if r[2]!='Pit • Cello'],geo.DATA,'cello')
    print(code,'PASS · input assembly and omissions. No GLB written.')
    print(json.dumps(data,ensure_ascii=False,indent=1))

if __name__=='__main__':main()
