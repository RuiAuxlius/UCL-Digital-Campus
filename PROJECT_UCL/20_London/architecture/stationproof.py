import geo,euston
def build():
 geo.group('Euston · test pad')
 euston.cut(geo.box)('Municipal test pad',(0,0,-.29),(1500,1600,.314),'ewScar')
