"""Cut the two lines into the surface. Type is resolved at build time.
The final view has open recesses, a dark bed and actual stone edges.
"""
from south15_parts import *

def inscription():
    import numpy as np
    from shapely import (Polygon,box as rectangle,coverage_union_all,union_all,
        constrained_delaunay_triangles,get_coordinates,set_precision)
    lines=[('VNIV : LOND : VNIV : COLL :',4.131,1.596),
           ('SOVTH GATE .  MCMXXIII .',3.996,1.558)]
    glyphs=[]
    for txt,z,width in lines:
        ks=[glyph(True,c) for c in txt]
        tracking=.019
        sx=width/(sum(k[0]for k in ks)+tracking*(len(txt)-1))
        sz=.084/.703
        cursor=-width*.5
        for adv,vs,fs in ks:
            if fs:
                pts=[(cursor+u*sx,z+v*sz)for u,v in vs]
                t=[Polygon([pts[j] for j in f]) for f in fs if len(f)==3 and f[0]<len(vs)]
                glyphs.append(coverage_union_all(t).simplify(.00013))
            cursor+=sx*(adv+tracking)
    block=rectangle(-.9665,3.894,.9665,4.284)
    relief=set_precision(block.difference(union_all(glyphs)),.00005)
    assert relief.is_valid and .7<relief.area<block.area
    # One stitched manifold across all characters. Orient each triangle
    # towards the street, covering the back as well as the four outer edges.
    ids={};outline=set();tris=[]
    for tri in get_coordinates(constrained_delaunay_triangles(relief)).reshape(-1,4,2):
        a,b,c=[tuple(q) for q in tri[:3]]
        if (b[0]-a[0])*(c[1]-a[1]) < (b[1]-a[1])*(c[0]-a[0]):b,c=c,b
        f=tuple(ids.setdefault(pt,len(ids))for pt in (a,b,c))
        tris.append(f)
        for p,q in zip(f,f[1:]+f[:1]):
            if (q,p)in outline:outline.remove((q,p))
            else:outline.add((p,q))
    n=len(ids)
    v=[(x,-d,z)for d in (.058,.067)for x,z in ids]
    fs=[tuple(reversed(t))for t in tris]+[tuple(j+n for j in t)for t in tris]
    fs.extend((a,b,n+b,n+a)for a,b in sorted(outline))
    g.mesh('Recessed tablet • SOVTH GATE',v,fs,M('portland'))
    # A shallow, soot-darkened bed. A small overlap with the surrounding
    # carved stone avoids a fine crack at the backs of letters.
    B(0,.0624,4.089,1.919,.0045,.378,'incise','Lettercut bed')
    B(0,-.224,4.089,1.933,.568,.39,'portland','Tablet backing',.003)

