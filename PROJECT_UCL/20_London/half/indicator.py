"""Bar / beat repeater • six small housings, one group per switchable bar.
An interpretation for this arrangement. Amber counts bars, green the beat."""
import math
import geo as g
DIGITS=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
PARTS=[(i,j) for i in range(3)for j in 'abcdefg'
       if any(j in DIGITS[n]for n in ([0,1,2] if i==0 else list(range(10))if i==1 else [1,2,3,4]))]
def bit(k,b):
    i,j=PARTS[k];bar=b//4+1
    d=(bar//10,bar%10,b%4+1)
    return int(j in DIGITS[d[i]])
def line(f,x,y,z,length,along,dye,thickness=.004):
    # Mitres remain visible under a macro lens.
    a=length*.5;u=thickness*.5
    outline=[(-a,0),(-a+u,-u),(a-u,-u),(a,0),(a-u,u),(-a+u,u)]
    def point(i,j,v):
        if not along:i,j=-j,i
        return (x+i,y+v,z+j)
    f.surface([point(i,j,v)for v in (.00063,0)for i,j in outline],g.ends(6),dye,'LED')
def screen(f):
    # BAR  01  ·  1     TEMPO 080     using only hard geometry
    base=g.GROUP
    def parts(x,z,w):
        return ((x,z+w,True),(x+w*.5,z+w*.5,False),(x+w*.5,z-w*.5,False),(x,z-w,True),
            (x-w*.5,z-w*.5,False),(x-w*.5,z+w*.5,False),(x,z,True))
    f.box(0,-.024,.081,.371,.002,.0015,'pkBrushedSteel')
    for i in range(4):
        f.rr(-.144+.033*i,-.025,.096,.025,.002,.005,.002,'pkAmberLED'if i==0 else 'pkSlateSteel',2)
    for i in range(9):
        f.box(.099+i*.009,-.026,-.077+.003*(i%4),.004,.002,.015+.006*(i%4),'pkSlateSteel')
    for k,(i,j)in enumerate(PARTS):
        x=(-.146,-.078,.049)[i];u,v,r=parts(x,.005,.044)[ord(j)-97]
        line(f,u,-.0243,v,.0412,r,'pkBlackSteel',.008)
        g.group('86    Repeater / %02d • '%k+('Tens','Ones','Beat')[i]+' '+j)
        line(f,u,-.0251,v,.0399,r,'pkMintLED'if i==2 else 'pkAmberLED',.0062)
        g.group(base)
    for z in (-.012,.022):
        f.box(-.009,-.0249,z,.006,.002,.006,'pkIvory')
    for i,n in enumerate((0,8,0)):
        for j in DIGITS[n]:
            u,v,r=parts(.116+i*.026,.002,.015)[ord(j)-97]
            line(f,u,-.025,v,.014,r,'pkIvory',.0022)
    for x,w in [(-.099,.13),(.047,.041),(.147,.064)]:
        f.box(x,-.025,.065,w,.002,.0017,'orGrip')
    for i in range(16):
        f.box(-.167+i*.015,-.025,-.076,.012,.002,.005,'pkMintLED'if i in (0,4,8,12)else 'pkSlateSteel')
def animate(track):
    import numpy as np
    from fastcurves import curves
    count=0
    for o in list(track.all_objects):
        assert o.type=='MESH'
        k=int(o.users_collection[0].name.split(' • ')[0])
        o['Trigger']=k;o['Screen']='bar × beat'
        ts=np.arange(1,1441,18,dtype='f4')
        vs=np.array([1-bit(k,b) for b in range(len(ts))],dtype='f4')
        for curve in curves(o,ts,dict(hide_render=vs,hide_viewport=vs),'Cue • '+o.name):
            for pt in curve.keyframe_points:pt.interpolation='CONSTANT'
        count+=1
    assert count==len(PARTS)
    return count
