"""20 Bedford Way · Building 014. See ioe14.md for survey, photographs and limits."""
from form import *
from ioe14_parts import *
name='Institute of Education'
base='Bedford'
SPLIT=True
REPLACE=['01 • Lasdun spine and tower joints','02 • Bronze teaching bays',
         '04 • Bedford Way and split-level concourse','wet joints, soffits and panels']
# The old hallway shared several batches with the Newsam study stair. Preserve
# every library part west of the A/B concourse before substituting this room.
CUTS=[dict(objects=['Spine beam • bwSlab','Lower rail • stSnow','Timber bead • bwBeech','Boss • stSteel',
                    'Stair plate • bwDoor','Recessed wall • stSalt','Frame • bwWalnut','Mount • stIvory.001',
                    'Paper • bwOcean','Line print • bwPale','Paper • bwMerlot','Paper • bwTweed'],
           box=(*xyz0(351.,208.,-.5),*xyz0(391.,234.,8.5)))]
HIDE_OBJECTS=[]
def build():
    import ioe14_stair,ioe14_hall,ioe14_front
    ioe14_stair.main(SPLIT)
    ioe14_hall.main(SPLIT)
    ioe14_front.main()

def reroute_eyes(key,points,raw_points=False):
    """Replace only the approach, splice to the original library or café route.

    Same frame count, same first and last coordinates, same local transform.
    The eye follows the pitch line of the stair, not each individual nosing.
    """
    import numpy as np
    k=int(key)
    if k not in (104,1193,1182):return points
    raw=np.asarray(points)
    arr=raw.astype('f8').copy()
    world=arr+[X0,Y0,0.]
    join=(370.33,229.577,1.70) if k==1182 else (358.787,212.173,5.531)
    j=int(np.argmin(np.linalg.norm(world-join,axis=1)))
    if (j<6 and not raw_points) or np.linalg.norm(world[j]-join)>.25:raise ValueError(('Wrong IOE route origin',k,j,world[j],join))
    lower,_,Z1,Z2=section(SPLIT)
    h=L3+1.62;u=L4+1.62;r=Z1+1.62;s=Z2+1.62
    p=[tuple(world[0]),(372.864,239.52,h),(373.764,238.84,h),
       (379.608,238.84,h),(380.238,238.58,h),(380.566,237.85,h),
       (380.566,235.838,h+.012),(380.566,232.457,h+.011),(380.566,229.507,h)]
    if k==1182:
        p.extend([(380.192,229.031,h),(379.535,228.834,h),(373.34,228.91,h),(371.647,229.193,h)])
    else:
        if SPLIT:
            p.extend([(380.928,228.902,h),(381.779,228.228,h),(381.911,227.498,h),
                      (381.911,226.9,h),(381.911,225.10,lower+1.62),
                      (382.08,224.747,lower+1.62),(382.644,224.299,lower+1.62)])
            h=lower+1.62
        else:
            p.extend([(381.059,228.693,h),(382.731,227.369,h),(385.624,225.388,h)])
        p.extend([(388.817,223.138,h),(389.579,222.451,h),(389.883,221.781,h),
                  (389.883,219.91,h),(389.883,218.11,r),(389.883,216.767,r),
                  (389.713,216.308,r),(389.346,215.951,r),(388.906,215.833,r),
                  (385.855,215.833,r),(382.255,215.833,s),
                  (378.927,215.833,s),(378.435,215.969,s),(378.073,216.301,s),
                  (377.917,216.736,s),(377.917,217.81,s),(377.917,219.61,u),
                  (377.917,220.779,u),(377.798,221.092,u),(377.44,221.352,u),
                  (376.583,221.511,u),(375.411,221.017,u),(375.116,220.227,u),
                  (375.048,216.108,u),(374.817,214.951,u),(373.853,213.613,u),
                  (372.588,212.436,u),(371.289,212.173,u)])
    p=np.array([*p,world[j]],dtype='f8')
    if raw_points:
        out=np.vstack([p[:-1]-[X0,Y0,0.],raw[j:]])
        out[0]=raw[0]
        return out
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    q=np.linspace(0.,d[-1],j+1)
    arr[:j+1]=np.column_stack([np.interp(q,d,col)for col in p.T])-[X0,Y0,0.]
    arr[[0,j,-1]]=raw[[0,j,-1]]
    return arr.astype(raw.dtype,copy=False)

