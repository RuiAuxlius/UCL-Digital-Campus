// Shared between the offline Metal render and the viewer. Negative eye.w selects a preset.
    int season=int(-u.cam.eye.w+.5);
    if(season==2&&m==4){
        float age=noise(p.xy*.173+p.z*.073);
        float3 leaf=mix(float3(.266,.039,.008),float3(.583,.299,.036),age);
        base=mix(base,leaf*(.69+.67*noise(p.xy*2.39)),.82);
    }
    if(season==1||season==5)wet*=.14;
    if(season==6){wet=min(.85,wet*1.48);illumination*=float3(.82,.902,.97);}
    if(season==7||season==8){
        wet*=.27;illumination*=float3(.791,.917,1.124);
        if(m==4||m==5)base=mix(base,float3(.113,.081,.048),.58);
        if(season==8){
            float fleck=noise(p.xy*1.3)*.33+noise(p.xy*.196)*.67;
            float settle=smoothstep(.38,.89,N.z+.23*(fleck-.5));
            if(m==2||m==3||m==12)settle=0.;
            if(m==9)settle*=smoothstep(.3,.72,fleck);
            if(m==1||m==10){
                settle*=.45+.53*smoothstep(.24,.64,fleck);
                if(abs(p.x)<3.8&&p.y< -9.)settle*=.27;
            }
            if(abs(p.x)<12.45&&p.y>-.80&&p.y<8.50&&p.z<14.)settle=0.;
            base=mix(base,float3(.781,.847,.922)*(.87+.18*fleck),settle);
            spec*=1.-settle;wet*=1.-settle;
        }
    }
