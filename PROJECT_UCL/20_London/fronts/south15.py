"""South Gate, 1923 | South Quad. See south15.md for the evidence log."""
from south15_parts import *
from south15_edit import adjust,REROUTE,reroute_eyes

name='South Gate'
base='Gower 1923'
ang=0.
foot=[AXIS,(76.20,-65.38),(76.15,-27.74),(73.33,-27.75),(73.33,-65.36)]
REPLACE=['South Gate • 1923','South Gate range']
HIDE_OBJECTS=['Screen • brass','Flute • metalOld','Rear sash • glass.006','Frame • sash.002']
CUTS=[
    # The old material mesh holds seven distinct solids; only two extend
    # across the whole western service court. Preserve the Anatomy foyer.
    dict(objects=['Upper Anatomy • stockUmber'],box=(11.,17.9,1.8,25.,19.6,11.3)),
    dict(objects=['Casement • lead','Air handling plant • aluminiumPewter.003','Louvre • steel.002',
                  'Plant frame • brushedMetal.002','Fan shadow • iron.003'],box=(.01,17.,.5,21.6,40.,25.)),
    dict(objects=['Portland stone • stone'],box=(4.76,-.22,4.7,4.97,.1,4.79))
]
def build():
    import south15_portal as portal
    import south15_shell as shell
    import south15_court as court
    RAND.seed(1923)
    portal.carving()
    portal.fanlight()
    portal.oak()
    portal.pavement()
    shell.build()
    court.build()
    import south15_street
    south15_street.build()
def cameras():
    return [
        (2400,'South Gate | Gower Street',(-.41,-4.41,1.554),(.01,.12,2.286),19.9),
        (2401,'South Gate | Chiselled date',(.33,-2.783,1.96),(.00,-.048,3.748),39.5),
        (2402,'South Gate | Anatomy and Chadwick',(-5.022,-4.014,1.561),(.125,.087,3.097),18.76),
        (2403,'South Gate | Open leaves',(-.12,-1.26,1.607),(.268,.81,1.45),21.),
        (2404,'South Gate | Bronze and oak',(-.13,.429,1.581),(.68,.757,1.703),25.),
        (2405,'South Gate | Looking back',(.11,2.516,1.67),(.03,.062,1.55),23.),
        (2406,'South Gate | Covered passage',(-.156,3.125,1.626),(.28,12.775,1.7),20.),
        (2407,'South Gate | Inner light',(.273,14.059,1.645),(-.416,20.672,1.841),20.),
        (2408,'South Gate | South Quad return',(-.93,21.526,1.628),(.16,16.685,2.368),18.),
        (2409,'South Gate | Service court',(-.927,24.103,1.627),(-.66,34.65,2.655),19.),
        (2410,'South Gate | The south yard',(-1.645,38.87,1.65),(-.06,31.75,3.242),19.),
        (2411,'Anatomy Yard | 2014 screen',(38.79,32.81,1.69),(39.20,18.972,5.02),21.7),
        (2412,'Anatomy Yard | Pressed aluminium',(39.77,22.68,2.795),(38.32,19.641,4.84),23.),
        (2413,'South Gate | Anatomy frontage',(8.43,-16.887,1.716),(.275,.112,5.647),23.),
        (2414,'South Gate | 2020 photo axis',(.17803,-4.2593,1.19165),(-.0830,0.,2.05),14.626)
    ]
def lights():
    a=[]
    for i,y in enumerate([1.737,5.935,10.133,14.331]):
        a.append(('South Gate • covered passage '+str(i+1),(0.,y,2.904),.27,1.18,31.,(1.,.917,.806)))
    a.append(('South Gate • outside light',(-.165,17.147,2.91),.58,.37,21.,(1.,.913,.816)))
    a.append(('Anatomy Yard • screen apron',(37.983,19.509,2.197),.625,.226,17.,(1.,.876,.788)))
    return a


def routes_from(info):
    """Only installed after route 353 is on its new alignment.
    The return walk uses its already-clear approach in reverse; no
    additional pad, endpoint or excursion into the Gower carriageway.
    """
    title=next(k for k,t in info['tracks'].items() if int(t['id'])==353)
    q=info['routes'][title]
    assert abs(q[0][0]-X)<.02 and abs(q[12][1]+11.555)<.1
    path=q[:13][::-1]  # routes_from uses the campus frame.
    return [(2415,'South Quad • back to Gower Street through South Gate',path,21.6)]

