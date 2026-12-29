"""Longer walks using the same geometry. Keep the first 26 camera IDs stable."""
from campus_api import route,ROUTES
def build():
    import travel
    base=list(ROUTES.values())
    if len(base)!=26:return
    start=[[x,y,travel.level(x,y)+1.66] for t,x,y,_,_ in travel.P if t<=67.5]
    route('Gower Street • Main Quad, portico and Donaldson',start+base[2])
    route('Gower Street • Cruciform to Grant Museum',[base[0][0],[-.19,-76.8,1.594],[1.23,-75.175,1.593],[43.79,-75.42,1.596],[45.28,-77.166,1.597],[45.61,-97.97,1.6],base[22][0]])
    route('Gordon Street • Theatre to Student Centre',[base[24][0],[12.91,97.755,1.644],[33.676,97.32,1.615],[35.182,96.01,1.617],base[9][0]])
    route('North Cloisters • Octagon to Jeremy Bentham Room',base[3]+base[5][1:])
