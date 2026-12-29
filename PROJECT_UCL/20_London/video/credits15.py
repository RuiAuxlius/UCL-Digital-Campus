"""Credits shared by all rendered and posting copies."""
CREDITS='3D interpretation. Map data © OpenStreetMap contributors (ODbL) https://www.openstreetmap.org/copyright | © Environment Agency. Contains OS data © Crown copyright and database right. People adapted and animated from Digital Reality Lab, HSRD-100, https://huggingface.co/datasets/digitalrealitylab/HSRD-100 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/) | Poly Haven CC0 | VSCO 2 CE CC0 | field sounds by Joseph Sardin, BigSoundBank CC0. Not affiliated with UCL.'

def chapter_notes(path,music):
 rows=path.read_text(encoding='utf-8').splitlines()
 assert rows[3].startswith('comment=')
 rows[3]='comment='+CREDITS
 rows.insert(3,'composer=PROJECT UCL / '+music)
 path.write_text('\n'.join(rows)+'\n',encoding='utf-8')
