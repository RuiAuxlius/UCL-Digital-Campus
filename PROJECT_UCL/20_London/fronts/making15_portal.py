"""The converted loading bay, sign blade and framed, partly lifted shutter.
Built open for the walk, as photographed on the Institute's location page."""
from making15_parts import *
from making15_elevation import fins
def mark(f,x,d,z,k='Vinyl',scale=1):
 # Contrasting sans and sloping serif letterforms on two real surfaces.
 a=scale
 f.sign(x-.05*a,d,z-.08*a,'Institute',.261*a,k,.018+1.303*a,.032,.003,stroke=.012)
 f.sign(x-.043*a,d,z-.398*a,'of Making',.291*a,k,1.384*a,.016,.003,serif=True,slant=.215,stroke=.009)
def opening():
 layer('12 • Institute of Making / blade sign and portal')
 u=ENTRE;f=Face(u,0)
 # Structural opening and side grille. Shutter partly raised. Cast aluminium
 # slats, the folded intake beneath the blade and sill are independently drawn.
 fins(f,-4.573,1.216,G,F1-.137,-.054,.064,'Inox','Stile grille')
 fins(f,3.874,1.224,G,F1-.137,-.054,.064,'Inox','Edge grille')
 fins(f,2.973,.584,G,F1-.137,-.054,.064,'Inox','Jamb grille')
 fins(f,-.625,6.673,4.434,F1-.146,-.052,.065,'Inox','Upper grille')
 fins(f,-3.093,1.673,2.356,3.077,-.038,.066,'Inox','Air slot')
 f.b('Frame',0,.016,4.226,4.536,.256,.391,'Sash',.009)
 f.b('Return liner',0,-.14,4.101,4.237,.371,.148,'Dark')
 for s in (-1,1):
  f.b('Portal leg',s*2.191,.021,2.203,.155,.251,4.344,'Sash',.006)
  f.b('Inner channel',s*2.095,-.122,2.108,.054,.183,4.152,'Lead')
  f.b('Inner seal',s*2.089,-.154,2.137,.027,.219,4.111,'Gasket')
  f.b('Fold stop',s*2.073,-.084,3.297,.027,.062,.349,'Steel')
  f.b('Door glass',s*1.026,-.067,3.487,2.007,.028,.506,'BlueGlass')
  f.b('Door rail',0,-.037,3.491+s*.321,4.162,.111,.148,'Zinc',.004)
  f.b('Seal',0,.014,3.499+s*.403,4.181,.055,.021,'Graphite')
  f.b('Upper glass',s*1.024,-.067,3.974,2.027,.028,.189,'LeafGlass')
 f.b('Central mullion',0,-.037,3.594,.098,.082,.894,'Zinc')
 f.b('Serial plate',1.793,.024,3.221,.297,.012,.051,'Slate')
 f.b('Code',1.792,.033,3.224,.159,.009,.016,'Honey')
 f.b('Door track',0.,.028,G+.019,4.243,.262,.047,'Inox')
 for i in range(33):f.b('Grip', (i-16)*.127,.028,G+.043,.008,.243,.005,'GreyIron')
 f.b('Side screen',-3.093,-.088,1.267,1.673,.107,2.445,'SmokeGlass')
 # Service leaf and narrow side light.
 f.fr('Service door',-3.257,.019,1.219,1.231,.156,2.346,.126,'Aluminium',.003)
 f.fr('Side light',-2.479,.018,1.219,.399,.158,2.346,.048,'Brushed',.003)
 f.b('Wire glass',-3.271,.007,1.188,1.008,.044,2.107,'SteelMirror')
 f.b('Vertical pull',-2.681,.133,1.229,.026,.051,.402,'Inox',.008)
 f.b('Handle post',-2.483,.139,1.155,.177,.07,.169,'BrightSteel')
 f.profile('Red switch',[(-2.571,.837),(-2.493,.759),(-2.415,.837),(-2.493,.916)],.081,.099,'Cross')
 f.sign(-3.272,.037,1.964,'Institute of Making',.067,'Slate',.902)
 f.b('Frost',-3.266,.036,1.858,.899,.016,.031,'Silver')
 for i in range(5):f.b('Manifestation',-3.308,.039,1.681-i*.077,.662-.079*(i%3),.009,.013,'Rule')
 f.b('Switch',-2.215,.161,.975,.064,.054,.087,'Lead')
 f.b('Status',-2.215,.195,.989,.022,.019,.01,'Red')
 # Suspended metal blade. Its lettering is visible from either end of
 # Malet Place. Rebuilding the type as volumes preserves side illumination.
 f.b('Intake casting',-3.128,.976,3.862,1.808,2.119,1.715,'Shadow')
 for s in (-1,1):
  a=Face(u-3.128+s*.913,-.984,s*pi/2)
  for j in range(18):
   a.b('Blade louvres',0.,.026,3.046+j*.095,2.128,.15,.066,'Aluminium')
   a.b('Blade highlight',0.,.109,3.059+j*.095,2.132,.036,.025,'BrightSteel')
  mark(a,.0,.136,4.044,'Decal',1.215)
 for j in range(18):
  f.b('Blade louvres',-3.128,2.109,3.046+j*.095,1.992,.179,.066,'Aluminium')
  f.b('Blade edge',-3.128,2.202,3.058+j*.095,2.003,.023,.019,'BrightSteel')
 f.b('Blade crown',-3.128,1.064,4.742,2.014,2.296,.055,'Zinc')
 f.b('Soffit',-3.128,1.045,3.031,1.932,2.114,.046,'Sill')
 f.b('Bulkhead',-3.128,1.051,2.998,.464,.193,.032,'WhiteLite')
 # Right jamb. Exposed bolts, folded edges, bright letterform.
 f.b('Painted plate',2.389,.042,2.223,.558,.219,4.409,'Sash',.004)
 for s in (-1,1):
  for z in (.076,.562,1.118,1.68,2.236,2.791,3.35,3.908,4.382):
   f.disk('Bolt',2.401+s*.204,.161,z,.011,.016,'Inox',7)
 f.sign(2.264,.157,3.414,'Institute',.329,'Snow',1.312,.051,.006,-pi/2)
 f.sign(2.269,.157,1.944,'of Making',.311,'Snow',1.482,.053,.006,-pi/2,True,.191)
 f.b('Base trim',2.392,.154,.058,.542,.027,.077,'Sill')
 # Public event board, temporary fitout. No dates or unsupported events.
 a=Face(6.307,-1.708,-.096)
 for s in (-1,1):
  x=s*.292
  for t in (-1,1):
   a.span('A-board leg',(x,t*.331,G),(x,.015,1.403),.017,'Dark',9)
   a.span('Crossbar',(-.28,t*.286,.267),(.28,t*.286,.267),.012,'Dark')
  a.span('Bent stay',(x,-.192,.674),(x,.185,.674),.012,'Zinc')
 a.b('A-board',0,.148,.813,.548,.074,1.119,'Placard',.005)
 a.b('Poster',0,.197,.772,.518,.027,.853,'Wash')
 a.disk('Crown',0,.013,1.283,.288,.098,'Gloss',20)
 a.disk('Marker',0,.046,1.375,.111,.015,'Turquoise',6)
 a.sign(0,.216,.994,'Materials',.117,'Ink',.47)
 a.sign(0,.216,.876,'Library',.129,'Ink',.468)
 for i in range(5):a.b('Poster rule',0,.219,.589-i*.028,.29-.01*(i%3),.012,.01,'Rule')
 a.b('Poster edge',0,.219,.681,.467,.012,.015,'Ratio')
def build():opening()

