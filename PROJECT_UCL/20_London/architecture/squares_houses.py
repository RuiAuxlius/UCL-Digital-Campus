"""Gordon and Woburn Square terraces. The entrance to 51 is open in this model."""
from squares_core import *
K='67 London squares / '
WEST=list(range(557825735,557825745))
EAST=[557814835,557814834,557814833,557814831,557814832,557814837,557814844,557814845,557814846,557814847,557814848,557814862]
WBE=[557814878,557814879,557814880,557814881,557814882,557814883,557814884,557814886,557814890]
WBW=list(range(802240711,802240716))
EXCLUDE=set(WEST+EAST+WBE+WBW)
N50=557814846;N51=557814847
H=(.556,4.896,9.224,13.132,16.849,20.827)
def axes(id):
    pts=path(id)
    if id in WEST or id in WBW:
        b=max(y for x,y in pts);line=sorted((x,y)for x,y in pts if b-.571<y<=b)
        return edge(line[-1],line[0])
    if id in EAST:line=sorted((x,y)for x,y in pts if 188.04<y<188.48)
    else:
        b=min(y for x,y in pts);line=sorted((x,y)for x,y in pts if b<=y<b+.361)
    return edge(line[0],line[-1])
def panel(f,x,y,z,w,h,paint='sqClaret',name='Door'):
    f.b(x,y,z+h/2,w,.066,h,paint,name)
    for s in(-1,1):
        for lo,hi in[(.082,.419),(.478,.924)]:
            f.b(x+w*.223*s,y-.047,z+h*(lo+hi)/2,w*.327,.037,h*(hi-lo),paint,'Raised mould')
            f.b(x+w*.223*s,y-.068,z+h*(lo+hi)/2,w*.266,.017,h*(hi-lo)-.072,paint,'Field')
    for hinge in(.241,1.747):f.c(x-w*.489,y-.071,z+hinge,.019,.153,'qsGold','Butt')
    f.bulb(x+w*.393,y-.132,z+.978,.053,'qsGold','Knob',9)
    f.b(x+0,y-.092,z+.782,.324,.042,.097,'qsGold','Letterbox')
def entrance(q,num,open=False,rounded=False):
    x=0
    if rounded:
        for i in range(17):
            a=pi*i/17;b=pi*(i+1)/17-.009
            q.section([(r*cos(v),2.442+r*sin(v))for r,v in ((.747,a),(.886,a),(.886,b),(.747,b))],
                      -.243,-.054,'sqOchre','Gauged header')
        q.rod((0,-.071,2.358),(0,-.154,2.358),.742,'qsSteel','Fanlight',20)
        for i in range(7):
            a=i*pi/7;q.rod((0,-.163,2.361),(.698*cos(a),-.174,2.361+.698*sin(a)),.018,'qsWhite','Fanlight',6)
    else:
        q.b(0,.081 if open else -.077,2.819,1.238,.037,.774,'clearPane' if open else 'qsSteel','Transom')
        for k in (-1,1):q.b(.457*k,-.132,2.838,.067,.101,.786,'qsLight','Mullion')
        q.b(0,-.131,3.237,1.577,.218,.132,'qsLight','Lintel')
    for k in (-1,1):
        q.b(.569*k,-.117,1.199,.195,.313,2.464,'qsWhite','Jamb')
        q.b(.637*k,-.197,1.196,.073,.262,2.414,'qsLime','Rebate')
        q.b(.73*k,-.177,1.657,.108,.241,3.367 if not rounded else 2.534,'qsLight','Surround')
    q.b(0,-.121,2.444,1.482,.279,.143,'qsLight','Lintel')
    t=q.sub(-.475,-.021,0,1.536 if open else 0.)
    panel(t,.477,-.085,.017,.943,2.373,'sqClaret' if num in(20,22,36,43,50,51)else 'qsNavy')
    q.b(0,-.096,-.012,1.367,.341,.059,'qsSand','Sill')
    if not open:q.b(0,-.085,1.774,1.357,.037,2.72,'qsInk','Reveal')
    q.text(str(num),.937,-.214,1.786,.161,'qsInk')
    q.b(.961,-.119,1.42,.208,.099,.237,'qsSteel','Call plate')
    q.bulb(.956,-.196,1.444,.028,'qsWhite','Push',7)
