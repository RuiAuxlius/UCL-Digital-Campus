"""Validate the files, interface calls and controls in a small CPU-only job.
This checks module wiring and content. Shader execution requires Blender.
"""
from pathlib import Path
import ast,hashlib,inspect,json,math,sys
from PIL import Image
T=Path(__file__).resolve().parent
D=T.parent
R=D/'research'
A=D/'architecture'
sys.path[:0]=[str(A),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import cornice,cornice_materials as shaders
from masonry import Surface

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checksum(p):
    return {p.name:digest(p)}
def swatches():
    scopes=(shaders.LIMESTONE,shaders.COPPER,shaders.ZINC,shaders.GLAZING)
    all_names=set().union(*scopes)
    assert len(all_names)==sum(map(len,scopes))
    assert not all_names-set(cornice.PALETTE)
    assert all(len(bytes.fromhex(s))==3 for s in cornice.PALETTE.values())
    return {'limestone':len(shaders.LIMESTONE),'copper':len(shaders.COPPER),
            'other_sheet_metals':len(shaders.ZINC),'glass':len(shaders.GLAZING),
            'other_finishes':len(cornice.PALETTE)-len(all_names)}
def signature_check():
    # Catch renamed helpers, misordered optional sockets and bad paths.
    tree=ast.parse(Path(shaders.__file__).read_text())
    methods={}; textures={}
    for call in ast.walk(tree):
        if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Attribute):continue
        fun=call.func
        if not isinstance(fun.value,ast.Name)or fun.value.id!='f':continue
        name=fun.attr
        inspect.signature(getattr(Surface,name)).bind(None,*call.args,**{v.arg:v.value for v in call.keywords})
        methods[name]=methods.get(name,0)+1
        if name!='tex':continue
        stem=ast.literal_eval(call.args[0])
        f=next(folder/(stem+'.jpg') for folder in (D/'textures',D.parent/'08_Textures')
               if (folder/(stem+'.jpg')).exists())
        ref=json.loads(f.with_name(stem.rsplit('_',1)[0]+'.json').read_text())
        src=next(row for row in ref if row['file']==f.name)
        assert src.get('licence',src.get('rights'))=='CC0-1.0'
        assert digest(f)==src['sha256']
        with Image.open(f) as im:
            dim=im.size
            im.verify()
        textures[stem]=dict(file=f.relative_to(D.parent).as_posix(),sha256=src['sha256'],
             source=src['source'],dimensions=dim,linear_data=ast.literal_eval(call.args[4]),
             box=ast.literal_eval(call.args[5]),licence='CC0-1.0')
    assert len(textures)==2
    return dict(method_calls=methods,maps=textures,material_groups=swatches())
def inspect_controls():
    report=json.load((T/'cornice_final.json').open())
    assert len(report['routes'])==2
    assert sorted(map(int,report['cameras']))==list(range(1856,1870))+list(range(1874,1880))
    assert report['controls']['unchanged_rear_sash_register']==44
    assert report['occupied']['min_abs_x']>=12.
    assert min(report['occupied']['terminal_lateral_clearance'].values())>.70
    assert report['legacy']['minimum_capped_at_75_cm']>.25
    for k,row in report['walk'].items():
        assert min(row['minimum_clearance_capped_at_50cm'])>.3
        assert row['frames']>350
        assert row['angle_step']<2.45
    fit=json.loads((R/'cornice_fit.json').read_text())
    for name in ('April','Neilcott'):
        q=fit[name]
        for key in ('previous','new'):
            ds=[math.dist(x['picked'],x[key]) for x in q['landmarks']]
            assert len(ds)==q[key]['n']
            assert abs(math.sqrt(sum(v*v for v in ds)/len(ds))-q[key]['rms_px'])<.015
    data=json.loads((R/'cornice_levels.json').read_text())
    assert sum(data[k]['statistics']['n'] for k in ('South','North'))==data['combined']['n']
    assert data['combined']==report['levels']
    report['added']['instances']={k:v for k,v in report['added']['instances'].items() if k.startswith('Wilkins • ')}
    return {k:report[k]for k in ('controls','added','occupied','walk','legacy','cameras','routes','levels')}
def main():
    report=inspect_controls()
    report['resources']=signature_check()
    report['modules']={p.name:digest(p)for p in sorted(A.glob('cornice*.py'))}
    report['diagnostics']={p.name:digest(p)for p in sorted(T.glob('cornice*.*'))if p.suffix in ('.py','.cpp')}
    report['scope']='Two Wilkins screen ranges and ground-floor fixtures, control meshes only. No scene render, Blender shader test or stakeholder approval is implied.'
    result=R/'cornice_check.json'
    result.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2))
    print('Control set',len(report['modules']),'files',sum(report['resources']['method_calls'].values()),'Surface calls checked.')
    print('Maps',report['resources']['maps'])
    print('Views',len(report['cameras']),'tracks',len(report['routes']))
    print('Written',result.name,digest(result))
if __name__=='__main__':main()
