"""Make continuous tours using only verified, coincident ends of camera walks.
Compile in an isolated folder. Retain exact archived poses on the straight runs.
A short along-track brake, a level pan and an eased departure meet at each door.
The package merger keeps every authored walk. Never edit a signed installation.
"""
from pathlib import Path
import hashlib, json, argparse, math, os, sys, subprocess
import numpy as np
D=Path(__file__).resolve().parents[1]
V=D/'viewer';B=V/'build'
W={
 3001: ('从街上到乐池','Gordon Street to the orchestra pit',[114,1215],'剧院 乐池 Bloomsbury Theatre pit pitch orchestra'),
 3002: ('走上舞台','The theatre stairs to the stage',[114,1213],'舞台 Bloomsbury Theatre'),
 3003: ('去 Huntley 楼上','Gower Street to the upstairs lounge',[319,315],'The Huntley 酒吧 壁炉'),
 3004: ('午餐时间','Octagon to the Refectory via the Jeremy Bentham Room',[95,1124,1125],'JBR 食堂 Wilkins Terrace'),
 3005: ('学生中心与日本花园','Student Centre to the Garden Room',[99,106,97],'Garden Room 日本花园'),
 3006: ('五层的书架','Student Centre to the Archaeology Library',[107,103],'Gordon Square 考古 图书馆'),
 3007: ('横穿布卢姆斯伯里','Bloomsbury Theatre to the Newsam Library',[118,107,108,104],'IOE 教育学院 考古学院 Bedford Way'),
 3008: ('在大学街过马路','Cruciform to the Grant Museum Micrarium',[117,112,113],'展柜 Grant Museum'),
 3009: ('去物理讲堂','Physics E level to the front bench and demonstration',[1093,1058,1059],'E28 物理楼 Harrie Massey'),
 3010: ('去数学系上课','Physics to the fourth floor of Mathematics',[1092,1023],'数学楼 Maths 物理楼 Gower Court'),
 3011: ('去 500 讲堂','Mathematics fourth floor to lecture theatre 500',[1024,1025],'Maths 数学系 楼梯'),
 3012: ('从工程楼去自习','Engineering to the Science Library Research Grid',[342,101],'Science Library 图书馆 Malet Place'),
 3013: ('皮特里博物馆','Engineering to the Petrie pottery cases',[342,109,110],'Science Library Malet Place'),
 3014: ('戈登街日常','From the Union past the Bartlett and Chemistry to Gordon House',[395,396,397,398],'学生会 Gordon Street Student Centre'),
 3015: ('去教育学院吃午饭','IOE Canteen to the Newsam entrance',[1183,1184],'IOE 食堂 教育学院 20 Bedford Way'),
 3016: ('十字楼地下讲堂','Cruciform Hub to B404',[1205,1204],'Cruciform Building'),
 3017: ('俯瞰女王广场','Queen Square Library and Archives',[1134,1135],'图书馆'),
 3018: ('儿童健康图书馆','Guilford Street to the Child Health Library',[1132,1133],'图书馆'),
 3019: ('三个广场','Gordon Square via Woburn Square to Russell Square',[1141,1143,1154,1158],'庭院 花园 SOAS'),
 3020: ('穿过大英博物馆','Student Centre to Great Russell Street via the British Museum',[107,1141,1143,1154,1157,1002,1003],'Gordon Square SOAS 大中庭 Great Court'),
 3021: ('教学实验室','Kathleen Lonsdale Building, room 126',[1112,1113,1114],'KLB 实验课'),
 3022: ('物理楼的公共休息室','Physics to the A13 common room',[1063,1067],'Physics A13'),
 3023: ('屋檐下的习题课','Mathematics floor seven to the eaves',[1078,1090],'Maths 数学楼 八层'),
 3024: ('去日本花园','Bloomsbury Theatre through the Student Centre to the Garden Room',[118,99,106,97],'剧院 Gordon Street'),
 3025: ('考古学院到教育学院','From Gordon Square to the upper library balcony at IOE',[108,1193],'Gordon Square Bedford Way Newsam')
}
E={
 3201: ('沿河到两座中庭','Waterworks River via Marshgate to One Pool Street',[133,135],'桥 河岸'),
 3202: ('从河边进中庭','Marshgate river entrance to the atrium',[92,94],'东校区'),
 3203: ('去东校区图书馆','Marshgate escalators to East Library',[98,101],'UCL East Library'),
 3204: ('去二楼吃饭','Marshgate to the refectory',[98,105],'食堂'),
 3205: ('去北露台','Marshgate to the Project Space and terrace',[98,107,104],'东校区'),
 3206: ('去放映厅','One Pool Street to the Community Cinema',[117,121],'OPS 电影院'),
 3207: ('登上屋顶花园','One Pool Street atrium to Tower 1',[117,119,120,127],'One Pool Street OPS 露台'),
 3208: ('从中庭回宿舍','One Pool Street to the sample kitchen',[117,119,120,127,130,132],'OPS 共享厨房 示例宿舍')
}
def load(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,obj):
    tmp=p.with_suffix(p.suffix+'.pending')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf8')
    tmp.replace(p)
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/norm(v)[...,None]
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def wrap(v):return (v+math.pi)%(2*math.pi)-math.pi
def triad(pp):
    # Heading is clockwise from local Y. The roll term preserves the small
    # original shoulder sway, including at the start and end of each pivot.
    M=pp[:,:16].astype(float).reshape((-1,4,4)).transpose(0,2,1)
    F=unit(M[:,3,:3]);R=unit(M[:,0,:3])
    heading=np.arctan2(F[:,0],F[:,1]);pitch=np.arcsin(np.clip(F[:,2],-1,1))
    base=unit(np.cross(F,[0.,0.,1.]));up=np.cross(base,F)
    roll=np.arctan2(dot(up,R),dot(base,R))
    lens=np.stack([norm(M[:,0,:3]),norm(M[:,1,:3])],1)
    near=dot(M[:,2,:3],pp[:,32:35])+M[:,2,3];depth=-dot(M[:,2,:3],F)
    assert np.max(np.abs(dot(F,R)))<2.e-5 and near.min()>.001
    return np.column_stack([pp[:,32:35],heading,pitch,roll,lens,depth,near,pp[:,35]])
