// A second planar pass for the folded windows on Gordon Street. Reflect
// the projection and optical centre, leaving geometry and the sun fixed.
// The pavement reflection and the window pass have independent depths.
#pragma once
struct Gordon16 {
    static constexpr float plane=88.115f;
    static constexpr float front=88.511f;
    vector<unsigned> neighbourhood;
    vector<Batch> across;
    T plate=nil,depth=nil;
    bool chosen=false;
    void park(){plate=nil;depth=nil;}
    void index(const Visibility& cull) {
        neighbourhood.clear();chosen=false;park();
        if(eastCampus)return;
        for(unsigned k=0;k<cull.list.size();++k){
            auto& a=cull.list[k];auto hi=a.center+a.ext,lo=a.center-a.ext;
            if(hi.y<front||lo.y>197.f||lo.x>165.f||hi.x< -108.f||hi.z< -.12f||
              a.part.col.w==14.f||a.radius<.029f)continue;
            // Empty ceilings, unlit rear furniture and ducts behind the
            // weather skin do not contribute to low-contrast coated glass.
            if((a.flags&Room)&&lo.y>113.f&&a.radius<1.6f)continue;
            neighbourhood.push_back(k);
        }
        fprintf(stderr,"Gordon Street • %lu reflection candidates\n",(unsigned long)neighbourhood.size());
    }
    // Draw only where a street side window is in front of this camera.
    // When the glass is out of shot a 1 px fallback is never sampled.
    void render(Cmd cb,const U& u,int mode,bool fine,P pipe,D dep,B buf,T sh,T env,T atlas,
                const float4& flow,const Visibility& cull,const Fixtures& lights,const Lamps3& lamps) {
        auto e=u.cam.eye.xyz;
        chosen=false;
        if(neighbourhood.empty()||e.y<86.7f||e.y>134.f||e.z>44.f||
           e.x< -12.f||e.x>93.f||e.z< -1.f)return;
        Frustum3 real(u.cam.vp);
        if(!real.box({40.f,87.6f,9.6f},{16.7f,1.04f,9.66f}))return;
        float4x4 R=matrix_identity_float4x4;
        R.columns[1].y=-1;R.columns[3].y=plane*2.f;
        U alt=u;
        alt.cam.vp=u.cam.vp*R;alt.cam.inv=R*u.cam.inv;
        alt.cam.eye.y=plane*2.f-e.y;
        // A negative value selects the vertical clip in the reflected fragment.
        alt.image.z=-1.f;
        Frustum3 cone(alt.cam.vp);
        across.clear();
        for(auto k:neighbourhood){
            const auto& a=cull.list[k];
            if(!Visibility::season(a,mode)||!cone.box(a.center,a.ext))continue;
            float3 d=a.center-alt.cam.eye.xyz;
            float minAngle=fine?.00072f:.00284f;
            if(a.radius*a.radius<minAngle*minAngle*dot(d,d))continue;
            if(!fine && a.part.ni>30000&&a.radius<.59f)continue;
            Visibility::push(across,a.part);
        }
        int w=std::max(72,int(u.image.x)/(fine?2:3)),h=std::max(72,int(u.image.y)/(fine?2:3));
        if(!plate||plate.width!=NSUInteger(w)||plate.height!=NSUInteger(h)){
            plate=surface(w,h,RGB);depth=Optics3::localZ(w,h);
            plate.label=@"Student Centre / Gordon Street";
            if(!plate||!depth)fail("Insufficient planar-reflection memory");
        }
        auto p=begin(cb,pipe,plate,nil,depth,dep);
        [p setFragmentBytes:&lights length:sizeof(lights) atIndex:4];
        lamps.bind(p,true);
        draw3(p,alt,buf,across,sh,env,atlas,flow);
        [p endEncoding];
        chosen=true;
    }
    void bind(Pass p,T fallback){
        T t=chosen?plate:fallback;
        float used=chosen?1.f:0.f;
        [p setFragmentTexture:t atIndex:6];
        [p setFragmentBytes:&used length:sizeof(used) atIndex:6];
    }
};
