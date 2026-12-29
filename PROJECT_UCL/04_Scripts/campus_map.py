#!/usr/bin/env python3
"""Offline bilingual campus atlas. Rebuild with python3 -B 04_Scripts/campus_map.py.
Reads named orthographic PNGs without cropping/resampling, the camera definitions,
the OSM snapshot and evaluated camera coordinates. No Blender or web server needed.
"""
from pathlib import Path
import ast, json, math, struct
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'15_Final_Renders'
PLATES=OUT/'Campus_4K'
GIS=ROOT/'02_GIS'
QA=ROOT/'16_QA'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def views():
    # Parse only literals. The production camera modules themselves import bpy.
    tree=ast.parse((ROOT/'04_Scripts/cameras.py').read_text())
    regular=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and x.targets[0].id=='CAMS')
    film=ast.parse((ROOT/'04_Scripts/film.py').read_text())
    extra=next(ast.literal_eval(x.args[0]) for x in ast.walk(film) if isinstance(x,ast.Call)
               and isinstance(x.func,ast.Name) and x.func.id=='enumerate' and len(x.args)==2 and ast.literal_eval(x.args[1])==29)
    cams={**dict(enumerate(regular,1)),**dict(enumerate(extra,29))}
    for key,expected in ((13,(0,-23,160)),(32,(55,-9,396))):
        assert cams[key][1]==expected and cams[key][2][:2]==expected[:2] and not cams[key][4]
    return cams

def png(name):
    path=PLATES/name
    with path.open('rb') as stream:
        header=stream.read(24)
    assert header[0:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:])==(3840,2160),path
    return 'Campus_4K/'+name

def pt(x,y,centre,width):
    return ((x-centre[0])/width+.5, .5-(y-centre[1])/width*16/9)

def inside(x,y,ring):
    return sum((b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))%2==1

def route(data,start,end,code,title):
    rows=data['frames'][start-1:end]
    assert len(rows)==end-start+1 and all(r['f']==i for i,r in enumerate(rows,start))
    xyz=[r['xyz'] for r in rows]
    assert max(math.dist(a,b) for a,b in zip(xyz,xyz[1:]))<.25
    length=sum(math.dist(a[:2],b[:2]) for a,b in zip(xyz,xyz[1:]))
    return dict(code=code,title=title,first=start,last=end,fps=data['fps'],
                length=round(length,1),path=[p[:2] for p in xyz])

# Anchors are inside the named OSM outlines. Their coordinates are points on the
# building or courtyard, not camera centres. Camera locations remain independent.
MAIN=[
 (680050665,0,15.50,'威尔金斯主楼','Wilkins Building',2,'雨后，从主庭院向东北眺望十柱门廊。',[17,22,12]),
 (847530485,-8.42,.82,'科林斯柱廊','The Portico',4,'仰望柱头与格状天花。返折台阶从中央纪念墙两侧登上平台。',[6,30,29]),
 (877709713,-31.2,14.1,'北回廊','North Cloisters',8,'从北侧树荫望向威尔金斯正立面。',[3]),
 (877709715,31.7,14.3,'南回廊','South Cloisters',15,'从南回廊前斜望柱廊与主楼交接处。',[23]),
 (50059489,-57.35,-20.77,'北翼 · 斯莱德美院','North Wing · Slade School',16,'北翼中央的弧形入口面向庭院。',[8]),
 (50059493,57.82,-20.66,'南翼','South Wing',18,'隔着庭院，南翼的弧形凸厅与北翼相对。',[23]),
 (4960709,-17.09,-24.06,'北观象亭','North Observatory',14,'圆形观象亭保留了分片金属穹顶。',[8]),
 (4960711,16.68,-23.83,'南观象亭','South Observatory',24,'沿咖啡座向南看，亭顶的接缝随弧面汇聚。',[18]),
 (50059498,-43.82,-57.13,'西北翼','North-West Wing',5,'从门廊回望高尔街，画面右方是西北翼。',[1]),
 (50059492,43.31,-56.72,'查德威克楼','Chadwick Building',1,'从高尔街朝校内看，入口右侧是查德威克楼。',[5]),
 (90021958,-5.73,-62.47,'北门房','North Front Lodge',1,'从街对面看向校门，北门房位于入口左侧。',[5]),
 (90021966,5.01,-62.81,'南门房','South Front Lodge',5,'从台阶上回望校门，南门房位于入口左侧。',[1])]
CAMPUS=[
 (680050665,0,15.5,'威尔金斯主楼','Wilkins Building',10,'从高尔街上空望向主楼与围合的庭院。',[2,20]),
 (845163818,-30.04,40.2,'威尔金斯露台','Wilkins Terrace',19,'穿过主楼北侧，露台连接图书馆与相邻教学楼。',[20]),
 (681098586,34.2,66.42,'学生中心','Student Centre',20,'从戈登广场一侧俯瞰学生中心和主楼背面。',[10]),
 (863409196,-2,-105.3,'十字楼','Cruciform Building',5,'从主楼入口向西南看，高尔街对面是红砖十字楼。',[10]),
 (27702997,90.34,-58.72,'解剖学楼 · 南门','Anatomy Building · South Gate',21,'南门穿过解剖学楼下方的通道，通向南院。',[10]),
 (849005543,88.15,2.51,'南庭院','South Quadrangle',20,'从校园东侧俯瞰南院与通往马利特巷的教学楼群。',[21]),
 (27703173,151,10.32,'福斯特院','Foster Court',25,'从工程学院门口沿马利特巷回望，福斯特院位于画面右侧。',[26]),
 (849005554,149,-29.12,'科学图书馆','D. M. S. Watson Building',26,'从科学图书馆前向南望，右侧可见工程学院。',[25]),
 (27703019,185.6,-28.82,'马利特巷工程楼','Malet Place Engineering Building',26,'沿马利特巷朝南看，钢框和带状玻璃构成工程楼的街面。',[25]),
 (802236338,210.61,-44.32,'罗伯茨楼','Roberts Building',25,'从南端校门向内看，左侧是工程学院的连续街面。',[26]),
 (802236339,230.19,-29.35,'工程学院前楼','Engineering Front Building',25,'玻璃前厅与遮阳构件标志着马利特巷的南端。',[26]),
 (849005549,230.15,-7.74,'马利特巷南口','Malet Place · South Entrance',31,'穿过校门，沿马利特街的林荫轴线望向远处。',[25])]