def view(eye,aim,mm):
    return xyz0(*eye),xyz0(*aim),float(mm)
REFRAME={
 64:view((393.648,251.95,2.19),(378.261,234.169,8.38),23),
 65:view((381.047,228.084,1.7),(384.89,218.324,2.492),22)}
def cameras():
    low,_,Z1,Z2=section(SPLIT)
    return [(k,t,*view(p,q,f)) for k,t,p,q,f in [
     (2300,'20 Bedford Way • reception',(380.566,233.009,1.712),(382.995,224.896,1.79),21),
     (2301,'Lasdun • first landing',(388.621,222.593,low+1.62),(387.681,217.167,Z1+1.115),23),
     (2302,'A to B • folded stair',(389.58,216.011,Z1+1.62),(381.739,216.761,Z2+1.457),23),
     (2303,'IOE Library • West concourse',(373.901,212.17,5.53),(361.748,212.502,5.399),25),
     (2304,'Level four • down to Bedford',(378.987,221.619,5.53),(380.085,216.094,3.48),21),
     (2305,'Bedford Way • doors',(379.135,245.596,1.706),(381.519,234.915,2.674),27),
     (2306,'Spine • rising cores',(408.347,252.495,2.341),(375.117,233.712,12.169),22),
     (2307,'Thornhaugh • west gate',(363.101,188.097,3.932),(370.07,213.71,9.632),23),
     (2308,'Core A • turn towards reception',(382.642,222.804,low+1.62),(381.982,229.756,1.473),25)]]
def lights():
    drop=DROP if SPLIT else 0.
    entries=[
      ('Gate',381.212,234.521,2.748,4.4,2.1,136),('Check in',382.054,230.96,3.182,5.84,3.,367),
      ('Help point',387.992,229.47,3.182,3.2,4.7,244),('Lower hall',375.115,229.64,3.213,6.0,4.8,331),
      ('Cafe',362.15,230.31,3.234,8.,4.8,464),('Lift lobby B',360.34,220.53,3.213,7.,4.8,341),
      ('Through route',370.34,222.83,3.266,6.,5.,321),('Approach',384.09,224.88,3.256,8.,3.21,306),
      ('Arrival',372.82,212.39,7.146,5.6,4.8,388),('West entry',365.11,211.36,7.146,6.,3.8,344),
      ('Library threshold',356.964,212.17,7.143,6.,3.5,307),('Lobby',362.503,220.74,7.203,7.,5.,342),
      ('Landing',375.364,219.898,7.199,5.6,5.5,445),('Level four east',383.706,228.729,6.823,8.,5.1,438),
      ('Upper commons',369.209,229.354,6.823,9.,6.,463),('Social learning',359.13,229.01,6.823,6.,5.6,304),
      ('Stair / A',388.293,217.557,7.129,3.8,3.35,543),('Stair / B',379.916,217.678,7.129,4.,3.59,417),
      ('Stair / oculus',384.243,216.645,7.138,4.0,2.4,389),('Well',384.322,220.951,7.212,5.5,2.83,337),
      ('Lecture lobby',384.04,220.933,-.283-drop,7.,2.21,286),
      ('Lower landing',383.417,216.602,.743-drop,4.,2.,106)]
    return [(n,xyz0(x,y,z),w,h,p,(.76,.861,1.) if 'oculus' in n else (1.,.921,.824))for n,x,y,z,w,h,p in entries]

