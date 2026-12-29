// Waterworks River is 4.21 m below the upper promenade. Use an actual second
// projection of the city reflected across that plane. Distance-dependent normal
// perturbations soften the image of the facades, especially toward the bank.
    if(m==12 && abs(p.z+4.21)<.035 && N.z>.64){
        float facing=saturate(dot(v,N));
        float fres=pow(1.-facing,3.);
        float2 q=p.xy*float2(1.31,4.2);
        float fleck=noise(q+3.2)+.33*noise(q*4.99);
        base=float3(.049,.125,.122)*(.76+.32*fleck);
        spec=float3(.104,.144,.176)*(.16+.34*fleck)*u.mood.z;
        wet=.365+.545*fres;
    }else wet=0.;
