"""Rockefeller Building. The Grant Museum, entrance and original 008 structural body remain in place.
Survey of London, Monograph 19, chapter 11, ills. 241 and 242.
"""
from eng_lib import *
from eng_gower import cornice,pediment,corinthian
K=ZONE+'Rockefeller / '
P=WAYS[40916732]['xy']
GOWER,W=line(P[12],P[11])
UNIVERSITY,V=line(P[11],P[10])
R=Random(1905)
def column():
    with kit('Rockefeller giant order'):
        f=Face(0,0)
        f.b(0,0,5.993,1.227,1.219,.473,'stoneDoll','Square plinth')
        for z,r,b,h,m in ((6.229,.681,.632,.11,'stone'),(6.341,.607,.591,.107,'trim'),(6.415,.569,.55,.091,'stoneDoll'),(6.558,.536,.498,.179,'pale'),(10.172,.497,.416,7.073,'trim'),(13.743,.431,.464,.122,'stoneDoll'),(13.847,.483,.491,.081,'trim'),(14.143,.417,.584,.584,'stone'),(14.437,.594,.66,.118,'stoneDoll')):
            cyl('Giant column',(0,0,z),r,h,m,22,b)
        for j in range(16):
            a=tau*j/16
            f=Face(0,0,a)
            for h in (0,.184):
                q=f.offset(0,.463)
                q.poly([(-.098,13.925+h),(-.067,14.081+h),(-.131,14.168+h),(.028,14.121+h),(.132,14.169+h),(.076,14.019+h),(.097,13.926+h)],0,.107,'trim','Carved acanthus')
                q.rod((0,.111,13.953+h),(0,.143,14.216+h),.018,'pale')
            if j%4==0:
                for s in (-1,1):
                    ring(f,.363*s,.51,14.326,.119,.028,'trim',10)
                    boss(f,.363*s,.499,14.326,.096,.077,'stoneDoll')
        box('Abacus',(0,0,14.583),(1.354,1.354,.173),'trim')
    with kit('Iron estate rail'):
        f=Face(0,0)
        for i in range(7):
            x=(i-3)*.149
            f.l(x,0,.188,1.36,.018,.019,'iron','Picket')
            cyl('Spear',f.p(x,0,1.437),.036,.168,'iron',5,.002)
            cyl('Ferrule',f.p(x,0,1.369),.028,.046,'lead',7)
        for z in (.294,1.156,1.317):f.b(0,0,z,1.046,.044,.034,'iron','Bar')
    with kit('Rockefeller sash'):
        f=Face(0,0)
        f.b(0,.037,8.971,1.708,.112,4.966,'windowGrey','Tall sash')
        relief(f,0,.149,8.968,1.936,5.119,'stoneDoll',.126,.259,'Deep architrave')
        relief(f,0,.112,8.972,1.612,4.885,'sash',.053,.063,'Inner frame')
        f.b(0,.161,8.932,.051,.051,4.887,'sash','Meeting stile')
        f.b(0,.161,8.753,1.589,.064,1.083,'iron','Spandrel')
        for j in range(13):f.b(0,.197,8.271+j*.081,1.514,.031,.023,'lead','Vent grille')
        for h in (6.84,8.166,9.334,10.942):f.b(0,.174,h,1.579,.073,.061,'sash','Meeting rail')
        arch(f,0,.212,10.501,.693,.469,.071,.068,'sash')
        for j in (-1,1):
            f.b(.606*j,.171,9.976,.035,.045,1.264,'sash','Bar')
            for h in (.368,.474):f.b(j*h,.179,11.183,.026,.032,.441,'sash','Bar')
        f.b(0,.194,6.396,2.176,.474,.139,'trim','Sill')
        f.b(0,.189,11.628,2.187,.435,.091,'trim','Hood')
    with kit('Rockefeller attic'):
        f=Face(0,0)
        f.b(0,.046,12.993,1.778,.112,2.251,'windowGrey','Upper window')
        relief(f,0,.122,12.993,1.861,2.344,'stoneDoll',.093,.134)
        relief(f,0,.156,12.993,1.677,2.166,'sash',.054,.046)
        f.b(0,.202,12.977,.068,.061,2.112,'sash','Stile')
        f.b(0,.204,13.587,1.637,.063,.069,'sash','Vent')
        f.b(0,.203,11.817,2.114,.457,.135,'stone','Sill')
    with kit('Rockefeller attic light'):
        f=Face(0,0)
        f.b(0,.075,17.54,1.357,.141,2.366,'glass','Attic')
        relief(f,0,.173,17.54,1.466,2.453,'trim',.092,.166)
        f.b(0,.199,17.54,.055,.076,2.271,'sash','Stile')
        f.b(0,.199,18.044,1.301,.07,.071,'sash','Sash')
