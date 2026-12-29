"""Auditable photo registration for 25 Gordon Street, corner after repair.
Run directly (requires numpy/scipy). Pixel observations on Triton's portrait
'20260106_155608834_iOS.png'. Does not read, alter or texture with the image.
World calibration uses the live model's street edges, public floor levels and
aperture centres. The resulting reprojection error is *not* survey accuracy.
"""
from math import sin, cos, pi
import numpy as np
from scipy.optimize import least_squares
FRONT=[-7.868,-4.721,-1.573,1.573,4.721,7.868]
FLOORS=[5.608,9.177,12.746,16.691,20.166,23.626]
# Centre of six sashes read from each level, low to high
OBS=[
[(217,783),(264,775),(314,770),(357,766),(401,752),(450,742)],
[(224,717),(269,708),(320,692),(362,682),(403,670),(452,657)],
[(231,650),(277,637),(329,617),(369,603),(409,591),(453,574)],
[(238,588),(284,572),(334,550),(373,536),(413,516),(455,498)],
[(245,527),(290,506),(339,479),(377,461),(416,441),(456,425)],
[(252,467),(296,445),(343,420),(379,398),(417,380),(459,358)]]
P=[(x,0.,z,u,v) for z,row in zip(FLOORS,OBS) for x,(u,v) in zip(FRONT,row)]
for s,row in enumerate([[(159,894),(164,787),(174,723),(180,657),(185,593),(191,538),(199,481)],
                        [(524,886),(525,736),(525,640),(525,538),(525,449),(525,365),(525,289)]]):
    P.extend([(12.242*(2*s-1),-.77,z,u,v) for z,(u,v) in zip([2.03]+FLOORS,row)])
P.extend([(13.90,0,0,611,973), (13.90,0,25.604,590,236),(-13.90,0,0,135,946),
          (-13.90,0,25.604,190,460), (13.90,14.92,25.604,814,398), (13.9,14.92,0,850,956)])
def basis(t):
    x,y,z,az,el,f=t
    rt=np.array([cos(az),sin(az),0.])
    fwd=np.array([-sin(az)*cos(el),cos(az)*cos(el),sin(el)])
    up=np.cross(rt,fwd)
    return rt,fwd,up
def project(t,xyz):
    q=xyz-t[:3]
    rt,fwd,up=basis(t)
    return np.column_stack(((q@rt)*t[5]/(q@fwd)+503.5,586.5-(q@up)*t[5]/(q@fwd)))
def floorfit(t,pixels,y=0.,x=None):
    rt,fwd,up=basis(t)
    rays=[fwd+rt*(u-503.5)/t[5]+up*(586.5-v)/t[5] for u,v in pixels]
    return np.round([t[:3]+ray*((y-t[1])/ray[1] if x is None else (x-t[0])/ray[0])for ray in rays],2)
def solve():
    pts=np.array(P)
    t=np.array([28.,-24.,1.6,.67,.35,1000.])
    # The long-lens compressed height is degenerate with facade width.
    # A free fit puts the camera below the street. Bound the optical centre
    # near a hand-held eye level and let focal length absorb the difference.
    return least_squares(lambda t:(project(t,pts[:,:3])-pts[:,3:]).ravel(),t,
            bounds=([15.,-45.,1.54,.2,.2,600.],[45.,-13.,1.8,1.,1.,1300.]),
            loss='soft_l1',f_scale=5).x
if __name__=='__main__':
    t=solve();pts=np.array(P)
    print('eye and aim 36m away',np.round(t,3), np.round(t[:3]+basis(t)[1]*36,3))
    print('focal length for raw 1007x1173 portrait, horizontal fit',round(t[5]*36/1007,3))
    print('focal length for landscape 16:9 (same vertical FoV)', round(t[5]*36*9/(1173*16),3))
    print('median error (px)',np.median(np.linalg.norm(project(t,pts[:,:3])-pts[:,3:],axis=-1)))
    for label,pix in [('five arches',[(205,894),(255,892),(311,889),(381,881),(475,880)]),
                      ('six windows',OBS[0]),('top',OBS[-1]),
                      ('skyline',[(547,177),(284,288),(608,64),(650,108)])]:
        print(label,'\n',floorfit(t,pix))
    print('return',floorfit(t,[(685,873),(744,881),(824,881),(881,890),(912,890)],x=13.90))
