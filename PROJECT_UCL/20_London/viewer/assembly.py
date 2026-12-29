"""Assemble the shader and build the Apple Silicon viewer in a local staging folder.
Older releases are read as libraries and remain unmodified.
"""
import argparse,os,sys,shutil,subprocess,plistlib,tempfile,struct,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
LONDON=P.parent;ROOT=LONDON.parent;S=ROOT/'04_Scripts'
OLD=ROOT/'19_Campus'/'player'
BUILD=P/'build'
def replace(m,a,b,total=1):
 if m.count(a)!=total:raise ValueError((a,total,m.count(a)))
 return m.replace(a,b)
def stable_surface(m):
 # Keep the vertex and fragment interfaces paired. Read the plane of the
 # current triangle at four in-pixel positions, even at a silhouette.
 m=replace(m,'struct Buff {','''struct Pull {
    float4 p[[position]];
    interpolant<float3,interpolation::perspective> loc;
    float3 norm;float4 finish;
    interpolant<float2,interpolation::perspective> cloth;
};
struct Buff {''')
 m=replace(m,'Buff light(Var o,','Buff light(Pull o,')
 m=replace(m,'opaque(Var o[[','opaque(Pull o[[')
 m=replace(m,'reflected(Var o[[','reflected(Pull o[[')
 m=replace(m,'float3 p=o.loc;float3 eye','float3 p=o.loc.interpolate_at_center();float3 eye')
 m=replace(m,'if(o.loc.z<.052)','if(o.loc.interpolate_at_center().z<.052)')
 m=replace(m,'float3 g=cross(dfdx(p),dfdy(p));','''float3 dx=o.loc.interpolate_at_offset(float2(.375,0))-o.loc.interpolate_at_offset(float2(-.375,0));
    float3 dy=o.loc.interpolate_at_offset(float2(0,.375))-o.loc.interpolate_at_offset(float2(0,-.375));
    float3 g=cross(dx,dy);
    ''')
 m=replace(m,'float2 st=absn.z>.61?p.xy:(absn.x>absn.y?p.yz:p.xz);','''float2 st=absn.z>.61?p.xy:(absn.x>absn.y?p.yz:p.xz);
    float2 tx=(absn.z>.61?dx.xy:(absn.x>absn.y?dx.yz:dx.xz))*(4.f/3.f);
    float2 ty=(absn.z>.61?dy.xy:(absn.x>absn.y?dy.yz:dy.xz))*(4.f/3.f);''')
 for uv,n,factor in [('sc','m==9?1:0','.22'),('t','2','float2(.492,.475)'),
    ('st*float2(.493,.38)+base.gb*13.7','4','float2(.493,.38)')]+[('st*'+x,n,x)for x,n in [
      ('.119','4'),('.343','4'),('.195','4'),('.43','3'),('.261','0'),('float2(.104,.066)','4'),('float2(.61,.14)','4'),('.38','1')]]:
  m=replace(m,f'atlas.sample(tile,{uv},{n})',f'atlas.sample(tile,{uv},{n},gradient2d(tx*{factor},ty*{factor}))')
 m=replace(m,'max(fwidth(st.x),fwidth(st.y))','max(abs(tx.x)+abs(ty.x),abs(tx.y)+abs(ty.y))')
 # Directional relief is a real one-pixel footprint, not the difference
 # between two unrelated materials at the edge of the 2x2 fragment group.
 m=replace(m,'float micro=clamp(.36*(dfdx(mineral)+dfdy(mineral)),-.092,.092);','''float micro=0.;
        if(dist<21.){
           float2 delta=tx+ty;
           float accent=2.*float(atlas.sample(tile,(st+delta)*.261,0,gradient2d(tx*.261,ty*.261)).g);
           float2 scale=float2(.104,.066);
           accent+=.84*float(atlas.sample(tile,(st+delta)*scale,4,gradient2d(tx*scale,ty*scale)).g);
           micro=clamp(.36*(accent-mineral),-.092,.092);
        }''')
 # Merge the low-detail outer city gradually with the last 12% of
 # the shadow atlas. The close, blocked region retains full contrast.
 m=replace(m,'return v*.125;', '''float rim=max(abs(tc.x),abs(tc.y));
    float farZ=abs(tc.z-.5)*2.;
    float fade=max(smoothstep(.877,.996,rim),smoothstep(.91,.999,farZ));
    return mix(v*.125,.8,fade);''')
 # Suppress self-occlusion above the +47 mm clipping plane. A raised
 # receiver is also the very occluder in the local orthographic depth map.
 m=replace(m,'1.-smoothstep(.056,.244,abs(world.z-room.z))',
    '(1.-smoothstep(.045,.175,abs(world.z-room.z)))*(1.-smoothstep(.017,.046,world.z-room.z))')
 return m

