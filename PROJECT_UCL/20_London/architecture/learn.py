"""Four learning buildings. Add 'learn' after legacy campus layers in studio.py.
All legacy alterations are confined to the corresponding generator call and
reverted even on failure. Published base modules on disk are left unmodified.
"""
import campus_api as api
import student_science as sc, ioe_arch as io
import learn_parts as p
import learn_centre as centre, learn_science as science, learn_arch as arch, learn_ioe as ioe

EXCLUDE=set()
sections={'centre':(centre,50),'science':(science,55),'arch':(arch,60),'ioe':(ioe,64)}
PALETTE={**sc.PALETTE,**io.PALETTE,**p.PALETTE}
for m,_ in sections.values():PALETTE.update(getattr(m,'PALETTE',{}))

def prepare():
    for m,_ in sections.values():m.prepare()

def build(which='all'):
    for name,(m,camera_id) in sections.items():
        if which in ('all',name) and camera_id in api.CAMERAS:m.build()

def apply_materials():
    p.apply_materials()
    for m,_ in sections.values():
        if hasattr(m,'apply_materials'):m.apply_materials()

