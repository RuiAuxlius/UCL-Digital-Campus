"""The two-level community cinema, Learning Hub and a shared teaching room.
Cross-section, colours and front-wall proportions by photographic comparison.
"""
from ops import *
from ops_hall import climb,directories,exhibit
STUDIO='53 One Pool Street / '
AUD=Q.at(-20.583,18.273,z=H)
AUP=Q.at(-20.583,18.273,z=A)
def seat():
    with g.prototype('One Pool Street | cinema seat'):
        for s in(-1,1):
            O.b('Stand',.226*s,-.042,.211,.062,.368,.418,'opInk',.007)
            O.b('Shoe',.226*s,-.012,.033,.082,.479,.062,'uSteel',.009)
            O.b('Armrest',.288*s,-.0,.606,.069,.617,.089,'opDark',.018)
            O.b('Side',.276*s,.02,.444,.039,.448,.247,'opWine')
        O.b('Seat',.0,-.063,.433,.523,.482,.125,'opRed',.042)
        O.b('Lip',0,-.274,.417,.482,.091,.086,'opRed2',.028)
        O.b('Back',0,.186,.624,.521,.102,.537,'opRed2',.026)
        O.b('Upholstery',0,.125,.843,.504,.128,.384,'opRed',.046)
        O.b('Crown',.0,.157,1.003,.493,.141,.103,'opRed',.036)
        O.b('Inlay',0,.062,.612,.49,.057,.174,'opRed',.014)
        O.b('Tablet',.0,.252,.757,.417,.039,.369,'opWine',.013)
