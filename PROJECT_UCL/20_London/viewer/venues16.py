"""Light volumes for three connected halls. Positions follow the Blender
cameras at hand, seated, standing, bridge, and high-roof elevations.
Older campus files still select their original slice ranges and shader.
"""
from pathlib import Path
import crossing15 as old
import math
P=Path(__file__).resolve().parent
# Capture the entire atrium from the basement through the sloping lantern.
ADDITIONS=[
 ('centre',(11.046,53.071,-5.32),.246,138,[
    (35.26,87.72,1.74,5.1),(34.54,81.638,1.72,4.32),
    (36.87,76.15,1.48,4.28),(32.816,74.34,1.7,3.46),(39.162,72.354,2.05,3.3),
    (35.481,69.24,3.52,3.81),(36.547,64.174,4.83,3.79),(37.91,66.84,8.913,4.2),
    (36.73,73.253,12.58,5.07),(35.36,70.372,16.59,4.6),(35.42,69.454,21.11,5.39),
    (32.132,67.726,-2.167,3.12)]),
 ('bentham',(-17.32,25.47,-1.56),.198,54,[
    (-.158,27.55,2.86,2.06),(.165,36.223,2.78,2.11),(-.22,39.836,2.89,3.16),
    (-.64,45.365,3.008,4.84),(-5.362,48.112,2.88,3.04),(5.264,43.45,2.971,3.26),
    (.64,52.18,3.214,3.14),(-9.363,45.793,2.92,2.94)]),
 ('house',(-20.53,52.15,-1.203),.188,110,[
    (-2.09,57.55,6.878,5.5),(-6.133,62.21,4.78,4.3),(1.13,65.094,4.981,4.8),
    (-1.964,66.018,8.69,5.14),(-6.108,70.864,3.247,3.21),(1.453,71.219,2.62,2.21),
    (-4.12,72.341,2.714,1.68),(-1.905,73.112,2.43,1.832),(.471,73.283,2.491,1.532),
    (-3.415,76.51,4.59,3.3),(-.012,77.85,4.806,4.33),(-2.11,70.053,10.288,5.59)]),
 ('foyer',(-11.421,75.90,-1.68),.151,81,[
    (11.714,91.274,2.334,3.183),(10.812,88.14,3.549,3.096),(8.122,86.331,3.518,2.07),
    (13.74,85.892,3.528,2.92),(10.834,81.773,3.613,2.51),(11.158,84.559,6.31,3.743),
    (6.236,87.694,3.484,2.562),(11.519,90.212,4.814,2.972)]),
 ('donaldson',(-26.7,18.9,5.72),.297,37,[
    (.071,28.913,8.059,4.182),(-3.32,35.405,8.033,3.511),(.128,41.321,8.086,3.163),
    (4.247,45.862,8.262,3.02),(-1.212,51.436,8.136,3.613),(.64,40.911,12.273,5.79)])]
def layout():
 cells,z,k=old.layout()
 stations=old.stations()
 for name,origin,scale,layers,picks in ADDITIONS:
  end=tuple(a+b*scale for a,b in zip(origin,[224,160,layers]))
  assert all(all(a<v<b for a,v,b in zip(origin,p,end))for p in picks)
  cells.append(dict(key=name,at=z,start=k,end=k+len(picks),origin=origin,scale=scale,depth=layers,
       upper=end,bleed=z+layers,sky=z+2*layers))
  z+=layers*3;k+=len(picks)
  stations.extend(picks)
 assert (z,k)==(1943,103) and z+k<2048
 return cells,z,k,stations
def clause(row):
 a,b=row['origin'],row['upper']
 # Slightly inset feathered volumes. The theatre and upper hall are
 # separated by a structural wall. Never select a chart behind the viewer
 # solely because of the camera number.
 cond=['p.'+axis+'>'+old.literal(x)+' && p.'+axis+'<'+old.literal(y)for axis,x,y in zip('xyz',a,b)]
 return ' && '.join(cond)
def selection(rows):
 test={'centre':'p.x>15.02f && p.y>53.724f',
       'bentham':'p.y<54.524f && p.z>.822f && p.z<6.306f && abs(p.x)<12.73f',
       'house':'p.y>54.523f && (p.y<79.83f || (p.y<81.876f && p.x<7.11f))',
       'foyer':'p.y>79.82f','donaldson':'p.z>6.307f && p.y>25.482f && p.y<54.524f && abs(p.x)<12.49f'}
 lines=[]
 for j,a in enumerate(rows):
  lines+=['else if(cache.get_depth()>740 && '+test[a['key']]+' && '+clause(a)+'){',
     '    lo='+old.triple(a['origin'])+';h='+old.literal(a['scale'])+';z='+old.literal(a['at'])+';d='+old.literal(a['depth'])+';',
     '    first='+str(a['start'])+';last='+str(a['end'])+';','}']
 return '\n'.join(lines)