def shader():
 import lamps3
 # Re-use the tested inside shader builder without invoking the 19_Campus CLI.
 code=(OLD/'build.py').read_text().split('with tempfile.TemporaryDirectory(')[0]
 code=code[code.index('def patch('):]
 ctx={'P':OLD,'S':S,'__name__':'studio_v2_shader'}
 exec(compile(code,'19_Campus/player/build.py','exec'),ctx)
 m=lamps3.inject(ctx['shader']())
 # The exterior wash widens above the terrace. Evaluating its old denominator
 # at -2.326 m overflowed exp() on interior walls even with a zero mask.
 m=replace(m,'-along*along/(1.+p.z*.43)','-along*along/(1.f+max(p.z,0.f)*.43f)')
 m=replace(m,'float4 finish[[flat]];', 'float4 finish;float2 cloth;')
 m=replace(m,'vertex Var geomVert', (P/'surface3.metal').read_text()+'\nvertex Var geomVert')
 m=replace(m,'constant float4& col[[buffer(3)]])','constant float4& col[[buffer(3)]],constant float4& weatherClock[[buffer(5)]])')
 m=replace(m,'    o.loc=p.xyz;', '''    int kind=int(col.w+.5);
    p.xyz=freeAir(p.xyz,kind,weatherClock);
    o.loc=p.xyz;o.cloth=float2(.5,.5);
    if(kind>=25&&kind<=33){
        float2 uv=float2(float(id%37)/36.,1.-float(id/37)/87.);
        o.cloth=uv;
        float f=max(0.,sin(3.14159*uv.x)*sin(3.14159*uv.y));
        p.y+=f*.046*sin(2.68*weatherClock.x+uv.y*4.526-float(kind)*.56);
        o.loc.y=p.y;
    }''')
 m=replace(m,'o.p=u.cam.vp*p;o.finish=col;return o;', '''o.p=u.cam.vp*p;o.finish=col;
    if(kind==34){
      o.norm=float3(0);
      o.cloth=float2(as_type<uchar4>(q.norm).xy)*.0005f;
    }
    if(kind==23){
      o.norm=float3(0);
      float3 gamma=float3(as_type<uchar4>(q.norm).xyz)/255.f;
      o.finish.rgb=gamma*gamma;
    }
    return o;''')
 m=replace(m,'    float3 absn=abs(N);','''    if(m>=25&&m<=33){
      uint strip=(m-25)%2==0?uint((m-25)/2):5;
      float2 pos=clamp(o.cloth.interpolate_at_center(),float2(.00049),float2(.99951));
      float3 printColor;
      if(fit.counts.z>0.f&&atlas.get_array_size()>=11){
        // Each folded strip is a set of narrow triangles. Use the change
        // of its own interpolant over a pixel instead of a neighbouring
        // pixel that might belong to another fold or the sky.
        constexpr sampler ink(coord::normalized,filter::linear,address::clamp_to_edge,
                              mip_filter::linear,max_anisotropy(4));
        float2 du=o.cloth.interpolate_at_offset(float2(.375f,0))-o.cloth.interpolate_at_offset(float2(-.375f,0));
        float2 dv=o.cloth.interpolate_at_offset(float2(0,.375f))-o.cloth.interpolate_at_offset(float2(0,-.375f));
        float k=(4.f/3.f)*fit.counts.z;
        printColor=float3(atlas.sample(ink,pos,5+strip,gradient2d(du*k,dv*k)).rgb);
      }else printColor=float3(atlas.sample(smp,pos,5+strip).rgb);
      base=pow((printColor+.055)/1.055,float3(2.4));
    }
    float3 absn=abs(N);''')
 m=replace(m,'    c=haze(base*illumination+spec,dist,u);','''    if(m>=25&&m<=33)illumination+=float3(.125,.122,.13)*u.mood.z;
    if(m==23){illumination+=.27+float3(.235,.291,.36)*u.mood.z;spec+=.18*base;}
    c=haze(base*illumination+spec,dist,u);''')
 m=replace(m,'    }else if(m==10||m==13){','''    }else if(m==34){
        // As in Blender, draw from the individual stone borders instead
        // of laying a periodic screen over the engraved memorial.
        float2 cut=o.cloth.interpolate_at_center();
        float h=min(cut.x,cut.y);
        float a=noise(st*float2(9.09,3.43)+base.gb*16.5);
        float b=noise(st*float2(36.4,11.7)+4.23);
        float edge=h+.032*(a-.37)+.016*(b-.5);
        float spread=max(.002,fwidth(edge)*.42);
        float lime=(1.-smoothstep(.005-spread,.043+spread,edge))*(1.-.66*smoothstep(2.69,2.79,p.z));
        float3 bloom=float3(atlas.sample(tile,st*float2(.493,.38)+base.gb*13.7,4).rgb)*2.;
        float grey=dot(bloom,float3(.294,.58,.126));
        base*=mix(1.,clamp(grey,.47,1.53),.735)*(.774+.231*a+.202*b);
        base=mix(base,float3(.723,.675,.573),lime*.749);
    }else if(m==36){
        float oxide=noise(st*.935)*.73+noise(st*6.78)*.27;
        base*=float3(.906,.943,.922)*(.774+.461*oxide);
        spec=sky(r,env,u)*(.039+.091*pow(1.-saturate(dot(N,v)),4.))*(.36+.49*vis);
    }else if(m==37){
        spec=sky(r,env,u)*(.17+.32*pow(1.-saturate(dot(N,v)),4.))*(.437+.54*vis);
        base*=.671;
    }else if(m==38||m==39){
        float lamps=.013+.987*(1.-smoothstep(.05,.88,u.mood.z));
        float rim=pow(1.-saturate(dot(N,v)),3.);
        float3 radiance=m==38?float3(.031,.121,1.)*3.92:base*2.74;
        spec=(.074+.105*rim)*sky(r,env,u)*vis+radiance*lamps;
        base*=.72;
    }else if(m==40||m==41){
        float edge=pow(1.-saturate(dot(N,v)),4.);
        float3 refl=sky(r,env,u)*(.13+.74*vis);
        if(m==40){
            float x=clamp(1.-abs(r.x)*1.88,0.,1.);
            float3 blue=float3(.037,.056,.137)*x;
            spec=(.129+edge*.331)*refl+blue*.135;
            base*=.85+.15*noise(st*44.);
        }else{
            spec=base*(.271+.408*edge)*(.14+refl);
        }
    }else if(m==10||m==13||m==35){''')
 # 42 is hand-laid stock brick. The bed and perp joints are already modelled.
 m=replace(m,'    }else if(m==6){','''    }else if(m==43){
        // Lasdun formwork. Raking vertical traces extend across each cast
        // bay. Derivatives refer to the local face, never to a silhouette.
        float2 s=float2(.37f,.32f);
        float2 t=float2(1.47f,.086f);
        float3 a=2.f*float3(atlas.sample(tile,st*s,0,gradient2d(tx*s,ty*s)).rgb);
        float b=2.f*float(atlas.sample(tile,st*t,4,gradient2d(tx*t,ty*t)).r);
        float z=mix(1.f,.844f+.222f*noise(st*float2(24.7f,.87f)),1.f-absn.z);
        float streak=clamp(b,.53f,1.34f);
        float rough=clamp(dot(a,float3(.33f,.34f,.33f)),.57f,1.42f);
        base*=(.63f+.37f*rough)*(.75f+.25f*streak)*z;
        base*=mix(.913f,1.f,smoothstep(.26f,2.118f,p.z));
    }else if(m==44||m==47){
        // Matte Forbo and polished terrazzo. Fade the aggregate before
        // subpixel motion can cause the fine chips to flicker.
        float pixel=max(length(tx),length(ty));
        float rim=pow(1.f-saturate(dot(v,N)),4.f);
        float nearAmount=1.f-smoothstep(.002f,.011f,pixel);
        float s=m==44?.91f:.624f;
        float floorGrain=2.f*float(atlas.sample(tile,st*s,0,gradient2d(tx*s,ty*s)).g);
        base*=mix(1.f,clamp(floorGrain,.67f,1.3f),m==44?.27f:.114f);
        if(nearAmount>.001f){
           float fine=noise(st*157.f+.078f*p.z);
           float fleck=m==44?(smoothstep(.641f,.77f,fine)-.66f*(1.f-smoothstep(.18f,.307f,fine))):.26f*(fine-.5f);
           base*=1.f+nearAmount*fleck*.53f;
        }
        spec+=float3(.049f,.046f,.043f)*(.12f+.62f*rim);
    }else if(m==45){
        float2 t=float2(.24f,12.f);
        float g=2.f*float(atlas.sample(tile,st*t,0,gradient2d(tx*t,ty*t)).g);
        float glint=.32f+.33f*pow(1.f-saturate(dot(v,N)),3.f);
        float broad=.65f+.21f*sin(7.f*r.x+5.f*r.y)+.14f*cos(3.f*r.z);
        base*=.89f+.11f*clamp(g,.43f,1.28f);
        spec+=glint*mix(float3(.183f,.169f,.156f)*broad,sky(r,env,u)*.53f,vis);
    }else if(m==46){
        float s=.763f;
        float g=2.f*float(atlas.sample(tile,st*s,0,gradient2d(tx*s,ty*s)).g);
        base*=mix(1.f,clamp(g,.57f,1.4f),.102f);
    }else if(m==42){
        float2 scale=float2(.316f,.299f);
        float3 clay=2.f*float3(atlas.sample(tile,st*scale+float2(.143f,.718f),0,gradient2d(tx*scale,ty*scale)).rgb);
        float2 band=float2(.716f,.083f);
        float stain=2.f*float(atlas.sample(tile,st*band,4,gradient2d(tx*band,ty*band)).r);
        float damp=1.-smoothstep(.12f,2.27f,p.z);
        float moire=smoothstep(.036f,.135f,max(length(tx),length(ty)));
        base*=mix(float3(1.f),clamp(clay,.53f,1.46f),.41f-.21f*moire);
        base*=mix(1.f,clamp(stain,.52f,1.5f),.185f)*(1.f-.178f*damp);
        base*=mix(float3(.927f,.903f,.883f),float3(1.015f),vis);
        spec+=sky(r,env,u)*(.0052f+.0093f*damp)*(.68f+.32f*vis);
    }else if(m==6){''')
 m=replace(m,'        float mineral=stone.g+blotch.g*.42;', '''        if(m==35){
            float under=1.-smoothstep(-.31,.34,N.z);
            base*=mix(float3(.966,.942,.888),float3(1.),vis)*(.682+.318*vis+.09*face);
            base*=1.-under*.213*(1.-vis);
        }
        float mineral=stone.g+blotch.g*.42;''')
 m=replace(m,'    if(season==2&&m==4){','''    if(season==9&&m==4&&base.g>base.r*.955)base*=float3(1.108,1.177,.986);
    if(season==9)wet*=.35;
    if(season==2&&m==4){''')
 # Remove the rectangular paver modulation from rolled aggregate. Sample
 # a second grain size at a fixed rotation to break identical wheel paths.
 m=replace(m,'float flake=hash12(floor(st*float2(1.1,2.11)));','''bool maletTar=m==9 && p.x>106.f && p.x<241.f && p.y> -47.f && p.y<3.f;
        float flake=maletTar?.51f:hash12(floor(st*float2(1.1,2.11)));''')
 m=replace(m,'if(m==9)base*=.78;', '''if(m==9)base*=maletTar?.978f:.78f;
        if(maletTar){
            float2x2 turn=float2x2(.663f,.498f,-.498f,.663f);
            float3 fine=float3(atlas.sample(tile,turn*st,1,gradient2d(turn*tx,turn*ty)).rgb)*2.f;
            base*=mix(float3(1.f),fine,.306f);
            float val=dot(fine,float3(.327f,.569f,.104f));
            float relief=clamp(.256f*(val-1.f),-.095f,.089f);
            base*=1.f+relief;
            float abrasion=noise(float2(st.x*.285f,st.y*2.15f));
            base*=mix(.944f,1.058f,abrasion);
        }''')
 m=replace(m,'if(m==9)wet*=.43;', '''if(m==9)wet*=maletTar?(.196f+.156f*pool):.43f;''')
 # The open end of each covered passage receives road spray. Let the
 # centre dry, allowing for a little dampness along each drainage channel.
 m=replace(m,'if(season==1||season==5)wet*=.14;', '''if(season==1||season==5)wet*=.14;
    if(p.z<.18f && p.x>73.66f && p.x<76.28f && p.y> -65.5f && p.y< -46.94f && lamp3Fine.get_depth()>390){
        float reach=min(p.y+65.51f,-46.939f-p.y);
        float edge=smoothstep(.694f,1.081f,abs(p.x-74.97f));
        wet*=mix(.658f,.097f+.226f*edge,smoothstep(0.f,3.728f,reach));
    }
    if(p.z<.22f && p.x>91.22f && p.x<109.164f && abs(p.y+6.59f)<1.882f && lamp3Fine.get_depth()>390){
        wet*=1.f-.876f*smoothstep(0.f,3.052f,min(p.x-91.217f,109.174f-p.x));
    }''')
 # Keep the archival film pipelines independent. Moving-fragment
 # coverage reuses the unused negative range of the wetness channel.
 m=replace(m,'b.base=half4(half3(c),half(wet));',
   'b.base=half4(half3(c),half((m>=24&&m<=33)?-1.f:wet));')
 people=replace((P/'players3.metal').read_text(),'return castLighting(o,u,surfaces,sh,scans);','Buff c=castLighting(o,u,surfaces,sh,scans);c.base.w=-1.h;return c;')
 traffic=replace((P/'traffic3.metal').read_text(),'return trafficLighting(o,u,palette,signals,sh,env);','Buff c=trafficLighting(o,u,palette,signals,sh,env);c.base.w=-1.h;return c;')
 # Motion combines complementary occlusion patterns from the current and
 # preceding views. Keep the full original kernel for stills, climate and film.
 idx=m.index('fragment half4 contact(')
 tail=m[idx:]
 tail=replace(tail,'float angle=fract(52.982*fract(dot(floor(q.xy),float2(.06711056,.00583715))))*6.283185;', '''float angle=fract(52.982*fract(dot(floor(q.xy),float2(.06711056,.00583715))))*6.283185;
        bool moving=u.image.z>.5f;
        if(moving)angle+=u.image.z*2.39996323f;''')
 tail=replace(tail,'for(int i=0;i<20;i++){','int taps=moving?10:20;for(int i=0;i<taps;i++){')
 tail=replace(tail,'float r=(float(i)+.6)/20.;','float r=(float(i)+.6)/float(taps);')
 tail=replace(tail,'total/20.', 'total/float(taps)')
 from polish15 import build as room_gloss
 m=room_gloss(m[:idx]+tail,replace)
 return '\n'.join((stable_surface(m),people,traffic,(P/'travel3.metal').read_text(),(P/'wind3.metal').read_text(),(P/'focus3.metal').read_text()))
