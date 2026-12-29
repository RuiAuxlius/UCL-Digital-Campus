"""In-memory unit checks only. No scene assembly, bpy, file writing or export."""
import ast
import math
from pathlib import Path
from bloomsbury_materials import FINISH
from exchange_glb import pbr

SOURCES=('gordon_light','recital','gallery_cinema','cornice','union_hearth','learn_forum',
         'pit_play','pit_desks','pit_shell','pit_keys','pit_strings','unionlife','westend',
         'cruciform_waterhouse_mats','gallery_common','casts','pollinators','terrace_lights')

def palette(module):
    """Read module literals without executing geometry, survey or Blender imports.
    Named unpackings such as **well.P are resolved by listing their source module.
    """
    src=(Path(__file__).resolve().parents[1]/'architecture'/(module+'.py')).read_text()
    tree=ast.parse(src)
    name={'pit_desks':'P','pit_shell':'P','westend':'DETAIL','gallery_common':'COLOURS'}.get(module,'PALETTE')
    result={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            if isinstance(node.value,ast.Dict):
                result.update({ast.literal_eval(k):ast.literal_eval(v)for k,v in zip(node.value.keys,node.value.values) if k})
            else:
                assert isinstance(node.value,ast.Call) and node.value.func.id=='dict',module
                result.update({a.arg:ast.literal_eval(a.value)for a in node.value.keywords})
        if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call):
            if ast.unparse(node.value.func)==name+'.update':
                result.update({a.arg:ast.literal_eval(a.value)for a in node.value.keywords})
    if not result:raise ValueError(module)
    if module=='terrace_lights':
        # grade() copies the three parked frame variants from bicycle under a qV prefix.
        result.update({'qV'+k:v for k,v in palette('bicycle').items()})
    return result

def check():
    cols={}
    for src in SOURCES:
        q=palette(src)
        assert not (cols.keys()&q.keys()),src
        print(src,len(q),'keys')
        cols.update(q)
    assert set(cols)==set(FINISH),(set(cols)-set(FINISH),set(FINISH)-set(cols))
    results={};blend=[];emit=[]
    for k,col in cols.items():
        rgb=[(c/255)**2.2 for c in bytes.fromhex(col.lstrip('#'))]
        m=pbr(k,rgb)
        p=m['pbrMetallicRoughness']
        factors=[*p['baseColorFactor'],p['roughnessFactor'],p['metallicFactor'],*m.get('emissiveFactor',())]
        assert all(math.isfinite(v) and 0.<=v<=1. for v in factors),k
        assert p['baseColorFactor'][:3]==rgb and m['name']==k
        assert (p['baseColorFactor'][-1]<1.)==(m.get('alphaMode')=='BLEND')
        if 'alphaMode' in m:blend.append(k)
        if 'emissiveFactor' in m:
            assert len(m['emissiveFactor'])==3 and max(m['emissiveFactor'])>0
            emit.append(k)
        results[k]=(p['metallicFactor'],p['roughnessFactor'],p['baseColorFactor'][3])
    assert results['gcMirror']==(.955,.057,1.)
    assert results['gcMesh'][:2]==(.82,.408)
    assert results['pianoPin'][0]>.92 and results['pianoforte'][1]<results['pianoKey'][1]
    assert results['htSilver'][1]<results['htIron'][1] and results['fcHand'][1]<results['fcStone'][1]
    assert results['btLens'][0]>.86 and 'btLens' not in emit
    assert {'btSide','btLEDstrip','gcTask','gcSky','rigWarm','rigCool','htLamp','fcBar'}<=set(emit)
    assert set(blend)=={'btFrost','btCanopyMain','btCanopySide','wcGlass','wcGlass2','wcSheet',
                       'clearPaneWHWard','clearPaneWHLodge','clearPaneWHDormer','pitShield','ubEtch'}
    assert {'msWarm','msBulb','pkRedLED','pitBlue','pkMintLED','pkAmberLED','qOpal','glLED'}<=set(emit)
    assert results['pitGlassFeet']==(.834,.273,1.) and results['pkScreenGlass']==(0.,.097,1.)
    assert results['pitShield'][2]<results['clearPaneWHWard'][2]<results['ubEtch'][2]<.5
    assert results['psFiddleBack']==results['psCelloBack']==(0.,.327,1.)
    assert results['psLacquer'][0]>.83 and results['psBell'][1]<results['psBellShade'][1]
    assert results['ubGlaze'][2]==1. and results['ubEtch'][1]>.44
    assert results['qVstopCoral']==results['qEye'] and results['qVchromium']==results['qBar']
    assert results['glGilt'][0]>.8 and results['glCast'][1]>results['gcWriting'][1]
    assert results['weCherry'][1]>.7 and results['weMirror'][0]>.96 and results['suMirror'][1]<.06
    old=pbr('georgianPane',[.3,.2,.1])['pbrMetallicRoughness']
    assert results['wcGlass']==(old['metallicFactor'],old['roughnessFactor'],old['baseColorFactor'][3])
    print('PASS',len(results),'profiles,',len(blend),'alpha blends,',len(emit),'emissive colours')

if __name__=='__main__':check()