def camera(v):
    n=len(v);p=v[:,:3];a,b,c=v[:,3:6].T
    f=np.column_stack((np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)))
    base=unit(np.cross(f,[0.,0.,1.]))
    r=base*np.cos(c)[:,None]+np.cross(base,f)*np.sin(c)[:,None]
    up=np.cross(r,f)
    iv=np.tile(np.eye(4),(n,1,1));iv[:,:3,:3]=np.stack((r,up,-f),2);iv[:,:3,3]=p
    proj=np.zeros_like(iv)
    proj[:,0,0],proj[:,1,1],proj[:,2,2],proj[:,2,3]=v[:,6:10].T
    proj[:,3,2]=-1.
    vp=proj@np.linalg.inv(iv);inv=iv@np.linalg.inv(proj)
    return np.column_stack([a.transpose(0,2,1).reshape(n,16)for a in (vp,inv)]+[p,v[:,10]]).astype('<f4')
def blend(first,second,w):
    delta=second-first;delta[:,3:6]=wrap(delta[:,3:6])
    return first+delta*w[:,None]

RAMP=8
def ease(raw,head,tail):
    k=RAMP;assert len(raw)>k*2+4
    q=raw[k if head else 0: -k if tail else None]
    if not head and not tail:return q
    # Integrate a half cosine velocity envelope. The new samples stay on
    # successive source segments, not a chord across a turn or staircase.
    x=np.linspace(0.,1.,2*k+1)
    t=k*(x-np.sin(np.pi*x)/np.pi)
    def lookup(clock):
        lo=np.floor(clock).astype(int);hi=np.minimum(len(raw)-1,lo+1)
        r=camera(blend(triad(raw[lo]),triad(raw[hi]),clock-lo))
        mask=clock==lo;r[mask]=raw[lo[mask]]
        return r
    if head:q=np.concatenate([lookup(t[:-1]),q])
    if tail:q=np.concatenate([q,lookup(len(raw)-1-t[-2::-1])])
    assert np.array_equal(q[[0,-1]],raw[[0,-1]])
    return q
