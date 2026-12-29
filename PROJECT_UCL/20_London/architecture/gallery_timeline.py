"""Two Centuries Here. Exhibition case and wall programme inspired by UCL200.
Original non-facsimile images/graphics assembled as meshes in the case recesses.
"""
from gallery_common import *
ZONE='62 Wilkins / 03 Octagon / '
def portico(p,w,h):
    q=p
    q.b('Drawing',0,0,0,w,.023,h,'glPaper')
    a=q.at(0,-.023,z=-.287*h)
    for j in range(4):a.b('Steps',0,-.003*j,h*(.016*j-.037),w*(.87-.015*j),.023,.008*h,'glWalnut')
    a.b('Wall',0,-.009,.162*h,.837*w,.012,.331*h,'glFawn')
    for side in(-1,1):
        for j in range(6):
            for y in (.092,.224):
                a.b('Ink',(.174+.042*j)*side*w,-.022,h*y,.022*w,.012,.086*h,'glGrey')
    for j in range(10):
        x=(j-4.5)*w*.032
        a.b('Shaft',x,-.036,.199*h,w*.014,.014,.327*h,'glInk')
        a.b('Capital',x,-.038,.368*h,w*.024,.014,.023*h,'glStone')
    a.rod('Drum',(0,-.027,.469*h),(0,-.041,.469*h),h*.162,'glStone',24)
    a.b('Entablature',0,-.043,.393*h,.325*w,.023,.039*h,'glWalnut')
    a.shape('Pediment',[(-.168*w,.413*h),(0,.516*h),(.168*w,.413*h)],-.067,-.044,'glInk')
    a.shape('Tympanum',[(-.126*w,.421*h),(0,.49*h),(.126*w,.421*h)],-.076,-.069,'glFawn')
    q.b('Title',0,-.019,-.391*h,.484*w,.013,.014*h,'glWalnut')
def folio(q,w,h,seed):
    rng=Random(seed+47)
    for s in(-1,1):
        x=s*w*.249
        q.b('Cover',x,.02,.0,w*.498,.082,h,'glWalnut',.003)
        q.b('Page',x,-.038,0,w*.465,.041,.948*h,'glParchment')
        for j in range(15):
            a=rng.uniform(.312,.413)*w
            q.b('Catalogue line',x,-.062,(j-7.5)*h*.044,a,.004,h*.008,'glInk')
        q.b('Title',x,-.066,h*.387,w*.3,.004,h*.021,'glInk')
    q.b('Spine',0,-.035,0,.012,.017,h*.972,'glBone')
def pottery(p,k):
    r=(.117,.096,.153,.114)[k%4];z=(.224,.416,.337,.294)[k%4]
    c=('glMaple','glLake','glAsh','glStone')[k%4]
    for a,b,d,e in ((.0,.067,.56,.61),(.067,.462,.61,1.12),(.462,.788,1.12,.933),(.788,.912,.933,.371),(.912,.991,.371,.45)):
        p.col('Vessel',0,0,z*(a+b)/2,r*d,z*(b-a),c,16,r*e)
    for h,d in ((.22,.82),(.67,1.013),(.732,.987),(.977,.44)):ring(p,0,0,z*h,r*d,.007,'glGilt' if k%2 else 'glInk',16)
    p.col('Lip',0,0,z,.366*r,.009,'glInk',16)
def volume(p,seed):
    R=Random(seed)
    x=-.382
    for j in range(9):
        h=R.uniform(.214,.328);w=R.uniform(.052,.078)
        p.b('Book',x,0,h*.5,w,.177,h,R.choice(old.BOOK),.004)
        p.b('Title',x,-.091,h*.77,w*.788,.007,.028,'glGilt')
        p.b('Mark',x,-.091,.063,w*.589,.008,.046,'glParchment')
        x+=w+.004
