// Stable camera. The projection samples the pixel footprint at different
// positions. Only static material receives history. Negative wetness marks
// an animated rig, vehicle or cloth and clears the record on both sides
// of a silhouette. Precipitation and numerical overlays are drawn later.
fragment half4 stillGather3(float4 pixel[[position]],
                     texture2d<half> current[[texture(0)]],
                     texture2d<half> history[[texture(1)]],
                     texture2d<half> surface[[texture(2)]],
                     constant float2 &progress[[buffer(1)]]) {
    uint2 id=uint2(pixel.xy);
    half4 c=current.read(id);
    half wet=surface.read(id).w;
    if(wet<-.1h && progress.y==0.f)return half4(c.rgb,0.h);
    if(progress.x<.001f)return half4(c.rgb,1.h);
    half4 h=history.read(id);
    half3 now=c.rgb;
    half keep=half(progress.x)*h.a;
    if(progress.y==0.f&&wet>.006h)keep=min(keep,half(.54f));
    // The sample set is spatially stable. Avoid clamping high-contrast
    // edges to the most recent subpixel or the iron balusters will flicker.
    return half4(mix(now,h.rgb,keep),1.h);
}
fragment half4 stillPrint3(float4 pixel[[position]],texture2d<half> image[[texture(0)]]){
    uint2 p=uint2(pixel.xy);uint2 hi=uint2(image.get_width()-1,image.get_height()-1);
    half3 c=image.read(p).rgb;
    half3 w=image.read(uint2(max(p.x,1u)-1,p.y)).rgb;
    half3 e=image.read(uint2(min(p.x+1,hi.x),p.y)).rgb;
    half3 n=image.read(uint2(p.x,max(p.y,1u)-1)).rgb;
    half3 s=image.read(uint2(p.x,min(p.y+1,hi.y))).rgb;
    half3 correction=.24h*(c-.25h*(n+s+e+w));
    half3 peak=half3(.021h)+min(c,1.h-c)*.066h;
    return half4(saturate(c+clamp(correction,-peak,peak)),1.h);
}