def turn(A,B):
    a,b=triad(np.stack([A,B]))
    gap=float(norm(a[:3]-b[:3]))
    assert gap<.001,('End stations do not coincide',gap)
    change=wrap(b[3:6]-a[3:6])
    angle=float(np.rad2deg(norm(change)))
    zoom=float(norm(np.log(b[6:8]/a[6:8])))
    # Quintic ease has a peak derivative of 1.875. Stay within 2.6 degrees
    # per original frame for a smooth display-time interpolation.
    n=max(13,math.ceil(1.875*angle/2.6),math.ceil(1.875*zoom/.014))
    t=np.arange(1,n)/n;w=t**3*(10.-15.*t+6.*t*t)
    v=blend(a[None,:],b[None,:],w)
    r=camera(v)
    error=norm(r[:,32:35]-(a[None,:3]+(b[:3]-a[:3])*w[:,None]))
    assert error.max()<.00012
    return r,dict(gap_m=gap,yaw_deg=round(float(math.degrees(change[0])),4),intervals=n,
                  zoom_log=zoom,hold_error=float(error.max()))
def validate(raw):
    v=triad(raw)
    f=unit(raw[:,3:12:4].astype(float));r=unit(raw[:,0:12:4].astype(float))
    angle=lambda x: np.rad2deg(np.arccos(np.clip(dot(x[:-1],x[1:]),-1,1)))
    step=norm(np.diff(v[:,:3],axis=0))
    zoom=np.abs(np.diff(np.log(v[:,6:8]),axis=0))
    p=raw[:,:16].astype(float).reshape(-1,4,4).transpose(0,2,1)
    inv=raw[:,16:32].astype(float).reshape(-1,4,4).transpose(0,2,1)
    center=(p@np.column_stack([v[:,:3],np.ones(len(v))])[:,:,None])[:,:2,0]
    ray=inv[:,:,3]+.002*inv[:,:,2]
    worst=float(norm(unit(ray[:,:3]/ray[:,3:]-v[:,:3])-f).max())
    info=dict(peak_step_m=float(step.max()),peak_angle_deg=float(np.maximum(angle(f),angle(r)).max()),
       peak_lens_delta=float(zoom.max()),axis_error=worst,centre_error=float(norm(center).max()))
    assert np.isfinite(raw).all() and step.max()<.085 and info['peak_angle_deg']<4.35 and zoom.max()<.016,info
    assert worst<.00024 and info['centre_error']<.00032,info
    return info
def map_curve(raw,joins):
    # Ramer-Douglas-Peucker with time as the interpolation parameter.
    # The time stamps, including pauses, survive simplification.
    p=raw[:,32:35].astype(float)
    keep={0,len(p)-1}
    for j in joins:keep.update([j['start'],j['stop']])
    stack=list(zip(sorted(keep),sorted(keep)[1:]))
    while stack:
        i,j=stack.pop()
        if i+1>=j:continue
        t=np.arange(i+1,j)[:,None]-i
        e=norm(p[i+1:j]-(p[i]+(p[j]-p[i])*(t/(j-i))))
        a=int(e.argmax());k=i+a+1
        if e[a]<=.018:continue
        keep.add(k);stack.extend(((i,k),(k,j)))
    clock=sorted(keep);points=p[clock].round(4)
    recovered=np.stack([np.interp(np.arange(len(p)),clock,points[:,a])for a in range(3)],1)
    error=float(norm(recovered-p).max());assert error<.0182
    return clock,points,error
