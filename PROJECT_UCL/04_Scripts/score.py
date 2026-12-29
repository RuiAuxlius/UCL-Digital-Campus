"""AFTER RAIN · an original one-minute chamber miniature for PROJECT UCL.

Run with the project's Python environment. No sample library, soundfont, MIDI
file, external recording or network access is used. NumPy renders the voices
at 48 kHz. FFmpeg, when available, only measures EBU R128 loudness and peaks.
"""
from __future__ import annotations
import argparse, hashlib, json, math, re, shutil, subprocess, tempfile, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FS, SECONDS, SEED = 48000, 60, 18261215
LENGTH = FS * SECONDS
BEAT = 60 / 72
F = np.float32
PI = F(np.pi)
TAU = F(2 * np.pi)
CUES = ((0, 6, 'Wet paving'), (6, 20, 'Enter the courtyard'),
        (20, 35, 'The portico'), (35, 48, 'Above the roofs'),
        (48, 58, 'Windows at dusk'), (58, 60, 'Tail'))

# 24 measures of 3/4. Each event gives the beat in the bar, MIDI note and
# touch. Separate attacks keep the two hands slightly displaced.
PIANO = [
    [(0.39,50,43),(.55,57,35),(.72,64,47),(1.74,66,58)],
    [(.12,69,53),(1.40,64,42),(2.10,62,35)],
    [(0,47,48),(.47,54,33),(1.07,57,42),(2.01,62,49)],
    [(.02,66,57),(.95,64,42),(1.52,62,41),(2.09,57,32)],
    [(0,43,45),(.53,50,30),(1,59,46),(2.07,66,49)],
    [(.08,69,48),(.80,62,35),(1.56,59,40),(2.44,57,28)],
    [(0,40,42),(.53,47,31),(.98,55,36),(1.45,62,42),(2.08,66,52)],
    [(0,45,45),(.50,52,39),(1.03,62,43),(1.94,61,44),(2.56,64,39)],
    [(0,42,52),(.14,50,35),(.45,57,41),(.99,66,59),(2.05,69,54)],
    [(.05,73,52),(.97,69,32),(1.56,66,39),(2.19,64,32)],
    [(0,43,51),(.52,50,34),(.99,59,45),(1.55,66,51),(2.05,69,46)],
    [(.06,71,55),(.86,69,41),(1.51,66,38),(2.20,62,32)],
    [(0,47,53),(.48,54,39),(.97,62,47),(1.49,66,43),(2.05,69,51)],
    [(0,49,50),(.54,52,32),(1,57,48),(1.60,64,48),(2.05,73,53)],
    [(.03,38,54),(.10,50,37),(.39,57,40),(.92,66,54),(1.40,69,49),(2,74,60)],
    [(.01,40,44),(.57,52,32),(1,61,47),(1.53,69,44),(2.06,76,49)],
    [(0,43,52),(.46,50,34),(.97,59,45),(1.49,66,42),(2.06,74,54)],
    [(0,40,43),(.48,47,28),(1.02,62,43),(1.45,66,40),(2.04,71,53)],
    [(0,45,48),(.52,52,30),(1,62,44),(1.55,61,37),(2.09,69,48)],
    [(0,47,46),(.51,54,30),(1,62,38),(2.02,66,47)],
    [(.07,69,46),(.89,64,34),(1.64,62,39),(2.39,57,24)],
    [(0,43,42),(.58,50,29),(1.13,59,38),(2.01,64,41)],
    [(.02,38,44),(.13,50,33),(.43,57,29),(.84,64,35),(1.42,66,43)],
    [(.01,62,32)],
]
# Voiced as long tied cello, viola and violin parts. The common tones continue
# across the harmonic changes and only the moving voices change bow.
STRINGS = [
    [(2.9,5.15,50,.22),(4.95,9.96,47,.43),(9.94,14.98,43,.47),
     (14.98,17.56,40,.48),(17.46,20.05,45,.45),(19.98,25.05,42,.55),
     (24.96,30.01,43,.57),(29.96,32.56,47,.58),(32.45,35.06,49,.62),
     (34.97,37.55,50,.64),(37.43,40.07,52,.56),(39.96,42.59,43,.65),
     (42.43,45.03,40,.51),(44.95,47.54,45,.49),(47.48,52.55,47,.43),
     (52.46,55.08,43,.38),(54.98,58.24,38,.39)],
    [(1.78,9.89,57,.23),(9.90,14.94,59,.31),(14.95,17.59,55,.30),
     (17.46,24.94,57,.39),(24.96,30.13,59,.43),(29.95,32.53,54,.37),
     (32.47,39.91,57,.42),(39.93,44.98,59,.45),(44.96,52.47,57,.35),
     (52.46,55.09,59,.29),(54.97,58.1,57,.24)],
    [(5.12,17.53,62,.19),(17.44,19.91,61,.22),(19.98,32.47,62,.33),
     (32.44,34.95,64,.34),(34.94,37.53,66,.42),(37.41,40.15,64,.40),
     (39.97,44.86,62,.35),(44.98,47.48,61,.29),(47.47,58.27,62,.20)],
    [(12.46,17.59,66,.14),(17.40,19.98,64,.16),(20.06,24.89,66,.22),
     (24.87,30.01,69,.24),(30.01,32.45,66,.25),(32.45,35.0,69,.26),
     (34.96,37.56,74,.30),(37.40,39.99,73,.25),(39.95,42.61,71,.24),
     (42.47,47.51,69,.21),(47.38,52.47,66,.18),(52.42,57.88,64,.14)],
]