def sash(q,clear=False,lit=False,side=False):
    white='qsWhite'
    q.b(0,.032,1.159,1.273,.023,2.307,'clearPane'if clear else ('qsKhaki'if lit else 'qsSteel'),'Recessed glazing')
    for k in (-1,1):
        q.b(.637*k,.033,1.176,.068,.158,2.372,white,'Sash jamb')
        q.b(.611*k,-.067,1.731,.054,.073,1.112,'qsLight','Upper sash')
        if not side:
            q.b(.212*k,-.031,1.154,.024,.042,2.327,white,'Astragal')
    for j in range(7):
        q.b(0,-.067 if j>=3 else -.023,.011+j*.384,1.296,.117 if j%3==0 else .035,.062 if j%3==0 else .022,white,'Meeting rail')
    q.b(0,-.019,.006,1.581,.322,.102,white,'Drip')
def proto():
    for j in range(4):
        with g.prototype('SQ | sash '+str(j)):
            sash(Frame(),j in(2,3),j==1,j==3)
    q=Frame()
    with g.prototype('SQ | railing'):
        q.b(0,.0,.072,1.533,.199,.133,'qsSand','Kerb')
        for i in range(10):
            x=(i-4.5)*.1533
            q.c(x,0,.729,.013,1.253,'qsInk','Pale',6)
            q.c(x,0,1.389,.032,.149,'qsInk','Spear',6,.003)
            q.c(x,.0,1.274,.026,.049,'qsInk','Collar',6)
        for h in(.177,1.218):q.b(0,0,h,1.534,.033,.038,'qsInk','Rail')
        q.c(.762,.0,.734,.029,1.423,'qsInk','Standard',7)
        q.bulb(.762,.0,1.512,.067,'qsInk','Pineapple',8)
    for j in range(2):
        with g.prototype('SQ | balcony %d'%j):
            m='qsLight' if j else 'qsInk'
            for z in(.164,1.074):q.b(0,0,z,1.81,.159 if j else .067,.124 if j else .064,m,'Handrail')
            for i in range(8 if j else 12):
                x=(i+.5)*1.81/(8 if j else 12)-.905
                if j:
                    for z,Z,r,R in[(.184,.291,.092,.079),(.291,.553,.049,.088),(.553,.687,.088,.056),(.687,.913,.052,.043),(.913,.997,.052,.093)]:
                        q.c(x,0,(z+Z)/2,r,Z-z,m,'Baluster',7,R)
                else:
                    q.c(x,0,.572,.014,.919,m,'Cast iron',6)
                    for h in(.278,.884):q.c(x,0,h,.024,.066,m,'Ferrule',6)
                    q.rod((x,0,.316),(x+.067,-.006,.593),.011,m,'Scroll',5)
                    q.rod((x+.067,-.006,.593),(x,0,.847),.011,m,'Scroll',5)
            q.b(.9,0,.588,.212 if j else .046,.198 if j else .046,.991,m,'Pier')
    with g.prototype('SQ | shade'):
        for j in range(11):q.b(0.,0.,.071*j,1.246,.027,.061,'qsWarm','Venetian')
    with g.prototype('SQ | chimney'):
        q.b(0,0,.782,.661,1.861,1.751,'sqSoot','Party stack')
        q.b(0,0,1.642,.811,2.049,.217,'qsSand','Cap')
        for j in range(4):
            q.c(0,j*.414-.61,1.974,.133,.517,'qsRust','Pot',9,.112)
            q.c(0,j*.414-.61,2.234,.137,.061,'qsOxide','Lip',9)
            q.c(0,j*.414-.61,2.267,.093,.009,'qsInk','Flue',9)