def compile_one(code,item,raw,keys,folder):
    cn,en,route,keywords=item
    assert len(route)==len(set(route))
    chunks=[];joins=[];n=0
    for k,j in enumerate(route):
        part=ease(raw[j],k>0,k<len(route)-1)
        if k:
            mid,entry=turn(chunks[-1][-1],part[0])
            joins.append(dict(entry,left=route[k-1],right=j,start=n-1,stop=n+len(mid)))
            chunks.append(mid);n+=len(mid)
        chunks.append(part);n+=len(part)
    track=np.concatenate(chunks);assert n==len(track)
    checks=validate(track);clock,path,error=map_curve(track,joins);checks['map_error']=error
    meters=sum(keys[x]['length']for x in route)
    title='联程 · '+cn+'   /   '+en
    file=folder/f'journey-{code}.ucl'
    track.astype('<f4').tofile(file)
    assert file.stat().st_size==n*144
    meta=dict(id=code,name=title,frames=n,file=file.name,length=round(meters,2),jumps=0,legs=route)
    trace=dict(key=code,title=title,at=path[0].tolist(),frames=n,length=meta['length'],legs=route,
               line=path.ravel().tolist(),clock=clock,aliases=['联程','continuous',cn,en,keywords])
    detail=dict(key=code,cn=cn,en=en,legs=route,turns=joins,frames=n,length=meta['length'],
                sha256=sha(file),validators=checks)
    print(code,route,n,'frames',round(meters,2),'m',round(checks['peak_angle_deg'],3),'degrees',flush=True)
    return meta,trace,detail
def generate(source,folder):
    inside=load(source/'inside.json');guide=load(source/'guide3.json')
    east=inside['site']=='east';plans=E if east else W
    assert guide['audited'] and inside['sha256']==guide['sha256']
    keys={a['key']:a for a in guide['walks']}
    assert not set(plans)&({a['key']for a in guide['views']}|set(keys))
    info={a['id']:a for a in inside['walks']}
    valid=load(source/'walk3_probe.json');assert not valid['issues'] and not valid['exceptions']
    eligible={r['key']for r in valid['results']if r['first']<0}
    ids=sorted({i for _,_,route,_ in plans.values()for i in route})
    assert set(ids)<=eligible and set(ids)<=keys.keys()
    raw={};inputs={}
    for i in ids:
        path=source/info[i]['file']
        inputs[path.name]=sha(path)
        raw[i]=np.fromfile(path,'<f4').reshape(-1,36)
        assert len(raw[i])==keys[i]['frames']
    folder.mkdir(exist_ok=True,parents=True)
    for key in ['inside.json','guide3.json','walk3.ucl','walk3_probe.json']:inputs[key]=sha(source/key)
    meta=[];traces=[];check=[]
    for i,item in plans.items():
        a,b,c=compile_one(i,item,raw,keys,folder)
        meta.append(a);traces.append(b);check.append(c)
    source_info={k:inside[k]for k in ('site','sha256','source','schema')}
    save(folder/'inside.json',dict(**source_info,walks=meta,shots=[]))
    save(folder/'guide3.json',dict(**source_info,walks=traces))
    save(folder/'joining.json',dict(**source_info,inputs=inputs,journeys=check,
        products={k:sha(folder/k)for k in ('inside.json','guide3.json')},program=sha(Path(__file__))))
    return check

