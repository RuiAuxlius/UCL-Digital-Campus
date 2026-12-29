"""Rebuild the offline schematic reader from matching model plans and camera stills."""
from pathlib import Path
import argparse, json, hashlib, base64, struct, re, math
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parent
WEB=ROOT/'index.html'
BASE='https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/'
LINKS={
    'L06':('眼科联合馆',602,BASE+'joint-library-ophthalmology-moorfields-eye-hospital-ucl-institute-ophthalmology',
           '巴斯街旧藏布局取自 2023 年。模型保留迁藏前的书架与车架。展柜和服务台依照片重建，架数、室深与走道尺寸推断。'),
    'L07':('语言科学',703,BASE+'language-speech-science-library',
           '重点为二层导引、两张玻璃桌、安静学习区、资料架与小组室。57 席取自 2022 年读者记录。坐席分配与内院窗距为复原选择。'),
    'L10':('皇家自由',1001,BASE+'royal-free-hospital-medical-library',
           '地面层与上层由双跑梯相连。研讨室与自习隔间参照馆方照片，楼梯落点、楼层高度和房间相邻关系待量测。'),
    'L14':('南连接楼',1401,'https://www.ucl.ac.uk/library/collections/special-collections/visiting-us',
           '特藏有多个服务点。本卷选择 Wilkins 南连接楼，沿横廊抵达阅览室，内部采用 2016 年开放照片。门外平台和桌后窗井尺寸为推定。'),
    'L17':('惠廷顿',1701,BASE+'whittington-health-library',
           '高门翼 Level 1 的学习区和借阅空间参照馆方室内照片。桌椅和灯具独立建模，空间连接、窗距和通道宽度为推定。')
}

def get_json(p):
    return json.loads((ROOT/p).read_text('utf-8'))

def check(v,*args):
    if not v:raise ValueError(args)


def png(path,wh=None):
    data=(ROOT/path).read_bytes()
    check(data[:8]==b'\x89PNG\r\n\x1a\n',str(path))
    width,height=struct.unpack('>II',data[16:24])
    if wh:check(wh==(width,height),str(path),wh,width,height)
    else:check(width>=500 and abs(9*width/16-height)<1.1,str(path))
    return 'data:image/png;base64,'+base64.b64encode(data).decode('ascii')

def extract():
    rec=get_json('research/verification.json')
    reopened=get_json('research/reopened.json')
    snaps=get_json('research/proofs.json')
    check(snaps['book']==rec['sha256'],'proof set')
    check(rec['sha256']==reopened['sha256'],'book identifier')
    check(list(rec['scenes'])==list(LINKS),'site order')
    out={}
    for k,(short,num,url,note) in LINKS.items():
        item=rec['scenes'][k]
        room=out[k]=get_json('plans/'+k+'.json')
        scene=room['meta']
        for section,content in scene.items():
            check(item[section]==content,k,section,'regenerate diagram')
        check(str(num) in scene['cameras'],k,num)
        check(len(item['walks'])==len(room['tracks']),k,'walks')
        check((ROOT/'research'/(k+'.md')).is_file(),k,'site evidence')
        check(hashlib.sha256((ROOT/item['source']).read_bytes()).hexdigest()==scene['module_sha256'],k,'model drift')
        check(len(room['plans'])==(2 if k=='L10'else 1),k,'levels')
        for p in room['plans']:
            p['image']=png(p['path'],(p['width'],p['height']))
        def validate(x,y,z,*_):
            level=min(room['plans'],key=lambda p:abs(p['z']+1.59-z))
            u,v=(x-level['left'])*level['ppm'],(level['top']-y)*level['ppm']
            check(0<=u<=level['width'] and 0<=v<=level['height'],k,'outside plan',x,y,z)
        for c in scene['cameras'].values():validate(*c['eye'])
        n=0
        for t,w in zip(room['tracks'],item['walks']):
            check(t['first']==n+1==w['first'] and t['last']==w['last'],k,'cut')
            check(t['length']==w['length_m'] and len(t['keys'])==w['frames'],k,'duration')
            check(t['name']==w['name'],k,'walk name')
            for idx in [0,-1]:check(math.dist(t['keys'][idx][:3],w['eye_nodes'][idx])<.0001,k,'path endpoint')
            n=t['last']
            for q in t['keys']:
                check(len(q)==4 and all(map(math.isfinite,q)),k,'frame')
                validate(*q)
        check(n==reopened['scenes'][k]['frame_end'],k,'frame count')
        gallery={}
        for code,d in snaps['proofs'].items():
            if not code.startswith(k+'_'):continue
            ident=code.split('_')[1]
            check(ident in scene['cameras'],k,ident)
            check(hashlib.sha256((ROOT/d['path']).read_bytes()).hexdigest()==d['sha256'],k,d['path'])
            gallery[ident]=png(d['path'])
        check(str(num) in gallery,k,num,'no opener')
        room.update(short=short,gallery=gallery,imageAt=num,note=note,link=url)
        print(k,len(scene['cameras']),'cameras',n,'frames',len(gallery),'previews')
    return out

class Local(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:
            check(attrs['id'] not in self.ids,attrs['id'])
            self.ids.add(attrs['id'])
        for field in ('href','src'):
            if field in attrs:check((ROOT/attrs[field]).is_file(),tag,attrs[field])

def publish(validate=False):
    page=(ROOT/'reader_template.html').read_text('utf-8')
    check(page.count('__DATA__')==1,'missing data field')
    parser=Local()
    parser.feed(page)
    for ident in re.findall(r"el\('(\w+)'\)",page):
        check(ident in parser.ids,'missing element',ident)
    book=extract()
    data=json.dumps(book,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('</','<\\/')
    output=page.replace('__DATA__',data).encode('utf-8')
    if validate:
        check(output==WEB.read_bytes(),'regenerate the guide')
        print('Verified',len(output),'bytes')
    else:
        WEB.write_bytes(output)
        print('Wrote',len(output),'bytes')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    publish(parser.parse_args().check)

