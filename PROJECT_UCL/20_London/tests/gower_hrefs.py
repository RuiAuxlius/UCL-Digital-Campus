"""Optional working references. Never copied to the Blender scene or published."""
import re,sys,subprocess
from pathlib import Path
base=Path(__file__).parent
refs=re.findall(r'src="(https://thumb.wikimedia.org[^"?]*jpg)',(base/'gower_street.html').read_text(),re.I)
for i,t in enumerate(refs):
 if len(sys.argv)==1: print(i,t.split('/')[-2]);continue
 if str(i) not in sys.argv:continue
 u=re.sub(r'/\d+px-', '/500px-',t)
 print(i,u,flush=True)
 for site in ('thumb','upload'):
  if not subprocess.run(['curl','-fLsS','-A','BloomsburyArchitectureStudy/1.0 (research, Wikimedia Commons)','--max-time','19','-o',str(base/f'gower_house{i}.jpg'),u.replace('thumb.wikimedia.org',site+'.wikimedia.org')]).returncode:break
