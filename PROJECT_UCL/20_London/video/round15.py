"""UCL in the Round. A phone companion for Between Lectures.
Six rectilinear 3D exposures share exactly one position, time, entrance pose
and sky. All directions include an overlap, checked before delivery. Most
stations are at eye height. The aerial and high theatre views are identified.
"""
from pathlib import Path
import math,json,sys,hashlib,argparse,subprocess as sp,io,shutil,itertools,tempfile
import numpy as np
from PIL import Image
import lecture_cameras15 as A,lecture_type15 as typ,lecture_scout15 as lens
from lecture_cameras15 import D,L,V,T,W,J,P,B,C,near15,east,data
from pressure import wait_for_view
W=D/('tmp/films/InTheRound16' if A.VENUES else 'tmp/films/InTheRound');NEG=W/'negative';RECORD=L/'RoundCameras15.json'
RAYS=['front','right','back','left','up','down']
# Columns of each camera basis in a shared local frame (right, forward, up).
# Horizontal rays look clockwise from the model's local Y. Top and bottom
# keep the same right axis. The lower edge of the top view touches front.
AXES=np.asarray([
 [(1,0,0),(0,0,1),(0,1,0)],
 [(0,-1,0),(0,0,1),(1,0,0)],
 [(-1,0,0),(0,0,1),(0,-1,0)],
 [(0,1,0),(0,0,1),(-1,0,0)],
 [(1,0,0),(0,-1,0),(0,0,1)],
 [(1,0,0),(0,1,0),(0,0,-1)]],float)
HALF=1.095  # tan(vertical fov / 2), also tan(square crop fov / 2)
FF=P.FF
STATIONS=[
 (6021,'雨后主庭院','Main Quad','转回身，钟楼下就是高尔街入口。'),
 (6026,'柱廊台阶','On the steps','向身后看柱廊，低头看台阶和栏杆。'),
 (6031,'弗拉克斯曼雕塑廊','Flaxman Gallery','抬头看穹顶。转过雕塑，找通往阅览室的门。'),
 (6037,'唐纳森阅览室','Donaldson Reading Room','从两排长桌中间往前看，挂钟在拱顶下。'),
 (6052,'校园食堂','Lower Refectory','隔着一排红色座位能找到环形吊灯。'),
 (6056,'日本花园','Japanese Garden','在墙和树中间找主楼的穹顶。'),
 (6061,'高尔街南门','South Gate','抬头看门额，再回头看街对面的建筑。'),
 (6062,'木门内侧','Inside South Gate','格栅下面的长廊沿高尔街向校园深处延伸。'),
 (6063,'马利特巷','Malet Place','沿着湿石板路看向托灵顿街，转身看南院。'),
 (6065,'达尔文楼入口','Darwin reception','看看扶手、阶梯，以及台阶尽头的入口。'),
 (6066,'达尔文楼楼梯','The B40 stairs','视线沿着扶手向下，跟着绿色的讲堂指示牌。'),
 (6067,'达尔文讲堂','Darwin B40','回望观众席，从台阶看各排座位的高差。'),
 (6073,'科学图书馆','Science Library','从上层书架之间往下看。'),
 (6075,'材料样本库','Institute of Making','在发光的陈列柜前转一圈，看梯子和工作台。'),
 (6077,'工坊工作区','The workshop','顺着楼梯看过去，黄色的起重机在上方。'),
 (6078,'托灵顿街入口','Malet Place Gates','从门灯的高度俯看入口和街道。'),
 (6012,'拉姆齐宿舍','Ramsay Hall','蓝色铁门与雨篷正对着街道。'),
 (6014,'十字楼','Cruciform Building','看看红砖楼翼之间的落客区和对面的校园。'),
 (6043,'物理系讲堂','Harrie Massey E28','从过道回望讲台，也可以抬头看灯。'),
 (6047,'数学系楼梯间','Mathematics','沿木扶手看向上层平台。'),
 (6083,'考古图书馆','Archaeology Library','从书架端头看向铺着红毯的通道。'),
 (6086,'教育学院大堂','IOE · Bedford Way','沿门禁的方向找混凝土楼梯和上层平台。'),
 (6093,'学生中心','Student Centre','从一层看向大阶梯和天窗。'),
 (6103,'东校区的地球','Marshgate · Gaia','从高处看《盖娅》和围绕中庭的楼层。'),
 (6104,'水岸步道','Waterworks River','隔河寻找另一座校舍。'),
 (6112,'亨特利酒吧','The Huntley','围绕壁炉和长椅观察室内陈设。'),
 (6113,'菲尼亚斯酒吧','Phineas','从吧台望向表演区。'),
 (6115,'剧院门口','Bloomsbury Theatre','抬头看雨篷上的发光字，再回看街面。'),
 (6121,'乐池上方','Above the pit','俯看乐池和钢琴，转回身找池座的曲线。'),
 (6123,'在键盘前','At the keyboard','找出鼓组、琴盒和第一排红色座椅。'),
 (6127,'亮灯的主庭院','The Quad at dusk','回到出发的地方，抬头看校旗。'),
 (6011,'布卢姆斯伯里上空','Above Bloomsbury','从高处辨认穹顶、教学楼和周围街道。')]
