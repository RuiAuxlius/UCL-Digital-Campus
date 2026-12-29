from geo import *
def build(draft=True):
    group('02 Wilkins / Massing • measured axes')
    box('Octagon',(0,17.7,7.6),(24,19,15.2),'stone')
    box('Pedestal',(0,2.8,2.72),(24.7,10.4,5.44),'stone')
    box('Memorial',(0,-5.7,1.4),(12,6.9,2.8),'stone')
    for s in (-1,1):
        for i in range(11):box('Lower stair',(s*9.45,-9.91+i*3.2/11,(i+1)*.0825),(2.82,.295,(i+1)*.165),'step')
        box('Landing',(s*9.45,-4.625,.9075),(2.86,4.46,1.815),'stone')
        for i in range(6):box('Turn stair',(s*(7.87-i*2.2/6),-5.7,(1.815+(i+1)*.165)/2),(.37,2.24,1.815+(i+1)*.165),'step')
    for i in range(16):box('Upper stair',(0,-5.1+i*.28,(2.805+(i+1)*.165)/2),(11.7,.284,2.805+(i+1)*.165),'step')
    for i in range(10):
        x=(i-4.5)*2.54
        cyl('Shaft',(x,0,9.92),.57,8.96,'pale',24,.46);cyl('Cap',(x,0,14.01),.57,1.01,'pale',24,.82)
    box('Entablature',(0,4,15.55),(25,10,2.12),'trim')
    vs=[(x,y,z) for y in (-1,12) for x,z in [(-12.5,16.6),(12.5,16.6),(0,19.15)]]
    mesh('Gable',vs,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'pale')
    cyl('Drum',(0,15.5,17.1),6.22,5.1,'stone',48);sphere('Dome',(0,15.5,19.1),(6.22,6.22,7.2),'lead',48,32)
    cyl('Lantern',(0,15.5,27.1),1.12,3.7,'pale');cyl('Finial',(0,15.5,30),.12,3.4,'lead')
