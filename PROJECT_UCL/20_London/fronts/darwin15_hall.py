"""Darwin public foyer. Static reception, open access lane and lift fronts.

The elevations reproduce the documented views at hand height; connecting
walls, depths, finishes and fixtures are interpreted from photographs.
"""
from darwin15_parts import *
from darwin15_walk import flags,panels
LEFT=164.894
RIGHT=175.993
DESK=168.033
COUNTER=-54.809
ELEV=174.341
GATE=-55.696
POSTS=(168.679,169.966,171.146,172.462)
LANE=(POSTS[0]+POSTS[1])/2
CEIL=4.958

def floor():
 group('22 Foyer / terrazzo and reveals')
 # Hold the old stair and service sequence in their pre-existing coordinates.
 box6(164.724,176.227,S,Y0,.848,Z-.016,'Stain','Foyer slab')
 flags(164.724,176.227,S,Y0,Z,19,6,('Tile','Ivory','Tile','Tile2','Tile2','Tile3'),'Terrazzo')
 box6(164.618,LEFT,-65.355,-53.401,Z-.058,5.159,'Plaster','Office wall')
 box6(RIGHT,176.311,-65.299,-53.201,Z-.058,5.039,'Plaster','Lift wall')
 box6(164.636,176.28,-65.342,-53.499,CEIL,5.18,'White','Foyer ceiling')
 box6(164.59,166.165,-53.741,-52.441,.0,5.141,'Plaster','Right return')
 box6(171.622,176.328,-53.671,-53.493,.134,5.141,'Porcelain','Left return')
 box6(171.555,176.311,S,-56.641,Z,5.091,'Plaster','Lift return')
 box6(171.628,172.221,-56.864,-56.711,Z,5.058,'Plaster','Short return')
 # Blind pocket behind the office wall beneath the upper stair arch.
 box6(164.812,166.223,-61.72,-56.489,.809,4.965,'Plaster','Stair reveal')
 box6(164.795,168.066,-56.733,-56.431,.951,4.951,'White','Office wall')
 box6(168.086,168.116,-56.528,-56.437,Z,4.884,'Linen','Office arris')
 # Dado and corner guards.
 for x in (LEFT,ELEV):
  P(x,COUNTER,Z+.068,.074,3.551,.137,'Mouse','Skirting')
 for a,b in ((164.894,166.245),(171.628,ELEV)):
  P((a+b)/2,Y0-.174,Z+.071,b-a,.056,.143,'Mouse','Skirting')
 # Change from anthracite entrance mat to reflective terrazzo at the rear
 # edge of the gates. The stair is left open for the original descent.
 box6(168.392,172.643,-56.303,Y0-.228,Z-.011,Z+.008,'Mat','Inset mat')
 box6(168.981,171.042,Y0-.231,Y0-.154,Z-.011,Z+.008,'Mat','Entrance mat')
 for x in (168.379,172.661):P(x,-55.031,Z+.011,.022,2.545,.01,'Satin','Mat edging')
 for i in range(38):P(170.515,-56.26+i*.067,Z+.009,4.221,.008,.002,'Trim','Coir strips')
 P(170.511,-56.303,Z+.009,4.293,.018,.012,'Aluminium','End strip')
 box6(168.322,170.066,S+.026,S+.329,Z-.001,Z+.006,'Office','Stair mat')
 # Suspended panels are drawn individually. A narrow lighting recess over
 # the reader line picks up the brushed faces and the metal upper handrail.
 box6(164.897,175.995,-56.583,-53.684,4.624,4.967,'Plinth','Suspended backing')
 for i in range(18):
  for j in range(5):
   w=.615;h=.578
   x=164.904+w*(i+.5);y=-56.579+h*(j+.5)
   if i in (2,7,10,14)and j in (1,3):
    P(x,y,4.598,w-.011,h-.013,.061,'Enamel','Ceiling light')
    P(x,y,4.56,w-.079,h-.082,.019,'Opal' if i<11 else 'Bright','Diffuser')
    for s in (-1,1):P(x+.169*s,y,4.549,.007,h-.079,.012,'Linen','Diffuser edge')
   else:P(x,y,4.613,w-.005,h-.005,.04,'Porcelain' if (i+j)%4 else 'White','Ceiling tile')
 for y in (-53.736,-56.555):P(170.331,y,4.572,11.026,.089,.087,'Cloud','Cross batten')
 box6(164.947,175.968,-56.588,-56.55,4.52,CEIL,'Linen','Soffit return')
 for x in (167.572,171.934):
  for i in range(7):P(x+i*.044,-55.143,4.583,.023,.232,.009,'Mouse','Air grille')

