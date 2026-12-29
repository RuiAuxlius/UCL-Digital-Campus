"""Independent ray-plane comparison. Master camera solutions from survey/portico.json.
Image coordinates in full-resolution originals, with April crop offsets in this file.
"""
from pathlib import Path
import json
from math import sqrt,sin,cos
D=Path(__file__).resolve().parents[1]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(v):
    k=1/sqrt(dot(v,v));return tuple(x*k for x in v)
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def plus(a,b,k):return tuple(x+k*y for x,y in zip(a,b))
class Cal:
    def __init__(self,camera,dims):
        self.eye=camera['eye']
        v=unit(plus(camera['target'],self.eye,-1))
        u=unit(cross(v,(0,0,1)));w=cross(u,v)
        r=camera.get('roll',0)
        self.u=plus(tuple(x*cos(r) for x in u),w,sin(r))
        self.v=v
        self.w=plus(tuple(x*cos(r) for x in w),u,-sin(r))
        self.a,self.b=map(float,dims);self.k=self.a*camera['lens']/36
        self.x=self.a*.5;self.y=self.b*.5+self.a*camera.get('sy',camera.get('shift',0))
    def point(self,x,y,t=0):
        r=plus(plus(self.v,self.u,(x-self.x)/self.k),self.w,(self.y-y)/self.k)
        p=plus(self.eye,r,(6.59-t-self.eye[1])/r[1])
        return (p[0],p[2])
    def project(self,x,t,z):
        p=plus((x,6.59-t,z),self.eye,-1)
        d=dot(self.v,p)
        return self.x+self.k*dot(self.u,p)/d,self.y-self.k*dot(self.w,p)/d
cams=json.loads((D/'survey/portico.json').read_text())['views']
APR=Cal(cams['April'],(4032,3024))
TWO=Cal(cams['002'],(2048,1365))
def pp(src,xoff,yoff,title,pts,t=0):
    xy=[src.point(x+xoff,y+yoff,t)for x,y in pts]
    print(title,['%.3f,%.3f'%(x,z)for x,z in xy], ' • '.join('%.3f'%(xy[i][0]-xy[i-1][0])for i in range(1,len(xy))))
def measurements():
    def n(*a):pp(APR,0,1180,*a)
    def s(*a):pp(APR,3300,1160,*a)
    n('North · pilots',[(122,287),(405,287),(691,287),(977,287)],.142)
    s('South · pilots',[(116,286),(425,286),(731,286)],.142)
    n('North · copper',[(228,114),(496,114),(766,113),(1039,110)],-.087)
    s('South · copper',[(46,102),(342,101),(638,98)],-.087)
    for t in (-.22,0.,.285):n('North · upper glazing',[(232,555),(526,553),(810,554)],t)
    for t in (-.22,0.,.285):s('South · upper glazing',[(285,560),(592,560)],t)
    n('North · ground glazing',[(179,992)],-.132)
    n('North · hood',[(447,394),(623,394)],.378)
    n('North · architrave',[(466,452),(600,452)],.082)
    n('North · visible surround',[(489,442),(583,442)],-.048)
    n('North · glass',[(499,450),(580,450)],-.132)
    n('North · pilot width',[(375,331),(431,331)],.14)
    s('South · pilot width',[(396,331),(454,331)],.14)
    n('North · plaque width',[(471,114),(518,114)],-.044)
    n('North · fascia',[(528,q)for q in [75,82,96,127,131]],-.046)
    n('North · crown face',[(528,q)for q in [128,136,144,150,161]],.523)
    n('North · bed',[(528,q)for q in [127,143,154,165,169,197,205,211,218,228,240,250,255,261,267,287]],.091)
    n('North · anta',[(405,q)for q in [247,252,258,265,270,287]],.204)
    n('North · glazing',[(528,q)for q in [440,449,500,550,600,650,658]],-.135)
    n('North · sill',[(528,q)for q in [662,667,673,682,738,742,750]],.124)
    n('North · string',[(502,q)for q in [744,750,756,759,766,770,777,780,799,813,821,827,861]],.132)
    n('North · garlands',[(50,801),(146,801),(244,801),(342,801),(439,801),(536,801)],.157)
    pp(TWO,0,510,'002 · copper',[(41,277),(233,277)],-.074)
    pp(TWO,0,510,'002 · posts',[(11,405),(205,405)],.15)
    pp(TWO,0,510,'002 · window',[(100,582)],-.089)
    pp(TWO,1730,496,'002 · copper',[(89,296),(282,296)],-.074)
    pp(TWO,1730,496,'002 · posts',[(119,410),(313,410)],.15)
    pp(TWO,1730,496,'002 · window',[(201,602)],-.089)

