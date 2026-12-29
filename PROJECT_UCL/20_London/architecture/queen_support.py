"""Public reading rooms east of Malet Street. Coordinates are in metres."""
from pathlib import Path
from math import pi,cos,sin,tau,hypot,ceil,floor,atan2
from random import Random
from shapely.geometry import box,Polygon
import geo as g
from campus_api import camera,route,area
from bartlett_parts import Frame
from bartlett_ssees import extrude
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
HEIGHT=np.load(ROOT/'survey'/'field.npz')['surface']
PALETTE=dict(qsGrass='627746',qsLime='E5DAC5',qsSand='BCB39F',qsLight='F5F4EC',qsWhite='ECEDEB',qsDark='323036',qsInk='1E2429',
 qsRust='965747',qsOxide='A54C36',qsPink='BD7155',qsBrown='754E48',qsBuff='AB8C66',qsBurnt='87564C',qsFired='AB6450',
 qsMirror='8AA2AA',qsZinc='707880',qsRoof='716F71',qsLead='57585B',qsSilver='B6B9BD',qsGold='CAA359',qsSoft='9C9995',
 qsTeal='2A534E',qsGreen='C0D89C',qsLeaf='497644',qsSteel='485460',qsKhaki='B8B9A4',qsStucco='D6CABC',
 qsWarm='E2DABF',qsNavy='252B49',qsLavender='9B93B7',qsCoral='DB7058',qsPurple='531C65',qsBlue='236591',qsCyan='5EB4C3',
 qsRed='A32B36',qsRug='274779',qsCrimson='AA2435',qsGrape='612735',qsSky='99C6DC',qsMoss='608247',
 qsFelt='597071',qsGlow='D3E6F2',qsBook='FAF0D1',qsCedar='D7A57A',qsWine='9F443A',qsOrange='ECA048',qsOat='BDAC8F',qsMocha='746352',qsPlum='4F4650',qsMint='6BA093')
def materials():
    import bpy,finishes
    a={'qsOxide','qsPink','qsBurnt','qsBrown','qsBuff','qsFired','qsRust'}
    b={'qsZinc','qsSilver','qsGold','qsSteel','qsLead','qsDark','qsMirror','qsTeal'}
    c={'qsLime','qsSand','qsRug','qsCrimson','qsFelt','qsStucco','qsWhite','qsSoft','qsRoof','qsOat','qsMocha','qsPlum'}
    for name in a|b|c|{'qsGlow'}:
        mat=bpy.data.materials.get(name)
        if not mat or not mat.node_tree:continue
        nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
        if bs is None or nt.nodes.get('SI · Queen Square'):continue
        def add(kind,key,x,y):
            ob=nt.nodes.new('ShaderNode'+kind);ob.name=ob.label=key;ob.location=(x,y);return ob
        def bind(x,y,i=0):nt.links.new(x,y.inputs[i])
        def col(k):return tuple(min(1.,v*k) for v in finishes.rgb(PALETTE[name])[:3])+(1.,)
        if name=='qsGlow':
            bs.inputs['Emission Color'].default_value=col(1.);bs.inputs['Emission Strength'].default_value=.58
        if name in b:
            bs.inputs['Metallic'].default_value=.86 if name=='qsMirror' else .61
            bs.inputs['Roughness'].default_value=.16 if name in ('qsMirror','qsGold')else .326
            bs.inputs['Coat Weight'].default_value=.315
        if name not in a|c:continue
        v=add('NewGeometry','SI · Queen Square',-1532,342)
        src=v.outputs['Position']
        grain=add('TexNoise','Rain and abrasion',-962,-172);bind(src,grain)
        grain.inputs['Scale'].default_value=3.2 if name in a else 2.37
        grain.inputs['Detail'].default_value=6.
        mix=add('MixRGB','Mineral tone',-306,405);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.42
        bind(grain.outputs[0],mix,2);bind(mix.outputs[0],bs,'Base Color')
        rough=add('Bump','Micropores',-532,-233)
        tex=add('TexNoise','Fibre',-928,-543);bind(src,tex);tex.inputs['Scale'].default_value=137.
        bind(tex.outputs[0],rough,'Height');rough.inputs['Strength'].default_value=.51;rough.inputs['Distance'].default_value=.0024
        if name in a:
            # Brick coordinates are continuous over the two directions of each block.
            angle={'qsFired':1.23338,'qsPink':1.23338,'qsBurnt':1.3374,'qsBrown':1.3374,'qsBuff':-1.82443,'qsRust':-1.82443}.get(name,1.23)
            def rotate(src,y):
                r=add('VectorRotate','Orientation',-1397,y);r.rotation_type='Z_AXIS';r.inputs['Angle'].default_value=-angle;bind(src,r,'Vector');return r.outputs[0]
            q=add('SeparateXYZ','Local coordinates',-1183,480);bind(rotate(src,512),q)
            n=add('SeparateXYZ','Normal',-1201,129);bind(rotate(v.outputs['Normal'],114),n)
            test=add('Math','Normal X',-994,246);test.operation='ABSOLUTE';bind(n.outputs[0],test)
            test2=add('Math','Return',-794,231);test2.operation='GREATER_THAN';bind(test.outputs[0],test2);test2.inputs[1].default_value=.707
            u=add('MixRGB','Wall axis',-789,646);bind(test2.outputs[0],u);bind(q.outputs[0],u,1);bind(q.outputs[1],u,2)
            co=add('CombineXYZ','Brick coordinates',-605,662);bind(u.outputs[0],co,0);bind(q.outputs[2],co,1)
            wall=add('TexBrick','London brick',-497,615);bind(co.outputs[0],wall);wall.offset=.5;wall.offset_frequency=2
            for k,t in [('Scale',1.),('Mortar Size',.0046),('Mortar Smooth',.39),('Brick Width',.225),('Row Height',.075)]:wall.inputs[k].default_value=t
            wall.inputs[1].default_value=col(.72);wall.inputs[2].default_value=col(1.44);wall.inputs[3].default_value=finishes.rgb('A69C8C')
            bind(wall.outputs[0],mix,1)
            bump=add('Bump','Recessed beds',-194,-216);bump.invert=True
            bind(wall.outputs[1],bump,'Height');bind(rough.outputs[0],bump,'Normal')
            bump.inputs['Strength'].default_value=.74;bump.inputs['Distance'].default_value=.006
            bind(bump.outputs[0],bs,'Normal')
        else:
            mix.inputs[1].default_value=col(1.174);bind(rough.outputs[0],bs,'Normal')
            bs.inputs['Roughness'].default_value=.81 if name in ('qsRug','qsCrimson','qsFelt')else .591

