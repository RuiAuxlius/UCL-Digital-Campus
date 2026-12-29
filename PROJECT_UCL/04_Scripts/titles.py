"""Type and sound mix for the one-minute 24 fps edit. Apple system fonts only."""
from pathlib import Path
def mix(args,width):
    root=Path(__file__).resolve().parents[1]
    music=str(root/'13_Animation/After_Rain.wav')
    k=args.index('-vf')
    args[k:k]=['-i',music,'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','256k','-ar','48000','-metadata','title=After Rain | Bloomsbury','-metadata','comment=Architectural study · UCL Main Quadrangle, London · Map data © OpenStreetMap contributors, ODbL 1.0 · https://www.openstreetmap.org/copyright']
    k=args.index('-vf')+1
    def title(font,line,h,y,alpha,opac):
        return f"drawtext=fontfile='{font}':text='{line}':fontcolor=0xfffaf1@{opac}:fontsize={int(h*width/3840)}:x=(w-tw)/2:y=h*{y}:shadowcolor=black@0.6:shadowx=1:shadowy=2:alpha='{alpha}'"
    gain='min(1,max(0,min((t-0.48)/0.82,(5.7-t)/0.9)))'
    args[k]+=','+','.join([title('/System/Library/Fonts/Supplemental/Baskerville.ttc','After Rain',154,.777,gain,1),title('/System/Library/Fonts/Avenir Next.ttc','B L O O M S B U R Y      /      U C L      2 0 2 6',37,.876,gain,.96),'fade=t=in:st=0:d=0.66','fade=t=out:st=58.24:d=1.76'])
    return args
