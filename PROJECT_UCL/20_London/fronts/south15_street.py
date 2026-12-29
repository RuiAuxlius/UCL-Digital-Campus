"""Small structures in the 2020 Gower Street photograph. Local D points out."""
from south15_parts import *
def trolley():
    # Re-park the trolley at the return so that it never occupies the route
    # or the 90-degree sweep of the historic doors.
    grp('12 | Delivery trolley against south return')
    R((.712,.165,.13),(.712,.607,.13),.014,'greyiron','Main spindle',14)
    for side in (-1,1):
        d=.386+.182*side
        f=d+.031*side
        escutcheon(.712,d-.024,.13,.092,.048,'drain','Rubber tyre',28)
        escutcheon(.712,d-.018,.13,.092,.036,'black','Rubber tread',28)
        for t in (-1,1):
            escutcheon(.712,d+t*.025,.13,.062,t*.004,'greyiron','Right angle rim',20)
            escutcheon(.712,d+t*.029,.13,.051,t*.003,'zinc','Pressed hub',20)
            escutcheon(.712,d+t*.032,.13,.019,t*.005,'iron','Bearing',13)
            escutcheon(.712,d+t*.037,.13,.011,t*.004,'alum','Nut',6)
            for a in range(6):
                p=tau*a/6
                escutcheon(.712+.034*cos(p),d+t*.032,.13+.034*sin(p),.009,t*.002,'iron','Recess',7)
        # Painted angle and two folding parallelograms.
        d-=.039*side
        parts=[((.712,.13),(.946,.13)),((.938,.132),(.902,.908)),((.902,.908),(.648,1.046)),
               ((.712,.13),(.632,.357)),((.632,.357),(.917,.849)),((.65,.478),(.914,.478))]
        for j,(a,b) in enumerate(parts):
            R((a[0],d,a[1]),(b[0],d,b[1]),.013 if j<3 else .009,'alum'if j!=5 else'brass','Tube',10)
            V(a[0],d,a[1],.015,'zinc','Socket',8,4)
        R((.947,d,.054),(.94,d,.169),.013,'iron','Foot',9)
        R((.948,d,.038),(.948,d,.061),.017,'drain','Ferrule',9)
        for z,w in [(.088,.207),(.189,.191),(.733,.26),(.786,.282)]:
            R((.943-w,d,z),(.933,d,z),.007,'brass','Folding rail')
            R((.943-w,d,z),(.923-w,d,z-.032),.007,'antique','Drop')
        for x,z in ((.632,.357),(.904,.895),(.939,.136)):
            escutcheon(x,d-.022,z,.02,.044,'greyiron','Pivot',11)
            escutcheon(x,d-.024,z,.009,.049,'alum','Bolt',6)
    R((.648,.241,1.046),(.648,.533,1.046),.014,'zinc','Handle',14)
    R((.648,.269,1.046),(.648,.505,1.046),.019,'iron','Grip',20)
    for x,z in [(.94,.125),(.908,.738),(.663,.788),(.744,.086)]:
        R((x,.243,z),(x,.529,z),.009,'antique','Tie',9)
    for j in range(6):
        d=.261+j*.05
        R((.736,d,.093),(.935,d,.093),.006,'brass','Rack',7)
    B(.887,.386,.231,.078,.289,.008,'brass','Toe fold',.002)

def curb():
    grp('13 | Threshold • aged Portland')
    # Slightly raised, irregular damp margins at the joints in the Yorkstone.
    rng=random.Random(204)
    for x,d,w,r in ((1.018,.384,.151,.192),(.904,1.554,.084,.225),(-.972,.337,.057,.18),
                    (-.81,1.184,.048,.145),(.012,1.305,.048,.023)):
        edge=[]
        for i in range(18):
            t=tau*i/18;v=rng.uniform(.777,1.142)
            edge.append((x+w*v*cos(t),-d+r*v*sin(t)))
        g.prism('Damp paving',edge,.032,.03876,'sg15wet',.0003)
    # Low growth around a few joints, cut into individual blades.
    for x,d in ((.042,1.209),(-.594,1.222),(.996,.280),(-.771,.763),(.434,1.219)):
        for i in range(rng.randrange(4,9)):
            u=x+rng.uniform(-.026,.018);y=d+rng.uniform(-.011,.022)
            R((u,y,.038),(u+rng.uniform(-.043,.034),y+rng.uniform(-.021,.021),rng.uniform(.043,.079)),
              .0031,'moss' if i%3 else'olive','Fringe',5,.00064)
    # Darker water lines originate at the lead flashing above the stone band.
    for centre in (-.973,-.319,.411,.783,1.077):
        for i in range(9):
            u=centre+rng.uniform(-.082,.072)
            w=rng.uniform(.002,.011);h=rng.uniform(.019,.079)
            solid([(u-w,4.543),(u+w,4.543),(u+w*.41,4.529),(u-.005,4.54-h)],
                  .2095,.2163,rng.choice(('flint','mud','drip')),'Rain shadow')
    # Small curved protection washers on the historic earthing strip.
    for z in (.384,1.059,1.921,2.971):
        escutcheon(1.683,.116,z,.035,.009,'bronze','Mount',12)
        escutcheon(1.661,.126,z,.007,.006,'iron','Screw',8)
        escutcheon(1.705,.126,z,.007,.006,'iron','Screw',8)
def build():
    trolley()
    curb()
