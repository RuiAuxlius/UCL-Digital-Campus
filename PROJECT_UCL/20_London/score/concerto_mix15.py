"""Concertino | stereo acoustic print, invoked by concerto15.py --play.

This renderer uses the project's instrument chairs and existing room model.
A moving pair of dry and reverb-send buffers carries each performed note
forward *once*, including those with attacks ahead of a section change.
The two reverbs are applied with identical impulse responses in every pass.
The final transfer curve and loudness gain are global over the full 4m48.
"""
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

import numpy as np
import chamber_play as cp

D=cp.D
SR=cp.SR
STEP=12*SR
HISTORY=5*SR
LOOKAHEAD=round(.335*SR)
RING=7*SR
LAP=SR//8
# Right hand, left hand, harp, cello, viola, violin, glockenspiel, clarinet,
# flute, plucked cello and violin, bassoon, horn, suspended cymbal. In dB.
TRIM=(.51,-.60,-.33,-.68,.09,.29,-.20,-.48,-.69,.26,-.39,-.76,-.72,.24)

def clock(e,q):
    return q*e['beat']+e['delay']

def acoustic(dry,send):
    # Two cascaded, causal reverbs. Their finite responses together last
    # 4.112 s. The rest of HISTORY absorbs IIR transients before each cut.
    out=dry.copy()
    cp.room(send,.485,out,2002,2.682,.0291)
    cp.room(out.copy(),.139,out,1534,1.03,.0083)
    out=cp.shelf(out,30.,'highpass')
    out+=.084*cp.shelf(out,[1588.,4368.],'bandpass')
    out-=.069*cp.shelf(out,[282.,580.],'bandpass')
    return out

def windows(m,performance,joins):
    cp.p.Q=m.q
    count=SR*m.duration
    rng=[np.random.default_rng(m.seed*101+i) for i in range(len(cp.titles))]
    assert len(rng)==len(TRIM)
    dry=np.zeros((HISTORY+STEP+RING,2),'f')
    send=np.zeros_like(dry)
    row=0
    previous=None
    wt=cp.soft(np.linspace(0.,1.,LAP,dtype='f'))[:,None]
    for pos in range(0,count,STEP):
        end=min(pos+STEP,count)
        n=end-pos
        # Look ahead for the lead time of a wind attack or a bow stroke.
        # The largest permitted advance in the instrument rack is 216 ms.
        while row<len(m.events) and clock(m.events[row],m.q)*SR<end+LAP+LOOKAHEAD:
            e=m.events[row]
            i=e['part']
            row+=1
            at,x,filename,factor=cp.desk(e,rng[i])
            first=round(at*SR)
            first_in_buf=HISTORY+first-pos
            stop=first_in_buf+len(x)
            assert first>=pos and stop<=len(dry),(first,pos,stop,e)
            wet=cp.p.SENDS[i] if i<7 else cp.chairs[e['unit']][-3]
            x*=cp.db(TRIM[i])
            peak=float(np.max(abs(x)))
            assert np.isfinite(x).all() and 0.<peak<15.,(e,peak)
            dry[first_in_buf:stop]+=x
            send[first_in_buf:stop]+=x*wet
            performance.append(dict(**e,start_sample=first,file=filename,
                resample=round(float(factor),7),tonal_samples=len(x),peak_db=round(cp.level(peak),3)))
            del x
        upto=HISTORY+n+LAP
        mix=acoustic(dry[:upto],send[:upto])
        y=mix[HISTORY:HISTORY+n]
        if previous is not None:
            # Two estimates of the same 125 ms, including old reverberation.
            # This measurement catches a dropped note or an incorrect shift.
            error=y[:LAP]-previous
            worst=float(np.max(abs(error)))
            joins.append(dict(at_sample=pos,max_delta=worst,rms=cp.rms(error)))
            assert worst<.004 and joins[-1]['rms']<.0002,joins[-1]
            y[:LAP]=previous+wt*error
        previous=mix[HISTORY+n:upto].copy()
        if not pos:
            edge=round(.096*SR)
            # Avoid retaining FFT residue as -1 LSB after 24-bit quantisation.
            # The first piano strike is at 135 ms. Keep a 30 ms digital
            # leader followed by a smooth ramp before the hammer arrives.
            guard=round(.030*SR)
            y[:guard]=0.
            y[guard:edge]*=cp.soft(np.linspace(0.,1.,edge-guard,dtype='f'))[:,None]
        if end==count:
            edge=round(2.114*SR)
            y[-edge:]*=cp.soft(np.linspace(1.,-.019,edge,dtype='f'))[:,None]
            y[-round(.030*SR):]=0.
        assert np.isfinite(y).all()
        yield pos,y
        del y,mix
        for bus in (dry,send):
            bus[:-n]=bus[n:].copy()
            bus[-n:]=0.
    cp.raw.cache_clear()
    assert len(performance)==len(m.events)
    performance.sort(key=lambda e:e['start_sample'])

