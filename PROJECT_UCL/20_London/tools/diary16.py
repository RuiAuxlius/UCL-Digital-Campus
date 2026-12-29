"""Snapshot verifiable work between releases. Manually invoked, no background tasks.
The previous checkpoint is retained before its first replacement. The signed
player and the editable master progress separately. Run studio_state.py after
the final release audit, or this script with --read to inspect only.
"""
from pathlib import Path
import sys,json,datetime,hashlib,argparse,os
D=Path(__file__).resolve().parents[1];P=D.parent;M=P/'00_Project_Management'
L=D/'logs';H=L/'Halls16';STAGE=P/'17_Exports/London/Workshop'
S=M/'PROJECT_STATE.json';CHECK=D/'CHECKPOINT.json'
def sha(f):
 with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def load(f):return json.loads(f.read_text())
def write(f,text):
 t=f.with_suffix(f.suffix+'.pending')
 t.write_text(text);t.replace(f)
def string(d):return json.dumps(d,ensure_ascii=False,indent=1)+'\n'
def snapshot(a):
 now=datetime.datetime.now(datetime.timezone.utc)
 last=load(S);assert last==load(CHECK)
 master=load(L/'UCL_016.json');actual=P/'10_Master_Scenes/UCL_016.blend'
 reopened=load(L/'UCL_016_open.json');traces=load(L/'UCL_016_walk.json')
 assert master['sha256']==reopened['sha256']==traces['sha256']
 assert not (reopened['missing'] or reopened['library_links'] or traces['events'])
 movie=H/'C8'
 assets={}
 def note(file,log):
  r=load(log);h=sha(file)
  assert h==r['sha256'],file
  assets[str(file.relative_to(P))]=dict(sha256=h,bytes=file.stat().st_size,report=str(log.relative_to(P)))
 note(actual,L/'UCL_016.json')
 for entry in ['film_lectures','TallMaster16','Overtones/Print16']:
  q=H/(entry+'.json');note(D/load(q)['file'],q)
 for name,key in [('C8 Edit','C8/Edit'),('Gordon Street at Noon','Sunroom'),('Upper Landing','Reflection'),('Horseshoe','C8/Horseshoe')]:
  note(STAGE/(name+'.blend'),H/(key+'.json'))
 for name,key in [('Mezzanine','Mezzanine'),('High Windows','Windows'),('Circle Slips','Circle'),('House Lights','Panel')]:
  f=STAGE/(name+'.blend');g=H/(key+'.json')
  if f.exists() and g.exists():note(f,g)
 for j in (2,4,7):
  g=H/f'Tracks/Roll{j}.json'
  if g.exists():note(STAGE/'Three Interiors'/load(g)['file'],g)
 for file,report in [('proofs/Halls/C8/Gordon Street.mp4',movie/'Gordon.json'),('score/Evening Bell.wav',D/'score/Evening Bell.print.json')]:
  if report.exists():note(D/file,report)
 halls={}
 if (H/'RoomModels.json').exists():
  rooms=load(H/'RoomModels.json')
  assert set(rooms)=={'Mezzanine','Windows','Circle','Panel'}
  for key,item in rooms.items():
   src=H/(key+'.json')
   assert item['source']==load(src)['sha256']
   report=H/f'Mobile{key}.json'
   foot=H/f'Walk{key}.json'
   g=STAGE/'Rooms'/item['file']
   assert sha(g)==item['sha256'] and sha(g.with_suffix('.json'))==item['metadata']
   unit=dict(source=str(g.relative_to(P)),sha256=item['sha256'])
   if report.exists()and foot.exists():
    v=load(report);w=load(foot)
    bank=D/'sections/rooms/banks'
    assert v['source']==w['source']==item['sha256']
    assert sha(bank/f'{key}.js')==v['file']
    assert sha(bank/f'{key}Field.js')==w['asset']
    unit.update(triangles=v['triangles'],walkable=w['walkable'],lamps=w['lamps'],
        runs=len(w['routes']),distance=round(sum(r['distance']for r in w['routes']),3))
   halls[key]=unit
 vols=[]
 for i in (1,2,3):
  rec=movie/f'Location{i}.json'
  note(STAGE/'C8'/load(rec)['name'],rec)
  vols.append(sha(rec))
 root=D/'tmp/films/C8/cycles/print'
 checked=[];stale=[];marks=[];readings=[]
 render=sha(D/'tools/c8render16.py')
 for j in range(1,9):
  counts=0
  for i in range(1,73):
   f=root/f'{j:02d}/F{i:03d}.json'
   if not f.exists():continue
   m=load(f);k=m['state'];p=f.with_suffix('.png')
   if not (p.exists() and k['volume']==vols[0 if j<=3 else 1 if j<=5 else 2] and k['index']==render
       and k['frame']==i and k['shot']==j and k['engine']=='CYCLES' and k['depth']==16 and k['mode']=='print'
       and k['dimensions']==[2048,858]and k['spp']==16 and p.stat().st_size==m['bytes'] and sha(p)==m['sha256']):
    stale.append([j,i]);continue
   counts+=1;checked.append(m['sha256']);readings.append(m['seconds'])
  marks.append(counts)
 assert len(checked)==len(set(checked))
 alternate=[];tracks={}
 for j in (2,4,7):
  g=H/f'Tracks/Roll{j}.json'
  if not g.exists():continue
  film=load(g);n=0;opens=[];times=[];present=[]
  for i in range(1,73):
   f=D/f'tmp/films/Interiors/print/{j:02d}/F{i:03d}.json'
   if not f.exists():continue
   m=load(f);k=m['state'];p=f.with_suffix('.png')
   if not(p.is_file()and k['camera']==sha(g)and k['volume']==film['sha256'] and k['code']==sha(D/'tools/live17.py')
     and k['frame']==i and k['shot']==j and k['depth']==16 and k['mode']=='print' and k['dimensions']==[2048,858]
     and p.stat().st_size==m['bytes']and sha(p)==m['sha256']):
    stale.append(['Interiors',j,i]);continue
   if 'open_gate'in m:
    mask=D/f'tmp/films/Interiors/perforations/{j:02d}/F{i:03d}.png'
    v=m['open_gate']
    if not(mask.is_file()and sha(mask)==v['edges']and v['capture']['state']['dimensions']==[2048,1152]
       and v['scope_lines']==[147,1005] and v['projection_error_px']<.0025):
     stale.append(['Gate',j,i]);continue
    opens.append(v['uncompressed_rgb48be']);times.append(m['seconds']);present.append(i)
   n+=1;alternate.append(m['sha256'])
  tracks[str(j)]=dict(file=film['file'],gates=len(film['gates']),pixel_error=film['pixel_error'],printed=n,open_frames=len(opens),
   seconds=round(sum(times),3),missing=[i for i in range(1,73) if i not in present])
  assert len(opens)==len(set(opens))
 assert len(set(checked+alternate))==len(checked)+len(alternate)
 release=D/'Explore/UCL London.app/Contents/Resources/Origin.json'
 installed=load(release)if release.exists()else None
 chapters={}
 for j in [5,9,12]:
  proof=H/f'OpenHouse/Chapter {j:02d}.json'
  if not proof.is_file():continue
  q=load(proof);part=D/q['excerpt']
  assert q['report']['unique']==q['report']['frames']==576
  assert sha(part)==q['report']['sha256']
  chapters[str(j)]=dict(file=part.relative_to(P).as_posix(),frames=576,sha256=q['report']['sha256'])
 progress=dict(chapter_samples=chapters,open_house=halls,interiors=tracks,utc=now.isoformat(),files=assets,model=master['sha256'],installed_version=installed.get('version')if installed else None,
   sites=vols,cycles=dict(total=576,checked=len(checked),sha256=hashlib.sha256(''.join(checked).encode()).hexdigest(),
   takes=marks,invalid=stale,render=render,seconds=round(sum(readings),3)),plan='20_London/tests/Production16/Batches.json')
 print(progress['utc'],progress['installed_version'],marks,progress['cycles']['seconds'],'stale',stale[:4],flush=True)
 if a.read:return
 history=M/'production';history.mkdir(exist_ok=True)
 stamp=now.strftime('%Y%m%dT%H%M%SZ')
 dst=history/('Halls-'+stamp+'.json')
 assert not dst.exists()
 write(dst,string(progress))
 if 'halls'in last:return
 if not (history/'Earlier.json').is_file():write(history/'Earlier.json',S.read_text())
 out=last.copy()
 out.update(current_master=str(actual.relative_to(P)),phase='Bloomsbury • 三处室内与校园影片',
            time_utc=progress['utc'],work_in_progress=progress,current_record=str(dst.relative_to(P)),
            checkpoint_note='current_master is the recovered 016 editing file. Earlier release entries refer to the prior signed bundle. See work_in_progress for the independently checked active files.',
            next=a.step)
 doc=string(out)
 for f in (S,CHECK):write(f,doc)
 next_up='# PROJECT UCL　·　制作中\n\n[校园母版 016](../10_Master_Scenes/UCL_016.blend)　·　[放映单](../放映单.html)　·　[课间](../20_London/video/Campus/index.html)　·　[实景机位](../20_London/fronts/Viewfinder.html)　·　[本次检查](production/'+dst.name+')\n\n'
 next_up+=f"截至 {now.strftime('%Y-%m-%d %H:%M UTC')}，《一张票》逐张核对了 {len(checked)} / 576 帧。八个镜头各 72 帧。当前安装的 UCL London 为 {progress['installed_version']}，编辑用 016 另存。\n\n"
 if (movie/'Gordon.json').exists():next_up+='[学生中心 · 9 秒有声印片](<../20_London/proofs/Halls/C8/Gordon Street.mp4>)　·　[《七点半》原声](<../20_London/score/Evening Bell.m4a>)　·　[镜头表](../20_London/logs/Halls16/Seven/Camera.json)\n\n'
 if halls:next_up+='[Open House 独立漫游](../20_London/sections/rooms/index.html)　·　[剧院乐池](../20_London/sections/rooms/index.html#3209)　·　[四份 GLB](../17_Exports/London/Workshop/Rooms)\n\n'
 if tracks:next_up+='《门里》有三组补拍，输出 '+str(len(alternate))+' / 216 帧。另五镜沿用《一张票》原始底片。请打开[精修看图页](../20_London/fronts/Details.html)按角度检查。\n\n'
 if tracks:
  next_up+='| 镜头 | 已核对的 16∶9 原帧 | 计算时间 | 下一张 |\n|---|---|---|---|\n'
  for key,label in [('2','Student Centre'),('4','Jeremy Bentham Room'),('7','Bloomsbury Theatre')]:
   if key not in tracks:continue
   qt=tracks[key];following=qt['missing']
   next_up+=f"| {label} | {qt['open_frames']} / 72 | {qt['seconds']:.1f} 秒 | {following[0] if following else '完成'} |\n"
  next_up+='\n'
 if chapters:
  next_up+='[三处对照](../20_London/Filming017.md)　·　'+'　·　'.join(f"[第 {num} 章](<../{c['file']}>)"for num,c in chapters.items())+'\n\n'
 next_up+='\n'.join(str(i+1)+'. '+v for i,v in enumerate(a.step))
 next_up+='\n\n断点续算前先检查日志和活动进程，避免重复写入同一批图。模型与影片保留各自使用的源版本。分批命令在 [Batches.json](../20_London/tests/Production16/Batches.json)。\n'
 write(M/'NEXT_ACTIONS.md',next_up)
 with (M/'CHANGELOG.md').open('a')as stream:
  stream.write('\n* '+now.strftime('%Y-%m-%d %H:%M UTC')+'　'+a.note+f' [制作记录](production/{dst.name})\n')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--read',action='store_true')
 p.add_argument('--note',default='')
 p.add_argument('--step',action='append',default=[])
 a=p.parse_args()
 if not a.read:assert a.note and a.step
 snapshot(a)