WEATHER={8:'Autumn',12:'Night',16:'Summer',17:'Overcast',18:'Autumn',19:'Summer',22:'Summer',23:'Autumn',24:'Overcast',29:'Summer',32:'Overcast'}
NAMES={1:'高尔街入口',2:'主楼正面',3:'穿越庭院',4:'柱廊仰视',5:'回望高尔街',6:'莨苕叶柱头',8:'银杏树下',10:'布卢姆斯伯里鸟瞰',12:'夜色中的庭院',14:'北观象亭',15:'回廊转角',16:'斯莱德美术学院',17:'穹顶与天窗',18:'南翼立面',19:'威尔金斯露台',20:'从戈登广场上空俯瞰',21:'从南门进入',22:'十柱立面',23:'椴树下的庭院',24:'观象亭咖啡座',25:'工程学院入口',26:'马利特巷',29:'纪念墙',30:'门廊内侧',31:'马利特街林荫道'}

def payload():
    cam=views()
    main=read(QA/'route_UCL_007.json')
    south=read(QA/'route_UCL_007_South.json')
    assert main['source_sha256']==south['source_sha256']
    meta=read(GIS/'transform.json')
    context=read(GIS/'campus_context.json')
    rings={p['id']:p['xy'] for p in context['polygons']+context['routes']}
    pins=set()
    routes=[route(main,1,1752,'A','高尔街至门廊'),route(main,1753,2064,'B','斯莱德支线'),
            route(south,1,3840,'C','南门至马利特巷')]
    result=[]
    for no,width,records,tracks in [(13,174,MAIN,[0,1]),(32,414,CAMPUS,[2,0,1])]:
        centre=cam[no][1][:2]
        locations=[]
        for way,x,y,zh,en,shot,note,more in records:
            assert inside(x,y,rings[way]),(way,x,y,zh)
            assert all(0<=u<=1 for u in pt(x,y,centre,width))
            pins.update([shot]+more)
            locations.append(dict(way=way,p=[x,y],zh=zh,en=en,shots=[shot]+more,note=note))
        for ix in tracks:
            for x,y in routes[ix]['path']:
                assert all(0<=u<=1 for u in pt(x,y,centre,width)),(no,ix,x,y)
        result.append(dict(no=no,width=width,centre=centre,locations=locations,tracks=tracks,
                           src=png(f'CAM_{no:02}_{WEATHER.get(no,"After_Rain")}.png')))
    shots={}
    for no in sorted(pins):
        title,loc,aim,lens,_=cam[no]
        shots[no]=dict(src=png(f'CAM_{no:02}_{WEATHER.get(no,"After_Rain")}.png'),
            name=title,zh=NAMES[no],p=loc[:2],a=math.degrees(math.atan2(aim[0]-loc[0],aim[1]-loc[1])),
            hfov=math.degrees(2*math.atan(18/lens)))
    return dict(maps=result,routes=routes,shots=shots,north=meta['true_north_xy'],
                origin=meta['wgs84_lon_lat'],bearing=meta['y_bearing_from_true_north_deg'],
                scene=main['source'],sha=main['source_sha256'])