def block(f,x,X,y,Y,z,Z,mat,name='Wall',r=0.):
    f.b((x+X)*.5,(y+Y)*.5,(z+Z)*.5,X-x,Y-y,Z-z,mat,name,r=r)
def ground(x,y):
    # Match city.alt and the existing central pad without importing the Blender scene.
    if -384<=x<=728 and -552<=y<=480:return 0.
    u=(x+2192)*.125;v=(y+2192)*.125;i,j=floor(u),floor(v);t,k=u-i,v-j
    return float((1-k)*((1-t)*HEIGHT[j,i]+t*HEIGHT[j,i+1])+k*((1-t)*HEIGHT[j+1,i]+t*HEIGHT[j+1,i+1]))
def z(f,x,y):
    return ground(*f.p(x,y)[:2])-f.z
def paving(f,a,b,y,Y,mat='qsSoft',cell=1.066,h=.086):
    ns,nd=ceil((b-a)/cell),ceil((Y-y)/(cell*.76));w=(b-a)/ns;d=(Y-y)/nd
    def tile(name,x,X,y,Y,h,mat):
        p=[(x,y),(X,y),(X,Y),(x,Y)]
        g.mesh(name,[f.p(u,v,z(f,u,v)+h+k)for k in(-.22,0.)for u,v in p],g.ends(4),mat)
    for i in range(ns):
        for j in range(nd):tile('Yorkstone flags',a+i*w+.002,a+(i+1)*w-.002,y+j*d+.002,y+(j+1)*d-.002,h,mat)
        tile('Kerb',a+i*w,a+(i+1)*w-.003,y-.266,y,h+.009,'qsSand')
def rail(f,x,X,y,H=1.024):
    for a in (.125,H-.102,H-.029):
        f.bar((x,y,z(f,x,y)+a+.073),(X,y,z(f,X,y)+a+.073),.046,.039,'qsInk','Iron rail')
    n=max(1,ceil((X-x)/.138))
    for i in range(n+1):
        u=x+(X-x)*i/n;v=z(f,u,y)
        f.c(u,y,v+.614,.016 if i%11 else .026,H-.097,'qsInk','Railing',6)
        f.c(u,y,v+H+.141,.045,.142,'qsInk','Spear',6,.006)
