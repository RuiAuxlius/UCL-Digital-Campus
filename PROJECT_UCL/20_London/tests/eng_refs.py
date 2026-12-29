"""Inspect visual references published by UCL and its project architects for review."""
from pathlib import Path
import sys,re,subprocess,html
from urllib.parse import urljoin,urlparse
base=Path(__file__).resolve().parent
links={
'lt':'https://www.accessable.co.uk/ucl/access-guides/roberts-building-lecture-theatre-106',
'front':'https://www.accessable.co.uk/ucl/access-guides/engineering-front-building',
'rob':'https://www.accessable.co.uk/ucl/access-guides/roberts-building-and-darwin-extension',
'mp':'https://www.accessable.co.uk/ucl/access-guides/malet-place-engineering-building',
'grim':'https://grimshaw.global/projects/education-and-science/ucl-new-engineering-building/',
'efb':'https://grimshaw.global/projects/education-and-science/ucl-roberts-building-extension/',
'iom':'https://www.instituteofmaking.org.uk/about/locations/bloomsbury',
'ucl':'https://www.ucl.ac.uk/engineering/about-ucl-engineering/getting-here',
'lib':'https://www.instituteofmaking.org.uk/materials-library/about',
}
def fetch(u,p):
    if p.exists():return True
    return not subprocess.run(['curl','-fLsS','--max-time','18','-A','Mozilla/5.0','-o',str(p),u]).returncode
for arg in sys.argv[1:]:
    name,*ids=arg.split(':')
    ref=links[name]
    p=base/f'eng_{name}.html'
    if not fetch(ref,p):continue
    txt=p.read_text()
    links2=[]
    for addr in re.findall(r'(?:src|data-src|href|data-bg|data-image|data-original|srcset)="([^"]+)"',txt):
        u=urljoin(ref,html.unescape(addr.split()[0]))
        if u in links2 or not re.search(r'\.(?:png|jpg|jpeg|webp)(?:\?|$)',u,re.I) or urlparse(u).scheme!='https':continue
        links2.append(u)
    if not ids:print(name,len(links2),[(k,url.split('/')[-1][:69]) for k,url in enumerate(links2[:18])]);continue
    for i in ids:
        u=links2[int(i)];file=base/f'eng_{name}{i}.jpg'
        if fetch(u,file):print(file.name,file.stat().st_size)
