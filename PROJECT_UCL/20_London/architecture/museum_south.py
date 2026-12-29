"""South range, Great Russell Street entrance and the start of the Great Stair."""
from museum_parts import *
from museum_court import F,S
from museum_north import fanlight
def relief(q,i,h,turn):
    # Shallow sculptural silhouettes in a range of standing, seated and kneeling poses.
    s=h/2.05
    if i%3==0:
        q.c(0,-.086,.252*s,.39*s,.508*s,'bmGrey','Rock',8,.326*s)
    hip=.893 if i%3 else .608
    for v in (-1,1):
        a=(.094*s*v,-.168*s,hip*s)
        b=((.251 if i%3==0 else .113)*s*v,-(.421 if i%3==0 else .167)*s,(hip-.413)*s)
        c=((.342 if i%3==0 else .213)*s*v,-.096*s,.061*s)
        q.rod(a,b,.137*s,'bmShell','Drapery',9,.119*s)
        q.rod(b,c,.111*s,'bmShell','Fold',9,.071*s)
        oval(q,*c,.087*s,.141*s,.062*s,'bmShell',8,5)
    top=hip+.663
    q.rod((0,-.177*s,hip*s),(.06*turn*s,-.17*s,(top-.147)*s),.197*s,'bmLime','Robe',10,.241*s)
    for v in (-1,1):
        a=(.216*s*v,-.142*s,(top-.162)*s)
        b=((.337*v+.039*turn)*s,-.276*s,(top-.382+.171*v*turn)*s)
        c=((.466*v+.029*turn)*s,-.352*s,(top-.297+.393*v*turn)*s)
        q.rod(a,b,.093*s,'bmShell','Carving',7,.079*s)
        q.rod(b,c,.077*s,'bmShell','Carving',7,.052*s)
        oval(q,*c,.056*s,.064*s,.073*s,'bmShell',6,4)
    q.c(.057*s*turn,-.184*s,top*s,.077*s,.199*s,'bmLime','Neck',7)
    oval(q,.069*s*turn,-.19*s,(top+.124)*s,.129*s,.146*s,.178*s,'bmShell',9,6)
    oval(q,.058*s*turn,-.142*s,(top+.199)*s,.144*s,.151*s,.127*s,'bmBone',9,6)
    for j in range(4):
        x=(j-1.5)*s
        q.rod((x*.077,-.347*s,(hip+.253)*s),(x*.139,-.3*s,.134*s),.03*s,'bmCream','Robe pleat',6,.019*s)
def pediment_group(q):
    g.group(P+'05 / Sculptured pediment')
    for i in range(-9,10):
        x=1.712*i
        h=(1.-abs(x)/18.47)*4.562
        if i==0:h=4.917
        relief(q.sub(x,-.036,.177),i,h,(-1 if i>0 else 1)*(.751+.16*(i%3)))
        if i and abs(i)<7:
            x+=.839
            q.c(x,-.184,.249,.381,.482,'bmAsh','Attribute',7,.303)
    for v in (-1,1):
        for i in range(3):
            oval(q,(16.516+i*.482)*v,-.19,.227,.472,.156,.152,'bmShell',8,5)
