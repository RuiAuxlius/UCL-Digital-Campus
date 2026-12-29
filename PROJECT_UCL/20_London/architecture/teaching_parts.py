"""Metric rooms and reusable academic fittings with XY and elevation origins."""
from north_parts import *
from math import ceil,sqrt
class Room(Frame):
    def __init__(self,x=0,y=0,a=0,z=0):
        super().__init__(x,y,a);self.z=z
    def p(self,x,y,z=0):return super().p(x,y,self.z+z)
    def poly(self,n,pts,z,Z,m,b=0):
        super().poly(n,pts,self.z+z,self.z+Z,m,b)
    def at(self,x=0,y=0,a=0,z=0):
        return Room(*self.xy(x,y),self.a+a,self.z+z)
    def wall(self,x,X,y,z,Z,m,openings=(),d=.139):
        for u,w,h in sorted(openings):
            self.slab('Partition',x,u-w*.5,y-d*.5,y+d*.5,z,Z,m)
            self.slab('Lintel',u-w*.5,u+w*.5,y-d*.5,y+d*.5,z+h,Z,m)
            x=u+w*.5
        self.slab('Partition',x,X,y-d*.5,y+d*.5,z,Z,m)
    def dado(self,x,X,y=.0,m='tInk',h=.113):
        self.b('Skirting',.5*(x+X),y,.5*h,X-x,.03,h,m,.002)
    def panel(self,x,y,z,w,h,m='tBoard',edge='eChrome',d=.026):
        self.b('Panel',x,y,z,w,d,h,m)
        frame(self,x,y-.012,z,w+.028,d+.023,h+.023,.024,edge,.002)
O=Room();T=pi*.5
W='wallIvory';J='brushedMetal';I='tInk';F='tForest';A='tBoard';P='tParchment'
def hall_door(f,w,title,number,colour=F,small=False,open=True,glazed=False,single=False):
    """Looking into a room. Hinges sit behind the architrave when doors are open."""
    h=2.179
    frame(f,0,.003,1.121,w+.168,.221,2.244,.079,A,.005,bottom=False,n='Frame')
    for s in((-1,) if single else (-1,1)):
        a=f.at(s*w*.5,0,-s*1.504 if open else 0)
        l=w/(1 if single else 2);x=-s*l*.5
        a.b('Kick',x,0,.302,l-.014,.059,.602,colour,.003)
        a.b('Lower rail',x,0,.802,l-.014,.064,.607,colour,.003)
        a.b('Handle',x,0,1.167,l-.014,.067,.218,colour,.004)
        a.b('Head',x,0,h-.071,l-.014,.067,.132,colour,.003)
        for v in(-1,1):
            a.b('Stile',x+v*(l*.5-.081),0,1.601,.149,.064,.96,colour,.004)
        for z,H in ((1.636,.782),(.642,.691)):
            if z<1 and not small:continue
            if z<1:
                # The two slim lower faux panes are privacy glass in a timber leaf.
                a.b('Obscure light',x,-.036,z,.146,.021,H,'glass')
                a.b('Obscure light',x,.036,z,.146,.021,H,'glass')
            else:
                if small:
                    for v in (-1,1):a.b('Fill',x+v*(l*.25-.028),0,1.629,l*.5-.189,.058,.834,colour,.004)
                screen(a,x,-.003,z,.158 if small else l-.297,H,1,1,J,'clearPane' if glazed or not small else 'nOpal',.019)
        for v in(-1,1):
            xx=x-s*(.5*l-.079)
            a.rod('Satin pull',(xx,.109*v,.896),(xx,.109*v,1.28),.021,J,8)
            for z in (.904,1.273):a.rod('Return',(xx,.032*v,z),(xx,.12*v,z),.018,J)
            a.b('Protection',x,.039*v,.064,l-.048,.013,.124,J,.003)
        a.b('Closer',x,.057,2.093,.271,.09,.076,J)
    f.b('Name plate',.5*w+.387,-.105,1.489,.469,.042,.236,'tDeep',.004)
    f.txt(number,.5*w+.387,-.128,1.535,.094)
    f.txt(title,.5*w+.387,-.128,1.433,.035)
    f.b('Over door',0,-.114,2.278,.564,.031,.142,I,.003)
    f.txt(number,0,-.132,2.278,.086)
