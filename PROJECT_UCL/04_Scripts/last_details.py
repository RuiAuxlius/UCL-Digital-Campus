"""Final 008 studies. Camera order comes from the named 12-view detail cache."""
from pathlib import Path
import shutil,sys,subprocess,json,time
from PIL import Image
D=Path(__file__).resolve().parent;R=D.parent;Q=R/'16_QA';G=R/'15_Final_Renders/Campus_4K'
for j,n in [(1,22),(3,29)]:
    f=G/f'CAM_{n}_Summer.png';temp=Q/f'New_{n}.png';backup=Q/f'Earlier_{n}.png'
    if not backup.exists():shutil.copy2(f,backup)
    start=time.time()
    subprocess.run([sys.executable,str(D/'motion.py'),str(Q/'cache008'),str(temp),'-width','3840','-start',str(j),'-end',str(j),'-weather','1','--overwrite'],check=True)
    im=Image.open(temp);assert im.size==(3840,2160);im.verify();temp.replace(f)
    with (R/'00_Project_Management/RENDER_LOG.md').open('a') as out:out.write(f'| CAM {n} summer | 008 / Metal | 3840×2160 | raster | {time.time()-start:.1f} s | Campus_4K |\n')
index=G/'Plates.json';data=json.loads(index.read_text())
for name,item in data.items():
    cam=item['camera']
    item['source']='UCL_008.blend' if cam in [22,29] else 'UCL_007.blend' if cam in [13,30,31,32] or name in ['CAM_25_After_Rain.png','CAM_26_Overcast.png'] else 'UCL_006.blend'
    if cam in (13,32):item['renderer']='Metal orthographic • survey_pass.py'
index.write_text(json.dumps(data,indent=2,ensure_ascii=False))
