"""Compile the archived Blender mesh exporter with extra finish classifications for Inside.
Uses a single read-only Blender load for the original walk, every new route and each bookmark.
    .venv/bin/python PROJECT_UCL/19_Campus/player/export.py UCL_009
"""
import argparse,sys,json,hashlib,os,struct,math,time,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
CAMP=HERE.parent
ROOT=CAMP.parent
OLD=ROOT/'04_Scripts'
def classify(n):
    n=n.lower()
    if n=="wdaylight":return 21
    if n.startswith(('clearpane','seethrough','opticalglass','clearglass','glassclear')):return 14
    if n.startswith(('oak','wparquet','w_parquet','walnut','teak','wood','timber','hubBirch'.lower())):return 15
    if 'carpet' in n or n.startswith(('fabric','wvelvet','wvelour','upholstery','scfelt','wlinen','ioevelvet','hubcoir','hublinen')):return 16
    if n.startswith(('opal','w_lamp','wlamp','ledwhite','lightpanel')):return 17
    if n.startswith(('brushed','aluminium','metallic','hubsteel','ioesteel','scgunmetal','ioegunmetal')):return 18
    if n.startswith(('screenblue','hubscreen')):return 19
    if n.startswith(('terrazzo','concretefine','plasterwhite','wallivory','hubstone','wstone','wivory','scstone','sctile')):return 20
    return None
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('version');ap.add_argument('--output',type=Path,default=CAMP/'Explore/data')
    ap.add_argument('--test',action='store_true',help='Use a focused study scene, which may lack the outdoor cameras.')
    ap.add_argument('--leaf-fraction',type=float,default=.78);ap.add_argument('--tracks-only',action='store_true')
    args=ap.parse_args();v=args.version
    src=(CAMP/'tests' if args.test else ROOT/'10_Master_Scenes')/(v+'.blend')
    info=json.loads((CAMP/'logs'/(v+'.json')).read_text())
    with src.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==info['sha256']
    d=args.output.resolve();d.mkdir(parents=True,exist_ok=True)
    src_py=OLD/'motion_export.py'
    code=src_py.read_text()
    code=code.replace('def code(n):','def code(n):\n    if (v:=classify(n)) is not None:return v')
    # Keep the exporter code unchanged on disk. Reuse its functions without its CLI launch at EOF.
    code=code[:code.rindex('if not args.track_only:')]
    assert 'if (v:=classify(n))' in code
    ctx={'__name__':'visitor_mesh','__file__':str(src_py),'classify':classify}
    sys.argv=[str(src_py),str(src),str(d),'--no-bevel','--leaf-fraction',str(args.leaf_fraction)]
    exec(compile(code,str(src_py),'exec'),ctx)
    if not args.tracks_only:
        ctx['export_scene']();ctx['generate_textures']()
    def one(k,count,name):
        c=ctx['camera'](k)
        with (d/(name+'.tmp')).open('wb') as f:ctx['sample'](c,1,count,f)
        assert (d/(name+'.tmp')).stat().st_size==144*count
        (d/(name+'.tmp')).replace(d/name)
    scene=ctx['s']
    cameras=info['cameras']
    for k in [1,2,3,4,5,6,7,8,9,10,12,14,15,16,17,18,19,20,22,23,24,25,26,27,29,30,31]:
        try:c=ctx['camera'](k)
        except StopIteration:continue
        forward=c.matrix_world.to_quaternion()@ctx['Vector']((0,0,-1))
        cameras[str(k)]=dict(name=c.name.split(' · ',1)[-1],eye=list(c.location),target=list(c.location+forward*8),lens=c.data.lens)
    cams=sorted([int(v) for v in cameras if int(v)!=120])
    with (d/'bookmarks.ucl').open('wb') as f:
        for k in cams:ctx['sample'](ctx['camera'](k),1,1,f)
    walks=[]
    actual={11:('Gower Street · Main Quadrangle',2688),21:('South Gate · Malet Place',3840),28:('After Rain · Campus film',1440),120:('Inside Bloomsbury · Twelve rooms',1440)}
    for key,t in info['tracks'].items():actual[int(t['id'])]=(key,t['frames'])
    for k,(title,count) in actual.items():
        try:camera=ctx['camera'](k)
        except StopIteration:continue
        if not camera.animation_data or not camera.animation_data.action:continue
        name=({11:'track.ucl',21:'south.ucl'}.get(k) or f'route_{k}.ucl')
        one(k,count,name)
        walks.append(dict(name=title,id=k,frames=count,file=name))
    assert walks
    meta=dict(schema=2,source=src.name,sha256=info['sha256'],shots=[dict(id=k,**cameras[str(k)]) for k in cams],walks=walks,lights=info['lighting'],attribution='© OpenStreetMap contributors, ODbL 1.0 • Poly Haven, CC0')
    (d/'inside.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1))
    print('Inside •',len(cams),'bookmarks,',len(walks),'walks,',len(meta['lights']),'practical lights',flush=True)
if __name__=='__main__':main()
