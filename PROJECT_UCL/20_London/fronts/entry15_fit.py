"""Build the two street-door camera records without loading the campus."""
import json
from pathlib import Path
import south15_survey as gate, darwin15_survey as stair
from darwin15_parts import DOOR, Y0, H, T, W, STAIR, PAD, HEAD
def collect():
 z=gate.fit()
 d=stair.solve([HEAD,STAIR-DOOR,W,PAD],step=T,height=H)
 points=[[u,0,a]for a in [.018+H*6,.018+H*6+HEAD]for u in (.9,-.9)]
 points+=[[STAIR-DOOR+i*W*.5,PAD+(6-j)*T,.018+j*H]for i in (0,1,-1)for j in (1,6)]
 return {'gower':dict(source='https://commons.wikimedia.org/wiki/File:South_Gate,_Univ_Lond_Univ_Coll.jpg',grid=[864,1152],origin=[74.97,-65.365],**z),
         'darwin':dict(source=stair.SRC,grid=[200,150],origin=[DOOR,Y0],marks=points,**d)}
if __name__=='__main__':
 a=collect()
 Path(__file__).with_suffix('.json').write_text(json.dumps(a,ensure_ascii=False,indent=1)+'\n')
 print(a['gower']['fit_rms'],a['darwin']['rms_px'])