def roller(f,x,y,w,bottom,top,m='qsWarm'):
    f.b(x,y,(bottom+top)/2,w,.018,top-bottom,m,'Blind')
    f.b(x,y,bottom,w,.061,.045,'qsSilver','Hem')
    for j in range(1,int((top-bottom)/.132)):
        f.b(x,y-.016,bottom+j*.132,w,.041,.018,m,'Blind seam')
def fixtures(f,x,y,w,d,h=2.938,n=3,m=3,watts=134,colour=(1,.916,.795)):
    for j in range(m):
        v=y+d*(j+.5)/m
        for i in range(n):
            u=x+w*(i+.5)/n
            f.b(u,v,h,1.267,.427,.086,'qsSilver','Fluorescent frame')
            f.b(u,v,h-.044,1.189,.381,.019,'opalGlow','Strip')
            for a in range(8):f.b(u-.553+a*.157,v,h-.063,.013,.409,.039,'qsWhite','Louvre')
            if i%2==0:
                sw=w/n*(2 if i+1<n else 1)
                f.light('Reading room',(x+i*w/n+.5*sw,v,h-.16),watts*sw*d/m/13.,.942*sw,.77*d/m,colour=colour)
def poster(f,x,y,z,w,h,m='qsBlue',caption='',accent='qsOrange',seed=1):
    r=Random(seed)
    f.b(x,y,z,w+.037,.042,h+.036,'qsSilver','Picture frame')
    f.b(x,y-.023,z,w,.014,h,'qsLight','Board')
    f.b(x,y-.033,z+h*.158,w*.904,.009,h*.526,m,'Print')
    for j in range(6):
        u=x+r.uniform(-.263,.291)*w;v=z+r.uniform(.012,.347)*h
        f.rod((u,y-.041,v),(u,y-.052,v),min(w,h)*r.uniform(.032,.108),accent if j%3 else 'qsLight','Printed ink',8)
    if caption:f.text(caption,x,y-.044,z-h*.215,min(w/max(1,len(caption))*1.517,.087),m)
    for j in range(3):f.b(x,y-.037,z-h*(.312+j*.049),w*(.62 if j==2 else .838),.008,.008,'qsSteel','Caption')
def stairs(f,H,sides=12,width=1.704,run=.283,material='terrazzo',metal='qsSteel',up=True):
    # U-shaped flights. Starts at (-width/2,0,0) and returns to (+width/2,0,H).
    y=run*sides;h=H/(2*sides)
    for j in range(2):
        x=(j-.5)*width
        for i in range(sides):
            v=run*((sides-i-.5)if j else i+.5);t=(i+sides*j+1)*h
            f.b(x,v,t-.117,width-.017,run+.007,.234,material,'Tread')
            f.b(x,v+(.101 if j else -.101),t+.003,width-.04,.045,.011,'qsLead','Contrast band')
        for sign in(-1,1):
            u=x+sign*(width*.5-.082)
            f.balustrade(u,y*j,u,y*(1-j),H*j*.5+.079,H*(j+1)*.5,metal,sign*(j-.5)<0,.953)
    f.b(0,y+.873,H*.5-.119,2*width,1.746,.238,material,'Half landing')
    if not up:f.balustrade(-width,0,0,0,H,H,metal)
    f.light('Stair',(0,y+.87,H+.912),111,2.689,1.36)
    f.b(0,y+1.583,H+1.105,1.591,.122,.073,'opalGlow','Light fitting')
    return [(-width*.5,-.615,.0),(-width*.5,-.055,.0),(-width*.5,.161,h),(-width*.5,y-.081,H*.5),
        (-width*.49,y+.52,H*.5),(-width*.362,y+.797,H*.5),(-width*.173,y+.943,H*.5),
        (width*.174,y+.943,H*.5),(width*.362,y+.797,H*.5),(width*.49,y+.52,H*.5),
        (width*.5,y+.028,H*.5),(width*.5,y-.161,H*.5+h),(width*.5,.069,H),(width*.5,-.413,H)]
