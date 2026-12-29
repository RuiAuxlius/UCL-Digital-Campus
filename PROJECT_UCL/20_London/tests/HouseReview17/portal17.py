"""Optional proscenium detail from the same two public audience-room sheets.
This module is a plan review. No scene is opened and no mesh is saved.
"""
from plan17 import T,ref,spec,tolist
from math import atan2,degrees,sin,cos,hypot
import json,numpy as np
sel={3:[3134,3711,3773,4094,4102,4103,3121,3713,4081,4083,4084],
     5:[3152,6198,6200,6201,6404,6408,3146,3571,6237,6238,6399,6400]}
rows=[]
for pg,idx in sel.items():
 g=ref.lineTable(pg)[0]
 for i in idx:
  a,b=g[i]
  if abs(a[0])>abs(b[0]):a,b=b,a
  x,y=a-b
  theta=atan2(y,abs(x))
  assert 37<degrees(theta)<39
  rows.append(dict(page=pg,segment=i,inside_to_outside_xy=tolist([a,b]),acute_angle_deg=round(degrees(theta),4)))
# On sheet 5 the two facing skin segments share a width within one cm of
# the C8 portal. Retain C8's symmetric 9.13 m instead of moving its centre.
a,b=sorted(g[6404],key=lambda v:abs(v[0]))
c,d=sorted(g[6399],key=lambda v:abs(v[0]))
assert abs((c[0]-a[0])-9.13)<.011
outer_x=6.18;outer_y=-1.259;inside_x=4.565;inside_y=-.00635
phi=atan2(inside_y-outer_y,outer_x-inside_x);L=hypot(inside_y-outer_y,outer_x-inside_x)
tref=.199
def side(sign,seg):
 a=-sign*phi
 origin=[sign*(outer_x+inside_x)/2-tref*sin(a),(outer_y+inside_y)/2+tref*cos(a)]
 inner=[sign*inside_x,inside_y];outer=[sign*outer_x,outer_y]
 for X,u in [(inner,-sign*L/2),(outer,sign*L/2)]:
  assert np.allclose(np.array(origin)+[u*cos(a)+tref*sin(a),u*sin(a)-tref*cos(a)],X)
 return dict(inner_xy=inner,outer_xy=outer,F_origin_local_m=tolist(origin),F_origin_world_m=tolist(np.array(origin)+[-2.018,75.457]),
  F_angle_rad=round(a,8),half_span_m=round(L/2,6),finish_face_t_m=tref,
  return_segment_page5=seg,wall_return_measured=tolist(g[seg]))
fit=json.loads((T/'CircleCamera.json').read_text())['architecture']
def project(pts):
 rel=(np.array(pts)-np.array(fit['q_local'][:3]))@np.array(fit['basis'])
 return tolist(np.asarray(fit['principal'])+rel[:,:2]*[-fit['focal_px'],fit['focal_px']]/rel[:,2,None])
def corners(xy):
 return np.asarray(project([[x,y,z]for x,y in xy for z in [3.187,10.916]])).round(2).tolist()
old=[[ -5.531+u*cos(.129)+.199*sin(.129),-.167+u*sin(.129)-.199*cos(.129)] for u in [-.943,.943]]
new=[[-outer_x,outer_y],[-inside_x,inside_y]]
ref_px=[[678,456],[708,135],[782,468],[803,150]]
sound=[-5.80,-1.745,4.65]
# Compare with architecture/pit_shell.py cheek and the nominal lift footprint.
def clearance(t,m):
 # t is the foremost point along positive t of the F plane, m is the extra
 # half-span of an end fitting. Positive y gap means behind the well edge.
 q=side(1,6390); c,s=cos(-phi),sin(-phi)
 x=outer_x+m*c+(t-tref)*s
 y=outer_y+m*s-(t-tref)*c
 return round(1000*(y-(-.065-(x-4.565)*1.36/(6.384-4.565))),1)
gaps=dict(finish_gap_mm=clearance(.199,0.),string_edge_mm=clearance(.2025,.0055),
 old_toe_outer_tip_mm=clearance(.281+.075*.5,.016),short_toe_outer_tip_mm=clearance(.198,.016),
 note='In the C8 pit_shell cheek function the back edge of the well lies 65 mm behind the local datum toward the auditorium. Positive gap is on the rear or stage side of that line. At or below H, limit the foremost surface of lower trim to t<=.199 (e.g. centre .1605 for .075 m depth). Trim inner X overhang separately. This is a plan check only, not a collision check.')
data=dict(pit_alignment=gaps,source=spec['source'].split('#')[0],sha256=spec['sha256'],origin=spec['world_origin_m'],units='m',
  method='Paired room-facing lines, page 5 segments 6404 and 6399, supported by parallel page 3 linework. Angles relative to stage width. A single symmetrical face keeps the existing 9.13 m opening. Existing lower and upper trim can extend beyond the nominal line, so trim their ends against the inside X plane.',
  observed_gap_m=round(float(c[0]-a[0]),5),observed_median_deg=round(float(np.median([row['acute_angle_deg']for row in rows])),3),
  old_angle_deg=round(degrees(.129),3),recommended_angle_deg=round(degrees(phi),3),recommended_width_m=round(L,5),measured=rows,
  negative_x=side(-1,6406),positive_x=side(1,6390),
  projection=dict(camera='CircleCamera.architecture',order='Visible negative-X reveal. Outside foot, outside head, inside foot, inside head.',
    observed_px=ref_px,old_px=corners(old),proposed_px=corners(new),
    note='Approximate photographic bounds. The outer upper part is partly screened. The plan angles supply the primary evidence.'),
  under_slip_detail=dict(source_size_px=fit['size'],photo='Visual Story p.8, small black grille below the last negative-X slip',
      approximate_centre_m=sound,approximate_extent_m=[.49,.36,.68],top_bottom_projected_px=project([[*sound[:2],4.99],[*sound[:2],4.31]]),
      note='Preliminary silhouette check beneath the dropped soffit at 5.067 m. Use Sound.json for the revised multi-box interpretation after consulting the venue rider. The estimate here is retained solely for comparison.'))
(T/'Portal.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(data['observed_gap_m'],data['observed_median_deg'],data['projection'],data['under_slip_detail']['top_bottom_projected_px'])

