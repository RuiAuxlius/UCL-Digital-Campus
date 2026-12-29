"""Lay the untouched Commons file alongside the corresponding Cycles plate.
The landmark positions are read from the original camera fit. Images are
linked, not resampled or baked into materials.
"""
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
camera=json.loads((D/'survey/portico.json').read_text())['views']['April']
chapters=[('广场全景',675,506,1),('穹顶与山墙',725,205,2.45),('檐口与柱头',491,339,4.2),('侧翼与窗头',194,511,3.8),('纪念墙与台阶',736,713,2.3),('校庆标志',720,821,2.9)]
editions=[
 dict(title="四月光照研究   /   初版",src="../proofs/StageB_293_April.png",notes=[
 '看十根柱子的轴线。再看台阶和旗子，两边的人群、风和天气各不相同。',
 '两侧山墙坡度接近，灯笼顶端和檐口有少量偏差。天空和石材的明暗反差仍有差距。',
 '立柱上方能看到水平排列的小圆花饰。观察柱头卷涡、檐下阴影和横幅的间隔。',
 '留意三扇竖窗上方的挑檐和天际线。初版屋顶是一排规整玻璃，原建筑的铜件更丰富。',
 '纪念墙连接两侧平台。石灰岩的水平分层和立缝在初版显得过淡，牌匾也较难辨认。',
 '标志位于最下层台阶前方。初版中央方块和穹顶标记的明暗与照片相反。'])]
for e in editions:
 assert len(e['notes'])==len(chapters)
 assert (D/'research'/e['src']).exists()
assert len(camera['landmarks'])==32 and camera['median_px']==3.98 and camera['rms_px']==9.94
page=(D/'tools/comparison.html').read_text().replace('__DATA__',json.dumps(dict(chapters=chapters,points=camera['landmarks'],editions=editions),ensure_ascii=False)).replace('__CURRENT__',editions[0]['src'])
if (D/'London.html').exists():page=page.replace('../atlas/index.html','../London.html',1)
(D/'research/Wilkins.html').write_text(page)
print(len(page),len(editions))

