// A second planar pass for the folded windows on Gordon Street. Reflect
// the projection and optical centre, leaving geometry and the sun fixed.
// The pavement reflection and the window pass have independent depths.
#pragma once
struct Gordon16 {
    static constexpr float plane=88.115f;
    static constexpr float front=88.511f;
    // A second use of the pass is on the varnish of Bentham's floor,
    // the Student Centre limestone and the ticket hall. Never render
    // both inside and outside samples for the same pupil.
    vector<unsigned> neighbourhood,hall,atrium,foyer;
    float layer=0;
    vector<Batch> across;
    T plate=nil,depth=nil;
    bool chosen=false;
    void park(){plate=nil;depth=nil;layer=0;chosen=false;}
    void index(const Visibility& cull) {
        neighbourhood.clear();hall.clear();atrium.clear();foyer.clear();park();
        if(eastCampus)return;
        for(unsigned k=0;k<cull.list.size();++k){
            auto& a=cull.list[k];auto hi=a.center+a.ext,lo=a.center-a.ext;
            if(hi.z>.033f&&lo.z<25.f&&a.part.col.w!=14.f&&a.radius>.018f) {
                if(lo.x<13.48f&&hi.x> -13.48f&&lo.y<56.498f&&hi.y>29.f&&hi.z>1.231f&&lo.z<6.32f)hall.push_back(k);
                if(lo.x<56.f&&hi.x>14.f&&lo.y<90.63f&&hi.y>54.f&&hi.z>.051f)atrium.push_back(k);
                if(lo.x<19.f&&hi.x>3.12f&&lo.y<94.15f&&hi.y>72.f&&hi.z>1.801f&&lo.z<10.f)foyer.push_back(k);
            }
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
        chosen=false;layer=0;
        if(neighbourhood.empty()||e.z>44.f||e.x< -19.f||e.x>93.f||e.z< -1.f)return;
        Frustum3 real(u.cam.vp);
        const vector<unsigned>* visible=&neighbourhood;
        float z=0.f;
        bool print=fine&&u.image.x>900;
        if(e.y>=86.7f&&e.y<134.f&&real.box({40.f,87.6f,9.6f},{16.7f,1.04f,9.66f})){
          layer=1.f;
        }else if((fine||u.image.x>950.f)&&fabsf(e.x)<13.52f&&e.y>33.21f&&e.y<56.33f&&e.z>1.266f&&e.z<6.28f&&
                 real.box({0.f,46.783f,1.224f},{11.63f,8.41f,.042f})){
          visible=&hall;layer=2.f;z=1.228f;
        }else if(print&&e.x>19.04f&&e.x<52.f&&e.y>59.f&&e.y<86.7f&&e.z>.186f&&e.z<5.14f&&
                 real.box({35.64f,76.134f,.05f},{13.25f,10.611f,.13f})){
          visible=&atrium;layer=3.f;z=.045f;
        }else if(print&&e.x>6.82f&&e.x<15.721f&&e.y>76.5f&&e.y<89.749f&&e.z>1.82f&&e.z<5.991f&&
                 real.box({11.127f,84.68f,1.798f},{4.11f,5.8f,.17f})){
          visible=&foyer;layer=4.f;z=1.798f;
        }else return;
        float4x4 R=matrix_identity_float4x4;
        U alt=u;
        if(layer==1.f){
          R.columns[1].y=-1;R.columns[3].y=plane*2.f;
          alt.cam.eye.y=plane*2.f-e.y;
        }else{
          R.columns[2].z=-1;R.columns[3].z=2.f*z;
          alt.cam.eye.z=2.f*z-e.z;
        }
        alt.cam.vp=u.cam.vp*R;alt.cam.inv=R*u.cam.inv;
        // The reflected fragment uses a metric plane-specific clip.
        alt.image.z=-layer;
        Frustum3 cone(alt.cam.vp);
        across.clear();
        for(auto k:*visible){
            const auto& a=cull.list[k];
            if(!Visibility::season(a,mode)||!cone.box(a.center,a.ext))continue;
            float3 d=a.center-alt.cam.eye.xyz;
            float minAngle=fine?.00072f:.00284f;
            if(a.radius*a.radius<minAngle*minAngle*dot(d,d))continue;
            if(!fine && a.part.ni>30000&&a.radius<.59f)continue;
            Visibility::push(across,a.part);
        }
        int step=layer==1.f?(fine?2:3):(fine?3:5);
        int w=std::max(72,int(u.image.x)/step),h=std::max(72,int(u.image.y)/step);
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
        float used=chosen?layer:0.f;
        [p setFragmentTexture:t atIndex:6];
        [p setFragmentBytes:&used length:sizeof(used) atIndex:6];
    }
};
