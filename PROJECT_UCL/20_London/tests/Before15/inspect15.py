from pathlib import Path
import json,subprocess
D=Path.cwd();B=D/'viewer/build'
S=D/'tests/LensesE'
obs=json.loads((S/'observations.json').read_text())
render=[d for d in obs if d['label']in ('view2541','view2545','view2521')]
for d in render:d['png']=d['png'].replace('015-','015-diag');d['warm']=2
(S/'diag.json').write_text(json.dumps(render))
shader=(B/'london015.metal').read_text()
spot='float3 c=b.rgb;\n    if(dist<=.0001)'
assert spot in shader
shader=shader.replace(spot,"""float3 c=b.rgb;
    if(dist<.001f)return half4(1,0,1,1);
    float3 coord=d*dist+u.cam.eye.xyz;
    return half4(saturate(dist/13.f),saturate(.5f+(coord.z*.15f)),saturate(.5f+ns.y*.5f),1);
    if(dist<=.0001)""")
(S/'diag.metal').write_text(shader)
subprocess.run([B/'London015','--pace',B/'UCL_015/bloomsbury',S/'diag.metal','960',S/'diag.json'],check=True)
