"""Only the two test bays. Production uses the full modules."""
import geo
def build():
 import portico,grove
 portico.stairs(False)
 geo.group('01 Site / Study break • tester')
 geo.box('Upper flight wall',(0,.437,6.274),(26.,.651,12.548),'step')
 grove.furniture()
 geo.box('Court',(0,-22,-.102),(64.,29.,.213),'paving')
 for sign in (-1,1):
  for i in range(4):grove.cafe(sign*(9.59+i%2*2.37),-23.45-i//2*3.15,0.,.36*i)
 for x,y,t in [(21.861,-10.689,.047),(24.765,-10.451,.053)]:geo.instance('Wire bench',(x,y,.006),t)

def finalise(s,report):
 if report.get('seated'):return
 import study_break
 study_break.animate(s,None,report)