def portico():
    g.group(P+'04 / Great Russell Street Ionic screen')
    f=F.sub(-.296,-82.047)
    H=14.587
    for i in range(8):pillar(f,(i-3.5)*4.854,0,0,H,.77)
    # The central portico projects 5 m beyond the colonnade.
    for v in(-1,1):
        for j in range(3):pillar(f,v*(17.012+4.466*j),4.744,0,H,.77)
        for j in range(6):pillar(f,v*30.468,4.744-3.99*j,0,H,.77)
        for j in range(6):pillar(f,v*(30.468+j*5.001),-19.207,0,H,.77)
        for j in range(3):pillar(f,v*55.477,-15.921+j*3.295,0,H,.77)
    # 44 free-standing Ionic columns in the southern screen.
    f.b(0,5.051,H+.946,37.493,12.451,1.902,'bmFossil','Architrave')
    f.b(0,-1.296,H+.317,37.683,.278,.122,'bmLime','Regula')
    f.b(0,-1.356,H+.919,37.693,.367,.088,'bmShell','Ribbon')
    cornice(f.sub(0,-1.148),37.439,H+1.874,1.335)
    f.text('THE   BRITISH   MUSEUM',0,-1.251,H+1.437,.594,'bmWeep',depth=.008)
    for i in range(7):
        for j in range(3):
            x=(i-3)*4.866;y=1.593+3.627*j
            f.b(x,y,H-.061,4.05,3.21,.187,'bmLime','Soffit grid')
            f.b(x,y,H-.169,3.743,2.84,.069,'bmAsh','Coffer')
            f.b(x,y,H-.217,3.459,2.587,.071,'bmFossil','Field')
            f.c(x,y,H-.26,.223,.076,'bmBronze','Rosette',10)
            for v in(-1,1):
                f.b(x+1.81*v,y,H-.218,.038,2.698,.057,'bmGilt','Bead')
    pediment(f.sub(0,-1.384),37.678,4.984,H+3.269,12.364,True)
    for v in(-1,1):
        x=v*43.003
        f.b(v*24.191,7.492,H+1.234,12.693,8.293,2.471,'bmFossil','Return fascia')
        cornice(f.sub(24.268*v,3.389),13.109,H+1.894,1.11)
        f.b(x,-7.846,H+1.244,28.169,25.333,2.481,'bmFossil','Pavilion soffit')
        f.b(x,-20.583,H+.932,28.276,.286,.087,'bmCream','Band')
        cornice(f.sub(x,-20.491),28.38,H+1.914,1.1)
        for a in(-1,1):
            q=f.sub(x+v*a*13.791,-7.937,0,v*a*pi/2)
            cornice(q,24.288,H+1.859,1.095)
        f.b(x,-7.911,H+3.067,28.493,25.822,.247,'bmSoot','Roof')
        f.b(x,-7.811,H+3.322,26.315,22.418,.389,'bmZinc','Membrane')
        # Interior wing mass is set back from the columns.
        f.b(43.189*v,-1.463,H*.5,15.321,25.097,H,'bmFossil','Wing')
        for j in range(3):
            fanlight(f,x+(j-1)*4.661,-14.029,4.812,2.328,4.984,3,5)
        side=f.sub(v*35.428,-1.028,0,-v*pi/2)
        for j in range(5):fanlight(side,(j-2)*4.307,0,4.819,2.251,4.948,3,5)
        f.b(21.535*v,11.045,H*.5,29.331,.79,H,'bmLime','South face')
        f.b(21.535*v,11.029,1.218,29.331,1.114,2.442,'bmFossil','Dado')
        for j in range(5):
            a=(10.428+j*5.211)*v
            fanlight(f,a,10.621,4.895,2.506,5.747,3,6)
        f.b(6.537*v,11.163,H*.5,6.988,1.767,H,'bmLime','Portal')
        for z,w,d in ((.218,1.225,.431),(.543,1.131,.196),(1.374,1.515,.198),(2.407,1.725,.227)):
            f.b(v*8.605,10.139,z,9.422,w,d,'bmGrit','Course')
    # Continuous stone platform and two long edges of steps.
    f.b(0,5.568,-1.152,36.688,11.971,2.294,'bmGrit','Portico platform')
    for v in(-1,1):
        f.b(24.265*v,6.491,-1.132,13.169,9.226,2.253,'bmAsh','Connecting deck')
        f.b(43.031*v,-7.93,-1.132,28.253,25.763,2.252,'bmGrit','Pavilion deck')
        for j in range(5):f.b(v*(28.922-j*.209),-8.121,-.222-j*.289,.526,21.53,.411,'bmAsh','Side stair')
    # Set tread plane at rear edge of the mapped step line. 12 steps over 4.05 m.
    for j in range(12):
        z=D+(j+1)*(G-D)/12
        y=-4.505+(j+.5)*.3385
        f.b(0,y,z*.5-G,32.085,.359,z,'bmGrit','Forecourt stair')
        f.b(0,y-.115,z-G+.004,32.064,.063,.014,'bmBone','Stair edge')
    # Trim the deck before the uppermost tread to keep all exterior risers visible.
    for x in (-15.972,-5.398,5.398,15.972):
        f.balustrade(x,-4.443,x,-.387,D-G+.127,0,'bmBlack',False,.969)
    for v in(-1,1):
        q=f.sub(17.163*v,-1.553,-G)
        q.b(0,-.862,1.183,2.189,4.253,2.353,'bmGrey','Flank wall')
        q.b(0,-.828,2.447,2.287,4.429,.208,'bmLime','Coping')
        lantern(q.sub(0,-1.593,2.578),False)
        f.b(v*10.798,7.934,.071,2.412,1.846,.148,'bmBone','Base plate')
        f.b(v*10.798,7.904,2.589,2.202,1.062,4.892,'bmInk','Banner')
        f.text('The British',v*10.798,7.361,4.163,.265,'bmCream')
        f.text('Museum',v*10.798,7.361,3.802,.297,'bmCream')
        f.text('Welcome',v*10.798,7.361,1.847,.209,'bmShell')
    f.b(0,10.447,10.544,6.801,1.439,8.077,'bmFossil','Portal head')
    f.b(0,9.419,6.527,7.274,.974,.911,'bmGranite','Granite lintel')
    for v in(-1,1):
        f.b(v*2.965,9.516,3.176,.642,1.107,6.35,'bmGranite','Jamb')
        f.b(v*2.596,9.443,3.144,.218,1.291,6.289,'bmBronze','Casing')
    f.text('B R I T I S H   M U S E U M',0,8.907,6.547,.266,'bmGilt')
    leafdoor(f.sub(0,9.384),4.925,6.163)
    pediment_group(f.sub(0,-1.379,H+3.221))
