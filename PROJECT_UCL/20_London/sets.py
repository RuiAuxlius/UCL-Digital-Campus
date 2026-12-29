"""Layer order shared by the complete campus and portable shooting sets.
The isolated courtyards save memory on an 8 GB Mac. They do not displace
the full campus model. One source for all architectural geometry and cameras.
"""
SLATE='streets,grove,transport,people,study_break,cyclesport,masonry,civic,stonework,fenestration,medallion,gateway,lantern,showers,casts,optics'
QUAD='streets,grove,transport,people,study_break,cyclesport,masonry,civic,acanthus,ashlar,stonework,fenestration,medallion,gateway,horology,lantern,showers,casts,optics'
DOME='streets,grove,transport,people,study_break,cyclesport,masonry,civic,acanthus,ashlar,stonework,raking,fenestration,cornice,medallion,axis,pollinators,terrace_lights,gateway,horology,lantern,flyloft,showers,casts,optics,recess'
LONDON='streets,skyline,north,unionlife,bartlett,gower,engineering,medical,torrington,fitz,ramsay,endsleigh,museum,teaching,gallery,maps_faculty,maps_union,maps_earth,graduate,refectory,gym,queen,squares,learn,peacegarden,cruciform_detail,westend,flyloft,botanic,grove,parkland,transport,euston,people,study_break,readers,cyclesport,masonry,civic,acanthus,ashlar,stonework,raking,fenestration,cornice,medallion,axis,pollinators,terrace_lights,gateway,horology,lantern,showers,casts,city,optics,airborne,recess'
if __name__=='__main__':
 import sys,argparse,subprocess
 from pathlib import Path
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('set',choices=('slate','quad','dome','london'))
 parser.add_argument('name')
 parser.add_argument('--master',action='store_true')
 a=parser.parse_args()
 d=Path(__file__).resolve().parent
 if a.master and a.set!='london':parser.error('--master requires the full campus')
 cmd=[sys.executable,'-u',str(d/'studio.py'),a.name,'--base','all'if a.set=='london' else'core','--start','284','--include',globals()[a.set.upper()]]
 if not a.master:cmd.append('--proof')
 print('Building',a.set,flush=True)
 subprocess.run(cmd,check=True,cwd=str(d))

