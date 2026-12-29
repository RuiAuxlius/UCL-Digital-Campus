"""Reproduce the sight-line and vertical evidence used in student16.

A single corrected-vertical plate underdetermines scale and lens shift.
Here the campus centreline, the width of the opening grid and roof datums
are fixed first, then we resect a plausible camera after rectification.
Coordinates below were picked by hand. The results are a design aid.
"""
import os,sys,math,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from student16_parts import D,X,Y,VEIL,BAYS,BAY,PILLARS,W
import student16_gordon as facade
import student16_roof as roof

DEST=D/'tests/Student16'

def observations():
    """Photo on page six, raster 1199 x 1696, axes right and down."""
    points=[]
    axes=[PILLARS[-1]+.466,PILLARS[-2],PILLARS[-3],PILLARS[0]-.417]
    for x,u,v,U,V in zip(axes,[286,416,588,852],[740,634,493,288],
                          [287,416,588,852],[1429,1444,1460,1477]):
        points.append(('coping',(x,VEIL,facade.COPING),(u,v)))
        points.append(('pavement',(x,VEIL,.03),(U,V)))
    edges=[a+d*W/2 for a in BAYS[::-1] for d in (1,-1)]
    for tag,h,ys in (
        ('entry soffit',facade.HEAD,[1199,1172,1165,1133,1125,1082]),
        ('sill 1',facade.SILLS[0],[1172,1147,1140,1104,1093,1040]),
        ('head 3',facade.HEADS[-1],[789,708,701,585,574,406])):
        for x,u,v in zip(edges,[296,409,424,577,598,821],ys):
            points.append((tag,(x,VEIL,h),(u,v)))
    for (x,y),u,v in zip(roof.CORNERS,[939,799,681,586,503,433,370],
                           [114,237,339,425,496,558,612]):
        points.append(('folded eaves',(x,y,roof.VERGE),(u,v)))
    return points

def project(params,xyz):
    cx,cy,cz,yaw,f,v0,u0=params
    s,c=math.sin(yaw),math.cos(yaw)
    d=np.asarray(xyz)-np.array((cx,cy,cz))
    along=d@np.array((-s,-c,0.))
    lateral=d@np.array((-c,s,0.))
    return np.column_stack((u0+f*lateral/along,v0-f*d[:,2]/along))

def resection():
    marks=observations()
    group,xyz,uv=zip(*marks)
    xyz=np.asarray(xyz);uv=np.asarray(uv)
    # Fit the four planes of the main bays. The seven recess returns are
    # plotted afterwards as a separate residual, since they were drawn with
    # information from the same image and floor plan.
    wall=np.array(group)!='folded eaves'
    prior=np.array([9.,105.,1.68,-.88,1480.,1375.,599.5])
    sigma=np.array([14.,15.,.17,.25,285.,69.,22.])
    def residual(v):
        return np.r_[(project(v,xyz[wall])-uv[wall]).ravel()/3.1,(v-prior)/sigma]
    fit=least_squares(residual,prior,loss='soft_l1')
    assert fit.success
    p=project(fit.x,xyz)
    dist=np.linalg.norm(p-uv,axis=1)
    records=[]
    for i,n in enumerate(group):
        records.append(dict(landmark=n,scene=xyz[i].round(4).tolist(),observed=uv[i].tolist(),
                            predicted=p[i].round(2).tolist(),residual_px=round(float(dist[i]),2)))
    def stats(k):
        return dict(marks=len(k),median_px=round(float(np.median(k)),3),
                    rms_px=round(float(np.sqrt(np.mean(k*k))),3),
                    maximum_px=round(float(k.max()),3))
    return dict(plate='Nicholas Hare Architects / UCL Student Centre / p6',
                raster_px=[1199,1696],bay_pitch=BAY,clear_width=W,street_datum=[X,Y],
                frame_metres=fit.x[:3].round(4).tolist(),yaw_from_negative_y=float(fit.x[3]),
                pixel_focal_length=round(float(fit.x[4]),3),principal_px=fit.x[[6,5]].round(3).tolist(),
                plane=stats(dist[wall]),corners=stats(dist[~wall]),marks=records)

def roof_levels():
    sys.path.insert(0,str(D/'survey'))
    import topography as t
    t.check()
    # Read each 1 m cell intersected by the sample grid once. Adjoining
    # transects can share boundary cells and do not provide independent data.
    def strip(y0,y1):
        x,y=np.meshgrid(np.arange(32.,44.,.21),np.arange(y0,y1,.21))
        e,n=t.en(x,y)
        keys=np.unique(np.floor(np.column_stack((e.ravel(),n.ravel()))).astype(int),axis=0)
        i,j=keys[:,0]-528120,183799-keys[:,1]
        h=t.DSM[j,i]-t.DTM[j,i]
        pct=np.percentile(h,[10,50,90])
        return dict(x=[32.,44.],y=[y0,y1],cells=len(keys),
                    p10_p50_p90_m=pct.round(3).tolist(),
                    glass_axis_m=round(roof.z((y0+y1)/2),3)
                                    if y0>=roof.Y0 and y1<=roof.Y1 else None)
    y=(64.4,65.6,67.4,69.4,71.4,73.1,74.4,76.5,83.3,85.9,88.1)
    return dict(source='Environment Agency composite 1 m last return DSM minus DTM, EPSG 27700',
                sources={key:json.loads((D/'survey'/(key+'.source.json')).read_text())
                        for key in ('dtm','dsm','OSTN15')},
                samples=[strip(a,b)for a,b in zip(y,y[1:])])

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    sight=resection();levels=roof_levels()
    report=dict(camera=sight,height=levels)
    (DEST/'survey.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print('Camera',sight['frame_metres'],'main frame',sight['plane'],'eaves',sight['corners'])
    for row in levels['samples']:
        print(row['y'],row['cells'],row['p10_p50_p90_m'],row['glass_axis_m'])
if __name__=='__main__':
    main()