def cinema():
    g.group(STUDIO+'01 Community Cinema')
    seat()
    h=R-H-.247;rise=A-H;run=10.626;dy=run/22;dz=rise/22
    # A centre block of sixteen seats, no centre aisle. Both side aisles
    # rise by two steps per row from lower floor entry to upper floor exit.
    p=AUD
    p.b('Absorbent wall',0,-.041,h*.5,14.769,.148,h,'opWine')
    p.b('Rear wall',0,16.522,h*.5,14.739,.153,h,'opWine')
    p.b('Ceiling',0,8.218,h-.223,14.739,16.451,.243,'opRed2')
    p.b('Carpet',0,2.298,.021,14.721,4.684,.041,'uSmoke')
    for j in range(11):
        first=4.633
        y=first+2*dy*j
        p.b('Raked seating',0,y+dy,dz*(j+1),10.685,2*dy+.001,2*dz*(j+1),'uCoal')
        p.b('Edge strip',.0,y+.024,2*dz*(j+1),10.681,.053,.009,'uPowder')
        for s in(-1,1):
            for i in range(2):
                z=dz*(2*j+i+1)
                q=p.at(s*6.337,y+dy*i)
                q.b('Side tread',0,dy/2,z/2,2.066,dy+.002,z,'uSmoke')
                q.b('Step light',-s*.81,.013,z-.069,.242,.029,.021,'uOpal')
                q.b('Nose',0,.023,z,2.039,.046,.009,'uPowder')
    p.b('Head landing',0,15.897,rise-.071,14.721,1.318,.142,'uSmoke')
    for j in range(10):
        y=4.633+2*dy*(j-.394)
        for i in range(16):
            p.ins('One Pool Street | cinema seat',(i-7.5)*.646,y,max(.044,2*dz*j))
    for k in range(9):
        y=.981+k*1.827
        q=p.at(0,y)
        q.b('Acoustic screen',0,0,h-.374,13.599,1.781,.126,'opWine')
        for i in range(11):
            q.b('Slender baffle',0,(i-5)*.157,h-.447,13.389,.102,.071,'opRed2')
        for i in range(-2,3):
            q.col('Bezel',2.648*i,0,h-.491,.124,.041,B)
            q.col('Lens',2.648*i,0,h-.516,.089,.017,'uOpal')
        if k%2==0:q.light('OPS | House lights',0,.141,h-.66,151.,8.913,3.113)
    for s in (-1,1):
        x=7.367*s
        p.b('Wall',x,8.633,h/2,.139,12.183,h,'opWine')
        p.b('Wall',x,.301,h/2,.139,.682,h,'opWine')
        p.b('Wall',x,16.462,h/2,.139,.311,h,'opWine')
        p.b('Lintel',x,1.551,h*.5+1.27,.139,2.012,h-2.54,'opWine')
        p.b('Lintel',x,15.554,(h+rise+2.427)*.5,.139,1.736,h-rise-2.427,'opWine')
        p.b('Back',x,15.554,(rise-.093)*.5,.139,1.73,rise-.093,'opWine')
        # Radial floor approach on both levels. Only one lower and upper door opens.
        for k,(F,y) in enumerate(((p,1.574),(AUP,15.543))):
            q=F.at(x,y,s*T)
            door(q,1.814 if not k else 1.521,2.451 if not k else 2.392,s<0,False,'uWarm',False)
            plate(q.at(.0,-.179),'UCL East Cinema',1.538,.142,B,h=.294,z=2.737)
            plate(q.at(.0,.161,pi),'EXIT',.549,.111,'uGreen',P,.199,z=2.684)
            q.light('OPS | House door',-.167,-1.656,2.858,56.,2.365,1.506)
        for j in range(40):
            z=h-1.215-j*.064
            p.b('Absorber',s*7.224,7.241,z,.084,13.816,.041,'opRed2')
        for j in range(7):
            y=1.311+j*2.224
            p.b('Wall stile',s*7.163,y,4.722,.064,.066,5.409,'opWine')
        p.b('Side cove',6.938*s,8.183,h-.777,.141,15.944,.077,'uOpal')
        p.b('Light trough',6.94*s,8.184,h-.844,.231,15.944,.102,'opWine')
        for j in range(3):
            y=3.036+j*4.591
            p.light('OPS | House cove',6.493*s,y,h-.788,118.,3.116,.596,(7.243*s,y,h-2.171),(1.,.636,.527))
        p.rod('Rail',(s*7.062,4.583,.914),(s*7.062,15.23,rise+.917),.029,J)
        for j in range(7):
            y=4.633+j*run/6;z=.916+j*rise/6
            p.rod('Fixing',(s*7.066,y,z),(s*7.291,y,z-.061),.016,J)
        p.rod('LX bar',(s*5.517,.979,h-.747),(s*5.517,6.241,h-.747),.039,B)
        for j in range(8):
            y=1.527+.602*j
            p.rod('Hook',(s*5.517,y,h-.717),(s*5.49,y,h-.914),.02,B)
            p.rod('Profile lantern',(s*5.537,y,h-.934),(s*5.204,y-.159,h-1.211),.132,B,14)
            p.rod('Lens',(s*5.204,y-.161,h-1.203),(s*5.147,y-.181,h-1.252),.107,'uPowder',14)
    q=p.at(0,.164,pi)
    q.b('Proscenium',0,0,4.266,11.017,.174,4.771,B)
    q.b('Mask',0,-.087,4.266,8.014,.037,4.631,'uSmoke')
    q.b('Screen',0,-.128,4.266,7.873,.056,4.429,'uIce')
    q.b('Title card',0,-.169,5.974,7.876,.041,1.014,'uSmoke')
    q.b('Title card',0,-.169,2.524,7.876,.041,.947,'uSmoke')
    q.txt('UCL',1.818,-.206,4.099,2.179,'uSmoke',.018)
    # Miniature crest in silhouette, deliberately drawn with geometry.
    r=q.at(-1.279,-.202)
    for i in range(7):r.b('Column',(i-3)*.06,0,4.193,.033,.027,.209,'uSmoke')
    r.b('Lintel',0,0,4.327,.462,.042,.044,'uSmoke')
    r.b('Plinth',0,0,4.066,.458,.042,.056,'uSmoke')
    r.shape('Pediment',[(-.225,4.348),(.0,4.462),(.225,4.348)],-.022,.022,'uSmoke')
    r.ball('Dome',.0,.0,4.451,(.121,.042,.115),'uSmoke')
    q.light('OPS | cinema screen',0,-.482,4.337,452.,6.232,3.495,(0,-6.,2.516),(.974,.938,1.))
    q.light('OPS | proscenium',0,-1.304,6.951,221.,9.133,1.761,(0,0,6.413))
    podium(p,4.913,1.765,m='uDry')
    p.txt('UCL',4.931,1.46,.703,.161,B,.004)
    for i in range(7):
        x=(i-3)*1.783
        p.light('OPS | wall washer',x,.857,h-.697,31.,.726,.522,(x,.041,6.119))
    cam(AUP,73,'UCL East Cinema',(.0,15.89,1.617),(.029,.0,-.144),21.674,.061)
    cam(AUD,74,'Community screenings',(-5.973,2.441,1.665),(.984,9.493,2.397),21.17,.063)
    cam(AUP,75,'Cinema aisle',(-6.294,15.442,1.459),(-.375,2.079,-.097),22.41,-.031)
    for i in range(2):
        t=('lower'if not i else 'upper')
        z=(H,A)[i]
        q=Q.at(z=z)
        q.b('Lobby',-12.069,25.729,1.734,.17,15.927,3.553,'uMilk')
        q.b('West corridor wall',-29.691,24.047 if not i else 27.147,1.839,.139,6.689,3.723,'uMilk')
        for j in range(5):
            p=q.at(-30.089,19.981+j*3.223,T)
            pendant(p,2.824,3.239,.356)
            p.light('OPS | cinema foyer',0,.0,2.767,67.,2.912,2.374)
        for j in range(3):
            m=q.at(-29.752,21.894+j*2.151+3.117*i,-T)
            exhibit(m.at(z=1.643),1.852,1.486,j)
        start=[climb(i)[-1],(-28.516,9.316,z),(-30.021,9.569,z),(-30.841,10.472,z),(-30.907,14.661,z)]
        if not i:
            lower=start+[(-30.984,17.393,H),(-30.587,19.034,H),(-29.811,19.767,H),(-27.943,19.837,H),(-26.739,19.826,H)]
            path(Q,'One Pool Street | Community Cinema lower aisle',lower+[(-23.491,20.688,H+.036),(-20.535,20.663,H+.038)])
            path(Q,'One Pool Street | Cinema steps and upper exit',lower+[(-26.536,21.611,H+.04),(-26.537,22.896,H+.041),(-26.541,33.495,A),(-26.929,33.893,A),(-27.911,33.867,A),(-29.201,33.868,A),(-30.133,33.847,A)])
        else:path(Q,'One Pool Street | Community Cinema upper aisle',start+[(-30.828,30.488,A),(-30.629,32.751,A),(-30.219,33.526,A),(-29.57,33.799,A),(-27.949,33.812,A),(-26.832,33.853,A),(-24.572,34.11,A),(-20.836,34.144,A)])
