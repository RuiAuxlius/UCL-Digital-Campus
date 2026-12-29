"""Marshgate west circulation and the first floor Lecture Theatre.
Use the published Level 1 scale bar, not the 2018 concept ground-floor label.
Tier profile, chair type and installed capacity are illustrative.
"""
from mg import *
from mg_public import exhibit
TAG='47 Marshgate / '
def arcade():
    g.group(TAG+'01 First floor • west route')
    q=floor(1)
    v=q.at(32.162,31.498,DEG-T)
    screenwall(v.at(-2.491,10.332,T),21.192,4.673,.0,'uBirch',1.381,False)
    for i in range(5):
        p=v.at(-2.416,2.066+4.131*i,T)
        if i in(0,2,3,4):
            exhibit(p.at(0,-.121,z=1.768),2.874,1.896,12+i)
        else:notice(p.at(0,-.129),'First Floor Galleries',3.036,177,'uDarkBlue')
        p.light('MG | gallery wall',0,-1.386,3.376,42.,2.474,.693,(0,-.154,1.55))
        a=v.at(1.069,2.076+4.107*i)
        boarding(a,6.814,4.123,4.322)
        pendant(a,5.422,4.146,.283)
        a.light('MG | west study connector',0,-.04,3.845,131.,5.885,3.756)
        if not i:continue
        a.b('Seat',1.874,.173,.391,.718,2.691,.162,M,.017)
        for s in(-1,1):a.b('Foot',1.843,.173+s*1.074,.19,.518,.147,.362,J)
    p=q.at(31.335,36.933)
    p.poly('West learning room',[(-13.,-2.737),(-2.412,-6.817),(4.413,10.813),(-6.621,14.749)],0,4.362,'uMilk')
    a=q.at(37.901,53.46)
    a.txt('Lecture Theatre',.0,-.127,2.937,.47,I,.005)
    plate(a.at(3.715,-.123),'Level 1',1.113,.136)
    a.light('MG | lecture sign',4.721,-1.155,3.837,79.,3.396,1.956,(4.168,0,1.886))
def chair():
    with g.prototype('MG | theatre chair'):
        for s in(-1,1):
            O.b('Shoe',s*.221,.0,.069,.094,.396,.089,B,.006)
            O.b('Support',s*.221,.0,.249,.044,.091,.404,B,.006)
        O.b('Seat',0,.0,.469,.488,.487,.119,'uBaltic',.031)
        O.b('Head',0,.198,.751,.491,.134,.47,'uBaltic',.033)
        O.b('Back',0,.251,.739,.485,.059,.426,'uMalt',.024)
        O.b('Arm',-.263,-.038,.613,.066,.456,.056,B,.013)