def desk():
 group('23 Reception / pass-through')
 f=Face(DESK,COUNTER,pi/2)
 # White wall, side flyer case and burgundy curved transaction shelf.
 a=-.864;b=1.008
 f.fill(-1.742,a,-.17,.039,Z,4.626,'Plaster','Door reveal')
 f.fill(b,1.239,-.182,.031,Z,4.626,'White','Window reveal')
 f.fill(a,b,-.183,.041,Z,Z+.709,'Porcelain','Spandrel')
 f.fill(a,b,-.181,.038,Z+2.042,4.624,'Porcelain','Screen head')
 f.box(.077,.063,Z+.075,1.986,.041,.151,'Mouse','Skirting')
 f.box(.077,.081,Z+.132,1.951,.04,.031,'Chalk','Trunking')
 f.box(.463,.111,Z+.076,.754,.067,.083,'Plaster','Spur')
 f.box(-.614,.049,Z+.369,.163,.018,.087,'Lead','Socket')
 for i in (-1,1):f.dot(-.614+.041*i,.066,Z+.371,.024,.011,'Black','Outlet',8)
 # Build the shelf as a fan of adjacent radial boards. A continuous outer
 # face and a round fascia preserve the small bow across the counter.
 width=.993
 n=24
 edge=[(-width+2*width*i/n,.175+.084*(1-((2*i-n)/n)**2))for i in range(n+1)]
 for i,((u,d),(v,D1)) in enumerate(zip(edge,edge[1:])):
  plate([f.p(u,-.425,0)[:2],f.p(u,d,0)[:2],f.p(v,D1,0)[:2],f.p(v,-.425,0)[:2]],Z+.706,Z+.778,
        'CherryRed','Bowed reception shelf')
  f.tube((u,d,Z+.716),(v,D1,Z+.716),.01,'Rosewood','Edge band')
 f.box(.069,-.029,Z+1.89,1.881,.016,.261,'Clear','Upper screen')
 f.frame(.071,.019,Z+1.409,1.932,1.342,.094,.059,'White','Service window')
 # Glazing on either side of the clear service opening.
 for l,r in ((-.812,-.287),(.618,.956)):
  f.box((l+r)/2,.001,Z+1.251,r-l,.018,.925,'Clear','Side light')
  f.box(l if l>0 else r,.027,Z+1.256,.044,.077,.956,'White','Mullion')
 f.box(.067,.031,Z+1.745,1.807,.078,.049,'White','Transom')
 f.box(.119,.036,Z+1.899,.041,.071,.261,'White','Fanlight mullion')
 f.box(.169,-.045,Z+.857,.878,.018,.159,'Tint','Low screen')
 f.box(.164,-.03,Z+.941,.924,.037,.024,'Chalk','Screen edge')
 # Visitor identification appears in the photographed position.
 placard(f,.074,.079,Z+2.351,1.24,.325,[('Darwin Building',.19,.084),('Reception',-.142,.061)],edge='Graphite')
 f.label('UCL',.559,.114,Z+2.281,.064,'Cloud','Wordmark',width=.193,depth=0)
 f.box(-1.305,.135,Z+1.938,.597,.163,.378,'Graphite','Display',.013)
 f.box(-1.305,.225,Z+1.938,.554,.025,.332,'BlackGlass','Monitor')
 f.tube((-1.479,.089,Z+1.733),(-1.478,.089,Z+1.181),.009,'Lead','Cable',7)
 # Leaflet racks, hearing loop and standing cards with fine paper edges.
 for i,(x,w,h,k) in enumerate(((-.819,.217,.312,'Cyan'),(-.658,.142,.244,'Navy'),(-.501,.141,.177,'RedInk'),(.631,.18,.291,'Navy'),(.799,.149,.163,'Gold'),(.92,.089,.223,'Cyan'))):
  for j in range(3):
   f.box(x,.098+j*.014,Z+.777+h*.5-j*.009,w,.012,h,'Paper' if j!=2 else k,'Stacked leaflets')
  f.box(x,.142,Z+.784+h*.771,w*.821,.004,.021,'Paper','Band')
  for j in range(3):f.box(x,.145,Z+.774+h*(.524-.076*j),w*(.75-.08*j),.004,.006,'Cream','Caption')
  f.box(x,.171,Z+.824,w+.017,.012,.097,'Clear','Acrylic lip')
  for s in (-1,1):f.box(x+s*w*.5,.103,Z+.862,.006,.134,.159,'Clear','Acrylic bracket')
 # Small blue inductive-loop symbol, made from arc segments.
 q=f.at(-.332,.157)
 q.box(0,0,Z+.864,.128,.022,.163,'BluePlaque','Loop sign')
 for j in range(12):
  a=-.33+pi*1.29*j/12
  p=lambda u:(.033*cos(u),.013,Z+.883+.037*sin(u))
  q.tube(p(a),p(a+pi*1.29/12),.003,'Paper','Ear',5)
 for a,b in (((-.021,.017,Z+.852),(-.009,.017,Z+.828)),((-.009,.017,Z+.828),(.014,.017,Z+.852)),((-.043,.017,Z+.803),(.041,.017,Z+.913))):
  q.tube(a,b,.003,'Paper','Loop',5)
 # Office depth: bulletin board, paperwork, cabinets, task chair and monitor.
 panel(f,-.128,-2.992,Z+1.362,2.515,1.416,'Pin','Burgundy board','Aluminium')
 for i,(u,v,w,h,k)in enumerate(((-1.13,1.496,.261,.332,'BluePlaque'),(-.851,1.465,.227,.288,'Lake'),(-.512,1.55,.297,.21,'RedInk'),(-.163,1.378,.287,.412,'Gold'),(.14,1.444,.239,.28,'RedInk'),(.444,1.309,.272,.369,'Mint'),(.817,1.61,.271,.211,'Cyan'),(-.779,.978,.247,.181,'Navy'))):
  flyer(f,u,-2.961,Z+v,w,h,k,seed=i)
  f.dot(u,-2.948,Z+v+h*.431,.008,.012,'BluePlaque'if i%2 else 'RedInk','Pin',6)
 for x in (-1.013,-.256,.507):
  f.box(x,-2.748,Z+.341,.753,.379,.678,'Cloud','Low cabinet')
  for i in range(3):
   f.box(x,-2.537,Z+.152+i*.2,.734,.059,.189,'Porcelain','Drawer')
   f.box(x,-2.486,Z+.192+i*.2,.186,.035,.019,'Steel','Drawer pull')
 for i in range(23):
  x=-.859+i*.06
  f.box(x,-2.762,Z+.836,.054,.257,.293,('White','RedInk','Linen','Navy','RedInk','Paper','Mouse')[i%7],'Folder')
  f.box(x,-2.626,Z+.852,.044,.011,.083,'Linen','Spine label')
 # Chair and office monitor. Dark back faces the visitor.
 f.box(-.543,-.585,Z+.738,.844,.42,.068,'Sand','Worktop')
 f.box(-.551,-.55,Z+.791,.247,.132,.038,'Graphite','Stand')
 f.box(-.551,-.541,Z+.924,.063,.069,.258,'Plane','Stand')
 f.box(-.533,-.534,Z+1.103,.482,.061,.296,'Graphite','Monitor',.009)
 f.box(-.528,-.573,Z+1.102,.432,.024,.262,'LCD','Screen')
 for k in range(12):f.box(-.672+k*.024,-.498,Z+1.151,.008,.014,.045,'Plane','Slots')
 f.box(-.512,-1.324,Z+.483,.506,.478,.09,'Office','Chair seat',.031)
 f.box(-.512,-1.573,Z+.789,.47,.096,.583,'Office','Chair back',.025)
 post(*f.p(-.515,-1.338,Z+.252),.036,.434,'Steel','Piston')
 for i in range(5):
  p=f.p(-.515+.278*cos(i*tau/5),-1.338+.278*sin(i*tau/5),Z+.045)
  tie(f.p(-.515,-1.338,Z+.114),p,.016,'Graphite','Spoke')
  post(*p,.03,.057,'Graphite','Caster',8)

