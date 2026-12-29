"""Generate an offline film and site catalogue using local OpenStreetMap geometry."""
import json,sys,re,math,html
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
# X/Y here refer to selectable room anchors, not entrances. Labels have an optical offset.
places=[
('Donaldson','主图书馆','Wilkins Building · Main Library','天窗、拱顶下的法律阅览室与绿色台灯。沿门廊进入 Flaxman Gallery 后向前。',[0,45,-20,17],[42,43,48],[116,92,94],'Wilkins'),
('Octagon','中央八角厅','Wilkins Building · Cloisters','南北回廊交汇在底层，上方是 Flaxman Gallery。两处空间共用竖向中轴。',[0,15,-31,-11],[41,44,40,47,49],[93,96,94],'Wilkins'),
('Jeremy Bentham Room','杰里米·边沁厅','Wilkins Building · JBR','从 Octagon 经前室进入讲座布置的大厅。座椅、演示屏、挂画和灯光按一种活动状态摆放。',[-13,39,-50,24],[45],[95,119],'Wilkins'),
('Garden Room','花园厅','South Cloisters','日式花园一侧的音乐空间，留出三角钢琴演奏区和听众席。',[38,20,28,5],[46],[97,106],'Wilkins'),
('Student Centre','学生中心','27–28 Gordon Street','从 Gordon Street 进入中庭。可经台阶前往日式花园，也可沿挑空的阶梯上楼。',[35,72,20,16],[51,50,52,53,54],[99,100,98,106],'Student_Science'),
('Science Library','科学图书馆','DMS Watson · Malet Place','从服务台进入红色楼梯，沿不同楼层前往数学书架、阅览桌与 Research Grid。',[151,-27,27,6],[58,59,56,57,55],[101,102,109],'Student_Science'),
('Archaeology Library','考古学图书馆','31–34 Gordon Square','沿学院楼梯抵达五层书库，查看靠窗书桌、分隔式阅览席和藏书架。',[51,139,20,15],[62,63,69,61,60],[107,103],'IOE_Archaeology'),
('IOE · Newsam Library','教育学院','20 Bedford Way','从混凝土入口进入接待区，探索 Newsam 图书馆的楼梯、层间开口与玻璃采光顶。',[337,211,24,17],[66,67,65,68,64],[108,104,105],'IOE_Archaeology'),
('Cruciform Hub','十字楼','Gower Street','从红砖门楼下行，进入半地下借阅区和阅览翼。馆藏陈列、学习包厢与教室均为三维布置。',[2,-112,-27,-12],[72,71,76,74,73,77,75,70],[90,91],'Cruciform'),
('Petrie Museum','皮特里博物馆','Malet Place','登上两段楼梯，穿过接待处和陶器柜，转入较高的铭文展厅。柜内器物是类型示意。',[130,-25,-20,-14],[34,36,35,33],[109,110,111],'Petrie'),
('Grant Museum','格兰特动物学博物馆','Rockefeller Building','历史医学图书馆中的双层陈列，经过标本柜到达 Micrarium。骨架和标本按类型简化。',[62,-91,24,-10],[38,39,37],[112,113,117],'Grant'),
('Bloomsbury Theatre','布卢姆斯伯里剧院','15 Gordon Street','从 Gordon Street 台阶进入剧场，分别通向池座和楼座。舞台上还有一个面向观众的反打机位。',[0,72,-24,17],[88,79,89,78],[114,115,118],'Theatre'),
('Bloomsbury','街区与庭院','UCL · London','地图里的街区是环境参照。室内研究区之外，大部分楼宇仅有外部几何，远景的高度与立面经过简化。',[0,-30,27,-22],[2,4,85,82,84,83,81,86,80,87],[11,21,28,120],'../README')]
def build(tag):
    info=json.loads((D/'logs'/(tag+'.json')).read_text())
    data=json.loads((D/'Explore/data/inside.json').read_text())
    check=json.loads((D/'logs'/(tag+'_walk.json')).read_text())
    geo=json.loads((D/'geo/ways.json').read_text())
    index=json.loads((D/'geo/index.json').read_text())
    buildings=[];parks=[];roads=[];names=[]
    for g in geo:
        a=g['xy']
        if len(a)<2 or not any(-190<x<510 and -210<y<335 for x,y in a):continue
        s='M'+' '.join('%g,%g'%(round(x,1),round(-y,1)) for x,y in a)
        if g.get('building') and g['closed'] and not g.get('tunnel'):buildings.append(s+'Z')
        elif g.get('leisure') in ['park','garden'] and g['closed']:parks.append(s+'Z')
        elif g.get('highway') in ['tertiary','secondary','primary','residential','living_street','unclassified','service']:roads.append(s)
    cities=sorted([q for q in index['records'] if q['campus_candidate']],key=lambda v:v['name'])
    views={str(q['id']):q['name'] for q in data['shots']};tracks={str(q['id']):dict(name=q['name'],frames=q['frames']) for q in data['walks']}
    for t,v in info['tracks'].items():
        tracks[str(v['id'])]['path']='M'+' '.join('%g,%g'%(round(x,2),round(-y,2)) for x,y,z in info['routes'][t])
    entries=[]
    for i,(title,cn,street,desc,anchor,shots,walks,doc) in enumerate(places,1):
        pics=[]
        for k in shots:
            opts=([(f'images/X2_{k}.png','Cycles · 4K')] if k==42 else []) + [(f'images/{tag}_{k}.png','Cycles · 4K'),(f'images/Inside_{k:02d}.jpg','Metal · 4K')]
            for url,renderer in opts:
                if not (D/url).exists():continue
                with Image.open(D/url) as im:
                    size=im.size
                    im.thumbnail((840,473));(D/'thumbs').mkdir(exist_ok=True);thumb='thumbs/'+Path(url).stem+'.jpg'
                    im.convert('RGB').save(D/thumb,quality=91,subsampling=0)
                pics.append(dict(id=k,path=url,thumb=thumb,label=views[str(k)],wh=' × '.join(map(str,size)),renderer=renderer))
        assert pics,title
        entries.append(dict(no=i,title=title,cn=cn,street=street,copy=desc,xy=anchor,pics=pics,walks=walks,doc=doc+'.md'))
    # Preserve all 2,717 camera samples when measuring the switchbacks on the stone stairs.
    import struct as packed,math as geom
    b=(D/'Explore/data'/next(r['file'] for r in data['walks'] if r['id']==116)).read_bytes()
    xyz=[packed.unpack_from('<3f',b,144*i+128) for i in range(len(b)//144)]
    travel=[0.]
    for p0,p1 in zip(xyz,xyz[1:]):travel.append(travel[-1]+geom.dist(p0,p1))
    journey=json.loads((D/'journey/track.json').read_text())['frames']
    assert journey[-1]['frame']==len(travel)
    chainage=[round(travel[q['frame']-1],4) for q in journey]
    more=dict(metres=chainage,journey=json.loads((D/'journey/track.json').read_text())['frames'],model=tag,areas=entries,tracks=tracks,blocks=''.join(buildings),parks=''.join(parks),roads=''.join(roads),walkframes=check['sample_count'],places=cities,stats=index['summary'],faces=info['source_faces'],sha=info['sha256'])
    (D/'locations.json').write_text(json.dumps(entries,ensure_ascii=False,indent=1))
    out=(D/'tools/catalogue.html').read_text().replace('<!--JOURNEY-->',(D/'tools/crossing.html').read_text()).replace('/*PASSAGE*/',(D/'tools/passage.js').read_text()).replace('/*DATA*/',json.dumps(more,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    (D/'Inside.html').write_text(out)
if __name__=='__main__':build(sys.argv[1])
