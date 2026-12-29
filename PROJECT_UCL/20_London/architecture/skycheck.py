"""Test geometric depth vs the transmittance-weighted mist at glazing."""
def on_load(s):
 group=s.compositing_node_group;N=group.nodes;L=group.links
 view=s.view_layers[0];view.use_pass_z=True;view.pass_alpha_threshold=.01
 node=N['Cycles'];print('Enabled render outputs:',[(o.name,o.enabled)for o in node.outputs if o.enabled],flush=True)
 depth=node.outputs['Depth']
 def math(x,y,n,op,a,b):
  o=N.new('ShaderNodeMath');o.location=(x,y);o.operation=op;o.name=o.label=n
  L.new(a,o.inputs[0]);o.inputs[1].default_value=b
  return o.outputs[0]
 a=math(-1249,-415,'First surface','SUBTRACT',depth,3.)
 t=math(-1033,-415,'22 hectometres','MULTIPLY',a,1/2200.)
 t.node.use_clamp=True
 for target in (N['Extinction'],N['Sky boundary']):L.new(t,target.inputs[0])
 node.location=(-1457,124)
 view.use_pass_mist=False
 s['Atmosphere method']='First surface at alpha=.01, distance in m / 2200.'