def hz(midi):
    return 440 * 2.0 ** ((midi - 69) / 12)

def timeline(seconds):
    return np.arange(int(seconds * FS), dtype=F) / F(FS)

def ease(x):
    x = np.clip(x, 0, 1)
    return x*x*(3 - 2*x)

def place(bus, x, sec, pan, gain=1):
    i = max(0, round(sec*FS))
    n = min(len(x), len(bus)-i)
    if n <= 0:
        return
    ang = (pan+1)*np.pi/4
    bus[i:i+n,0] += x[:n] * F(gain*math.cos(ang))
    bus[i:i+n,1] += x[:n] * F(gain*math.sin(ang))

def felt(note):
    """Dispersive strings, late unison beating and a quiet felt transient."""
    gen = np.random.default_rng(SEED+note)
    f = hz(note)
    t = timeline(np.clip(6.2 - (note-48)*.086,3.2,6.8))
    out = np.zeros_like(t)
    # Slight octave stretch and stiffness preserve the piano's changing colour.
    stiff = .000084 + .0000026*abs(note-56)
    f *= 2**(((note-60)*.038+gen.normal(0,.34))/1200)
    shape = [1,.47,.265,.135,.107,.056,.041,.023,.017,.008,.005]
    for h,vol in enumerate(shape,1):
        q = f*h*math.sqrt((1+stiff*h*h)/(1+stiff))
        tau = (1.36*pow(190/f,.20))/(h**.56)
        n = min(len(t),int(6.4*FS*tau))
        s = t[:n]
        phi = gen.uniform(-.36,.36) + q * (TAU*s)
        env = np.exp(F(-1/tau)*s)
        amp = vol*gen.uniform(.84,1.13)*min(1,(1800/q)**1.28)
        # The stiff attack dies first. Two traces of detuning emerge on release.
        wave0 = np.sin(phi)
        if h < 5:
            wave0 *= .73 + .27*np.cos(F(TAU*q*.00081)*s)
        out[:n] += amp * wave0 * env * (.73 + .27*env**5)
    # Low-level keyed action noise, separate from the rainfall layer.
    s=t[:int(FS*.084)]
    click = np.convolve(gen.standard_normal(len(s)).astype(F),np.hanning(19).astype(F)/4.0,'same')
    out[:len(s)] += click*.064*np.exp(-s*89)
    out *= (1-np.exp(-t*289))*ease((t[-1]-t)/.19)
    return out

def piano(out, gen):
    # Cache one struck note per key. Pedal lifts at harmonic pivots stop bass
    # notes from spilling unreasonably far into the next harmony.
    groups={}
    for bar, events in enumerate(PIANO):
        for beat,note,touch in events:
            time=(bar*3+beat)*BEAT + gen.normal(0,.013) + .018*math.sin(bar*.91)
            groups.setdefault(note,[]).append((time,touch,bar))
    for note,events in groups.items():
        tone=felt(note)
        for start,touch,bar in events:
            gain=(touch/57)**1.61*(.80 if note<47 else 1)
            duration=max(.71,(bar+1)*2.5-start+(.27 if note<55 else .72))
            n=min(len(tone),round((duration+.84)*FS))
            x=tone[:n].copy()
            cut=round(duration*FS)
            if cut<n:
                x[cut:]*=np.exp(np.arange(n-cut,dtype=F)*F(-5.4/FS))
            place(out,x,start,np.clip((note-58)*.017,-.35,.36),gain)

