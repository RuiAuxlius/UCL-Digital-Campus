"""The moving-sun edition of CAM 1981 and its strictly co-timed probes.
The same solver buffers colour the picture and generate the readings.
No data are inferred from RGB. Calls only after the GPU has finished a frame.
"""
from pathlib import Path
import json,hashlib,math,os,csv,statistics,itertools,collections
D=Path(__file__).resolve().parents[1]
C=D/'climate'
LABEL='Weather in the Quad'
HEADER="""frame site vertical cell x_m y_m surface_z_m local_normal_rad material year day_of_year hour_UTC wind_ticks flow_s heat_s u_m_s v_m_s w_m_s rho_relative direct_W_m2 indirect_W_m2 incident_W_m2 sun_fraction outside_C rear_in_W_m2 front_in_W_m2 hconv_W_m2K""".split()
RATE=24
# 48 seconds of music. The changing shadows pass east to west as the
# Wilkins portico turns from shade to sun. The last movement retains the
# material history of the preceding hours, including the wind section.
SECTIONS=((1,384,'solar',60),(385,768,'wind',30),(769,1152,'temperature',60))
START=4*3600+24*60
WARMUP=2880;WIND_STEPS=4
DEFAULT=dict(region='quad',year=2026,day=165,utc=START/3600,wind=4.5,
             **{'from':237},cloud=.27,canopy=.87,ext=17.5,room=21.,ground=13.,
             insulation=.078,legend=True,probe=True)
def digest(path):
    with open(path,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def timing(f):
    assert 1<=f<=1152
    t=0
    for i,j,_,s in SECTIONS:
        t+=max(0,min(j,f)-max(1,i-1))*s
    return START+t, WARMUP+(f-1)*WIND_STEPS, WARMUP/2*15+t
def schedule(job):
    # Do not warm a new field halfway through the temperature showing.
    if job['first']!=1:raise ValueError('Fields playback needs its history. Start the camera at 1.')
    out=[]
    for a,b,m,s in SECTIONS:
        if a>job['last']:break
        params=dict(DEFAULT,mode=m,warmup=WARMUP,steps=WIND_STEPS,sunSeconds=s)
        params['continue']=a!=1
        out.append(dict(job,first=a,last=min(job['last'],b),observations=True,climate=params))
    assert sum(k['last']-k['first']+1 for k in out)==job['last']
    return out
def source(meta):
    path=C/'assets'/'surface.json';record=json.loads(path.read_text())
    assert meta['sha256']==record['sha256'],('Different meshes',meta['source'],record['scene'])
    region=DEFAULT['region']
    files={str(p.relative_to(D)):digest(p)for p in (path,C/'assets'/(region+'.grid'),
        C/'assets'/(region+'.walls'),C/'compute.metal',D/'viewer'/'climate3.metal',D/'viewer'/'measure3.hpp')}
    assert files['climate/assets/quad.grid']==next(i['sha256']for i in record['sheets']if i['region']=='quad')
    return dict(morning='04:24 UTC',warmup_heat_hours=WARMUP*7.5/3600,parameters=DEFAULT,
                sections=SECTIONS,geometry=record['scene'],files=files)
def values(log):
    with log.open(errors='replace')as f:
        for line in f:
            if not line.startswith('UCL_FIELD,'):continue
            entry=line.strip().split(',')[1:]
            assert len(entry)==len(HEADER),(len(entry),len(HEADER),line)
            q={k:(v if k=='site' else int(v)if k in ('frame','cell','year','day_of_year','wind_ticks','material','vertical')else float(v))for k,v in zip(HEADER,entry)}
            assert all(math.isfinite(value)for key,value in q.items()if key!='site')
            yield q
def measure(log,target,frames):
    sites=collections.defaultdict(list)
    rows=list(values(log))
    assert len(rows)==frames*8,(len(rows),frames)
    for r in rows:
        sites[r['site']].append(r)
        tm,wind,heat=timing(r['frame'])
        assert abs(tm/3600.-r['hour_UTC'])<.00001 and wind==r['wind_ticks'] and abs(heat-r['heat_s'])<.005,(tm,wind,heat,r)
        assert abs(wind*.007-r['flow_s'])<.002
        assert abs(r['direct_W_m2']+r['indirect_W_m2']-r['incident_W_m2'])<.0005
        assert 0<=r['sun_fraction']<=1.0001 and -.001<=r['incident_W_m2']<1620
        assert -20.<r['outside_C']<87. and 0.<r['hconv_W_m2K']<210.
        if not r['vertical']:r['local_normal_rad']=''
        r['speed_m_s']=round(math.hypot(r['u_m_s'],r['v_m_s'],r['w_m_s']),5)
        assert 0<=r['speed_m_s']<40.
    assert len(sites)==8
    summary={}
    for site,track in sites.items():
        assert [q['frame']for q in track]==list(range(1,frames+1)),site
        assert len(set(r['cell']for r in track))==1
        a=track[0];v={}
        for k in ('speed_m_s','incident_W_m2','outside_C','rear_in_W_m2','front_in_W_m2'):
            low=min(track,key=lambda r:r[k]);peak=max(track,key=lambda r:r[k])
            v[k]=dict(low=low[k],high=peak[k],maximum_at_utc=peak['hour_UTC'],frame=peak['frame'])
        # Integrate with the actual elapsed heat seconds. The first frame is
        # the result of the pre-roll and contributes no extra second.
        incident=sum((r['heat_s']-p['heat_s'])*(r['incident_W_m2']+p['incident_W_m2'])*.5
                       for p,r in zip(track,track[1:]))/3.6e6
        summary[site]=dict(position=[a[k]for k in ('x_m','y_m','surface_z_m')],vertical=bool(a['vertical']),
            material=a['material'],samples=frames,radiant_kWh_m2=round(incident,6),statistics=v)
    if frames==1152:
        assert summary['quad']['statistics']['incident_W_m2']['high']>150.
        assert summary['quad']['statistics']['speed_m_s']['high']>.01
        q=summary['quad']['statistics']['outside_C']
        assert q['high']-q['low']>.2
    target.parent.mkdir(exist_ok=True,parents=True)
    scratch=target.with_suffix('.writing')
    with scratch.open('w',newline='')as f:
        wr=csv.DictWriter(f,fieldnames=HEADER+['speed_m_s']);wr.writeheader();wr.writerows(rows)
    scratch.replace(target)
    print('Numerical probes',len(rows),'from',len(sites),'points',target.name,flush=True)
    return dict(file=str(target.relative_to(D)),sha256=digest(target),count=len(rows),sites=summary)
if __name__=='__main__':
    assert timing(1)==(15840,2880,21600)
    assert timing(384)==(38820,4412,44580)
    assert timing(1152)==(73380,7484,79140)
    print([timing(k)for k in [1,384,385,768,769,1152]])
    print(schedule({'first':1,'last':498})[-1])

