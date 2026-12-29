"""Height-sliced convex checks on the half-pit arrangement, in metres."""
from layout import *
from shapely.geometry import MultiPoint,LineString,box as rectangle,Polygon
from shapely import convex_hull,multipoints,intersects,union_all
def study(steps,strict=False):
    clouds=defaultdict(list);planes=defaultdict(list)
    for (k,b,m,sm,bv),(xyz,ii,ff,n)in g.DATA.items():
        if k:clouds[k].append(np.frombuffer(xyz,'f4').reshape(-1,3))
    delta=.047
    ranges={}
    for name,lists in clouds.items():
        pts=np.vstack(lists)
        ranges[name]=pts.min(0),pts.max(0)
        if name.startswith('Note '):continue
        for j,z in enumerate(np.arange(.016,1.87,delta)):
            subset=pts[(pts[:,2]>=z-.049)&(pts[:,2]<z+.049),:2]
            if len(subset)<3:continue
            hull=convex_hull(multipoints(subset))
            if hull.area>1e-7:planes[name].append((j,np.asarray(hull.exterior.coords)))
    # Back wall, inner curved fabric and six flanged posts. Check elevated
    # screens only where the instrument envelope reaches the bottom rail.
    xs=np.linspace(-pit.HALF,pit.HALF,511)
    outline=Polygon([(x,pit.arc1(x)+.0684)for x in xs]+[(x,pit.cheek(x)-.044)for x in xs[::-1]])
    cells=defaultdict(list);names={}
    for i,(parent,_,n,xy,a,scale)in enumerate(g.REFS):
        if n.startswith('Note '):continue
        x,y,z=xy;x-=X;z-=L
        mat=np.asarray(g.matrix(a)).reshape(3,3)[:2,:2]*np.broadcast_to(scale,3)[:2]
        title=n.replace('Pit • ','').replace('concert chair','seat').replace('lamp and tray','stand').replace('piano reduction','score')
        names[i]=f'{title}{i} ({x:.2f},{y:.2f})'
        if title=='score':continue
        for j,coords in planes[n]:
            cells[j].append((i,Polygon(coords@mat.T+(x,y))))
    for i,x in enumerate((-4.196,-2.419,-.644,.644,2.419,4.196),1001):
        names[i]='stanchion '+str(x)
        for j in cells:cells[j].append((i,rectangle(x-.105,75.172 if j==0 else 75.205,x+.105,75.34)))
    test=Counter();mins={}; aisle=10.
    for j,packs in cells.items():
        for h,(i,p) in enumerate(packs):
            if i>=1000:continue
            outside=p.difference(outline)
            if outside.area>1e-7:test[names[i],'wall']=max(test[names[i],'wall'],outside.area)
            mins[names[i]]=min(mins.get(names[i],100.),p.distance(outline.exterior))
            aisle=min(aisle,min(abs(p.bounds[k])for k in (0,2)))
            for k,q in packs[h+1:]:
                if p.intersects(q):
                    a=p.intersection(q).area
                    if a>.000004:test[names[i],names[k]]=max(test[names[i],names[k]],a)
    tr=[];height=[];reach=[];edge=[]
    for m,notes,q in tracks():
        pts=np.vstack(clouds[key(m)]);x,y,z=steps[m]
        base=pts+(x,y,z);rot=pts@np.array(g.matrix((swing(m),0,0))).reshape(3,3).T+(x,y,z)
        upper=base[:,2]>.737
        i=rot[:,1].argmin();tr.append(1000*(base[i,2]-rot[i,2]))
        if m in WHITE:
            height.append(float(rot[:,2].min()-.70285))
        else:reach.append(float(rot[:,2].max()))
        edge.append(.015-rot[:,1].max())
    print(len(cells),'height bands',len(PLAN),'seats',sum('stand'in n for n in names.values()),'lamps')
    print('Overlap max., cm²',[(a,b,round(c*10000,3))for (a,b),c in test.most_common(14)])
    print('Floor edge',sorted(mins.items(),key=lambda x:x[1])[:2],'centre',aisle,'keybed',min(height),'rear',min(edge),'stroke',min(tr),max(tr))
    if strict:
        assert len(test)==0 and min(mins.values())>.002
        assert aisle>.475 and min(height)>.00021 and min(edge)>.00005
        assert len(PLAN)==15 and len(tr)==88 and min(tr)>6.37 and max(tr)<9.
    v=dict(stations=PLAN,props=len(names)-6,slices=len(cells),overlap_pairs=len(test),
        aperture_centre_reserve_each_side_m=float(aisle),min_to_wall_m=min(mins.values()),
        keystroke_range_mm=list(map(float,[min(tr),max(tr)])),keybed_clearance_m=min(height),felt_clearance_m=min(edge),
        attacks=sum(len(t)for m,t,r in tracks()),notes=sum(bool(t)for m,t,r in tracks()))
    if strict:(F/'half-fit.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    return v
def picture():
    import study as studio,indicator
    for k in list(g.DATA):
        name=k[1]
        if name.startswith(ROOM) or (name.startswith('86 ') and not indicator.bit(int(name.split(' / ')[-1][:2]),4)):g.DATA.pop(k)
    packets=studio.packets({**westend.PALETTE,**show.PALETTE})
    n=studio.render(packets,D/'tests/HalfPit.png',eye=(X,71.71,6.386),at=(X,74.486,1.978),span=14.1,w=1276,aspect=2.72,lights=7)
    print(n,'triangles')
    for suf in ('.ppm','.tri'):(studio.T/('HalfPit'+suf)).unlink(missing_ok=True)
if __name__=='__main__':
    stops=arrange();cutaway()
    study(stops,'--check'in sys.argv)
    if '--view'in sys.argv:picture()
