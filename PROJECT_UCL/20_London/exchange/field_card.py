"""Build the offline scanning worksheet using real landmarks in both project spaces.
All template controls are literal corners of the architectural geometry. They
are independent of the synthetic scan example and are not field observations.
"""
import json, io, base64, csv, tempfile, sys, struct, mmap, hashlib
from pathlib import Path
from axon import renderer,Diagram,np,HERE,OUT
from exchange_glb import Bank,geo,A,Part,D
from build import palette
import peacegarden as pg
sys.path.insert(0,str(D/'east'))
import mg,east_parts
FIELD=OUT/'Field'

def anchor_card(lib,path,controls,view,indices,focus,span):
    w=1032;h=924
    d=Diagram(lib,w,h)
    d.read(path,view,span,A@np.asarray(focus))
    b=io.BytesIO()
    d.picture(1).save(b,format='WEBP',quality=94)
    src='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
    markers=[]
    for idx in indices:
        row=controls[idx]
        p=A@np.asarray(row['model'])
        x,y,z=d.projection[:3,:3]@p+d.projection[:3,3]
        assert 24<=x<=w-24 and 24<=y<=h-24
        sign=1 if x>w/2 else -1
        cx=x+72*sign
        cy=y+(-19 if y<h/2 else 23)
        assert 24<=cx<=w-24 and 24<=cy<=h-24
        markers.append([idx,*[round(v/2,2)for v in (x,y,cx,cy)]])
    return dict(w=w//2,h=h//2,src=src,markers=markers)

def check_vertices(path,controls,mesh):
    """Both registered roots contain original local vertices with no inter-campus offsets."""
    points=np.array([A@np.array(q['model']) for q in controls])
    minimum=np.full(len(points),1e20)
    with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as buf:
        j=struct.unpack_from('<I',buf,12)[0];d=json.loads(buf[20:20+j])
        for row in d['meshes']:
            if mesh not in row['name']:continue
            for pr in row['primitives']:
                ac=d['accessors'][pr['attributes']['POSITION']]
                v=d['bufferViews'][ac['bufferView']]
                vs=np.frombuffer(buf,'<f4',count=ac['count']*3,offset=28+j+v['byteOffset']).reshape(-1,3)
                for i,pt in enumerate(points):
                    minimum[i]=min(minimum[i],np.min(np.linalg.norm(vs-pt,axis=1)))
                del vs
    assert minimum.max()<.00003,(str(path),minimum)
    print('Checked',len(points),'vertex matches',path.name,'largest rounding difference %.8f m'%minimum.max())
    return float(minimum.max())

def example(site,lib,folder):
    geo.DATA.clear();geo.TEXT.clear();geo.REFS.clear()
    if site=='Bloomsbury':
        pg.monument()
        focus=(pg.PX,pg.PY,pg.LOW+.882)
        views=[(-1,.326,.493),(1,.326,-.493)];span=3.41
        with open(HERE/'japan_monument.csv') as f:
            controls=[dict(point=q['point'],role=q['role'],model=[float(q['model_'+c])for c in 'xyz']) for q in csv.DictReader(f)]
        bank=Bank(pg.PALETTE)
        mesh='Japan Monument';full=OUT/'B06_Refectory.glb'
    else:
        q,w=mg.edge(mg.F.at(z=mg.K[0]),mg.BASE[7],mg.BASE[8])
        mesh='Street and thresholds'
        geo.group('40 Marshgate / 01 Street level / '+mesh)
        mg.threshold(q,w,7)
        bank=Bank(palette([mg.old,east_parts]))
        focus=q.p(0,1.415,4.542)
        # The view direction is expressed in glTF world space.
        views=[A@np.subtract(q.p(.426*s,-s,.27),(q.x,q.y,q.z)) for s in (1.,-1.)]
        span=13.871;controls=[]
        for i,j in enumerate('outer_lintel_left outer_lintel_right outer_base_left outer_base_right inner_lintel_right inner_lintel_left inner_base_left inner_base_right'.split()):
            sign=-1 if i in (0,2,4,7) else 1
            if i%4<2:pt=q.p(sign*w*.5,-.1075 if i<4 else 2.9355,4.27)
            else:pt=q.p(sign*(w*.5+.0005),.075 if i<4 else 2.953,0.)
            controls.append(dict(point=j,role='fit' if i<5 else 'check',model=list(map(lambda x:round(x,7),pt))))
        with (HERE/'marshgate.csv').open('w',encoding='utf-8',newline='')as f:
            w=csv.writer(f)
            w.writerow('point role scan_x scan_y scan_z model_x model_y model_z'.split())
            for item in controls:w.writerow([item['point'],item['role'],'','','',*item['model']])
        full=OUT/'E02_Marshgate.glb'
    part=Part(bank,'Bloomsbury',site,'Local landmark')
    part.include(bank.groups)
    assert not part.fallback,part.fallback
    path=folder/(site+'.glb')
    part.write(path)
    local=check_vertices(path,controls,mesh)
    uploaded=check_vertices(full,controls,mesh) if full.exists()else None
    images=[anchor_card(lib,path,controls,view,matches,focus,span) for view,matches in zip(views,((0,1,2,3),(5,4,6,7)))]
    return dict(site=site,images=images,controls=controls,part=full.stem,pointToleranceM=uploaded,localToleranceM=local)

def main():
    lib=renderer()
    with tempfile.TemporaryDirectory() as t:
        payload=[example(site,lib,Path(t)) for site in ('East','Bloomsbury')]
    html=(HERE/'field_card.html').read_text().replace('/*SOLVER*/',(HERE/'fit_controls.js').read_text())
    html=html.replace('/*PORTRAITS*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    path=FIELD/'align.html'
    path.write_text(html,encoding='utf-8')
    print(path,len(html))
if __name__=='__main__':main()
