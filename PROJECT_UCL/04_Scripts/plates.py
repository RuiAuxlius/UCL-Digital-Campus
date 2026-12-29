"""Finish selected stills directly from the exported building meshes and real camera matrices."""
from pathlib import Path
import subprocess,time,sys,os,json
from PIL import Image
D=Path(__file__).resolve().parent;R=D.parent
W=['After_Rain','Summer','Autumn','Blue_Hour','Night','Overcast','Drizzle','Winter','Snow']
PLATES=[(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,2),(9,3),(10,0),(11,0),(12,4),(13,0),(14,0),(15,0),(16,1),(17,5),(18,2),(19,1),(20,0),(21,0),(22,1),(23,2),(24,5),(25,5),(26,0),(2,8),(3,6),(9,7),(14,3)]
def execute(cameras,cache,dst,w,quality):
    import shutil
    entries={}
    def render(ids,preset,path):
        t=time.monotonic()
        subprocess.run([sys.executable,str(D/'motion.py'),str(cache),str(path),'-width',str(w),'-start',str(min(ids)),'-end',str(max(ids)),'-weather',str(preset),'-shadow',str(quality),'--overwrite'],check=True)
        sec=time.monotonic()-t
        with (R/'00_Project_Management/RENDER_LOG.md').open('a') as f:f.write(f'| {path.stem} {min(ids)}–{max(ids)} · {W[preset]} | Blender mesh / Metal | {w}×{w*9//16} | raster | {sec:.2f} s | {dst.name} |\n')
    dst.mkdir(parents=True,exist_ok=True)
    progress=dst/'Plates.json'
    if progress.exists():entries=json.loads(progress.read_text())
    for k in range(9):
        ids=[i for i,p in cameras if p==k]
        pending=[i for i in ids if not (dst/f'CAM_{i:02}_{W[k]}.png').exists()]
        if not pending:continue
        if len(pending)>2 and max(pending)-min(pending)+1<=len(pending)*1.8:
            tmp=cache/(W[k]+'.png')
            render(pending,k,tmp)
            for i in pending:os.replace(cache/(W[k]+f'_{i:04}.png'),dst/f'CAM_{i:02}_{W[k]}.png')
        else:
            for i in pending:render([i],k,dst/f'CAM_{i:02}_{W[k]}.png')
        for i in ids:
            path=dst/f'CAM_{i:02}_{W[k]}.png'
            with Image.open(path) as im:
                assert im.size==(w,w*9//16)
                im.verify()
            entries[path.name]={'camera':i,'weather':W[k],'width':w,'height':w*9//16,'renderer':'Metal • UCL physical mesh pass','shadow':quality}
        progress.write_text(json.dumps(entries,indent=2))
if __name__=='__main__':
    ver=sys.argv[1];cache=R/'16_QA'/('plates'+ver)
    execute(PLATES,cache,R/'15_Final_Renders'/'Campus_4K',3840,4096)
    from proofs import sheet
    files=sorted((R/'15_Final_Renders/Campus_4K').glob('*.png'))
    sheet(files,R/'16_QA/4K_Contact.jpg',368,4)
