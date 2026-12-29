"""Keep each native app together with its required data and validate stored bytes."""
from pathlib import Path
import hashlib,json,zipfile
D=Path(__file__).resolve().parents[1]
dst=D/'UCL_Both_Campuses_Mac.zip';hashes={}
with zipfile.ZipFile(dst.with_suffix('.pending'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    for folder,manifest,label in [('Explore','player/checks/manifest.json','Bloomsbury'),('east','east/viewer/checks/manifest.json','Stratford')]:
        db=json.loads((D/manifest).read_text())
        for key in list(db['hashes'])+['开始探索.txt','校园位置图.png' if folder=='Explore' else '东校区位置图.png']:
            p=D/folder/key
            rel='UCL London/'+label+'/'+key;z.write(p,rel)
            with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
            hashes[rel]=digest
            if key in db['hashes']:assert digest==db['hashes'][key]
    z.writestr('UCL London/先读我.txt','''UCL  /  Bloomsbury + East

Apple Silicon Mac 版。请先解压，再从 Finder 打开相应文件夹中的应用。应用在本机编译并使用本地签名，无需联网。另行移动或拷贝其他机器后，macOS 可能会要求验证来源。请保留每个应用旁的 data 目录，两个目录不能混用。

Bloomsbury   UCL Inside.app   G 打开地图，V 播放短片。漫游路线中选择 116 从主门进入图书馆。
Stratford   UCL East.app   G 打开地图，V 走过 Thornton Bridge。

两校区使用独立坐标。图书馆与教室为选择性室内研究，东校区为外观模型。请勿用于现实导航。

地图要素 © OpenStreetMap contributors，https://www.openstreetmap.org/copyright，ODbL 1.0
天空和材质来自 Poly Haven，CC0。独立建筑可视化项目。''')
with zipfile.ZipFile(dst.with_suffix('.pending')) as z:
    for k,digest in hashes.items():
        with z.open(k) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
        if '/MacOS/' in k:assert z.getinfo(k).external_attr>>16&0o111
dst.with_suffix('.pending').replace(dst)
print('Mac •',len(hashes),'verified files',dst.stat().st_size)
