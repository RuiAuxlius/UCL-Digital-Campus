"""Local source copy and checksum verification. No publication or network access."""
from pathlib import Path
import hashlib,json,sys,zipfile,os
D=Path(__file__).resolve().parents[1];R=D.parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sources():
    keep=set()
    def add(base,pattern='*'):
        for p in base.glob(pattern):
            if p.is_file() and not p.name.startswith('.') and not any(part=='__pycache__' for part in p.parts) and p.suffix not in ('.pyc','.blend1','.tmp','.mp4','.zip'):keep.add(p)
    for k in ('04_Scripts','08_Textures','02_GIS','01_Research'):add(R/k)
    for k in ['BUILDING_REGISTRY.json','ASSET_REGISTRY.json']:add(R/'00_Project_Management',k)
    for tag in ['UCL_009','UCL_010','UCL_East_001']:
        add(R/'10_Master_Scenes',tag+'.blend');add(D/'logs',tag+'*.json')
    for k in ('After_Rain.audio.json','After_Rain.wav'):add(R/'13_Animation',k)
    add(D,'Fieldbook.html');add(D/'tests','Passage_sound.json');add(D/'tests','X2.blend');add(D/'logs','X2.json')
    for k in ('*.py','*.md','*.sh','*.json'):add(D,k)
    for k in ('tools','coverage','geo','player','11_Lighting','12_Cameras','east','east/viewer'):
        add(D/k)
    for k in ('player/checks','east/viewer/checks'):add(D/k)
    for k in ['renders.jsonl','movie.json','East_movie.json','decoded.log','East_decoded.log','116_movie.json','116_decoded.log','116_alignment.json','media.json','UI_checks.json','restore.json','UCL_010_walk.log','UCL_East_001_walk.log']:add(D/'logs',k)
    for k in ['X2_42.png','UCL_010_51.png']:add(D/'images',k)
    add(D/'reference','hub_sources.txt')
    add(D/'journey','*.json')
    for k in ('*.txt','*.png'):add(D/'Explore',k)
    return sorted(keep)
def pack():
    paths=sources();target=D/'Inside_Bloomsbury_Source.zip';tmp=target.with_suffix('.writing')
    sha_list={str(p.relative_to(R)):sha(p) for p in paths}
    assert len(sha_list)==len(paths)
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for p in paths:
            z.write(p,'PROJECT_UCL/'+str(p.relative_to(R)),compress_type=zipfile.ZIP_STORED if p.suffix in ('.blend','.jpg','.png','.hdr') else zipfile.ZIP_DEFLATED)
        z.writestr('PROJECT_UCL/VERIFY.txt',''.join(f'{h}  {n}\n' for n,h in sha_list.items()))
        z.writestr('PROJECT_UCL/README.md',(D/'SOURCE.md').read_text().replace('](../10_Master_Scenes/','](10_Master_Scenes/').replace('](README.md)','](19_Campus/README.md)'))
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        for n,h in sha_list.items():
            with z.open('PROJECT_UCL/'+n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,n
    tmp.replace(target)
    print('Verified',len(sha_list),'files',target.stat().st_size,sha(target),flush=True)
    (D/'SOURCE_SHA256.txt').write_text(sha(target)+'  '+target.name+'\n')
if __name__=='__main__':pack()
