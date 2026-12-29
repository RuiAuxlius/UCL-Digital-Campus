"""Build the offline atlas from static plate, guide and geography payloads."""
from collect import D, R, L, C, S, read, save, sha
from plate import PALETTES
from pathlib import Path
import argparse,json,base64,io
from PIL import Image

def levels(root):
    src=L/'research/peacegarden_guide.html'
    if not src.exists():return {}
    docs=json.JSONDecoder().raw_decode(src.read_text().split('const sites=',1)[1])[0]
    def grad(a,b,n):
        return [round(i+(j-i)*u/(n-1))for u in range(n)for i,j in zip(bytes.fromhex(a),bytes.fromhex(b))]
    # Geometry sections are orthographic outputs from peacegarden_sections.c.
    # Keep their 32 material IDs and align the legend with the night palette.
    lut=list(bytes.fromhex('203139233942'))+grad('345360','7c979a',11)+grad('41838b','7fbfc3',5)+grad('316153','699a72',6)+grad('759995','d3d8c6',8)
    def night(url):
        im=Image.open(io.BytesIO(base64.b64decode(url.split(',')[1])))
        assert im.mode=='P'
        im.putpalette(lut)
        out=io.BytesIO();im.save(out,format='PNG',transparency=0,compress_level=4)
        return 'data:image/png;base64,'+base64.b64encode(out.getvalue()).decode('ascii')
    return {k:dict(bounds=v['bounds'],name=v['tab'],levels=[[name,z,night(img)]for name,z,img in v['levels']])for k,v in docs.items()}
def build(root):
    register=read(root/'register.json')
    atlas=read(root/'geometry.json')
    plates=read(root/'plates.json')
    model=read(R/'17_Exports'/'London'/'index.json')
    available={q['part'].split('_')[0] for q in model['parts'] if (R/'17_Exports'/'London'/q['file']).exists()}
    groups=sorted({q['part']for q in register['sites'] if q['part'] in available})
    payload=dict(**register,sections=levels(root),cs=[C,S],plates=plates,groups=groups,palette=PALETTES[0],geometry=atlas)
    compact=json.dumps(payload,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    template=(D/'template.html').read_text()
    page=template.replace('@@DATABASE@@',compact)
    (root/'index.html').write_text(page,encoding='utf-8')
    print(len(page),register['summary']['scene'],'indexed',len(groups),'model groups',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=D)
    build(parser.parse_args().out)