def gates():
 group('24 Open geared gates / glass leaves')
 # A visitor sees three black cheeks, a red cross on the centre pedestal
 # and the oak stair beyond. Transparent panels park beside the pedestals.
 # This is visual street furniture with a continuous open centre aisle.
 for idx,x in enumerate(POSTS):
  f=Face(x,GATE,pi)
  half=.157 if idx in (1,2) else .196
  # Vertical brushed front with a faceted radiused drum.
  for inset,front,z,h,m in ((.025,.517,.012,.087,'Black'),(.008,.549,.087,.895,'Inox'),(0,.561,.895,.943,'Inox')):
   w=half-inset
   poly=[]
   for y in (-1,1):
    for i in range(19):
     q=pi*i/18
     poly.append(f.p(y*w*cos(q),y*(front+.128*sin(q)),0)[:2])
   # Orient to a common counterclockwise XY loop for cap normals.
   plate(poly[::-1],Z+z,Z+h,m,'Gate drum')
  for s in (-1,1):
   f.box(s*(half-.008),0,Z+.494,.027,1.087,.831,'BlackGlass','Side access')
   for a in (-1,1):f.box(s*(half-.007),a*.513,Z+.501,.031,.039,.822,'Aluminium','Corner extrusion')
   f.box(s*(half-.038),.017,Z+.927,.061,1.058,.063,'Satin','Rim',.007)
   f.box(s*(half-.054),-.196,Z+1.166,.012,.607,.45,'Water','Retracted leaf')
   f.box(s*(half-.054),-.196,Z+1.398,.013,.607,.013,'Tint','Polished edge')
   f.box(s*(half-.054),.104,Z+1.193,.015,.013,.418,'Tint','Polished edge')
   f.box(s*(half-.054),-.195,Z+.947,.043,.636,.016,'Graphite','Glazing channel')
   f.box(s*(half-.054),-.196,Z+1.397,.016,.613,.008,'Pine','Laminated edge')
   for j in range(3):
    f.box(s*(half-.052),-.433+j*.054,Z+1.316,.017,.04,.014,'Porcelain','Glazing manifestation')
  for d in (-1,1):
   # Rolled stainless nose returned in one piece, with a recessed plinth.
   for side in (-1,1):
    f.box(side*(half-.015),d*.548,Z+.495,.037,.018,.812,'Nickel','Return')
   f.box(0,d*.439,Z+.944,half*1.495,.265,.009,'Seal','Reader gasket',.003)
   f.box(0,d*.433,Z+.954,half*1.326,.241,.016,'Graphite','Reader housing',.006)
   f.box(0,d*.432,Z+.963,half*.951,.143,.005,'BlackGlass','Reader')
   # Printed card and a wave motif on the dark reader.
   f.box(0,d*.448,Z+.966,.061,.071,.003,'GreyTin','Badge')
   f.box(0,d*.448,Z+.969,.056,.065,.003,'BlackGlass','Badge')
   for j in range(3):
    r=.014+j*.007
    def pt(i):return (r*cos(.69+i*.221),d*(.411+r*sin(.69+i*.221)),Z+.971)
    for k in range(8):f.tube(pt(k),pt(k+1),.0013,'Nickel','Wave',5)
  f.dot(0,.687,Z+.671,.068,.032,'Aged','Escutcheon',26)
  f.dot(0,.691,Z+.671,.061,.019,'Black','Reader indicator',18)
  if idx==1:
   # A removable desk notice clipped to the centre pedestal, as in the
   # frontal entrance view. Type is indicative and carries no access rules.
   f.box(0,.015,Z+1.125,.337,.019,.243,'Water','Clear sign sleeve',.004)
   f.box(0,.023,Z+1.127,.314,.008,.222,'Paper','Notice')
   f.box(0,.031,Z+1.206,.311,.007,.024,'Navy','Head stripe')
   f.label('DARWIN BUILDING',0,.039,Z+1.157,.021,'BlackInk',width=.261)
   f.label('Reception',0,.04,Z+1.108,.026,'Print',width=.2)
   for j,w in enumerate((.223,.198,.215)):f.box(0,.032,Z+1.077-.011*j,w,.004,.004,'GreyTin','Notice text')
   for s in (-1,1):
    f.box(s*.127,.003,Z+.996,.019,.065,.094,'Inox','Sign clip',.003)
    f.dot(s*.126,.036,Z+1.027,.006,.006,'Lead','Bolt')
   for s in (-1,1):f.tube((-.028,.695,Z+.671+s*.028),(.028,.695,Z+.671-s*.028),.007,'RedLamp','Illuminated marker',7)
  if idx==0:
   for s in (-1,1):f.tube((s*.031,.704,Z+.659),(0,.704,Z+.69),.008,'GreenLamp','Indicator',8)
   f.tube((0,.704,Z+.638),(0,.704,Z+.684),.008,'GreenLamp','Indicator',8)
  for j in range(3):
   f.box(0,.679,Z+.27-j*.021,.077,.016,.008,'GreyTin','Vent')
  for u in (-.059,.059):f.dot(u,.677,Z+.137,.008,.011,'Lead','Fixing',7)
  if idx in (0,3):
   s=1 if idx==0 else -1
   f.box(s*.395,.269,Z+.693,.438,.037,1.351,'Water','Guard panel')
   f.box(s*.395,.269,Z+1.366,.453,.046,.026,'Inox','Cap')
   f.box(s*.395,.269,Z+.084,.449,.048,.076,'Steel','Glazing shoe')
   f.box(s*.613,.269,Z+.715,.031,.06,1.297,'Aluminium','Guard stile')
 # Close the small gap to the lift lobby on the left, as a clear return.
 f=Face(173.676,GATE+.275,pi)
 f.box(0,0,Z+.694,1.224,.021,1.329,'Water','Lift screen')
 f.box(0,0,Z+1.363,1.283,.061,.028,'Inox','Cap')
 f.box(0,0,Z+.053,1.295,.085,.059,'Steel','Bottom rail')
 for x in (-.628,.612):f.box(x,0,Z+.677,.049,.076,1.36,'Aluminium','Guard')
 # Freestanding colour panel beside the reception window.
 f=Face(168.142,-53.946,pi/2)
 f.box(0,0,Z+.925,.514,.079,1.871,'Plinth','Poster frame')
 f.box(0,.041,Z+.968,.461,.018,1.699,'Mint','Poster')
 f.shape([(-.23,Z+1.366),(.23,Z+1.571),(.23,Z+1.82),(-.23,Z+1.82)],.052,.056,'Pink','Top panel')
 for i,k in enumerate(('Navy','RedInk','Lake','Indigo')):
  f.box(0,.056,Z+1.418-.142*i,.354,.009,.105,k,'Printed bands')
  f.dot(-.126,.064,Z+1.418-.142*i,.021,.007,'Paper','Pictogram')
  for j in range(2):f.box(.035,.063,Z+1.434-.142*i-.027*j,.212,.009,.008,'Paper','Caption')

