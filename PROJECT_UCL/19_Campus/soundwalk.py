"""Passage. Original procedural stereo ambience tied to route 116.
Python + NumPy. No downloaded sound, speech, sampled performance or musical score.
Playback clock and eye points come from the distributed camera matrices.
"""
import json, math, wave, hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np

D=Path(__file__).resolve().parent
SR=48000
FPS=24
SPF=SR//FPS
FOLDER=D/'Explore'/'data'
OUT=D/'tests'/'Passage.wav'
LOG=D/'tests'/'Passage_sound.json'
rng=np.random.default_rng(1161826)
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def trajectory():
    meta=read(FOLDER/'inside.json')
    track=read(D/'journey'/'track.json')
    row=next(q for q in meta['walks']if q['id']==int(track['camera'])==116)
    assert row['frames']==2717 and meta['sha256']==track['source']
    raw=np.fromfile(FOLDER/row['file'],dtype='<f4').reshape(row['frames'],36)
    assert np.array_equal(raw[:,35],np.arange(1,2718))
    pos=raw[:,32:35].astype(float)
    assert max(np.abs(pos[q['frame']-1]-q['eye']).max()for q in track['frames'])<.0006
    return pos,track['source']
P,SOURCE=trajectory()
N=len(P)*SPF
duration=N/SR
time=np.arange(len(P))/FPS
x,y,z=P.T
tape=np.zeros((2,N),dtype='f4')
def smooth(x):
    a=np.clip(x,0.,1.)
    return a*a*(3-2*a)
def passage(a,b):return smooth((y-a)/(b-a))
def first(y0):return float(np.interp(y0,y,time))
def db(v):return 20*math.log10(max(float(v),1e-10))
def rms(v):return np.mean(v*v,dtype='f8')**.5
@lru_cache(maxsize=90)
def curve(n,lo,hi,slope):
    f=np.fft.rfftfreq(n,1/SR)
    return ((1+(lo/np.maximum(f,.1))**8)**-.5*(1+(f/hi)**8)**-.5*(np.maximum(f,lo)/lo)**(-slope)).astype('f4')
def noise(n,lo,hi,slope=.6):
    nfft=1<<(n-1).bit_length()
    spec=np.fft.rfft(rng.standard_normal(nfft,dtype=np.float32))
    spec*=curve(nfft,lo,hi,slope)
    v=np.fft.irfft(spec,nfft)[:n].astype('f4')
    return v/max(1e-6,rms(v))
def add(sample,v,pan=0.,gain=1.):
    if sample>=N:return
    sz=min(len(v),N-sample)
    p=np.clip(pan,-.95,.95)
    for k,a in enumerate((-1,1)):
        delay=int(max(0.,-a*float(p))*22) if np.ndim(p)==0 else 0
        size=min(sz,N-sample-delay)
        if size<=0:continue
        level=gain*np.sqrt(1+a*p)
        if np.ndim(level):level=level[:size]
        tape[k,sample+delay:sample+delay+size]+=v[:size]*level
def wandering(seconds):
    t=np.arange(-seconds,duration+2*seconds,seconds)
    return np.interp(time,t,rng.uniform(.74,1.19,len(t)))
def bed(env,lo,hi,slope,spread):
    # Independent equal-power, 50% overlapped tiles. No looped ambience.
    length=131072;hop=length//2
    weight=np.sin(np.pi*(np.arange(length)+.5)/length).astype('f4')
    for j in range(-hop,N,hop):
        a,b=max(0,j),min(N,j+length);sz=b-a
        w=weight[a-j:b-j]*np.interp(np.arange(a,b)/SR,time,env).astype('f4')
        mid=noise(length,lo,hi,slope)[a-j:b-j]*w*math.sqrt(1-spread**2)
        side=noise(length,lo,hi,slope)[a-j:b-j]*w*spread
        tape[0,a:b]+=mid+side
        tape[1,a:b]+=mid-side

