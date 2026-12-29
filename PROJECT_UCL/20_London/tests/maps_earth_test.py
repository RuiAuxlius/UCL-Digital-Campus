"""Local subset of the North Junction, Physics and KLB for maps_test --earth."""
import geo as g,campus_api as cap
def build(a):
    import maps_earth as earth, maps_faculty as faculty, maps_union, north, unionlife, teaching
    import wilkins_inside as wi, gallery, gallery_ground, north_klb as k,north_physics as ph
    import wings
    gallery.ACTIVE=('ground',)
    mods=(wi,north,unionlife,teaching,gallery,faculty,maps_union,earth)
    cap.begin(mods);wings.masses();cap.finish()
    keep=lambda s:s in('03 Wilkins / North Junction','03 Wilkins / North Cloister')
    for key in list(g.DATA):
        if not key[0] and not keep(key[1]):del g.DATA[key]
    g.REFS[:]=[v for v in g.REFS if v[0]or keep(v[1])]
    g.TEXT[:]=[v for v in g.TEXT if v[0]or keep(v[1])]
    g.group(north.LINING)
    wi.slab('Entry passage',-50.588,-50.493,6.97,22.776,.704,5.024,'wallIvory')
    wi.slab('North hall',-50.589,-46.103,6.97,22.776,.54,.704,'nFlor')
    if not a.slim:
        ph.build()
        before='Wilkins • North Cloisters to Physics'
        # Only the portion in the North Junction is affected here.
        for name in list(cap.ROUTES):
            if name!=before:del cap.ROUTES[name]
        for i in list(cap.CAMERAS):
            if i!=144:del cap.CAMERAS[i]
    else:
        ph.north_link()
        for name in cap.ROUTES:cap.ROUTES[name]=cap.ROUTES[name][:8]
    k.envelope();k.inside()
    base=len(g.DATA)+len(g.REFS)+len(g.TEXT)+len(cap.AREAS)+len(cap.CAMERAS)
    face=sum(len(v[2])for v in g.DATA.values())
    earth.build()
    new=len(g.DATA)+len(g.REFS)+len(g.TEXT)+len(cap.AREAS)+len(cap.CAMERAS)-base
    area=sum(len(v[2])for v in g.DATA.values())-face
    print('EARTH INCREMENT',new,'objects and cameras',area,'unique faces',flush=True)
    return mods