def clip_mirror(m):
 # The clipped and reference variants use the same vertex and lighting equations.
 # Moving the .052 m test before fragment shading allows hidden surface removal.
 vert=m[m.index('vertex Var geomVert('):]
 vert=vert[:vert.index('\n}')+2]
 vertex=replace(vert,'vertex Var geomVert(','vertex MirrorOut mirrorFront(')
 vertex=replace(vertex,'Var o;','MirrorOut o;')
 vertex=replace(vertex,'    return o;', '    o.border[0]=o.loc.z-.052f;\n    return o;')
 frag=m[m.index('fragment half4 reflected('):]
 frag=frag[:frag.index('\n}')+2]
 clipped=replace(frag,'fragment half4 reflected(','fragment half4 mirrorLight(')
 clipped=replace(clipped,'if(o.loc.interpolate_at_center().z<.052)discard_fragment();','')
 return m+'''
struct MirrorOut {
    float4 p[[position]];float3 loc;float3 norm;float4 finish;float2 cloth;
    float border [[clip_distance]] [1];
};
'''+vertex+'\n'+clipped+'\n'
def emit():
 BUILD.mkdir(parents=True,exist_ok=True)
 # Vertex clip-distance was slower on M2. Keep the alternative in the trial only.
 (BUILD/'london.metal').write_text(shader())
