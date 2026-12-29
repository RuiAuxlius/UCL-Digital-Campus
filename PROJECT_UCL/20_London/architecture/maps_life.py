"""Small repeated fittings for the student, staff and postgraduate rooms."""
from maps_parts import *
def kit():
    with g.prototype('Maths | journal'):
        f=O
        for s in(-1,1):
            x=s*.096
            f.b('Pages',x,.0,.009,.193,.268,.013,'mpIvory')
            f.b('Cover',x,0,.003,.194,.269,.005,'mpBell')
            for j in range(16):
                f.b('Paragraph',x,.101-j*.012,.018,.14 if j%5 else .103,.002,.001,'mpSlate')
        f.b('Spine',0,0,.008,.014,.277,.017,'mpFelt')
        f.b('Figure',.097,-.031,.019,.119,.093,.005,'mpHague')
        f.b('Index',-.139,.119,.019,.059,.007,.005,'mpBell')
        f.b('Pencil',.194,.0,.026,.009,.171,.009,'mpHoney',r=.118)
    with g.prototype('Maths | backpack'):
        f=O
        f.b('Fabric',0,0,.238,.311,.186,.428,'mpOxford',.059)
        f.b('Pocket',0,-.108,.144,.276,.081,.191,'mpDusk',.03)
        f.b('Zip',0,-.153,.199,.229,.014,.011,'nIron')
        f.b('Pull',.096,-.163,.178,.013,.021,.044,METAL)
        f.b('Tab',0,-.099,.346,.099,.015,.048,'mpHoney')
        for s in(-1,1):
            f.path('Shoulder strap',[(s*.104,.073,.398),(s*.127,.192,.359),(s*.14,.207,.208),(s*.139,.087,.052)],.019,'mpBlack',7)
        f.path('Loop',[(-.064,.057,.434),(-.051,.061,.491),(.051,.061,.491),(.064,.057,.432)],.011,INK)
    with g.prototype('Maths | mug'):
        f=O
        f.col('Ceramic',0,0,.056,.044,.111,WHITE,14,.05)
        f.tor('Lip',0,0,.113,.046,.004,WHITE,16,5)
        f.col('Tea',0,0,.113,.043,.003,'nFossil',16)
        f.path('Handle',[(.044,0,.091),(.079,0,.083),(.086,0,.059),(.074,0,.031),(.042,0,.028)],.007,WHITE,6)
        f.col('Ring',0,0,.077,.049,.016,'mpOxford',16)
    with g.prototype('Maths | marked notebook'):
        f=O
        f.b('Book',0,0,.021,.221,.294,.036,'mpDusk',.003)
        f.b('Paper',-.004,-.001,.041,.206,.282,.008,'mpIvory')
        for j in range(9):
            f.b('Notes',-.016,.108-j*.016,.045,.122-j*.003,.003,.002,INK)
        f.b('Pen',.087,-.029,.052,.009,.136,.009,'mpBell',.001,r=.092)
        f.b('Cap',.081,.042,.052,.011,.039,.012,INK,r=.091)
    with g.prototype('Maths | pencil cup'):
        f=O
        f.col('Cup',0,0,.061,.047,.119,'mpRail',9)
        f.col('Lining',0,0,.12,.041,.009,INK,9)
        for k in range(9):
            a=k*tau/9;r=.061+.011*cos(a*3)
            f.rod('Pen',(.027*cos(a),.027*sin(a),.101),(r*cos(a),r*sin(a),.186+.021*sin(5*a)),.005,('mpHazel',GOLD,'mpOxford','mpBell')[k%4],5)
    with g.prototype('Maths | lounge chair'):
        f=O
        for i in(-1,1):
            for j in(-1,1):
                f.rod('Foot',(.296*i,.313*j,.009),(.251*i,.267*j,.321),.022,'mpHazel',8,.032)
        f.b('Shell',0,.0,.315,.777,.713,.138,'mpDusk',.043)
        f.b('Cushion',0,-.061,.422,.61,.552,.132,'mpDuck',.052)
        for i in(-1,1):f.b('Arm',.344*i,-.049,.507,.101,.624,.319,'mpDusk',.046)
        f.b('Back',0,.294,.683,.773,.169,.736,'mpDusk',.062)
        f.b('Back cushion',0,.211,.713,.633,.196,.538,'mpDuck',.064)
        for i in(-1,0,1):f.rod('Button',(.133*i,.113,.717),(.133*i,.101,.717),.018,INK)
    with g.prototype('Maths | pot plant'):
        f=O
        f.col('Planter',.0,.0,.195,.139,.387,'mpParchment',17,.179)
        f.tor('Rim',0,0,.387,.177,.012,'nCast',18,7)
        f.col('Compost',0,0,.393,.168,.019,'nEbon',17)
        for j in range(16):
            a=tau*j*.618;t=.167+.109*sin(j*2.384)
            p=f.at(a=a)
            h=.691+.312*cos(j*.917)
            p.rod('Stem',(0,0,.371),(t*.756,0,h),.005,'mpBottle',4)
            verts=[p.p(x,y,z)for x,y,z in ((t*.461,0,h-.114),(t+.021,-.058,h+.163),(t+.053,0,h+.231),(t+.023,.061,h+.153),(t+.184,.0,h+.251))]
            g.mesh('Broad leaf',verts,[(0,1,2),(0,2,3),(2,1,4),(2,4,3)],'tSage'if j%3 else'mpBottle')
    with g.prototype('Maths | water bottle'):
        f=O
        f.col('Bottle',0,0,.117,.041,.229,'mpBottle',12)
        f.col('Shoulder',0,0,.247,.041,.039,'mpBottle',12,.024)
        f.col('Cap',0,0,.275,.026,.022,INK,12)
        f.col('Label',0,0,.129,.042,.077,'mpIvory',12)
    with g.prototype('Maths | kettle'):
        f=O
        f.col('Base',0,0,.016,.111,.032,INK)
        f.col('Body',0,0,.129,.111,.201,'mpRail',18,.086)
        f.col('Lid',0,0,.239,.089,.036,INK,16,.071)
        f.rod('Spout',(-.077,.0,.121),(-.154,0,.241),.047,METAL,9,.027)
        f.path('Handle',[(.069,.0,.22),(.144,.0,.217),(.171,.0,.193),(.161,0,.077),(.092,.0,.053)],.013,INK)
