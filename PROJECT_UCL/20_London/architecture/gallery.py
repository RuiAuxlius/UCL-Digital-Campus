"""Wilkins and the main library. Register after wilkins_inside and north.
This layer replaces selected 009 components in memory at build time.
Campus location, camera keys, and the original standalone code stay unchanged.
"""
from importlib import import_module
import campus_api as cap
import geo
from teaching import PALETTE as education
from gallery_common import COLOURS
import gallery_cinema as cinema
PALETTE={**education,**COLOURS,**cinema.PALETTE}
EXCLUDE=set()
ACTIVE=('law','flaxman','library','ground')
def studies():
    return [import_module('gallery_'+k) for k in ACTIVE]
def prepare():
    import wilkins_inside as w
    for m in studies():
        if hasattr(m,'install'):m.install(w)
    cinema.install(ACTIVE)
    # Retain route count before the old campus links are registered.
    original=w.cameras_and_routes
    def paths():
        original()
        for m in studies():
            if hasattr(m,'adapt'):m.adapt()
    w.cameras_and_routes=paths
def build():
    for m in studies():
        if hasattr(m,'extension'):m.extension()
    for m in studies():
        if hasattr(m,'views'):m.views()
    cinema.views(ACTIVE)
def apply_materials():
    from gallery_common import finishes
    finishes()
    cinema.finishes()

def audit_film(log=None):
    """Optional CPU check, in a fresh interpreter. See gallery_audit.py."""
    from gallery_audit import run
    return run(log)
