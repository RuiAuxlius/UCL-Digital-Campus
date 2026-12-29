"""Directional light for the independent comparison from camera 293.
Photo metadata: Matt Brown, University College London, 27 April 2026 13:17:21.
The timezone is assumed to be British Summer Time (UTC+1).
"""
def on_load(s):
 import optics,weather,bpy
 optics.solar=weather.solar
 clock=12+17/60+21/3600.
 # A physical solar direction with an artistic estimate of contrast and white balance.
 optics.METRIC_LIGHT['April 27']=(117,clock,3,.72,5.877,.012,-.126,(.555,.724,1.043),(1.,.94,.862),1930.,(.618,.713,.886))
 optics.london_light(s,'April 27')
 s['Weather']='April 27 / 2026 12:17 UTC'
 for mat in bpy.data.materials:
  if mat.node_tree and 'Surface water' in mat.node_tree.nodes:mat.node_tree.nodes['Surface water'].outputs[0].default_value=.029
 s['Direction / April 27']=list(weather.solar(117,clock))
 s['Reference • April 27']='https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg'