def daylight(f,x,y,z,w,h,n=2,blind=False):
    f.b('Backlight',x,y+.093,z,w+.045,.088,h+.061,'eSky')
    screen(f,x,y,z,w,h,n,2,'nWash','clearPane',.042)
    frame(f,x,y-.042,z,w+.197,.184,h+.179,.104,'nBone',.004)
    f.b('Meeting rail',x,y-.093,z,w+.044,.067,.081,A,.003)
    f.b('Sill',x,y-.078,z-h/2-.081,w+.313,.442,.094,'nWash',.007)
    if blind:
        for j in range(9):f.b('Louvre',x,y-.143,z+h/2-.024-.061*j,w-.011,.071,.052,'nLino')
def radiator(f,x,w,h=.565):
    f.b('Radiator',x,-.091,.417,w,.099,h,'nBone',.003)
    n=max(6,round(w/.064))
    for j in range(n):f.b('Fin',x+(j+.5-n*.5)*w/n,-.136,.417,.034,.077,h+.015,A,.005)
    for s in (-1,1):
        u=x+s*(w*.5+.039)
        f.path('Pipe',[(u,-.117,.0),(u,-.117,.188),(x+s*w*.451,-.117,.188)],.014,J,6)
        f.col('Valve',u,-.117,.22,.023,.08,J,8)
def strip(f,x,y,z,w=.197,d=1.476,m='opalWarm'):
    f.b('Luminaire',x,y,z-.052,w+.061,d+.081,.092,J,.004)
    f.b('Diffuser',x,y,z-.104,w,d,.041,m,.008)
def notice(f,title,width=2.278,seed=0,base='tCivic'):
    rng=Random(137+seed)
    f.panel(0,-.038,1.574,width,1.12,base,'nSand',.043)
    f.b('Pin board',0,-.072,2.251,width+.041,.094,.192,'tDeep',.004)
    f.txt(title,0,-.123,2.239,.116)
    n=int((width-.129)/.278)
    for j in range(n):
        for k in range(2):
            if (4*j+3*k+seed)%13==2:continue
            q=f.at((j+.5-n*.5)*.279,-.073,z=1.353+k*.471+rng.uniform(-.057,.047))
            c=rng.choice(('nBone','nWash','ePearl','tGilt','tMist','ePearl'))
            h=rng.uniform(.327,.413)
            q.b('Notice',0,0,0,.247,.006,h,c)
            q.rod('Tag',(.01,-.015,h*.5-.029),(.01,.013,h*.5-.029),.011,'tRose',6)
            q.b('Masthead',-.015,-.007,h*.5-.061,.184,.004,.023,rng.choice(('tPlum','tInk','tAqua')))
            for i in range(4):
                w=rng.uniform(.092,.186)
                q.b('Text',-.103+w*.5,-.006,.045-.026*i,w,.005,.006,'nIron')
            if (j+k)%2:q.b('Illustration',0,-.009,-.093,.172,.003,.056,'tAqua')
def podium(f,x,y,z=0,m='tMist'):
    q=f.at(x,y,z=z)
    q.b('Lectern',0,0,.513,1.105,.611,.912,m,.016)
    q.b('Surface',0,0,.992,1.213,.683,.056,A,.008)
    q.b('Toe',0,0,.095,.989,.522,.12,I)
    for j in range(8):q.b('Vent',.228,-.306,.243+j*.033,.381,.018,.012,I)
    q.b('Monitor',.067,.053,1.307,.638,.042,.387,I,.008)
    q.b('Leg',.037,.024,1.148,.057,.064,.261,J)
    q.b('Keyboard',.012,-.197,1.044,.413,.144,.043,I,.004)
    q.path('Microphone',[(-.419,-.081,1.023),(-.431,-.026,1.256),(-.429,-.167,1.349)],.009,I)
    q.b('Head',-.427,-.176,1.367,.041,.083,.043,'nIron',.011)
    for s in(-1,1):q.b('Laptop input',.432+.082*s,-.108,1.028,.058,.082,.023,'nIron',.004)
def taskchair(f,x,y,r=0,m='tInk',scale=1):
    f.ins('Tutorial • chair '+m,x,y,0,r,s=scale)
