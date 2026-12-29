// Snippets for a PRIVATE diagnostic copy of the viewer's three fragments.
// Only used in the second --job. The original vertex stages, camera matrices,
// z test, draw lists, lighting discard conditions and depth buffer are reused.
// @opaque
    int material=int(o.finish.w+.5f);
    uint label=13u; // unclassified, ignored
    float3 p=o.loc.interpolate_at_center();
    if(material==24){
        // Class 24 has three actual finishes, in linear RGB. Restrict the
        // free part to beyond the root. No inferred UV on the embroidery.
        if(p.x<-.11f)label=o.finish.r<.16f?1u:(o.finish.r<.67f?2u:3u);
        else if(p.x>=-.042f)label=8u;
    }else if(material==4&&p.z>1.5f){
        label=7u;
    }else if(material>=25&&material<=33){
        float2 edge=min(o.cloth,1.f-o.cloth);
        // The shader pins entire vertex rows out to .029. These strips are
        // narrower than even the last wholly fixed interval (2/87).
        if(min(edge.x,edge.y)<.015f)label=6u;
        if(min(edge.x,edge.y)>.17f)label=5u;
    }else if(length(p.xy-float2(0.f,.04f))<.047f&&p.z>25.15f&&p.z<26.6f){
        label=4u;
    }else if(p.z>-.15f&&p.z<1.25f&&fabs(p.x)<41.f&&p.y> -45.f&&p.y< -1.5f){
        label=0u; // Forecourt surfaces below eye level. Exclude glazing and skyline.
    }
    // Positive camera range on the pixel ray, 1/16 mm bins up to 65.535 m.
    // Prefix 0xb, alpha 0xe1..0xe8 distinguish this encoding from people,
    // clear colour, glass and other draws that do not use this fragment.
    uint d=uint(round(clamp(distance(p,u.cam.eye.xyz)*16000.f,0.f,1048575.f)));
    uint4 components=uint4(176u+(d>>16),(d>>8)&255u,d&255u,224u+label);
    proof.base=half4(float4(components)/255.f);
    return proof;
// @contact
    uint2 px=uint2(q.xy);
    // Raw binary32 uniforms, 44 pixels on scanline zero. The Python side
    // verifies every actual view-projection matrix, not only the request IDs.
    if(px.y==0u&&px.x<44u){
        uint k=px.x;
        float n;
        if(k<4u)n=u.sun[k];
        else if(k<8u)n=u.mood[k-4u];
        else if(k<12u)n=u.cam.eye[k-8u];
        else if(k<28u)n=u.cam.vp[(k-12u)/4u][k%4u];
        else n=u.shadow[(k-28u)/4u][k%4u];
        return half4(float4(as_type<uchar4>(n))/255.f);
    }
    return base.read(px);
// @fx
    return src.read(uint2(q.xy));
