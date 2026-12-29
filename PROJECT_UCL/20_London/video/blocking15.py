"""Two portals and the working spaces in between. One beat is 18 frames.
Each line binds a geographic sound perspective to a moving Blender camera,
or to a dolly specified in metres and degrees at a calibrated still station.
"""
from blocking14 import D,J,move,np,math
RATE=24
BEAT=18
PART=32*BEAT
LENGTH=PART*4
# beats, room tone, source lens / path, light, exposure (stops), pupil contacts
PLAN=[
[(5,353,(2400,.626,-.475,.134,4.,-2.1),0,.114,4),
 (3,353,(2401,.127,.414,.098,6.54,-1.2),0,.12,8),
 (7,2500,(2500,31,132),0,.185,4),
 (6,2500,(2500,329,410),0,.141,4),
 (5,2500,(2500,1261,1329),0,.071,4),
 (6,2500,(2500,1815,1901),0,.104,4)],
[(4,2503,(2480,.824,-.699,.153,-3.1,2.5),0,.11,4),
 (4,101,(2473,.486,.625,.107,4.,-1.),0,.119,4),
 (5,340,(340,102,170),0,.227,4),
 (6,340,(340,708,792),0,.191,4),
 (5,340,(340,862,933),0,.084,4),
 (4,340,(2427,.434,-.239,.277,-2.5,4.89),0,.06,8),
 (4,340,(2432,-.17,1.071,.261,7.27,1.572),0,.08,4)],
[(5,337,(2441,.681,-.899,.024,-5.52,.1),0,.013,4),
 (6,337,(2501,1244,1325),0,.041,4),
 (5,337,(2453,.141,.588,.044,6.28,1.17),0,-.042,8),
 (4,337,(2454,.05,-.715,-.088,-4.86,2.016),0,-.02,8),
 (6,337,(337,363,451),0,.021,4),
 (3,337,(2457,.257,.17,.093,2.19,-3.241),0,.035,4),
 (3,337,(2418,.096,-.236,.071,-3.747,-1.122),0,.024,4)],
[(4,2500,(2495,.943,-.266,.253,-4.814,-6.11),2,.233,4),
 (5,2503,(2482,.449,.671,.038,6.562,1.61),2,.205,4),
 (4,334,(2466,.162,.668,.093,3.85,1.73),2,.145,4),
 (5,2500,(2470,1.579,.6,.242,2.827,-1.54),3,.543,4),
 (7,2500,(2500,4260,4362),3,.389,4),
 (7,2500,(2463,-.785,-1.349,.314,-5.912,1.217),3,.528,8)]]
# A stationary reader stands in front of the standard 2466 view.
# Dolly parallel to the street and re-pan towards the same target, keeping
# the reader clear of the first two metres of the lens.
ADJUST={5223:(-2.22,0.,-10.89)}
CLOCK={5208:18.,5221:76.,5222:65.}
def build(src,folder,plan=PLAN,vertical=None):
 first_id=5301 if vertical else 5201
 adjust,timing=(vertical.ADJUST,vertical.CLOCK) if vertical else (ADJUST,CLOCK)
 opening_clip=first_id+2
 closing_clip=first_id-1+sum(map(len,plan))
 nbeats=16 if vertical else 32
 assert src.resolve()!=folder.resolve()
 folder.mkdir(parents=True,exist_ok=True)
 for f in src.iterdir():
  if f.name.startswith('route')or f.name=='inside.json'or not f.is_file():continue
  dest=folder/f.name
  if dest.is_symlink()and dest.resolve()==f.resolve():continue
  if dest.is_symlink():dest.unlink()
  if dest.exists():raise RuntimeError(dest)
  dest.symlink_to(f)
 meta=J.load(src/'inside.json')
 byid={a['id']:a for a in meta['walks']}
 used={rule[0]for leg in plan for _,_,rule,*_ in leg if len(rule)==3}
 poses={k:J.triad(np.fromfile(src/byid[k]['file'],'<f4').reshape(-1,36)) for k in used}
 views={s['id']:J.triad(p[None])[0]for s,p in zip(meta['shots'],np.fromfile(src/'bookmarks.ucl','<f4').reshape(-1,36)) if 2400<=s['id']<2500 or vertical and s['id']in vertical.EXTRA}
 focus=J.load(D/'logs/UCL_015.json')['cameras']
 stops={2401:2.81,2453:3.54,2454:3.24,2457:2.82,2418:3.52,2462:3.44,2482:2.65}
 report=[];parts=[];meta['walks']=[];cursor=0
 for group in plan:
  assert sum(g[0]for g in group)==nbeats
  leg=[]
  for beats,key,rule,weather,ev,taps in group:
   clip=first_id+len(report);n=beats*BEAT
   v=move(poses,views,rule,n)
   if vertical:vertical.lens(clip,v)
   if clip in adjust:
    x,y,a=adjust[clip];v[:,:2]+=(x,y);v[:,3]+=math.radians(a)
   raw=J.camera(v);check=J.triad(raw);assert np.isfinite(raw).all()
   ds=J.norm(np.diff(check[:,:3],axis=0));da=np.degrees(J.norm(J.wrap(np.diff(check[:,3:6],axis=0))))
   assert ds.max()<.057 and da.max()<1.84,(rule,ds.max(),da.max())
   out=folder/('cam%d.ucl'%clip);raw.tofile(out)
   name=byid[key]['name'];length=round(float(sum(ds)),4)
   meta['walks'].append(dict(id=clip,frames=n,name=name,file=out.name,length=length,jumps=0))
   t=timing.get(clip,cursor/RATE)
   report.append(dict(id=key,name=name,shot=clip,start=1,end=n,first=cursor+1,rule=rule,length=length,seconds=t,
     adjust=adjust.get(clip),frame_step=round(float(ds.max()),5),peak_degrees=round(float(da.max()),4),
     file=out.name,sha256=J.sha(out),weather=weather,ev=ev,gate=-3 if clip<=opening_clip else -1,iron=-3 if clip==closing_clip else -1,taps=taps,shutter=.344))
   leg.append(dict(id=clip,first=1,last=n,seconds=t,weather=weather,ev=ev,gate=-3 if clip<=opening_clip else -1,iron=-3 if clip==closing_clip else -1,taps=taps,shutter=.344,baked=False))
   if rule[0] in stops:
    point=list(focus[str(rule[0])]['target'])
    assert len(point)==3 and np.isfinite(point).all()
    for item in [report[-1],leg[-1]]:item.update(stop=stops[rule[0]],sharp=point)
   cursor+=n
  parts.append(leg)
 assert cursor==nbeats*BEAT*len(plan)
 J.save(folder/'inside.json',meta)
 J.save(folder/'edit.json',report)
 return report,parts
if __name__=='__main__':
 r,l=build(D/'viewer/build/UCL_015/bloomsbury',D/'tmp/films/Passage/cameras')
 print('Camera movements',len(r),sum(d['end']for d in r),max(d['frame_step'] for d in r),max(d['peak_degrees']for d in r))
