"""Assemble a relocatable, offline Blender source set. No third-party photos or build caches."""
from pathlib import Path
from hashlib import file_digest
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
archive=root/'18_Backups/UCL_008_Source.zip'
def inputs():
    for p in sorted(root.iterdir()):
        if not p.is_dir() or not p.name[:2].isdigit(): continue
        i=int(p.name[:2])
        if i<13 and i!=3:
            for f in sorted(p.rglob('*')):
                if f.is_symlink() or not f.is_file():continue
                if any(a in ('__pycache__','QA') or a.startswith('.') for a in f.relative_to(root).parts):continue
                yield f
    for n in ['README.md','SOURCE_README.md','03_References/photos.txt','17_Exports/Walkable/使用说明.md','02_GIS/QA/Viewer_007.json','13_Animation/After_Rain.audio.json']:
        yield root/n
    for pattern in ['Master_Audit*.json','*4K.json','Flag_008.json','route_UCL_008*','UCL_Bloomsbury_Extended*.json','UCL_Bloomsbury_Extended.md']:
        yield from sorted((root/'16_QA').glob(pattern))
def create():
    tmp=archive.with_suffix('.tmp')
    files=list(inputs())
    sums=[]
    with ZipFile(tmp,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
        for k in sorted(root.glob('[0-9][0-9]_*')):
            if k.is_dir():z.mkdir('PROJECT_UCL/'+k.name+'/')
        for p in files:
            rel=p.relative_to(root).as_posix()
            with p.open('rb') as f: sums.append(file_digest(f,'sha256').hexdigest()+'  '+rel)
            z.write(p,'PROJECT_UCL/'+rel,compress_type=ZIP_STORED if p.suffix in ['.blend','.jpg','.png'] else ZIP_DEFLATED)
        z.writestr('PROJECT_UCL/SOURCE_SHA256SUMS.txt','\n'.join(sums)+'\n')
    with ZipFile(tmp) as z:
        assert z.testzip() is None
        for row in sums:
            digest,name=row.split('  ',1)
            with z.open('PROJECT_UCL/'+name) as f: assert file_digest(f,'sha256').hexdigest()==digest, name
    tmp.replace(archive)
    print('Verified',len(files),'inputs, archive bytes',archive.stat().st_size)
if __name__=='__main__':create()