# Avoid arbitrary seams at the edge of the screen. Switch stations only
# after the selected site's six pictures have passed all checks.
if A.VENUES:
 for before,where in [
   (6052,(6051,'边沁厅','Jeremy Bentham Room','沿着成排的座椅，找拱窗和讲台。')),
   (6093,(6091,'学生中心入口','Gordon Street','转过身，看看入口玻璃映出的街景。')),
   (6127,(6124,'舞台边缘','On stage','站到演奏者身边，向上看楼座的弧线。'))]:
  STATIONS.insert(next(i for i,s in enumerate(STATIONS)if s[0]==before),where)
OMIT=set()
FRAC={6021:.77,6062:.78,6063:.63,6066:.58,6075:.48,6123:.42,6103:.5,6011:.57}
def paint_group(sec):return 10 if east(sec)else 1
def stage(sec):return NEG/('East' if east(sec)else 'West')
def gates(row,frame):
 # Keep a single pupil for all six orientations and preserve the source
 # near and far planes. Recompute both projection and inverse in float64.
 raw=np.fromfile(A.stage(row['section'])/row['file'],'<f4').reshape(-1,36)[frame-1]
 v=J.triad(raw[None])[0];p=v[:3];a=v[3]
 basis=np.asarray([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
 proj=np.zeros((4,4));proj[0,0]=9./(16*HALF);proj[1,1]=1/HALF
 proj[2,2:]=v[8:10];proj[3,2]=-1.
 movies=[];maximum=0.
 for axes in AXES:
  vr,up,f=axes@basis
  assert np.linalg.norm(np.cross(f,up)-vr)<1e-7
  world=np.eye(4);world[:3,3]=p;world[:3,:3]=np.asarray([vr,up,-f]).T
  vp=proj@np.linalg.inv(world);inv=world@np.linalg.inv(proj)
  packet=np.r_[vp.T.flatten(),inv.T.flatten(),p,v[-1]].astype('<f4')
  # Project specimen rays in five directions for both precision and
  # handedness. Include the common corners between faces.
  matrix=packet[:16].astype(float).reshape(4,4).T
  for x,y in [(0,0),(1,1),(-1,-1),(-1,1),(1,-1)]:
   q=matrix@np.r_[p+f+x*vr+y*up,1.]
   difference=q[:2]/q[3]-np.array([x*9/16,y])/HALF
   maximum=max(maximum,float(np.linalg.norm(difference)))
  movies.append(packet)
 frames=np.asarray(movies)
 assert np.all(np.isfinite(frames)) and maximum<.00017 and np.ptp(frames[:,32:35],axis=0).max()==0
 return frames,p,v[3:5],maximum,float(v[9]/(1+v[8]))
def build():
 edit=A.ready();old=A.PLAN
 try:
  A.PLAN=NEG;meta={i:A.support(i)[2] for i in (1,10)}
 finally:A.PLAN=old
 shots={r['shot']:r for r in edit['items']}
 ready=[];security={r['shot']:r for r in J.load(A.CHECK)['checked']}
 for k,title,en,hint in STATIONS:
  if k in OMIT:continue
  r=shots[k];source=r['section'];cam=8000+(k-6000)
  at=1+round((r['end']-1)*FRAC.get(k,.5))
  frames,p,theta,err,near=gates(r,at)
  storage=stage(source)/f'cube{cam}.ucl';frames.tofile(storage)
  spacing=math.sqrt(1+2*HALF**2)*near
  assert security[k]['wall']>spacing+.003,(k,security[k]['wall'],spacing)
  meta[paint_group(source)]['walks'].append(dict(id=cam,frames=6,name=en,file=storage.name,length=0.,jumps=0))
  row=dict(shot=k,plate=cam,title=title,en=en,hint=hint,which=source,site=stage(source).name,
        time=round(r['seconds']+(at-1)/24.,7),position=p.tolist(),
        clock=r['first']+at-1,start=r['first'],focus=[round(math.degrees(x),6)for x in theta],
        type='walks' if len(r['rule'])==3 else 'shots',source=r['rule'][0],file=storage.name,
        original=r['sha256'],sha256=J.sha(storage),weather=r['weather'],ev=r['ev'],iron=r['iron'],gate=r['gate'],
        calibration=round(err,9),clip=round(spacing,5),wall=security[k]['wall'])
  ready.append(row)
 assert len(ready)==len({r['shot']for r in ready})
 for i,s in meta.items():J.save(stage(i)/'inside.json',s)
 stamp=dict(parent=J.sha(A.RECORD),sources=edit['sources'],edge=HALF,axes=AXES.tolist(),rows=ready)
 J.save(RECORD,stamp)
 print('Prepared',len(ready),'positions',len(ready)*6,'orientations. Largest NDC error',max(q['calibration']for q in ready))
 return stamp
def ready():
 q=J.load(RECORD)
 assert q['parent']==J.sha(A.RECORD)and q['sources']==A.source_info()
 assert np.allclose(np.array(q['axes']),AXES,atol=0.) and q['edge']==HALF
 for r in q['rows']:assert r['sha256']==J.sha(stage(r['which'])/r['file'])
 return q
ROOT=Path(__file__).resolve().parent
OUT=T/'UCL in the Round.html'
BOOK=L/'RoundPrint15.json'
AMBIENT='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
def grade(row):
 v=typ.filters(row['which'],False,still=row['shot']).split(',fade=')[0]
 return 'crop=ih:ih:(iw-ih)/2:0,'+AMBIENT+','+v+',scale=in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt601,format=yuv420p'
def profile(label):
 return W/str(label)
def raw_files(folder,row,ext):
 return [folder/(str(row['shot'])+'-'+k+'.'+ext)for k in RAYS]
def cases(stamp,rows,width,taps,quality):
 folder=profile(width);folder.mkdir(parents=True,exist_ok=True)
 manifest=folder/'prints.json';controls=J.load(manifest)if manifest.is_file()else{}
 for place in (1,10):
  group=[r for r in rows if paint_group(r['which'])==place];queue=[]
  for r in group:
   key=str(r['shot']);state=controls.get(key,{})
   ask=dict(shot=r,source=stamp['sources'][r['site']],edge=HALF,engine=stamp['sources']['engine'],
            width=width,taps=taps,colour=grade(r),webp=quality)
   files=raw_files(folder,r,'webp')
   if (state.get('request')==ask and all(f.exists()for f in files) and
           state.get('sha256')==[J.sha(f)for f in files]):continue
   queue.append((key,ask,r))
  for offset in range(0,len(queue),4):
   take=queue[offset:offset+4];jobs=[];wait_for_view()
   with tempfile.TemporaryDirectory(dir=folder)as name:
    tmp=Path(name);batch=tmp/'cubes.json'
    for key,ask,r in take:
     for n,png in enumerate(raw_files(tmp,r,'png'),1):
      jobs.append(dict(id=r['plate'],first=n,last=n,weather=r['weather'],seconds=r['time'],ev=r['ev'],
          gate=r['gate'],iron=r['iron'],taps=taps,shutter=0.,baked=False,path=str(png)))
    J.save(batch,jobs);label=folder/f'shot-{take[0][0]}.log'
    print('Full sphere',width,'on',stage(place).name,[a[0]for a in take],flush=True)
    with label.open('wb')as output:
     sp.run([B/A.binary('London'),'--job',stage(place),B/A.binary('london.metal'),str(width),batch],stderr=output,check=True,cwd=D)
    for key,ask,r in take:
     inputs=raw_files(tmp,r,'png');outputs=raw_files(folder,r,'webp')
     for src,dst in zip(inputs,outputs,strict=True):
      with Image.open(src)as im:assert im.size==(width,width*9//16)
      pending=tmp/dst.name
      sp.run([FF,'-v','error','-nostdin','-threads','1','-i',src,'-frames:v','1','-filter_threads','1','-vf',ask['colour'],
         '-pix_fmt','yuv420p','-c:v','libwebp','-quality',str(quality),'-compression_level','4','-threads','1',pending],check=True)
      pending.replace(dst)
     rec=dict(request=ask,sha256=[J.sha(f)for f in outputs],bytes=sum(f.stat().st_size for f in outputs))
     rec.update(test=edges(outputs,width*9//16))
     print(key,round(rec['bytes']/1.e6,2),'MB, 12 edge RMS median',rec['test']['median'],'worst',rec['test']['worst'],flush=True)
     controls[key]=rec;J.save(manifest,controls)
 return controls

def project(face,p,im):
 x,y,z=(p@AXES[face].T).T
 assert min(z)>0
 uv=np.array([x,-y])/z[None]/HALF
 assert np.max(abs(uv))<1.
 size=im.shape[0]
 u,v=(uv+1.)*(size*.5)-.5
 a=u.astype(int);b=v.astype(int);dx=(u-a)[:,None];dy=(v-b)[:,None]
 return (1.-dy)*((1.-dx)*im[b,a]+dx*im[b,a+1])+dy*((1.-dx)*im[b+1,a]+dx*im[b+1,a+1])
def edges(files,size):
 images=[]
 for file in files:
  with Image.open(file)as f:
   assert f.size==(size,size)
   rgb=np.asarray(f.convert('RGB'))
   images.append(rgb)
 # The same world-space directions go to two independent camera planes.
 # Report the RMS and median absolute colour error, in 8-bit channel levels.
 results=[];h=np.linspace(-1.,1.,max(257,size))[:,None]
 for i,j in itertools.combinations(range(6),2):
  a=AXES[i,2];b=AXES[j,2]
  if np.dot(a,b):continue
  p=(a+b)[None]+h*np.cross(a,b)[None]
  delta=abs(project(i,p,images[i])-project(j,p,images[j]))
  results.append(dict(a=RAYS[i],b=RAYS[j],mean=round(float(np.mean(delta)),3),
    rms=round(float(np.sqrt(np.mean(delta**2))),3),p95=round(float(np.percentile(delta,95)),3)))
 rms=[r['rms']for r in results]
 assert len(rms)==12 and np.isfinite(rms).all()
 return dict(edges=results,median=round(float(np.median(rms)),3),worst=max(rms))

def output(stamp,width,keys=None,check=False):
 import base64
 folder=profile(width);state=J.load(folder/'prints.json')
 rows=[];blind=[];margins=[];proof=[]
 for r in stamp['rows']:
  if keys and r['shot']not in keys:continue
  i=str(r['shot']);rec=state[i];ask=rec['request']
  assert ask['shot']==r and ask['source']==stamp['sources'][r['site']] and ask['engine']==stamp['sources']['engine']
  assert ask['edge']==HALF and width==ask['width'] and ask['colour']==grade(r)
  files=raw_files(folder,r,'webp')
  assert rec['sha256']==[J.sha(f)for f in files]
  if check:assert edges(files,width*9//16)==rec['test']
  margins.append(rec['test']['median'])
  if rec['test']['worst']>30. or rec['test']['median']>11.:blind.append((i,rec['test']['worst'],rec['test']['median']))
  manifest={k:r[k]for k in ('shot','title','hint','en','which','site','type','clock','source','focus')}
  rows.append((manifest,files))
  proof.append(dict(i=i,sha256=rec['sha256'],median=rec['test']['median'],max=rec['test']['worst'],samples=ask['taps']))
 assert rows
 print('Edge diagnostics',len(rows)*12,'edges',round(float(np.median(margins)),2),'code values. Review:',blind,flush=True)
 full=width>=2560 and len(rows)==len(stamp['rows'])
 html=OUT if full else folder/'preview.html'
 # Stream the panorama to disk. A literal multilingual string containing all
 # 210 WebPs would otherwise be promoted to Unicode, then tripled by replace().
 doc=(ROOT/'round_view15.html').read_text('utf-8').replace('/*DESIGN*/',(ROOT/'round_view15.css').read_text('utf-8'))
 doc=doc.replace('/*READER*/',(ROOT/'round_view15.js').read_text('utf-8'))
 doc=doc.replace('<!--ASSET_ROOT-->',''if full else'../../../../video/Campus/')
 def pieces():
  lo,hi=doc.split('/*ARCHIVE*/')
  yield lo.encode()
  yield ('{"tan":'+str(HALF)+',"size":'+str(width*9//16)+',"rooms":[').encode()
  for j,(entry,faces) in enumerate(rows):
   if j:yield b','
   yield json.dumps(entry,ensure_ascii=True,separators=(',',':'))[:-1].encode()+b',"faces":['
   for k,f in enumerate(faces):
    if k:yield b','
    yield b'"';yield base64.b64encode(f.read_bytes());yield b'"'
   yield b']}'
  yield b']}';yield hi.encode()
 if check:
  h=hashlib.sha256()
  for chunk in pieces():h.update(chunk)
  assert J.sha(html)==h.hexdigest()
 else:
  buf=folder/'publishing.html'
  with buf.open('wb')as sink:
   for chunk in pieces():sink.write(chunk)
  buf.replace(html)
 info=dict(width=width,size=width*9//16,views=len(rows),rays=6*len(rows),edges=12*len(rows),review=blind,
           master=J.sha(RECORD),optics=J.sha(A.RECORD),plates=proof,sha256=J.sha(html),bytes=html.stat().st_size)
 if full:
  index=T/'vistapoints.js'
  rows2=[dict(id=row['shot'],title=row['title'],time=row['clock'])for row,_ in rows]
  labels='window.UCL_VISTAS='+json.dumps(rows2,ensure_ascii=False,separators=(',',':'))+';\n'
  if check:assert index.read_text('utf-8')==labels
  else:index.write_text(labels,encoding='utf-8')
  info['index']=J.sha(index)
 record=BOOK if full else folder/'sample.json'
 if check:assert J.load(record)==json.loads(json.dumps(info))
 else:J.save(record,info)
 print(html,len(rows),'stations',round(info['bytes']/1e6,1),'MB',flush=True)
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('--lenses',action='store_true')
 cli.add_argument('--width',type=int,choices=[768,1024,1536,2560,3200,3840],default=2560)
 cli.add_argument('--taps',type=int,choices=[1,4,8])
 cli.add_argument('--quality',type=int,default=88)
 cli.add_argument('--only',type=int,nargs='+');cli.add_argument('--publish',action='store_true')
 cli.add_argument('--check',action='store_true')
 o=cli.parse_args()
 if o.lenses:build()
 else:
  q=ready()
  if o.publish or o.check:output(q,o.width,o.only,o.check)
  else:
   scenes=[r for r in q['rows']if not o.only or r['shot']in o.only]
   assert scenes and (not o.only or len(o.only)==len(scenes))
   cases(q,scenes,o.width,o.taps or (4 if o.width>1024 else 1),o.quality)
