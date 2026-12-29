"""Count nested seats and check physical support and projected landmarks.
These measurements test the reconstruction, not the actual rooms.
"""
import sys,os,json
from pathlib import Path
from collections import defaultdict,Counter
from L06_controls import build,geo,rrcheck,np,floorquads,project

REPORT=build.HERE/'research'
T=build.HERE/'tests'
EXPECTED={
    'L07':{'Window desks':24,'Shared terminals':8,'Six near group study':6,'Quiet posts':3,
           'Glazed tables':6,'Meeting table':10,'Group study':6,'Enquiry counter':1},
    'L14':{'Paired desk lamps':8}
}
TYPES={'L07 Quiet armature','L07 Glass armature','L07 Ergonomic','L14 • Library chair'}
ANCHORS={
    'L07':{703:{'feedback box':(1.016,7.298,1.233),'left window table':(-2.422,12.938,1.171),'arch':(5.494,18.737,1.894)},
           706:{'near glass boss':(4.327,17.08,.733),'far glass boss':(6.436,17.30,.733),
                'arch crown':(5.494,18.737,1.894)}},
    'L14':{1401:{'near shade':(1.795,4.263,1.212),'far shade':(1.795,5.911,1.212),
                'window sill':(1.706,7.53,1.542),'electrical outlet':(2.633,7.404,1.041)},
           1402:{'map':(-1.354,-.041,1.684),'bird':(1.402,-.041,1.878),
                 'spring':(.838,.032,2.144),'label':(-.445,-.075,2.948)}}
}

def controls(code):
    module,rails,data=build.draw(code)
    rec=json.loads((REPORT/'verification.json').read_text('utf-8'))['scenes'][code]
    assert rec['module_sha256']==data['module_sha256']
    root=defaultdict(list)
    for p,g,t,loc,rot,scale in geo.REFS:
        root[p].append((g,t,rrcheck.transform(loc,rot,scale,geo)))
    base={}
    for (p,g,mat,*_),q in geo.DATA.items():
        if p in TYPES:
            base[p]=min(float(np.frombuffer(q[0],dtype='f4').reshape(-1,3)[:,2].min()),base.get(p,1e6))
    surfaces=floorquads([0.])
    groups=Counter();totals=Counter();gaps=[]
    def descend(name,mat,family):
        for g,t,local in root[name]:
            here=mat@local
            context=family or g
            totals[t]+=1
            if t in TYPES:
                category=next(k for k in EXPECTED[code] if k in context)
                groups[category]+=1
                x,y,z=here[:3,3]
                assert abs(here[2,2]-1)<1e-6,'non-yaw chair'
                found=[v for a,b,c,d,v,ring in surfaces if a<=x<=b and c<=y<=d and rrcheck.level(x,y,ring) is not None]
                assert found,(x,y,t)
                gap=z+base[t]-max(found)
                assert -.003<gap<.004,(t,gap)
                gaps.append(gap)
            descend(t,here,context)
    descend(None,np.eye(4),'')
    assert groups==EXPECTED[code],(groups,EXPECTED[code])
    if code=='L07':
        assert sum(groups[k] for k in groups if k not in ('Enquiry counter','Group study'))==57
        assert totals['L07 Tower']==4
        extra={'quiet seats excluding group room and staff':57,'desktop towers':4}
    else:
        assert totals['L14 • Mushroom lamp']==4
        assert totals['L14 • Quiet table']==2
        extra={'mushroom lamp':4,'tables':2}
    projections={k:{title:project(data['cameras'][k],p) for title,p in points.items()}
                 for k,points in ANCHORS[code].items()}
    schema=dict(code=code,module_sha256=data['module_sha256'],counts=groups,other_counts=extra,
                support=dict(chairs=len(gaps),gap_mm=[round(1000*float(q),3)for q in (min(gaps),max(gaps))]),
                frame_xy_top_left_16_9=projections,
                limits='The lowest point of the seat is compared with the floor at its axis. Image positions are projections of model coordinates without occlusion tests.')
    build.write(T/(code+'_controls.json'),schema)
    print(code,groups,schema['support'],projections)
    build.reset()

if __name__=='__main__':
    for k in EXPECTED:controls(k)
