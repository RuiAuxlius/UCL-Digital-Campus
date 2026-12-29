from pathlib import Path
p=Path('architecture/botanic.py')
s=p.read_text()
s=s.replace('def build():','''def sapling(seed):
 r=Random(seed);c=(.021,.038,1.939)
 branch([(0,0,-.105),(-.02,.0,.565),(.017,-.011,1.154),c,(.018,.071,2.901)],[.049,.035,.032,.025,.011],9,r)
 for j in range(25):
  a=j*2.3999;high=1.923+j*.0355
  t=r.uniform(.357,.728)*(1-j/54)
  q=(t*cos(a),t*sin(a),high+r.uniform(.068,.298))
  beam('Young shoot',(0.,.03,high),q,.011,'planeTwigs',5,.004)
  for k in range(7):
   v=mid((0.,.03,high),q,.345+k*.102)
   az=a+r.uniform(-1.761,1.88)
   end=add(v,(.123*cos(az),.123*sin(az),r.uniform(.071,.157)))
   beam('Shoot',v,end,.004,'planeTwigs',4,.001)
   for b in range(6):
    leaf(mid(v,end,.29+.142*b),az+1.191*(-1)**b,r.uniform(-.625,.68),r.uniform(.084,.145),r.uniform(-.46,.51),'leaf%d'%r.choice([2,3,3,4,5]),1)
 for s in (-1,1):
  cyl('Stake',(.14*s,0,.741),.025,1.514,'pith',8)
  beam('Flexible tie',(.14*s,0,1.43),(.017,-.011,1.43),.012,'membrane',6)
def build():''')
s=s.replace(' for lod in (0,1,2):',""" with prototype('Camden · young planting'):sapling(1057)
 for lod in (0,1,2):""")
s=s.replace('  if hero:\n   rd=',"  idx=r.randrange(2 if lod==2 else 3);angle=r.random()*tau\n  if hero:\n   rd=")
s=s.replace("    trunk(r,rd,4.721*sz,2)\n  idx=r.randrange(2 if lod==2 else 3);angle=r.random()*tau\n  instance('Plane · L%d.%d'%(lod,idx),(x,y,.018 if hero else -.062),angle,(sx,sx*.947,sz))","""    key='Camden rootstock '+str(row['id'])
    with prototype(key):trunk(r,rd,4.721*sz,2)
    instance(key,(x,y,.018),angle)
  if (h<=4.51 and lod>0) or (st=='GOWER PLACE'and h<6):
   instance('Camden · young planting',(x,y,-.044),angle,(width/1.864,width/1.864,max(.95,h/3.188)))
  else:
   instance('Plane · L%d.%d'%(lod,idx),(x,y,.018 if hero else -.062),angle,(sx,sx*.947,sz))""")
s+="""
 for title in list(ROUTES):
  pts=list(ROUTES[title])
  if title.startswith('Endsleigh Gardens | From the Bartlett'):
   # Fan out on the pavement around three mature pollarded planes.
   if abs(pts[10][0]+83.79)<1.5 and len(pts)==26:
    pts[10]=(-82.684,115.63,1.689)
    pts[20]=(-15.21,166.604,1.68);pts[21]=(-1.94,166.173,1.68);pts[22]=(2.38,166.474,1.68)
    ROUTES[title]=pts
  if title.startswith('Gower Place • Kathleen Lonsdale') and len(pts)>6:
   pts[1]=(-96.699,16.949,1.653)
   pts[2]=(-95.036,32.05,1.663)
   pts[3]=(-93.042,50.455,1.666)
   pts[1:1]=[(-97.322,9.292,1.653)]
   ROUTES[title]=pts
"""
p.write_text(s)
