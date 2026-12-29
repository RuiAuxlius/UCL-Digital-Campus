"""Create the single-file component catalogue. No renderer or browser required.
Images are axonometric studies rasterised from each verified GLB by axon.py.
"""
from pathlib import Path
import base64,io,hashlib,json,sys,os,argparse,time
from axon import HERE,OUT,renderer,Diagram
from PIL import Image
CODES={
 'B01':('威尔金斯柱廊与穹顶','科林斯柱头、花叶饰、台阶、纪念牌、九幅织物与灯亭。主立面与后方室内分档。','B02 B04 B05'),
 'B02':('主庭与南北两翼','庭院铺地、南北翼、斯莱德美院和回廊外围。主柱廊、树冠和门房可分别叠加。','B01 B03 B04'),
 'B03':('主庭花园与树冠','梓树、银杏、树池和庭院种植。树木由重复网格构成，实例展开后面数会显著增加。','B02'),
 'B04':('高尔街门房与教学翼','铁门、门房南亭钟面与罗马数字、西北翼、查德威克楼和安德鲁·赫胥黎楼。','B02 B17'),
 'B05':('主图书馆与回廊','唐纳森阅览室、弗拉克斯曼、杰里米·边沁厅、花园厅和研究生中心。外墙与相邻门廊见 B01、B02。','B01 B02 B06'),
 'B06':('下层餐厅、露台与日本庭园','从餐厅廊下到室外台阶、纪念碑与种植带。花园边缘的门窗与相邻建筑共同围合。','B02 B05 B07'),
 'B07':('学生中心','入口中庭、自习楼层、学生服务与边沁 Auto-icon 的陈列位置。','B06 B13 B14'),
 'B08':('科学图书馆与两座博物馆','科学图书馆、皮特里博物馆、格兰特博物馆及马莱特街局部。相邻外壳见 B16。','B16 B18'),
 'B09':('教育学院与考古图书馆','Newsam 学习空间、IOE 餐厅、考古学院与 Gordon Square 一侧入口。','B21 B23'),
 'B10':('十字楼','Waterhouse 红砖立面、入口与 Cruciform Hub。','B04 B17 B23'),
 'B11':('学生会、酒吧与数学系','Lewis’s 的 Huntley 和 111A、111B、111C 楼上三间。另有 25 Gordon Street 的 Phineas、Gordon’s、咨询、志愿服务与数学教学空间。两个地址沿街分开。','B12 B14 B17'),
 'B12':('物理系与凯瑟琳·朗斯代尔楼','物理楼、Massey 讲堂、Housman Room、地球科学教室与楼间通道。','B02 B11 B14'),
 'B13':('布卢姆斯伯里剧院与健身房','497 座剧场、全开乐池与 13 套乐器、舞台塔楼与通风屋面、咖啡厅、黑匣子剧场及 TeamUCL Gym。乐器摆位为演出设想。','B07 B14'),
 'B14':('巴特利特与斯拉夫东欧研究院','22 Gordon Street、Central House、SSEES 及街面。','B11 B12 B15'),
 'B15':('恩兹利街沿线','Bentham House、Drayton House、Gordon House 与 Christopher Ingold Building。','B14 B23'),
 'B16':('工程与医学教学区','工程、医学、Foster Court、校园腹地及南门。','B08 B18'),
 'B17':('高尔街与尤斯顿广场','高尔街立面、教学楼街角和 Euston Square 入口。','B04 B10 B23'),
 'B18':('托灵顿广场','Chenies Mews、Torrington Place 与 Tottenham Court Road 局部。','B08 B16 B23'),
 'B19':('菲茨罗维亚','Ramsay、Sainsbury Wellcome、Astor 与 Charlotte Street。','B18 B23'),
 'B20':('女王广场、儿童健康与药学院','Queen Square 的围合院落、Guilford Street 和 School of Pharmacy。','L01 L02'),
 'B21':('伦敦广场与研究机构','Gordon、Woburn、Russell 三座花园广场，周围教堂、学院和图书馆。','B09 B22 B23'),
 'B22':('大英博物馆','大庭院、圆形阅览室、南北门、玻璃网壳和古典柱廊。','B21 B23 L01'),
 'B23':('街道与天际线','布卢姆斯伯里的人行道、路网与周边环境。较远的街区屋顶和外窗独立分档。','L01 L02 L03'),
 'B24':('市政树木','Camden 公共树木与沿街落叶。单独装入大量实例时，浏览器的绘制负担会显著增加。','B23 L01'),
 'B25':('街头车辆','伦敦街面车辆的初始静态姿态。','B17 B23'),
 'E01':('奥林匹克公园与水道','Waterworks River、Thornton Bridge、Iron Bridge、轨道和 Stratford 周边体量。','E02 E03'),
 'E02':('马什盖特','中庭、地球艺术装置、East Library、餐厅、教室和露台。地球表面重烘自 NASA 与 NOAA 资料。','E01 E03'),
 'E03':('One Pool Street','中庭、Urban Room、学习中心、社区影院、工作室与住宅示例楼层。','E01 E02'),
 'L01':('伦敦地形与道路','外围地形、路面、水系和公园地表。中央保留了校园场地的嵌入区。','L02 B23'),
 'L02':('街区屋顶与外墙','由建筑轮廓和高程资料约束的周边体块。窗洞、门窗与细部另存。','L01 L03 L04'),
 'L03':('近区门窗','靠近 UCL 的外立面构件。单独查看会见到悬空窗列，叠加 L02 后与建筑贴合。','L01 L02'),
 'L04':('中景窗列','外围街区的中景开间和窗框实例。需要屋顶与外墙作为背景。','L01 L02'),
 'L05':('远景窗列 A','本地 X 轴负向一侧的远景窗列。坐标沿主楼轴线旋转，不能直接按正西解释。','L01 L02'),
 'L06':('远景窗列 B','本地 X 轴正向一侧的远景窗列。与 L05 合看可覆盖最远一圈。','L01 L02')
}
VIEWS={'B01':(.48,.38,1.),'B06':(-.51,.75,1.),'B11':(-.84,.44,-.77),'B12':(-.58,.56,-1.),
 'B07':(.43,.44,-1.),'B10':(.43,.46,-1.),'B13':(-.49,.46,-1.),
 'B15':(-.6,.54,-1.),'B22':(-.7,.56,.59),'E01':(.2,1.,1.),'L01':(.17,1.36,.5),'L02':(.2,.97,.6),
 'L03':(.37,.97,.61),'L04':(.3,.97,.61),'L05':(.27,1.1,.5),'L06':(.27,1.1,.5)}
