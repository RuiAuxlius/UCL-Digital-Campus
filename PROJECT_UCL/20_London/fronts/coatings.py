"""Shared UCL street-study assignments. Only the three namespaced libraries.

The first ID selects an optical surface in the Apple renderer. The second
selects one of ten construction defaults in the field solver, an estimate of
the exposed material, not a measured wall build-up. Real brick courses have
geometric beds, so surface 42 must never stamp a second bond onto them.
"""
from functools import lru_cache
PREFIX=('School • 74 • ','Ford • U • ','Gordon • Cubitt • ')
LUT={}
def include(m,f,names):
    for n in names.split():
        if n in LUT:raise ValueError(n)
        assert 0<=f<10
        LUT[n]=(m,f)
include(42,3,'''ashblue blue brick brk2 brk3 brk4 burnt26 butterstock clay eff fired
 gauged gault glazed inkblue khaki kiln lemonstock lightstock lond londonred
 newstock ochrestock oldstock pale patch pink plum saffron smoke stock2 stock3
 straw umber wet26 wine wing yell''')
include(13,0,'''ash ashlar biscuit chalk chalk26 cill cream drip fillet joint
 lime1 lime2 lime3 limestone limestone2 mortar shell tuck''')
include(13,5,'cement ceramic enamel hotlime limewash plaster26 stucco')
include(2,6,'gl0 gl1 gl2 gl3 gl4 gl5 glReeded')
include(14,6,'glClear glDusk glOchre')
include(7,7,'bronze gilt graphite greenOxide iron lead lead26 oxide plaque')
include(18,7,'aluminium')
include(15,8,'''bootblack cedar cut doorcoat ebony mahogany mahogany2 oakblood
 oakdeep oakgrain oaklight paint purpleBlack timber''')
include(1,0,'darkpave drizzle greenSlab kerb path pave2 pave3 paving26 wet')
include(11,4,'felt slate slate1 slate2 slate3 slate4')
include(3,6,'lamp')
include(5,2,'ivy ivy2 moss')
include(16,8,'canvas canvas2 fibre linen paper')
include(0,5,'''coral counter dapple dark darkred deep deepRear dg earth fog forest hall
 lampShade lemon matte porc shade shadow soot terrace win''')
# Site-specific surface class encoded into the packed material name. Both the
# full renderer and the numerical fields can read this without Python modules.
CAMPUS14=('Maple','Bedford','Gordon 25','Landings','Darwin 15','Malet Workshop','Gower 1923','Lanterns','Petrie Passage','South yards','Student 16','Bentham Hall','Theatre 16')
FIXTURES={
 'asphalt':(9,0),'castiron':(7,7),'thermoplastic':(46,5),'concrete':(43,0),'stone':(13,0),'paving':(1,0),'metal':(7,7),'glass':(14,6),
 'window':(2,6),'brick':(6,3),'brickUnit':(42,3),'wood':(15,8),'fabric':(16,8),
 'paint':(46,5),'light':(17,6),'sign':(0,5),'linoleum':(47,5),'terrazzo':(44,0),
 'steel':(45,7),'leaf':(5,2),'rubber':(47,5)
}
def family(mod,key):
 cat=mod.MATERIALS[key]
 k=key.lower()
 if 'terrazzo' in k or k=='io14aggregate':cat='terrazzo'
 if k=='io14polish':cat='steel'
 if cat=='metal' and any(u in k for u in ('steel','nickel','satin','brushed','aluminium','inox')):cat='steel'
 if cat in ('paint','paving') and any(u in k for u in ('vinyl','lino','studmat','quarry','rubber')):cat='linoleum'
 assert cat in FIXTURES,(key,cat)
 return cat
def named(mod,key):
 return ' • '.join((mod.base,family(mod,key),key))
@lru_cache(None)
def surface(name):
    if name.startswith(CAMPUS14):
        a=name.split(' • ')
        if len(a)==3 and a[0] in CAMPUS14:return FIXTURES[a[1]]
    for lib in PREFIX:
        if name.startswith(lib):return LUT[name[len(lib):]]
    return None
def for_project(ob,mesh):
    if mesh.materials and (m:=mesh.materials[0])and surface(m.name) is not None:
        return m.name
    return ob.get('finish')or (mesh.materials[0].name if mesh.materials and mesh.materials[0]else'')
if __name__=='__main__':
    import json
    from pathlib import Path
    base=Path(__file__).resolve().parent.parent/'logs'
    for site in ('Huntley Street','Malet Place','Gordon Square'):
        uses=json.loads((base/(site+'.json')).read_text())['finishes']
        print(site,len(uses),'finishes')
        for name in uses: assert surface(name),name
    assert surface('Wilkins • glDusk') is None
    assert surface('Gordon • Cubitt • burnt26')==(42,3)
