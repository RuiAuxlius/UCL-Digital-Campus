"""Make a self-contained guide directly from generated geometry, without bpy.

From 20_London, use ../../.venv/bin/python -B tools/peacegarden_guide.py.
Requires numpy, Shapely and Pillow plus clang for the optional section views.
The single-page guide and its plan data can subsequently be opened offline.
"""
import argparse,base64,ctypes as c,io,json,math,os,re,sys,subprocess
from pathlib import Path
D=Path(__file__).resolve().parents[1]
TEMP=D/'tests'
OUT=D/'research/peacegarden_guide.html'
HERE=Path(__file__).resolve()
sys.path[:0]=[str(HERE.parent),str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
os.environ['VECLIB_MAXIMUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
# Key, floor label, section reference level in local metres. IOE has a separate
# half-level on the exterior. Colonnade and SU intermediate floors are shown
# as stair-only where no corresponding interior was generated.
SITES=dict(
    garden=((14.6,23.3,49.5,56.45),[('庭园',.704)],1661),
    centre=((12.5,44.3,57.2,106.64),[('B2',-7.41),('B1',-3.72),('G',.045),('M',3.08),('1',7.22),('2',11.09),('3',14.95),('4',18.79)],901),
    science=((133.92,-48.5,169.5,-2.531),[('G',.33),('1',3.94),('2',7.54),('3',11.14),('4',14.77)],924),
    arch=((49.5,107.35,82.78,166.59),[('G',.50),('1',4.68),('2',8.),('3',11.32),('4',14.64),('5',17.96)],953),
    ioe=((286.74,153.96,426.35,253.67),[('3',.076),('半层',2.0),('4',3.91),('5',7.70)],972),
    gordon=((-91.63,69.47,-60.09,99.66),[('G',.081),('1',3.65),('2',7.219),('3',10.788)],507),
    lewis=((-115.72,-77.55,-78.47,-39.71),[('B1',-3.416),('G',.084),('1',4.267)],1501))
def collect(key):
    import peacegarden_probe as p
    api=p.api;pg=p.pg;sc=p.sc;learn=p.learn
    if key=='garden':
        p.build();p.get_legacy()
        cams={i:x for i,x in api.CAMERAS.items() if 1660<=i<=1689 or i in (820,1617,1618)}
        walks={n:v for n,v in api.ROUTES.items() if n.startswith('Japanese Garden •')}
    elif key in ('centre','science','arch','ioe'):
        import ioe_arch as io
        learn.prepare()
        if key=='centre':
            pg.prepare()
            sc.library=lambda:None;sc.build()
        elif key=='science':
            sc.furniture();sc.library()
        elif key=='arch':
            io.ioe_build=lambda:None;io.build()
        elif key=='ioe':
            io.book_modules();io.ioe_build()
        learn.build(key)
        if key=='centre':
            pg.paved()
            api.CAMERAS[51].update(eye=(32.89,75.76,1.804),target=(34.58,67.487,1.995),lens=20)
        if key=='science':
            api.CAMERAS[56].update(eye=(154.978,-19.76,1.945),target=(156.273,-25.522,1.865),lens=22)
        if key=='ioe':
            api.CAMERAS[68].update(eye=(371.797,176.673,2.8),target=(364.,205.,9.58),lens=20)
        cams=api.CAMERAS;walks=api.ROUTES
    else:
        import unionlife as union,north_physics,north_hotel
        import north_klb
        api.begin([union]);api.finish()
        if key=='gordon':
            north_hotel.union(north_physics.P)
            north_hotel.pavement(north_physics.P,north_klb.porch)
        union.build('G' if key=='gordon' else 'L')
        cams=api.CAMERAS;walks=api.ROUTES
    def rounded(p):return [round(float(a),3) for a in p]
    def frame(v):
        eye,target=v['eye'],v['target']
        dx=target[0]-eye[0];dy=target[1]-eye[1];dz=target[2]-eye[2]
        return [v['name'],*rounded(eye),round(math.degrees(math.atan2(dx,dy)),2),round(v['lens'],2),round(math.degrees(math.atan2(dz,math.hypot(dx,dy))),2)]
    def path(name,points):
        import sightlines
        times,xyz,angs,total,stats=sightlines.camera(points)
        return {'name':name,'xyz':[rounded(q) for q in points],'metres':round(float(total),2),'frames':int(times[-1])}
    return dict(cams={str(i):frame(v) for i,v in sorted(cams.items())},walks=[path(n,v)for n,v in walks.items()])
def base64data(blob,mime):return 'data:'+mime+';base64,'+base64.b64encode(blob).decode('ascii')
def recolour():
    def interpolate(a,b,n):
        a=bytes.fromhex(a);b=bytes.fromhex(b)
        return [round(i+(j-i)*t/(n-1))for t in range(n) for i,j in zip(a,b)]
    return (list(bytes.fromhex('faf8f2f5f4ef'))+interpolate('eee9dd','9d9584',11)+
        interpolate('c5dbd7','608e92',5)+interpolate('d8dfb9','719075',6)+interpolate('a39e90','2a3339',8))
def plates(key):
    import numpy as np
    from PIL import Image
    import peacegarden_probe as p
    state=collect(key)
    bounds,levels,hero=SITES[key]
    x,y,X,Y=bounds
    width=X-x;height=Y-y
    ppm=min(34,1450/max(width,height)) if key!='ioe' else 15.34
    w,h=round(width*ppm),round(height*ppm)
    depth=np.full((len(levels),h,w),-1e4,'f4')
    image=np.zeros(depth.shape,'u1')
    lib=c.CDLL(str(TEMP/'peacegarden_sections.dylib'))
    A=c.c_void_p;I=c.c_int;F=c.c_float
    lib.section.argtypes=[I,A,A,I,I,F,F,F,F,F,F,A,A,I]
    lib.ink.argtypes=[I,I,A,A]
    lib.ink.restype=lib.section.restype=None
    vectors=[]
    for i,(_,base) in enumerate(levels):
        above=1.47
        if key=='garden':above=1.626
        if key=='ioe' and i==1:above=1.317
        below=1.36 if key=='arch' and i==0 else .534 if key!='garden' else .26
        vectors.append((base,base-below,base+above,ppm,x,Y,depth[i].ctypes.data,image[i].ctypes.data))
    greens={'pgChlor','pgApple','pgSap','pgSage','pgFern','pgHolly','pgBlue','pgBox','pgYew','pgBud',
            'pgJade','pgSeed','pgFlower','pgPink','pgPetal','pgPollen','pgBloom','pgSnow','pgAnther','pgLoam'}
    for label,mat,v,tri in p.grouped(float('inf')):
        a,b,lo=v.min(0);u,t,hi=v.max(0)
        if u<x or t<y or a>X or b>Y:continue
        kind=2 if mat in greens or mat.startswith('leaf') else int(mat in ('clearPane','glass','pgPanel','darkglass','wDaylight'))
        for spec in vectors:
            if hi<spec[1] or lo>spec[2]:continue
            lib.section(len(tri),v.ctypes.data,tri.ctypes.data,w,h,*spec,kind)
    layers=[]
    for i,(label,z) in enumerate(levels):
        lib.ink(w,h,depth[i].ctypes.data,image[i].ctypes.data)
        assert np.count_nonzero(image[i])>100
        plate=Image.new('P',(w,h));plate.putpalette(recolour());plate.frombytes(image[i].tobytes())
        b=io.BytesIO();plate.save(b,format='PNG',compress_level=9)
        (TEMP/f'peacegarden_section_{key}_{i}.png').write_bytes(b.getvalue())
        layers.append([label,z,base64data(b.getvalue(),'image/png')])
    state.update(bounds=bounds,hero=hero,levels=layers)
    result=TEMP/f'peacegarden_guide_{key}.json'
    result.write_text(json.dumps(state,ensure_ascii=False,separators=(',',':')))
    print(key,w,h,len(layers),'plates',len(state['cams']),'views',len(state['walks']),'walks',result.stat().st_size,'bytes',flush=True)
def newplates():
    subprocess.run(['clang','-std=c11','-Os','-dynamiclib',str(HERE.with_name('peacegarden_sections.c')),'-o',str(TEMP/'peacegarden_sections.dylib')],check=True)
    for site in SITES:
        subprocess.run([sys.executable,'-B',str(HERE),'--section',site],check=True)
SOURCES={
    'garden':('PeaceGarden',['UCL200 官方参观手册','景观设计方 Colour','公开双面照片和转录','UCL 公共艺术项目说明']),
    'centre':('Learn',['Nicholas Hare 建筑师图册','平面、剖面与区位关系','校方馆藏说明','Student Centre 服务总览']),
    'science':('Learn',['UCL 自助参观顺序','2017 年改造后的夹层照片','学科分层清单','研究生空间目录和照片']),
    'arch':('Learn',['入口照片','学院关于 A. G. Leventis Gallery 的介绍','AccessAble 场地说明与照片','早期单向通行图']),
    'ioe':('Learn',['IOE 到达说明','校方开业信息和照片','学生会场地页','官方导览逐字稿']),
    'gordon':('Union',['25 Gordon Street','Gordon’s Café','Phineas','学生会场地出租照片和说明']),
    'lewis':('Union',['Lewis Building','George Farha Café','The Huntley','Richard Mully’s Basement Bar'])}
EDITION={
'garden':dict(tab='日本庭园',title='Japanese Garden',where='Wilkins 南回廊与 Student Centre 之间',
  blurb='从短桥踏上屋顶花园。纪念碑的日文面朝向庭院，绕到伯纳德·卡茨楼一侧可见英文姓名。走上四级宽阶，或沿花坛左侧的缓坡上行，再回望穹顶。',
  limit='本页小样是春季试验，九月模型会收起樱花。主台阶和缓坡有公开资料支持。Student Centre 门前另设十级接梯，以协调旧版街面与夹层高差。东南角、树种和雕塑的曲面是照片拟合。',
  sample='同框拍下入口门槛、台阶、斜坡与餐厅转角。记录一块铺石的实测长宽。',
  floors=['桥、三组木座、纪念碑、高台和下行梯口。桥下机位以同一平面投影表示。'],
  fav=[1661,1665,1673,1683,1688,1676],routes=['沿缓坡去餐厅','绕纪念碑至 Garden Room','四级宽阶与樱花座椅','从高台往南回廊']),
'centre':dict(tab='学生中心',title='Student Centre',where='27–28 Gordon Street',
  blurb='G 层入口可以看到 Bentham 的玻璃展柜。越过阅读阶梯抵达 M 层，一侧通往庭园，另一侧沿中庭升到高层阅读区。',
  limit='楼层用途核对了学校资料。层高、桌椅数量和部分房间位置为拟合。Auto-Icon 按馆陈外观制作，未建人体内部。',
  sample='沿中庭栏板拍同一根柱子在相邻两层的位置，再记录展柜、入口和楼梯的相对关系。',
  floors=['静思室和地下通道。','B1.01 电脑与学习舱。','入口、展柜、服务区和阅读台阶。','庭园出口、夹层阅读与楼梯起点。','学生支持与福祉服务。','2.03、2.04、2.07 等不同学习区。','3.03 电脑区与咖啡服务。','社交学习与户外露台。'],
  fav=[900,901,902,907,908,915],routes=['地下空间与静思室','从 Gordon Street 穿往庭园','沿中庭登上高层','门厅与阅读阶梯','学生支持服务','2.04 电脑室','2.03 项目桌','2.07 北侧自习桌','3.03 电脑与自习','屋顶社交学习区','B1 平台到 B1.01']),
'science':dict(tab='科学图书馆',title='Science Library',where='DMS Watson · Malet Place',
  blurb='从 Malet Place 经过坡道和咨询台，可沿主楼梯上行。电脑区旁另有通往夹层的楼梯。四楼 Research Grid 由学习舱、会议桌和桁架围合。',
  limit='学科分层参考了校方目录。楼板开口、夹层与一楼的连接、书架间距按既有模型调整。地下库未进入。',
  sample='重点补拍电脑区、楼梯和夹层之间的连通关系，优先选择能同时看见上下两层的角度。',
  floors=['咨询台、电脑、玻璃学习舱与社交区。','夹层接梯和研究生学习区。','医学、解剖学及阅览区。','物理、化学、数学及小组学习。','Research Grid 和工程学书架。'],
  fav=[924,925,927,931,932,934],routes=['入口至 Research Grid','数学书库至阅览室','电脑区与夹层','学习舱与研究生区','一楼阅览区','医学与解剖学','De Morgan 与 Massey','研究生电脑区','研究生讨论室','Research Grid 围合座']),
'arch':dict(tab='考古学院',title='Institute of Archaeology',where='31–34 Gordon Square',
  blurb='沿长条平面向内走，入口层先经过 Leventis Gallery 的陶器柜，再到 G6 阶梯讲堂。另一条路线由入口转向楼梯，登至五楼的考古图书馆。',
  limit='G6 以倾斜地面拟合，讲台低于门厅。二楼只细作部分教学空间。一、三、四楼以外壳和楼梯为主。展品是类型示意。',
  sample='从讲台朝后排和侧面各取一张。图书馆优先记录 505、506、Kenyon Study Room 与主通道的交汇处。',
  floors=['门厅、Leventis Gallery 与 G6 讲堂。','楼梯和平台。相邻房间仅保留轮廓。','209 教学室和相邻楼梯。','楼梯和平台。相邻房间仅保留轮廓。','楼梯和平台。相邻房间仅保留轮廓。','阅览室、期刊、505、506、Kenyon Study Room 和安静区。'],
  fav=[940,943,944,946,954,959],routes=['沿楼梯到五楼图书馆','从 Gordon Square 至展廊与 G6','从后排到讲台','二楼至 209 教学室','图书馆入口至 505','从主通道到 506','前往 Kenyon 自习室','藏书区至可调书桌']),
'ioe':dict(tab='教育学院',title='IOE · Bedford Way',where='20 Bedford Way · Newsam Library · Thornhaugh Street',
  blurb='从 Bedford Way 进入的一侧是低位门厅，通往 Newsam 的一侧在 Level 4。由 Thornhaugh Street 穿过绿色餐亭，还可以从露台楼梯抵达 Institute Bar。',
  limit='平面聚焦公众可见空间。餐亭反映特定营业时期，半层用于表示广场高差。教学大楼的其他楼层没有逐间展开。',
  sample='用同一组立柱定位两侧入口和餐亭。请记录露台楼梯的转向、平台深度及 Newsam 天窗边界。',
  floors=['低位门厅、IOE Café 与 Newsam 下层电脑及期刊。','梯段与餐亭平台。半层是图示分段。','主入口、Newsam、Institute Bar 与露台。','Newsam 上层藏书和屋顶采光。'],
  fav=[960,963,969,972,973,978],routes=['20 Bedford Way 至 Newsam','Newsam 三层中庭','前往 IOE Café','从 Thornhaugh Street 去餐亭','餐亭至图书馆入口','通往露台的楼梯','吧台、备餐区和沙发','经游戏区到球桌','咨询台与教学资料','学习舱 A 至 G','儿童书角至小组学习室','教育资料与论文','电脑区至期刊书架','从 Bedford Way 至上层回廊']),
'gordon':dict(tab='学生会',title='Phineas & Gordon’s Café',where='Students’ Union UCL · 25 Gordon Street',
  blurb='咖啡馆在入口层，三楼才是 Phineas。上楼后沿红色吧台朝舞台移动，另一端是台球区。两层的柜台、饮品设备和座位都有独立几何。',
  limit='沿楼梯穿过的中间楼层以交通空间为主。平面没有展开四楼以上的其他院系。吧台设备、商品与墙画均为模型化表达。',
  sample='建议补拍舞台与吧台两端同框、体育活动区入口、底层咖啡馆货架到排队线的距离。',
  floors=['入口、学生会接待、The Hanger 与 Gordon’s Café。','通往上层的楼梯。','楼梯与转角平台。','Phineas 吧台、舞台、游戏区和体育休息区。'],
  fav=[504,1521,1524,508,1512,1516],routes=['咖啡馆排队与取餐','从舞台到体育休息区','入口至 The Hanger','学生会入口至咖啡馆','沿楼梯上三楼至 Phineas']),
'lewis':dict(tab='Lewis’s',title='The Huntley & Mully’s',where='Lewis’s Building · 134–136 Gower Street',
  blurb='George Farha Café、Huntley 和 Mully’s 分处同一组建筑。Huntley 的木吧台与楼上壁炉由转折梯相连。若在入口处下行，则到地下舞台。',
  limit='照片取自不同改造期，部分装饰按空间比例重新设计。机位仅用于查看本模型，不能说明现实门禁或营业状态。',
  sample='从卡座回看入口，补齐楼梯首尾和楼上壁炉旁转角，另拍地下舞台望向吧台的广角。',
  floors=['Richard Mully’s 的舞台与灯箱吧台。','入口、George Farha Café 与 The Huntley 的卡座和吧台。','Huntley 上层壁炉、皮沙发和侧室。'],
  fav=[1501,1502,515,1508,512,517],routes=['从卡座登上休息区','楼上桌区','卡座与吧台','前往咖啡及外带柜台','从 Gower Street 进入 Huntley','从 Gower Street 至地下舞台'])}

def previews(site,cams):
    # Include only local QA renders from matching physical cameras. Older
    # thumbnails with moved lenses are rejected. No live websites are loaded.
    prefix={'garden':'peacegarden_p','centre':'learn_c','science':'learn_s',
      'arch':'learn_a','ioe':'learn_i','gordon':'union_g','lewis':'union_g'}[site]
    selected={}
    for file in sorted(TEMP.glob(prefix+'[0-9]*.json')):
        stem=file.stem
        if not re.fullmatch(re.escape(prefix)+'[0-9]+',stem):continue
        proof=json.loads(file.read_text())
        for i,camera in proof.get('fixed',{}).items():
            image=TEMP/f'{stem}_{i}.jpg'
            if i not in cams or not image.exists() or image.stat().st_size<850:continue
            name,x,y,z,beta,lens,angle=cams[i]
            dx,dy,dz=[a-b for a,b in zip(camera['target'],camera['eye'])]
            theta=math.degrees(math.atan2(dx,dy));alpha=math.degrees(math.atan2(dz,math.hypot(dx,dy)))
            if (math.dist([x,y,z],camera['eye'])>.003 or abs(camera['lens']-lens)>.02
                    or abs(theta-beta)>.02 or abs(alpha-angle)>.02):continue
            selected[i]=(image,stem)
    return {i:[base64data(im.read_bytes(),'image/jpeg'),stem] for i,(im,stem) in selected.items()}
def compile_guide():
    state={site:json.loads((TEMP/f'peacegarden_guide_{site}.json').read_text())for site in SITES}
    all_ids=set()
    for key,data in state.items():
        entry=EDITION[key]
        if key=='arch':data['hero']=954
        if key=='gordon':data['hero']=504
        assert len(data['levels'])==len(entry['floors']) and len(data['walks'])==len(entry['routes']),key
        assert str(data['hero']) in data['cams']
        assert not set(data['cams'])&all_ids
        assert all(str(i) in data['cams'] for i in entry['fav'])
        all_ids.update(data['cams'])
        for i,r in enumerate(data['walks']):r['label']=entry['routes'][i]
        src,links=SOURCES[key];md=(D/'research'/(src+'.md')).read_text()
        urls=dict(re.findall(r'\[([^\]]+)\]\((https?://[^)]+)\)',md))
        data.update(entry)
        data['links']=[[title,urls[title]]for title in links]
        data['previews']=previews(key,data['cams'])
        print(key,len(data['cams']),'cameras',len(data['previews']),'matched proofs')
    payload=json.dumps(state,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    html=HERE.with_name('peacegarden_template.html').read_text()
    assert html.count('/*PLATES*/')==1
    OUT.write_text(html.replace('/*PLATES*/',payload))
    print(OUT.name,OUT.stat().st_size,'bytes')

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--section',choices=list(SITES));cli.add_argument('--cached',action='store_true')
    a=cli.parse_args()
    if a.section:plates(a.section)
    else:
        if not a.cached:newplates()
        compile_guide()