def air(f,x,y,u,n=2):
    for j in range(n):
        a=x+j*1.854
        f.b(a,y,u+.612,1.663,1.412,1.213,'qsZinc','Condenser')
        f.c(a,y,u+1.224,.517,.086,'qsInk','Fan',16)
        for t in range(7):f.b(a,y,u+1.283,1.061,.018,.016,'qsSilver','Fan shield',t*pi/7)
        for i in range(9):f.b(a,y-.71,u+.214+i*.105,1.579,.043,.036,'qsLead','Louvre')

def library():
    bookcols=['qsSky','qsTeal','qsGrape','qsBlue','qsCyan','qsRust','qsNavy','qsRed','qsPurple','qsMoss','qsCedar','qsOrange','qsWine','qsSoft','qsBook']
    for j in range(6):
        f=Frame();r=Random(399+j)
        with g.prototype('QS | books %d'%j):
            x=-.447
            while x<.412:
                w=min(.448-x,r.uniform(.024,.082));h=r.uniform(.196,.297);d=r.uniform(.159,.226)
                c=r.choice(bookcols);v=r.uniform(-.013,.021)
                f.b(x+w*.5,v,h*.5,w-.002,d,h,c,'Cloth bindings')
                f.b(x+w*.5,v-d*.5-.002,.041,w-.006,.006,.044,'qsBook','Accession')
                for t in (h-.031,h-.042):f.b(x+w*.5,v-d*.5-.001,t,.617*w,.005,.004,'qsSand','Title')
                f.b(x+w*.5,v+.005,h,.819*w,.88*d,.004,'qsBook','Leaves')
                x+=w
    for j,mat in enumerate(('qsNavy','oakMid','qsLight','qsSteel')):
        f=Frame();r=Random(j+335)
        with g.prototype('QS | stack '+str(j)):
            f.b(0,.146,1.016,.967,.027,2.017,mat,'Backing')
            for v in(-1,1):f.b(.469*v,0,1.021,.035,.336,2.042,mat,'Standard')
            f.b(0,0,.046,.958,.296,.086,mat,'Plinth')
            for i in range(7):
                t=.079+i*.324;f.b(0,0,t,.916,.324,.026,mat,'Shelf')
                if i<6:f.place('QS | books '+str(r.randint(0,5)),0,-.026,t+.018)
            f.b(0,-.176,1.384,.191,.014,.045,'qsLight','Subject index')
    f=Frame()
    with g.prototype('QS | terminal'):
        f.b(0,.041,.016,.231,.146,.026,'qsInk','Foot')
        f.b(0,.071,.198,.058,.062,.347,'qsSteel','Arm')
        f.b(0,0,.331,.516,.047,.327,'qsInk','Housing',r=.009)
        f.b(0,-.025,.333,.489,.007,.288,'screenBlue','LCD')
        f.b(0,-.029,.194,.491,.005,.016,'qsBlue','Toolbar')
        f.b(0,-.032,.333,.486,.006,.264,'qsSteel','Wallpaper')
        f.b(.125,-.036,.313,.142,.004,.014,'qsCyan','Desktop')
        f.b(.156,-.036,.334,.079,.004,.012,'qsWhite','Desktop')
        for j in range(4):f.b(-.213,-.036,.434-.048*j,.023,.004,.029,'qsLime' if j%2 else 'qsSky','Icon')
        f.b(-.044,-.319,.014,.389,.135,.023,'qsInk','Keyboard')
        for j in range(4):
            for i in range(12):f.b(-.206+i*.029,-.359+j*.028,.028,.026,.023,.004,'qsSteel','Keys')
        f.b(.214,-.344,.026,.065,.086,.042,'qsInk','Mouse',r=.015)
    for j,m in enumerate(('qsCrimson','qsInk','qsFelt','qsBlue')):
        with g.prototype('QS | seat '+str(j)):
            f.c(0,0,.24,.042,.393,'qsSilver','Gas lift',10)
            for k in range(5):
                a=tau*k/5;x=.271*cos(a);y=.271*sin(a)
                f.rod((0,0,.152),(x,y,.087),.024,'qsInk','Base',6)
                f.c(x,y,.046,.035,.087,'qsDark','Castor',8)
            f.b(0,0,.445,.451,.444,.094,m,'Padded seat',r=.029)
            for v in (-1,1):
                f.rod((.192*v,-.201,.409),(.216*v,-.265,.897),.016,'qsInk','Support',7)
                f.c(.234*v,-.062,.545,.017,.286,'qsInk','Armrest',8)
                f.b(.234*v,-.061,.682,.052,.272,.038,'qsDark','Top',r=.009)
            for a in range(10):
                t=a/9
                f.b(0,-.205-.049*t,.557+t*.314,.412+.034*t,.039,.029,m,'Mesh')
            f.b(0,-.264,.91,.451,.054,.041,'qsInk','Back')
    with g.prototype('QS | papers'):
        f.b(0,0,.023,.23,.302,.046,'qsBlue','Book')
        f.b(0,-.007,.021,.227,.293,.037,'qsBook','Page block')
        for v in (-1,1):
            f.b(v*.088,.052,.062,.178,.25,.033,'qsWarm','Open volume',a=.026)
            for k in range(7):f.b(v*.088,.049+.017*k,.081,.129,.002,.002,'qsLead','Text')
        f.rod((.147,-.086,.068),(.024,-.134,.068),.005,'qsNavy','Pen',5)
    with g.prototype('QS | copier'):
        f.b(0,0,.539,.611,.657,1.066,'qsWhite','Copier',r=.023)
        for j in range(3):
            f.b(0,-.338,.17+j*.178,.552,.048,.174,'qsSoft','Tray')
            f.b(0,-.359,.194+j*.178,.221,.043,.031,'qsDark','Pull')
        f.b(0,-.25,.774,.508,.189,.147,'qsInk','Output slot')
        f.b(0,0,1.129,.678,.694,.121,'qsWhite','Lid')
        f.b(.184,-.356,1.146,.251,.059,.159,'qsDark','Keypad')
        f.b(.182,-.389,1.152,.197,.008,.128,'screenBlue','Screen')