def spaces():
    # Gate, courtyard, colonnade, inner threshold and Donaldson stair.
    gate=passage(-66.7,-56.2); port=passage(-9.7,1.7)
    foyer=passage(5.91,10.59); reading=passage(22.92,27.42)
    road=(.97-.47*gate)*np.exp(-np.maximum(0,y+66)/24.5)
    road*=1-.912*foyer
    air=(1-.44*port)*(1-.968*foyer)
    bed(.418*road*wandering(4.81)+.041*air,48,545,1.09,.282)
    bed(.169*road*wandering(2.37)+.021*air,205,2350,.73,.494)
    bed(.087*air*wandering(2.96),116,1220,.93,.51)
    leaves=air*passage(-65,-54)*(1-passage(-20,-5))
    bed(.037*leaves*wandering(1.296)*wandering(3.66),680,6220,.91,.579)
    bed(.045*(.42+port*.72+foyer*.27-reading*.773)*wandering(5.04),88,528,1.17,.36)
    bed((.012+.019*foyer-.013*reading)*wandering(3.45),431,2670,.77,.515)
    # A soft tyre pass at the back of the listener, before the gate closes the street off.
    for centre,width,power,direction in ((2.24,1.21,.386,1),(7.54,1.67,.142,-1),(15.96,2.44,.052,1)):
        start=max(0,int((centre-width*4)*SR))
        n=int((centre+4*width)*SR)-start
        u=((np.arange(n)+start)/SR-centre)/width
        p=direction*.736*np.tanh(u*.81)
        g=power*(1+u*u)**(-.842)*smooth((4-np.abs(u))/.901)
        tyres=noise(n,215,2620,.81)*.512+noise(n,47,316,1.01)*.827
        # Phase-continuous low drivetrain components under the broader road noise.
        phase=np.cumsum((97.3-8*np.tanh(u*.98)+.73*np.sin(u*1.3))*(2*np.pi/SR))
        tyres+=.147*np.sin(phase)+.042*np.sin(2*phase+.12)
        add(start,tyres*g,pan=p)

def birds():
    # Sparse phrases at different trees, with short breath attacks and shifting partials.
    for origin,pitch,pan,num in [(-62.3,2051,-.64,3),(-54.1,2585,.63,2),(-43.8,2014,-.74,3),
                                  (-31.6,2381,.51,4),(-18.8,1872,.47,2),(-9.1,2419,-.69,2)]:
        t=first(origin)
        for i in range(num):
            d=rng.uniform(.085,.218);n=int(d*SR);s=np.arange(n)/SR;u=s/d
            f=pitch*rng.uniform(.937,1.092)*(1+.132*np.sin(u*4.42+i*.85)+.024*np.sin(108*s+.37*i)-.085*u)
            phase=np.cumsum(f)*2*np.pi/SR
            env=np.sin(np.pi*u)**1.335*(.85+.135*np.sin(92*s))
            tone=(np.sin(phase)+.121*np.sin(2*phase+.44)+.027*noise(n,1800,4110))*env
            vol=rng.uniform(.031,.066)*(.558 if origin>-24 else 1)
            add(round(t*SR),tone,pan,vol)
            add(round((t+.054)*SR),tone,-pan*.45,vol*.127)
            t+=d+rng.uniform(.034,.128)

def steps():
    # Use horizontal arc length and local change in altitude to vary stride on landings.
    delta=np.diff(P,axis=0,prepend=P[:1]);length=np.linalg.norm(delta[:,:2],axis=1)
    rise=np.convolve(np.abs(delta[:,2]),np.ones(11)/11,mode='same')
    stair=smooth((rise*FPS-.05)/.396)
    cadence=np.minimum(2.17,length*FPS/(.735-.243*stair))
    rhythm=np.cumsum(cadence*(1+rng.normal(0,.016,len(P))))/FPS
    events=[];k=.537;i=0
    while k<rhythm[-1]:
        t=np.interp(k,rhythm,time);fr=round(t*FPS);idx=int(t*SR)
        glass=passage(6.71,10.632)[fr];port=passage(-10.51,1.24)[fr]
        library=passage(24.1,27.14)[fr];stairs=stair[fr]
        hard=.84+.13*stairs-.46*library
        gain=(.103+.021*port+.013*stairs-.021*glass-.047*library)*rng.uniform(.754,1.163)
        pan=(-1 if i%2 else 1)*rng.uniform(.08,.192)
        n=16384;s=np.arange(n)/SR
        def impulse(offset,attack,fall):
            u=np.maximum(0,s-offset)
            return (1-np.exp(-u/attack))*np.exp(-u/fall)
        # Soft leather heel, sole roll, and a much weaker push-off.
        heel=impulse(.011,.0037,rng.uniform(.029,.048))
        ball=impulse(rng.uniform(.061,.094),.008,rng.uniform(.028,.056))
        rub=impulse(rng.uniform(.004,.019),.011,rng.uniform(.032,.069))
        toe=impulse(rng.uniform(.15,.19),.005,.026)
        v=noise(n,69,228,.54)*(.882*heel+.411*ball)
        v+=noise(n,209,730,.571)*(.67*heel+.42*ball+.127*toe)*hard
        v+=noise(n,445,3445,.55)*(.403*rub+.126*toe)*hard*rng.uniform(.48,1.15)
        v+=noise(n,1044,4360,.66)*impulse(.012,.0013,.0094)*.416*hard
        v*=smooth((s[-1]-s)/.025)
        v=v*gain
        add(idx,v,pan)
        room=.031+.093*port+.104*glass-.152*library
        for lag,level,side in [(.022,.49,-.69),(.041,.363,.46),(.075,.261,-.29)]:
            add(idx+round(SR*lag*rng.uniform(.87,1.184)),v,side,room*level)
        # Incoherent diffuse return. Gallery decay is longer than the reading room.
        rt=.332+.445*port+.587*glass-.894*library
        m=65536;u=np.arange(m)/SR
        tail=smooth(u/.037)*np.exp(-6.908*u/rt)
        for ch in range(2):
            colour=noise(m,113,1228,.693)
            a=idx+int(.031*SR);b=min(a+m,N)
            if a<b:tape[ch,a:b]+=colour[:b-a]*tail[:b-a]*gain*room*.548
        events.append([round(float(t),4),int(fr+1),round(float(P[fr,2]),3)])
        i+=1;k+=rng.uniform(.925,1.077)
    return events

