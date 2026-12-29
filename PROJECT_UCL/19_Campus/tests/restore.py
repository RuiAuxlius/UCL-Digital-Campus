from pathlib import Path
import sys,subprocess as sp,tempfile,zipfile,json,hashlib,os,time
D=Path(__file__).resolve().parents[1]
report={}
with tempfile.TemporaryDirectory(prefix='ucl_replay_') as td:
    base=Path(td)/'PROJECT_UCL';q=base/'19_Campus'
    with zipfile.ZipFile(D/'Inside_Bloomsbury_Source.zip') as z:z.extractall(td)
    for row in (base/'VERIFY.txt').read_text().splitlines():
        digest,p=row.split('  ',1)
        with (base/p).open('rb') as f:assert digest==hashlib.file_digest(f,'sha256').hexdigest()
    def run(*args):
        print('TASK',args,flush=True)
        sp.run([sys.executable,*args],cwd=q,env=dict(os.environ,PYTHONPATH='',PYTHONNOUSERSITE='1'),check=True)
    for tag,script,name,options in [('UCL_East_001','east/build_east.py','East_Copy',[]),('UCL_010','build_campus.py','Bloomsbury_Copy',['--start','42'])]:
        run(script,name,*options)
        a,b=(json.loads((q/'logs'/(t+'.json')).read_text())for t in [tag,name])
        keys='modules cameras routes tracks lighting source_faces source_vertices objects packed_images'.split()
        for k in keys:assert a[k]==b[k],(k,len(str(a[k])),len(str(b[k])))
        run('audit_walk.py',name)
        check=json.loads((q/'logs'/(name+'_walk.json')).read_text())
        assert not check['events'] and not check['unpacked']
        report[tag]=dict(replayed=name,compared=keys,source_faces=b['source_faces'],packed_images=b['packed_images'],route_frames=check['sample_count'],events=check['events'])
    run('tools/reopen.py','Bloomsbury_Copy','East_Copy')
    (D/'logs/restore.json').write_text(json.dumps(report,indent=1));print('Rebuild complete',report,flush=True)