def lifts():
 group('25 Lift lobby / pair')
 f=Face(ELEV,-55.145,-pi/2)
 f.fill(-1.623,1.542,-1.744,-.164,Z,4.952,'Porcelain','Lift zone')
 for c in (-.769,.671):
  # 700 mm opening between brushed trim, with a visible central seam.
  f.box(c,-.118,Z+1.066,.731,.084,2.136,'Graphite','Lift pocket')
  for s in (-1,1):
   f.box(c+s*.176,-.062,Z+1.04,.346,.051,2.047,'Inox' if s<0 else 'Satin','Sliding door')
   f.box(c+s*.35,-.013,Z+1.059,.014,.106,2.122,'GreyTin','Door guide')
   f.box(c+s*.398,.009,Z+1.087,.095,.192,2.172,'Linen','Lift jamb')
   f.box(c+s*.409,.103,Z+1.067,.042,.011,2.139,'Nickel','Facing')
  f.box(c,.003,Z+2.109,.73,.186,.105,'Nickel','Lift head')
  f.box(c,.008,Z+.012,.81,.164,.017,'GreyTin','Sill')
  for t in (-1,1):f.box(c,.022+t*.03,Z+.022,.726,.008,.006,'Shadow','Sill groove')
  f.box(c,.079,Z+2.307,.17,.03,.103,'BlackGlass','Lift indicator')
  f.label('G',c,.096,Z+2.308,.071,'Orange','Level',depth=.0007)
  f.box(c,.099,Z+2.45,.233,.014,.024,'Plinth','Lift label')
 for a,b in ((-1.566,-1.21),(-.324,.225),(1.11,1.529)):
  f.fill(a,b,-.189,.075,Z,Z+2.166,'White','Plaster between jambs')
  f.fill(a,b,.073,.1,Z,Z+.111,'Mouse','Dado')
 f.fill(-1.572,1.529,-.19,.075,Z+2.164,4.947,'Plaster','Lift head')
 f.box(-.044,.095,Z+1.053,.097,.039,.293,'Steel','Call plate')
 for i in (-1,1):f.dot(-.044,.128,Z+1.052+.056*i,.021,.019,'Graphite','Push',12)
 for s in (-1,1):
  f.box(-.044+s*.136,.094,Z+1.878,.068,.041,.22,'Box','Repeater')
  for z in (1.824,1.932):f.dot(-.044+s*.136,.12,Z+z,.021,.009,'Ink','Marker',7)
 panel(f,-.044,.084,Z+1.495,.228,.314,'Paper','Lift sheet','Linen',.026)
 flyer(f,-.044,.103,Z+1.495,.198,.284,'RedInk')
 # South return: closed timber door beside the lift pair.
 c=Face(173.406,-56.642,pi)
 c.fill(-.567,.567,.001,.059,Z,Z+2.668,'DarkWood','Reveal')
 panels(c,0,.069,Z+1.043,1.047,2.059,'Mahogany','Chestnut',2,3)
 c.box(0,.112,Z+2.375,1.021,.056,.446,'Smoke','Fanlight')
 c.box(.362,.124,Z+1.024,.078,.041,.513,'Nickel','Push plate')
 c.tube((.362,.174,Z+.865),(.362,.174,Z+1.201),.013,'Inox','Pull')
 c.box(.001,.118,Z+.141,.949,.041,.141,'Steel','Kick rail')
 c.frame(.001,.128,Z+1.338,1.179,2.661,.078,.071,'Cloud','Architrave')
 c=Face(172.965,Y0-.176,0)
 panel(c,0,.021,Z+1.424,1.219,.849,'Pin','Noticeboard','Aluminium')
 for j in range(4):
  u=-.424+j*.279
  flyer(c,u,.051,Z+1.574,.231,.31,('Cyan','Indigo','Brown','Mint')[j],seed=j)
  flyer(c,u,.051,Z+1.231,.218,.284,('Gold','Navy','BluePlaque','RedInk')[j],seed=j+1)
 c.box(0,.068,Z+1.422,1.182,.012,.795,'Clear','Acrylic cover')

