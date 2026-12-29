"""Build a pair of A3 true-north reference plates from collect.py output.
The dark landscape PNG and the light paper SVG share one label layout.
There is deliberately no dependence on a browser, online tiles or Blender.
"""
from collect import D, L, read, unpack, save
import argparse,html,math,io
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import box,Point
from shapely.affinity import rotate
W,H,M=4200,2970,2560
X,Y=140,185
CITY=(50.,0.,3200)
CORE=(52.,20.,768)
CITY_INDEX="""p-main-quad|UCL Main Quad|主庭院
m4960726|University College Hospital|大学学院医院
m4960746|Euston|尤斯顿站
m132318687|Francis Crick Institute|克里克研究所
m4256246|St Pancras International|圣潘克拉斯国际站
m260720558|King’s Cross|国王十字站
m4680891|British Library|大英图书馆
m132165777|Chandler House|钱德勒楼
m28226880|Institute of Child Health|儿童健康研究所
g4253646|Queen Square|女王广场
g3241371|Russell Square|罗素广场
m-11948662|Senate House|伦敦大学议事楼
m-177044|British Museum|大英博物馆
g4075108|Lincoln’s Inn Fields|林肯律师学院广场
m-2335557|Royal Courts of Justice|皇家法院
m33721672|Royal Opera House|皇家歌剧院
g4253431|Bedford Square|贝德福德广场
m-20292806|Sainsbury Wellcome Centre|塞恩斯伯里·韦尔科姆中心
m5022282|BT Tower|英国电信塔
g4081036|Park Square Gardens|公园广场花园"""
CORE_INDEX="""p-main-quad|Main Quad|主庭院
p-wilkins-building|Wilkins Building|威尔金斯主楼
p-main-library|Main Library|主图书馆
p-jeremy-bentham-room|Jeremy Bentham Room|边沁厅
p-garden-room|Garden Room|花园厅
p-japanese-garden|Japanese Garden|日本庭园
p-student-centre|Student Centre|学生中心
p-bloomsbury-theatre|Bloomsbury Theatre|布卢姆斯伯里剧院
p-phineas|Phineas|学生会酒吧
p-bartlett-school-of-architecture|The Bartlett|巴特利特建筑学院
p-ssees|SSEES|斯拉夫与东欧研究学院
p-archaeology-library|Archaeology Library|考古图书馆
p-ioe-institute-of-education|Institute of Education|教育学院
p-science-library|Science Library|科学图书馆
p-petrie-museum|Petrie Museum|皮特里埃及考古博物馆
p-grant-museum-of-zoology|Grant Museum|格兰特动物博物馆
p-cruciform-building|Cruciform Building|十字楼
p-the-huntley|The Huntley|学生会酒吧
p-bentham-house|Bentham House|法学院
p-ramsay-hall|Ramsay Hall|拉姆齐宿舍"""
# Dual-tone screen and uncoated paper palettes
KEYS='paper text secondary aqua gold grid field water park leaf road minor shadow wall h0 h1 h2 h3 h4 U H O ? L label edge'.split()
DARK=dict(zip(KEYS,'10191f f5eddb abc0c3 8bd5bf f5be6c 38515a 1c2d36 325772 25463f 427660 405966 304550 12222a 162328 31404b 3b4e5a 485e6a 546d79 5f7782 76c6b2 d4907a 9da9db b4a992 8fa4ad dae4dc b4c3c2'.split()))
LIGHT=dict(zip(KEYS,'fffdf6 192e36 3f585d 155a54 993700 91a39e eeece1 b4d3e1 cedfc8 a0c4aa fffef9 faf9f4 c2c6bd 879596 e2e0d8 d9d8ce cdcfc7 c2c9c1 afbbb7 67ad9e d69476 929fce c5ad7d a5b5c1 1b393c 566d74'.split()))
PALETTES=[{k:'#'+v for k,v in p.items()} for p in (DARK,LIGHT)]
FAMILIES={'serif':"Georgia, 'Times New Roman', serif",'zh':"'PingFang SC', 'Noto Sans CJK SC', 'Microsoft Yahei', sans-serif",
          'mono':"Menlo, Consolas, monospace",'sans':"'DM Sans', Helvetica, Arial, sans-serif"}
