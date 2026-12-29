// Accumulate the view along a moving path. Alpha holds radial distance in
// metres. People, vehicles, flags and banners have no rigid motion model and
// are masked out of history both on write and on read. Rain/snow are drawn
// after this resolve. Sky is reprojected as an infinite direction.
struct TravelFrame3 { Shot eye,old; float4 flags; };
fragment half4 travelGather3(float4 q[[position]],constant TravelFrame3& z[[buffer(1)]],
  texture2d<half> current[[texture(0)]],texture2d<half> history[[texture(1)]],
  texture2d<half> normals[[texture(2)]],texture2d<half> base[[texture(3)]]){
 constexpr sampler linearHistory(coord::normalized,address::clamp_to_edge,filter::linear);
 uint2 pix=uint2(q.xy),hi=uint2(current.get_width()-1,current.get_height()-1);
 half4 now=current.read(pix);
 half wet=base.read(pix).w,dist=normals.read(pix).w;
 bool movable=wet<-.001h;
 half4 fresh=half4(now.rgb,movable?-1.h:dist);
 float2 uv=q.xy*z.flags.yz;
 half4 n=current.read(uint2(pix.x,max(pix.y,1u)-1));
 half4 s=current.read(uint2(pix.x,min(pix.y+1,hi.y)));
 half4 w=current.read(uint2(max(pix.x,1u)-1,pix.y));
 half4 e=current.read(uint2(min(pix.x+1,hi.x),pix.y));
 if(movable||z.flags.x<.1f)return fresh;
 float4 a=z.eye.inv*float4(uv*float2(2,-2)+float2(-1,1),.004f,1.f);
 float3 d=normalize(a.xyz/a.w-z.eye.eye.xyz);
 float3 world=z.eye.eye.xyz+d*float(dist);
 bool sky=dist<.0001h;
 float4 p=z.old.vp*(sky?float4(d,0):float4(world,1));
 if(p.w<=.0005f)return fresh;
 float2 prevUV=p.xy*float2(.5f,-.5f)/p.w+.5f;
 if(any(prevUV<.5f*z.flags.yz)||any(prevUV>1.f-.5f*z.flags.yz))return fresh;
 half4 h=history.sample(linearHistory,prevUV);
 uint2 nearID=min(uint2(prevUV/z.flags.yz),hi);
 half4 near=history.read(nearID);
 if(near.a<0.h)return fresh;
 float expected=sky?0.f:distance(world,z.old.eye.xyz);
 float tolerance=.023f+expected*.0115f;
 float error=abs(float(near.a)-expected);
 bool edge=abs(float(h.a)-expected)>1.8f*tolerance;
 // Mixed depths on an occluding silhouette. Prefer the matching layer.
 if(edge&&error<tolerance)h=near;
 if(error>tolerance&&edge)return fresh;
 half3 lo=min(now.rgb,min(min(n.rgb,s.rgb),min(w.rgb,e.rgb)));
 half3 top=max(now.rgb,max(max(n.rgb,s.rgb),max(w.rgb,e.rgb)));
 half3 average=.25h*(n.rgb+s.rgb+w.rgb+e.rgb);
 half3 radius=max(.009h,.46h*(top-lo)+.025h);
 half3 centre=.4h*now.rgb+.6h*average;
 half3 bounded=clamp(h.rgb,max(lo-.013h,centre-radius),min(top+.013h,centre+radius));
 float motion=length((uv-prevUV)/z.flags.yz);
 half keep=half(min(z.flags.x/(1.f+z.flags.x),.697f-.318f*smoothstep(1.f,46.f,motion)));
 if(edge)keep=min(keep,.57h);
 if(wet>.006h)keep=min(keep,.395h);
 // Chroma, light or newly uncovered geometry may change even within the
 // same depth slab. Clamp contribution separately from geometric reprojection.
 half delta=abs(dot(h.rgb-bounded,half3(.299h,.587h,.114h)));
 keep*=1.h-.73h*smoothstep(.041h,.231h,delta);
 // Compensate the small bilinear loss when reprojection lands between
 // four pixel centres. Use the current footprint to keep highlights local.
 half3 res=mix(now.rgb,bounded,keep);
 float2 frac=fract(prevUV/z.flags.yz-.5f);
 half sub=half(2.f*dot(frac,1.f-frac));
 half3 boost=clamp((now.rgb-average)*(.068h+.182h*sub),-.046h,.046h);
 return half4(clamp(res+boost*keep,lo,top),dist);
}

// New edges, dynamic objects and disocclusions have little history. Filter
// diagonally across those edges in display space, keeping luminance out
// of the alpha channel, which the next camera needs for range rejection.
inline float brightness3(half3 p){return float(dot(p,half3(.299h,.587h,.114h)));}
fragment half4 travelPrint3(float4 q[[position]],texture2d<half> src[[texture(0)]]){
 constexpr sampler linears(coord::normalized,address::clamp_to_edge,filter::linear);
 float2 pixel=1.f/float2(src.get_width(),src.get_height());
 float2 uv=q.xy*pixel;
 half4 mid=src.read(uint2(q.xy));
 float m=brightness3(mid.rgb);
 float a=brightness3(src.sample(linears,uv-pixel).rgb);
 float b=brightness3(src.sample(linears,uv+pixel*float2(1,-1)).rgb);
 float c=brightness3(src.sample(linears,uv+pixel*float2(-1,1)).rgb);
 float d=brightness3(src.sample(linears,uv+pixel).rgb);
 float lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));
 // A bounded luma-only high pass restores local contrast lost to
 // bilinear reprojection, without ringing into the adjacent light or
 // dark region. Leave masked and freshly animated items unsharpened.
 float spread=hi-lo;
 float gain=.094f*(1.f-smoothstep(.18f,.64f,spread));
 float peak=min(.012f,.28f*spread);
 half contrast=half(mid.a<0.h?0.f:clamp((m-.25f*(a+b+c+d))*gain,-peak,peak));
 if(spread<max(.029f,hi*.085f))return half4(saturate(mid.rgb+contrast),1.h);
 float2 dir=float2((c+d)-(a+b),(a+c)-(b+d));
 float lim=max((a+b+c+d)*.03125f,.0078125f);
 dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+lim),-6.2f,6.2f)*pixel;
 half3 inside=.5h*(src.sample(linears,uv-.16667f*dir).rgb+src.sample(linears,uv+.16667f*dir).rgb);
 half3 outside=.5h*inside+.25h*(src.sample(linears,uv-.5f*dir).rgb+src.sample(linears,uv+.5f*dir).rgb);
 float y=brightness3(outside);
 half keep=mid.a<0.h?.88h:.632h;
 half3 colour=mix(mid.rgb,y<lo||y>hi?inside:outside,keep);
 return half4(saturate(colour+contrast),1.h);
}