def booth():
    with g.prototype('OPS | two seats'):
        for s in(-1,1):
            p=O.at(s*.312,.0)
            for j in(-1,1):
                p.b('Leg',j*.273,-.016,.214,.047,.526,.417,'uSteel')
            p.b('Cushion',0,0,.412,.608,.596,.116,'uHeather',.034)
            p.b('Back',0,.233,.927,.611,.147,.948,'uHeather',.031)
            p.b('Arm',s*.257,.0,.947,.159,.872,1.184,'uVivid',.018)
        O.b('Screen',.0,.346,1.282,1.337,.157,.487,'uCoal',.019)
        O.col('Side table',-.003,-.613,.741,.443,.065,'uCoal',26)
        O.col('Base',-.003,-.613,.021,.281,.041,B,21)
        O.col('Leg',-.003,-.613,.361,.047,.682,'uSteel',12)
        O.ins('East | laptop',.021,-.581,.779,pi+.183)
def classroom(f,k):
    p=f.at(-4.479,-4.729)
    shopfront(p,11.698,3.806,[(.0,1.933,2.398)],M,1.626,.124,.19,True)
    door(p,1.933,2.398,True,False,M)
    plate(p.at(2.222,-.063),'Teaching Room '+str(k),1.683,.157,B,h=.42)
    p.b('Wall',5.793,5.572,1.9,.182,11.328,3.802,'uDry')
    p.b('Wall',-5.791,5.572,1.9,.176,11.332,3.802,'uDry')
    p.b('Teaching wall',0,11.057,1.911,11.572,.19,3.804,M)
    p.b('Screen',0,10.871,1.814,4.119,.192,2.292,B,.013)
    p.b('Wall display',0,10.751,1.817,3.989,.071,2.183,'uDarkBlue')
    p.txt('UCL East',1.095,10.705,2.512,.223,'uPaper')
    p.txt('Creative industries'if k==1 else 'Urbanism',-.0,10.704,1.981,.221,'uPaper')
    for j in range(21):
        u=(j-10)*.156
        p.b('Figure',u,10.694,1.337,.119,.013,.391+.324*cos(j*.671),('uWater','uSaffron','uOlive')[(j//7)%3])
    for s in(-1,1):
        p.b('Glass board',s*3.896,10.934,1.529,3.076,.066,1.416,'uPaper')
        p.b('Tray',s*3.896,10.873,.814,3.102,.124,.052,J)
        for i in range(4):
            p.b('Pen',s*3.415+i*.224,10.844,.856,.158,.018,.019,('uVivid','uBaltic','uGreen',B)[i])
    podium(p.at(-3.391,9.175,pi),0,0)
    for i in range(3):
        a=p.at(.0,1.948+i*3.733)
        utilities(a,11.37,3.66,3.831)
        a.light('OPS | teaching room',0,.0,2.704,228.,8.277,2.611)
    for i in range(3):
        for s in (-1,1):
            a=p.at(s*2.841,1.812+i*2.623)
            desk(a,3.722,1.223,M)
            for j in(-1,0,1):
                a.ins('East | chair '+('uHeather','uOlive','uSaffron','uBaltic')[(i+j+s)%4],j*1.061,-.941,.0,pi)
                if (j+i+s)%2==0:a.ins('East | book',j*1.067,-.124,.76,.192)
                if k>1:a.ins('Tutorial • desktop PC',j*1.067,.227,.758,s=.87)
def hub():
    g.group(STUDIO+'02 Learning Hub and teaching')
    booth()
    for k in (1,2):
        q=Q.at(z=LEVEL[k])
        f=E.at(z=LEVEL[k])
        top=LEVEL[k+1]-LEVEL[k]-.253
        for j,(x,y,w,d)in enumerate(((-25.561,4.75,7.976,8.049),(-11.372,4.357,2.183,9.973),(-17.416,11.667,12.163,2.647),(-16.463,-2.017,10.267,3.338))):
            p=q.at(x,y)
            for s in (-1,1):
                pendant(p.at(0,d*.203*s),w-.212,top-.181,.388)
            p.light('OPS | floor '+str(k),.0,.0,top-.631,11.253*w*d,w-.217,d-.187)
        p=q.at(-10.128,4.457,-T)
        shopfront(p,15.768,top,[(.0,2.043,2.456)],'uMilk',1.629,.131,.219)
        door(p,2.043,2.456,True,True,M)
        plate(p.at(2.223,-.096),'Group study',1.826,.164,B,h=.387)
        for i in range(3):
            a=p.at(4.511*(i-1),4.757)
            utilities(a.at(a=T),8.367,4.487,top)
            a.light('OPS | group study',0,0,top-1.127,214.,4.188,7.393)
            for j in(-1,1):
                b=a.at(0,1.616*j)
                desk(b,2.728,1.093,M)
                for s in(-1,1):
                    for c in(-1,1):
                        b.ins('East | chair '+('uMaple' if s>0 else 'uOlive'),c*.669,s*.971,.0,0 if s>0 else pi)
                b.ins('East | book',-.636,-.272,.764)
        q.slab('Partition',-9.979,-.401,12.291,12.443,0,top,'uMilk')
        q.slab('Storage',-10.079,-1.163,25.562,35.186,0,top,'uSawn')
        q.slab('Service',-12.612,-1.454,35.818,42.209,.0,top,'uMilk')
        p=q.at(-22.111,12.771)
        screenwall(p,2.183,top,0,'uMilk',.657,False)
        directories(p.at(.0,-.083),k)
        if k==1:
            for j in range(3):
                p=q.at(-18.991+j*2.684,15.816,pi)
                p.ins('OPS | two seats',.0,.0)
        else:
            for j in range(4):
                p=q.at(-19.913+j*2.344,15.841,pi)
                p.ins('OPS | two seats',.0,.0)
            for j in range(3):
                p=q.at(-27.447,2.539+j*2.343,T)
                p.ins('OPS | two seats',.0,.0)
        p=q.at(-17.917,14.875)
        boarding(p,9.179,5.917,top-.239)
        pendant(p.at(y=-1.337),8.647,top-.499,.257)
        p.light('OPS | booths',0,.0,top-.863,254.,7.734,4.619)
        p=q.at(-27.657,4.791,T)
        if k==1:
            p.b('Board',0,.111,1.938,6.717,.186,3.867,M)
            p.txt('Learning Hub',.0,-.013,2.873,.391,B,.013)
            notice(p.at(0,-.031),'UCL East',3.648,193,'uGreen')
        p=f.at(-16.587,1.194)
        for i in range(3):
            m=p.at(4.011*(i-1),0,T)
            utilities(m,10.913,3.877,top)
            m.light('OPS | Learning Hub',0,0,top-.966,234.,8.319,3.642)
        p=f.at(-16.327,-4.806)
        shopfront(p,11.78,top,[(.0,2.066,2.479)],M,1.154,.153,.094,True)
        door(p,2.066,2.479,True,True,M)
        p.txt('Learning Hub'if k==1 else 'Study spaces',.0,-.124,2.993,.254,B,.006)
        for i in range(4):
            q0=p.at(2.429*(i-1.5)+(.536 if i>=2 else 0),3.647,T)
            desk(q0,4.811,1.183,'uMilk')
            for j in range(4):
                x=1.156*(j-1.5)
                q0.ins('Tutorial • chair tInk',x,.947,.0,.117*sin(i+j))
                q0.ins('Tutorial • desktop PC',x,-.098,.765,pi,.935)
                if (j+i)%2==0:q0.ins('East | book',x+.247,.298,.768)
        for i in range(5):
            q0=p.at((i-2)*2.836-1.632,8.648)
            q0.ins('East | cafe round',0,0,0,0,.739)
            for s in (-1,1):q0.ins('OPS | chair '+('uVivid' if k==1 else 'opWine'),.734*s,.231,.0,-s*1.28)
            if not i%2:q0.ins('East | cafe cup',0,0,.581)
        f.b('Wing partition',-22.649,.357,top*.5,.162,10.644,top,'uMilk')
        for i in range(3):
            cafe(f.at(-24.907,1.946+i*2.412),i)
        for i in range(10):
            q0=f.at(-23.827+4.313*i,-7.316)
            pendant(q0,3.917,top-.228,.397)
            q0.light('OPS | Seminar route',0,0,top-.527,107.,3.766,3.469)
        q0=f.at(-2.171,-9.483,pi)
        q0.wall(-20.36,17.883,0,.0,top,'uBirch')
        for i in range(7):
            p=q0.at(-17.959+i*5.543,-.127)
            door(p,1.593,2.381,False,False,'uMilk')
            plate(p.at(1.278,-.081),'East',.391,.078,B,h=.179)
        classroom(f,k)
        if k==2:
            p=f.at(7.977,-4.733)
            shopfront(p,12.517,top,[(-.372,2.154,2.454)],'uMilk')
            door(p.at(-.372),2.154,2.454,False,False,M)
            plate(p.at(2.174,-.08),'Teaching Room 3',1.742,.167,B)
        f.slab('Further studios',1.622,18.684,-4.303,5.882,.0,top,'uMilk')
    cam(E,71,'OPS Learning Hub',(-16.344,-4.168,6.137),(-16.512,2.033,6.173),19.963,.068)
    cam(Q,72,'Upper landing and desk booths',(-23.083,8.767,10.146),(-27.336,3.412,10.138),22.27,.068)
    cam(E,76,'OPS Teaching Room 2',(-4.382,-3.776,10.096),(-4.142,4.411,10.042),20.331,.052)
    cam(Q,77,'Atrium circulation',(-21.921,11.459,6.079),(-16.542,10.772,5.947),20.041,.072)
def routes():
    for k in (1,2):
        z=LEVEL[k]
        start=[climb(k-1)[-1],(-26.114,8.799,z),(-24.721,7.346,z),(-24.514,3.837,z),(-24.222,2.798,z)]
        path(Q,'One Pool Street | '+('Learning Hub' if k==1 else 'Teaching Room 2'),start+[cv(E,Q,x,y,z)for x,y in
            ([(-25.843,-5.014),(-24.281,-4.902),(-23.036,-5.165),(-22.079,-6.453),(-19.528,-6.773),(-17.621,-6.588),(-16.619,-5.946),(-16.313,-4.837),(-16.302,-3.877),(-16.322,2.191),(-16.597,2.836)]if k==1
            else[(-25.843,-5.014),(-24.281,-4.902),(-23.036,-5.165),(-22.079,-6.453),(-18.153,-6.992),(-8.11,-6.978),(-5.171,-6.633),(-4.502,-5.838),(-4.486,-4.613),(-4.482,-3.479),(-4.48,3.823)])])
        if k==2:path(Q,'One Pool Street | study booths by the atrium',start[:3]+[(-23.317,7.411,z),(-22.763,8.294,z),(-22.58,9.743,z),(-22.176,10.985,z),(-21.316,11.711,z),(-20.311,12.572,z),(-19.111,13.447,z),(-15.162,13.451,z)])
def build():
    cinema();hub();routes()
