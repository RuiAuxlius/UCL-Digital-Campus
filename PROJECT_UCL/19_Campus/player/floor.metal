// Orthographic local contact field. The first surface above the support
// plane determines the penumbra cast by each chair, bookcase or baluster.
fragment half roomContact(float4 q[[position]],depth2d<float> heights[[texture(0)]]){
    float2 co=q.xy/float2(heights.get_width(),heights.get_height());
    float2 axis=float2(.548689,.836027);
    const float2x2 rot=float2x2(-.737369,.67549,-.67549,-.737369);
    float n=0.,b=0.,core=0.;
    for(int i=0;i<72;i++){
        float t=(float(i)+.5)/72.;
        float radius=.021+1.737*t*t;
        float d=heights.sample(nearfield,co+axis*radius/float2(44));
        float w=1.-smoothstep(.02,1.53,radius);
        n+=(1.-smoothstep(.03,.53,d))*w;
        b+=(1.-smoothstep(.22,.90,d));
        core+=(1.-smoothstep(.0,.06,d))*(1.-smoothstep(.005,.36,radius));
        axis=rot*axis;
    }
    float shade=exp(-(1.67*n+.587*b+1.65*core)/72.);
    return half(max(.193,shade));
}
