"""Architectural and optical assertions specific to no. 23.
Called by union_forum_qa.py 13. Uses CPU arrays only.
"""
from math import dist
import numpy as np

def inspect(seq,edl,frames,shots,depth,width,height,optics):
    import union_twenty_three as t
    from unionlife import H,HL
    import campus_api as api,geo as g,reel
    N=edl['last']-edl['first']+1
    assert N==54 and len(seq)==N
    def local(p):
        x,y,z=p;x-=H.x;y-=H.y
        return np.array([x*H.ca+y*H.s,y*H.ca-x*H.s,z-H.z])
    def refs(id,chapter=''):
        return np.array([local(q) for proto,group,asset,q,angle,scale in g.REFS
                         if proto is None and asset==id and chapter in group])
    front=refs(t.SASH)
    assert len(front)==3 and np.ptp(front[:,0])<.01
    assert len(front[front[:,1]<4.5])==2 and len(front[front[:,1]>4.6])==1
    A=refs(t.h.TILE,'111A');C=refs(t.h.TILE,'111C')
    assert len(A)==10 and len(C)==12
    A=A.mean(0);C=C.mean(0)
    assert .18<A[1]<.99 and 6.6<C[1]<7.25
    assert len(refs(t.h.SETTEE,'111C'))==2 and len(refs(t.h.SETTEE,'111A'))==2
    assert len(refs(t.RACKET,'111A'))==2 and len(refs(t.RACKET,'111B'))==1
    upper='The Huntley • booths to upstairs lounge'
    approach='Students’ Union • Gower Street to the Huntley'
    tables='The Huntley • upstairs tables'
    q=api.ROUTES
    assert dist(q[approach][-1],q[upper][0])<.002
    assert min(dist(p,q[tables][0])for p in q[upper])<.002
    assert abs(q[upper][-1][2]-q[upper][0][2]-HL)<.002
    # Coordinates of visible features, in the actual local geometry.
    black=H.p(*C)
    points={
        'sash':H.p(.043,float(front[:,1].max())+.172,HL+1.554),
        'leftCase':H.p(.831,7.254,HL+1.282),
        'ironwork':black,'rightCase':H.p(3.316,7.254,HL+1.282),
        'shield':H.p(3.914,6.665,HL+1.731),
        'goldShade':H.p(2.251,7.059,HL+2.144)}
    results=[];eyes=[];dirs=[]
    P=np.array(list(points.values()))
    gate=36.*816/1920
    for i,cam in seq.items():
        basis=np.array(optics(cam,1920,816,np.zeros(3)))
        eye,right,up,fwd=basis[:12].reshape(4,3)
        d=P-eye;z=d@fwd
        px=.5+(d@right)*cam['lens']/36./z
        py=.5-(d@up)*cam['lens']/gate/z
        assert np.all(np.diff(px[:5])>0.) and abs(px[2]-.5)<.05
        assert np.all((px>.003)&(px<.997)&(py>.003)&(py<.997)),(i,px,py)
        # Validate the entire cone against the door reveals.
        cross=[]
        for aa in (-1,1):
            for bb in (-1,1):
                ray=fwd+(18.*aa*right+gate*.5*bb*up)/cam['lens']
                q0=local(eye);r=local(eye+ray)-q0
                cut=q0+r*((4.683-q0[1])/r[1])
                cross.append(cut[0])
        eyes.append(eye);dirs.append(fwd)
        results.append(dict(frame=edl['first']+i,localEye=local(eye).round(4).tolist(),
            field={k:[round(float(a),5),round(float(b),5)]for k,a,b in zip(points,px,py)},
            jambMarginM=round(float(min(min(cross)-.403,2.682-max(cross))),5)))
    # Symmetric acceleration and deceleration, no sudden reorientation.
    distance=np.linalg.norm(np.diff(eyes,axis=0),axis=1)
    change=np.rad2deg(np.arccos(np.clip(np.sum(np.array(dirs[:-1])*np.array(dirs[1:]),axis=1),-1.,1.)))
    assert np.allclose(distance,distance[::-1],atol=1e-6)
    assert np.all(np.diff(distance[:27])>0.) and distance.max()<.028 and change.max()<.55
    # Compare projected points with actual non-glass ray depth in the CPU
    # proof images. This detects e.g. an opaque wall in front of a case.
    for k,i in enumerate(frames):
        r=results[i]
        p=np.array(seq[i]['eye'])
        r['depthCheckMetres']={}
        for label in ('leftCase','ironwork','rightCase','shield','goldShade'):
            u,v=r['field'][label]
            x=int(width*u);y=int(height*v)
            value=float(depth[k,y,x])
            if value>0.:
                hit=1./value
                expected=float((np.array(points[label])-p)@dirs[i])
                r['depthCheckMetres'][label]=[round(expected,4),round(hit,4)]
                assert hit>expected-.32,(i,label,expected,hit)
            else:raise AssertionError((i,label,'no visible surface'))
    return dict(first=edl['first'],last=edl['last'],durationFrames=N,gateMm=[36.,gate],
        maxPanDegreesPerFrame=round(float(change.max()),5),lensMm=float(seq[0]['lens']),
        speedMPerSecond=[round(float(d*24),5) for d in distance],
        firstFloorHeightM=HL,frontSashCentres=front.round(4).tolist(),
        whiteTileCentre=A.round(4).tolist(),blackTileCentre=C.round(4).tolist(),
        minRevealClearanceM=min(x['jambMarginM']for x in results),
        uprightProjectedPoints=results)