def rail(f,w,t):
    n=round(w/1.043)
    f.b(0,t,.162,w,.297,.286,'stoneStreak','Penetrated kerb')
    f.b(0,t,.31,w,.342,.073,'stoneDoll','Coping')
    for i in range(n):
        u=((i+.5)/n-.5)*w
        snap(f,'Iron estate rail',u,t,.037,(w/n/1.035,1,1))
    for i in range(0,n+1,2):
        u=(i/n-.5)*w
        f.b(u,t,.861,.049,.053,1.428,'iron','Stanchion')
        sphere('Cap',f.p(u,t,1.551),.058,'iron',7,5)
def rear_attic(f,w):
    f.b(0,.093,16.114,w,.24,1.132,'brickDoll','Red attic')
    for z,d,h,m in ((5.618,.309,.19,'stone'),(5.796,.402,.134,'trim'),(14.724,.441,.146,'stone'),(14.877,.551,.101,'pale'),(15.036,.444,.189,'stoneDoll'),(15.228,.554,.14,'trim'),(15.41,.798,.18,'stone'),(15.632,.913,.097,'stoneDamp'),(19.162,.437,.141,'stoneDoll'),(19.399,.469,.347,'stone'),(19.796,.532,.138,'trim')):
        f.b(0,d*.358,z,w+.066,d,h,m,'Projection')
    n=round(w/.339)
    for i in range(n):
        u=((i+.5)/n-.5)*w
        f.b(u,.461,15.118,.131,.347,.244,'trim','Modillion')
        f.b(u,.569,15.033,.094,.189,.118,'stoneDoll','Scroll')
def stripe(f,x,w):
    for i in range(22):
        z=5.922+i*.404
        f.b(x,.064,z,w,.221,.398,'trim' if i%2 else 'brickDoll','Stone band')
def endcap(f,w,n,high=True):
    rear_attic(f,w)
    # Randomized vertical traces below lead flashings and the exposed window sills.
    for j in range(n):
        u=w*((j+.5)/n-.5)
        for s in (-1,1):
            f.poly([(u+s*.923,6.381),(u+s*1.051,6.377),(u+s*.977,R.uniform(5.888,6.173))],.083,.089,'stoneStreak','Sill marks')
            for k in range(3):
                a=u+s*(.439+.213*k)
                f.b(a,.144,14.574,.049,.026,.082+R.random()*.241,'stoneDamp','Weathering')
    f.b(0,.016,10.241,w-.059,.099,8.716,'brickDoll','Red brick face')
    for i in range(n):
        x=((i+.5)/n-.5)*w
        snap(f,'Rockefeller sash',x,.064,0)
        snap(f,'Rockefeller attic',x,.078,0)
        if high:snap(f,'Rockefeller attic light',x,.055,0)
        if R.random()<.67:
            for k in range(R.randint(4,12)):f.b(x,.175,13.819-.077*k,1.486,.029,.025,'lead','Blind')
    for s in (-1,1):stripe(f,s*(w*.5-.432),.913)
