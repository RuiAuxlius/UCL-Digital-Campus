"""Connecting Gordon, Woburn and Russell squares to the collegiate footpaths."""
from squares_core import *
import squares_gardens as gardens
import squares_russell as russell
import squares_church as church
import squares_houses as houses
import squares_americas as americas
import squares_hall as hall
import squares_gallery as gallery
import sys
PALETTE=dict(PALETTE,sqHolly='2C4D31',sqLichen='566B35',sqPeat='574327',sqLawn='627948',sqGravel='9B917C',
             sqWater='538E96',sqBronze='4A5144',sqChrome='C2CACB',sqSlate='4F545D',sqBlue='1A2544',sqClaret='992436',sqBath='D0B896',sqBathLight='E3D1B5',
             sqBathOld='AF936F',sqDeepBath='957954',sqLapis='253144',sqWineGlass='773450',sqStock='8B7D66',sqSoot='756A59',sqOchre='AC9170',
             sqOlive='6F6654',sqRusset='8A4A34',sqGilt='BFA17A',sqParchment='C5AC79',sqBurgundy='682F31',sqBlueLight='1823FF')
EXCLUDE=set(gardens.EXCLUDE)|russell.EXCLUDE|church.EXCLUDE|houses.EXCLUDE|hall.EXCLUDE|gallery.EXCLUDE|{4253286,4253288,3241371}
import district
OLD={'09 Bloomsbury / '+(p['name']or 'Gordon terrace %s'%i) for i,p in district.MAP.items()if i in EXCLUDE and i not in (4253288,4253286,3241371)}
def omit(group,name,mat,center,size):
    if group.startswith('09 Bloomsbury / Gordon Square • garden'):
        return name in('Garden','Perimeter path','Boundary rail') or mat=='INSTANCE' and name.startswith('Gordon • plane')
    return group in OLD
def prepare():
    if 'bloomsbury' not in sys.modules:return
    import bloomsbury as b
    old=b.garden
    def planted(w,rng):
        # Keep all originally mapped trees and the same random stream. Only
        # the former continuous fence and seating are remade with real openings.
        old(w,rng)
        targets={b.G+' / Gordon Square • perimeter fence',b.G+' / Gordon Square • public seating'}
        for key in list(g.DATA):
            if key[1]in targets:del g.DATA[key]
    b.garden=planted
def build(which='all'):
    fixtures_library()
    if which in ('north','all'):gardens.build()
    if which in ('south','all'):russell.build()
    if which in ('church','all'):church.build()
    if which in ('ucl','all'):houses.build();americas.build()
    if which in ('hall','all'):hall.build()
    if which in ('gallery','all'):gallery.build()
def apply_materials():
    materials();garden_mat();stonework();hall.damask();gallery.materials()