def head(n):
    # IEEE floating-point WAV with two channels and a fact chunk. This file
    # is a private spool only. The delivered PCM is made by FFmpeg.
    fmt=struct.pack('<4sIHHIIHHH',b'fmt ',18,3,2,SR,SR*8,8,32,0)
    fact=struct.pack('<4sII',b'fact',4,n)
    size=4+len(fmt)+len(fact)+8+n*8
    return struct.pack('<4sI4s',b'RIFF',size,b'WAVE')+fmt+fact+struct.pack('<4sI',b'data',n*8)

def spool(m,path,performance,joins,summary):
    count=m.duration*SR
    energy=0.
    header=head(count)
    with path.open('wb') as f:
        f.write(header)
        for pos,x in windows(m,performance,joins):
            assert f.tell()==len(header)+8*pos
            energy+=float(np.sum(x*x,dtype='d'))
            f.write(x.astype('<f4',copy=False).tobytes())
            print('%3d / %d s   %4d notes   RMS %5.1f   peak %5.1f'%(
                (pos+len(x))//SR,m.duration,len(performance),cp.level(cp.rms(x)),cp.level(np.max(abs(x)))),flush=True)
        assert f.tell()==len(header)+8*count
    # A single pre-gain prevents a quiet library shot and the concert peak
    # from being flattened to one level by independent chunk normalisation.
    gain=cp.db(-19.-cp.level(math.sqrt(energy/(2*count))))
    with path.open('r+b') as f:
        f.seek(len(header))
        capped=0
        for pos in range(0,count,2*SR):
            index=f.tell()
            raw=f.read(16*SR)
            x=np.frombuffer(raw,dtype='<f4').copy().reshape(-1,2)
            x*=gain
            over=np.maximum(abs(x)-.491,0.)
            capped+=int(np.count_nonzero(over))
            x[:]=np.sign(x)*(np.minimum(abs(x),.491)+.267*np.tanh(over/.267))
            f.seek(index)
            f.write(x.tobytes())
        assert f.tell()==len(header)+8*count
    summary.update(pre_gain_db=round(cp.level(gain),3),
                   soft_knee_fraction=round(capped/(2*count),8))

def convert(m,source,dst,options):
    subprocess.run([cp.FF,'-hide_banner','-loglevel','error','-nostdin','-y','-i',source,
        *options,'-metadata','title=Concertino','-metadata','album=Between Lectures | UCL',
        '-ar',str(SR),'-ac','2',dst],check=True)

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for piece in iter(lambda:f.read(2**20),b''):
            h.update(piece)
    return h.hexdigest()

def scenes(m,target):
    """Check duration, silent edges, both channels and chapter levels in PCM."""
    stats=[]
    with wave.open(str(target),'rb') as f:
        assert (f.getsampwidth(),f.getframerate(),f.getnframes(),f.getnchannels())==(3,SR,SR*m.duration,2)
        for i,(frame,title) in enumerate(m.cuts):
            power=peak=0.
            for sec in range(24):
                raw=f.readframes(SR)
                assert len(raw)==6*SR
                if i==0 and sec==0:
                    assert not any(raw[:6*1200])
                if i==11 and sec==23:
                    assert not any(raw[-6*1200:])
                b=np.frombuffer(raw,dtype='uint8').reshape(-1,3).astype('int32')
                a=(b[:,2]<<24 | b[:,1]<<16 | b[:,0]<<8).astype('f') / np.float32(2**31)
                a=a.reshape(-1,2)
                assert np.isfinite(a).all() and min(np.max(abs(a),axis=0))>1.e-5
                peak=max(peak,float(np.max(abs(a))))
                power+=float(np.sum(a*a,dtype='d'))
            stats.append(dict(title=title,frame=frame,at_s=i*24,
                         rms_dbfs=round(cp.level(math.sqrt(power/(48*SR))),3),
                         peak_dbfs=round(cp.level(peak),3)))
        assert not f.readframes(1)
    return stats

def print_take(m):
    """Render, measure, encode and move verified files into the score folder."""
    assert SR==48000 and m.duration==288 and len(m.cuts)==12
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
            chapters=chapters,trim_db=TRIM,overlap_samples=LAP,joins=joins)
        (tmp/(name+'.performance.json')).write_text(json.dumps(performance,ensure_ascii=False,indent=1)+'\n')
        (tmp/(name+'.print.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        for ext in ('.wav','.m4a','.levels.log','.performance.json','.print.json'):
            (tmp/(name+ext)).replace(D/(name+ext))
    print(name,'printed',levels,report['samples'],'samples • AAC',aac,flush=True)

