"""Wilkins Terrace. A rectified plate and a side wall in two sources.

X is the transverse axis in the Wilkins model. The view looks along +Y.
The four outer corners recover a common vertical and horizontal scale.
Use just the outer Physics jamb axes to solve the side elevation. Check
on the intervening window centre and two superposed pairs of glass sills.
No source photograph is used as a texture.
"""
from pathlib import Path
import json,numpy as np,sys
D=Path(__file__).resolve().parents[1]
OUT=D/'fronts/terrace17.json'
def r(a):return np.asarray(a,float).round(7).tolist()
def study():
 src=json.loads((D.parent/'02_GIS/campus_context.json').read_text())
 physics=next(q['xy']for q in src['polygons']if q['id']==847530492)
 patio=next(q['xy']for q in src['routes']if q['id']==845163818)
 outline=np.asarray(physics[3:5])
 # Plan station fixed outside the wall of Wilkins and inside the bottom step.
 # Averaged ratios in the measured 1400 x 935 image. Right edge of parapet
 # 1151, left 297. Vanishing point from low guard and three head courses.
 cy=24.5;y=55.193;z=.794;p=np.array([747.,560.])
 x,X=-42.081,-12.244
 R=np.array([854,387]);S=np.array([X-x,13.374])
 ratio=R.dot(S)/S.dot(S);f=ratio*(y-cy)
 eye=np.array([.5*(X+x)+(p[0]-724)/ratio,cy,z+(610-p[1])/ratio])
 def project(A):
  t=np.array(A)-eye
  return p+f*t[...,::2]/t[...,1:2]*np.r_[1.,-1.]
 def check(xyz,pix):
  a=project(xyz);e=a-np.asarray(pix)
  return dict(reference=pix,fitted=r(a),rms_px=r((np.sum(e**2,axis=-1).mean())**.5))
 screen=check([[x,y,z],[X,y,z],[x,y,z+S[1]],[X,y,z+S[1]]],[[297,610],[1151,610],[297,223],[1151,223]])
 # The seven axes use the far end, a single lateral setback and a bay
 # pitch. Follow the outgoing bearing of way 847530492. Neither the
 # lateral separation of the two OSM outlines nor a hidden eighth bay
 # is resolved in the image. Use the two outer rays for the stationing.
 obs=[244,177,92]
 anchors=[0,2]
 uv=(np.array(obs)[anchors]-p[0])/f
 v=np.array(anchors)+.5
 G=outline[0]-outline[1]
 G=G/np.linalg.norm(G)
 M=np.column_stack([np.ones(2),v*(G[0]-uv*G[1])])
 a,b=np.linalg.solve(M,uv*(outline[1,1]-cy)-(outline[1,0]-eye[0]))
 far=outline[1]+np.array([a,0.])
 line=np.stack([far+b*G*7,far])
 C=far+(np.arange(.5,7)*b)[:,None]*G
 assert 0<a<patio[0][0]-outline[1,0]and 2.55<b<3.83
 def level(uvh):
  vals=np.array(uvh)
  return float(np.mean(eye[2]+(p[1]-vals)*(C[:len(vals),1]-cy)/f))
 # Read the lower sill and the two sub-heads in the two rightmost
 # window stacks. Hold back the four endpoints at the third jamb.
 sill=[502,494];mid=[403,381];high=[303,269]
 s=level(sill);m=level(mid);e=level(high)
 rise=(e-s)/2
 border=level([505,498])
 corner=check([[*line[1],border]],[[273,507]])
 axis=check([[*C[1],s]],[[177,494]])
 test=check([[*C[2],s],[*C[2],s+rise],[*C[2],s+2*rise]],[[92,480],[92,352],[92,229]])
 lod=dict(boundary=r(line),transverse_offset_m=r(a),pitch_m=r(b),set_out=r(C),sill_m=r(s),storey_m=r(rise),
    course_m=r(border),sill_discrepancy_m=r(m-s-rise),holdout_axis=axis,
    other_bay=test,return_corner=corner)
 assert screen['rms_px']<2.7 and axis['rms_px']<4.1 and s>3 and rise>2.4
 return dict(photograph='https://www.levittbernstein.co.uk/site/assets/files/2866/ucl_contrastamends_draft-3_slider.1400x0.jpg',
   project='https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/',
   diagram='https://www.case.org/system/files/media/file/UCLSupdoc.pdf#page=5',
   geometry=['https://www.openstreetmap.org/way/847530492','https://www.openstreetmap.org/way/845163818'],
   copyright=src['metadata']['source'],licence=src['metadata']['attribution'],
   treatment='Single rectified photograph and section. Setback, storey levels, secondary elevations and camera distance are estimated. No survey of the interior behind this elevation.',
   eye=r(eye),lens=r(f*36/1400),origin=r(p),shift=r((p-[700,467.5])*[-1/1400,1/1400]),
   size=[1400,935],pixels_per_metre=r(ratio),screen=screen,physics=lod)
if __name__=='__main__':
 a=study()
 print(a['eye'],a['lens'],a['screen'],a['physics'],flush=True)
 if '--check'in sys.argv:assert a==json.loads(OUT.read_text())
 else:OUT.write_text(json.dumps(a,ensure_ascii=False,indent=1)+'\n')