def loudness(a):
    # Approximate K-weighting in 400 ms Hann windows. Relative gate at -10 dB.
    n=int(SR*.4);f=np.arange(n//2+1)*2*np.pi/n
    z=np.exp(-1j*f)
    h=(1.53512486-2.69169619*z+1.19839281*z*z)/(1-1.69065929*z+.73248077*z*z)
    h*=(1-2*z+z*z)/(1-1.99004745*z+.99007225*z*z)
    weight=np.abs(h)**2;win=np.hanning(n).astype('f4')
    norm=2/(n*np.sum(win*win));energies=[]
    for j in range(0,N-n+1,n//4):
        spec=np.fft.rfft(a[:,j:j+n]*win)
        energies.append(float(np.sum(np.abs(spec)**2*weight)*norm))
    e=np.array(energies);e=e[e>10**(-69.309/10)];e=e[e>e.mean()*.1]
    return float(-.691+10*math.log10(e.mean()))

def render():
    spaces();birds();events=steps()
    for side,sec in ((0,1.27),(1,3.13)):
        v=smooth(np.linspace(0,1,int(SR*sec))).astype('f4')
        if side:tape[:,-len(v):]*=v[::-1]
        else:tape[:,:len(v)]*=v
    lu=loudness(tape)
    factor=min(.62/np.max(np.abs(tape)),10**((-26.0-lu)/20))
    tape[:]*=factor
    assert np.isfinite(tape).all() and np.max(np.abs(tape))<.622
    assert np.max(np.abs(tape[:,[0,-1]]))<1e-8
    OUT.parent.mkdir(exist_ok=True)
    with wave.open(str(OUT),'wb') as f:
        f.setparams((2,2,SR,N,'NONE','not compressed'))
        for j in range(0,N,SR):
            a=tape[:,j:j+SR].T
            data=np.rint(a*32767+rng.random(a.shape)-rng.random(a.shape)).astype('<i2')
            if j==0:data[0]=0
            if j+SR>=N:data[-1]=0
            f.writeframesraw(data.tobytes())
    with wave.open(str(OUT),'rb')as f:
        assert (f.getnframes(),f.getframerate(),f.getnchannels(),f.getsampwidth())==(5434000,48000,2,2)
        pcm=np.frombuffer(f.readframes(N),'<i2').reshape(-1,2).T.astype('f4')/32768
    points=[0,first(-61),first(-10.99),first(-.13),first(9.85),first(26.43),duration]
    regions=[]
    for key,u,v in zip(('street','courtyard','stairs','portico','gallery','library'),points,points[1:]):
        a=pcm[:,round(u*SR):round(v*SR)]
        regions.append((key,round(u,3),round(v,3),round(db(rms(a)),2)))
    report=dict(source=SOURCE,scene='Procedural sound for route 116',fps=FPS,video_frames=len(P),
        duration_seconds=duration,sample_rate=SR,sample_frames=N,peak_dbfs=round(db(np.max(np.abs(pcm))),2),
        estimated_lufs=round(loudness(pcm),2),channel_rms_dbfs=[round(db(rms(channel)),2)for channel in pcm],
        max_adjacent_sample_delta=round(float(np.abs(np.diff(pcm,axis=1)).max()),5),
        region_start_end_rms=regions,steps=len(events),sha256=hashlib.sha256(OUT.read_bytes()).hexdigest())
    print(json.dumps(report,indent=1))
    report['heel_time_frame_height']=events
    LOG.write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__':render()
