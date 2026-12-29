"""Bind local Blender +Z cutaways to the 24 fps camera records."""
from build import D,W,G,V,read,put,sha,decode,encode,digest,np,json,sys
parts=read(W/'parts/index.json')
index=read(G/'index.json')
data=read(V/'inside.json')
master=read(D/'logs/UCL_011.json')
sites={i['id'][2:]:i for i in read(D/'atlas/register.json')['sites']}
assert data['sha256']==master['sha256']
shots={s['id']:s for s in data['shots']}
walks={s['id']:s for s in data['walks']}
plates=[]
stock={}
def add(key,title,zh,ref,part,camera,rect,focus,width,cut,angle,steps,tours,note):
 site=sites[ref];ids=['B%02d'%p for p in part]
 assert site['part'] in ids and camera in shots
 for q in [focus,site['at']]:
  assert np.all(np.greater_equal(q,rect[:3]) & np.less_equal(q,rect[3:])),(key,q,rect)
 assert rect[2]<min(steps) and max(steps)<rect[5] and cut in steps
 tracks=[]
 for tid,cue in tours.items():
  t=walks[tid]; p=V/t['file']
  rows=np.fromfile(p,'<f4').reshape(-1,36)
  assert not t['jumps'] and len(rows)==t['frames']
  eye=rows[:,32:35];m=rows[:,:16].reshape(-1,4,4).transpose(0,2,1)
  unit=m[:,3,:3]
  assert np.max(abs(np.linalg.norm(unit,axis=1)-1))<.0001
  assert np.min(eye-np.asarray(rect[:3]))>0 and np.max(eye-np.asarray(rect[3:]))<0,(key,tid,eye.min(0),eye.max(0))
  # millimetres, unit view vector and the horizontal projection scale
  packed=np.rint(np.column_stack([eye*1e3,unit*1e4,np.linalg.norm(m[:,0,:3],axis=1)*1e4])).astype(int)
  err=np.linalg.norm(packed[:,:3]*.001-eye.astype(float),axis=1).max()
  assert err<.00088
  stock[tid]=dict(id=tid,title=t['name'],length=t['length'],frames=t['frames'],file=t['file'],sha256=sha(p),samples=packed.ravel().tolist(),error=round(float(err),7))
  tracks.append([tid,cue])
 plates.append(dict(key=key,title=title,zh=zh,site=site['id'],parts=ids,camera=shots[camera],box=rect,focus=focus,span=width,cut=cut,angle=angle,stops=steps,tours=tracks,note=note))
add('pit','Orchestra pit','乐池与舞台','bloomsbury-theatre-orchestra-pit',[13],2084,[-15,52,-1,15,98,19],[-1,73,2.3],24,4.63,[-21,47],[2.96,4.63,7,9.3,14,18.5],
 {1215:'沿台口下到键盘席',1213:'第一排与观众席',114:'从 Gordon Street 进剧院',115:'从门厅上楼座'},
 '看台口的两道圆弧。沿橙线下到乐池，切到 2.96 m 观察谱架与乐手席的净距。')
add('studio','Bloomsbury Studio','黑匣子与咖啡厅','bloomsbury-studio',[13],1342,[-26,59,-4,21,99,17],[8,78,-1.64],22,.1,[31,56],[.1,2,3.96,6.6,16],
 {1209:'入地下黑匣子',1208:'咖啡厅窗边',1210:'街道与露台楼梯',1211:'侧廊与平台',1212:'穿过咖啡厅'},
 '下层黑匣子与上层咖啡厅共用同一建筑体量。抬高切面可看到楼梯在门厅转折。')
add('library','Donaldson','主图书馆','main-library',[5],2033,[-18,1,-1,18,56,21],[0,36,7.3],47,10.8,[29,50],[3.4,7.67,10.8,14.5,20],
 {92:'从柱廊进入阅览室',1030:'穿过两侧书架',94:'从借阅台上楼'},
 '橡木书架决定了阅览室的节奏。切面降低至 7.67 m，观察地台与中间的通道。')
add('octagon','The Cloisters','八角厅与回廊','octagon-gallery',[5],700,[-55,1,-2,55,27,17],[0,14,1.4],108,3.55,[-11,58],[2.75,3.55,5.6,9.8,16],
 {93:'从北回廊到八角厅',96:'从南回廊到八角厅',94:'转入楼梯间'},
 '两条回廊在八角厅交会。拖开视野，从这里向两端看去。')
add('bentham','Jeremy Bentham Room','杰里米·边沁厅','jeremy-bentham-room',[5,6],714,[-23,12,-1,22,55,19],[0,44,2.2],36,3.65,[-28,51],[2.6,3.65,6.6,10.1,18],
 {95:'从八角厅到露台门'},'从八角厅进入长厅，留意靠露台一侧门洞与廊道的位置关系。')