def validate_folder(scene,folder,checked=True):
    check=load(folder/'joining.json')
    ci,gi=[load(p/'inside.json')for p in [scene,folder]]
    cg,jg=[load(p/'guide3.json')for p in [scene,folder]]
    east=ci['site']=='east';keys=set(E if east else W)
    assert check['program']==sha(Path(__file__))
    assert check['sha256']==ci['sha256']==cg['sha256']==gi['sha256']==jg['sha256']
    assert all(Path(k).name==k and sha(scene/k)==h for k,h in check['inputs'].items())
    assert all(Path(k).name==k and sha(folder/k)==h for k,h in check['products'].items())
    assert keys=={q['id']for q in gi['walks']}=={q['key']for q in jg['walks']}=={q['key']for q in check['journeys']}
    assert not keys.intersection(r['id']for r in ci['walks'])
    assert not keys.intersection(r['key']for r in cg['views'])
    for m,g,b in zip(gi['walks'],jg['walks'],check['journeys'],strict=True):
        assert m['id']==g['key']==b['key'] and m['legs']==g['legs']==b['legs']
        assert Path(m['file']).name==m['file']and sha(folder/m['file'])==b['sha256']
        assert (folder/m['file']).stat().st_size==144*b['frames']
        assert g['clock'][0]==0 and g['clock'][-1]==b['frames']-1
        assert len(g['clock'])*3==len(g['line']) and np.diff(g['clock']).min()>0
    if checked:
        probe=load(folder/'walk3_probe.json');tag=load(folder/'verified.json')
        assert not probe['issues'] and not probe['exceptions'] and not probe['excluded']
        assert {int(a['key'])for a in probe['results']}==keys
        assert probe['samples']==2*sum(q['frames']for q in gi['walks'])
        assert tag['site']==ci['site'] and tag['routes']==len(keys)
        for k,v in tag['reports'].items():assert Path(k).name==k and sha(folder/k)==v
    return check
def check_walk(scene,folder):
    import walk3
    info=validate_folder(scene,folder,False)
    test=walk3.build(scene/'scene.ucl',scene,tracks=folder,probe_only=True,
                     probe_output=folder/'walk3_probe.json')
    assert not test['issues'] and not test['exceptions'] and not test['excluded']
    save(folder/'verified.json',dict(site=info['site'],scene=info['sha256'],routes=test['routes'],
        reports={k:sha(folder/k)for k in ('walk3_probe.json','joining.json')}))
    validate_folder(scene,folder)
def mount(scene,folder,dst):
    # Work only in the as-yet unsigned staging folder, never the source tree.
    doc=validate_folder(scene,folder);dst=Path(dst)
    assert dst.resolve()!=scene.resolve() and dst.resolve()!=folder.resolve()
    assert not (dst.parent/'_CodeSignature').exists() and not (dst.parent.parent/'_CodeSignature').exists()
    import shutil
    for name in ('inside.json','guide3.json'):
        target=dst/name;assert sha(target)==sha(scene/name)
        content=load(target);new=load(folder/name)
        for q in new['walks']:
            if name=='inside.json':
                dest=dst/q['file'];assert not dest.exists()
                shutil.copyfile(folder/q['file'],dest)
                assert sha(dest)==sha(folder/q['file'])
        content['walks'].extend(new['walks'])
        save(target,content)
    for file in ['joining.json','verified.json','walk3_probe.json']:
        shutil.copyfile(folder/file,dst/('journey-'+file))
    print('Joined in',doc['site'],len(doc['journeys']),'journeys')
    return dict(routes=len(doc['journeys']),source=doc['sha256'],sha256=sha(folder/'joining.json'),
                guide=sha(dst/'guide3.json'),overview=sha(dst/'inside.json'),
                frames=sum(r['frames']for r in doc['journeys']),walk_test=sha(dst/'journey-walk3_probe.json'))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('edition',nargs='?',default='UCL_013')
    ap.add_argument('--checked',action='store_true',help='Only verify previously generated and tested files')
    ap.add_argument('--skip-probe',action='store_true',help='Generate trajectories for inspection, not packaging')
    a=ap.parse_args()
    west=B/a.edition;root=west/'Journeys'
    for src,dst in ((west/'bloomsbury',root/'Bloomsbury'),(B/'east',root/'Stratford')):
        if not a.checked:
            generate(src,dst)
            if not a.skip_probe:check_walk(src,dst)
        info=validate_folder(src,dst,a.checked or not a.skip_probe)
        print(info['site'],len(info['journeys']),sum(r['frames']for r in info['journeys']))
if __name__=='__main__':main()