def strings(out,gen):
    env=[1,.42,.31,.168,.115,.084,.078,.042,.027,.021]
    # Each desk has two slightly different players. Use an interpolated
    # harmonic table, so the bow's vibrato moves all partials together.
    for desk,part in enumerate(STRINGS):
        for player in range(2):
            pan=[-.19,.36,-.45,.17][desk]+(-.14 if player==0 else .14)
            h=np.arange(4096,dtype=F)*F(2*np.pi/4096)
            body=np.zeros_like(h)
            for k,v in enumerate(env,1):
                body += v*gen.uniform(.69,1.21)*np.sin(k*h+gen.uniform(0,2*np.pi))
            body=np.r_[body,body[0]].astype(F)
            for a,b,note,level in part:
                start=a+gen.uniform(-.15,.10)
                tail=gen.uniform(.48,.90)
                t=timeline(b-start+tail)
                swell=ease(t/gen.uniform(.58,1.10))*ease((b+tail-start-t)/(tail+.29))
                swell*=.92+.08*np.sin((1.86+.08*player)*t+gen.uniform(0,6))
                f=hz(note)*2**((gen.normal(0,1.76)+player*3.4-1.70)/1200)
                rate=gen.uniform(4.35,5.5)
                phase=t*f + F(gen.uniform(0,1))
                # Modulate phase in cycles. Vibrato develops after the bow settles.
                phase+=F(.0032*f/(2*np.pi*rate))*np.sin(TAU*rate*t+.71*np.sin(2.51*t))*ease(t/.84)
                phase+=F(.00087*f)*np.sin(t*1.39+gen.uniform(0,6.2))
                phase=(phase-np.floor(phase))*4096
                idx=phase.astype(np.int32)
                s=body[idx]+(body[idx+1]-body[idx])*(phase-idx.astype(F))
                place(out,s*swell,start,pan,level*.248)

