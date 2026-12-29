"""Index the four detailed sets and their correspondences, keeping
the earlier building and asset registers intact. Paths relative to PROJECT_UCL.
"""
import argparse,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parents[1];P=D.parent
M=P/'00_Project_Management';H=D/'logs/Halls16';ROOMS=D/'sections/rooms'
W=P/'17_Exports/London/Workshop';F=D/'fronts'
def js(f):
 txt=f.read_text(encoding='utf8')
 return json.loads(txt[txt.index('=')+1:txt.rindex(';')])
def brief(f):
 with f.open('rb')as d:s=hashlib.file_digest(d,'sha256').hexdigest()
 return dict(file=f.relative_to(P).as_posix(),sha256=s,bytes=f.stat().st_size)
def same(f,expect):
 q=brief(f);assert q['sha256']==expect,f
 return q
def get(f):return json.loads(f.read_text())
def report(k):return get(H/(k+'.json'))
CHOICES={
'Mezzanine':(['student-centre'],[99,100,1159],2,
 '剖面与照片约束夹层、天窗及梯段。入口门、栏杆、座阶和家具具有厚度。',
 '阶梯宽度、连接件、广告、人物、物品位置、照明与天气有估算。',
 '从门内看夹层全景。另拍扶手中断处和侧向楼梯，保留完整端点。'),
'Windows':(['jbr','terrace'],[95,119,1056,1122,1123],4,
 '历史照片约束内外拱的层次，庭院照片约束对楼的七列开口。新增听众、讲堂座排与露台支撑。',
 '同类拱门采用重复几何。百余座位、吊灯、窗台桌、升降机围护和对面室内未经现场测量。',
 '从两端正视同一排拱。从露台补拍窗台、台阶和对楼。'),
'Circle':(['theatre'],[114,115,1213,1215],7,
 '楼层图、座椅说明与剧院照片约束台口、座区和侧廊。A、B 排移走，乐池开启。',
 '照片给出相对高差。楼座 D 排、音响、乐器和灯位仍有推断。乐器布置为虚构演出。',
 '如能获得场馆许可，从楼座和池座各拍一张完整台口，保留侧廊、阶梯和近排。'),
'Panel':(['theatre'],[114,115,1213,1215],0,
 '相同台口，另存访谈座席、升降台封闭状态、投影和幕布。两组机位与音乐会一致。',
 '演讲区家具、投影边界、A 和 B 排席数分配及升降台停靠高度为估计。静态布置未验证机械运动。',
 '请先取得场馆许可。从与音乐会布置相同的位置看向前两排。')}
def main():
 cmd=argparse.ArgumentParser();cmd.add_argument('--check',action='store_true');o=cmd.parse_args()
 base=M/'LONDON_BUILDING_REGISTRY.json'
 names=get(base)['places']
 m=report('RoomModels');walk=js(ROOMS/'index17.js');s=js(F/'details-index.js')
 west=get(D/'logs/UCL_016.json');labels={p['id']:p['name'] for p in get(D/'viewer/build/UCL_016/bloomsbury/inside.json')['walks']}
 out={}
 for key,(ident,routes,roll,documented,limit,note)in CHOICES.items():
  plate=next(e for e in s['sets']if e['code']==key)
  marks=report(key);model=brief(W/marks['file'])
  assert model['sha256']==marks['sha256']==m[key]['source']
  part=W/'Rooms'/m[key]['file'];mesh=same(part,m[key]['sha256']);side=same(part.with_suffix('.json'),m[key]['metadata'])
  optical=get(part.with_suffix('.json'))['geometry']['views']
  u=walk[key];fp=report('Walk'+key);bank=report('Mobile'+key)
  versions=[same(ROOMS/('banks/'+key+ext+'.js'),sha) for ext,sha in [('',bank['file']),('Field',fp['asset'])]]
  if 'samplerCube nearBox'in(ROOMS/'echo.js').read_text():versions.append(brief(ROOMS/('banks/'+key+'Silver.js')))
  if 'sampler2DArrayShadow direct'in(ROOMS/'echo.js').read_text():versions.append(brief(ROOMS/('banks/'+key+'Direct.js')))
  assert fp['source']==bank['source']==mesh['sha256']
  assert set(optical)==set(marks['cameras'])==set(u['views'])
  views={}
  for n,c in optical.items():
   views[n]=dict(name=u['views'][n][0],note=u['views'][n][1],eye=c['pos'],direction=c['forward'],lens_mm=c['focal'],
            live='20_London/sections/rooms/index.html#'+n,matching_lens=not(s['mode']=='draft'and int(n)in [3002,3004,3006,3108,3204]),**({'plate':same((F/p['image']).resolve(),p['sha'])}if (p:=next((a for a in plate['plates']if str(a['id'])==n),None))else{}))
  assert set(plate['routes'])==set(routes)
  ref=dict(index={k:names[k]['label'] for k in ident},evidence=plate['ref'],observed=documented,estimated=limit,field_view=note)
  track=None
  if roll:
   take=report(f'Tracks/Roll{roll}')
   assert take['source']==model['sha256']
   track=same(W/'Three Interiors'/take['file'],take['sha256'])
  out[key]=dict(file=model,objects=marks['objects'],polygons=marks['faces'],packed=marks['packed'],materials=marks['materials'],
      reopen=brief(H/(key+'.json')),research=ref,exchange=mesh,sidecar=side,room=versions,moving_camera=track,
      camera=views,walks=fp['routes'],routes={str(k):labels[k]for k in routes})
 summary=dict(files=len(out),views=sum(len(z['camera'])for z in out.values()),paths=sum(len(z['walks'])for z in out.values()),
      published_plates=sum('plate'in y for z in out.values()for y in z['camera'].values()),plate_set=s['mode'])
 assert summary['views']==31 and summary['paths']==16
 record=dict(version='017',scope='Four independent room studies for three places. Not additional buildings or a change to the 016 master.',
      basis=brief(base),units='metres, Z up, local campus system',metadata=west['sha256'],code=brief(Path(__file__)),
      desk=brief(F/'details-index.js'),atlas=brief(ROOMS/'index17.js'),summary=summary,assets=out)
 rendered=json.dumps(record,ensure_ascii=False,indent=1)+'\n';path=M/'ROOM_STUDIES_017.json'
 if o.check:assert path.read_text()==rendered
 else:path.write_text(rendered)
 print(summary)
if __name__=='__main__':main()
