"""Read-only release checks, no Blender or web browser required."""
from pathlib import Path
import re, json, urllib.parse
import proofs,reader,verify

def check():
    author=verify.verify(True)
    reopened=reader.get_json('research/reopened.json')
    archive=reader.get_json('research/verification.json')
    for k,v in author.items():reader.check(reopened[k]==v,'reopen record',k)
    reader.check(reopened['missing_assets']==reopened['linked_libraries']==0,'external asset or file')
    proofs.main('check')
    chair_count=0
    for k,room in archive['scenes'].items():
        control=reader.get_json('tests/'+k+'_controls.json')
        reader.check(control['code']==k and control.get('module_sha256',control.get('sha256'))==room['module_sha256'],k,'control digest')
        if 'chair_support' in control:
            chair_count+=control['chair_support']['count']
        else:
            chair_count+=control['support']['chairs']
        for view,anchors in control['frame_xy_top_left_16_9'].items():
            reader.check(view in room['cameras'],k,view)
            for x,y in anchors.values():reader.check(0<=x<=1 and 0<=y<=1,k,view,x,y)
    print(chair_count,'placed seat axes referenced by controls')
    reader.publish(True)
    counts=0
    for doc in [reader.ROOT/'README.md',reader.ROOT/'SPEC.md',*(reader.ROOT/'research').glob('*.md')]:
        for raw in re.findall(r'\]\(([^)\s]+)\)',doc.read_text('utf-8')):
            u=urllib.parse.urlparse(raw)
            if u.scheme:
                reader.check(u.scheme=='https' and u.netloc,raw)
                continue
            p=(doc.parent/urllib.parse.unquote(u.path)).resolve()
            reader.check(p.exists(),str(doc),raw)
            if p==reader.WEB and u.fragment:
                k,anchor=u.fragment.split('/',1)
                meta=reader.get_json('plans/'+k+'.json')
                if anchor.startswith('W'):reader.check(1<=int(anchor[1:])<=len(meta['tracks']),k,anchor)
                else:reader.check(anchor in meta['meta']['cameras'],k,anchor)
            counts+=1
    print(counts,'existing local references. Remote URLs checked for scheme and domain only.')
if __name__=='__main__':check()