def coloured(gen,n,breaks):
    # A short spectral kernel shapes each independent noise block. There are
    # no repeated noise loops or captured sounds.
    count=65536
    f=np.fft.rfftfreq(count,1/FS)
    shape=np.interp(f,*zip(*breaks)).astype(F)
    win=np.sqrt(np.hanning(count)).astype(F)
    out=np.zeros(n+count*2,dtype=F)
    for i in range(0,n+count,count//2):
        white=gen.standard_normal(count,dtype=F)
        burst=np.fft.irfft(np.fft.rfft(white)*shape,n=count).astype(F)
        out[i:i+count]+=burst*win
    return out[count//2:count//2+n]

def room(stereo,gen):
    """Small scoring stage with synthetic early reflections and a diffuse tail."""
    t=timeline(3.65)
    fftlen=262144
    step=fftlen-len(t)+1
    dry=stereo.copy()
    for ch in range(2):
        ir=np.zeros_like(t)
        for top,fall,amp in [(1100,1.92,1),(3970,2.73,.49),(10020,4.8,.14)]:
            q=coloured(gen,len(t),[(0,0),(72,.22),(166,1),(top*.62,.93),(top,.18),(top*1.34,0)])
            ir+=amp*q*np.exp(-fall*t)
        ir*=ease((t-.020)/.054)
        ir*=.215/math.sqrt(float(ir@ir))
        for delay,gain in [(.021,.079),(.035,-.046),(.043,.056),(.067,.039),(.083,-.023)]:
            ir[round((delay+gen.uniform(-.003,.003))*FS)]+=gain
        kernel=np.fft.rfft(ir,fftlen)
        send=.72*dry[:,ch]+.28*dry[:,1-ch]
        for i in range(0,LENGTH,step):
            amount=min(fftlen,LENGTH-i)
            mix=np.fft.irfft(np.fft.rfft(send[i:i+step],fftlen)*kernel,n=fftlen)
            stereo[i:i+amount,ch]+=mix[:amount].astype(F)

def rainfall(out,gen):
    t=timeline(SECONDS)
    arc=np.interp(t,[0,1.0,5,7,14,20,32,38,46,50,55,58.6,60],
                  [.89,1,.92,.70,.75,.53,.38,.25,.24,.39,.46,.42,.12]).astype(F)
    bed=[(0,0),(47,0),(94,.23),(245,.5),(750,.32),(1530,.44),(2450,.59),
         (4370,.47),(6700,.31),(10000,.12),(14500,.036),(20200,0)]
    rain=np.empty_like(out)
    for k in range(2):
        rain[:,k]=.039*coloured(gen,LENGTH,bed)
    drops=timeline(.116)
    for start in np.cumsum(gen.exponential(.073,1300)):
        if start>=SECONDS:break
        f=gen.uniform(720,3220)
        amp=.006+gen.random()**4*.046
        decay=gen.uniform(82,240)
        # A short upward chirp from the trapped air bubble below an impact.
        s=np.sin(TAU*f*drops*(1+.84*drops))*np.exp(-decay*drops)*ease(drops/.00076)
        s+=.24*gen.standard_normal(len(drops),dtype=F)*np.exp(-432*drops)
        place(rain,s,start,gen.uniform(-.92,.92),amp)
    out+=rain*arc[:,None]

def pcm24(path,signal,gain,gen):
    with wave.open(str(path),'wb') as w:
        w.setnchannels(2);w.setframerate(FS);w.setsampwidth(3)
        for i in range(0,LENGTH,FS*2):
            x=signal[i:i+FS*2]*F(gain*8388607)
            # Triangular dither, with silence retained at both endpoints.
            x+=gen.random(x.shape,dtype=F)-gen.random(x.shape,dtype=F)
            if i==0:x[0]=0
            if i+len(x)==LENGTH:x[-1]=0
            y=np.rint(x).clip(-8388608,8388607).astype('<i4')
            w.writeframesraw(y.view('u1').reshape(-1,4)[:,:3].tobytes())

def loudness(path):
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        ffmpeg=get_ffmpeg_exe()
    except ImportError:ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg:return {}
    command=[ffmpeg,'-hide_banner','-nostats','-i',str(path),'-af',
             'ebur128=peak=true:framelog=verbose','-f','null','-']
    p=subprocess.run(command,capture_output=True,text=True,check=True)
    summary=p.stderr.rsplit('Summary:',1)[-1]
    keys={'integrated_lufs':'I','range_lu':'LRA','true_peak_dbtp':'Peak'}
    return {k:float(re.search(r'\b'+label+r':\s*([-\d.]+)',summary).group(1)) for k,label in keys.items()}

def db(v):return round(float(20*np.log10(max(1.e-12,float(v)))),3)

def check(path):
    with wave.open(str(path),'rb') as w:
        assert (w.getsampwidth(),w.getframerate(),w.getnchannels(),w.getnframes())==(3,FS,2,LENGTH)
        analysis={'filename':path.name,'duration_s':LENGTH/FS,'frames':w.getnframes(),
                  'sample_rate_hz':FS,'channels':2,'pcm_bits':24,'seed':SEED}
        raw=np.frombuffer(w.readframes(LENGTH),dtype='u1').reshape(-1,3)
    pcm=raw[:,0].astype('i4')+(raw[:,1].astype('i4')<<8)+(raw[:,2].astype('i4')<<16)
    pcm=((pcm ^ 0x800000)-0x800000).reshape(-1,2).astype('f4')/F(8388608)
    analysis['source']='Original composition. All instrumental, room and rain sounds are procedurally synthesised. No audio sample files.'
    analysis['meter']='3/4 at 72 quarter notes per minute'
    analysis['peak_dbfs_LR']=[db(v) for v in np.max(np.abs(pcm),axis=0)]
    analysis['rms_dbfs_LR']=[db(v) for v in np.sqrt(np.mean(pcm*pcm,axis=0,dtype='f8'))]
    analysis['stereo_correlation']=round(float(np.sum(pcm[:,0]*pcm[:,1],dtype='f8')/np.sqrt(np.prod(np.sum(pcm*pcm,axis=0,dtype='f8')))),5)
    analysis['clipped_samples']=int(np.count_nonzero(np.abs(pcm)>=.9999998))
    analysis['first_and_last_sample_silent']=bool(np.max(np.abs(pcm[[0,-1]]))==0)
    analysis['cues']=[{'start_s':a,'end_s':b,'name':name,'rms_dbfs':db(np.sqrt(np.mean(pcm[a*FS:b*FS]**2,dtype='f8')))} for a,b,name in CUES]
    analysis['last_100ms_rms_dbfs']=db(np.sqrt(np.mean(pcm[-FS//10:]**2,dtype='f8')))
    analysis.update(loudness(path))
    analysis['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    assert analysis['clipped_samples']==0 and analysis['first_and_last_sample_silent']
    if 'true_peak_dbtp' in analysis:assert analysis['true_peak_dbtp']<=-1.4
    return analysis

def render(path):
    gen=np.random.default_rng(SEED)
    out=np.zeros((LENGTH,2),dtype=F)
    piano(out,gen);strings(out,gen)
    room(out,gen);rainfall(out,gen)
    t=timeline(SECONDS)
    out*= (ease(t/.37)*ease((60-t)/2.0))[:,None]
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d)/'measure.wav'
        initial=.81/float(np.max(np.abs(out)))
        pcm24(temp,out,initial,gen)
        m=loudness(temp)
        # -3.2 dB is the measured correction for this score with the default
        # seed. Keep the same mix if FFmpeg is unavailable on a rebuild.
        adjust=min(-19.0-m['integrated_lufs'],-2.3-m['true_peak_dbtp']) if m else -3.2
        gain=initial*10**(adjust/20)
    pcm24(path,out,gain,gen)
    report=check(path)
    path.with_suffix('.audio.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'13_Animation'/'After_Rain.wav')
    p.add_argument('--check',action='store_true',help='Measure the existing WAV without rendering')
    args=p.parse_args()
    if args.check:print(json.dumps(check(args.output),indent=2))
    else:render(args.output)
