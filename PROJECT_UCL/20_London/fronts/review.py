"""Join file, camera, and motion evidence without assuming an empty result."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent;L=D.parent/'logs'
key=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--')else 'UCL_012'
def read(part=''):return json.loads((L/(key+part+'.json')).read_text())
def review():
 m=read();o=read('_open');w=read('_walk');a=read('_motion');foot=read('_feet')
 assert all(q['sha256']==m['sha256']for q in [o,w,a])
 assert not o['missing']and not o['library_links']and o['packed']==m['packed_images']
 checks=w['street_checks']
 assert len(checks)==sum(len(t.get('installed_cameras',range(12)))for t in m['street_studies'].values()) and len(w['traces'])==len(m['tracks'])
 # A close-up can have a pre-existing subject even if the new fabric
 # surrounds it. Identify the nearest surface as well as its clip plane.
 def subject(i,c):
  if m.get('houses') and int(i)==2627:
   return 'Running bond and hand-finished margins/Handset limestone' in c['central_ray'][1] and 5.392<c['central_ray'][0]<5.434
  return bool(m.get('houses') and int(i)==2687 and 'Pit • piano reduction' in c['central_ray'][1] and c['central_ray'][0]>.50)
 err=[i for i,c in checks.items()if c['blocked_near_clip'] or (c['study_hits']<1 and not subject(i,c)) or w['shots'][i][0]<c['clip_m']]
 routes=w['events'];flags=len(a['flags']);feet=len(foot['flags'])
 edit=len(w['feature']['issues'])+len(w['cinema']['issues'])+sum(len(x['issues'])for x in w['flights'].values())
 print('Reopen',len(o['scenarios']),len(o['diurnal']),'issues',routes,flags,feet,edit,'lenses to inspect',err)
 for nr,c in sorted(checks.items()):print(nr,c['study_hits'],w['shots'][nr][0],c['central_ray'][1])
 headline='## '+key.split('_')[-1]+' 街面复核'
 lines=[headline,'',f"[{key}](../../10_Master_Scenes/{key}.blend)　·　[重开](../logs/{key}_open.json)　·　[步行与视线](../logs/{key}_walk.json)　·　[演员与车辆](../logs/{key}_motion.json)　·　[脚下路面](../logs/{key}_feet.json)",'',
   f"从已保存的 {key} 读取 {o['objects']:,} 个对象、{o['cameras']:,} 台相机和 {o['packed']} 张嵌入图片。检查 {len(o['scenarios'])} 种机位和天气组合，以及日照动画的 {len(o['diurnal'])} 个时间点。没有外链库或未打包的文件图片。校验值为 `{m['sha256']}`。",'',
   f"沿 {len(w['traces'])} 条步行线检查 {w['sample_count']:,} 个行走样本。三角面走廊包含 {w['mesh_triangles_in_corridor']:,} 个三角形，记录步行问题 {routes} 处，影片和飞行的合计标记有 {edit} 处。运动包络检查使用 {a['camera_samples']:,} 个镜头位置，记录 {flags} 处待查。独立的路面接触检查包含 {foot['total']:,} 个样本，记录 {feet} 处待查。",'',
   '### 两段街面的机位','',
   '检查原来三个排屋集合的显示和渲染状态、每台镜头的实际位置、方向、焦距与焦平面。下表的射线只取画面中心区域的 7 × 5 个位置。命中数是第一个碰到的三角面就属于新增街面的样本数。树、铁栏、铺装、原建筑也可以在视线中。最后一列是中央射线的首个表面。一些名称为几何组件的生成名称。','',
   '| 镜号 | 机位 | 命中 / 35 | 最近表面距离，m | 中央射线 |','|---|---|---:|---:|---|']
 for k,c in sorted(checks.items()):
  h=c['central_ray'];who=h[1].replace('|','·').split('/')[-1] if h[0]is not None else '超出取样范围'
  lines.append(f"| {k} | {m['cameras'][k]['name'].replace('|','·') if m.get('thresholds') else m['cameras'][k]['name']} | {c['study_hits']} | {w['shots'][k][0]:.3f} | {who} |")
 lines+=['',f"进入近裁面范围的射线共 {sum(t['blocked_near_clip']for t in checks.values())} 条。未命中新街面或近裁面需复核的镜号为 "+('、'.join(err)if err else '零')+'。碰撞检查略过很小的倒角，静态走廊不重复计算移动演员和车辆。命中数用于找视线问题，不代表建筑测绘精度、现实通行条件或构图评分。','']
 if key!='UCL_012':
  n=sum(len(k.get('superseded',()))for k in m['street_studies'].values())
  lines=[t.replace('两段街面','新增街面').replace('原来三个排屋集合',f'原先 {n} 个排屋集合')for t in lines]
 if m.get('street_walks'):
  lines+=['### 新增步行镜头','',
   '三段路线沿公共人行道经过，镜头会转向柱廊、窗楣、栏杆和老仓库。下表的最小间距取眼部、胸口、膝部三处检测点。0.50 米表示最近的面至少在查询半径之外。','',
   '| 编号 | 路线 | 长度，米 | 帧数 | 最大转角，度/帧 | 离地高度，米 | 检测间距，米 | 标记 |',
   '|---|---|---:|---:|---:|---|---:|---:|']
  for title,t in m['tracks'].items():
   if t['id']not in m['street_walks']:continue
   trace=w['traces'][title]
   assert trace['frames']==t['frames']
   z=trace['floor_range']
   lines.append(f"| {t['id']} | {title} | {t['length']:.2f} | {t['frames']} | {t['angle_step']:.3f} | {z[0]:.3f}–{z[1]:.3f} | {trace['body_clear_m']:.3f} | {len(trace['flags'])} |")
  lines+=['','[轨迹和转向控制点](promenade.py)　·　[窗面与施工材料类别](coatings.py)　·　[街角与庭院资料](Gordon.md)','']
 if m.get('thresholds'):
  lines[0]='## '+key.split('_')[-1]+' 大堂、楼梯与走廊的通行复核'
  lines=[s0.replace('新增街面','新增街面与室内').replace('新街面','新几何').replace('排屋集合','建筑集合')for s0 in lines]
  lines[2]+='　·　[IOE、Ramsay Hall 和数学楼的室内对照](WalkingIn.md)'
  ids=set(map(int,m['thresholds']['routes']))|{370,371,372,373,374,375,376,377}
  lines+=['### 楼内路线','',
   '包含调整过的入口和转台，以及沿用位置的 Ramsay Hall 路线。身高与眼高随相机设置，楼梯的脚下距离会随踏步变化。镜号为原单条路线编号。','',
   '| 镜号 | 路线 | 米 | 秒 | 眼、胸、膝部最小净距，m | 标记 |','|---|---|---:|---:|---:|---:|']
  for title,t in sorted(m['tracks'].items(),key=lambda q:q[1]['id']):
   if t['id']not in ids:continue
   q=w['traces'][title];assert q['frames']==t['frames']
   lines.append(f"| {t['id']} | {title.replace('|','·')} | {t['length']:.2f} | {q['frames']/24:.1f} | {q['body_clear_m']:.3f} | {len(q['flags'])} |")
  lines+=['','[室内转向点](repath14.py)　·　[旧门洞与楼板处理](retain14.py)　·　[光照烘焙](../viewer/interiors14.py)','']
 if m.get('crossing'):
  lines[0]='## '+key.split('_')[-1]+' 南门、Malet Place 与室内通行检查'
  lines[2]+='　·　[南区实景依据与推断](South.md)'
  south=[v for k,v in m['street_studies'].items()if k.endswith('15')]
  assert len(south)==5 and len(o['crossing'])==8
  ids=set(map(int,m['crossing']['routes']))
  lines[4:4]=['### 南区五组独立模型','',
   '| 模型 | 新增机位 | 对象 | 三角形（含实例） | 新光源 |','|---|---:|---:|---:|---:|',
   *(f"| [{v['file']}](<../../17_Exports/London/Workshop/{v['file']}>) | {len(v['installed_cameras'])} | {len(v['added_objects'])} | {v['triangles']:,} | {v['lights']} |"for v in south),
   '','本版新建与改线的 14 条步行线如下。其余旧线路亦纳入全校检查。净距取眼、胸、膝三个高度，超过 0.50 米记为 0.50 米。','',
   '| 镜号 | 路线 | 米 | 秒 | 身体最小净距，m | 异常 |','|---|---|---:|---:|---:|---:|',
   *(f"| {t['id']} | {title.replace('|','·')} | {t['length']:.2f} | {t['frames']/24:.1f} | {w['traces'][title]['body_clear_m']:.3f} | {len(w['traces'][title]['flags'])} |"
       for title,t in sorted(m['tracks'].items(),key=lambda q:q[1]['id'])if t['id']in ids),
   '','[线路与楼层](street15.py)　·　[铁门尺寸拟合](lantern_fit.json)　·　[拱顶反推](vault_fit.json)　·　[光照](../viewer/crossing15.py)','']
 if m.get('houses'):
  frames=[(k,v) for k,v in m['street_studies'].items() if k.endswith('16')]
  assert len(frames)==3
  total=sum(len(r['installed_cameras']) for _,r in frames)
  assert total==len(o['houses']['cameras'])
  opened=o['houses'];seats=opened['seats']
  lines[0]='## '+key.split('_')[-1]+' 学生中心、边沁厅和剧院'
  lines=[t.replace('新增街面的','对应建筑或街面的').replace('未命中新街面或近裁面需复核的镜号为','未找到预定主体或近裁面需复查的镜号为')for t in lines]
  lines[4:4]=[
   '### Three Halls','',
   '[拖动分界线看重建前后](<Three Halls.html>)　·　[三个独立场景](<../../17_Exports/London/Workshop/Three Halls.blend>)　·　[校园影片](../video/Campus/index.html)　·　[全景浏览](<../video/Campus/UCL in the Round.html>)','',
   '三个空间的陈设和灯光按公开照片重建。各自的资料页列出可以核实的建筑特征、按图估算的尺寸和为影片设计的细节。原始照片只保留在本地对照中。','',
   '| 建筑增补层 | 资料 | 新机位 | 物体 | 独立面 | 实例化后三角形 | 新灯具 |','|---|---|---:|---:|---:|---:|---:|',
   *(f"| [{v['file']}](<../../17_Exports/London/Workshop/{v['file']}>) | [参考与估算]({a.split('.')[-1]}.md) | {len(v['installed_cameras'])} | {len(v['added_objects']):,} | {v['polygons']:,} | {v['triangles']:,} | {v['lights']} |"for a,v in frames),'',
   f"总计 {total} 个新机位。主场景保留上一版的步行曲线。新增 {len(opened['actors'])} 位落座读者，剧院重建了 {seats['folded']} 把收起和 {seats['open']} 把展开的座椅。原座椅保留在隐藏层，可恢复对照。",'',
   '机位 2627 从上方看第九级踏步的石灰石平台。机位 2687 对准乐池的乐谱。这两处原有构件仍在，新版按实际材质、命中距离和表面进行检查。下表仍保留实际命中增补层的射线数。','',
   '播放器使用移动视点下的反射、局部光照缓存和地面接触阴影。影片从三维模型逐帧离屏渲染。图库中的 Cycles 单幅另用 Blender 路径追踪，两种方式的光线和人物状态会有差异。','',
   '### 全校园读回','']
 p=D/(key+'.md');s='\n'.join(lines)
 if '--check'in sys.argv:assert s==p.read_text()
 else:p.write_text(s)
 return routes+flags+feet+edit+len(err)
if __name__=='__main__':
 if review():raise SystemExit(2)
