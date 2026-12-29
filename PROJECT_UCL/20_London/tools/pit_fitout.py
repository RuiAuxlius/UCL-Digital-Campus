"""Coarse 2.5D interference test of actual pit props, in small height bands.
Station IDs are construction-only. Does not edit the scene. Convex envelopes
can overstate contact with a tripod or rods. For eyes use Blender BVH instead.
"""
from pit_probe import *
from shapely.geometry import MultiPoint,LineString,box,Polygon
from shapely import convex_hull,multipoints,intersects
def main():
    show.music()
    proto=defaultdict(list)
    for (k,b,m,sm,bv),(xyz,ii,ff,n)in g.DATA.items():
        if not k:continue
        pts=np.frombuffer(xyz,'f4').reshape(-1,3).astype(float)
        proto[k].append(pts)
    cells=defaultdict(list)
    bounds={}
    for name,lists in proto.items():
        pts=np.vstack(lists)
        bounds[name]=pts.min(0),pts.max(0)
        for z in np.arange(0.,1.904,.06):
            subset=pts[(pts[:,2]>=z-.054)&(pts[:,2]<z+.114),:2]
            if len(subset)<3:continue
            hull=convex_hull(multipoints(subset))
            if hull.area<1e-6:continue
            cells[name].append((z,np.asarray(hull.exterior.coords)))
    test=defaultdict(list);names={}
    for i,(parent,_,n,xy,a,scale)in enumerate(g.REFS):
        x,y,z=xy;x-=pit.X;z-=pit.LOW
        sc=np.broadcast_to(np.asarray(scale),(3,))
        mat=np.asarray(g.matrix(a)).reshape(3,3)
        title=n.replace('Pit • ','').replace('concert chair','seat').replace('lamp and tray','stand').replace('piano reduction','score')
        names[i]=f'{title}{i} ({x:.2f},{y:.2f})'
        if title=='score':continue
        for h,p in cells[n]:
            key=round((z+h*sc[2])/.06)
            test[key].append((i,Polygon((p*sc[:2])@mat[:2,:2].T+np.array([x,y]))))
    contact=Counter();where=defaultdict(list);aisle=Counter()
    for key,items in test.items():
        for j,(i,a)in enumerate(items):
            for k,b in items[j+1:]:
                if not intersects(a,b):continue
                area=a.intersection(b).area*10000
                if area>1:
                    contact[(i,k)]=max(contact[(i,k)],area);where[(i,k)].append(key*.06)
    print('Envelope conflicts (cm², height interval in m)')
    for (i,j),a in contact.most_common():
        z=where[i,j];print('%6.2f  %.2f–%.2f'%(a,min(z),max(z)),names[i],names[j])
    print('Total',len(contact))
    from shapely.ops import unary_union
    from PIL import Image, ImageDraw
    screen=Image.new('RGB',(1360,630),'#221f22')
    brush=ImageDraw.Draw(screen)
    def xy(x,y):return (round(680+100*x),round((75.76-y)*100))
    a=np.arange(-pit.HALF,pit.HALF+.0001,.006)
    line=[xy(x,pit.arc2(x)) for x in a]+[xy(x,pit.cheek(x))for x in reversed(a)]
    bounds=Polygon([(x,pit.arc2(x))for x in a]+[(x,pit.cheek(x))for x in reversed(a)])
    brush.polygon(line,fill='#393740',outline='#d9d9d9')
    brush.line([xy(x,pit.arc1(x))for x in a],fill='#d7ad78',width=2)
    for j in range(-6,7):
        for k in range(70,76):
            x,y=xy(j,k);brush.ellipse((x-1,y-1,x+1,y+1),fill='#b8bdc1')
    for j in range(70,76):
        brush.text(xy(-6.73,j),str(j),fill='#b8bdc1')
    for j in range(-6,7):brush.text(xy(j,75.68),str(j),fill='#b8bdc1')
    for i in names:
        unions=[poly for row in test.values()for j,poly in row if j==i]
        if not unions:continue
        outline=unary_union(unions);h=outline.convex_hull
        if outline.difference(bounds).area>.0002:print('Outside',names[i],round(10000*outline.difference(bounds).area,1),'cm²')
        kind=names[i].split(str(i)+' ')[0]
        col=('#a5ebda' if kind=='seat' else '#9b683c' if kind in ('stand','plain tray')else '#919dbb')
        brush.line([xy(*q)for q in h.exterior.coords],fill=col,width=2)
        center=h.centroid
        brush.text(xy(center.x,center.y),kind[:6]+str(i),anchor='mm',fill=col)
    screen.save(D/'tests'/'PitPlan.png')
if __name__=='__main__':main()

