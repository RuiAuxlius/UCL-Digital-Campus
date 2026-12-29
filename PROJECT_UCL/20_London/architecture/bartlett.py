"""Gordon Street, Endsleigh Gardens and Taviton Street, an additive district module."""
from bartlett_parts import PALETTE,apply_materials
import bartlett_school,bartlett_ssees,bartlett_studio,bartlett_street,bartlett_central
EXCLUDE={483804431,40253190,343250647}
def omit(group,name,mat,center,size):
    return group in {'09 Bloomsbury / The Bartlett','09 Bloomsbury / School of Slavonic and East European Studies'}
def prepare():
    from campus_api import excavate
    import bloomsbury
    excavate('01 Site / Datum',bartlett_ssees.EXCAVATION)
    bloomsbury.box=bartlett_ssees.carve_surface(bloomsbury.box)
def build():
    bartlett_studio.prototypes()
    bartlett_school.build()
    bartlett_ssees.build()
    bartlett_street.build()
    bartlett_central.build()
