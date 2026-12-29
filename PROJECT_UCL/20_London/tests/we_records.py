"""Low-memory production geometry check. No Blender and no saved scene are needed."""
from pathlib import Path
from collections import Counter
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,central,wings,theatre,gym,westend
seen=Counter()
def observer(group,name,mat,center,size):
    if group==theatre.O and westend.omit(group,name,mat,center,size):seen[name]+=1
    return False
api.OMIT.append(observer)
api.begin([theatre,gym,westend])
for module in (central,wings):
    for key,old in (('mesh',api._orig),('instance',api._inst),('label',api._text)):
        if getattr(module,key,None)is old:setattr(module,key,getattr(geo,key))
central.eastern_range()
api.finish()
assert seen['Concrete archivolt']==144,seen
theatre.build();gym.flights()
gym.F.walk('TeamUCL Gym • Gordon Street via the Theatre and third-floor reception',gym.path()[:13])
before=(len(geo.DATA),len(geo.REFS),len(geo.TEXT),len(api.AREAS))
westend.build()
westend.after_geometry()
delta=tuple(a-b for a,b in zip((len(geo.DATA),len(geo.REFS),len(geo.TEXT),len(api.AREAS)),before))
counts=Counter()
points=set()
for _,group,asset,p,a,scale in geo.REFS:
    if asset.startswith('Eng · WE folding '):
        counts[group.split('/ ')[1][:2]]+=1
        assert p not in points
        points.add(p)
    if asset=='Eng · WE studio chair':counts['Studio']+=1
assert counts=={'22':341,'25':132,'26':24,'Studio':70},counts
assert len(points)==497
assert len(api.ROUTES)==10
assert 'down into the orchestra pit' in next(reversed(api.ROUTES))
import westend_passage as wt
entry=api.ROUTES[wt.GATE]
cafe=api.ROUTES['Bloomsbury Café • the window seats and side entrance']
assert entry[0]==cafe[-1]
for route in (wt.GATE,wt.SIDE,wt.STAIR):
    tail=api.ROUTES[route][-1]
    assert abs(tail[0]+22.2)<.001 and abs(tail[1]-64.757)<.001 and abs(tail[2]-2.429)<.001
assert all(i in api.CAMERAS for i in range(1385,1397))
assert all(i in api.CAMERAS for i in (*range(2080,2094),2095))
assert sum(delta)<2500 and delta[-1]<165,delta
import westend_house as house
base=len(geo.REFS);house.removable()
extras=[p for _,_,asset,p,*_ in geo.REFS[base:] if asset.startswith('Eng · WE folding ')]
assert len(set(extras))==48 and points.isdisjoint(extras)
assert len(points.union(extras))==545
print('Legacy archivolts omitted',seen['Concrete archivolt'])
print('Stalls',counts['22'], '+',len(extras),'lift, circle',counts['25'],'+',counts['26'],'slips, studio',counts['Studio'])
print('New mesh batches, instances, labels, lights',delta)
print('Bookmarks',len(api.CAMERAS),'including four earlier IDs')
