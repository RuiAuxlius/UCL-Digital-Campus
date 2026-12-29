"""Connect 4K location stills to the cut and to IDs in UCL London's guide.
Keep this record external, so a local browser needs no network or local server.
"""
from pathlib import Path
import json,sys,hashlib
D=Path(__file__).resolve().parents[1];T=D/'video/Campus';L=D/'logs';B=D/'viewer/build'
import venue_plan16
L=venue_plan16.logdir(L)
MODEL='UCL_016' if venue_plan16.selected()else'UCL_015'
NAME={
 6011:('布卢姆斯伯里上空','Bloomsbury'),
 6014:('十字楼','Cruciform Building'),
 6021:('雨后主庭院','Main Quad'),
 6022:('威尔金斯楼','Wilkins Building'),
 6024:('科林斯柱头','The Portico'),
 6034:('八角厅上方','The inner dome'),
 6037:('唐纳森阅览室','Donaldson Reading Room'),
 6043:('物理系 E28 讲堂','Harrie Massey Lecture Theatre'),
 6057:('日本花园','Japanese Garden'),
 6061:('高尔街南门','South Gate'),
 6066:('通往达尔文讲堂','Stairs to Darwin B40'),
 6076:('背光材料柜','Institute of Making'),
 6081:('戈登广场','Gordon Square'),
 6085:('教育学院','20 Bedford Way'),
 6093:('学生中心阶梯','Student Centre'),
 6101:('东校区水岸','UCL East'),
 6102:('马什盖特','Marshgate'),
 6103:('中庭与《盖娅》','The atrium and Gaia'),
 6115:('剧院门口','Bloomsbury Theatre'),
 6121:('乐池与舞台','The orchestra pit'),
 6123:('键盘前的谱架','At the keyboard'),
 6126:('穹顶和校旗','The dome at dusk'),
 6127:('回到主庭院','Main Quad at dusk')}
if venue_plan16.selected():
 NAME.update({
  6048:('三叶结与黑板','Mathematics 706'),
  6051:('边沁厅','Jeremy Bentham Room'),
  6091:('戈登街立面','Student Centre from Gordon Street'),
  6094:('学生中心天窗','The atrium roof'),
  6116:('剧院门厅','Theatre foyer'),
  6124:('从舞台望向观众席','From the stage'),
  6125:('从楼座望向乐池','Above the stalls')})
def digest(p):
 with p.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def load(f):return json.loads(f.read_text('utf-8'))
def results():
 edit=load(L/'LectureCameras15.json');photo=load(L/'LectureGallery15.json')
 assert photo['edit']==digest(L/'LectureCameras15.json')
 assert sorted(NAME)==sorted(map(int,photo['photographs']))
 sites={}
 for east,folder,campus in ((False,B/MODEL/'bloomsbury','West'),(True,B/'east','East')):
  src=load(folder/'inside.json')
  assert src['sha256']==edit['sources'][campus]['sha256']
  sites[east]={type_:{q['id']:q for q in src[type_]}for type_ in ('shots','walks')}
 images=[];moves=[]
 for r in edit['items']:
  k=r['shot'];source=r['rule'];site=sites[r['east']]
  kind='walks' if len(source)==3 else 'shots'
  x=site[kind][source[0]]
  key=source[0];at=source[1]if kind=='walks'else 0
  assert not at or 1<=at<source[-1]<=x['frames']
  move=dict(shot=k,chapter=r['section'],start=r['first'],length=r['end'],u=key,walk=kind=='walks',east=r['east'],at=at,
    label=r['label'],mm=r['mm'])
  moves.append(move)
  if k not in NAME:continue
  f=photo['photographs'][str(k)];img=D/f['path'];expect=photo['files'][f['path']]
  assert img.is_file()and digest(img)==f['sha256']==expect['sha256'] and expect['pixels']==[3840,2160]
  assert f['chapter']==r['section'] and r['first']<=f['frame']<r['first']+r['end']
  images.append(dict(**move,zh=NAME[k][0],en=NAME[k][1],frame=f['frame'],image='../../'+f['path']))
 assert len(images)==(30 if venue_plan16.selected()else 23) and len(moves)==84 and {t['chapter']for t in images}==set(range(1,13))
 return dict(images=images,moves=moves)
def write(check):
 result=results();p=T/'stills.js'
 data='window.LECTURE_IMAGES='+json.dumps(result,ensure_ascii=False,indent=1)+';\n'
 if not check:p.write_text(data,encoding='utf-8')
 assert p.read_text(encoding='utf-8')==data
 print('Verified',len(result['images']),'4K stills',len(result['moves']),'camera or walk sources')
if __name__=='__main__':write('--check'in sys.argv)
