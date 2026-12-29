"""Add a second unit after the 24 fps footfall check. Earlier marks retain heel, phase and cloth corrections."""
from staging import *
target=ROOT/'marks.json'
prefix=ROOT/'marks_171.json'
if not prefix.exists():
 assert len(json.loads(target.read_text())['actors'])==171
 prefix.write_bytes(target.read_bytes())
# Camera 790 has moved out of P016's way since the reference shot.
rng.seed(20261216)
for item in json.loads(prefix.read_text())['actors']:
 pos=poses(item,TIMES if item.get('circuit')else [0])[0]
 occupied.append((pos,pos.min(0),pos.max(0),radius(item)))
 rows.append(item)
def roundtrip(site,name,path,cast,pace=1.188,phase=.067,turn=1.57,slide=None):
 a=cast.split()
 for i,role in enumerate(a):
  circuit(site,name,role,path,(phase+i/len(a))%1,speed=pace,curve=turn,tries=65,slide=slide)
def idle(site,label,pts,drift=1.22):
 for i,(x,y,theta)in enumerate(pts):person(site,label,rng.choice(still),x,y,theta,drift=drift)
a=Site('street',.005)
# Gateway.py moves one intervening lamp from the south to the north lodge.
wy,wx=np.ogrid[0:a.free.shape[0],0:a.free.shape[1]]
wx=wx/a.zoom+a.origin[0];wy=wy/a.zoom+a.origin[1]
a.free[(abs(wx-3.)<.921)&(abs(wy+68.197)<.917)]=.884
a.free=np.minimum(a.free,np.hypot(wx+7.115,wy+67.251)-.191)
del wx,wy
roundtrip(a,'Gower Street • at the clock',[(-5.952,-67.394),(-3.773,-67.155),(.875,-66.674),(6.931,-66.793),(7.189,-68.369),(1.451,-68.207),(-3.625,-68.395),(-5.888,-68.497)],'081004 023017 112018 027025',1.058,.044,.961)
roundtrip(a,'Gower Street • North Lodge',[(-22.84,-67.946),(-19.896,-67.825),(-10.384,-67.947),(-10.861,-68.724),(-16.565,-68.693),(-22.772,-68.61)],'161013 102019 040012',1.117)
# The swept traffic pass and both directions of travel share one timetable.
idle(a,'The principal gate',[(2.872,-65.551,.262),(2.387,-65.875,-.439),(-14.738,-67.873,.744)],.761)
del a
a=Site('quad',.003)
roundtrip(a,'Through the paired gates',[(-1.397,-65.261),(-1.468,-64.892),(-1.533,-61.363),(-1.56,-59.584),(.366,-59.491),(.442,-62.805),(.436,-65.177)],'040012 161013 042003',1.128,.069,.824)
del a
a=Site('parks',.041)
roundtrip(a,'Thornhaugh Street',[(247.611,248.594),(308.281,248.339),(311.667,247.094),(247.551,247.164)],'015032 040012 023017 112018 161013',1.17)
roundtrip(a,'The road to Russell Square',[(355.802,248.324),(383.644,248.021),(408.269,247.962),(408.334,246.663),(354.017,246.942)],'081004 023029 027025',1.167)
roundtrip(a,'The Institute of Education',[(90.124,177.781),(128.538,177.883),(172.784,177.798),(172.651,179.741),(105.636,179.793),(89.993,179.663)],'102019 023017 081004 112018 027025 042003',1.14)
idle(a,'Gordon Square',[(94.336,185.662,-1.434),(95.683,185.331,1.301),(144.492,184.381,.655),(143.199,185.683,-2.408),(182.624,183.574,.423),(186.421,185.917,.904),(187.594,184.866,-.226),(202.891,183.322,-1.831),(204.262,182.91,1.634)])
idle(a,'SOAS Library',[(435.022,170.161,-1.382),(436.241,170.254,1.534),(441.7,163.372,-1.662),(442.869,163.132,1.564),(437.013,189.754,.12),(450.319,181.254,.308)])
del a
a=Site('hall',.024)
roundtrip(a,'University Street',[(121.885,-125.886),(159.793,-125.993),(191.866,-126.653),(192.129,-127.972),(154.818,-127.087),(122.936,-127.273)],'027025 015032 040012 042003',1.243)
idle(a,'Huntley Street',[(111.906,-134.541,-1.31),(113.35,-134.403,1.625),(116.074,-130.308,-2.712),(118.473,-140.892,.773)])
del a
out={'source':VERSION,'rate':24,'actors':rows,'check':dict(eyes=len(EYES),end=int(N),sample_step=3)}
(ROOT/'extras.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
log('Placed',len(rows),'including',sum('circuit'in r for r in rows),'walkers')
if '--save' in sys.argv:save()

