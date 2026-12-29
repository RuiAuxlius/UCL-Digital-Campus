"""Intermezzo | 96-second print for the portrait cut.

The rolling sampler, room, overlap test, silence guards, 24-bit transfer
and overall gain calibration come from the Concertino session. Only the
picture clock, release checks, and metadata differ in this pass.
"""
import math
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
import chamber_play as cp
from concerto_mix15 import D, SR, STEP, LAP, TRIM, spool, digest

def convert(m,source,dst,options):
    subprocess.run([cp.FF,'-hide_banner','-loglevel','error','-nostdin','-y','-i',source,
        *options,'-metadata','title='+m.name,'-metadata','album=Between Lectures | UCL',
        '-ar',str(SR),'-ac','2',dst],check=True)

def scenes(m,target):
    """Inspect PCM in one-second windows and report the eight scene levels."""
    stats=[]
    with wave.open(str(target),'rb') as f:
        assert (f.getsampwidth(),f.getframerate(),f.getnframes(),f.getnchannels())==(3,SR,SR*m.duration,2)
        for i,(frame,title) in enumerate(m.cuts):
            power=peak=0.
            assert f.tell()==(frame-1)*SR//24
            for sec in range(12):
                raw=f.readframes(SR)
                assert len(raw)==6*SR
                if i==0 and sec==0:
                    assert not any(raw[:6*1200])
                if i==len(m.cuts)-1 and sec==11:
                    assert not any(raw[-6*1200:])
                b=np.frombuffer(raw,dtype='uint8').reshape(-1,3).astype('int32')
                a=(b[:,2]<<24 | b[:,1]<<16 | b[:,0]<<8).astype('f') / np.float32(2**31)
                a=a.reshape(-1,2)
                assert np.isfinite(a).all() and min(np.max(abs(a),axis=0))>1.e-5
                peak=max(peak,float(np.max(abs(a))))
                power+=float(np.sum(a*a,dtype='d'))
            stats.append(dict(title=title,frame=frame,at_s=i*12,
                         rms_dbfs=round(cp.level(math.sqrt(power/(24*SR))),3),
                         peak_dbfs=round(cp.level(peak),3)))
        assert not f.readframes(1)
    return stats

def played_spots(name,performance):
    source=json.loads((D/(name+'.json')).read_text())
    played=[]
    for r in source['audit']['final_sync']:
        at=round(r['seconds']*SR)
        lead=min((e['start_sample'] for e in performance if e['part']==r['part']
                  and e['name']==r['note']),key=lambda k:abs(k-at))
        assert abs(lead-at)<SR//24
        played.append(dict(**r,start_sample=lead,lead_ms=round(1000*(at-lead)/SR,3)))
    return played

def print_take(m):
    """Stage both versions locally and publish after the two loudness tests."""
    assert m.name=='Intermezzo' and SR==48000 and STEP==12*SR
    assert m.duration==96 and len(m.cuts)==8
    name=m.name
    performance=[]
    joins=[]
    report={}
    with tempfile.TemporaryDirectory(prefix=name+'-',dir=D) as w:
        tmp=Path(w)
        src=tmp/'pre.wav'
        target=tmp/(name+'.wav')
        preview=tmp/(name+'.m4a')
        spool(m,src,performance,joins,report)
        assert [v['at_sample'] for v in joins]==[j*STEP for j in range(1,8)]
        checks=played_spots(name,performance)
        pre=cp.readings(src,tmp/'pre.log')
        gain=min(-17.6-pre['i'],-2.42-pre['tp'])
        print('Premaster',pre,'trim',round(gain,2),flush=True)
        convert(m,src,target,['-af','volume=%.6fdB'%gain,'-c:a','pcm_s24le'])
        levels=cp.readings(target,tmp/(name+'.levels.log'))
        assert -26.<levels['i']<-15. and levels['tp']<=-1.9,levels
        chapters=scenes(m,target)
        convert(m,target,preview,['-c:a','aac','-b:a','288k','-movflags','+faststart'])
        aac=cp.readings(preview,tmp/'preview.log')
        assert aac['tp']<0. and abs(aac['i']-levels['i'])<.5,aac
        report.update(levels=levels,samples=m.duration*SR,rate=SR,peak_trim_db=gain,
            sha256=digest(target),events=len(m.events),tracks=len(set(e['part'] for e in m.events)),
            midi_sha256=digest(D/(name+'.mid')),preview_sha256=digest(preview),preview_levels=aac,
            chapters=chapters,trim_db=TRIM,overlap_samples=LAP,joins=joins,final_sync=checks)
        (tmp/(name+'.performance.json')).write_text(json.dumps(performance,ensure_ascii=False,indent=1)+'\n')
        (tmp/(name+'.print.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        for ext in ('.wav','.m4a','.levels.log','.performance.json','.print.json'):
            (tmp/(name+ext)).replace(D/(name+ext))
    print(name,'printed',levels,report['samples'],'samples • AAC',aac,flush=True)

