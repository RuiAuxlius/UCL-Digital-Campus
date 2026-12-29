// Distance-dependent cloth relief. Time in SI seconds is continuous while walking.
float3 freeAir(float3 p, int kind,float4 flow){
 float t=flow.x;
 if(kind==24){
    // The same displacement law as wind.py. The baseline already carries
    // the still-air folds, including the embroidery and the stitched edge.
    float d=clamp((-p.x-.03)/1.95,0.f,1.f);
    float3 o=p;
    for(int j=0;j<2;j++){
        float phase=(j?12.1:6.66)*d+.56*(p.z-25.);
        float omega=t*(j?3.14159265:1.7951958);
        float amp=(j?.054:.164)*d;
        float dy=amp*(sin(phase-omega)-sin(phase));
        o+=float3(.132*d*dy,dy,.3*amp*(sin(phase-.74-omega)-sin(phase-.74)));
    }
    return o;
 }
 if(kind==4){
    float h=smoothstep(.43f,3.8f,p.z);
    float u=.021*flow.w*h*(.57*sin(.744*t-.53*p.x-.143*p.y)+.44*cos(.311*p.z+1.097*t));
    float3 q=p+u*float3(flow.yz,.15);
    return q+float3(.002,.003,.007)*h*sin(dot(p,float3(1.72,3.15,4.61))+3.727*t);
 }
 return p;
}