def forecourt(f,w,door):
    # Three risers to the 51 threshold, with a short bridge across the area.
    f.b(w/2,-1.763,.041,w,3.28,.097,'sqSlate','Grating')
    f.b(door,-1.203,.237,2.021,3.121,.638,'qsSand','Bridge')
    for i in range(3):
        h=.556-i*.159
        f.b(door,-2.832-i*.326,h-.316,1.975,.332,.632,'qsSand','Stone steps')
        f.b(door,-2.984-i*.326,h-.036,2.017,.082,.074,'qsWarm','Nosing')
    for s in(-1,1):
        x=door+s*1.041
        if x<.042 or x>w-.041:continue
        for y in(-.86,-2.386):
            f.place('SQ | railing',x,y,.509,pi/2)
        a,b=(0,x) if s<0 else (x,w)
        n=max(1,round((b-a)/1.533))
        for j in range(n):f.place('SQ | railing',a+(b-a)*(j+.5)/n,-3.261,.092,0,((b-a)/1.533/n,1.,1.))
        f.c(x,-3.173,.829,.035,1.508,'qsInk','Gatepost',7)
        f.bulb(x,-3.173,1.655,.073,'qsInk','Pineapple',8)
    paving(f,0.,w,-5.622,-3.553,'qsSoft',.981,.081)
def place_label(f,x,caption):
    w=max(.382,min(.729,.019*len(caption)))
    f.b(x,-.193,1.688,w,.054,.319,'qsNavy','Department')
    f.text('UCL',x-.279*w,-.232,1.759,.091,'qsLight')
    f.text(caption,x,-.232,1.631,min(.067,w*1.412/len(caption)),'qsWhite')