def gable(f,w,r):
    f.poly([(-w*.5,15.47),(w*.5,15.47),(0,15.47+r)],.003,.417,'stoneDoll','Pediment field')
    pediment(f,15.522,w,r,.584,'stone')
    roundtop(f,0,.608,15.614,1.919,1.271,.051,'windowGrey')
    arch(f,0,.682,15.612,1.919,1.277,.183,.195,'trim',17,True)
    for j in range(9):
        u=(j-4)*.414
        f.b(u,.693,15.653+.618*sqrt(1-(u/1.932)**2),.042,.049,1.222*sqrt(1-(u/1.934)**2),'sash','Casement')
    for j in (-1,1):
        for i in range(14):
            h=i/14
            f.b(j*h*(w*.5-.251),.713,15.607+r*(1-h),.147,.265,.183,'trim','Raking dentil')
    f.b(0,.551,15.491,w+.187,.795,.181,'stoneDoll','Entablature')
def entrance():
    group(K+'Gower Street • giant order')
    f=GOWER
    endcap(f,W,7,False);gable(f.offset(0,.421),9.331,2.646)
    # Convex moulding and the segmental hood inside the centre bay.
    arch(f,0,.509,11.654,1.112,.463,.157,.249,'trim',19,True)
    for j in range(32):
        u=(j-15.5)*.262
        f.b(u,.968,15.056,.127,.264,.204,'stoneDoll','Shadow dentils')
    f.b(0,.597,14.754,8.462,1.268,.378,'stone','Header')
    f.b(0,.704,15.137,8.676,1.199,.158,'trim','Lintel')
    for i in (-5,-4,-3,3,4,5):snap(f,'Rockefeller attic light',2.204*i,.046,0)
    for s in (-1,1):
        snap(f,'Rockefeller giant order',2.184*s,.74,0)
        for u in (5.607,9.198):
            f.b(s*u,.117,8.979,.871,.178,5.859,'brickBaked','Brick pier')
        for z,h,w,d,m in ((1.242,.221,2.234,.3,'stone'),(4.823,.162,2.253,.363,'trim'),(5.248,.142,2.548,.318,'pale')):
            for i in (1,2,3):
                x=i*W/7*s
                f.b(x,.131,z,w,d,h,m,'Stone sash')
        for i in (1,2,3):
            x=i*W/7*s
            q=f.offset(x)
            for a in (-1,1):
                q.b(a*1.094,.108,3.098,.131,.184,3.446,'trim','Moulded surround')
                q.b(a*.824,.162,3.543,.072,.063,1.456,'sash','Upright')
            arch(q,0,.201,3.713,.819,.712,.055,.076,'sash')
            q.poly([(-.161,4.618),(.161,4.618),(.29,5.239),(-.29,5.239)],.132,.399,'stoneDoll','Key')
        rail(f.offset(s*8.048),9.466,1.081)
    q=f.offset(0,.612)
    # The former doorway now masks the centre of the gallery exterior. No new entrance is cut.
    q.b(0,-.113,2.779,4.056,.614,5.584,'stone','Entrance recess')
    q.b(0,.205,1.506,2.661,.225,2.848,'oakEspresso','Historic doors')
    for s in (-1,1):
        q.b(s*2.466,.137,2.272,.993,1.619,4.562,'stone','Portal pier')
        for k in range(8):
            q.b(s*2.468,.992,.263+k*.497,1.083,.171,.474,'stone' if k%4 else 'stoneDoll','Ashlar')
        q.b(s*2.444,.29,4.326,1.315,1.878,.257,'trim','Impost')
        q.b(s*1.429,.44,1.766,.263,.382,3.183,'trim','Reveal')
        for k in range(3):q.b(s*.603,.354,.623+k*.878,1.076,.111,.741,'oakDark','Panel')
        barrel(q,s*.202,.442,1.327,.094,.526,'brass')
    q.b(0,.392,3.208,3.296,.391,.606,'pale','Frieze')
    tone(q,'UNIVERSITY    COLLEGE',0,.598,3.208,.179,'stoneDamp')
    roundtop(q,0,.39,3.526,1.56,1.312,.114,'darkglass')
    arch(q,0,.517,3.526,1.559,1.319,.274,.319,'stone',19,True)
    for s in (-1,1):
        for i in range(14):
            a=(i+.5)/14
            q.b(s*(1-a)*2.998,1.054,4.804+a*1.55,.119,.218,.124,'trim','Dentil')
        snap(q,'Anatomy capital',s*2.432,.77,4.203,.883)
    for i in range(9):q.rod((0,.512,3.527),(1.546*cos(i*pi/8),.512,3.527+1.297*sin(i*pi/8)),.022,'sash')
    pediment(q,4.842,6.246,1.546,1.021,'stone')
    q.b(0,.672,4.532,6.347,.872,.143,'stoneDoll','Lintel')
    q.b(0,.773,.131,3.74,1.621,.25,'step','Entrance landing')
    q.b(0,1.719,.062,3.938,.351,.133,'step','Nose')
    streetname(f,'GOWER STREET','WC1',11.86,2.853,.202,1.312)
    # Uprights on the concealed returns, downpipes and collars.
    for s in (-1,1):
        q=f.offset(s*12.188)
        cyl('Stack',q.p(0,.191,10.099),.062,18.264,'metalOld',10)
        for i in range(9):cyl('Socket',q.p(0,.193,2.394+i*2.067),.079,.088,'bronze',8)