def lecture():
    g.group(TAG+'02 Lecture Theatre')
    f=floor(1).at(37.901,53.46)
    chair()
    ht=K[2]-K[1]-.37
    f.wall(-7.528,7.527,.0,0,ht,'uMilk',[(5.998,1.873,2.551)])
    door(f.at(5.998,0),1.873,2.551,True,False,'uWarm',False)
    f.b('Lining',-1.243,.117,ht/2,12.294,.11,ht,'uSteel')
    f.b('Wall',.0,14.631,ht/2,15.133,.224,ht,'uMilk')
    for s in(-1,1):
        f.b('Flank',7.449*s,7.272,ht/2,.172,14.655,ht,'uBirch')
        for i in range(141):
            f.b('Absorber',7.329*s,.229+.101*i,2.198,.081,.057,4.368,'uWarm')
        for j in range(4):
            f.b('Array',s*7.156,2.171+3.567*j,3.351,.219,.516,.777,B,.014)
            f.b('Face',s*7.051,2.171+3.567*j,3.34,.031,.478,.738,'uCoal')
    # 10 rows of 15 chairs grouped in three banks. Portable seating omitted.
    for j in range(10):
        y=3.842+j*.963;z=.196*j
        f.b('Rake',0,y,z/2+.019,14.684,.968,z+.043,'uSmoke')
        f.b('Nose',0,y-.433,z+.047,14.584,.041,.011,'uPowder')
        for k in range(-1,2):
            p=f.at(3.785*k,y,z=z+.043)
            p.b('Writing surface',0,-.369,.787,2.941,.26,.054,'uBirch',.007)
            for s in(-1,1):
                p.b('Rail',1.217*s,-.341,.361,.082,.092,.755,B)
            for i in range(5):
                x=(i-2)*.556
                p.ins('MG | theatre chair',x,.077)
                if (j*3+k*5+i)%18==1:p.ins('East | book',x,-.366,.817,.034)
        for s in(-1,1):
            f.b('Step light',s*5.607,y-.494,z-.041,.186,.014,.033,'uOpal')
    f.b('Rear aisle',.0,13.791,.902,14.684,1.633,1.809,'uSmoke')
    # Twin displays, room labels and a centre writing surface.
    p=f.at(.0,.241,pi)
    for s in(-1,1):
        x=s*3.608
        p.b('Display',x,0,2.281,4.263,.199,2.419,'uBlack',.013)
        p.b('Screen',x,-.117,2.281,4.121,.071,2.277,'uDarkBlue')
        p.txt('UCL East',x+.999,-.159,3.089,.228,'uPaper')
        p.txt('Marshgate',x,-.161,2.413,.391,'uPaper')
        for i in range(17):
            p.b('Graphic',x+(i-8)*.181,-.158,1.731+.167*sin(i*.686),.112,.021,.438+.186*cos(i*.514),('uWater','uOlive','uSaffron')[(i//6)%3])
        f.rod('Rail',(s*7.022,3.35,1.062),(s*7.022,12.989,2.84),.037,J,10)
        f.rod('Wall trim',(s*7.182,3.35,.0),(s*7.182,12.989,1.778),.047,'uSteel',9)
    p.b('Writing board',0,-.117,1.941,2.431,.114,1.733,'uPaper',.008)
    p.b('Tray',0,-.194,1.077,2.454,.197,.047,J)
    for j in range(4):p.b('Pen',.301*(j-1.5),-.22,1.131,.163,.028,.024,('uSangria','uGreen','uWater',B)[j])
    podium(f,-5.671,1.851)
    for j in range(7):
        a=f.at(.0,1.093+2.061*j)
        a.b('Acoustic mat',.0,.0,4.179,14.331,2.011,.134,'uSmoke')
        a.b('Wall-washer',.0,.802,4.102,12.944,.11,.027,'uLED')
        for i in(-1,1):
            a.b('Air slot',i*3.771,-.382,4.112,3.146,.127,.031,B)
        a.light('MG | auditorium',0,.283,3.921,216.,11.37,1.46)
    for j in(-1,1):
        q=f.at(3.841*j,6.619)
        q.b('Bracket',0,0,3.883,.149,.149,.597,'uSteel')
        q.b('Projector',0,0,3.645,.787,.519,.326,'uPaper',.032)
        q.rod('Lens',(.137,-.211,3.66),(.137,-.339,3.66),.093,B,12)
    route=[(35.242,31.451),(34.61,32.482),(34.521,34.018),(35.148,36.997),(38.195,44.947),(40.513,50.534),(41.617,51.572),(43.103,51.916),(43.809,52.611),(43.903,53.644),(43.945,54.949),(44.104,56.698),(44.109,58.363)]
    path(F,'Marshgate | gallery to Lecture Theatre',[(x,y,K[1])for x,y in route[:-1]]+[(44.113,56.813,K[1]+.041),(44.128,65.837,K[1]+1.812),(44.092,66.984,K[1]+1.812),(43.696,67.193,K[1]+1.812),(39.303,67.244,K[1]+1.812)])
    cam(f,201,'Marshgate • Lecture Theatre',(.0,13.97,3.303),(.0,1.191,2.12),22.433,-.023)
    cam(f,202,'Marshgate • lecture dais',(5.315,1.532,1.426),(-.739,8.421,1.938),20.117,.011)
def staff():
    # The southern double-height terrace is visible from above and over the park.
    g.group(TAG+'03 South terrace room')
    f=floor(7)
    p=f.at(43.017,17.382)
    p.b('Back wall',0,.0,2.577,36.873,.321,5.137,M)
    p.txt('Common Room',.0,-.201,3.616,.496,I)
    for i in range(6):
        q=f.at(28.768+5.624*i,13.467)
        desk(q,3.718,1.561,M)
        for s in(-1,1):
            for k in range(-1,2):q.ins('East | chair '+('uMaple' if i%2 else 'uSangria'),1.036*k,1.214*s,0,.0 if s==1 else pi)
        boarding(q,5.609,7.124,4.749,M)
        pendant(q,4.376,4.137,.716)
        q.light('MG | south upper room',0,0,3.713,174.,4.777,5.386)
    cam(f,203,'Marshgate • south roof terrace',(28.477,5.417,1.709),(43.732,5.199,1.868),21.748,.013,ev=.74)
def build():
    arcade();lecture();staff()
