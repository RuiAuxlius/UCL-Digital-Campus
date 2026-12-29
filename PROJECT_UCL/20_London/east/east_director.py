"""Damped sight lines for selected walks, baked to regular Blender keys.
This pass changes camera heading and field of view, never the walked points.
All distance cues are metres from the start of their individual route.
"""
from math import pi,atan2,hypot,exp
def direct(camera,tracks):
    import mg,ops
    F=mg.F;Q=ops.Q
    def stage(title,lens,cues):
        a=tracks[title]
        ob=camera(a['id']);ob.data.lens=lens
        channels={(c.data_path,c.array_index):c for layer in ob.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves}
        def values(kind):return list(zip(*[[p.co.y for p in channels[kind,k].keyframe_points]for k in range(3)]))
        xyz=values('location');angles=values('rotation_euler')
        n=len(xyz);length=a['length']
        def ease(v):return max(0,min(1,v))**2*(3-2*max(0,min(1,v)))
        def nearby(y,old):return old+(y-old+pi)%(2*pi)-pi
        target=[]
        for i,((x,y,z),(tilt,roll,yaw)) in enumerate(zip(xyz,angles)):
            d=length*i/(n-1)
            # Re-evaluate the tangent from walked positions. Unwrapping the
            # yaw after conversion from track quaternion can retain a roll flip.
            lo=xyz[max(0,i-5)];hi=xyz[min(n-1,i+9)]
            u,v,w=(b-a for a,b in zip(lo,hi))
            yaw=atan2(-u,v)
            tilt=pi/2+atan2(w*.58,hypot(u,v))
            for lo,j,k,hi,pt,gain in cues:
                if not lo<d<hi:continue
                blend=gain*ease((d-lo)/(j-lo))*ease((hi-d)/(hi-k))
                X,Y,Z=pt
                u=X-x;v=Y-y;w=Z-z
                if hypot(u,v)<.182:continue
                az=nearby(atan2(-u,v),yaw)
                pitch=pi/2+atan2(w,hypot(u,v))
                # Fade a cue behind the shoulder before crossing the back axis.
                blend*=ease((pi-abs(az-yaw))/.902)
                tilt+=blend*(pitch-tilt);yaw+=blend*(az-yaw)
            if i:yaw=nearby(yaw,target[-1][1])
            target.append((tilt,yaw))
        kernel=[(j,exp(-.5*(j/5.771)**2))for j in range(-17,18)]
        for pt in channels['rotation_euler',1].keyframe_points:pt.co.y=0.
        for c,k in((0,0),(2,1)):
            curve=channels['rotation_euler',c]
            for i,point in enumerate(curve.keyframe_points):
                point.co.y=sum(w*target[min(n-1,max(0,i+j))][k]for j,w in kernel)/sum(w for j,w in kernel)
            curve.update()
        ob['Aim']='Tangent, artwork and skyline cues. 24 fps.'
    bridge=F.p(82.19,38.311,14.218);east=ops.ENTRY.p(.0,.0,15.771)
    earth=F.p(54.844,38.163,18.244);sculpture=F.p(48.913,39.818,3.61)
    art=Q.p(-21.323,9.693,5.677);reception=Q.p(-16.71,5.229,1.353)
    stage('UCL East | atrium to atrium',19.632,[
        (9.,13.,16.,19.,F.p(76.677,41.136,2.103),.76),
        (36.1,44.,62.,78.,bridge,.711),
        (77.,82.,91.,109.,(-139.23,-12.601,49.),.432),
        (100.,118.,161.,183.,east,.87),
        (168.,181.,198.,206.,ops.ENTRY.p(0,0,4.182),.82),
        (204.,207.,211.,214.,ops.ENTRY.p(-1.43,.0,1.826),.719),
        (215.,219.,220.,224.,art,.71),
        (220.,224.,226.,227.,reception,.947)])
    stage('UCL East | along the river to East Library',19.932,[
        (-3.,1.,7.,11.,F.p(76.761,41.201,3.176),.866),
        (17.,21.,26.,32.,sculpture,.862),
        (27.,31.,32.,36.,earth,.367),
        (34.,37.,40.,45.,F.p(55.812,51.934,2.674),.618),
        (43.,48.,57.,64.,F.p(45.031,32.114,12.542),.847),
        (55.,61.,65.,71.,earth,.365)])
    stage('One Pool Street | inside the atrium',18.711,[
        (4.,7.,9.,13.,art,.813),
        (10.,13.,14.6,16.,reception,.94)])
    stage('Marshgate | into the atrium',18.966,[
        (9.,13.,17.,20.,sculpture,.753),
        (17.,22.,27.,32.,F.p(49.197,38.426,5.081),.839)])
    stage('Marshgate | upper escalators and Project Space',18.149,[
        (10.,15.,17.,22.,earth,.249),
        (26.,32.,36.,40.,F.p(47.52,54.251,22.172),.476)])
    for name,d in tracks.items():
        if d['id'] in (90,91,92,93,134,135):camera(d['id'])['ev']=.292
        if name.startswith(('One Pool Street |','Marshgate |','Waterworks River |')):
            ob=camera(d['id'])
            if not ob.get('Aim'):
                stage(name,20.612,[])
