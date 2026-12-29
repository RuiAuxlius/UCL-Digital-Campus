"""Reusable metric frames and finishes for the three north-facing campus studies.
Local coordinates go from left to right, into the building and up, in that order.
Keeping geometry as closed pieces permits light transport and walking through doors.
"""
import geo as g
import campus_api as api
from math import pi,tau,cos,sin,atan2,hypot
from random import Random

class Frame:
    def __init__(self,x=0,y=0,a=0):
        self.x=x; self.y=y; self.a=a; self.c=cos(a); self.s=sin(a)
    def p(self,x,y,z=0):
        return (self.x+self.c*x-self.s*y,self.y+self.s*x+self.c*y,z)
    def xy(self,x,y):
        return self.p(x,y)[:2]
    def un(self,x,y):
        return ((x-self.x)*self.c+(y-self.y)*self.s,(y-self.y)*self.c-(x-self.x)*self.s)
    def at(self,x=0,y=0,a=0):
        return Frame(*self.xy(x,y),self.a+a)
    def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
        if min(w,d,h)>.0001:g.box(n,self.p(x,y,z),(w,d,h),m,self.a+r,b)
    def slab(self,n,x,X,y,Y,z,Z,m,b=0):
        self.b(n,(x+X)/2,(y+Y)/2,(z+Z)/2,X-x,Y-y,Z-z,m,b)
    def rod(self,n,start,end,r,m,k=8,R=None):
        g.beam(n,self.p(*start),self.p(*end),r,m,k,R)
    def path(self,n,pts,r,m,k=6):
        for p,q in zip(pts,pts[1:]):self.rod(n,p,q,r,m,k)
    def col(self,n,x,y,z,r,h,m,k=16,R=None):
        g.cyl(n,self.p(x,y,z),r,h,m,k,R)
    def ball(self,n,x,y,z,r,m,k=12,j=8):
        g.sphere(n,self.p(x,y,z),r,m,k,j)
    def tor(self,n,x,y,z,r,a,m,k=24,j=6):
        g.torus(n,self.p(x,y,z),r,a,m,k,j)
    def poly(self,n,pts,z,Z,m,b=0):
        g.prism(n,[self.xy(*p)for p in pts],z,Z,m,b)
    def shape(self,n,pts,y,Y,m,b=0):
        # Elevation extrusion along local y. Clockwise in XZ for -y cap.
        if sum(x*Z-z*X for (x,z),(X,Z) in zip(pts,pts[1:]+pts[:1]))>0:pts=pts[::-1]
        g.mesh(n,[self.p(x,v,z)for v in (y,Y)for x,z in pts],g.ends(len(pts)),m,False,b)
    def tilt(self,n,A,B,y,d,h,m,b=0):
        x,z=A; X,Z=B
        g.box(n,self.p((x+X)*.5,y,(z+Z)*.5),(hypot(X-x,Z-z),d,h),m,(0,atan2(z-Z,X-x),self.a),b)
    def ins(self,n,x,y,z=0,r=0,s=1):
        g.instance(n,self.p(x,y,z),self.a+r,s)
    def txt(self,t,x,y,z,size,m='inkwhite',depth=.001):
        g.label(t,t,self.p(x,y,z),size,m,(pi/2,0,self.a),extrude=depth,bevel=.00015)
    def light(self,n,x,y,z,w,dx,dy,target=None,c=(1.,.906,.795)):
        api.area(n,self.p(x,y,z),w,dx,dy,self.p(*target) if target else None,c)
    def cam(self,i,title,xyz,target,lens=23):
        api.camera(i,title,self.p(*xyz),self.p(*target),lens)
    def walk(self,title,pts):
        api.route(title,[self.p(x,y,z+1.62) for x,y,z in pts])

def edge(f,p,q):
    x,y=p; X,Y=q
    return f.at((x+X)/2,(y+Y)/2,atan2(Y-y,X-x)),hypot(X-x,Y-y)

def frame(f,x,y,z,w,d,h,t,m,bevel=0,n='Rebate',bottom=True):
    for side in (-1,1):f.b(n,x+side*(w-t)*.5,y,z,t,d,h,m,bevel)
    for side in ((-1,1) if bottom else (1,)):f.b(n,x,y,z+side*(h-t)*.5,w-2*t,d,t,m,bevel)

