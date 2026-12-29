// Site guide shares the same metric grid as the Blender scene. North is
// 55.7° counter-clockwise from +Y. Only the static OSM base is cached.
struct Place { int id;const char *label;float dx,dy; };
static const Place POI[]={
    {42,"Main Library · Donaldson",-42,15},
    {45,"Jeremy Bentham Room",-42,-18},
    {46,"Garden Room",31,3},
    {50,"Student Centre",32,-11},
    {58,"Science Library",34,2},
    {62,"Archaeology Library",29,15},
    {66,"IOE · Newsam Library",26,23},
    {72,"Cruciform Hub",-30,-12},
    {34,"Petrie Museum",-24,3},
    {38,"Grant Museum",30,-19},
    {78,"Bloomsbury Theatre",-28,20},
    {2,"Wilkins · Main Quad",-40,-8}
};
static NSColor *ink(int rgb,float a=1){
    return [NSColor colorWithSRGBRed:((rgb>>16)&255)/255. green:((rgb>>8)&255)/255. blue:(rgb&255)/255. alpha:a];
}
static NSPoint mp(float x,float y){return NSMakePoint(x+156,y+172);}
static NSPoint marker(const Place& p,bool pin){
    int k=findView(p.id);if(k<0)return NSMakePoint(-999,-999);
    float3 e=marks[k].frame.eye.xyz;
    return mp(e.x+(pin?p.dx:0),e.y+(pin?p.dy:0));
}
static void rect(double x,double y,double w,double h,NSColor* c){
    [c setFill];NSRectFill(NSMakeRect(x,y,w,h));
}
static void line(NSPoint a,NSPoint b,NSColor *c,double width=1){
    NSBezierPath *p=[NSBezierPath bezierPath];[p moveToPoint:a];[p lineToPoint:b];
    [c setStroke];p.lineWidth=width;[p stroke];
}
static void label(NSString* s,double x,double y,CGFloat pt,NSColor *colour,NSFontWeight weight=NSFontWeightMedium,bool center=false){
    NSDictionary *attrs=@{NSFontAttributeName:[NSFont systemFontOfSize:pt weight:weight],NSForegroundColorAttributeName:colour};
    NSSize size=[s sizeWithAttributes:attrs];[s drawAtPoint:NSMakePoint(x-(center?size.width*.5:0),y-size.height*.5) withAttributes:attrs];
}
static void dotAt(NSPoint x,double r,NSColor *colour){
    [colour setFill];[[NSBezierPath bezierPathWithOvalInRect:NSMakeRect(x.x-r,x.y-r,2*r,2*r)]fill];
}
static void badge(NSPoint center,int n){
    dotAt(center,13,ink(0x0e1c28,.92));dotAt(center,10.8,ink(0xf7d8a1));
    label([NSString stringWithFormat:@"%02d",n],center.x,center.y+.3,11.6,ink(0x102132),NSFontWeightBold,true);
}
@interface SiteGuide : NSView
@property(nonatomic,strong) NSImage* sheet;
@property(nonatomic) double lastPaint;
@end
@implementation SiteGuide
-(void)baseMap{
    rect(0,0,938,484,ink(0x132637));
    NSString* path=[NSBundle.mainBundle pathForResource:@"guide" ofType:@"json"];
    NSData *data=[NSData dataWithContentsOfFile:path];
    NSArray *network=data?[NSJSONSerialization JSONObjectWithData:data options:0 error:nullptr]:nil;
    NSBezierPath *layers[4];
    for(int i=0;i<4;i++){
        layers[i]=[NSBezierPath bezierPath];layers[i].windingRule=NSWindingRuleNonZero;
    }
    for(NSArray* row in network){
        int layer=[row[0] intValue];auto g=layers[layer];bool first=true;
        for(NSArray* pt in row[1]){
            auto a=mp([pt[0] floatValue],[pt[1] floatValue]);
            if(first)[g moveToPoint:a];else [g lineToPoint:a];
            first=false;
        }
        if(layer==0||layer==3)[g closePath];
    }
    [ink(0x204843) setFill];[layers[0] fill];
    for(int i=1;i<3;i++){
        [ink(i==1?0x344755:0x425867) setStroke];
        layers[i].lineWidth=i==1?1.4:4.1;layers[i].lineJoinStyle=NSLineJoinStyleRound;[layers[i]stroke];
    }
    [ink(0x2b4253) setFill];[layers[3]fill];[ink(0x51626c) setStroke];layers[3].lineWidth=.65;[layers[3]stroke];
    rect(616,0,322,484,ink(0x0c1925));
    rect(616,0,1,484,ink(0x567181));
    label(@"UCL   /   BLOOMSBURY",637,453,18,ink(0xf3f6f8),NSFontWeightBold);
    label(@"点选名称或编号直达    ·    G 返回",638,429,13,ink(0xa7bfc9));
    for(int i=0;i<12;i++){
        auto& d=POI[i];if(findView(d.id)<0)continue;
        auto markerPos=marker(d,true),anchor=marker(d,false);
        line(anchor,markerPos,ink(0xffe5af),1.5);dotAt(anchor,2.2,ink(0xffe5af));
        badge(markerPos,i+1);
        CGFloat y=394-i*31;
        badge(NSMakePoint(649,y),i+1);
        label([NSString stringWithUTF8String:d.label],671,y,15,ink(0xe0e9ed),NSFontWeightMedium);
        label([NSString stringWithFormat:@"%02d",d.id],903,y,13,ink(0x8ba7b4),NSFontWeightRegular,true);
    }
    rect(14,444,222,29,ink(0x091927,.96));
    dotAt(NSMakePoint(28,459),4.5,ink(0x35ead3));label(@"位置与朝向",40,459,12,ink(0xe7edef));
    line(NSMakePoint(127,459),NSMakePoint(149,459),ink(0xf99174),3);
    label(@"当前路线",158,459,12,ink(0xe7edef));
    rect(14,12,380,25,ink(0x091927,.96));
    label(@"© OpenStreetMap contributors   ·   ODbL 1.0    /    模型示意",25,24.5,12,ink(0xc0d4df));
    rect(462,12,140,25,ink(0x091927,.96));
    line(NSMakePoint(474,24),NSMakePoint(524,24),ink(0xcfe4ea),2);
    for(auto x:{474,524})line(NSMakePoint(x,20),NSMakePoint(x,28),ink(0xcfe4ea),1.5);
    label(@"50 m",538,24.5,12,ink(0xcfe4ea));
    dotAt(NSMakePoint(574,441),30,ink(0x091927,.95));
    line(NSMakePoint(587,432),NSMakePoint(567,446),ink(0xffe5af),2);
    label(@"N",559,451,13,ink(0xffe5af),NSFontWeightBold,true);
}
-(void)drawRect:(NSRect)dirty{
    if(!self.sheet){
        self.sheet=[[NSImage alloc]initWithSize:NSMakeSize(1876,968)];
        [self.sheet lockFocus];auto scale=NSAffineTransform.transform;
        [scale scaleBy:2];[scale concat];[self baseMap];[self.sheet unlockFocus];
    }
    [NSGraphicsContext saveGraphicsState];
    auto scale=NSAffineTransform.transform;
    [scale scaleXBy:self.bounds.size.width/938. yBy:self.bounds.size.height/484.];[scale concat];
    [self.sheet drawInRect:NSMakeRect(0,0,938,484)];
    NSRectClip(NSMakeRect(0,0,616,484));
    auto &track=walks[nav.walkIndex];
    if(nav.playing&&track.key!=28&&track.key!=120){
        auto trace=NSBezierPath.bezierPath;
        for(int i=0;i<track.frames.size();i+=4){
            auto p=track.frames[i].eye;
            if(!i)[trace moveToPoint:mp(p.x,p.y)];else [trace lineToPoint:mp(p.x,p.y)];
        }
        trace.lineWidth=3;[ink(0xf99174) setStroke];[trace stroke];
    }
    Shot s=nav.now();auto x=mp(s.eye.x,s.eye.y);auto orig=x;
    x.x=std::clamp(x.x,12.,604.);x.y=std::clamp(x.y,12.,472.);
    auto w=s.inv*float4{0,0,.005,1};auto v=w.xy/w.w-s.eye.xy;
    float2 dir=length(v)>.001?normalize(v):float2{0,1};
    dotAt(x,14,ink(0x09272a,.81));dotAt(x,9.5,ink(0x35ead3));dotAt(x,4,ink(0x112f39));
    auto arrow=NSBezierPath.bezierPath;
    [arrow moveToPoint:NSMakePoint(x.x+dir.x*23,x.y+dir.y*23)];
    for(int sign:{1,-1})[arrow lineToPoint:NSMakePoint(x.x+dir.x*11+dir.y*6*sign,x.y+dir.y*11-dir.x*6*sign)];
    [arrow closePath];[ink(0x35ead3) setFill];[arrow fill];
    if(!NSEqualPoints(x,orig))label(@"视点位于图外",263,456,13,ink(0xffffff));
    [NSGraphicsContext restoreGraphicsState];
}
-(void)goTo:(NSPoint)p{
    for(int i=0;i<12;i++){
        auto q=marker(POI[i],true);
        if((p.x>=616&&fabs(p.y-(394-i*31))<15.5)||hypot(p.x-q.x,p.y-q.y)<15.){
            nav.bookmark(findView(POI[i].id));nav.guide=false;
            [self.window makeFirstResponder:self.superview];return;
        }
    }
}
-(void)mouseDown:(NSEvent*)event{
    auto p=[self convertPoint:event.locationInWindow fromView:nil];
    [self goTo:NSMakePoint(p.x*938./self.bounds.size.width,p.y*484./self.bounds.size.height)];
}
@end
