// Native geometry-only regression. Drive the production controller, including
// hand-off at a turning landing. Does not construct a Metal device or view.
#pragma once
static int checkConnections3(NSString* folder) {
    auto path=string(folder.fileSystemRepresentation)+"/";
    readMetadata(folder,path);
    if(!worldGrid.load(path))fail("Missing matching walk volume");
    auto index=[folder stringByAppendingPathComponent:@"journey-joining.json"];
    auto bytes=[NSData dataWithContentsOfFile:index];
    if(!bytes)fail("Missing itinerary index");
    NSDictionary *info=[NSJSONSerialization JSONObjectWithData:bytes options:0 error:nullptr];
    NSInteger count=0,joins=0,positions=0,loose=0;
    double worstXY=0,worstZ=0,worstDirection=0,worstLens=0,maxBlend=0.;
    for(NSDictionary* row in info[@"journeys"])@autoreleasepool{
        int code=[row[@"key"] intValue],i=findWalk(code);
        if(i<0||!stride3::itinerary(code))fail("Missing joined route");
        const Track3& q=walks[i].frames;
        auto end=q.size()-1;
        if(end+1!=[row[@"frames"]unsignedIntegerValue])fail("Joined route truncated");
        nav=Navigation{};nav.play(i);
        nav.tick(.125,false,false);auto normal=nav.playhead;
        nav.tick(.125,true,false);auto fast=nav.playhead-normal;
        nav.tick(.125,true,true);auto slow=nav.playhead-normal-fast;
        if(fabs(normal-3.)>1.e-4||fabs(fast-6.)>1.e-4||fabs(slow-1.5)>1.e-4)
           fail("Wrong joined traversal speed");
        nav.input(38);if(nav.playhead!=0.)fail("Early seek wrapped to last station");
        nav.playhead=double(end)-.25;nav.input(40);
        if(nav.playhead!=double(end))fail("Late seek wrapped to first station");
        nav.tick(1./60.,false,false);
        auto here=nav.now(),last=q[end];
        if(nav.playing||distance(here.eye.xyz,last.eye.xyz)>.0002f)fail("Returned to first station at the end");
        if(nav.flying){fprintf(stderr,"Free flight at end %d\n",code);loose++;}
        auto take=[&](double where){
            nav=Navigation{};nav.play(i);nav.playhead=where;
            Shot frame=nav.now();
            nav.input(13);if(nav.playing)fail("W did not take control");
            auto now=nav.now();
            double xy=distance(now.eye.xy,frame.eye.xy);
            double z=fabs(now.eye.z-frame.eye.z);
            double dir=length(axis(now)-axis(frame));
            double lens=fabs(length(transpose(now.vp).columns[0].xyz)-length(transpose(frame.vp).columns[0].xyz));
            worstXY=std::max(worstXY,xy);worstZ=std::max(worstZ,z);
            worstDirection=std::max(worstDirection,dir);worstLens=std::max(worstLens,lens);
            if(xy>.00025||z>.0002||dir>.00045||lens>.0006)fail("Camera changed on takeover");
            if(nav.flying){fprintf(stderr,"Airborne on hand-off %d frame %.3f\n",code,where);loose++;}
            auto resume=nav;double error=z;
            for(int t=1;t<=18;++t){
                nav.tick(1./60.,false,false);
                auto actual=nav.now();double eyeError=fabs(actual.eye.z-nav.eye.z);
                double offset=fabs(actual.eye.z-frame.eye.z);
                maxBlend=std::max(maxBlend,double(fabs(resume.eye.z-frame.eye.z)));
                if(offset+1.e-5<error||offset>fabs(resume.eye.z-frame.eye.z)+1.e-5||(t==18&&eyeError>1.e-5))fail("Discontinuous height blend");
                error=offset;
            }
            nav=resume;nav.keys[13]=true;nav.tick(.019,true,false);
            if(distance(nav.eye.xy,now.eye.xy)>.175)fail("Uncontrolled move at transition");
            positions++;
        };
        take(0);take(double(end));
        for(NSDictionary* joint in row[@"turns"]){
            double x=[joint[@"start"]doubleValue],y=[joint[@"stop"]doubleValue];
            for(double fraction:{-.02,0.,.25,.5,.75,1.,1.02})take(x+fraction*(y-x));
            joins++;
        }
        count++;
    }
    if(count!=(eastCampus?8:25))fail("Incomplete journey tests");
    printf("journeys %ld turns %ld takeovers %ld airborne %ld max_xy %.7f max_z %.7f axis %.8f lens %.8f eased %.7f\n",
           count,joins,positions,loose,worstXY,worstZ,worstDirection,worstLens,maxBlend);
    return loose?4:0;
}
