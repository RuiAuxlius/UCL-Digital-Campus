"""Modelled detail for the back of the making workshop.
All local distances are metres. These are visual studies of the loose
contents. No contemporary inventory or operational signage is implied.
"""
from making15_parts import *
from making15_cases import loft

def flex(f,name,handles,r,key,n=15):
 # Interpolating Catmull-Rom lead between the working surface and a socket.
 controls=[handles[0],*handles,handles[-1]];points=[]
 for j in range(len(handles)-1):
  a,b,c,d=controls[j:j+4]
  for k in range(n):
   t=k/n
   points.append(f.p(*[u+.5*t*(v-x+t*(2*x-5*u+4*v-y+t*(-x+3*u-3*v+y))) for x,u,v,y in zip(a,b,c,d)]))
 path(name,points+[f.p(*handles[-1])],r,key,6)

def printer(f,u,h,i,j):
 # Two banks with open interiors behind a glazed outer cabinet.
 for s in (-1,1):
  f.b('Cast column',u+.338*s,.476,h+.42,.051,.657,.693,'Ivory',.006)
  f.b('Side bead',u+.305*s,.795,h+.425,.016,.022,.681,'Silver')
  f.b('Glide',u+.271*s,.62,h+.444,.021,.027,.614,'Lead',.003)
  f.span('Rail', (u+.239*s,.647,h+.139),(u+.239*s,.647,h+.722),.009,'BrightSteel',7)
  f.b('Chassis',u+.311*s,.214,h+.435,.022,.082,.611,'Steel')
  for p in (h+.14,h+.689):
   f.disk('Threaded insert',u+.335*s,.812,p,.006,.014,'Inox',7)
 f.b('FDM   /   base',u,.475,h+.087,.724,.69,.122,'Ivory',.007)
 f.b('FDM   /   top',u,.475,h+.778,.724,.69,.077,'White',.006)
 f.b('Reveal',u,.158,h+.424,.646,.062,.619,'Ice' if j==0 else 'Greywall')
 f.b('Top bar',u,.808,h+.702,.623,.027,.057,'Inox')
 f.b('Light',u,.513,h+.733,.591,.102,.012,'PaleBlue'if not j else'Cold')
 f.b('Bed',u,.469,h+.221,.481,.427,.032,'Graphite',.004)
 f.b('Substrate',u,.469,h+.242,.463,.413,.01,'PaleGlass')
 f.b('Carriage',u,.438,h+.183,.249,.295,.058,'Steel')
 f.b('Gantry',u,.561,h+.613,.612,.052,.033,'Inox')
 x=u+(.111 if j else -.095)*i
 f.b('Print head',x,.573,h+.586,.102,.106,.103,'Dark',.005)
 f.b('Extruder',x,.625,h+.583,.073,.029,.084,'Aluminium')
 f.span('Nozzle',(x,.598,h+.553),(x,.598,h+.504),.013,'Brass',9,.004)
 for a in range(5):f.b('Fin',x,.644,h+.551+.016*a,.061,.008,.005,'GreyIron')
 flex(f,'Head cable',[(u-.186,.212,h+.683),(u-.044,.334,h+.699),(x+.057,.524,h+.681),(x,.574,h+.627)],.006,'Black',6)
 f.b('Controller',u+.178,.827,h+.084,.217,.028,.078,'Shadow',.005)
 f.b('LCD',u+.15,.844,h+.084,.121,.011,.052,'LCD' if i else 'Blue',.001)
 f.disk('Encoder knob',u+.251,.858,h+.084,.022,.024,'Ebony',12)
 f.b('Sticker',u-.225,.835,h+.079,.114,.019,.047,'Ivory')
 f.sign(u-.225,.846,h+.07,'0'+str(j*3+i+2),.024,'Ink',limit=.087,depth=.0008)
 for a in range(12):f.b('Vent',u-.111+.012*a,.818,h+.081,.005,.012,.047,'Cover')
 if not (i==-1 and j==1):
  # Sectioned ceramic studies on the printer stage, viewed through glass.
  profiles=[];base=.047+.015*(1+i)
  for a in range(13):
   t=a/12.;r=base*(1.+.294*sin(2*pi*t+i)+.074*cos(t*9.7))
   profiles.append((t*(.194+.028*i-.065*j),0.,0.,r,r*.96,t*1.4))
  profiles.extend([(profiles[-1][0],0.,0.,r*.843,r*.796,1.4),(profiles[-1][0]-.033,0.,0.,r*.811,r*.773,1.311)])
  key=('AquaInk','Chalk','Clay','Honey','Azure','Ivory')[i+1+j*3]
  loft(f,u,-.0+.47,h+.247,profiles,key,'Twisted sample',16,.085,cap=False)
 for s in (-1,1):
  f.b('Clip hinge',u+.352*s,.913,h+.173,.054,.033,.061,'Inox')
  f.disk('Hinge pin',u+.352*s,.936,h+.173,.007,.013,'Graphite',7)
 f.b('Cover',u,.889,h+.424,.783,.013,.862,'LowIron')
 f.b('Door edge',u,.897,h+.855,.771,.017,.018,'Inox')