def cases(f,k):
    names=('The university','Objects and ideas','Collections','A teaching museum','Two centuries')
    f.b('Showcase',0,-.161,1.439,4.707,.091,2.328,'glAubergine',.012)
    f.b('Plinth',0,-.407,.406,4.72,.594,.257,'glCoffin',.008)
    f.b('Glass',0,-.758,1.588,4.548,.011,1.863,'clearPane')
    for i in(-1,1):f.b('Upright',i*2.327,-.436,1.528,.092,.654,2.138,'glGalvanized')
    for z in(.476,1.451,2.493):
        f.b('Aluminium shelf',0,-.452,z,4.562,.664,.09,'glCoffin',.009)
        f.b('Satin light',0,-.731,z-.049,4.457,.013,.016,'glStrip')
    f.b('Violet',0,-.654,.251,4.636,.077,.042,'glLavender')
    f.b('Fascia',0,-.413,2.626,4.713,.586,.205,'glGalvanized',.009)
    for i in range(7):
        t=f.at((i-3)*.611,-.551,z=.566)
        v=(k*7+i)%5
        if v==0:volume(t,k*11+i)
        elif v==1:folio(t.at(z=.231),.394,.382,i)
        else:pottery(t,v)
        p=f.at((i-3)*.612,-.79,z=.632)
        p.b('Caption board',0,0,0,.603,.073,.197,'glPaper')
        for j in range(4):p.b('Text',-.014,-.044,.046-j*.025,.316+(j%3)*.048,.009,.011,'glGrey')
    for j in range(3):
        t=f.at((j-1)*1.434,-.397,z=1.997)
        t.b('Black reveal',0,.03,0,1.374,.044,.827,'glInk')
        if j==1:
            if k%2:folio(t.at(0,-.087),.828,.582,k)
            else:portico(t.at(0,-.098),1.103,.596)
        else:
            for i in range(3):
                p=t.at((i-1)*.337,-.092,z=-.356)
                pottery(p,k+j+i)
                p.b('Plinth',0,0,-.048,.318,.283,.078,'glBone')
                p.b('Tag',0,-.141,-.009,.099,.019,.042,'glPaper')
    f.b('Headline',-1.261,-.17,3.267,2.156,.069,.902,'glUCL')
    f.txt(names[k],-1.284,-.218,3.442,.179)
    f.txt('TWO CENTURIES HERE',-1.321,-.214,3.128,.118,'glParchment')
    portico(f.at(1.033,-.19,z=3.262),2.277,.892)
    f.light('Octagon | footlight',0,-.783,.286,11.,3.96,.219,(0,-1.266,0),(.531,.167,1.))
    f.light('Octagon | archival case',0,-1.279,2.381,23.,3.617,.386,(0,-.374,1.257),(.987,.883,.751))
    f.light('Octagon | colour grazing',0,-.994,3.357,15.,3.123,.281,(0,-1.083,4.363),(.596,.203,1.))
def octagon():
    g.group(ZONE+'Exhibition')
    r=6.087;w=2*r*(sqrt(2)-1)
    number=0
    for i in range(8):
        a=i*pi/4;f=Room(-r*sin(a),Y+r*cos(a),a,G)
        if i%2==0 and i!=4:
            old.sidewall(angle(f),w+.137,G,5.224,3.303,G+3.794,'glAubergine')
            old.arch(angle(f),1.627,G+2.391,G,.157,'glBone',.144,.142,26,rise=1.399)
            f.b('Edge',0,-.083,4.165,4.927,.114,.281,'glAubergine')
        else:
            f.b('Plum wall',0,0,2.239,w+.149,.259,4.549,'glAubergine')
            cases(f,number);number+=1
    g.group(ZONE+'Columns and cove')
    for i in range(4):
        a=i*T+pi/4
        p=Room(3.606*cos(a),Y+3.606*sin(a),a,G)
        old.column(p.x,p.y,G,F-.245,.191,'glRelief')
        p.col('Shaft base',0,0,.08,.294,.169,'glBone',24)
        p.col('Collar',0,0,.214,.245,.074,'glRelief',24)
        p.b('Column lining',0,0,4.272,.642,.684,.126,'glLatex')
        p.light('Octagon | skylight',-.996,0,4.263,72.,2.898,2.142,c=(1.,.92,.858))
    for r,z in ((1.891,5.115),(2.084,5.147),(3.462,5.114)):ring(O,0,Y,z,r,.062,'glLatex',64)
    for x in(-2.566,2.566):
        O.b('Coffer',x,Y,5.047,.452,10.849,.215,'glCove')
    for y in(Y-2.564,Y+2.564):O.b('Coffer',0,y,5.047,10.847,.448,.211,'glCove')
    for i in range(18):
        O.b('Ashlar joint',(i-8.5)*.713,Y,G+.002,.006,8.449,.004,'glStone')
        O.b('Ashlar joint',0,Y+(i-8.5)*.713,G+.002,8.437,.006,.004,'glStone')
def views():
    O.cam(700,'Octagon · Two Centuries Here',(0,10.663,G+1.617),(0,19.689,G+1.967),20.071)
    O.cam(701,'Octagon · through the oculus',(.648,14.178,1.771),(-.103,15.649,6.886),15.972)
    O.cam(702,'Octagon · archive cases',(-4.758,15.454,G+1.614),(-2.397,20.963,G+1.487),23.758)