def entry():
    g.group(P+'06 / Entrance hall and Great Stair')
    f=F.sub(-.26,-71.517)
    f.b(0,10.153,-.127,53.399,20.489,.254,'bmMarble','Slab')
    f.b(0,9.732,13.977,55.711,20.734,.681,'bmCream','Ceiling')
    for j in range(6):
        for i in range(5):
            x=(i-2)*3.431;y=1.642+j*3.255
            f.b(x,y,13.584,3.074,2.809,.161,'bmWheat','Coffer edge')
            f.b(x,y,13.477,2.831,2.583,.121,'bmLime','Coffer lining')
            f.b(x,y,13.361,2.545,2.31,.142,'bmPlaster','Coffer')
            f.b(x,y,13.253,1.869,1.651,.074,'bmBlue' if j%2==1 else 'bmSkylight','Paint')
            f.c(x,y,13.193,.201,.139,'bmGilt','Roundel',12)
            if i%2==0 and j%2==0:f.light('Museum | entrance hall',(x,y,13.019),539,4.36,5.38)
    for v in (-1,1):
        for y in (2.741,7.611,12.481,17.351):pillar(f,6.987*v,y,0,11.861,.661)
        f.b(6.958*v,10.094,12.513,1.575,20.071,1.627,'bmPlaster','Beam')
        f.b(6.921*v,10.063,12.044,1.932,20.059,.338,'bmCream','Slab')
        for y in(3.519,17.513):
            f.b(12.918*v,y,6.503,11.52,3.376 if y<10 else 5.241,13.517,'bmRose','Wing')
            for h,d in ((.257,.43),(.607,.252),(6.642,.291),(6.856,.163)):
                f.b(v*7.116,y,h,.304,3.397 if y<10 else 5.309,d,'bmShell','Course')
            f.b(v*7.131,y,9.287,.201,3.104 if y<10 else 4.509,4.652,'bmWheat','Panel')
            f.b(v*7.035,y,9.278,.106,2.721 if y<10 else 4.08,4.19,'bmPlaster','Panel')
        f.b(v*4.911,13.069,.823,.978,.702,1.651,'bmInk','Information')
        f.text('The British',v*4.911,12.707,1.399,.111,'bmIvory')
        f.text('Museum',v*4.911,12.707,1.263,.138,'bmIvory')
        for k in range(6):
            f.b(v*4.911,12.712,.863-.063*k,.661,.014,.028,'bmBone','Text')
    # Interior of the south entrance to the court. Decorative plaster returns.
    f.b(.264,20.296,9.778,14.465,.259,6.371,'bmPlaster','Frieze')
    f.b(.264,20.056,7.127,14.474,.417,.297,'bmCream','Course')
    f.b(.264,20.001,7.512,14.521,.451,.219,'bmCream','Course')
    f.b(.264,19.939,12.118,14.518,.514,.369,'bmLime','Cornice')
    for x in(-4.19,0,4.19):
        f.b(x+.264,20.084,9.723,3.547,.21,3.597,'bmTarnish','Panel')
        f.b(x+.264,19.973,9.724,3.431,.131,3.483,'bmWheat','Panel')
        f.b(x+.264,19.901,9.724,3.113,.094,3.19,'bmPlaster','Panel')
    f.b(.264,19.963,5.832,3.561,.443,.818,'bmInk','Sign')
    f.text('G R E A T   C O U R T',.264,19.732,5.824,.213,'bmIvory')
    f.b(0,1.928,.009,4.774,3.733,.022,'bmSeal','Entrance mat')
    for i in range(42):
        f.b(0,.124+i*.086,.021,4.712,.019,.004,'bmZinc','Mat rail')
    # East door to the Grenville Room is a closed return.
    f.b(8.732,10.147,6.583,.567,10.741,13.532,'bmPlaster','East door reveal')
    q=f.sub(8.388,10.124,0,-pi/2)
    q.b(0,0,2.67,3.216,.383,5.339,'bmChestnut','Door')
    for v in(-1,1):
        for j in range(4):q.b(v*.716,-.204,.672+j*1.29,1.238,.112,1.125,'bmUmber','Panel')
    q.text('Grenville Room',0,-.279,5.749,.314,'bmTarnish')
    # View into the red and cream stair hall, with a return landing.
    q=f.sub(-7.249,10.022,0,pi/2)
    q.b(0,10.267,8.243,9.641,.397,16.482,'bmRose','Landing wall')
    for v in(-1,1):
        q.b(4.592*v,4.924,8.249,.354,10.418,16.496,'bmRose','Stairwell')
        q.b(v*3.424,1.443,1.069,1.692,2.62,2.139,'bmGrey','Side')
        q.b(v*3.425,1.427,2.153,1.838,2.721,.173,'bmShell','Cap')
        q.place('BM • marble lion',v*3.422,1.418,2.243,-pi/2,.782)
        q.b(v*3.424,.128,1.437,.763,.087,.872,'bmInk','Plaque')
        for j in range(7):q.b(v*3.424,.076,1.655-j*.071,.592,.014,.016,'bmBone','Inscription')
        q.balustrade(v*2.391,.486,v*2.391,7.168,.109,3.745,'bmGilt',False,.961)
        # The narrow return flights climb behind the red walls and the two lions.
        for j in range(21):
            h=3.747+.163*(21-j)
            y=1.586+.263*j
            q.b(v*3.529,y,h*.5,1.829,.267,h,'bmBone','Return flight')
            q.b(v*2.677,y,(h+.847)*.5,.248,.279,h+.847,'bmRose','Cheek wall')
            q.b(v*2.681,y,h+.587,.348,.279,.642,'bmCream','Stone balustrade')
            q.b(v*2.485,y,h+.624,.044,.141,.407,'bmBand','Piercing')
        for h,w,d in ((4.962,.164,.128),(4.041,.129,.179),(4.827,.124,.191)):
            q.bar((v*2.633,1.453,h+3.415),(v*2.633,7.04,h),w+.204,d,'bmShell','Parapet')
        u=q.sub(v*2.607,7.082,4.899)
        lathe(u,'Carved urn',[(0,.233),(.077,.231),(.131,.146),(.241,.128),(.327,.244),(.487,.27),(.597,.216),(.68,.232)],'bmLime',20)
    for i in range(23):
        z=(i+1)*.163
        q.b(0,.528+i*.292,z*.5,5.129,.299,z,'bmGrit','Marble flight')
        q.b(0,.41+i*.292,z+.006,5.129,.068,.016,'bmBlack','Carpet strip')
    for f0,w in ((q.sub(0,10.071),8.963),(q.sub(-4.417,5.003,0,pi/2),10.131),(q.sub(4.417,5.003,0,-pi/2),10.131)):
        f0.b(0,0,10.044,w,.141,5.061,'bmPlaster','Gallery panels')
        for z,h in ((7.446,.132),(7.667,.257),(7.944,.195),(8.112,.101),(12.083,.315)):
            f0.b(0,-.095,z,w,.285,h,'bmShell','Moulding')
        for j in range(round(w/.28)):
            x=w*((j+.5)/round(w/.28)-.5)
            f0.b(x,-.242,7.675,.114,.021,.136,'bmTarnish','Meander')
            f0.b(x+.061,-.242,7.749,.161,.021,.033,'bmTarnish','Meander')
        for j in range(3):
            x=(j-1)*w/3
            f0.b(x,-.061,10.016,w*.27,.115,3.547,'bmRose','Border')
            f0.b(x,-.136,10.016,w*.26,.049,3.466,'bmWheat','Field')
            f0.b(x,-.175,10.016,w*.231,.051,3.227,'bmPlaster','Recess')
    q.b(0,8.563,1.874,8.921,3.055,3.746,'bmGrit','Landing')
    q.b(0,8.623,4.153,1.135,1.134,.854,'bmBone','Plinth')
    relief(q.sub(0,8.733,4.577),1,2.73,.474)
    q.light('Museum | west stair',(0,6.861,11.403),816,4.174,5.48)
def lantern(q,full=True):
    t=3.38 if full else 2.624
    q.c(0,0,.183,.247,.366,'bmBlack','Pedestal',12,.186)
    q.c(0,0,t*.536,.131,t-.171,'bmBlack','Lamp standard',12,.062)
    for k in ((-1,0,1)if full else(0,)):
        u=k*.744;h=t+(0 if k else .611)
        q.rod((0,0,t-.695),(u,0,h),.038,'bmBlack','Arm')
        q.c(u,0,h,.132,.18,'bmBlack','Cage',8,.162)
        q.c(u,0,h+.29,.127,.477,'bmSkylight','Opal lantern',8,.207)
        for j in range(6):
            a=tau*j/6
            q.rod((u+.134*cos(a),.134*sin(a),h+.08),(u+.215*cos(a),.215*sin(a),h+.513),.012,'bmBlack','Edge',5)
        q.c(u,0,h+.599,.259,.188,'bmBlack','Crown',8,.073)
        q.c(u,0,h+.777,.042,.224,'bmGilt','Finial',7,.004)
def build():portico();entry()

