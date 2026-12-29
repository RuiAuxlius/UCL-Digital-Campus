"""Reconcile neighbouring GLB partitions for the UCL_011 guide.
Run this script to refresh only the register and inline page after joining.
No spatial re-projection, no asset regeneration, no external dependencies.
"""
from pathlib import Path
import json
D=Path(__file__).resolve().parent

JOINS={
 297:('B02','B01 B03 B04','主楼柱廊在 B01，草坪和座墙在 B03，门房在 B04。'),
 40:('B01','B02 B05','B01 是中央柱廊、台阶与穹顶。B02 补两侧回廊外墙，B05 补内厅与主图书馆。'),
 691:('B05','B01 B02','B01 衔接主入口，B02 补回廊窗列与屋面。'),
 703:('B05','B02 B12','B02 补北回廊外壳，B12 连接 North Junction。'),
 705:('B05','B02 B06','B02 补南回廊外壳，B06 衔接花园。'),
 711:('B05','B06 B16','Katz 演奏厅在 B05，B06 补花园窗边，B16 补外部楼体。'),
 1734:('B05','B16','Print Room 与南庭通道在 B16。'),
 1683:('B06','B05 B07','B05 衔接 Garden Room，B07 衔接 Student Centre。'),
 902:('B07','B06','通往日本庭园的室外过渡在 B06。'),
 34:('B08','B16','陈列室在 B08，Malet Place 外部楼体与入口周边在 B16。'),
 1327:('B13','B06 B14','B06 衔接露台，B14 补 Gordon Street 街面。'),
 1618:('B06','B02 B05','桥下与下沉通道在 B06。B02 和 B05 补南回廊。'),
 1390:('B13','B06','穿堂及坡道在剧院 B13，露台在 B06。'),
 1391:('B13','B06','剧院侧梯在 B13，露台在 B06。'),
 1404:('B11','B12','E28 曲面座席和演示台随 25 Gordon Street 收在 B11。由物理楼进入 Gower Court 还需 B12。'),
 186:('B17','B08','当前镜头指向 B17 高尔街 66–72 号西立面。另一个名为 College Hall 的外景在 B08 的 Malet Street 一组，请分开查找。')
}
def reconcile(records):
    done=set()
    for r in records:
        k=r['key']
        if r['action'][0]!=0 or k not in JOINS:continue
        r['part'],parts,r['partNote']=JOINS[k]
        r['alsoParts']=parts.split()
        if k==186:
            # Preserve the incoming marker from the earlier atlas.
            r['title']='66–72 Gower Street'
            r['zh']='高尔街 66–72 号 · 西立面'
            r['aliases']=list(dict.fromkeys([a for a in r['aliases'] if a!='宿舍']+['College Hall','Gower Street 66–72']))
        done.add(k)
    if done!=set(JOINS):raise ValueError('Check locked atlas viewpoints '+str(set(JOINS)-done))

def refresh():
    def front(data):
        return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')[:-1]
    register=D/'register.json';html=D/'index.html'
    data=json.loads(register.read_text(encoding='utf-8'))
    assert data['summary']['scene']=='UCL_011'
    before=front(data);reconcile(data['sites'])
    source=html.read_text(encoding='utf-8')
    body=source.split('<script id="db" type="application/json">',1)[1].split('</script>',1)[0]
    if not body.startswith(before+','):raise ValueError('Register does not match the previous inline page.')
    del source
    payload=front(data)+body[len(before):]
    del body
    template=(D/'template.html').read_text(encoding='utf-8')
    assert template.count('@@DATABASE@@')==1
    result=template.replace('@@DATABASE@@',payload)
    del payload
    register.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf-8')
    html.write_text(result,encoding='utf-8')
    print('Joined',len(JOINS),'viewpoints. Kept the original geography, paths, sections and print plates.')
if __name__=='__main__':refresh()