# Centres of the upper meeting rails, masonry caps, copper ribs and beads.
# Native image x, y are recorded inside the two disjoint inspection rectangles.
BANK={
    -1:{'rib':[(1039,108),(767,110),(496,113),(228,114)],
        'anta':[(976,267),(690,269),(404,269),(122,272)],
        'hood':[None,(826,391),(534,393),(248,395)],
        'bar':[None,None,(530,551),(244,549)],
        'sill':[None,(810,659),(520,661),(233,663)]},
     1:{'rib':[(48,101),(343,100),(638,98)],
        'anta':[(117,266),(426,265),(730,265)],
        'hood':[None,(281,395),(593,394)],
        'bar':[None,(288,560),(600,558)],
        'sill':[None,(294,678),(609,677)]}}
def point_in_crop(s,x,t,z):
    u,v=APR.project(x,t,z)
    return u-(3300 if s>0 else 0),v-(1160 if s>0 else 1180)
def points(s,model='initial'):
    if model=='stage':
        d=(39.35+s*.5)/11
        return [s*(12+d*(i+.5))for i in range(5)],[s*(12+d*(1+i))for i in range(4)]
    a,b=(13.234,3.58) if model=='initial'else model
    return [s*(a+b*i)for i in range(5)],[s*(a+b*(.5+i)) for i in range(4)]
# Old 008 spandrel inset, pilaster, hood flashing, 3/5 meeting rail,
# sill lip. Each datum is read from the central section in wings.py.
PRIOR=dict(rib=(.2165,13.44),anta=(.217,11.466),hood=(.4195,9.987),bar=(-.063,8.2784),sill=(.210,6.5065))
CURRENT=dict(rib=(-1.749,14.015),anta=(.248,11.501),hood=(.464*.552,9.917),bar=(-.076,8.005),sill=(.168,6.571))
SECOND={
    -1:{'rib':[(232,277),(41,277)],'anta':[(203,390),(10,389)],
        'hood':[None,(103,476)],'sill':[None,(106,657)]},
     1:{'rib':[(90,291),(281,291)],'anta':[(118,410),(313,410)],
        'hood':[None,(216,493)],'sill':[None,(211,675)]}}
V1=dict(rib=(-1.748,14.015),anta=(.208,11.501),hood=(.464,9.917),bar=(-.067,8.006),sill=(.224,6.571))
def errors(prof=V1,model='initial',bank=BANK):
    out=[]
    for s in (-1,1):
        windows,pilots=points(s,model)
        for label,pts in bank[s].items():
            for i,obs in enumerate(pts):
                if obs is None:continue
                if label in ('rib','anta'):x=pilots[i]
                else:x=windows[i]
                if label=='rib' and model=='stage':x-=.028
                if bank is SECOND:
                    u,v=TWO.project(x,*prof[label])
                    p=(u-1730,v-496) if s>0 else (u,v-510)
                else:
                    p=point_in_crop(s,x,*prof[label])
                err=(p[0]-obs[0],p[1]-obs[1])
                out.append((s,label,i,obs,p,err))
    return out
def show(e):
    for s in (-1,1):
        for k in BANK[s]:
            q=[v[-1]for v in e if v[0]==s and v[1]==k]
            print(s,k,' '.join('%+.1f,%+.1f'%x for x in q))
def make_report():
    import statistics,sys
    sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
    import cornice
    q=cornice.Run(1,12,51.85,17.22)
    spacing=(q.bays[0],q.pitch)
    def stats(res,W):
        ds=[sqrt(a*a+b*b)for *_,(a,b)in res]
        return dict(n=len(ds),rms_px=round(sqrt(sum(d*d for d in ds)/len(ds)),2),
                median_px=round(statistics.median(ds),2),max_px=round(max(ds),2),pixel_width=W)
    def compare(bank,name,size,crops):
        old=errors(PRIOR,'stage',bank)
        new=errors(CURRENT,spacing,bank)
        raw=[]
        for j,(s,k,i,obs,proj,delta)in enumerate(new):
            prior=old[j]
            assert prior[:4]==(s,k,i,obs)
            x0,y0=crops['North'if s<0 else 'South']
            def world(v):
                return [round(a+b,2)for a,b in zip(v,(x0,y0))]
            raw.append(dict(side='North' if s<0 else 'South',datum=k,bay_index=i,
                       picked=world(obs),previous=world(prior[4]),new=world(proj)))
        return dict(camera=name,previous=stats(old,size),new=stats(new,size),landmarks=raw)
    # Optical registration is inherited from the portico. These are image
    # coordinates. They are not millimetres of absolute accuracy on site.
    result=dict(geometry=dict(centre_of_first_sash=spacing[0],pitch=spacing[1],
                original_section=PRIOR,new_section=CURRENT),
                reference='survey/portico.json',
                notes='Pixels, Euclidean distance in the native file. Front facade points only. April informed the design. The other photo also informed the design. Neither is a blind test.',
                April=compare(BANK,'April',4032,dict(North=(0,1180),South=(3300,1160))),
                Neilcott=compare(SECOND,'002',2048,dict(North=(0,510),South=(1730,496))))
    return result
if __name__=='__main__':
    import sys
    if '--study' in sys.argv:measurements()
    result=make_report()
    for k in ('April','Neilcott'):
        print(k,result[k]['previous'],'→',result[k]['new'])
    if '--write' in sys.argv:
        (D/'research/cornice_fit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