add('garden','Garden Room','花园厅','garden-room',[5,6],711,[24,13,-1,67,54,17],[51.25,36,1.7],21.4,3.7,[22,53],[2.64,3.7,6.9,12.2,16],
 {1054:'窗边与三角钢琴',97:'从日式庭院进入'},'沿庭院一侧的窗列进入，观察室内的钢琴与抬高的平台。')
add('hub','Graduate Hub','研究生自习区','graduate-hub',[5],1734,[51,-7,-1,69,25,10],[62,11,1],26,2.64,[-35,56],[2.64,4.9,8.9],
 {1117:'安静自习区',1115:'南侧连廊',1116:'Print Room Café',1118:'电脑区',1119:'茶水间',1120:'研讨室'},
 '由连廊向里，安静阅读、讨论与茶水区沿同一条通道展开。')
add('refectory','Wilkins Refectory','主楼食堂','lower-refectory',[6],1600,[-17,22,-4,17,66,5],[0,43,-2.6],40,-1,[-22,46],[-1,1.4,3,4.6],
 {1125:'从回廊到取餐区',1126:'穿过两条长桌通道',1127:'用餐区入口'},
 '室外露台之下是餐厅。先看长桌的排列，再沿着取餐区转一圈。')
add('student','Student Centre','学生中心','student-centre',[7],2015,[12,44,-9,57,96,26],[34,69,3.4],54,6,[33,49],[-5.2,-1.5,2.52,6,10,13.48,17.39,21.4,25.5],
 {99:'从街道进入中庭',100:'中庭楼梯与顶层',98:'地下静思室',1166:'B1 与学习区',1161:'2.04 电脑房',1162:'2.03 小组讨论',1163:'2.07 北侧',1164:'3.03 电脑房',1165:'顶层学习区'},
 '中庭贯穿多个楼层。跟随第二条路线逐层上升，比较各层开口与楼梯落点。')
add('science','Science Library','科学图书馆','science-library',[8],922,[128,-57,-.5,178,-5,24],[153,-30,1.35],52,3.23,[37,50],[3.23,6.51,10.19,13.78,17.46,23],
 {101:'从 Malet Place 上楼',1168:'一层学习舱',1169:'研究生学习区',1170:'医学书架',102:'数学藏书区',1171:'De Morgan',1172:'高层电脑区'},
 '从 Malet Place 进入，沿垂直交通核到达各层。分区复原，楼外相邻街景已隐藏。')
add('archaeology','Archaeology','考古图书馆','archaeology-library',[9],952,[49,107,-1,80,167,31],[61,138,18.6],59,20.5,[-57,51],[2.6,6.15,9.85,13.45,17,20.5,24.3,30],
 {103:'从 Gordon Square 上楼',1178:'505 入口',1179:'506 走道',1180:'Kenyon Study Room',1181:'阅览桌与藏书'},
 '考古图书馆在高处。切面到 20.50 m 时可沿书架辨认 505、506 与 Kenyon 自习室。')
add('ioe','Newsam Library','教育学院 · Newsam','newsam-library',[9],972,[286,175,-2,395,247,36],[330,209,4.8],71,6.8,[-28,52],[2.5,4.5,6.8,10.6,14.4,18.6,34],
 {105:'三层之间的楼梯',104:'从 Bedford Way 进入',1188:'咨询台与教学资源',1182:'IOE Café',1184:'从餐厅到图书馆'},
 '切换三层之间的楼梯路线，观察图书馆内部阅览平台与建筑入口的错层。')
add('institute','The Institute Bar','教育学院 · 酒吧','the-institute-bar',[9],969,[370,152,-2,429,205,35],[411,180,4.7],34,6.49,[37,50],[2.55,4.28,6.49,10.45,34],
 {1186:'厨房、吧台与沙发',1185:'从 Thornhaugh 街进入',1187:'转向台球桌',1183:'Canteen on the Concourse'},
 '沿吧台的长边进入，走到另一端的休息区。餐厅在另一段廊道上。')
add('cruciform','Cruciform','十字楼','cruciform-building',[10],856,[-42,-156,-4,37,-79,43],[0,-97.4,1.8],38,4,[-35,46],[-.2,2.85,4,6.5,9.25,14,42],
 {1198:'上八级台阶至门厅',1197:'门廊前的坡道',1199:'门厅到 102',1200:'101 研讨室',1201:'第二段折返楼梯',90:'门厅下到 Hub',1206:'通往阅览区',91:'安静阅览区',1202:'B304 入口',1203:'B304 讲台',1204:'B404 中央通道',1205:'地下讲堂',1207:'玻璃研讨室'},
 '从 Gower Street 一侧进入。地下学习区、旧病房方向的讲堂与门厅楼梯分别有漫游路线。')
