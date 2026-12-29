"""Single-image estimate from UCL Estates _U8A3550 • May 26 2026.
Measurements in pixels on the 1400x2100 presentation of the 3779x5669 upright photo.
The 24 mm EXIF value is used as an approximate normal prior, not as known intrinsics.
+U right along the facing stone, +V into the raised bed, +Z up. Heights in wall units.
"""
import numpy as np
from scipy.optimize import least_squares
# wall top/bottom corners, joints and centres of round protective grilles
far=[(24,1169,1270),(157,1188,1316),(394,1224,1387),(741,1279,None)]
back=[(50,1224,67),(85,1232,70),(126,1241,77),(202,1259,86),(260,1271,93),(326,1287,101),(468,1323,110),(571,None,None)]
near=[(510,1567,217),(742,1666,274),(1092,1801,359)]
def evaluate(v,show=False):
    a,b,theta,f,horizon,h,dx,dy,dstep,r,za=v
    co,si=np.cos(theta),np.sin(theta)
    def pt(x,y,z):
        depth=b-x*si+y*co
        return np.array([700+f*(a+x*co+y*si)/depth,horizon+f*(h-z)/depth])
    errors=[]
    def target(x,y,z,u,v,k=1):
        P,Q=pt(x,y,z)
        errors.extend([k*(P-u)]+([k*(Q-v)]if v is not None else []))
    def disc(x,y,u,v,w):
        # Midline of the ellipse is displaced slightly from projected centre.
        P=np.array([pt(x+r*np.cos(t),y,za+r*np.sin(t))for t in np.linspace(0,np.pi*2,65)])
        x1,y1=P.min(axis=0);x2,y2=P.max(axis=0)
        errors.extend([(x1+x2)*.5-u])
        if v:errors.extend([(y1+y2)*.5-v,(y2-y1)-w])
    target(0,0,1,408,1349);target(0,0,0,407,1671)
    for j,(x,y,z)in enumerate(far):
        target((j-3)*3*dy,dstep,1,x,y,.4 if j==3 else 1)
        if z:target((j-3)*3*dy,dstep,0,x,z)
    for j,(u,vv,w)in enumerate(back):disc((j+.5-9)*dy,dstep,u,vv,w)
    for j,(u,vv,w)in enumerate(near):disc((j+.5)*dx,0,u,vv,w)
    for z,xx,yy in [(1,1399,1626),(0,1140,2099)]:
        x=(b*(xx-700)-f*a)/(f*co+si*(xx-700))
        errors.append(pt(x,0,z)[1]-yy)
    errors.extend([(f-1400)/22,(horizon-1050)/18])
    if show:
        print('wall height = 1, normalized solution')
        for k,q in zip('a b theta focal horizon eye spacing_front spacing_return offset radius height'.split(),v):print('%s %.5f'%(k,q))
        print('Camera UVZ',(-a*co+b*si,-a*si-b*co,h),'Look UV',(-si,co))
        print('Pixel RMS',np.mean(np.square(errors[:-2]))**.5)
    return np.array(errors)
if __name__=='__main__':
    r=least_squares(evaluate,[-.91,4.38,.91,1400,1050,1.94,.94,.92,1.51,.301,.5],loss='soft_l1',f_scale=5)
    evaluate(r.x,True)
def solve_mapped():
    from pathlib import Path
    import json
    pts=np.array(json.loads((Path(__file__).resolve().parents[2]/'02_GIS/main_quad.json').read_text())['lawns'][2]['xy'])
    C,A,B,D=pts[2],pts[3],pts[4],pts[5]
    def e(z,show=False):
        x,y,ang,h,f,horizon,H,r=z
        co,si=np.cos(ang),np.sin(ang)
        def p(point,z):
            u,v=point-[x,y]
            return np.array([700+f*(u*co+v*si)/(-u*si+v*co),horizon+f*(h-z)/(-u*si+v*co)])
        def q(start,end,u,height):
            t=end-start;t/=np.linalg.norm(t)
            return p(start*(1-u)+end*u+.097*np.array([t[1],-t[0]]),height)
        err=[]
        for k,(u,v,w)in enumerate(far):
            err.extend(q(D,B,k/3,H)-[u,v])
            if w:err.append(q(D,B,k/3,0)[1]-w)
        err.extend(q(A,C,0,H)-[408,1349]);err.append(q(A,C,0,0)[1]-1671)
        for a,b,data,n in [(D,B,back,9),(A,C,near,6)]:
            for j,(u,v,w)in enumerate(data):
                x1,y1=q(a,b,(j+.5)/n,H*.49)
                err.append(x1-u)
                if v:err.extend([y1-v,q(a,b,(j+.5)/n,H*.49-r)[1]-q(a,b,(j+.5)/n,H*.49+r)[1]-w])
        err.extend([(f-1400)/5,(horizon-1050)/4])
        if show:
            print('Mapped UCL courtyard fit',z.round(4),'px RMS',round(float(np.mean(np.square(err[:-2]))**.5),3))
            for point,z in [((-51,-48),13.12),((-41,-48),13.12),((-21.74,-8.73),.5)]:print(point,p(np.array(point),z).round(2))
        return err
    r=least_squares(e,[-16.47,-3.57,2.44,1.46,1400,1050,.71,.217],loss='soft_l1',f_scale=12)
    e(r.x,True)
if __name__=='__main__':solve_mapped()