def inject(src):
 from assembly import replace
 cells,z,k,sites=layout()
 src=replace(src,'roomSpec14[57]',f'roomSpec14[{k}]')
 last='float4('+','.join(map(old.literal,sites[56]))+')'
 src=replace(src,last+' };',last+',\n'+',\n'.join('float4('+','.join(map(old.literal,q))+')' for q in sites[57:])+' };')
 src=replace(src,'slices>390.f?683.5f:371.5f',f'slices>740.f?{z}.5f:slices>390.f?683.5f:371.5f')
 src=replace(src,'} else return;\n    float3 pos=(p-lo)/h','} '+selection(cells[9:])+' else return;\n    float3 pos=(p-lo)/h')
 ins=(P/'halls16.metal').read_text()
 marker='        }\n        if(lobby){'
 ins=replace(ins,marker,(P/'circle16.metal').read_text()+marker)
 glass=(P/'coated16.metal').read_text()
 src=replace(src,'fragment half4 glass(Var o[[stage_in]],','fragment half4 glass(Var o[[stage_in]],texture2d<half> street[[texture(6)]],constant float& activePane[[buffer(6)]],')
 src=replace(src,'    // The deep green laminated',glass+'\n    // The deep green laminated')
 src=replace(src,'if(o.loc.interpolate_at_center().z<.052)discard_fragment();',
   'float3 reflectedSource=o.loc.interpolate_at_center();if(u.image.z< -1.5f ? reflectedSource.z < (u.image.z> -2.5f?1.235f:(u.image.z> -3.5f?.067f:1.808f)) : (u.image.z< -.5f ? reflectedSource.y<88.511f:reflectedSource.z<.052f))discard_fragment();')
 src=replace(src,'    float ambient=clamp(1.03f',ins+'\n    float ambient=clamp(1.03f')
 src=replace(src,'int mat,float dist,\n                           Lamp3Field lights','int mat,float dist,float daylight,float3 albedo,\n                           Lamp3Field lights')
 src=replace(src,'arrival14(p,N,v,m,dist,localLamps','arrival14(p,N,v,m,dist,u.mood.z,base,localLamps')
 src=replace(src,'    if(m>=25&&m<=33)illumination+=', (P/'patina16.metal').read_text()+'\n    if(m>=25&&m<=33)illumination+=')
 src=replace(src,'fragment half4 contact(float4 q[[position]],','fragment half4 contact(float4 q[[position]],texture2d<half> varnish[[texture(6)]],constant float& coatingIndex[[buffer(6)]],')
 a='        if(room.w>.5&&normal.z>.11){'
 src=replace(src,a,(P/'varnish16.metal').read_text()+'\n'+a)
 src=replace(src,'float a=float(ground.sample(smp,guv).r);','float a=float(ground.sample(smp,guv).r);if(room.w>1.5f)a=pow(max(.15f,a),1.38f);')
 # Retain the depth of rostrum props relative to their own standing
 # plane when projecting floor contacts. The main shadow map is untouched.
 src=replace(src,'return u.shadow*(xf[ins]*float4(float3(vert[id].p),1));','''float4 local=xf[ins]*float4(float3(vert[id].p),1);
    if(u.image.w== -279.f&&abs(local.x)<5.824f&&local.y>=51.612f&&local.y<54.695f&&local.z>1.434f)local.z-=.279f;
    return u.shadow*local;''')
 src=replace(src,'float albedo=((1.-smoothstep(.045,.175,abs(world.z-room.z)))*(1.-smoothstep(.017,.046,world.z-room.z)))', '''bool stage=room.w>1.5f&&abs(room.z-1.228f)<.011f&&abs(world.x)<5.824f&&world.y>=51.612f&&world.y<54.695f;
                float over=world.z-room.z-(stage?.279f:0.f);
                float albedo=((1.-smoothstep(.045,.175,abs(over)))*(1.-smoothstep(.017,.046,over)))''')
 src=replace(src,'if(moving)angle+=u.image.z*2.39996323f;', '''if(moving)angle+=u.image.z*2.39996323f;
        else if(u.image.z<-.5f)angle+=(-u.image.z-1.f)*1.94161104f;''')
 src=replace(src,'int taps=moving?10:20;','int taps=moving?10:(u.image.z<-.5f?28:20);')
 return src
if __name__=='__main__':
 g,z,k,p=layout()
 print(z,k,z+k,(z+k)*224*160*2/1048576,'MiB')
 for a in g[-4:]:print(a['key'],a['start'],a['end'],a['at'],a['upper'])