def compile_sources(check=False,alternate=False,film=False,preview=False,venues=False):
 if venues:
  from venues16 import inject
  assert not alternate and not preview
  BUILD.mkdir(parents=True,exist_ok=True)
  path=BUILD/'london016.metal'
  updated=inject(shader())
  if film:assert path.read_text()==updated
  elif not check:path.write_text(updated)
 elif preview:
  assert not film and not alternate
  (BUILD/'london015.metal').write_text(shader())
 elif film:
  assert not alternate and (BUILD/'london.metal').read_text()==shader()
 elif not alternate:emit()
 else:(BUILD/'londonTrial.metal').write_text(clip_mirror(shader()))
 command=['xcrun','clang++','-std=c++17','-O3','-ffast-math','-mmacosx-version-min=13.0','-arch','arm64','-fobjc-arc']
 for k in ('Cocoa','MetalKit','Metal','AVFoundation','QuartzCore','Foundation','CoreGraphics','CoreText','ImageIO','UniformTypeIdentifiers'):
  command+=['-framework',k]
 if film:command+=['-DUCL_FILM_VISIBILITY=1']
 if venues:command+=['-DUCL_VENUES_16=1']
 if alternate:command+=['-DLONDON_BENCH_TILE=1','-DLONDON_BENCH_SCREEN=1']
 command+=[str(P/'London.mm')]
 if check:command+=['-fsyntax-only']
 else:command+=['-o',str(BUILD/('LondonCamera016' if venues and film else 'London016' if venues else 'London015' if preview else 'LondonCamera' if film else 'LondonTrial'if alternate else 'London'))]
 subprocess.run(command,check=True)
if __name__=='__main__':
 if '--shader'in sys.argv:emit()
 else:compile_sources('--check'in sys.argv,'--alternate'in sys.argv,'--camera'in sys.argv,'--preview'in sys.argv,'--venues'in sys.argv)

