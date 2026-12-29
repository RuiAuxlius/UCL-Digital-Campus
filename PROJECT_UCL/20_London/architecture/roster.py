"""Digital Reality Lab HSRD-100, CC BY 4.0, 2025-2026. See data/performers/*.json.
Projection-free, metric meshes. Diffuse colours come from their own UV scans.
No source imagery of any site is used. Keys describe fictional roles, never identity.
"""
import bpy,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parents[1]
SRC=D/'data'/'performers'
CREDIT='HSRD-100 • Digital Reality Lab • https://huggingface.co/datasets/digitalrealitylab/HSRD-100 • CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ • retopology supplied, texture reduced and relit, rig and props by PROJECT UCL'
def load(code):
 d=np.load(SRC/(code+'.npz'))
 v=d['v'];f=d['f'];t=d['t']
 from fitting import repair
 return repair(v,f),f,t
def raw(code,col,offset=0):
 v,f,t=load(code)
 v[:,2]-=np.min(v[:,2])
 name='DRL '+code
 me=bpy.data.meshes.new(name+' • LOD 2')
 me.from_pydata(v.tolist(),[],f.tolist())
 me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 me.uv_layers.new(name='Recorded UV').data.foreach_set('uv',np.ascontiguousarray(t.ravel(),dtype='f4'))
 me.update()
 im=bpy.data.images.load(str(SRC/(code+'.jpg')),check_existing=True)
 im.name='Wardrobe '+code;im.pack()
 mat=bpy.data.materials.new('Twill • '+code)
 if not mat.use_nodes:mat.use_nodes=True
 tree=mat.node_tree;nodes=tree.nodes
 p=nodes.get('Principled BSDF')
 p.inputs['Roughness'].default_value=.738;p.inputs['Specular IOR Level'].default_value=.24
 p.inputs['Sheen Weight'].default_value=.071;p.inputs['Sheen Roughness'].default_value=.713
 tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-663,246);tex.label='Diffuse • Digital Reality Lab'
 val=nodes.new('ShaderNodeHueSaturation');val.location=(-304,239);val.inputs['Value'].default_value=.813;val.inputs['Saturation'].default_value=.888
 tree.links.new(tex.outputs['Color'],val.inputs['Color']);tree.links.new(val.outputs['Color'],p.inputs['Base Color'])
 me.materials.append(mat);mat.diffuse_color=(.103,.117,.161,1)
 ob=bpy.data.objects.new(name,me);col.objects.link(ob);ob['source']=CREDIT;ob['study']=code
 return ob