def screen(f,x,y,z,w,h,nx,ny,m='sash',mat='clearPane',bar=.031):
    f.b('Single light',x,y+.018,z,w,.012,h,mat)
    frame(f,x,y,z,w,.09,h,.058,m,n='Jamb and sill')
    for i in range(1,nx):f.b('Glazing bar',x+w*(i/nx-.5),y,z,bar,.051,h-.08,m)
    for i in range(1,ny):f.b('Transom',x,y,z+h*(i/ny-.5),w-.084,.046,bar,m)

def doorway(f,z,w,h,m,wide=True,opened=True,leaf=None):
    # Timber door held open against its reveal. Pivot at outer stile, glass still visible.
    frame(f,0,0,z+h/2,w+.16,.23,h+.075,.081,m,.006,'Door lining',False)
    for s in (-1,1):
        f.b('Door stop',s*(w/2+.006),-.079,z+h/2,.031,.096,h,m,.003)
        if wide:
            f.b('Architrave',s*(w/2+.126),-.121,z+h/2,.164,.074,h+.14,m,.006)
            f.b('Beaded frame',s*(w/2+.203),-.158,z+h/2,.022,.042,h+.186,m,.002)
        if leaf:
            t=w/2-.009
            l=f.at(s*w/2,0,(-s*1.513)if opened else 0)
            x=-s*t/2
            frame(l,x,0,z+h/2,t,.062,h-.012,.099,leaf,.004,'Door stile')
            l.b('Raised panel',x,0,z+.396,t-.173,.044,.612,leaf,.004)
            frame(l,x,-.031,z+.382,t-.213,.024,.481,.033,leaf,.004,'Bolection')
            screen(l,x,0,z+(h+.593)/2,t-.18,h-.733,2,3,leaf,'clearPane',.018)
            for k in (-1,1):
                u=x-s*(t/2-.119)
                l.rod('Door pull',(u,.092*k,z+.854),(u,.092*k,z+1.229),.014,'brass')
                for a in (.875,1.209):l.rod('Boss',(u,0,z+a),(u,.092*k,z+a),.014,'brass')
    if wide:
        f.b('Architrave',0,-.115,z+h+.114,w+.422,.082,.167,m,.005)
        f.b('Cymatium',0,-.138,z+h+.215,w+.467,.106,.046,m,.003)

def arch(f,x,y,d,z,w,rise,thick,m):
    pts=[(x+w*.5*cos(i*pi/20),z+rise*sin(i*pi/20))for i in range(21)]
    f.shape('Elliptical head',pts+[(x-w/2,z+rise+thick),(x+w/2,z+rise+thick)],y-d/2,y+d/2,m)
    for i in range(20):
        a,b=pts[i:i+2];f.tilt('Archivolt',a,b,y,d+.06,.049,m,.004)

def lamp(f,x,y,z,drop,scale=1):
    d=drop*scale
    f.col('Rose',x,y,z-.032,.139*scale,.062,'plasterWhite')
    f.col('Stem',x,y,z-d/2,.014*scale,d,'brass')
    f.col('Socket',x,y,z-d,.103*scale,.096*scale,'nIron')
    f.ball('Opaline shade',x,y,z-d-.16*scale,.205*scale,'opalWarm',18,12)

def tile(f,n,x,X,y,Y,z,dx,dy,m,j=.003,th=.036):
    nx=max(1,round((X-x)/dx)); ny=max(1,round((Y-y)/dy)); dx=(X-x)/nx; dy=(Y-y)/ny
    f.slab(n+' • bedding',x,X,y,Y,z-th-.045,z-th*.36,'nGrout')
    for i in range(nx):
        for k in range(ny):
            f.b(n,x+dx*(i+.5),y+dy*(k+.5),z-th/2,dx-j,dy-j,th,m if isinstance(m,str) else m[(i+k)%len(m)])