def university():
    group(K+'University Street • Grant frontage')
    f=UNIVERSITY
    endcap(f,V,3,False)
    for i in range(4):
        u=(i-1.5)*V/3
        q=f.offset(u*.849,.214)
        q.b(0,.083,10.167,.709,.456,8.451,'trim','Giant pilaster')
        for j in range(6):q.b((j-2.5)*.108,.314,10.161,.029,.038,7.79,'stoneDoll','Fluting')
        snap(q,'Anatomy capital',0,.207,13.872,1.244)
        for j in range(3):q.b(0,.129,5.894+j*.137,1.086-j*.063,.753,.122,'stoneDoll','Base')
    gable(f.offset(0,.303),12.147,3.209)
    for i in range(3):
        u=(i-1)*V/3
        q=f.offset(u)
        if i==1:arch(q,0,.388,11.663,1.068,.398,.148,.228,'trim',11,True)
        else:pediment(q,11.671,2.046,.452,.375,'stoneDoll')
        # Retain the transparent 010 lower windows looking into the actual museum.
        for s in (-1,1):
            q.b(s*1.11,.076,3.034,.084,.219,3.224,'stone','Moulding')
            q.b(s*.793,.169,3.844,.063,.091,1.217,'sash','Vertical')
        arch(q,0,.19,3.873,.787,.603,.052,.073,'sash')
        q.poly([(-.132,4.633),(.132,4.633),(.313,5.374),(-.313,5.374)],.108,.319,'stoneDoll','Key')
        q.b(0,.142,1.461,2.392,.248,.086,'trim','Sill')
    rail(f.offset(-.308),V-.559,1.006)
    streetname(f,'UNIVERSITY ST','WC1',-5.461,2.848,.129,1.271)
    for u in (-2.129,2.156):
        q=f.offset(u)
        q.b(0,1.084,.935,2.066,.046,.748,'engSlate','Banner')
        tone(q,'Grant Museum',0,1.114,1.034,.184,'white')
        tone(q,'of Zoology      /      UCL',0,1.114,.813,.088,'gIvory')
    group(K+'University Street • long west front')
    for k,(i,j,n) in enumerate(((9,6,5),(5,4,1),(3,2,5),(1,0,3))):
        f,w=line(P[i],P[j])
        endcap(f,w,n,k in (0,2))
        if k in (1,3):gable(f.offset(0,.319),w+.165,2.78)
        if k==1:
            # Entrance portico midway along the street.
            for s in (-1,1):
                snap(f,'Rockefeller giant order',s*3.061,.698,0)
                f.b(s*3.476,.126,2.643,1.891,.528,5.332,'stone','Pier')
                for l in range(10):f.b(s*3.451,.493,.267+l*.511,1.93,.222,.475,'stoneDoll' if l%4==0 else 'pale','Block')
            f.b(0,.112,1.783,3.128,.341,3.333,'oakEspresso','Main entrance')
            for s in (-1,1):
                f.b(s*.772,.354,1.663,1.441,.092,2.899,'oakDark','Door')
                f.b(s*.793,.399,2.183,1.178,.063,1.711,'darkglass','Panel')
                barrel(f,s*.195,.369,1.311,.147,.611,'brass')
            roundtop(f,0,.35,3.34,1.818,1.653,.063,'darkglass')
            arch(f,0,.544,3.347,1.814,1.671,.416,.439,'trim',17,True)
            for z in (3.176,3.286):f.b(0,.441,z,3.727,.32,.104,'stone','Lintel')
            f.b(0,.439,5.466,5.363,.478,.505,'trim','Inscription')
            tone(f,'ROCKEFELLER   BUILDING',0,.683,5.468,.214,'stoneDamp')
            continue
        for i in range(n):
            x=((i+.5)/n-.5)*w
            # The Grant footprint returns 19.9m along University Street.
            q=f.offset(x)
            if k==0 and i<2:continue
            for s in (-1,1):
                q.b(s*1.098,.093,2.839,.182,.251,3.467,'stoneDoll','Jamb')
            q.b(0,.066,2.798,1.928,.129,3.115,'windowGrey','Ground sash')
            relief(q,0,.157,2.798,1.939,3.141,'sash',.067,.099)
            q.b(0,.17,2.793,.074,.066,3.094,'sash','Stile')
            for z in (2.764,3.789):q.b(0,.172,z,1.877,.088,.062,'sash','Meeting rail')
            arch(q,0,.193,3.513,.79,.652,.073,.081,'sash')
            q.b(0,.12,4.47,2.571,.303,.134,'trim','Hood')
        if k==2:rail(f,w-.241,.916)
        if k==3:
            for j in range(4):f.b((j-1.5)*3.553,.231,10.062,.656,.57,8.932,'trim','Pier')
    # Exposed ends of the two projecting ranges are also banded.
    for i,j in ((10,9),(6,5),(4,3),(2,1)):
        a,b=P[i],P[j];f,w=line(a,b)
        for k in range(22):
            f.b(0,.041,5.921+k*.403,w,.136,.396,'trim' if k%2 else 'brickDoll','Banded return')
        for k in range(11):f.b(0,.044,.384+k*.466,w,.151,.447,'stone','Rusticated return')
        for z in (5.517,5.783,14.741,15.433,19.618):f.b(0,.119,z,w+.323,.356,.149,'stoneDoll','Return sill')
    group(K+'Lead roof and additions')
    # Composite DSM varies from 21.8m edges to plant rooms around 24m.
    for x,y,w,d,h in ((63.84,-91.121,22.764,9.418,1.503),(59.511,-105.546,14.158,16.655,1.475),(58.721,-118.707,14.897,8.384,1.519),(59.852,-133.588,14.096,16.66,1.453),(59.614,-147.123,18.911,10.672,2.071)):
        box('Roof room',(x,y,20.251+h*.5),(w,d,h),'brickDoll',-.034)
        box('Roof flashing',(x,y,20.334+h),(w+.26,d+.24,.168),'lead',-.034)
        plant(x,y,20.437+h,min(w*.73,8.763),min(d*.83,9.882),1.852)
    for a,b in ((P[12],P[11]),(P[11],P[10]),(P[9],P[6]),(P[3],P[2])):
        f,w=line(a,b)
        for i in range(1+round(w/1.872)):
            x=(i/round(w/1.872)-.5)*w
            f.b(x,-.261,20.714,.042,.04,1.089,'lead','Roof rail')
        for h in (20.708,21.215):f.b(0,-.261,h,w+.062,.037,.041,'lead','Guard')
def views():
    camera(416,'Rockefeller • University Street and Gower Street',(35.537,-68.614,1.574),(55.68,-90.645,9.875),22)
    camera(417,'Grant Museum • from Gower Street',(87.246,-69.197,1.633),(64.483,-85.52,9.828),22)
    camera(418,'University Street • the medical school',(38.561,-103.773,1.682),(49.234,-118.539,7.484),22)
def build():
    if not any(k[0]=='Eng · Anatomy capital' for k in geo.DATA):corinthian()
    column();entrance();university();views()