def circuit(f,a,z,i):
 # Articulated lamp, connector plate, plugs, silicone cables and storage.
 q=a-.727;d=.846
 for s in (-1,1):
  f.span('Tension spring',(q-.046,.856+.015*s,z+1.147),(q-.105,.859+.015*s,z+1.472),.009,'Inox',9)
  f.disk('Swivel',q+.774,d,z+1.607+.142*s,.013,.029,'Inox')
 ring('Lamp tube',f.p(q+.774,.835,z+1.607),1,.141,.008,'WhiteLite',28)
 for j in range(20):
  ang=2*pi*j/20
  f.disk('Diode',q+.774+.143*cos(ang),.846,z+1.607+.143*sin(ang),.004,.009,'CreamWire',7)
 flex(f,'Coil lead',[(q+.778,.8,z+1.74),(q+.735,.769,z+1.914),(q+.194,.75,z+1.976),
       (q-.151,.737,z+1.58),(q-.037,.736,z+1.143),(q+.152,.471,z+.951),(a-.47,.274,z+1.044)],.006,'Graphite',7)
 # Protective silicone mat and incomplete sample board.
 f.b('Mat',a-.431,.522,z+.932,.476,.433,.009,'AquaInk',.003)
 f.b('Study',a-.47,.523,z+.943,.19,.117,.011,'Forest')
 for k in range(9):
  f.b('Contact',a-.545+k*.019,.582,z+.952,.009,.017,.007,'Latten')
 for k in range(3):
  f.b('Connector',a-.537+.07*k,.488,z+.961,.049,.028,.024,'Ink')
 f.b('Rule',a-.45,.251,z+.941,.451,.033,.006,'Steel')
 for k in range(42):
  f.b('Graduation',a-.653+.01*k,.25,z+.945,.0013,.024 if k%5==0 else .012,.001,'Graphite')
 # Side panel, two bundled test leads, vents, dials and a fine tip holder.
 for k in range(11):
  f.b('Recess',a+.755,.293+k*.026,z+1.048,.003,.011,.116,'Soot')
 for k,s in enumerate((-1,1)):
  colour=['Signal','Ebony'][k]
  x=a+.512+.078*k
  f.disk('Plug',x,.714,z+.99,.012,.055,colour)
  flex(f,'Soft lead',[(x,.712,z+.99),(x+.014*s,.766,z+.962),(x-.026,.835,z+.942+.009*k),
        (a+.201,.887-.035*k,z+.939+k*.013),(a+.232,.974,z+.941),(a+.14,.998,z+.943)],.0048,colour,8)
  f.span('Probe',(a+.14,.998,z+.943),(a-.027,.979,z+.943),.011,colour,8,.006)
  f.span('Tip',(a-.027,.979,z+.943),(a-.069,.973,z+.943),.0022,'Steel',6)
 # A small flyleaved index on each side of the pegboard.
 for u in (a-.515,a+.511):
  f.b('Index card',u,.106,z+1.569,.182,.013,.136,'White',.002)
  f.b('Rule',u,.115,z+1.611,.161,.004,.015,'Blue')
  for k in range(4):
   f.b('Type',u-.019*(k%2),.115,z+1.584-.018*k,.146-.038*(k%2),.002,.005,'Lead')
  f.disk('Pin',u,.122,z+1.629,.006,.013,'Safety')
finish('paint',AquaInk='437c80',CreamWire='f2ead4')