HTML=r"""<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file: data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'">
<title>UCL · 布卢姆斯伯里校园地图 / Bloomsbury Campus</title>
<style>
:root{--paper:#f5f3ed;--ink:#222029;--muted:#676572;--plum:#4b275f;--fine:#d4d0c8;--violet:#6c4981;--gold:#eed1a0;--a:#ec5c28;--b:#00a6a2;--c:#eea218;--ui:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",Arial,sans-serif;--display:Georgia,"Times New Roman","Songti SC",serif}
*{box-sizing:border-box}html{color-scheme:light}body{background:var(--paper);color:var(--ink);font:14px/1.45 var(--ui);margin:0}
main{max-width:1880px;margin:auto;padding:23px clamp(18px,3.6vw,72px) 14px}
button,a,input{font:inherit;color:inherit}button{padding:0;border:0;background:none;cursor:pointer}button:disabled{cursor:default;opacity:.45}a{text-decoration-thickness:1px;text-underline-offset:3px}button:focus-visible,a:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #bf6b20;outline-offset:3px}
button,a,summary{-webkit-tap-highlight-color:transparent}button{touch-action:manipulation}button:hover:not(:disabled){color:var(--violet)}[hidden]{display:none!important}
svg{display:block;flex-shrink:0}h1,h2,p{margin:0}.bar,.brand,.switch,.flex,.toolbar,.actions,.chip,.controls,.caption,.foot,.trackinfo,.bottom,.field,.tabs,.nav,.source{display:flex;align-items:center}
.bar,.toolbar,.caption,.foot,.bottom,.trackinfo,.source{justify-content:space-between}
.brand{gap:12px;text-decoration:none}.return{display:inline-flex;gap:9px;align-items:center;text-decoration:none}.return span{font:12px var(--ui);letter-spacing:.03em}.return:hover,.brand:hover{color:var(--plum)}.brand>svg{width:48px;color:var(--plum)}.eyebrow{font-weight:650;font-size:10.5px;letter-spacing:.176em}.brand small{display:block;color:var(--muted);font-size:11px;letter-spacing:.105em;margin-top:2px}
.switch{border:1px solid #c9c4be;padding:3px;border-radius:6px;gap:3px}.switch button{padding:8px 17px;min-width:85px;font-size:13px;font-weight:600;border-radius:4px}.switch [aria-pressed=true],.switch [aria-pressed=true]:hover{background:var(--plum);color:white}
.titles{display:flex;align-items:baseline;gap:17px;margin:20px 0 18px}.titles h1{font-family:var(--display);font-weight:400;font-size:clamp(34px,3.62vw,68px);line-height:1.04;letter-spacing:-.04em}.titles span{font-size:clamp(18px,1.68vw,32px);font-weight:540;letter-spacing:.04em}.titles em{margin-left:auto;font:italic 15px var(--display);color:var(--muted)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) clamp(300px,24.5vw,410px);gap:clamp(20px,2vw,42px);align-items:start}
.layout.wide{grid-template-columns:minmax(0,1fr)}.layout.wide .sidebar{display:none}
.mapcol{min-width:0}.toolbar{border-top:1px solid #938c99;min-height:49px;gap:7px;font-size:12px}
.actions{gap:18px;flex-wrap:wrap}.chip{gap:6px;color:#6d6870;white-space:nowrap;font-size:12px}.chip>i{width:14px;height:14px;border:1px solid #928c98;border-radius:3px;display:grid;place-items:center}
.chip[aria-pressed=true]{color:var(--ink)}.chip[aria-pressed=true] i{background:var(--plum);border-color:var(--plum)}.chip[aria-pressed=true] i:before{content:'';display:block;width:7px;height:4px;margin-top:-2px;border-left:1.5px solid white;border-bottom:1.5px solid white;transform:rotate(-45deg)}
.controls{gap:5px}.controls button,.icon{display:grid;place-items:center;border:1px solid #cfcac6;background:#ffffff47;border-radius:4px;width:29px;height:29px;font-size:19px;line-height:1}.controls svg,.icon svg{width:16px;height:16px}
#percent{width:45px;text-align:center;color:var(--muted);font:12px ui-monospace,monospace}.board{position:relative;isolation:isolate;aspect-ratio:16/9;overflow:hidden;background:#34323a;color:white;user-select:none;touch-action:pan-y}
.board.drag{cursor:grab;touch-action:none}.board.grabbing{cursor:grabbing}.scene,.scene>img,.scene>svg,.pins{position:absolute;inset:0;width:100%;height:100%}.scene{transform-origin:0 0;--unzoom:1}.scene>img{pointer-events:none;-webkit-user-drag:none}.scene svg,.pins{pointer-events:none}.pin{position:absolute;pointer-events:auto;left:var(--px);top:var(--py);transform:translate(-50%,-50%) scale(var(--unzoom));display:grid;place-items:center;min-width:27px;height:27px;padding:0 4px;border-radius:99px;background:#351c4b;color:white;font:600 12px/1 var(--ui);border:1.7px solid #fffdfa;box-shadow:0 1px 5px #19102185;transition:box-shadow .16s}
.pin:hover:not(:disabled),.pin[aria-current=true]{background:#ffde97;border-color:#382044;color:#281334;z-index:3;box-shadow:0 0 0 3px #fff8e6d9,0 2px 7px #23142f7a}.pin:focus-visible{z-index:5}.pin:hover:after,.pin:focus-visible:after{position:absolute;content:attr(data-title);text-align:center;white-space:nowrap;background:#271a31ed;color:white;padding:7px 10px;border-radius:3px;bottom:calc(100% + 7px);font:12px/1.3 var(--ui);pointer-events:none}.pin[data-edge=top]:after{top:calc(100% + 7px);bottom:auto}.pin[data-edge=right]:after{right:0}
.instrument{position:absolute;background:#181722ad;color:#fff;pointer-events:none;backdrop-filter:blur(6px)}.compass{left:12px;top:12px;border-radius:50%;width:57px;height:57px}.scale{left:12px;bottom:11px;border-radius:3px;padding:5px 10px 7px}.rule{height:5px;display:flex;border:1px solid white;position:relative}.rule i{flex:1}.rule i:nth-child(odd){background:white}.rulertext{display:flex;justify-content:space-between;margin-bottom:3px;font:10px/1.15 var(--ui);font-variant-numeric:tabular-nums}
#coordinates{right:10px;bottom:11px;border-radius:3px;font:11px/1.3 ui-monospace,monospace;padding:5px 8px}.caption{font-size:11.5px;color:var(--muted);padding:9px 0 11px;gap:10px}.caption a{text-decoration:none;display:flex;gap:4px;align-items:center;white-space:nowrap}
.sidebar{background:#fffefa;border:1px solid #d7d3ca;border-radius:5px;overflow:hidden}.sideHead{padding:13px 16px;display:flex;align-items:center;justify-content:space-between;gap:8px}.sideHead .eyebrow{font-size:11px;letter-spacing:.09em;color:var(--plum)}.index{font:italic 15px var(--display);color:#68606f}
#preview{width:100%;display:block;position:relative;aspect-ratio:16/9;overflow:hidden;background:#393948;color:white}
#preview img{width:100%;height:100%;display:block;object-fit:contain}#preview span{position:absolute;bottom:9px;right:10px;padding:6px 8px;color:white;font-size:11px;display:flex;align-items:center;gap:4px;background:#201728b8;border-radius:3px}
.titleblock{padding:13px 16px 12px}h2{font-size:19px;line-height:1.4;letter-spacing:.012em;font-weight:620}.english{font:italic 17px/1.25 var(--display);color:#5b405f;margin-top:3px}.detail{font-size:12px;color:#625d67;margin:7px 0 0;min-height:35px}
.nav{gap:5px}.field{justify-content:space-between;gap:8px;margin-top:10px;color:var(--muted);font-size:11px}.field span{overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.nav button{font-size:15px;width:25px;height:24px}.legend{border-top:1px solid var(--fine);display:grid;grid-template-columns:1fr 1fr;padding:7px 8px 9px;gap:1px}.legend button{display:flex;align-items:center;min-width:0;text-align:left;padding:7px 5px;border-radius:3px;font-size:12px;gap:6px}.legend button b{font-size:10px;font-weight:650;letter-spacing:.035em;font-variant-numeric:tabular-nums;color:var(--violet)}.legend button span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.legend button[aria-current=true]{background:#eee7f1;color:#44245b;font-weight:620}.legend button:hover{background:#f5f1eb}
.walk{border-top:1px solid #b9b3b2;padding-top:12px}.trackinfo{gap:9px;flex-wrap:wrap}.tabs{gap:7px;flex-wrap:wrap}.tabs button{display:flex;align-items:center;gap:7px;padding:6px 9px;background:transparent;border:1px solid transparent;border-radius:4px;font-size:12px}.tabs button[aria-pressed=true]{background:#fffefa;border-color:var(--fine);font-weight:570}.swatch{width:21px;height:4px;background:var(--tone);border-radius:2px}.tabs button small{font:12px var(--ui);color:#655f6b;font-variant-numeric:tabular-nums}.trackinfo>span{font-size:11px;color:var(--muted)}
.bottom{gap:12px;padding-top:12px}.play{width:36px;height:36px;flex:0 0 auto;border-radius:50%;background:var(--plum);color:white;display:grid;place-items:center}.play:hover:not(:disabled){color:#ffeac0}.play svg{width:16px;height:16px}
input[type=range]{width:100%;min-width:40px;height:20px;background:transparent;margin:0;cursor:pointer;appearance:none;-webkit-appearance:none}
input[type=range]::-webkit-slider-runnable-track{background:linear-gradient(to right,var(--plum) var(--progress,0%),#cbc6c9 var(--progress,0%));height:4px;border-radius:2px}
input[type=range]::-webkit-slider-thumb{margin-top:-5px;width:14px;height:14px;border-radius:50%;background:var(--plum);box-shadow:0 0 0 2px var(--paper);appearance:none;-webkit-appearance:none}
input[type=range]::-moz-range-track{background:#cbc6c9;height:4px}input[type=range]::-moz-range-thumb{background:var(--plum);border:0}.readout{font:12px ui-monospace,monospace;white-space:nowrap}.speed{padding:4px 8px;font-weight:550;border:1px solid #cfcac6;border-radius:4px;font-size:12px}
.foot{border-top:1px solid var(--fine);margin-top:19px;padding-top:12px;gap:18px;align-items:flex-start;color:#68636e;font-size:11.5px}.foot a{color:inherit}.foot summary{cursor:pointer;color:var(--ink);white-space:nowrap}.foot details{max-width:630px}.foot p{margin:6px 0 0;line-height:1.6}.note{display:flex;flex-direction:column;gap:3px}.note small{font-size:11px}
dialog{width:min(94vw,1560px);max-width:none;max-height:95vh;overflow:auto;background:#17141b;padding:0;color:#f8f5ef;border:0;border-radius:5px;box-shadow:0 18px 70px #140b2080}
dialog::backdrop{background:#14111add;backdrop-filter:blur(5px)}dialog img{display:block;width:100%;height:auto;max-height:calc(93vh - 66px);object-fit:contain}.source{padding:12px 17px;gap:15px;font-size:13px}.source a{white-space:nowrap}.source button{color:white}.source .nav{margin-left:auto}.source span{color:#ded4e4}
@media(min-width:1650px){.legend button{font-size:14px;padding:9px 7px}.detail{font-size:14px}.titleblock{padding:18px 21px}.chip{font-size:14px}.toolbar{min-height:54px}}
@media(max-width:1130px){main{padding-left:2.1vw;padding-right:2.1vw}.layout{grid-template-columns:minmax(0,1fr) 280px;gap:17px}.actions{gap:12px}.titles em{display:none}.pin{min-width:24px;height:24px;font-size:11px}.legend button{padding:6px 4px;font-size:11px}.trackinfo>span{font-size:10px}.titleblock{padding:10px 13px}.sideHead{padding:11px 13px}}
@media(max-width:880px){main{padding:19px 16px}.layout{display:block}.sidebar{display:grid;grid-template-columns:minmax(220px,42%) 1fr;margin-top:20px;align-items:center}.sideHead{grid-column:1/-1}.legend{grid-column:1/-1;grid-template-columns:repeat(4,1fr)}.legend button{font-size:12px}.titles{margin:21px 0 17px}.switch button{min-width:auto;padding:7px 12px}.brand>svg{width:39px}.chip{font-size:12px}.compass{width:46px;height:46px}.foot{flex-wrap:wrap;gap:10px}.scale{padding:4px 7px 6px}.caption{font-size:11px}}
@media(max-width:600px){main{padding:14px 12px}.brand{gap:7px}.brand>svg{width:33px}.brand .eyebrow{font-size:9.6px;letter-spacing:.075em}.brand small{font-size:9px;letter-spacing:0}.switch{gap:0;padding:2px}.switch button{font-size:11px;padding:6px 9px}.titles{display:block;margin:18px 0 12px}.titles h1{font-size:35px}.titles span{display:block;margin-top:3px;font-size:16px}.actions{gap:9px}.chip{gap:4px;font-size:11px}.chip i{width:12px;height:12px}#percent{display:none}.controls{gap:3px}.controls button{width:25px;height:25px}.toolbar{min-height:42px}.pin{min-width:18px;height:18px;font-size:9px;border-width:1px;padding:0 2px}.pin[aria-current=true]{box-shadow:0 0 0 1.5px #fff7e9}.compass{left:5px;top:5px;width:34px;height:34px}.scale{bottom:5px;left:5px}.rulertext{font-size:8px}.rule{height:4px}#coordinates{display:none}.tabs{gap:3px}.tabs button{padding:6px 7px;gap:5px;font-size:11px}.tabs button small{font-size:10px}.swatch{width:14px}.readout{font-size:11px}.caption{font-size:10px}.bottom{gap:8px;padding-top:7px}.sidebar{display:block;margin-top:15px}.sideHead{padding:11px 14px}.titleblock{padding:13px 15px 10px}.legend{grid-template-columns:1fr 1fr}.legend button{padding:9px 7px;font-size:13px}.detail{min-height:auto}.foot{display:block}.foot details{margin-top:10px}.source{padding:10px;font-size:11px;flex-wrap:wrap}.source .nav{gap:3px}.source span{max-width:50%}.eyebrow{letter-spacing:.08em}}
@media(max-width:375px){.brand small{display:none}.brand .eyebrow{max-width:100px}.actions{gap:6px}.chip{font-size:10px}.titles h1{font-size:31px}.pin{min-width:16px;height:16px;font-size:8px}.tabs button{padding:5px}.switch button{padding:6px 7px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
@media print{.controls,.actions,.bottom,.switch,.nav,.foot summary{display:none}main{padding:0}.layout{display:grid;grid-template-columns:3fr 1fr}.sidebar{display:block}.scene{transform:none!important;--unzoom:1!important}body{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
</style></head>
<body>
<main>
<header class="bar">
<a class="brand" href="../Start.html" aria-label="返回 UCL 主画册"><svg viewBox="0 0 58 40" fill="currentColor" aria-hidden="true"><path d="M27 0h4v3h-4zm-7 12c0-5 4-8 9-8s9 3 9 8l-9-3zm-17 9 26-10 26 10v2H3zm1 14h50v2H4zm-4 3h58v2H0z"/><path d="M8 24h3v10H8zm6 0h3v10h-3zm6 0h3v10h-3zm6 0h3v10h-3zm6 0h3v10h-3zm6 0h3v10h-3zm6 0h3v10h-3z"/></svg>
<div><div class="eyebrow">UNIVERSITY COLLEGE LONDON</div><small>伦敦大学学院 · 布卢姆斯伯里校区</small></div></a>
<nav class="switch" aria-label="地图范围"><button id="court" aria-pressed="true">主庭院</button><button id="campus" aria-pressed="false">校园总览</button></nav>
</header>
<div class="titles"><h1 id="heading" lang="en">Main Quadrangle</h1><span id="subtitle">主庭院导览</span><em><a class="return" href="../Start.html#map"><span>← 返回画册</span> Bloomsbury, London</a></em></div>
<div class="layout" id="layout">
<section class="mapcol" aria-label="正射地图与步行线路">
<div class="toolbar">
<div class="actions">
<button class="chip" id="bPins" aria-pressed="true"><i></i>建筑编号</button>
<button class="chip" id="bRoute" aria-pressed="true"><i></i>步行线</button>
<button class="chip" id="bCam" aria-pressed="false"><i></i>机位</button>
<button class="chip" id="bLegend" aria-pressed="true"><i></i>图例</button>
</div>
<div class="controls"><button id="minus" aria-label="缩小地图">−</button><span id="percent">100%</span><button id="plus" aria-label="放大地图">+</button>
<button id="reset" title="显示全图" aria-label="显示全图"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 8V3h5m4 0h5v5m0 4v5h-5m-4 0H3v-5"/></svg></button></div>
</div>
<div class="board" id="board" aria-label="可在放大后拖动地图">
<div class="scene" id="scene">
<img id="base" draggable="false" alt="布卢姆斯伯里校园正射渲染图">
<svg viewBox="0 0 1600 900" preserveAspectRatio="none" aria-hidden="true">
<g id="routes"></g><g id="viewcone"></g></svg>
<div class="pins" id="pins"></div>
</div>
<svg class="instrument compass" viewBox="0 0 64 64" aria-label="真北在图面左上，偏左 55.7 度">
<g id="north"><path d="M32 18 24 46 32 39 40 46Z" fill="#fcfcf8"/><path d="M32 18 32 39 40 46Z" fill="#a39ca9"/></g><text x="10" y="20" fill="white" font-size="12" font-weight="600">N</text></svg>
<div class="instrument scale"><div class="rulertext"><span>0</span><span id="meters"></span></div><div class="rule" id="rule"><i></i><i></i><i></i><i></i></div></div>
<output class="instrument" id="coordinates" hidden></output>
</div>
<div class="caption"><span id="metric"></span><a id="original" target="_blank" rel="noopener">打开原图 ↗</a></div>
<div class="walk" id="walk"><div class="trackinfo"><div id="tabs" class="tabs" aria-label="选择漫游片段"></div><span id="frames"></span></div>
<div class="bottom"><button id="play" aria-label="播放步行轨迹" class="play"></button>
<input type="range" id="scrub" min="0" step="1" value="0" aria-label="拖动查看每一帧的位置">
<span class="readout" id="time"></span><button id="speed" class="speed" aria-label="切换播放速度">1×</button>
</div></div>
</section>
<aside class="sidebar" id="side" aria-label="地点图例和实渲照片">
<div class="sideHead"><div class="eyebrow">地点索引 &nbsp; / &nbsp; PLACES</div><div class="index" id="index"></div></div>
<button id="preview" aria-label="放大当前实渲图"><img id="shot" draggable="false" alt=""><span>查看大图 ↗</span></button>
<div class="titleblock" aria-live="polite"><h2 id="zh"></h2><p class="english" lang="en" id="en"></p><p class="detail" id="note"></p>
<div class="field"><span id="shotname"></span><div class="nav"><button class="icon" id="prev" aria-label="上一视角">‹</button><button class="icon" id="next" aria-label="下一视角">›</button></div></div></div>
<div class="legend" id="legend"></div>
</aside>
</div>
<footer class="foot">
<div class="note"><span>地图数据 © OpenStreetMap 贡献者 · ODbL 1.0 &nbsp; / &nbsp; 三维重建与渲染 · PROJECT UCL</span><small>按原始镜头坐标绘制，距离为平面投影长度。仅供模型导览，开放时间与无障碍通行请以校方为准。</small></div>
<details><summary>制图依据与许可</summary>
<p>图上方为模型 +Y，真方位角 55.7°。真北针指向左上。主庭院取 CAM 13，中心 (0, −23) m，图宽 174 m。校园总览取 CAM 32，中心 (55, −9) m，图宽 414 m。原点为柱廊前排柱心连线中点。</p>
<p>步行线来自 UCL_007 工程逐帧导出的镜头坐标，24 帧/秒。A、B 是 CAM 11 的两个独立片段，切换机位处不连线。C 对应 CAM 21。圆点显示当前帧，半透明扇形表示所选实渲图的近似水平视野。</p>
<p>点位在对应的地图轮廓内选取。地物位置与立面均为研究性复原，测绘依据见 <a href="../02_GIS/README.md">GIS 说明</a> 及 <a href="../00_Project_Management/BUILDING_REGISTRY.json">建筑名录</a>。数据出处与许可地址为 www.openstreetmap.org/copyright 和 opendatacommons.org/licenses/odbl/1-0/。</p></details>
</footer>
</main>
<dialog id="lightbox" aria-label="实渲图预览"><img id="large" alt="">
<div class="source"><span id="caption"></span><div class="nav"><button id="dprev" class="icon" aria-label="上一视角">‹</button><button id="dnext" class="icon" aria-label="下一视角">›</button></div>
<a id="full" target="_blank" rel="noopener">原图 ↗</a><button class="icon" id="closePic" aria-label="关闭预览">×</button></div></dialog>
<script id="source" type="application/json">__DATA__</script>
<script>
"use strict";
const $=id=>document.getElementById(id), data=JSON.parse($("source").textContent);
const {maps,routes,shots}=data;
const nums=n=>String(n).padStart(2,"0"), timecode=n=>nums(Math.floor(n/60))+":"+nums(Math.floor(n)%60);
const app={mode:0,loc:0,view:0,route:0,i:0,speed:1,zoom:1,dx:0,dy:0,raf:0,grab:null};
const colors=["#e9521e","#008f90","#f2980d"];
const on=id=>$(id).getAttribute("aria-pressed")==="true", press=(el,state)=>el.setAttribute("aria-pressed",state?"true":"false");
const map=()=>maps[app.mode], place=()=>map().locations[app.loc], photo=()=>shots[place().shots[app.view]], track=()=>routes[app.route];
const ns="http://www.w3.org/2000/svg";
function svg(el,tag,props){const q=document.createElementNS(ns,tag);for(const [key,val] of Object.entries(props))q.setAttribute(key,val);el.appendChild(q);return q}
function xy(p){const m=map(),k=1600/m.width;return [800+(p[0]-m.centre[0])*k,450-(p[1]-m.centre[1])*k]}
function compass(){
 const [x,y]=data.north,angle=Math.atan2(x,y)*180/Math.PI;
 $("north").setAttribute("transform","rotate("+angle+" 32 32)");
}
function scale(){
 const k=$("board").clientWidth*app.zoom/map().width,limit=$("board").clientWidth<600?64:122;
 const val=[100,50,40,30,25,20,15,10,8,5,4,3,2,1,.5].find(n=>k*n<=limit)||1;
 $("meters").textContent=val+" m";$("rule").style.width=(val*k)+"px";
}
const clamp=(a,min,max)=>Math.max(min,Math.min(max,a));
function transform(){
 app.dx=clamp(app.dx,1-app.zoom,0);app.dy=clamp(app.dy,1-app.zoom,0);
 $("scene").style.transform="translate("+100*app.dx+"%,"+100*app.dy+"%) scale("+app.zoom+")";
 $("scene").style.setProperty("--unzoom",1/app.zoom);
 $("board").classList.toggle("drag",app.zoom>1);
 $("percent").textContent=Math.round(app.zoom*100)+"%";$("minus").disabled=app.zoom<=1;$("plus").disabled=app.zoom>=5;
 scale();locator();
}
function zoom(z,x=.5,y=.5){
 const prev=app.zoom;app.zoom=clamp(z,1,5);
 app.dx=x-(x-app.dx)*app.zoom/prev;app.dy=y-(y-app.dy)*app.zoom/prev;transform();
}
function reveal(p){
 const [x,y]=xy(p);if(app.zoom<=1)return;
 const u=app.dx+app.zoom*x/1600,v=app.dy+app.zoom*y/900;
 if(u<.06||u>.94||v<.06||v>.94){
  app.dx=.5-app.zoom*x/1600;app.dy=.5-app.zoom*y/900;transform();
 }
}
function shot(){
 const p=place(),id=p.shots[app.view],v=photo();
 $("shot").src=v.src;$("shot").alt=p.zh+" · "+v.zh;
 $("shotname").textContent="CAM "+nums(id)+"　"+v.zh;
 $("full").href=v.src;
 if($("lightbox").open){$("large").src=v.src;$("large").alt=v.zh}
 $("caption").textContent="CAM "+nums(id)+"　"+v.zh+" / "+v.name;
 for(const key of ["prev","next","dprev","dnext"])$(key).disabled=p.shots.length===1;
 cone();
}
function cone(){
 const g=$("viewcone");g.replaceChildren();if(!on("bCam"))return;
 const v=photo(),[x,y]=xy(v.p),inFrame=x>=0&&x<=1600&&y>=0&&y<=900;
 if(!inFrame){$("metric").textContent=metaText()+" · 机位在图外";return}
 $("metric").textContent=metaText();
 const cone=svg(g,"g",{transform:"translate("+x+" "+y+") rotate("+v.a+")"});
 const half=v.hfov*Math.PI/360,len=clamp(12*1600/map().width,68,130);
 const w=Math.sin(half)*len,h=Math.cos(half)*len;
 svg(cone,"path",{d:"M0 0 L"+(-w)+" "+(-h)+" A"+len+" "+len+" 0 0 1 "+w+" "+(-h)+" Z",fill:"#ffdc8d","fill-opacity":.48,stroke:"#fff7dc","stroke-width":1.9});
 svg(cone,"path",{d:"M0 0V"+(-len),stroke:"#5e3a14","stroke-width":2,"stroke-dasharray":"6 5"});
 svg(cone,"circle",{cx:0,cy:0,r:8,fill:"#291b34",stroke:"#fff3d1","stroke-width":3});
}
function changeShot(n){app.view=(app.view+n+place().shots.length)%place().shots.length;shot()}
function showImage(){
 const img=$("large");img.src=photo().src;img.alt=photo().zh;$("lightbox").showModal();
}
function select(k,recenter=true){
 app.loc=k;app.view=0;
 const p=place();$("index").textContent=nums(k+1)+" / "+nums(map().locations.length);
 $("zh").textContent=p.zh;$("en").textContent=p.en;$("note").textContent=p.note;
 for(const key of ["pins","legend"])[...$(key).children].forEach((el,j)=>el.setAttribute("aria-current",String(j===k)));
 if(recenter)reveal(p.p);shot();
}
function markers(){
 $("legend").replaceChildren();$("pins").replaceChildren();
 map().locations.forEach((p,k)=>{
  const [x,y]=xy(p.p), name=nums(k+1)+" · "+p.zh+" / "+p.en;
  const pin=document.createElement("button");pin.className="pin";pin.type="button";
  pin.textContent=nums(k+1);pin.setAttribute("aria-label",name);pin.dataset.title=p.zh;
  pin.dataset.edge=y<89?"top":x>1400?"right":"normal";
  pin.style.setProperty("--px",x/16+"%");pin.style.setProperty("--py",y/9+"%");
  pin.onclick=()=>{const hot=app.loc===k;select(k,false);if(hot||!on("bLegend")||innerWidth<881)showImage()};
  $("pins").appendChild(pin);
  const b=document.createElement("button");b.title=name;b.setAttribute("aria-label",name);
  const num=document.createElement("b"),txt=document.createElement("span");
  num.textContent=nums(k+1);txt.textContent=p.zh;b.append(num,txt);
  b.onclick=()=>{if(app.loc===k)showImage();else select(k)};
  $("legend").appendChild(b)
 });
}
function paths(){
 $("routes").replaceChildren();$("tabs").replaceChildren();
 for(const ix of map().tracks){
  const r=routes[ix],coords=r.path.map(pt=>xy(pt));
  const pts=coords.map(q=>q[0].toFixed(4)+","+q[1].toFixed(4)).join(" ");
  const layer=svg($("routes"),"g",{"data-index":ix,id:"track"+ix});
  for(const [color,width] of [["#32253b85",8],["#fffff5",6], [colors[ix],3.6]])
   svg(layer,"polyline",{points:pts,fill:"none",stroke:color,"stroke-width":width,"stroke-linejoin":"round","stroke-linecap":"round","vector-effect":"non-scaling-stroke"});
  for(const j of [0,coords.length-1]){
   const [x,y]=coords[j];
   svg(layer,"circle",{cx:x,cy:y,r:8.4,fill:j?"#fffaf0":colors[ix],stroke:j?colors[ix]:"#fffaf0","stroke-width":3.4});
  }
  const mid=Math.floor(coords.length*.57), [x,y]=coords[mid], [u,v]=coords[mid+24], rot=Math.atan2(v-y,u-x)*180/Math.PI;
  svg(layer,"path",{d:"M-10 -9 10 0 -10 9 -5 0Z",fill:"#fff",stroke:colors[ix],"stroke-width":2.1,transform:"translate("+x+" "+y+") rotate("+rot+")"});
  const btn=document.createElement("button");btn.dataset.ix=ix;btn.style.setProperty("--tone",colors[ix]);
  const line=document.createElement("span"),total=document.createElement("small");
  line.className="swatch";total.textContent=r.length.toFixed(1)+" m";btn.append(line,r.code+" · "+r.title,total);
  btn.onclick=()=>choose(ix);$("tabs").appendChild(btn);
 }
 const cursor=svg($("routes"),"g",{id:"cursor"});
 svg(cursor,"circle",{r:13.5,fill:"#211c30","fill-opacity":.6,stroke:"white","stroke-width":3.2});
 svg(cursor,"circle",{id:"pupil",r:8.1,fill:"white"});
}
function locator(){
 const cursor=$("cursor");if(!cursor)return;
 const [x,y]=xy(track().path[app.i]),size=clamp(1050/$("board").clientWidth,.77,1.83)/app.zoom;
 cursor.setAttribute("transform","translate("+x+" "+y+") scale("+size+")");
}
function frame(i,pan=false){
 const r=track(),n=r.path.length;
 app.i=clamp(Math.round(i),0,n-1);
 $("scrub").value=app.i;$("scrub").style.setProperty("--progress",100*app.i/(n-1)+"%");
 $("frames").textContent="第 "+(r.first+app.i)+" 帧　/　"+r.first+"–"+r.last;
 $("time").textContent=timecode(app.i===n-1?n/r.fps:app.i/r.fps)+" / "+timecode(n/r.fps);
 $("scrub").setAttribute("aria-valuetext",r.title+"第 "+(r.first+app.i)+" 帧");
 locator();if(pan)reveal(r.path[app.i]);
}
function playUI(){
 const playing=!!app.raf;
 $("play").setAttribute("aria-label",playing?"暂停步行轨迹":"播放步行轨迹");
 $("play").innerHTML='<svg viewBox="0 0 20 20" fill="currentColor"><path d="'+(playing?'M4 3h4v14H4zM12 3h4v14h-4z':'M5 2 18 10 5 18Z')+'"/></svg>';
}
function pause(){if(app.raf)cancelAnimationFrame(app.raf);app.raf=0;playUI()}
function play(){
 if(app.raf){pause();return}
 const r=track(),start=performance.now(),base=app.i===r.path.length-1?0:app.i;
 function step(t){
   const i=base+Math.floor((t-start)*r.fps*app.speed/1000);
   frame(i,true);if(i>=r.path.length-1)pause();else app.raf=requestAnimationFrame(step);
 }
 app.raf=requestAnimationFrame(step);playUI()
}
function choose(ix){
 pause();app.route=ix;app.i=0;
 const r=track();$("scrub").max=r.path.length-1;
 for(const el of $("tabs").children){
  const id=Number(el.dataset.ix);press(el,id===ix);
  $("track"+id).setAttribute("opacity",id===ix?"1":".76");
 }
 $("pupil").setAttribute("fill",colors[ix]);frame(0,true)
}
function metaText(){return "CAM "+map().no+"　·　正射宽度 "+map().width+" m　·　3840 × 2160"}
function mode(n){
 pause();app.mode=n;app.loc=app.view=app.i=0;app.route=map().tracks[0];app.zoom=1;app.dx=app.dy=0;
 press($("court"),!n);press($("campus"),n);
 $("heading").textContent=n?"Bloomsbury Campus":"Main Quadrangle";
 $("subtitle").textContent=n?"校园总览":"主庭院导览";
 $("base").src=map().src;$("original").href=map().src;$("metric").textContent=metaText();
 $("coordinates").hidden=true;markers();paths();choose(app.route);select(0,false);transform()
}
$("court").onclick=()=>mode(0);$("campus").onclick=()=>mode(1);
$("plus").onclick=()=>zoom(app.zoom*1.5);$("minus").onclick=()=>zoom(app.zoom/1.5);$("reset").onclick=()=>zoom(1);
for(const key of ["bPins","bRoute","bLegend","bCam"]){
 $(key).onclick=()=>{
  press($(key),!on(key));
  $("pins").hidden=!on("bPins");
  $("walk").hidden=!on("bRoute");$("routes").style.display=on("bRoute")?"":"none";
  if(!on("bRoute"))pause();
  $("layout").classList.toggle("wide",!on("bLegend"));
  $("metric").textContent=metaText();cone();requestAnimationFrame(transform)
 };
}
$("preview").onclick=showImage;
$("prev").onclick=$("dprev").onclick=()=>changeShot(-1);
$("next").onclick=$("dnext").onclick=()=>changeShot(1);
$("closePic").onclick=()=>$("lightbox").close();
$("lightbox").onclick=e=>{if(e.target===$("lightbox"))$("lightbox").close()};
$("lightbox").onkeydown=e=>{if(e.key==="ArrowRight")changeShot(1);if(e.key==="ArrowLeft")changeShot(-1)};
$("play").onclick=play;$("scrub").oninput=e=>{pause();frame(+e.target.value,true)};
$("speed").onclick=()=>{const was=!!app.raf;pause();app.speed=app.speed===1?2:app.speed===2?4:1;$("speed").textContent=app.speed+"×";if(was)play()};
const board=$("board");
function fraction(e){const r=board.getBoundingClientRect();return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]}
board.onpointerdown=e=>{
 if(app.zoom===1||e.target.closest("button"))return;
 board.setPointerCapture(e.pointerId);const [x,y]=fraction(e);
 app.grab=[x-app.dx,y-app.dy];board.classList.add("grabbing")
};
board.onpointermove=e=>{
 const [u,v]=fraction(e);
 if(app.grab){app.dx=u-app.grab[0];app.dy=v-app.grab[1];transform()}
 const m=map(),x=m.centre[0]+((u-app.dx)/app.zoom-.5)*m.width,y=m.centre[1]+(.5-(v-app.dy)/app.zoom)*m.width*9/16;
 $("coordinates").hidden=false;$("coordinates").textContent="X "+x.toFixed(1)+"　Y "+y.toFixed(1)+" m"
};
function grabEnd(){app.grab=null;board.classList.remove("grabbing")}
board.onpointerup=board.onpointercancel=board.onlostpointercapture=grabEnd;
board.onpointerleave=()=>{$("coordinates").hidden=true};
board.addEventListener("wheel",e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();zoom(app.zoom*Math.exp(-e.deltaY*.005),...fraction(e))},{passive:false});
board.ondblclick=e=>{if(!e.target.closest("button"))zoom(app.zoom>1?1:2,...fraction(e))};
new ResizeObserver(()=>{scale();locator()}).observe(board);
document.addEventListener("visibilitychange",()=>{if(document.hidden)pause()});
compass();mode(location.hash==="#campus"?1:0)
</script></body></html>"""


def build():
    d=payload()
    html=HTML.replace('__DATA__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    assert '__DATA__' not in html and 'fetch(' not in html
    file=OUT/'Campus_Map.html'
    file.write_text(html,encoding='utf-8')
    print(file, file.stat().st_size, 'bytes')
    for m in d['maps']:
        print('CAM',m['no'],'centre',m['centre'],'width',m['width'],'checks',len(m['locations']),'anchors inside source rings')
    print('Travel',[(r['code'],r['first'],r['last'],r['length']) for r in d['routes']])


if __name__=='__main__':build()
