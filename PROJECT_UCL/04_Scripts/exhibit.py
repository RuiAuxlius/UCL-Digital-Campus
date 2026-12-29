"""Build the local exhibition. Renders stay unmodified. Thumbnails are for browsing only."""
from pathlib import Path
from html import escape
from PIL import Image
import re,json
R=Path(__file__).resolve().parents[1];F=R/'15_Final_Renders';G=F/'Campus_4K';T=R/'14_Preview_Renders/Index';T.mkdir(exist_ok=True)
def src(p):return str(p.relative_to(R))
def thumb(p,width=1000):
    dst=T/(p.stem+'.jpg')
    if not dst.exists() or dst.stat().st_mtime<p.stat().st_mtime:
        im=Image.open(p);im.thumbnail((width,width),Image.Resampling.LANCZOS);im.convert('RGB').save(dst,quality=91,optimize=True)
    return src(dst)
table=json.loads((R/'12_Cameras/Camera_Book.json').read_text())
names={int(x['name'][4:6]):x['name'].split(' · ')[-1] for x in table}
weather={'After_Rain':'雨后','Autumn':'金秋','Summer':'夏日','Blue_Hour':'蓝调时刻','Night':'夜景','Snow':'降雪','Drizzle':'微雨','Winter':'冬晨','Overcast':'阴天'}
pics=[]
for p in sorted(G.glob('*.png')):
    _,no,k=p.stem.split('_',2)
    name=names[int(no)]
    cat=('detail' if int(no) in [4,6,17,22,24,29,30] else 'wide' if int(no) in [10,13,20,32] else 'south' if int(no) in [21,25,26,31] else 'quad')
    pics.append({'src':src(p),'low':thumb(p),'cap':name,'cam':no,'state':weather[k],'cat':cat,'w':k})
for p,j in [(F/'UCL_004_CAM02.png',2),(F/'UCL_005_CAM04.png',4)]:
    pics.insert(j//2-1,dict(src=src(p),low=thumb(p,1800),cap=names[j],cam=f'{j:02}',state='Cycles  ·  雨后',cat='cycles',w='After_Rain'))
def first(stem):return next(x for x in pics if Path(x['src']).stem==stem)
def picture(stem):
    x=first(stem)
    return f'<a class="photo" href="{x["src"]}" target="_blank"><img alt="{x["cap"]}" src="{x["low"]}"></a>'
refs=[('002','CAM_22_Summer','正面柱列','对齐十根正面柱和九幅挂旗，检查三角山花、柱头和穹顶的相对高度。穹顶露出的多少随相机位置而变，旗面细图为重新绘制。'),('007','CAM_23_Autumn','从树荫看向南侧台阶','对照折返踏步、抬高的柱廊基座和树池位置。实景是绿叶期，模型采用金秋光线。树池石边和树冠的形状仍有差别。'),('011','CAM_29_Summer','纪念墙与 UCL 200','观察字标厚度、墙身分缝、台阶端部及栏杆。字标是独立立体轮廓，墙面文字可编辑。金属光泽和刻字字距为近似。'),('014','CAM_24_Overcast','观象亭与室外座席','对照铜顶、檐带、开窗、弯曲椅背和桌脚。模型用了关闭的玻璃服务窗，实景则为营业状态。人物和桌椅布置没有一一复刻。')]
def comparisons():
    out=[]
    for j,(ref,shot,ttl,cap) in enumerate(refs,1):
        p=R/'03_References'/(ref+'-1024x683.jpg')
        out.append(f'<article><h3><small>{j:02}</small> {ttl}</h3><div class="twins"><figure><a href="{src(p)}"><img loading="lazy" alt="实景 {ref}" src="{src(p)}"></a><figcaption>实景 &nbsp; / &nbsp; Neilcott · {ref}</figcaption></figure><figure>{picture(shot)}<figcaption>三维重建 &nbsp; / &nbsp; {shot.replace("_"," ")}</figcaption></figure></div><p>{cap}</p></article>')
    return ''.join(out)
def tech():
    out=[]
    for k,n,t in [('Clay','体量与层级','移除庭院乔木与外围楼群后，检查主楼、两翼和入口的空间关系。'),('Wireframe','柱头与凹槽布线','Cycles Wireframe 显示求值后的三角网格，细密处在降噪后会合并。'),('Materials','十二组真实材质节点','从上至下、每行从左到右分别为石灰岩、饰面石、台阶、铺板，红砖、伦敦砖、铅皮、青铜，铁、玻璃、树皮、草地。')]:
        p=F/'Technical'/(k+'.png')
        if p.exists():out.append(f'<figure><a href="{src(p)}"><img alt="{n}" src="{thumb(p)}"></a><h3>{n}</h3><p>{t}</p></figure>')
    return ''.join(out)
def films():
    return ''.join(f'<button data-film="{name}" data-poster="{first(poster)["low"]}" class="switch"><i>0{j}</i> {label}<span>{d}</span></button>' for j,(name,poster,label,d) in enumerate([('03_After_Rain_4K','UCL_005_CAM04','After Rain · 配乐短片','01:00'),('01_Main_Quad_4K','UCL_004_CAM02','正门至柱廊 · 主漫游','01:52'),('02_South_Gate_4K','CAM_25_After_Rain','南门至 Torrington Place','02:40')],1))
html=(R/'04_Scripts/exhibit_template.html').read_text()
for tag,repl in [('POSTER',first('UCL_004_CAM02')['low']),('MOVIES',films()),('PHOTOS',json.dumps(pics,ensure_ascii=False)),('COMPARE',comparisons()),('TECH',tech()),('COUNT',str(len(pics))),('MAPPIC',first('CAM_13_After_Rain')['low'])]:html=html.replace('@@'+tag+'@@',repl)
(R/'Start.html').write_text(html)
print('Start.html',len(pics),'4K images,',len(refs),'comparisons')