def worktop(q,count=8,traditional=False):
    w=.596*count
    q.b('Plinth',0,-.249,.091,w-.131,.418,.177,'mpFelt')
    q.b('Base unit',0,-.276,.511,w,.541,.771,'mpHoney'if traditional else'mpSlate')
    q.b('Counter',0,-.319,.928,w+.097,.672,.065,'mpSmoke'if traditional else'mpCeramic',.008)
    q.b('Splashback',0,-.036,1.286,w+.024,.074,.693,'mpParchment')
    for j in range(count):
        x=(j+.5-count*.5)*.596
        q.b('Door',x,-.558,.517,.584,.046,.713,'mpHazel' if traditional else'mpIvory',.005)
        q.b('Handle',x,-.611,.784,.214,.056,.026,METAL)
        if j not in(1,2):
            q.b('Wall unit',x,-.182,2.066,.594,.347,.887,'mpBeech'if traditional else'mpFelt')
            q.b('Door',x,-.369,2.067,.583,.048,.863,'mpHoney'if traditional else'mpIvory',.006)
            q.b('Handle',x-.194,-.423,1.879,.024,.061,.193,METAL)
            if j%2==0:switch(q.at(x,-.072),0,1.216)
    q.b('Sink',-w*.5+1.139,-.343,.966,.862,.47,.025,METAL,.012)
    q.b('Sink bottom',-w*.5+1.139,-.341,.978,.736,.407,.011,'mpCharcoal',.005)
    x=-w*.5+1.139
    q.path('Tap',[(x,-.122,.957),(x,-.122,1.264),(x,-.156,1.31),(x,-.324,1.31),(x,-.339,1.224)],.021,METAL,8)
    q.ins('Maths | kettle',-w*.5+.359,-.352,.966,r=.177)
    for i in range(4):
        q.ins('Maths | mug',w*.5-.314-.231*(i%2),-.304-.193*(i//2),.964,r=.782*i)
    q.b('Coffee machine',.331,-.294,1.182,.492,.467,.427,INK,.021)
    q.b('Buttons',.33,-.532,1.297,.428,.023,.079,'mpSlate')
    for j in range(4):q.rod('Key',(.204+.087*j,-.529,1.296),(.204+.087*j,-.551,1.296),.017,WHITE,9)
    q.b('Ledge',.33,-.539,1.017,.437,.226,.046,METAL)
    q.ins('Maths | mug',.312,-.576,1.041)
    cove(q,0,-.298,1.589,w-.121,.074)
def photocopier(q):
    q.b('Main unit',0,-.313,.534,.681,.634,.994,'mpIvory',.026)
    q.b('Side cabinet',-.414,-.321,.447,.221,.556,.796,'mpFelt',.017)
    for j in range(3):
        q.b('Paper drawer',.051,-.633,.204+j*.219,.482,.044,.194,'mpWhite',.004)
        q.b('Finger pull',.051,-.661,.261+j*.219,.121,.027,.016,'mpFelt')
    q.b('Slot',-.034,-.59,.899,.513,.167,.161,INK)
    q.b('Scanner',0,-.302,1.091,.733,.653,.141,'mpFelt',.024)
    q.b('Lid',0,-.302,1.201,.664,.572,.098,'mpWhite',.014)
    q.b('Screen',.334,-.611,1.166,.284,.091,.211,INK,.016)
    q.b('LCD',.332,-.661,1.182,.217,.017,.137,'mpDisplay')
    q.txt('Print',.331,-.678,1.181,.054,NAVY)
def roundtable(q,r=.692,n=4):
    q.col('Table',0,0,.749,r,.061,'mpBeech',27)
    q.col('Post',0,0,.381,.071,.704,'mpRail',12)
    q.col('Disc',0,0,.023,r*.512,.044,'mpFelt',21)
    for k in range(n):
        a=k*tau/n
        taskchair(q,-sin(a)*(r+.218),cos(a)*(r+.218),a,'tInk' if k%2 else'tAqua',.881)
    q.ins('Maths | mug',.341,.191,.781,r=.467)
    q.ins('Maths | journal',-.023,-.076,.781,r=-.674)
def blinds(q,x,y,z,w,h,a=pi):
    p=q.at(x,y,a)
    p.b('Roller',0,0,z,w,.074,h,'mpParchment')
    q.at(x,y,a).b('Hem',0,-.021,z-.5*h,w+.034,.06,.049,'mpGrey')
def build():kit()