PALETTE=dict(nMarble='d6c7af',nSoot='82766b',nCast='d4cfc4',nAshlar='cfc5b9',nAttic='605b58',
             nGrout='7c756e',nRock='4b4944',nIron='28252b',nGlaze='363641',nFlor='e3d6c0',
             nThreshold='797677',nBlue='244273',nOrange='fc8a35',nRail='42252a',nEbon='2f2327',
             nFossil='543f2f',nOxide='803b38',nLino='85948c',nLime='cddccc',nPanel='becabf',
             nDesk='c5a272',nAqua='316b78',nPetrol='103342',nGrass='567569',nMine='9d733f',
             nChalk='e4e6d3',nBone='ddceae',nSand='b09e80',nPlum='74435b',nIndigo='3a4a65',
             nCopper='b9783e',nScope='66f9bd',nWash='d1cfc2',nSlate='423f43',nMantel='afa79d',
             nOpal='cce0f7',nSpecimen='7ca6a5',nSalt='e5d9c4',nGarnet='8d3c37',nStone='b7ada0')

def apply_materials():
    """World-scale limestone, fine speckled terrazzo, floor wax, painted iron and warm wood."""
    import bpy
    import finishes
    for key,h in PALETTE.items():
        mat=bpy.data.materials.get(key)
        if mat is None:continue
        N=mat.node_tree.nodes;L=mat.node_tree.links;bs=N.get('Principled BSDF')
        if bs is None or N.get('North • metric position'):continue
        def node(t,x,y,title):
            n=N.new('ShaderNode'+t);n.name=title;n.label=title;n.location=x,y
            return n
        def noise(p,x,y,s,d=3,rough=.64):
            n=node('TexNoise',x,y,'Aggregate • '+str(s))
            n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=rough
            L.new(p,n.inputs['Vector']);return n.outputs['Fac']
        def mult(p,x,y,scale):
            a=node('VectorMath',x,y,'Direction of grain');a.operation='MULTIPLY'
            a.inputs[1].default_value=scale;L.new(p,a.inputs[0]);return a.outputs[0]
        def ramp(p,x,y,degree,start=.25,end=.75):
            a=node('ValToRGB',x,y,'Tonal range')
            a.color_ramp.interpolation='EASE'
            for e,t,gain in zip(a.color_ramp.elements,(start,end),(1-degree,1+degree)):
                e.position=t;e.color=tuple(q*gain for q in c[:3])+(1,)
            L.new(p,a.inputs[0]);return a.outputs[0]
        c=finishes.rgb(h)
        p=node('NewGeometry',-1320,320,'North • metric position').outputs['Position']
        metal=key in ('nIron','nCopper','nAttic','nBlue','nOrange')
        stone=key in ('nAshlar','nStone','nCast','nSoot','nMantel','nThreshold')
        wood=key in ('nRail','nDesk','nEbon','nFossil')
        floor=key in ('nFlor','nLino','nMarble','nSlate')
        if stone:
            v=noise(mult(p,-1010,410,(2.42,2.844,.867)),-776,538,1.22,5,.655)
            fine=noise(p,-780,159,57.,4)
            shade=ramp(v,-496,536,.162,.284,.673)
            dust=node('MixRGB',-97,501,'Surface deposition');dust.blend_type='MULTIPLY'
            dust.inputs[0].default_value=.48;L.new(shade,dust.inputs[1]);L.new(ramp(fine,-496,160,.35),dust.inputs[2])
            L.new(dust.outputs[0],bs.inputs['Base Color'])
        else:
            axis=mult(p,-1010,410,(8.,1.6,22.)) if wood else p
            fine=noise(axis,-731,311,2.8 if wood else 75 if floor else 33.,3.5)
            L.new(ramp(fine,-415,363,.41 if wood else .23 if floor else .135),bs.inputs['Base Color'])
        bump=node('Bump',208,-87,'Surface grain')
        bump.inputs['Strength'].default_value=.37 if stone else .21
        bump.inputs['Distance'].default_value=.0045 if stone else .00062
        L.new(fine,bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.315 if floor or wood else .33 if metal else .66
        if metal:bs.inputs['Metallic'].default_value=.82 if key=='nCopper' else .48
        if wood or floor:bs.inputs['Coat Weight'].default_value=.24
        if key=='nSlate':
            bs.inputs['Coat Weight'].default_value=.051;bs.inputs['Roughness'].default_value=.446
        if key in ('nScope','nOpal'):
            bs.inputs['Emission Color'].default_value=c;bs.inputs['Emission Strength'].default_value=2.1 if key=='nScope' else 1.44
            if hasattr(mat,'cycles') and hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
