"""Test the colour output and allocated sizes when transient camera depth stays on-chip.
Only the trial build permits on-chip depth, and only on the moving cameras. The cold launch and PNG
encoder are outside the timed comparisons in puddle_bench.py.
"""
from pathlib import Path
import argparse,json,re,subprocess
from puddle_bench import D,B,digest,dump,diff
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('test');p.add_argument('--app',action='store_true')
    p.add_argument('--site',type=Path,default=B/'bloomsbury')
    p.add_argument('--check-only',action='store_true')
    a=p.parse_args()
    assert a.test.isalnum()
    folder=D/'tmp/Pace'/a.test;folder.mkdir(parents=True,exist_ok=True)
    if a.app:
        app=D/'Explore/UCL London.app/Contents'
        exe=app/'MacOS/London';shader=app/'Resources/london.metal';site=app/'Resources/Bloomsbury'
    else:
        exe=B/'LondonTrial';shader=B/'londonTrial.metal';site=a.site.resolve()
    cases=[('leaf',1440,dict(route=116,at=923,step=1,weather=9)),
           ('porch',1248,dict(preset=1,route=116,at=409,step=1)),
           ('storm',1920,dict(preset=2,view=284,weather=6,turn=True)),
           ('pit',2304,dict(view=2084,still=True)),
           ('print',3840,dict(view=2,snapshot=True))]
    jobs=[]
    for name,width,args in cases:
        for i in range(2):
            stem=name+str(i)
            jobs.append(dict(label=stem,frames=3,warm=5,fixed=True,width=width,resetStep=True,
                trialDepth=bool(i),measureDepth=True,png=str((folder/(stem+'.png')).relative_to(D)),**args))
    # The first draw in a fresh process can differ from a replay through the
    # hot shadow and contact caches. Keep the cold result for a separate test.
    jobs.insert(0,dict(jobs[0],label='cold',png=str((folder/'cold.png').relative_to(D))))
    path=folder/'runs.json';log=D/'logs'/('tile'+a.test+'.log')
    if not a.check_only:
        dump(path,jobs)
        with log.open('wb')as f:
            subprocess.run([exe,'--pace',site,shader,'1440',path],cwd=D,stdout=f,stderr=f,check=True)
    assert json.loads(path.read_text())==jobs
    records={}
    for row in log.read_text().splitlines():
        match=re.fullmatch(r'surfaces (\w+) (\d+) tile (\d) allocated (\d+) metalTotal (\d+)',row)
        if not match:continue
        key,w,tile,z,total=match.groups()
        records[key]=dict(width=int(w),tile=int(tile),depth=int(z),gpu=int(total))
    assert len(records)==len(jobs)
    results={}
    for name,w,args in cases:
        m,n=records[name+'0'],records[name+'1']
        assert m['width']==n['width']==w and not m['tile']
        if a.app or args.get('snapshot') or args.get('still'):assert not n['tile']
        changes=diff(folder/(name+'0.png'),folder/(name+'1.png'))
        print(name,w,m['depth'],n['depth'],n['tile'],changes['peak'],'max pixel change',flush=True)
        results[name]=dict(original=m,candidate=n,diff=changes)
    cold=diff(folder/'cold.png',folder/'leaf0.png')
    print('Cold versus warm control at the first camera',cold)
    exact=all(not row['diff']['peak']for row in results.values())
    dump(D/'logs'/('tile'+a.test+'.json'),dict(scene=json.loads((site/'inside.json').read_text())['sha256'],
        binary=digest(exe),shader=digest(shader),jobs=digest(path),rows=results,exact=exact,cold_control=cold))
    if not exact:raise SystemExit('Not pixel-identical. Keep the normal depth allocation.')
if __name__=='__main__':main()
