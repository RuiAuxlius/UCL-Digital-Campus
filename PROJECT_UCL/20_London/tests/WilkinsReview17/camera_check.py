"""Numerical review of the historic and the proposed film framing.

No geometry is created. Angles and clearances refer to simplified model sections.
Run from anywhere using a NumPy/SciPy environment and python -B.
"""
from experiment import base, np, json, oldcam, vcart, vp, art, BAYS, X, WINS, Z, proj
from experiment import ellipse, solve, stats, least_squares, mstory, basis, observed

def triple(q):
    return dict(eye=q[:3]+[0,0,Z],lens=q[6]*36/498,stats=stats(q,1,1),
                projected_piers=rear_piers(q))

def rear_piers(q):
    out=[]
    for s in (-1,1):
        v=np.array([[s*3.34+.273*i,42.882+.3405*j,h]
                    for i in (-1,1) for j in (-1,1) for h in (0.,4.73)])
        r=proj(q,v)
        out.append([*r.min(axis=0),*r.max(axis=0)])
    return out

def occlusion_checks(q):
    """Back-cast each outer-window reference observation through both small piers."""
    masks=[]
    for point in observed:
        ray=basis(q) @ np.r_[(point-q[7:9])/[q[6],-q[6]],-1]
        hit=False
        for s in (-1,1):
            lo=np.array([s*3.34-.273,42.882-.3405,0.])
            hi=np.array([s*3.34+.273,42.882+.3405,4.73])
            ts=(np.array([lo,hi])-q[:3])/ray[None,:]
            hit |= max(0.,ts.min(axis=0).max()) < min(ts.max(axis=0).min(),(-11.79-q[0])/ray[0])
        masks.append(bool(hit))
    return masks

def art_axis():
    # Perspective sampling of one straight line in equal increments is fractional linear.
    n=np.arange(len(art))
    def error(q):
        return q[0]+q[1]/(q[2]-n)-art[:,0]
    a=least_squares(error,[-135,4460,12.2],bounds=([-900,0,5.1],[180,40000,80]))
    return dict(wall_edge_vp=vcart(art),equal_spacing_vp_x=a.x[0],
                rms_u=np.mean(a.fun**2)**.5)

def sequence(t):
    """t in [0,1]. Fixed height, level lens. Sensor width 36 mm, horizontal fit."""
    v=.45*(t-.5)-.275*np.cos(t*np.pi)
    x,y,z=4.92,45.2+.64*v,1.57
    yaw=np.arctan2(46.45-y,-6.521-x)
    return np.array([x,y,z,yaw,0.,0.,27.8/36*2048,1024.,429.+.052*2048,2.975,1.27])

def sight(q):
    # Height margin at visible middle fanlight caps, relative to the two
    # edges of the simplified arch. No mesh ray tracing or pixel synthesis.
    v=np.array([[-11.79,y,4.075] for y in WINS[1:3]])
    ab=BAYS[1:3]; out=[]
    for x in (X,-7.299):
        r=q[:3]+(x-q[0])/(v[:,0:1]-q[0])*(v-q[:3])
        z=(r[:,1]-ab.mean(axis=1))/np.ptp(ab,axis=1)*2
        margin=q[9]+np.sqrt(np.maximum(0,1-z*z))*q[10]-r[:,2]
        span=np.minimum(r[:,1]-ab[:,0],ab[:,1]-r[:,1])
        out.extend(np.stack([span,margin],axis=1))
    arcs=[ellipse(q,i) for i in range(4)]
    roof=np.array([r[np.argmin(r[:,1])] for r in arcs])
    spring=np.array([[r[:,0].min(),r[:,0].max()]for r in arcs])
    return dict(eye=q[:3]+[0,0,Z],crown_px=roof,span_px=spring,
                fanlight_px=proj(q,v),minimum_margins=np.min(out,axis=0),
                small_pier_box=rear_piers(q)[0])

def simplify(x):
    if isinstance(x,dict):return {k:simplify(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [simplify(v)for v in x]
    if isinstance(x,np.ndarray):return np.round(x,4).tolist()
    if isinstance(x,float):return round(x,4)
    return x

def main():
    p=oldcam()
    _,alt=solve(1,1,1,1,0)
    rows=[sight(sequence(t)) for t in np.linspace(0,1,72)]
    results=dict(original=dict(eye=p[:3]+[0,0,Z],lens=p[6]*36/498,vp_x=vp(p),
             stats=stats(p,2,1),dishes=mstory(p)[-1],blocked=occlusion_checks(p)),
             art=art_axis(),discarded={**triple(alt),'blocked':occlusion_checks(alt)},
             study=dict(target=[X,46.45,Z+1.57],lens=27.8,shift=[0.,.052],frames=72,
               margins=np.min([row['minimum_margins']for row in rows],axis=0),
               crop=[min(r['span_px'][:,0].min()for r in rows),
                     max(r['span_px'][:,1].max()for r in rows)],
               samples=[rows[i]for i in (0,35,71)]),
             stats_key=['both arches RMS','holdout RMS','window RMS','cornice x',
                        'cornice y','x axis vp u','x axis vp v'])
    results=simplify(results)
    (base/'optics.json').write_text(json.dumps(results,indent=1)+'\n')
    print(results['art'])
    print('previous',results['original'])
    print('alternate',results['discarded'])
    print('movie',results['study']['margins'],results['study']['crop'])
if __name__=='__main__':main()

def original_plate(t):
    v=.45*(t-.5)-.275*np.cos(t*np.pi)
    o=np.array([2.693-1.042*v,52.418-.265*v,2.773+.199*v-Z])
    f=np.array([-4.985-.185*v,44.496,3.189-.23*v-Z])-o
    return np.r_[o,np.arctan2(f[1],f[0]),np.arcsin(f[2]/np.linalg.norm(f)),0,
                 22.75/36*2048,1024,429,2.975,1.27]

def motion():
    """Approximate centre-of-cut transport at shutter .422, in native pixels.
    Test points do not include rack occlusion, optical diffusion, grade, or encoding.
    """
    pts={'window':np.array([[-11.79,y,z] for y in WINS for z in (1.,2.748,4.072)]),
         'arches':np.array([[X,y,z] for y in BAYS.ravel() for z in (1.55,2.975)]),
         'lamp':np.array([[x,y,4.297] for x in (-9.084,-5.023,-1.723,1.723,5.023)
                          for y in (40.95,44.72,48.44,52.16)]),
         'seat':np.array([[x*s,y,.86] for s in (-1,1) for x in (1.238,1.919,2.593,3.264,3.94)
                   for y in (39.937,40.786,41.657,43.857,44.663,45.458,46.296,47.121,47.947,48.749,49.568)])}
    data={}
    for f in (original_plate,sequence):
        records={}
        for k,v in pts.items():
            q=f(.5)
            p=proj(q,v)
            mask=((p>0)&(p<[2048,858])).all(axis=1)&(((v-q[:3])@basis(q))[:,2]<0)
            d=proj(f(.5-.211/71),v)-proj(f(.5+.211/71),v)
            records[k]=dict(count=int(mask.sum()),
                min_median_p95_max=np.quantile(np.linalg.norm(d[mask],axis=1),[0,.5,.95,1]))
        data[f.__name__]=records
    (base/'motion.json').write_text(json.dumps(simplify(data),indent=1)+'\n')

if __name__=='__main__':motion()
