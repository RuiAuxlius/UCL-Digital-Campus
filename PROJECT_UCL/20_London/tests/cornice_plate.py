"""Editorial proof sheets assembled from the controls, projection and point tests.
Run the commands in ../research/cornice.md first. All fitted projections use
survey/portico.json. No real photograph is used in a material in the .blend.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import json,sys
from functools import lru_cache
T=Path(__file__).resolve().parent
D=T.parent
R=D/'research'
FIT=json.loads((R/'cornice_fit.json').read_text())
CHECK=json.loads((T/'cornice_final.json').read_text())
PAPER='#F7F5EF';DARK='#162C32';GREY='#4B6165';LINE='#B3BFBC'
MINT='#126B5C';LIGHT='#8CC5AD';RUST='#995337';WHITE='#FFFFFF'
W=1944
LEFT=72
RIGHT=W-LEFT
GAP=24
COL=584
XS=[LEFT,LEFT+COL+GAP,LEFT+2*(COL+GAP)]
@lru_cache(None)
def font(style,n):
    local={'G':'Georgia.ttf','I':'Georgia Italic.ttf','A':'Arial.ttf','B':'Arial Bold.ttf'}
    linux={'G':'DejaVuSerif.ttf','I':'DejaVuSerif-Italic.ttf','A':'DejaVuSans.ttf','B':'DejaVuSans-Bold.ttf'}
    for f in [Path('/System/Library/Fonts/Supplemental')/local[style],
              Path('/usr/share/fonts/truetype/dejavu')/linux[style],linux[style]]:
        try:return ImageFont.truetype(str(f),n)
        except OSError:pass
    return ImageFont.load_default(size=n)
def text(x,y,s,n=23,style='A',fill=DARK,right=False,width=None):
    if width:
        while font(style,n).getlength(s)>width:n-=1
    draw.text((x,y),s,fill,font=font(style,n),anchor='rt' if right else 'lt')
def rule(y,x=LEFT,u=RIGHT,c=LINE,k=2):draw.line((x,y,u,y),fill=c,width=k)
def blank(h,no,title,sub):
    global im,draw
    im=Image.new('RGB',(W,h),PAPER)
    draw=ImageDraw.Draw(im)
    rule(44,c=DARK,k=4)
    text(LEFT,68,'UNIVERSITY COLLEGE LONDON     /     BLOOMSBURY     /     WILKINS BUILDING',22,'B',MINT)
    text(RIGHT,68,'MODEL STUDY      %02d   /   04'%no,22,'B',MINT,True)
    text(LEFT,119,title,63,'G',width=1732)
    text(LEFT,210,sub,26,'A',GREY,width=1772)
    rule(258)
def finish(tag,a,b):
    y=im.height-115
    rule(y)
    text(LEFT,y+24,a,21,'A',GREY,width=1788)
    text(LEFT,y+59,b,21,'A',GREY,width=1788)
    im.save(R/('cornice_'+tag+'.jpg'),quality=94,subsampling=0,optimize=True)
    print(tag,im.size)
def crop(f,box,dims,refW=None):
    with Image.open(f)as img:
        factor=img.width/refW if refW else 1.
        # Integer crop for reproducibility. Use the width for both axes as
        # the stage plate and the photograph differ by rounding of 0.5 px.
        src=img.crop(tuple(round(factor*v)for v in box)).convert('RGB')
        return src.resize(dims,Image.Resampling.LANCZOS)
def evidence():
    blank(1944,1,'The two screens beside the portico',
       'The same view is sampled on either side of the columns. Read across to compare the bays, upper sashes and copper ribs.')
    for x,t in zip(XS,['01   /   27 April 2026','02   /   Earlier model','03   /   Revised geometry']):
        text(x,290,t,29,'G')
    A=R/'colonnade/commons.jpg'
    B=D/'proofs/StageB_293_April.png'
    for side,x0,y0,w,h,y,n in [('NORTH',0,1180,1060,818,353,2930),('SOUTH',3300,1160,732,775,878,2931)]:
        h1=round(COL*h/w)
        for i,x in enumerate(XS):
            if i<2:sample=crop((A,B)[i],(x0,y0,x0+w,y0+h),(COL,h1),4032)
            else:sample=crop(T/('cornice_trace_%d.png'%n),(0,0,w,h),(COL,h1))
            im.paste(sample,(x,y))
        text(LEFT,y+h1+17,side+'  /  '+('Left side of the Main Quad view'if side=='NORTH'else 'Right side of the Main Quad view'),21,'B',MINT)
        text(RIGHT,y+h1+17,'Photo crop     x %s–%s     y %s–%s     px'%(x0,x0+w,y0,y0+h),21,'A',GREY,True)
    rule(1564)
    text(LEFT,1595,'Residuals at the photographed landmarks',35,'G')
    text(LEFT,1655,'Measured from the pilaster heads, copper ribs, projecting hoods,',23,'A',GREY)
    text(LEFT,1691,'meeting rails and sills. The photographs informed the geometry.',23,'A',GREY)
    text(LEFT,1727,'These are image-plane errors, in pixels at each native resolution.',23,'A',GREY)
    tx=967
    for x,t in ((tx,'View'),(1346,'Points'),(1544,'Old RMS'),(1716,'New RMS')):
        text(x,1602,t,22,'B',MINT)
    for i,(k,label)in enumerate((('April','April   /   4032 px'),('Neilcott','002    /   2048 px'))):
        a=FIT[k]
        y=1654+i*65
        rule(y-17,tx)
        for x,s in ((tx,label),(1346,str(a['new']['n'])),(1544,"%.2f"%a['previous']['rms_px']),(1716,"%.2f"%a['new']['rms_px'])):
            text(x,y,s,25,'B'if x==1716 else 'A',MINT if x==1716 else DARK)
    finish('fit',
     'Photo crops © Matt Brown, University College London, 27 April 2026. CC BY 4.0. Source and licence links are in research/cornice.md.',
     'Stage B is a Blender plate. The right column is a CPU projection of the revised meshes. It omits the porch, trees, weather, text and final shaders.')
def view(n,x,y,w,h,centre=(.5,.5)):
    with Image.open(T/('cornice_final_%d.png'%n))as src:
        a=ImageOps.fit(src,(w,h),method=Image.Resampling.LANCZOS,centering=centre)
        im.paste(a,(x,y))
def caption(x,y,w,n,title):
    text(x,y,'CAM %d'%n,20,'B',MINT)
    text(x+129,y-2,title,24,'A',DARK,width=w-132)
def trio(y,data,h=350):
    for x,(n,s) in zip(XS,data):
        view(n,x,y,COL,h)
        caption(x,y+h+17,COL,n,s)
def details():
    blank(2156,2,'Stone, timber and the roof over the library',
     'A pale copper roof runs behind each stone cornice. A recessed channel separates the two vaults over each range.')
    x=XS[0]
    view(1861,x,295,1192,617,(.5,.50))
    caption(x,930,1192,1861,'Steel lights in groups of three, folded copper cheeks and the pale metal apron')
    x=XS[2]
    view(1877,x,295,COL,316)
    caption(x,629,COL,1877,'Gustave Tuck lantern')
    text(x,709,'Above the reading rooms',34,'G',width=COL)
    for j,s in enumerate(['The outer edge is set back from the stonework.', 'Each support curves down the sloping apron.', 'A second roof rises across the central trough.', 'The two ends have separate raised lanterns.']):
        text(x,775+j*40,s,23,'A',GREY,width=COL-4)
    rule(986)
    trio(1023,[(1867,'Standing seams and open vents'),(1875,'Scandinavian Library'),(1859,'Gustave Tuck Lecture Theatre')],371)
    rule(1483)
    trio(1520,[(1862,'Foliage on a pilaster capital'),(1865,'Painted sashes and consoles'),(1876,'Looped ribbon and laurel')],372)
    finish('details',
        'CPU study of the source meshes using material swatches and a parallel shadow map. Bevels, surface deposits and room lighting are omitted.',
        'Roofs follow the UCL Estates aerial and Environment Agency heights. The folds, vents, leaf carving and lantern bar spacing are interpreted.')
def travel():
    blank(1960,3,'From the Main Quad to the Cloisters',
          'Two passages connect the central doors of the screen wings to the existing galleries. Each route turns towards the Octagon.')
    x=LEFT
    view(1864,x,294,884,526)
    caption(x,842,884,1864,'North entrance from the court')
    view(1878,x+916,294,884,526)
    caption(x+916,842,884,1878,'South entrance from the court')
    rule(904)
    trio(946,[(1869,'Separate Octagon door, closed'),(1857,'North passage and handrails'),(1879,'View back to the Quad')],321)
    rule(1350)
    text(LEFT,1380,'Model section through the north entrance',33,'G')
    text(LEFT,1436,'Horizontal scale in metres. Vertical scale exaggerated three times. Levels are relative to the court.',22,'A',GREY)
    from cornice_passage import DECK, FOYER, R1, R2
    scale=66.5
    def X(y):return LEFT+int((y-2.0)*scale)+9
    def Y(z):return 1712-int(z*scale*3)
    yvals=[(2.34,.012),(3.57,.018),(6.395,FOYER),(R1,FOYER),(R2,DECK),(18.3,DECK)]
    line=[(X(y),Y(z))for y,z in yvals]
    draw.polygon(line+[(line[-1][0],1735),(line[0][0],1735)],'#D8E9DF')
    draw.line(line,fill=MINT,width=5)
    for y,z,t in [(3.57,.018,'Quad'),(6.395,FOYER,'Entry'),(R1,FOYER,'Lobby'),(R2,DECK,'Cloister')]:
        x=X(y)
        draw.line((x,1539,x,Y(z)),fill=LINE,width=2)
        draw.ellipse((x-6,Y(z)-6,x+6,Y(z)+6),fill=MINT)
        text(x-24,1503,t,21,'B',MINT)
        text(x-27,Y(z)+19,'+%.2f'%z,20,'B',DARK)
    for i in range(3,19):
        x=X(i)
        draw.line((x,1737,x,1746),fill=GREY,width=2)
        if i%2==0:text(x-8,1756,str(i),19,'A',GREY)
    stat=list(CHECK['walk'].values())[0]
    p=1261
    for j,(t,s) in enumerate((('Distance per route','%.2f m'%stat['metres']),
                 ('Frames checked per route',str(stat['frames'])),
                 ('Eye height over floor','%.3f–%.3f m'%tuple(stat['camera_above_floor'])),
                 ('Body probes','≥ 0.50 m clear'))):
        y=1516+68*j
        rule(y-14,p)
        text(p,y,t,23,'A',DARK,width=327)
        text(RIGHT,y,s,24,'B',MINT,True,width=237)
    finish('walk',
       'Local mesh checks include the doors, ramps, exhibition returns and adjoining rooms. The first 25 frames use an assumed court level of +0.012 m.',
       'The illustrated levels and interior ramps reconcile the model floors. This study gives no assurance about routes or accessibility on the actual site.')
def profiles():
    data=json.loads((R/'cornice_levels.json').read_text())
    field=data['combined']
    blank(1948,4,'Reading the roof from laser survey heights',
         'The model is sampled at the centres of 899 original one-metre surface cells. The lines show the median height in each strip.')
    for x,line,c,mode in [(LEFT,'Environment Agency DSM',DARK,0),(700,'Earlier geometry',RUST,1),(1218,'Revised geometry',MINT,2)]:
        rule(312,x,x+68,c,6)
        if mode==0:draw.ellipse((x+26,304,x+42,320),fill=c,outline=PAPER,width=2)
        text(x+91,301,line,25,'B',c)
    def graph(key,y):
        a=data[key]
        x0=LEFT+95;x1=RIGHT-29
        def X(x):return x0+round((x1-x0)*(x-7.5)/14)
        def Y(z):return y+56+round((15.6-z)*111)
        text(LEFT,y,key+' range',32,'G')
        text(RIGHT,y+5,'%s cells    /    heights above the court in metres'%a['statistics']['n'],23,'A',GREY,True)
        for tick in (12.5,13.,13.5,14.,14.5,15.,15.5):
            rule(Y(tick),x0-18,x1+18,'#CED4D0',2)
            text(x0-34,Y(tick)-8,'%.1f'%tick,19,'A',GREY,True)
        for v in a['profile']:
            x=X(v['bin']+.5)
            text(x+15,Y(12.5)+24,str(v['bin']+.5),18,'A',GREY,True)
        for idx,colour,w in [(1,RUST,5),(0,DARK,5),(2,MINT,7)]:
            pts=[(X(q['bin']+.5),Y(q['median'][idx]))for q in a['profile']]
            draw.line(pts,fill=colour,width=w,joint='curve')
            if idx==0:
                for x,u in pts:draw.ellipse((x-6,u-6,x+6,u+6),fill=PAPER,outline=DARK,width=3)
        text(x0-18,y+467,'Main Quad',20,'B',GREY)
        text(839,y+467,'Model Y coordinate (m)',20,'A',GREY)
        text(x1+18,y+467,'Garden side',20,'B',GREY,True)
    graph('North',376)
    rule(902)
    graph('South',935)
    rule(1465)
    x=LEFT
    text(x,1499,'Both roof ranges',34,'G')
    for j,head in [(x,'Error over all cells'),(590,'Earlier'),(792,'Revised')]:
        text(j,1566,head,23,'B',MINT)
    for i,(k,t) in enumerate([('mean_absolute_error','Mean absolute error'),('median_absolute_error','Median absolute error'),('rms','Root mean square error')]):
        y=1627+57*i
        rule(y-17,x,940)
        text(x,y,t,24)
        for j,v in enumerate(field[k]):text(590+j*202,y,'%.3f m'%v,24,'A'if j==0 else 'B',DARK if j==0 else MINT)
    x=1017
    text(x,1499,'What the cells resolve',34,'G')
    for j,line in enumerate(['The two high bands are separated by a lower valley.','The discrepancy is largest near the projecting cornice,','where the one-metre cells also sample the height drop.','The lanterns lie beyond these strips. Their model peaks',
       'differ by %.2f m in the north and %.2f m in the south.'%tuple(abs(data[k]['peak_in_2_5m_radius'][0]-data[k]['peak_in_2_5m_radius'][2])for k in ['North','South'])]):
        text(x,1566+j*42,line,24,'A',GREY,width=839)
    finish('profile',
       'Environment Agency, 2022 composite 1 m DSM and DTM. Contains OS data © Crown copyright and database right. Open Government Licence v3.0.',
       'Datum %.3f m ODN. The heights informed the reconstruction. These residuals describe agreement with the raster, not survey accuracy.'%data['vertical_datum_ODN'])

if __name__=='__main__':
    sys.path.insert(0,str(D/'architecture'))
    sys.path[1:1]=[str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
    for k in (evidence,details,travel,profiles):k()
