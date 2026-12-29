fragment half4 glass(Var o[[stage_in]],constant U& u[[buffer(2)]],texture2d_array<half> env[[texture(1)]]){
    float3 v=normalize(u.cam.eye.xyz-o.loc);
    float3 n=normalize(cross(dfdx(o.loc),dfdy(o.loc)));
    float f=pow(1.-abs(dot(v,n)),4.);
    float3 r=reflect(-v,n);
    float3 reflected=mix(float3(.215,.264,.265),sky(r,env,u)*float3(.81,.86,.88),.62);
    return half4(half3(reflected),half(.032+.185*f));
}
