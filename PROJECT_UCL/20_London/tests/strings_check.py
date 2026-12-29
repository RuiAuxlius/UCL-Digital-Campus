"""No Blender imports. A small CPU-only geometry and silhouette check.

    ../../.venv/bin/python -B tests/strings_check.py
    ../../.venv/bin/python -B tests/strings_check.py --proof study
    ../../.venv/bin/python -B tests/strings_check.py --proof details --details
    ../../.venv/bin/python -B tests/strings_check.py --one 2 --proof hornangle
The optional illustrations are orthographic inspections of the same
generated mesh with a simple orientation tint. They omit the scene's
lighting, material nodes, textures, bevel modifiers and contact shadows.
"""
import argparse,math,os,sys
from pathlib import Path
for var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
T=Path(__file__).resolve().parent
D=T.parent
sys.path[:0]=[str(D/'architecture'),str(D.parent/'04_Scripts')]
import pit_strings as score,geo as g
from pit_strings import sub,mul,add,cross,dot,unit
from array import array
MAXIMA=((.88,.56),(.56,.50),(.54,.48),(.45,.32))

def check_palette():
    """Execute the Python material branches on a connection recorder.
    Only the base settings and graph wiring are checked. This does not
    attempt to emulate the Blender API or to compile a Metal shader.
    """
    from types import SimpleNamespace as Item
    from collections import defaultdict
    def rgb(h):
        return tuple((int(h[j:j+2],16)/255.)**2.2 for j in (0,2,4))+(1.,)
    def node(kind):
        return Item(type=kind,inputs=defaultdict(Item),outputs=defaultdict(Item),
                    color_ramp=Item(elements=(Item(),Item())))
    for key,color in score.PALETTE.items():
        surface=node('Principled BSDF');ports=surface.inputs;links=[]
        for name in ('Base Color','Metallic','Roughness','Coat Weight','Coat Roughness'):
            ports[name]=Item()
        nt=Item(nodes=Item(new=node,get=lambda name:surface),
                links=Item(new=lambda a,b:links.append((a,b))))
        m=Item(node_tree=nt,metallic=-1.,roughness=-1.)
        score.shader(key,m,rgb)
        assert m.diffuse_color==ports['Base Color'].default_value==rgb(color)
        assert 0<=m.metallic==ports['Metallic'].default_value<=1
        assert 0<=m.roughness==ports['Roughness'].default_value<=1
        if key in score._WOOD:
            assert any(dst is ports['Base Color']for src,dst in links)
    print('Palette',len(score.PALETTE),'viewport and BSDF base settings agree in Python')

def geometry(k):
    name=score.NAMES[k]
    meshes=[(key,val)for key,val in g.DATA.items()if key[0]==name]
    assert meshes
    bounds=[]
    for i in range(3):
        bounds.append((min(min(v[0][i::3])for key,v in meshes),max(max(v[0][i::3])for key,v in meshes)))
    lo,hi=zip(*bounds)
    feet=[];boxes=0
    for key,(v,idx,start,desc) in meshes:
        assert key[2] in score.PALETTE,key[2]
        assert key[0]==key[1]==name
        if key[4]>0:
            assert len(start)%6==0 and len(v)==4*len(start)
            boxes+=len(start)//6
        for j in range(0,len(v),3):
            if v[j+2]>.000001:continue
            assert key[2]=='psRubber',(name,key[2],j)
            p=(v[j],v[j+1])
            if not any(math.dist(p,q)<.052 for q in feet):feet.append(p)
        assert all(map(math.isfinite,v))
        assert len(v)%3==0 and idx and min(idx)>=0 and max(idx)<len(v)//3
        for i,u in enumerate(start):
            ids=idx[u:start[i+1]if i+1<len(start)else len(idx)]
            p=[tuple(v[j*3:j*3+3])for j in ids]
            assert len(p)>=3
            nx=ny=nz=0.
            for (x,y,z),(a,b,c)in zip(p,p[1:]+p[:1]):
                nx+=y*c-z*b;ny+=z*a-x*c;nz+=x*b-y*a
            if math.hypot(nx,ny,nz)<1.e-14:raise ValueError(('small face',desc,i,p))
    dims=sub(hi,lo)
    count=sum(len(v[2])for key,v in meshes)
    print(name,'faces',count,'material batches',len(meshes),
          'floor points',len(feet),'mm',tuple(round(v*1.e3,2)for v in dims),flush=True)
    assert len(feet)==(4,4,3,4)[k]
    assert abs(lo[2])<.000001 and max(abs(lo[i]+hi[i])for i in(0,1))<.000002
    assert all(a<=b for a,b in zip(dims,MAXIMA[k]))
    return meshes,dims,count,boxes