def stairs():
 group('26 Split stair / landing daylight')
 # Original flights, rails, B40 and all three route levels survive. Replace
 # the blue rectangle in the backlight with separate diffusing clerestories.
 f=Face(X0,-61.458,pi)
 f.box(0,.126,3.856,3.391,.049,1.879,'Milk','Diffusing lightwell')
 for i in range(6):
  x=(i-2.5)*.561
  for z,h in ((3.135,.333),(4.088,1.372)):
   f.box(x,.156,z,.481,.023,h,('Milk' if i%3 else 'Opal') if z>4 else ('Haze' if i%2==1 else 'LightGloss'),'Pane')
   f.frame(x,.168,z,.507,h+.023,.046,.023,'Bronze','Bead')
  f.box(x,.175,4.49,.486,.056,.036,'Walnut','Vent transom')
  f.box(x,.212,4.462,.124,.042,.028,'Brass','Catch')
 f.box(0,.161,2.871,3.714,.387,.107,'Warm','Landing sill')
 f.box(0,.287,2.816,3.603,.143,.057,'Cill','Apron')
 # A single sign inside a narrow aluminium tray. Preserve the original
 # engLake board and raised lettering with a small air gap at the apron.
 apron=Face(X0,-61.381,pi)
 for i in (-1,1):
  apron.box(0,.078,1.594+i*.372,3.932,.048,.018,'Inox','Anodised return',.002)
  apron.box(i*1.953,.077,1.594,.021,.052,.755,'Inox','Tray end',.002)
  for a in (-1,1):apron.dot(i*1.896,.106,1.594+a*.312,.011,.008,'Inox','Countersunk bolt',10)
 apron.box(0,-.002,1.075,3.949,.036,.267,'Warm','Lit soffit reveal')
 apron.box(0,.022,.951,3.904,.044,.034,'Cill','Bullnose')
 apron.box(0,.008,2.053,3.97,.043,.123,'Warm','Upper return')
 apron.box(0,.052,2.108,3.961,.052,.052,'Graphite','Wall washer',.004)
 apron.box(0,.067,2.076,3.86,.023,.012,'WarmWhite','Trough light')
 f.box(0,.169,2.235,1.137,.247,.058,'Aluminium','Apron fitting')
 f.box(0,.188,2.209,1.032,.224,.056,'Opal','Diffusing panel',.016)
 for s in (-1,1):
  # Tie into original side rail without projecting across the lower flight.
  x=X0+s*2.782
  tie((x,S-.091,Z+1.054),(x,S-3.062,Z+2.713),.028,'Walnut','Wall handrail',10)
  for i in (0,3,7,10):
   y=S-.105-i*.279
   z=Z+.998+.155*i
   tie((x,y,z-.101),(x+s*.163,y,z-.101),.018,'Bronze','Handrail shoe',9)
   post(x,y,z-.018,.016,.194,'Brass','Bracket',9)
  x=X0+s*1.406
  post(x,S-.031,Z+.569,.037,1.07,'Aged','Upper flight newel',10)
  post(x,S-.031,Z+.125,.057,.193,'Brass','Newel foot',12)
  dome((x,S-.031,Z+1.107),.045,'Walnut','Rail end',10,4)
 # Two covered strips on the lower arch keep the downward flight legible.
 for x in (-1.411,1.411):
  f.box(x,.521,2.434,.498,.133,.087,'Plane','Luminaire')
  f.box(x,.521,2.384,.443,.101,.024,'Milk','Luminaire')
def build():
 floor()
 desk()
 gates()
 lifts()
 stairs()
 import darwin15_studies,darwin15_landing
 darwin15_studies.build()
 darwin15_landing.build()

