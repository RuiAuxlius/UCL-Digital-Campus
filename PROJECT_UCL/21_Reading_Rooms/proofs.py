"""Repeat or collect the small CPU proofs used by the offline schematic reader."""
from pathlib import Path
import sys,argparse,json,subprocess,hashlib,struct,shutil,os
ROOT=Path(__file__).resolve().parent
TEST=ROOT/'tests'
PROOFS=ROOT/'proofs'
REPORT=ROOT/'research'
SCHEDULE={
'L06':(602,603),
'L07':(703,706),
'L10':(1001,1002,1006),
'L14':(1401,1402,1403),
'L17':(1701,1705)
}
WIDTH=576
SAMPLES=6

def check(ok,*args):
    if not ok:raise ValueError(args)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main(mode):
    rec=json.loads((REPORT/'verification.json').read_text('utf-8'))
    info=dict(book=rec['sha256'],width=WIDTH,height=WIDTH*9//16,
              engine='Cycles CPU',samples=SAMPLES,proofs={})
    if mode!='check':PROOFS.mkdir(exist_ok=True)
    for file,digest in rec['support_sha256'].items():
        check(sha(ROOT/file)==digest,'support changed',file)
    for k,views in SCHEDULE.items():
        r=rec['scenes'][k]
        check(sha(ROOT/r['source'])==r['module_sha256'],k,'changed model')
        if mode=='render':
            args=[sys.executable,'-B','build.py','--only',k,'--proof',','.join(map(str,views)),
                  '--width',str(WIDTH),'--samples',str(SAMPLES),'--threads','2','--stem','Final']
            subprocess.run(args,cwd=ROOT,check=True,env=dict(os.environ,OMP_NUM_THREADS='1',OMP_THREAD_LIMIT='2'))
        if mode!='check':
            draft=json.loads((TEST/(k+'_draft.json')).read_text('utf-8'))
            for field in ['module_sha256','cameras','unique_faces','vertices','objects','signs','lights','instances']:
                check(draft[field]==r[field],k,'render drift',field)
        for ident in views:
            label=k+'_'+str(ident)
            camera=r['cameras'][str(ident)]
            out=PROOFS/(label+'.png')
            if mode!='check':
                src=TEST/('Final_'+out.name)
                shutil.copyfile(src,out)
            data=out.read_bytes()
            check(data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==(WIDTH,WIDTH*9//16),k,ident,'size')
            info['proofs'][label]=dict(path=str(out.relative_to(ROOT)),title=camera['name'],
                                sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
    where=REPORT/'proofs.json'
    if mode=='check':
        check(json.loads(where.read_text('utf-8'))==info,'manifest differs')
    else:
        where.write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n','utf-8')
    print(len(info['proofs']),'proofs',sum(r['bytes'] for r in info['proofs'].values()),'bytes')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['check','collect','render'])
    main(parser.parse_args().mode)
