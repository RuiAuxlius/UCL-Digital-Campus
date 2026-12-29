"""Reproject points correctly for a top-down orthographic survey plate.
Use the Metal mesh pass unchanged and skip perspective-only screen reconstruction."""
import sys,subprocess,shutil,time
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;Q=R/'16_QA';F=R/'15_Final_Renders/Campus_4K'
def render(width=3840):
    cache=Q/'catalogue007'
    original=(D/'motion.metal').read_text();needle='    if(dist<=.0001){'
    assert original.count(needle)==1
    text=original.replace(needle,'''    // An orthographic camera has parallel rays. Its contact points are offset in world XY.
    if(abs(u.cam.vp[3].w-1.)<.0001 && dist>.0001){
        float4 x=u.cam.inv*float4(uv.x*2.-1.,1.-uv.y*2.,1.,1.);
        float2 coord=(x.xy/x.w-float2(-90.,40.))/float2(340.,-140.);
        float dz=sqrt(max(0.,dist*dist-dot(x.xy/x.w-u.cam.eye.xy,x.xy/x.w-u.cam.eye.xy)));
        if(abs(u.cam.eye.z-dz)<.16 && all(coord>.001) && all(coord<.999) && ns.z>.5)
            c*=mix(1.,float(foot.sample(smp,coord).r),.58);
        c=tonemap(c*u.mood.w);
        return half4(half3(c),half(luma(c)));
    }
'''+needle)
    (cache/'survey.metal').write_text(text)
    for nm in ['viewer_surface.metal','viewer_weather.metal']:shutil.copy2(D/nm,cache/nm)
    for i,w,k in [(13,0,'After_Rain'),(32,5,'Overcast')]:
        out=F/f'CAM_{i}_{k}.png';prior=Q/f'PerspectiveTest_{i}.png'
        if width==3840 and not prior.exists():shutil.copy2(out,prior)
        if width!=3840:out=Q/f'SurveyTest_{i}.png'
        t=time.time()
        subprocess.run([sys.executable,str(D/'motion.py'),str(cache),str(out),'-start',str(i),'-end',str(i),'-weather',str(w),'-width',str(width),'--survey','--overwrite'],check=True)
        with (R/'00_Project_Management/RENDER_LOG.md').open('a') as f:f.write(f'| {out.stem} | Metal orthographic | {width}×{width*9//16} | raster | {time.time()-t:.2f} s | {out.parent.name} |\n')
if __name__=='__main__':render(int(sys.argv[1]) if len(sys.argv)>1 else 3840)
