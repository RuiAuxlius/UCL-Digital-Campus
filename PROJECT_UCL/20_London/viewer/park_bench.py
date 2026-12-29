"""Measure the lossless release of camera buffers across a dormant window.
Execute the same fixed-time image before and after two consecutive releases.
The counts are Metal device allocations for this process, not its system RSS.
"""
from pathlib import Path
import argparse,json,re,subprocess
from puddle_bench import D,B,digest,dump,diff
def main():
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('tag')
    cmd.add_argument('--app',action='store_true')
    cmd.add_argument('--east',action='store_true')
    cmd.add_argument('--check',action='store_true')
    cmd.add_argument('--edition',default='UCL_013')
    args=cmd.parse_args()
    assert args.tag.isalnum()
    city='Stratford'if args.east else'Bloomsbury'
    if args.app:
        root=D/'Explore/UCL London.app/Contents'
        exe=root/'MacOS/London';shader=root/'Resources/london.metal';site=root/'Resources'/city
    else:
        exe=B/'LondonTrial';shader=B/'londonTrial.metal'
        site=B/'east'if args.east else B/args.edition/'bloomsbury'
    path=D/'tmp/Pace'/args.tag;path.mkdir(parents=True,exist_ok=True)
    rows=[]
    def add(tag,pre,width,src,still=False,park=False,save=False):
        item=dict(label=tag,preset=pre,width=width,still=still,park=park,frames=3,warm=5,
             fixed=True,exact=True,resetStep=True,**src)
        if save:item['png']=str((path/(tag+'.png')).relative_to(D))
        rows.append(item)
    cases=[
      ('common',0,1440,2304,dict(view=2),dict(view=2084)),
      ('swift',1,1248,1664,dict(route=116,at=476,step=1),dict(view=284,weather=6)),
      ('fine',2,1920,2560,dict(route=1215,at=142,step=1),dict(view=2,weather=3))]
    if args.east:cases=[('east',0,1440,2304,dict(route=90,at=1100,step=1),dict(view=1))]
    for name,preset,width,rest,walk,shot in cases:
        add(name+'warm',preset,width,walk)
        add(name+'walkA',preset,width,walk,save=True)
        add(name+'stillA',preset,rest,shot,True,save=True)
        add(name+'stillB',preset,rest,shot,True,True,True)
        add(name+'walkB',preset,width,walk,False,True,True)
    queue=path/'runs.json';log=D/'logs'/('park'+args.tag+'.log')
    if not args.check:
        dump(queue,rows)
        with log.open('wb')as fd:
            subprocess.run([exe,'--pace',site,shader,'1440',queue],cwd=D,stdout=fd,stderr=fd,check=True)
    assert json.loads(queue.read_text())==rows
    data={}
    for row in log.read_text().splitlines():
        found=re.fullmatch(r'park (\w+)B (\d+) (\d+)',row)
        if not found:continue
        key,a,b=found.groups()
        px=diff(path/(key+'A.png'),path/(key+'B.png'))
        data[key]=dict(before=int(a),after=int(b),released_mib=round((int(a)-int(b))/1048576.,3),pixels=px)
        print(key,data[key]['released_mib'],'MiB',px,flush=True)
    assert len(data)==len(cases)*2
    dump(D/'logs'/('park'+args.tag+'.json'),dict(site=city,binary=digest(exe),shader=digest(shader),
       jobs=digest(queue),scene=json.loads((site/'inside.json').read_text())['sha256'],cases=data))
    assert all(not q['pixels']['peak']and q['released_mib']>12. for q in data.values())
if __name__=='__main__':main()