def terrace(f,w,num,which,live=False):
    # x runs along the frontage as seen from the pavement. Columns are inset
    # at the two communicating houses, otherwise backed by their mapped volumes.
    wb=which.startswith('wob');west=which=='west';cub=which=='cubitt'
    d=w/(2 if wb else 3);n=round(w/d)
    m='qsStucco' if west else ('sqStock' if wb or cub else 'sqSoot')
    larger=west and num in(16,17,20,21,24,25) or which=='gordon' and num in(47,50,53)
    levels=H if which=='gordon' else (.556,4.751,8.879,12.913,17.126)if wb else(.556,5.197,9.935,14.038,18.785)
    left=not west or num<=20
    door=d*(.5 if left else n-.5)
    forecourt(f,w,door)
    if not wb:
        for j in range(12 if larger or cub and num!=46 else 1):
            nstr=12 if larger or cub and num!=46 else 1
            Z=levels[1]/nstr
            if not live:f.b(w*.5,-.014,Z*(j+.5),w,.078,Z-.014,'qsWhite' if num%3 else'qsLight','Rustication')
    entrance(f.sub(door,0,.556),num,live and num==51,wb)
    if live:f.b(w/2,.058,.147,w,.177,.844,'qsStucco','Plinth')
    for story,(lo,hi) in enumerate(zip(levels,levels[1:])):
        h=(hi-lo)*(.719 if story==1 else .61 if story<3 else .534)
        z=lo+(.337 if story==1 else .931 if story==0 else .871)
        u=min(1.488,d*.594);u=1.378 if live else u
        if live and story<2:
            # Genuine openings through the front wall. No opaque backing.
            bands=[]
            for j in range(n):
                x=d*(j+.5);isdoor=not story and abs(x-door)<.15
                bands.append((x-.66 if isdoor else x-u/2,x+.66 if isdoor else x+u/2,lo if isdoor else z,lo+3.246 if isdoor else z+h))
            runs=12 if not story and larger else 1
            for j in range(runs):
                z0=lo+(hi-lo)*j/runs;z1=lo+(hi-lo)*(j+1)/runs
                right=0.
                for a,b,p,P in bands:
                    for x,X,k,K0 in[(right,a,z0,z1),(a,b,z0,min(z1,p)),(a,b,max(z0,P),z1)]:
                        if X>x and K0>k+.005:
                            block(f,x,X,.004,.339,k,K0,m if story else 'qsWhite','Front wall')
                            if not story and larger:block(f,x,X,-.052,.017,k,K0-.008,'qsWhite','Rustication')
                    right=b
                block(f,right,w,.004,.339,z0,z1,m if story else 'qsWhite','Front wall')
        for j in range(n):
            x=d*(j+.5)
            if not story and abs(x-door)<.191:continue
            actual=live and story<2
            y=.16 if actual else -.113
            idx=3 if actual and not story else 2 if actual else int((story+num*2+j)%9==1)
            f.place('SQ | sash '+str(idx),x,y,z,0,(u/1.267,1.,h/2.307))
            if not actual and (num+j*3+story*2)%5==0:
                f.place('SQ | shade',x,-.224,z+h*.641,scale=(u/1.267,1.,h*.418))
            if not wb and story:
                for k in (-1,1):
                    f.b(x+k*(u*.5+.081),-.049,z+h*.5,.154,.212,h+.202,'qsWhite','Architrave')
                for v in (z-.047,z+h+.069):
                    f.b(x,-.097,v,u+.332,.196,.144,'qsWhite','Architrave')
                if story==1 or story==2 and larger:
                    f.b(x,-.143,z+h+.212,u+.465,.372,.129,'qsLight','Entablature')
                if larger and story==1:
                    f.section([(x-u*.64,z+h+.293),(x,z+h+.732),(x+u*.64,z+h+.293)],-.278,.017,'qsLight','Pediment')
                    f.section([(x-u*.477,z+h+.338),(x,z+h+.639),(x+u*.477,z+h+.338)],-.313,-.27,'qsStucco','Tympanum')
            elif wb:f.b(x,-.093,z+h+.164,u+.234,.201,.202,'sqOchre','Flat arch')
            if actual:
                f.b(x,.353,z-.047,u+.287,.358,.084,'qsLight','Window board')
                for s in(-1,1):f.b(x+(u*.5+.019)*s,.327,z+h/2,.072,.123,h+.112,'qsWhite','Inner architrave')
        if story:
            if larger or cub and num in(36,38,43,45):
                for x in(.141,w-.141):
                    for l in range(11):
                        f.b(x,-.073,lo+(hi-lo)*(l+.5)/11,.291 if l%2 else .396,.197,(hi-lo)/11-.015,'qsLight','Quoin')
            if story==1 or story==len(levels)-2 or (story==3 and cub):
                f.b(w*.5,-.055,lo+.026,w,.277,.178,'qsWhite','String course')
    balcony=levels[1]+.067
    f.b(w*.5,-.412,balcony-.092,w,1.081,.188,'qsLight','Balcony')
    for i in range(4):
        f.place('SQ | balcony '+str(int(larger and not west)),w*(i+.5)/4,-.911,balcony,scale=(w/7.24,1.,1.))
        x=(i+.5)*w/4
        f.b(x,-.294,balcony-.279,.186,.816,.254,'qsLime','Bracket')
        f.bar((x,.0,balcony-.732),(x,-.703,balcony-.231),.171,.191,'qsWhite','Scroll')
    if not which.startswith('wob') and not west and num in(47,49,52):
        for k in(-1,1):
            p=door+k*1.056
            f.c(p,-2.175,2.621,.161,4.143,'qsWhite','Doric shaft',14,.133)
            for h in(.68,4.597):f.c(p,-2.175,h,.224,.181,'qsWhite','Cap',10)
        f.b(door,-1.362,4.704,2.832,2.76,.429,'qsLight','Portico')
        f.place('SQ | balcony 1',door,-2.603,4.861,scale=(1.536,1.,.862))
        for k in(-1,1):f.place('SQ | balcony 1',door+k*1.313,-1.687,4.861,pi/2)
    if cub and num in(36,38,43,45):
        for i in range(4):
            x=.167+(w-.334)*i/3
            f.b(x,-.182,9.682,.291,.346,8.919,'qsWhite','Pilaster')
            for z in(5.364,13.866):f.b(x,-.219,z,.466,.433,.233,'qsWhite','Capital')
    top=levels[-1]
    f.b(w*.5,-.117,top-.437,w,.521,.344,'qsWhite','Cornice')
    f.b(w*.5,-.121,top-.217,w,.684,.131,'qsLight','Drip')
    for j in range(12):
        f.b((j+.5)*w/12,-.141,top-.692,.18,.392,.243,'qsLime','Bracket')
    f.c(w-.127,-.243,top*.493,.049,top*.992,'qsLead','Downpipe',8)
    f.place('SQ | chimney',w-.394,3.696,top)
    if num==51 and which=='gordon':
        f.rod((4.913,-.011,3.37),(4.913,-.079,3.37),.291,'qsBlue','Blue plaque',30)
        for k,name in enumerate(('BLOOMSBURY','GROUP','lived here')):
            f.text(name,4.913,-.087,3.458-k*.074,.059,'qsWhite')
        place_label(f,door+1.185,'Institute of the Americas')
    if num==50 and which=='gordon':
        f.rod((2.652,-.072,3.384),(2.652,-.147,3.384),.278,'qsInk','Historical plaque',24)
    if num==46 and cub:f.rod((4.712,-.081,3.353),(4.712,-.148,3.353),.291,'qsBlue','Blue plaque',24)
    name={16:'SELCS',17:'SELCS',18:'SELCS',19:'Philosophy',20:'History of Art',21:'History of Art',22:'STS',24:'History',25:'History'}.get(num)if west else {25:'Psychology and Human Development',27:'Thomas Coram Research Unit'}.get(num)if which=='wob-west'else ''
    if name:place_label(f,door+1.14*(1 if left else -1),name)
