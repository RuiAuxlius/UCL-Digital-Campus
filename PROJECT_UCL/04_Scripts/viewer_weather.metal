// Shared world-space precipitation, composited against the geometry depth buffer.
struct Drop {
    float4 screen [[position]];
    float2 uv;
    float4 tint;
    float range;
};
float rand1(uint index){
    uint h=index*747796405u+2891336453u;
    h=((h>>((h>>28u)+4u))^h)*277803737u;h=(h>>22u)^h;
    return float(h>>8u)*(1.f/16777216.f);
}
vertex Drop precip(uint i[[vertex_id]],uint k[[instance_id]],constant U& u[[buffer(2)]],constant float& clock[[buffer(4)]]){
    Drop o;
    float3 loc=u.cam.eye.xyz;
    bool snow=u.cam.eye.w< -7.5;
    float w=rand1(k+311u);
    float3 seed=float3(rand1(k*3),rand1(k*3+1),rand1(k*3+2));
    float3 flow=snow?float3(.387,-.16,-1.18-w*.49):float3(1.51,.24,-7.5-1.2*w);
    float3 span=float3(44,44,21);
    float3 pos=loc+(fract(seed+(flow*clock-loc)/span+.5)-.5)*span;
    if(snow){pos.x+=.36*sin(clock*1.4+seed.x*33.);pos.y+=.27*sin(clock*.93+seed.y*34.);}
    float3 dv=pos-loc;float dis=length(dv);
    bool canopy=(abs(pos.x)<12.55&&pos.y>-.92&&pos.y<8.51&&pos.z<14.7)||
                (pos.x>76.&&pos.x<80.7&&pos.y> -65.5&&pos.y< -27.7&&pos.z<4.65)||
                (pos.x>94.6&&pos.x<109.&&pos.y> -9.&&pos.y< -4.3&&pos.z<4.42);
    o.tint=float4(.0);o.uv=float2(0);o.range=dis;
    if(dis<.46||dis>21.6||pos.z<.041||canopy){o.screen=float4(3,3,3,1);return o;}
    float3 front=dv/dis;
    float3 right=normalize(cross(front,float3(.00001,0.,1.)));
    float3 normal=snow?normalize(cross(right,front)):normalize(flow);
    float scale=snow?(.0078+.012*w):(.0018+.0018*w+.0004*dis);
    float2 corner[6]={float2(-1,-1),float2(1,-1),float2(1,1),float2(-1,-1),float2(1,1),float2(-1,1)};
    o.uv=corner[i];pos+=o.uv.x*right*scale+o.uv.y*normal*(snow?scale:.041+w*.03);
    o.screen=u.cam.vp*float4(pos,1);
    float alpha=smoothstep(.46,1.16,dis)*(1.-smoothstep(13.,21.,dis))*(snow?.81:.34);
    o.tint=float4(.931,.964,1.,alpha);return o;
}
fragment half4 precipColour(Drop p[[stage_in]],texture2d<half> normalDepth[[texture(0)]]){
    float d=normalDepth.read(uint2(p.screen.xy)).w;
    if(d>.01&&p.range>d)discard_fragment();
    float alpha=(1.-smoothstep(.13,1.,dot(p.uv,p.uv)))*p.tint.a;
    return half4(half3(p.tint.rgb),half(alpha));
}