def check_fiddle(k):
    import shapely as sh
    f=score.Instrument(score.ROOT,bool(k))
    assert sh.Polygon(f.edge,f.holes).is_valid
    assert all(abs(f.arch(x,y)-3.6)<.00001 for x,y in f.edge)
    # Clearance between each string and the cambered playing face. The
    # notches at the nut and at the bridge are purposeful contacts.
    gap=1.e6
    for i,r in enumerate((.529,.449,.369,.299)):
        s=i-1.5
        n=5.728*s;b=11.314*s;start=6.512-n*n/84.;end=f.crown(b)+.326
        for v in range(206,487,2):
            t=(486.166-v)/(486.166-161.)
            d=start+t*(end-start)-r-f.board_height(n+t*(b-n),v)
            gap=min(gap,d*f.s)
    assert gap>0.,gap
    # Confirm the cover was actually clipped at the six probes through
    # the two f-holes, with no parallel face underneath sealing them.
    probes=sh.points([(s*x,y)for s in(-1.,1.)for x,y in
                      ((23.,190.1),(39.28,163.4),(58.4,134.2))])
    assert sh.contains(sh.Polygon(f.edge),probes).all()
    found=[]
    def intercept(name,pts,faces,mat,smooth=False):
        if name=='Carved spruce table':
            pts=[q[:2]for q in pts]
            meshes=sh.polygons([[pts[j]for j in tri]for tri in faces])
            hits=sh.STRtree(meshes).query(probes,predicate='intersects')
            assert not hits.size,hits
            found.append(len(faces))
    f.f.mesh=intercept
    f.plate(True)
    assert found and found[0]>500
    print('  Belly',found[0],'faces, six aperture probes clear, minimum board clearance %.3f mm'%gap)

