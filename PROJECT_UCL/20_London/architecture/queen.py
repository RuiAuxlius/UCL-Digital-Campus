"""The three public reading rooms around Queen Square and Brunswick Square."""
from queen_support import PALETTE,materials,library
import queen_court
import queen_statue
PALETTE={**PALETTE,**queen_statue.PALETTE}
import queen_child,queen_square,queen_garden,queen_district,queen_pharmacy
EXCLUDE={28226880,804688241,28270162}|queen_district.EXCLUDE|{40489868}
def build(which='all'):
    library()
    if which in ('child','all'):queen_child.build()
    if which in ('square','all'):queen_square.build();queen_garden.layout();queen_district.build();queen_court.build()
    if which in ('pharmacy','all'):queen_pharmacy.build()
def apply_materials():
    materials();queen_statue.materials()