def fallback(c):
    return (c,'详见组件路径。','')
def sketch(lib,path,entry):
    code=entry['part'].split('_')[0]
    diagram=Diagram(lib,1640,1160)
    stats=diagram.read(path,entry['view'])
    assert stats['sha256']==entry['sha256'] and diagram.tris==entry['placedTriangles']
    pic=diagram.picture()
    # Trim the unused margin in the projected bounding box while keeping the
    # same plate ratio. No external scene, background or generated artwork.
    import numpy as np
    used=np.any(diagram.z>-1.e9,axis=0)
    rows,cols=np.where(used)
    if not len(rows):raise ValueError('Blank study plate '+code)
    x0,x1=cols.min(),cols.max();y0,y1=rows.min(),rows.max()
    margin=30
    box=(max(0,x0-margin),max(0,y0-margin),min(diagram.w,x1+margin+1),min(diagram.h,y1+margin+1))
    pic=diagram.picture(1).crop(box);pic.thumbnail((930,675),Image.Resampling.LANCZOS)
    stream=io.BytesIO();pic.save(stream,'WEBP',quality=91,method=5)
    return 'data:image/webp;base64,'+base64.b64encode(stream.getvalue()).decode('ascii')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,default=OUT)
    p.add_argument('--refresh',action='store_true')
    a=p.parse_args();folder=a.directory;page=folder/'index.html'
    manifest=json.loads((folder/'index.json').read_text())
    certificates={q['file']:q for q in json.loads((folder/'khronos.json').read_text())}
    old={};suffix='<script id="assets" type="application/json">'
    if page.exists() and not a.refresh:
        oldstate=json.loads(page.read_text().split(suffix,1)[1].split('</script>',1)[0])
        for q in oldstate['parts']:
            # Earlier catalogues used fixed orientations and no view field.
            prior=VIEWS.get(q['id'],(.65,.62,1.)) if q['id'] not in ('B07','B10','B13') else (.65,.62,1.)
            old[q['sha256'],tuple(q.get('view',prior))]=q['image']
    lib=renderer();start=time.monotonic()
    for row in manifest['parts']:
        code=row['part'].split('_')[0]
        row['id']=code;row['cn'],row['note'],related=CODES.get(code,fallback(code))
        row['related']=related.split()
        cert=certificates[row['file']]
        assert cert['sha256']==row['sha256'] and not cert['numErrors'] and not cert['numWarnings'] and not cert['truncated']
        row['validator']=cert['version']
        row['view']=VIEWS.get(code,(.65,.62,1.))
        row['image']=old.get((row['sha256'],row['view'])) or sketch(lib,folder/row['file'],row)
        print('%.1fs'% (time.monotonic()-start),code,row['cn'],flush=True)
    body=json.dumps(manifest,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    template=(HERE/'catalogue.html').read_text()
    result=template.replace('___EXCHANGE_DATA___',body)
    assert '___EXCHANGE_DATA___' not in result
    temp=page.with_name(page.name+'.partial')
    temp.write_text(result,encoding='utf-8');temp.replace(page)
    print('Saved',page,len(result))
if __name__=='__main__':main()