def project(meshes,dims,camera,width,height,inspect=False,focus=None):
    from PIL import Image
    img=Image.new('RGB',(width,height),(197,199,201));pix=img.load()
    depth=array('f',[-10.]*(width*height))
    light=unit((-.41,-.57,1.))
    view=unit(camera);rt=unit(cross((0.,0.,1.),view));up=unit(cross(view,rt))
    key=unit(add(view,light))
    axes=[]
    for u in(rt,up):
        mn=1.e6;mx=-1.e6
        for name,(v,idx,start,desc)in meshes:
            for i in range(0,len(v),3):
                d=v[i]*u[0]+v[i+1]*u[1]+v[i+2]*u[2]
                mn=min(d,mn);mx=max(d,mx)
        axes.append((mn,mx))
    scale=.946*min(width/(axes[0][1]-axes[0][0]),height/(axes[1][1]-axes[1][0]))
    ox=width*.5-.5*scale*sum(axes[0]);oy=height*.5+.5*scale*sum(axes[1])
    if focus:
        x,y,z,span=focus;centre=(x,y,z)
        scale=width*1000/max(.01,span)
        ox=width*.5-dot(rt,centre)*scale*.001;oy=height*.5+dot(up,centre)*scale*.001
    def flatten(p):
        return ox+scale*dot(p,rt),oy-scale*dot(p,up),dot(p,view)
    def face(a,b,c,col,c1=None,c2=None):
        x,y,z=a;r,s,t=b;e,f,g1=c
        xmin=max(0,math.ceil(min(x,r,e)));xmax=min(width-1,math.floor(max(x,r,e)))
        ymin=max(0,math.ceil(min(y,s,f)));ymax=min(height-1,math.floor(max(y,s,f)))
        if xmin>xmax or ymin>ymax:return
        dx=r-x;dy=s-y;du=e-x;dv=f-y;det=dx*dv-dy*du
        if abs(det)<1.e-9:return
        ia=dv/det;ib=-du/det;ic=-dy/det;ie=dx/det
        if c1 is not None:
            dr,dg,db=sub(c1,col);er,eg,eb=sub(c2,col);r0,g0,b0=col
        for j in range(ymin,ymax+1):
            m=(j-y)*ib+(xmin-x)*ia;n=(j-y)*ie+(xmin-x)*ic
            k=j*width+xmin
            for i in range(xmin,xmax+1):
                if m>=-1.e-6 and n>=-1.e-6 and m+n<=1.000001:
                    w=z+(t-z)*m+(g1-z)*n
                    if w>depth[k]:
                        pix[i,j]=col if c1 is None else (
                           int(r0+dr*m+er*n),int(g0+dg*m+eg*n),int(b0+db*m+eb*n))
                        depth[k]=w
                m+=ia;n+=ic;k+=1
    for (proto,gn,mat,smooth,bevel),(v,idx,start,desc)in meshes:
        vv=[tuple(v[j:j+3])for j in range(0,len(v),3)]
        pts=[flatten(p)for p in vv]
        raw=score.PALETTE[mat];rgb=tuple(int(raw[j:j+2],16)for j in(0,2,4))
        spec=116 if mat in ('psSilver','psNickel','psGold','psLacquer','psBell',
                    'psCopper','psWire','psSteel') else 34
        def shade(normal):
            back=dot(normal,view)<0
            if back:normal=mul(normal,-1)
            value=.539+.571*max(.0,dot(normal,light))
            flash=max(dot(normal,key),.0)**20*spec
            return (255,0,149)if inspect and back else tuple(
                   min(255,int(v*value+flash))for v in rgb)
        gradient=smooth and not inspect
        if gradient:
            normals=[(0.,0.,0.)]*len(vv);cells=[]
        for i,u in enumerate(start):
            ids=idx[u:start[i+1]if i+1<len(start)else len(idx)]
            x,y,z=vv[ids[0]]
            vec=cross(sub(vv[ids[1]],(x,y,z)),sub(vv[ids[2]],(x,y,z)))
            if math.hypot(*vec)<1.e-10:
                vec=cross(sub(vv[ids[1]],(x,y,z)),sub(vv[ids[-1]],(x,y,z)))
                if math.hypot(*vec)<1.e-10:continue
            normal=mul(vec,1./math.hypot(*vec))
            if gradient:
                for j in ids:normals[j]=add(normals[j],normal)
                cells.append(ids)
            else:
                color=shade(normal)
                for a,b in zip(ids[1:],ids[2:]):face(pts[ids[0]],pts[a],pts[b],color)
        if gradient:
            colors=[shade(unit(n)if math.hypot(*n)>1.e-7 else view)for n in normals]
            for ids in cells:
                base=ids[0]
                for a,b in zip(ids[1:],ids[2:]):
                    face(pts[base],pts[a],pts[b],colors[base],colors[a],colors[b])
    return img

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--proof');p.add_argument('--one',type=int,choices=range(4))
    p.add_argument('--backfaces',action='store_true')
    p.add_argument('--details',action='store_true',help='Inspect craftsmanship in close-up')
    p.add_argument('--camera',type=float,nargs=3)
    p.add_argument('--focus',type=float,nargs=4,metavar=('X','Y','Z','WIDTH'),help='Local crop in mm')
    a=p.parse_args()
    assert 'bpy'not in sys.modules
    if a.one is None:score.kits()
    else:score.make(a.one)
    assert not g.REFS and not g.TEXT and {k[0]for k in g.DATA}<=set(score.NAMES)
    count=0;boxes=0
    if a.proof:
        from PIL import Image
        assert a.proof.isalnum()
        sheet=Image.new('RGB',(768,628),(197,199,201))
    for k in range(4) if a.one is None else [a.one]:
        m,d,n,b=geometry(k);count+=n;boxes+=b
        if k<2:check_fiddle(k)
        if a.proof:
            eye=a.camera or [(.11,-1.,.947),(.313,-1.,.191),(-.45,-1.,.116),(.394,-1.,.191)][k]
            focus=a.focus
            if a.details:
                eye=a.camera or [(-.151,-1.,.98),(1.,-.341,.13),(-.45,-1.,.116),(-.064,-1.,.04)][k]
                focus=focus or [(-133.,-59.5,84.7,196.),(-25.,100.,1226.,334.),
                             (45.,3.,529.,201.),(-86.,-15.,271.,116.)][k]
            if a.one is not None:
                sheet=project(m,d,eye,730,512 if k==0 else 690,a.backfaces,focus)
            else:
                img=project(m,d,eye,384,314,a.backfaces,focus)
                sheet.paste(img,((k%2)*384,(k//2)*314))
    if a.proof:sheet.save(T/('strings_'+a.proof+'.png'))
    if a.one is None:
        assert set(k[2]for k in g.DATA)==set(score.PALETTE)
        for k in score.PALETTE:
            assert k.startswith('ps')and len(score.PALETTE[k])==6
            int(score.PALETTE[k],16)
        check_palette()
        signature=[(k,len(v[0]),len(v[2]))for k,v in g.DATA.items()]
        score.kits()
        assert signature==[(k,len(v[0]),len(v[2]))for k,v in g.DATA.items()]
    # The source cap also leaves headroom for ordinary two-step box bevels.
    print('Total source faces',count,'of 85000 and',boxes,'two-step beveled boxes')
    assert count<=85000 and count+boxes*64<=85000
    assert 'bpy'not in sys.modules
    if sys.platform=='darwin':
        import resource
        print('Memory peak %.1f MiB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576))
if __name__=='__main__':main()