@lru_cache(maxsize=90)
def font(size,f='sans'):
    choices={
       'serif':['/System/Library/Fonts/Supplemental/Georgia.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'],
       'sans':[str(L/'data/type/DM_Sans.ttf')],
       'zh':['/System/Library/Fonts/STHeiti Light.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'],
       'mono':['/System/Library/Fonts/Menlo.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf']}
    return ImageFont.truetype(next(v for v in choices[f] if Path(v).exists()),size=size)
def attr(k,v):return f' {k}="{html.escape(v,quote=True)}"'
def pts(v):return ' '.join(f'{x},{y}'for x,y in v)
def boxqr(x,y,r):return (x-r,y-r,x+r,y+r)
def length(s,size,face='sans'):return font(size,face).getlength(s)
class Page:
    def __init__(self,svg,name):
        self.svg=svg; self.name=name
        self.c=PALETTES[svg]; self.target=M
        if svg:
            self.out=io.StringIO()
            self.add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">UCL · Bloomsbury / {name}</title>
<desc id="d">A3 reference map with true north up. The twenty numbered references link to scenes and map features in index.html. Mapping © OpenStreetMap contributors.</desc>
<defs><clipPath id="map"><rect width="{M}" height="{M}"/></clipPath></defs>
<rect width="100%" height="100%" fill="{self.c['paper']}"/>
<g transform="translate({X} {Y})" clip-path="url(#map)" stroke-linejoin="round" stroke-linecap="round">
<rect width="{M}" height="{M}" fill="{self.c['field']}"/>''')
        else:
            self.im=Image.new('RGB',(M,M),self.c['field']); self.draw=ImageDraw.Draw(self.im)
    def add(self,s):self.out.write(s+'\n')
    def frame(self):
        self.target=W
        if self.svg:self.add('</g>')
        else:
            full=Image.new('RGB',(W,H),self.c['paper']);full.paste(self.im,(X,Y));self.im=full;self.draw=ImageDraw.Draw(self.im)
    def save(self,out):
        if self.svg:
            self.add('</svg>');(out/(self.name+'.svg')).write_text(self.out.getvalue(),encoding='utf-8')
        else:self.im.save(out/(self.name+'.png'),dpi=(254,254),compress_level=4)
    def line(self,v,ink,w=1):
        v=[(round(a),round(b))for a,b in v];c=self.c[ink]
        if self.svg:self.add(f'<polyline fill="none" stroke="{c}" stroke-width="{w}" points="{pts(v)}"/>')
        else:self.draw.line(v,fill=c,width=max(1,round(w)),joint='curve')
    def circle(self,x,y,r,ink,border='',w=1):
        c=self.c[ink]; b=self.c.get(border)
        if self.svg:
            self.add(f'<circle cx="{round(x)}" cy="{round(y)}" r="{round(r,1)}" fill="{c}"'+(f' stroke="{b}" stroke-width="{w}"'if b else '')+'/>')
        else:self.draw.ellipse(boxqr(round(x),round(y),r),fill=c,outline=b,width=round(w))
    def polygon(self,v,ink,border='',w=1):
        c=self.c[ink];b=self.c.get(border)
        if self.svg:
            path=''.join('M'+pts(r)+'Z'for r in v)
            self.add(f'<path d="{path}" fill="{c}"'+(f' stroke="{b}" stroke-width="{w}"'if b else '')+(' fill-rule="evenodd"'if len(v)>1 else '')+'/>')
        else:
            saved=[]
            if len(v)>1:
                for ring in v[1:]:
                    xs,ys=zip(*ring)
                    x,y=max(0,min(xs)),max(0,min(ys));xx,yy=min(M,max(xs)+1),min(M,max(ys)+1)
                    if xx<=x or yy<=y:continue
                    chunk=(x,y,xx,yy);mask=Image.new('L',(xx-x,yy-y))
                    ImageDraw.Draw(mask).polygon([(a-x,b-y)for a,b in ring],255);saved.append((chunk,self.im.crop(chunk),mask))
            self.draw.polygon(v[0],c,b,round(w))
            for coords,patch,mask in saved:self.im.paste(patch,coords,mask)
            if b:
                for ring in v[1:]:self.draw.line(ring+[ring[0]],b,max(1,round(w)))
    def rect(self,x,y,a,b,ink,border='',w=1):
        self.polygon([[(round(x),round(y)),(round(a),round(y)),(round(a),round(b)),(round(x),round(b))]],ink,border,w)
    def text(self,x,y,s,size,ink='text',face='sans',align='l',angle=0,outline='',limit=None):
        x,y=round(x),round(y)
        if limit:
            while length(s,size,face)>limit:size-=1
        c=self.c[ink];F=font(size,face)
        anchor={'l':'start','m':'middle','r':'end'}[align]
        if self.svg:
            stroke=(f' stroke="{self.c[outline]}" stroke-width="5" paint-order="stroke"'if outline else '')
            trans=f' transform="rotate({round(angle,2)} {x} {y})"'if angle else ''
            self.add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" dy=".335em" font-family="{FAMILIES[face]}" font-size="{size}" fill="{c}"{stroke}{trans}>{html.escape(s)}</text>')
        elif angle:
            a,b=math.ceil(F.getlength(s))+20,2*size+10
            label=Image.new('RGBA',(a,b))
            ImageDraw.Draw(label).text((a/2,b/2),s,font=F,anchor='mm',fill=c,stroke_width=3,stroke_fill=self.c[outline])
            label=label.rotate(-angle,resample=Image.Resampling.BICUBIC,expand=True)
            self.im.paste(label,(x-label.width//2,y-label.height//2),label)
        else:
            self.draw.text((x,y),s,font=F,anchor=align+'m',fill=c,stroke_width=3 if outline else 0,stroke_fill=self.c.get(outline))
    def link(self,ident=None):
        if self.svg:self.add(f'<a href="index.html#{ident}">'if ident else '</a>')

def rect_check(points,pad=0):
    x,y=zip(*points)
    return max(x)>=-pad and min(x)<=M+pad and max(y)>=-pad and min(y)<=M+pad
def render(out,data,geo,core,svg):
    cx,cy,span=CORE if core else CITY
    scale=M/span; step=span/8; unit='m'
    def at(x,y):return round((x-cx)*scale+M/2),round((y-cy)*scale+M/2)
    def lines(rings,margin=0):
        if not rings:return []
        outer=[at(x,y)for x,y in unpack(rings[0])]
        if not rect_check(outer,margin):return []
        return [outer]+[[at(x,y)for x,y in unpack(v)]for v in rings[1:]]
    alias={p['id']:p for candidates in ['sites','institutions','landmarks']for p in data[candidates]}
    refs=[v.split('|')for v in (CORE_INDEX if core else CITY_INDEX).splitlines()]
    page=Page(svg,'Wilkins' if core else 'London')
    contour=[]
    for kind,*rings in geo['parks']:
        v=lines(rings)
        if v:page.polygon(v,'water'if kind else 'park')
    road_width=[0,13,9.8,6.4,3.8,2.05]
    for rank,points in sorted(geo['roads'],key=lambda t:-t[0]):
        if rank==5 and not core:continue
        v=lines([points],18*scale)
        if v:page.line(v[0],'road'if rank<=3 else 'minor',round(road_width[rank]*scale,2))
    for c,h,*rings in geo['footprints']:
        v=lines(rings,40)
        if not v:continue
        shade=[f'h{n}' for n in range(5)]
        fill=c or shade[sum([h>a for a in (80,145,210,310)])]
        depth=min(38,max(1,round(h*.015*scale)))
        page.polygon([[(x+depth,y+round(depth*1.2))for x,y in q]for q in v],'shadow')
        contour.append((v,fill))
    for v,fill in contour:page.polygon(v,fill,'wall',1.35 if core else .65)
    for a,b,r in geo['trees']:
        x,y=at(a,b)
        if not (-20<x<M+20 and -20<y<M+20):continue
        page.circle(x,y,round(r*scale*.8,1),'leaf','park',1)
    if not core:
        v=[at(x,y)for x,y in unpack(geo['boundary'])]
        page.line(v+[v[0]],'grid',2)
    # Sparse grid registration marks keep the campus free of ruler lines.
    for i in range(1,8):
        for j in range(1,8):
            x,y=i*320,j*320
            page.line([(x-7,y),(x+7,y)],'edge');page.line([(x,y-7),(x,y+7)],'edge')
    # Occupancy check is shared between angled streets and both the anchor
    # and the callout. A label offset never implies a different grid cell.
    anchors=[];occupied=[];notes=[]
    for ix,(ident,en,zh) in enumerate(refs,1):
        p=alias[ident]
        a,b=at(*(p.get('pin')or p['xy']))
        assert 0<=a<=M and 0<=b<=M,(ident,a,b)
        anchors.append((a,b))
    for ix,(ident,en,zh) in enumerate(refs,1):
        a,b=anchors[ix-1];cell=chr(65+a//320)+str(1+b//320)
        for d in [0,62,86,118,147,173]:
            choices=[0]if d==0 else [-90,-45,-135,90,0,180,45,135,22.5,157.5,-22.5,-157.5]
            best=[]
            for angle in choices:
                x,y=round(a+d*math.cos(math.radians(angle))),round(b+d*math.sin(math.radians(angle)))
                if min(x,y,M-x,M-y)<37:continue
                if any((x-u)**2+(y-v)**2<73**2 for u,v in anchors if (u,v)!=(a,b)):continue
                if any((x-u)**2+(y-v)**2<75**2 for u,v,*z in notes):continue
                best.append((min(math.hypot(x-u,y-v)for u,v in anchors if (u,v)!=(a,b)),x,y))
            if best:
                _,x,y=max(best);break
        else:raise ArithmeticError(ident)
        notes.append((x,y,a,b,ident,en,zh,cell))
        occupied.append(Point(x,y).buffer(53));occupied.append(Point(a,b).buffer(30))
    names=[]
    roads=sorted(geo['streetLabels'],key=lambda row:(0 if row[0]in ('Gower Street','Euston Road','Gordon Street','Tottenham Court Road','Malet Street','Torrington Place','Bedford Way','Marylebone Road','Upper Woburn Place','Theobalds Road','High Holborn','Oxford Street','Woburn Place','Regent Street')else 1,row[-2],-row[-1]))
    for name,e,s,angle,rank,m in roads:
        x,y=at(e,s)
        size=27 if rank<3 else 24
        if not (0<x<M and 0<y<M) or (not core and rank>3):continue
        label=name.upper() if rank<2 or m>300 else name
        w=length(label,size)
        if w>m*scale*1.25:continue
        a=math.radians(angle)
        for shift in (0,.22,-.22,.37,-.37):
            if shift and (m*scale*(1-abs(shift)*2)<w):continue
            xx,yy=round(x+shift*m*scale*math.cos(a)),round(y+shift*m*scale*math.sin(a))
            bounds=rotate(box(xx-w/2-28,yy-size,xx+w/2+28,yy+size),angle)
            if not box(6,6,M-6,M-6).contains(bounds):continue
            if any(b.intersects(bounds) for b in occupied):continue
            occupied.append(bounds);names.append(label)
            page.text(xx,yy,label,size,'label','sans','m',angle,'field')
            break
    for x,y,a,b,ident,*_ in notes:
        if x==a and y==b:continue
        page.line([(a,b),(x,y)],'paper',9);page.line([(a,b),(x,y)],'gold',5)
        page.circle(a,b,9,'gold','paper',2)
    for ix,(x,y,a,b,ident,*_) in enumerate(notes,1):
        page.link(ident)
        page.circle(x,y,32,'gold','paper',4)
        page.text(x,y,f'{ix:02d}',28,'paper','mono','m')
        page.link()
    page.frame()
    page.line([(X,Y),(X+M,Y),(X+M,Y+M),(X,Y+M),(X,Y)],'grid',2)
    for i in range(8):
        x,y=(i+.5)*320,(i+.5)*320
        for u in (X-39,X+M+39):page.text(u,Y+y,str(i+1),27,'secondary','mono','m')
        for v in (Y-32,Y+M+32):page.text(X+x,v,chr(65+i),27,'secondary','mono','m')
        if i:
            for v,d in [(Y,-10),(Y+M,10)]:page.line([(X+x-160,v),(X+x-160,v+d)],'secondary',2)
            for u,d in [(X,-10),(X+M,10)]:page.line([(u,Y+y-160),(u+d,Y+y-160)],'secondary',2)
    page.text(X,76,'UNIVERSITY COLLEGE LONDON     /     BLOOMSBURY',36,'text','sans')
    page.text(X+M-80,78,'TRUE NORTH     N',27,'secondary','mono','r')
    page.polygon([[(X+M-30,37),(X+M-7,104),(X+M-30,89),(X+M-53,104)]],'aqua')
    page.polygon([[(X+M-30,55),(X+M-14,96),(X+M-30,85)]],'paper')
    real=100 if core else 500
    step=real*scale*.25
    qy=2855
    for j in range(4):
        x0=X+j*step
        page.rect(x0,qy,x0+step,qy+10,'text'if not j%2 else 'paper','text',1)
    for j in [0,2,4]:page.text(X+j*step,qy+40,str(j*real//4)+(' m' if j==4 else ''),23,'text','mono','m')
    page.text(X+real*scale+130,2870,'1 : '+('3 000'if core else '12 500')+'  /  A3',27,'secondary','mono')
    page.text(X+M,2850,'© OpenStreetMap contributors  /  ODbL     •     City tree data © London Borough of Camden  /  OGL v3.0',23,'secondary','sans','r')
    page.text(X+M,2899,'Environment Agency LiDAR 2022     •     Includes Ordnance Survey data © Crown copyright and database right',23,'secondary','sans','r')
    u=2840;u2=4070
    page.text(u,74,'UCL    /    FIELD ATLAS',31,'aqua','mono')
    page.text(u2,74,'02    /    02'if core else '01    /    02',30,'secondary','mono','r')
    page.line([(u,147),(u2,147)],'grid',2)
    page.text(u,272,'The campus'if core else 'London',135,'text','serif')
    page.text(u,424,'布卢姆斯伯里校园  /  场景选点'if core else '伦敦街区  /  校园与城市地标',42,'aqua','zh')
    for i,(x,y,a,b,ident,en,zh,cell)in enumerate(notes):
        v=552+86*i
        page.line([(u,v-43),(u2,v-43)],'grid',1)
        page.link(ident)
        page.text(u,v,f'{i+1:02d}',34,'gold','mono')
        page.text(u+87,v,en,39,'text','sans',limit=640)
        page.text(u2-90,v,zh,33,'secondary','zh','r',limit=396)
        page.text(u2,v,cell,31,'aqua','mono','r')
        page.link()
    page.line([(u,2230),(u2,2230)],'grid',2)
    page.text(u,2301,'KEY    /    MAP ATTRIBUTION',25,'secondary','mono')
    for i,(token,zh) in enumerate(zip('UHO?',['UCL 相关标注','医院相关标注','其他机构标注','归属待核'])):
        x=u+(i%2)*630;y=2387+(i//2)*73
        page.rect(x,y-15,x+35,y+16,token)
        page.text(x+63,y,zh,35,'text','zh')
    page.text(u,2581,'编号标出三维场景中的观察点，网格位置按视点计算。'if core else '图幅覆盖主楼周边约 3 × 3 公里，编号用于地理定位。',32,'secondary','zh')
    page.text(u,2641,'观察点可在室内或临街，不能据此判断实际开放状态。'if core else '轮廓按地图标注和公开资料分类，部分建筑仅有体量。',32,'secondary','zh')
    page.text(u,2701,'阴影根据估计高度绘制，未标色的建筑也可能属于学校。',32,'secondary','zh')
    page.line([(u,2801),(u2,2801)],'grid',2)
    page.text(u,2870,'WILKINS     51.52466° N   /   0.13370° W',28,'aqua','mono')
    page.text(u2,2870,'DEC   2026',28,'secondary','mono','r')
    page.save(out)
    return dict(frame=[cx,cy,span],streets=names,places=[dict(id=r[4],xy=r[:2],anchor=r[2:4],cell=r[-1],label=r[5],zh=r[6])for r in notes])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=D)
    opt=p.parse_args();src=opt.out
    data,geo=read(src/'register.json'),read(src/'geometry.json');manifest={}
    for core in (False,True):
        name='Wilkins'if core else 'London'
        for svg in (False,True):
            result=render(src,data,geo,core,svg)
            if svg:assert result==manifest[name]
            else:manifest[name]=result
        print(name,len(result['streets']),'streets',len(result['places']),'keyed markers',flush=True)
    save(src/'plates.json',manifest,True)
if __name__=='__main__':main()
