"""Package the field reader in a single installable Blender add-on."""
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def code():
 template=(D/'climate/bridge.py').read_text()
 reader=(D/'climate/decode.py').read_text().split('def verify(')[0]
 reader=reader[reader.index('def state('):].rstrip()
 assert template.count('# [FIELD READER]')==1
 return template.replace('# [FIELD READER]',reader)
if __name__=='__main__':
 text=code()
 out=D/'Explore/UCL_Campus_Fields.py';out.parent.mkdir(exist_ok=True)
 compile(text,str(out),'exec');out.write_text(text)
 print(out,len(text))