def build():
    proto()
    for i in WEST+EAST+WBE+WBW:
        f,w=axes(i);live=i in (N50,N51)
        if i in WEST:num=25-WEST.index(i);which='west';n=1
        elif i in EAST:
            j=EAST.index(i);num=(36,37,38,39,43,47,48,49,50,51,52,53)[j]
            which='cubitt'if j<5 else'gordon';n=4 if j in(3,4)else 1
        elif i in WBE:num=18-WBE.index(i);which='wob-east';n=1
        else:num=24+WBW.index(i);which='wob-west';n=1
        g.group(K+('Woburn Square'if i in WBE+WBW else'Gordon Square')+' / '+str(num)+('–'+str(num+n-1)if n>1 else ''))
        h=H[-1]if which=='gordon'else 17.126 if i in WBE+WBW else 18.785
        pg=shape(i)
        if i in (557814845,557814848):
            pg=pg.intersection(Polygon([f.p(x,y)[:2]for x,y in[(-.172,.013),(w+.172,.013),(w+.172,21.),(-.172,21.)]]))
        main=pg.intersection(Polygon([f.p(x,y)[:2]for x,y in[(-.42,-.072),(w+.42,-.072),(w+.42,12.548),(-.42,12.548)]]))
        rear=pg.difference(main)
        mat='qsStucco' if i in WEST else 'sqStock'if which!='gordon'else 'sqSoot'
        surface(main,H[2]-.223 if live else -.313,h,mat,'House')
        surface(main,h-.009,h+.118,'qsLead','Roof')
        if not rear.is_empty:
            r=10.651 if i in(557814831,557814832)else h-.927
            surface(rear,H[2]-.223 if live else -.262,r,mat,'Rear addition')
            surface(rear,r-.014,r+.143,'qsLead','Flat roof')
        for k in range(n):terrace(f.sub(k*w/n),w/n,num+k,which,live)
        if i in (557814878,557814835,802240715):
            side=1 if i==802240715 else -1
            q=f.sub(w if side==1 else 0,6.131,0,side*pi/2)
            q.b(0,-.127,.423,12.633,.333,.869,'qsStucco','Skirt')
            q.b(0,-.089,4.913,12.633,.241,.312,'qsLight','String')
            for j in range(4):
                for v in (-1,0,1):
                    q.place('SQ | sash '+str(int((v+j)%7==0)),v*3.61,-.263,1.348+3.966*j)
            q.b(0,-.119,h-.42,12.791,.561,.263,'qsLight','Cornice')
        if i==557814862:
            q=f.sub(w,6.073,0,pi/2)
            for j in range(5):
                for v in(-1,0,1):q.place('SQ | sash 0',v*3.385,-.135,H[j]+.919,scale=(1,.941,.836))