def prototypes():
    for m in ('tInk','tCivic','tAqua','tRose','tSage','tPlum'):
        with g.prototype('Tutorial • chair '+m):
            for i in range(5):
                p=O.at(a=tau*i/5)
                p.rod('Leg',(0,0,.167),(.292,0,.064),.022,'nIron')
                p.rod('Caster',(.29,-.031,.049),(.29,.029,.049),.044,'nIron',9)
            O.col('Piston',0,0,.282,.042,.367,J)
            O.b('Cushion',0,0,.467,.482,.487,.086,m,.029)
            O.b('Back',0,.255,.78,.476,.088,.493,m,.031)
            O.rod('Back rest',(0,.133,.42),(0,.26,.822),.034,'nIron',7)
            for s in(-1,1):
                O.path('Arm',[(s*.191,0,.427),(s*.271,0,.452),(s*.269,.017,.682),(s*.21,.056,.711)],.019,J)
                O.b('Armrest',s*.264,.012,.702,.078,.327,.052,I,.014)
    with g.prototype('Tutorial • desktop PC'):
        O.b('Column',0,0,.211,.067,.059,.367,I)
        O.b('Base',0,0,.023,.226,.192,.046,I,.012)
        O.b('Monitor',0,0,.369,.587,.064,.375,I,.011)
        O.b('Display',0,-.035,.375,.559,.012,.328,'tCivic')
        O.b('Caption',.168,-.043,.494,.196,.009,.071,'tPlum')
        O.txt('UCL',.208,-.05,.491,.049)
        O.b('Login window',-.02,-.046,.356,.192,.003,.124,'nWash')
        O.b('Login',-.025,-.05,.342,.154,.006,.023,'nBlue')
        O.b('Keyboard',-.058,-.25,.018,.436,.136,.036,I,.008)
        O.b('Mouse',.252,-.293,.027,.057,.089,.054,'tInk',.017)
        for j in range(4):O.b('Keys',-.056,-.287+.026*j,.036,.412,.015,.005,'nRock')
        O.path('Cable',[(.241,-.249,.021),(.297,-.172,.017),(.298,-.031,.015),(.118,.126,.016),(-.381,.142,.014)],.006,I,5)
    with g.prototype('Tutorial • stack of books'):
        col=('tCivic','nPlum','nLino','nSand')
        for j in range(4):
            q=O.at(.009*sin(1.83*j),.005*j,.071*cos(j),.038*j)
            q.b('Pages',0,0,.019,.181,.249,.036,'nCast',.003)
            for z in(.002,.037):q.b('Cover',0,0,z,.197,.263,.005,col[j])
            q.b('Spine',-.092,0,.02,.013,.261,.041,col[j],.002)
    for k in range(3):
        rng=Random(352+k)
        with g.prototype('Tutorial • books '+str(k)):
            x=-.418
            while x<.387:
                w=rng.uniform(.026,.062);h=rng.uniform(.188,.304)
                m=rng.choice(('nWash','tInk','nAqua','tRose','tKey','tCivic','nSand','nMine','nIron'))
                y=rng.uniform(-.042,.0)
                O.b('Cover',x+w*.5,y,h*.5,w-.003,.177,h,m,.002)
                O.b('Imprint',x+w*.5,y-.091,h*.721,w*.85,.007,.031,'nFlor')
                if x<.014:O.b('Dewey',x+w*.5,y-.092,.044,w*.81,.008,.023,'ePearl')
                x+=w
def bookcase(f,x,y,n=3,shelves=5,m='oakMid'):
    w=.937*n;h=.172+.347*shelves
    f.b('Back',x,y+.142,h*.5,w,.047,h-.03,m)
    for j in range(shelves+1):f.b('Shelf',x,y,.085+.347*j,w+.055,.371,.029,m,.004)
    for j in range(n+1):f.b('Side',x+(j-n*.5)*.937,y,h*.5,.048,.367,h,m,.006)
    for j in range(n):
        for i in range(shelves):f.ins('Tutorial • books '+str((i+j)%3),x+(j+.5-n*.5)*.937,y-.054,.098+.347*i,r=.015*sin(j+i))
    f.b('Cap',x,y,h-.009,w+.167,.439,.059,m,.007)
def desk(f,x,y,w,d,h=.762,m='oakLight',colour='tWire'):
    q=f.at(x,y)
    q.b('Top',0,0,h-.024,w,d,.049,m,.006)
    q.b('Apron',0,0,h-.071,w-.07,d-.048,.049,colour,.003)
    for i in(-1,1):
        for j in(-1,1):q.b('Leg',i*(w*.5-.067),j*(d*.5-.076),(h-.068)*.5,.044,.044,h-.068,colour,.003)