def stacks(f,x,y,n=3,style=0,a=0.):
    for i in range(n):f.place('QS | stack '+str((style%4)),x+.981*cos(a)*i,y+.981*sin(a)*i,0,a)
def table(f,x,y,n=3,a=0.,style=1,comp=True,both=True,surface='qsWhite',width=1.058,divider=False,active=False):
    q=f.sub(x,y,0,a)
    D=1.496 if both else .804
    w=n*width
    q.b(0,0,.732,w,D,.047,surface,'Reading table',r=.006)
    for v in (-1,1):
        for u in (-1,1):
            q.b((w*.5-.084)*v,u*(D*.5-.078),.356,.065,.062,.71,'qsSilver','Frame')
        q.b(0,v*(D*.5-.085),.672,w-.096,.067,.074,'qsSilver','Apron')
    if both:q.b(0,0,.915,w-.051,.039,.337,'qsFelt' if divider else 'qsSilver','Cable spine')
    r=Random(int((13*x+17*y)*147.561))
    for s in ((0,pi) if both else (0,)):
        t=q.sub(a=s)
        for i in range(n):
            u=(i-(n-1)*.5)*width
            if divider and i:t.b(u-width*.5,-.211,.963,.027,.451,.409,'qsFelt','Privacy panel')
            t.place('QS | seat '+str(style),u+r.uniform(-.056,.062),-D*.5-r.uniform(.12,.31),.003,r.uniform(-.25,.21))
            if comp:t.place('QS | terminal',u,-D*.5+.508,.76,r.uniform(-.083,.076))
            elif active or r.random()<.256:t.place('QS | papers',u,-D*.5+.274,.766,r.uniform(-.37,.34))
            if r.random()<.225:
                t.c(u-.31,-D*.5+.211,.872,.033,.222,r.choice(('qsGold','qsTeal','qsBlue','qsWhite')),'Water bottle',10)
                t.c(u-.31,-D*.5+.211,.992,.028,.026,'qsDark','Cap',9)
def directory(q,x,y,z,width,name,titles):
    q.b(x,y,z,width,.092,.298+.157*len(titles),'qsInk','Directory')
    q.text(name,x,y-.054,z+.079*len(titles),min(.138,width*1.448/len(name)),'qsLight')
    for i,title in enumerate(titles):
        h=z+.078*len(titles)-.211-.157*i
        q.text(title,x,y-.054,h,min(.088,width*1.417/len(title)),'qsLight')
        q.b(x,y-.049,h+.073,width*.871,.011,.005,'qsSilver','Inlay')