add('maths','Mathematics','数学系 · 500','mathematics-500',[11],1456,[-94,68,-1,-58,100,34],[-73,86,19.55],31,21.27,[-30,53],[2.3,5.8,9.2,13.1,17.45,21.27,24.7,28.1,31.4,33.6],
 {1025:'500 讲堂与阶梯',1024:'从四楼到五楼',1023:'从街道到四楼',1082:'教师与博士生区',1026:'505 讲堂',1090:'阁楼下的辅导室'},
 '同一栋楼里有学生活动空间和讲堂。降低切面至 13.10 m，查找 Phineas。')
add('phineas','Phineas','学联 · Phineas','phineas',[11],1515,[-94,68,-1,-58,100,34],[-76,78.8,11.6],37,13.1,[25,54],[2.3,5.8,9.2,13.1,17.45,21.27,24.7,31.4,33.6],
 {311:'舞台到体育休息区',314:'从街道上楼',310:'Gordon’s Café',313:'咖啡厅入口',312:'The Hanger'},
 '从舞台经过吧台到休息区。选择楼梯路线，回看它与 Gordon Street 街道的连接。')
add('huntley','The Huntley','学联 · The Huntley','the-huntley-fireplace',[11],1998,[-105,-71,-.2,-87,-39,16],[-97,-46.5,4.52],14,5.96,[-32,47],[2.35,3.16,5.96,9.5,15],
 {315:'卡座、楼梯与壁炉',316:'楼上餐桌',317:'楼下吧台',319:'从街角进门'},
 '先看楼上的壁炉，再把切面降至 2.35 m。沿橙线从楼下卡座回到楼上的座席。')
add('physics','Physics & Astronomy','物理与天文 · A1/3','physics-astronomy',[12],1430,[-72,26,-1,-43,65,26],[-56.7,39,18.05],22,19.8,[28,56],[2.24,4.13,7.8,11.46,15.67,19.8,25.4],
 {1065:'A1/3 阶梯长凳',305:'从 Gower Court 进入',306:'E 层长廊',307:'实验室楼梯',1068:'C 层教学实验室'},
 '进入阶梯讲堂后切到平面，观察排椅、墙面开口和过道，再切换到实验室楼层。')
add('massey','Harrie Massey','E28 讲堂','harrie-massey-lecture-theatre',[11,12],1404,[-87,50,-2,-47,80,14],[-73,70.1,1.28],30,3.5,[28,52],[2.44,3.5,6.76,10.55,13.5],
 {1058:'从中门到讲台',1093:'从物理楼过来'},
 '两组独立导出的建筑在这里拼接。选择第二条路线，观察讲堂与物理楼的通行关系。')
add('terrace','Wilkins Terrace','主楼露台与餐厅楼梯','wilkins-terrace',[6,5],1611,[-44,11,-5,8,69,22],[-22,42,1.6],49,4.5,[-41,53],[-1,2.85,4.5,7.25,13.5,20],
 {1121:'北回廊下到食堂',1122:'从 Gordon Passage 下楼',1123:'通向北回廊',1124:'边沁厅到楼下餐厅'},
 '露台旁有几条向下通往餐厅的路线。随视点降低切面，看看庭院下方的餐厅如何与露台接合。')
add('japan','Japanese Garden','日式庭院与下沉平台','japanese-garden',[6,5],1683,[-12,12,-4,58,63,18],[32,37,1.45],44,5.54,[35,54],[-.85,2.76,3.77,5.54,9.3,16],
 {1195:'日本纪念碑与雕塑',106:'露台与花园厅',1194:'南回廊到平台',1196:'从上层露台向下',1128:'从庭院下到取餐区',1129:'采光井与食堂'},
 '从纪念碑轻转视角，观察庭院、长阶和周边开口。沿第五条路线可以从花园走到主楼下面。')
add('gym','TeamUCL Gym','健身房与剧院上层','teamucl-gym',[13],564,[-17,54,-3,23,99,24],[2,67,16.2],36,17.65,[-26,56],[.25,3.8,6.3,9.9,13.7,17.65,20.1,23.5],
 {1131:'长凳与力量训练区',1130:'从街道上到健身房'},
 '训练区在剧院上方。沿第二条路线爬升，选择平面视图查看出入口之间的高差。')
book=dict(source=data['source'],sha256=master['sha256'],credit=index['credit'],fps=24,plates=plates,tracks=stock,files={p['part']:p['file']for p in parts},parts={p['part']:p['sha256'] for p in parts})
out=W/'book.js'
if '--check'not in sys.argv:put(out,encode('SectionBook',book))
assert out.read_text()==encode('SectionBook',book)
print(len(plates),len(stock),sum(t['frames']for t in stock.values()),round(sum(t['length']for t in stock.values()),2),max(t['error']for t in stock.values()))
