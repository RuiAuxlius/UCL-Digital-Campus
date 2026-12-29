#pragma once
// London • native guide. Include once from the player's Objective-C++ (.mm) file.
// AppKit main thread only. OSM plan data are offline; cameras remain in the player.
#import <Cocoa/Cocoa.h>
#import <simd/simd.h>
#include <array>
#include <algorithm>
#include <cmath>
#include <map>
#include <vector>
#include <string>
#include <utility>

typedef BOOL (^UCLGuideVisibilityCheck)(simd_float3 eye,simd_float3 anchor);
typedef void (^UCLGuideJump)(NSInteger action, NSInteger key, NSInteger frame);
@interface UCLGuide : NSView <NSTableViewDataSource,NSTableViewDelegate,NSSearchFieldDelegate>
@property(nonatomic,readonly) BOOL visible;
- (BOOL)loadURL:(NSURL *)url jump:(UCLGuideJump)jump;
- (void)updateX:(double)x y:(double)y z:(double)z dx:(double)dx dy:(double)dy
          route:(NSInteger)key hud:(BOOL)hud;
- (void)updateViewProjection:(simd_float4x4)vp;
- (void)setVisibilityCheck:(UCLGuideVisibilityCheck)check;
- (BOOL)toggle;
- (BOOL)dismiss;
- (BOOL)handleKeyEvent:(NSEvent *)event;
- (void)search:(NSString *)query;
@end

namespace ucl_g3 {
static NSColor *color(unsigned value, CGFloat alpha=1) {
    return [NSColor colorWithSRGBRed:((value>>16)&255)/255. green:((value>>8)&255)/255.
                               blue:(value&255)/255. alpha:alpha];
}
static void roundBox(NSRect r, CGFloat radius, NSColor *fill, NSColor *outline=nil) {
    auto *p=[NSBezierPath bezierPathWithRoundedRect:r xRadius:radius yRadius:radius];
    [fill setFill]; [p fill];
    if (outline) { [outline setStroke]; p.lineWidth=1; [p stroke]; }
}
static void disk(NSPoint p,CGFloat radius,NSColor *fill) {
    [fill setFill];
    [[NSBezierPath bezierPathWithOvalInRect:NSMakeRect(p.x-radius,p.y-radius,radius*2,radius*2)] fill];
}
static NSString *clockTime(NSInteger frame) {
    long t=std::max(0L,(long)frame)/24;
    return [NSString stringWithFormat:@"%ld:%02ld",t/60,t%60];
}
static NSString *distanceText(double m) {
    return m<999.5 ? [NSString stringWithFormat:@"%.0f m",m]
                   : [NSString stringWithFormat:@"%.1f km",m/1000];
}
static NSDictionary *style(NSColor *c,CGFloat size,NSFontWeight w=NSFontWeightMedium) {
    return @{NSFontAttributeName:[NSFont systemFontOfSize:size weight:w],NSForegroundColorAttributeName:c};
}
static void drawText(NSString *s,NSPoint p,NSDictionary *attrs,BOOL centred=NO) {
    NSSize z=[s sizeWithAttributes:attrs];
    [s drawAtPoint:NSMakePoint(round(p.x-(centred ? z.width*.5 : 0)),round(p.y-z.height*.5)) withAttributes:attrs];
}
static NSTextField *label(CGFloat size,NSColor *c,NSFontWeight weight=NSFontWeightRegular) {
    NSTextField *l=[NSTextField labelWithString:@""];
    l.lineBreakMode=NSLineBreakByTruncatingTail;
    l.font=[NSFont systemFontOfSize:size weight:weight]; l.textColor=c;
    l.cell.usesSingleLineMode=YES; return l;
}
static NSImage *symbol(NSString *name,NSString *description) {
    return [NSImage imageWithSystemSymbolName:name accessibilityDescription:description];
}
static double gap(NSPoint a,NSPoint b) { return std::hypot(a.x-b.x,a.y-b.y); }
static double distance(NSArray *a, double x,double y,double z,bool floors) {
    double horizontal=std::hypot([a[0] doubleValue]-x,[a[1] doubleValue]-y);
    return floors?std::hypot(horizontal,2.5*([a[2] doubleValue]-z)):horizontal;
}

// Case/diacritic folding retains Chinese. Compact forms handle "2.04", "2 04"
// and "204"; short aliases deliberately receive no edit-distance expansion.
static NSString *clean(NSString *input) {
    NSString *folded=[input stringByFoldingWithOptions:(NSDiacriticInsensitiveSearch|NSWidthInsensitiveSearch)
                                               locale:[NSLocale localeWithLocaleIdentifier:@"en_GB"]];
    NSMutableString *out=[NSMutableString string];
    BOOL space=NO;
    NSCharacterSet *set=NSCharacterSet.alphanumericCharacterSet;
    NSString *s=folded.lowercaseString;
    for (NSUInteger i=0;i<s.length;i++) {
        unichar c=[s characterAtIndex:i];
        if (c==0x2019 || c=='\'') continue;
        if (![set characterIsMember:c]) { space=out.length>0; continue; }
        if (space) { [out appendString:@" "]; space=NO; }
        [out appendFormat:@"%C",c];
    }
    return out;
}
static NSString *compact(NSString *s) {
    return [s stringByReplacingOccurrencesOfString:@" " withString:@""];
}
// Bounded optimal string alignment, allowing an adjacent transposition.
static int edits(NSString *a,NSString *b,int limit) {
    int n=(int)a.length,m=(int)b.length;
    if (std::abs(n-m)>limit || n>40 || m>40) return limit+1;
    unichar aa[40],bb[40];
    [a getCharacters:aa range:NSMakeRange(0,n)]; [b getCharacters:bb range:NSMakeRange(0,m)];
    int store[3][41]={};
    for (int j=0;j<=m;j++) store[0][j]=j;
    for (int i=1;i<=n;i++) {
        auto *row=store[i%3], *prev=store[(i+2)%3];
        row[0]=i; int low=i;
        for (int j=1;j<=m;j++) {
            int v=std::min(std::min(row[j-1],prev[j])+1, prev[j-1]+int(aa[i-1]!=bb[j-1]));
            if (i>1 && j>1 && aa[i-1]==bb[j-2] && aa[i-2]==bb[j-1])
                v=std::min(v,store[(i+1)%3][j-2]+1);
            row[j]=v; low=std::min(low,v);
        }
        if (low>limit) return limit+1;
    }
    return store[n%3][m];
}
static NSDictionary *indexed(NSDictionary *src, NSInteger section, NSInteger order) {
    NSMutableDictionary *row=[src mutableCopy];
    row[@"section"]=@(section); row[@"order"]=@(order);
    NSString *name=clean(src[@"title"]);
    NSMutableArray *spellings=[NSMutableArray arrayWithObject:name];
    NSMutableArray *exact=[NSMutableArray arrayWithObjects:compact(name),nil];
    NSMutableString *text=[name mutableCopy];
    for (NSString *a in src[@"aliases"]) {
        NSString *key=clean(a);
        [spellings addObject:key];[exact addObject:compact(key)]; [text appendFormat:@" %@",key];
    }
    for (NSString *k in @[@"zh",@"cat",@"kind"]) if(src[k]) [text appendFormat:@" %@",clean(src[k])];
    if([src[@"cat"]isEqual:@"餐饮"])[text appendString:@" food dining 吃饭"];
    if([name containsString:@"cafe"]||[name containsString:@"caffe"])[text appendString:@" coffee cafe 咖啡"];
    if([src[@"cat"]isEqual:@"图书馆"])[text appendString:@" study library 自习"];
    [text appendFormat:@" cam %@ %@",src[@"key"],section==1?@"route walk 路线":(section==2?@"机位":@"")];
    row[@"spellings"]=spellings;row[@"canonical"]=name; row[@"all"]=text; row[@"exact"]=exact;
    row[@"tokens"]=[text componentsSeparatedByString:@" "];
    return row;
}
static NSInteger score(NSDictionary *row,NSString *q,NSString *flat,NSArray<NSString*> *terms) {
    if (!q.length) return 0;
    NSInteger section=[row[@"section"] integerValue];
    NSString *key=[row[@"key"] stringValue];
    if (section && ((![q containsString:@" "] && [flat isEqualToString:key]) || [flat isEqualToString:[@"cam" stringByAppendingString:key]] ||
         (section==1 && [flat isEqualToString:[@"route" stringByAppendingString:key]]))) return 1001;
    NSString *title=row[@"canonical"];
    NSArray *names=row[@"exact"];
    if ([flat isEqualToString:names.firstObject]) return 1000;
    if ([row[@"spellings"] containsObject:q]) return 988;
    if ([names containsObject:flat]) return 980;
    if ([title hasPrefix:q]) return 920;
    if ([title containsString:q]) return 880;
    if ([names.firstObject containsString:flat]) return 850;
    NSString *all=row[@"all"];
    if ([all containsString:q]) return 800;
    int quality=740;
    for (NSString *part in terms) {
        if ([all containsString:part]) continue;
        if (part.length<4 || part.length>40) return -1;
        int limit=part.length>=8?2:1;
        int best=limit+1;
        for (NSString *word in row[@"tokens"]) {
            if (std::abs((long)part.length-(long)word.length)>limit) continue;
            best=std::min(best,edits(part,word,limit));
            if (best<=1) break;
        }
        if (best>limit) return -1;
        quality-=best*60;
    }
    return quality;
}

struct Direction {
    double c=1,s=0;
    // Coordinates are metres, east right and north UP in a flipped NSView.
    NSPoint plan(double x,double y) const { return NSMakePoint(c*x+s*y,s*x-c*y); }
    NSPoint at(NSArray *a) const { return plan([a[0] doubleValue],[a[1] doubleValue]); }
};
struct Tile {
    CGMutablePathRef path=CGPathCreateMutable();
    CGRect box=CGRectNull;
    Tile()=default;
    Tile(const Tile&)=delete; Tile& operator=(const Tile&)=delete;
    ~Tile(){ CGPathRelease(path); }
};
struct SegmentLabel {
    __strong NSString *name;
    NSPoint a,b;
};
struct Trace {
    struct Station { NSPoint p; double z,d,t; };
    bool joined=false;
    std::vector<Station> stations;
    CGRect box=CGRectNull;
    double length() const { return stations.empty()?0:stations.back().d; }
    double clockEnd() const { return stations.empty()?0:stations.back().t; }
    double position(double fraction) const {
        if(!joined||!length())return fraction;
        auto target=fraction*clockEnd();
        for(size_t i=1;i<stations.size();++i){
            auto a=stations[i-1],b=stations[i];
            if(b.t>=target&&b.t>a.t)
                return (a.d+(target-a.t)*(b.d-a.d)/(b.t-a.t))/length();
        }
        return 1.;
    }
    NSPoint at(double fraction) const {
        if(stations.empty()) return NSZeroPoint;
        double target=clockEnd()*fraction;
        for(size_t i=1;i<stations.size();i++) {
            auto a=stations[i-1],b=stations[i];
            if (b.t<target) continue;
            double k=(target-a.t)/std::max(1e-7,b.t-a.t);
            return NSMakePoint(a.p.x+k*(b.p.x-a.p.x),a.p.y+k*(b.p.y-a.p.y));
        }
        return stations.back().p;
    }
    double height(double fraction) const {
        if(stations.empty())return 0;
        double target=clockEnd()*fraction;
        for(size_t i=1;i<stations.size();i++){
            auto a=stations[i-1],b=stations[i];
            if(b.t>=target && b.t>a.t) return a.z+(b.z-a.z)*(target-a.t)/(b.t-a.t);
        }
        return stations.back().z;
    }
    // Used only to preview a point on a supplied path, not as a walkability test.
    double nearest(NSPoint p,double z,bool haveZ,double *error=nullptr) const {
        double best=1e100,along=0;
        for(size_t i=1;i<stations.size();i++) {
            auto a=stations[i-1],b=stations[i];
            double dx=b.p.x-a.p.x,dy=b.p.y-a.p.y,dz=haveZ?b.z-a.z:0;
            double s=std::clamp(((p.x-a.p.x)*dx+(p.y-a.p.y)*dy+(z-a.z)*dz)/
                std::max(1e-10,dx*dx+dy*dy+dz*dz),0.,1.);
            double d=std::hypot(p.x-(a.p.x+s*dx),p.y-(a.p.y+s*dy));
            if(haveZ)d=std::hypot(d,z-(a.z+s*dz));
            if(d<best){best=d; along=a.t+s*(b.t-a.t);}
        }
        if(error) *error=best;
        return along/std::max(1e-7,clockEnd());
    }
};
struct Link {
    double error, fraction, left;
    bool overlaps() const { return error<=.16 && left>=.75; }
};
struct Plan {
    Direction rot;
    std::map<int,Tile> layers[8];
    std::vector<SegmentLabel> labels;
    std::map<NSInteger,Trace> tracks;
    CGRect extent=CGRectNull;
    bool audited=false;
    static void extend(CGRect &r,NSPoint p) {
        r=CGRectUnion(r,CGRectMake(p.x,p.y,.0001,.0001));
    }
    void read(NSDictionary *data) {
        double rad=[data[@"bearing"] doubleValue]*M_PI/180.;
        rot={std::cos(rad),std::sin(rad)}; audited=[data[@"audited"] boolValue];
        NSInteger i=0;
        for(NSString *name in @[@"park",@"water",@"road",@"street",@"path",@"block",@"campus",@"court"]) {
            for(NSArray *poly in data[@"layers"][name]) {
                if (poly.count<4 || poly.count%2) continue;
                NSPoint p=rot.at(poly);
                int tile=(int)std::floor(p.x/80)*65536+(int)std::floor(p.y/80);
                auto &t=layers[i][tile];
                CGPathMoveToPoint(t.path,nullptr,p.x,p.y);
                for(NSUInteger j=2;j<poly.count;j+=2) {
                    NSPoint b=rot.plan([poly[j] doubleValue],[poly[j+1] doubleValue]);
                    CGPathAddLineToPoint(t.path,nullptr,b.x,b.y);
                }
                if (i<2 || i>4) CGPathCloseSubpath(t.path);
            }
            for(auto &pair:layers[i])pair.second.box=CGPathGetBoundingBox(pair.second.path);
            i++;
        }
        for(NSArray *s in data[@"streets"]) if(s.count==5) labels.push_back({s[0],
            rot.plan([s[1] doubleValue],[s[2] doubleValue]),rot.plan([s[3] doubleValue],[s[4] doubleValue])});
        for(NSDictionary *row in data[@"walks"]) {
            auto &trace=tracks[[row[@"key"] integerValue]];
            NSArray *a=row[@"line"]; double metres=0;
            NSArray *clock=row[@"clock"];
            trace.joined=[clock isKindOfClass:NSArray.class]&&clock.count*3==a.count&&clock.count>=2;
            for(NSUInteger j=0;j+2<a.count;j+=3) {
                NSPoint p=rot.plan([a[j] doubleValue],[a[j+1] doubleValue]);
                double z=[a[j+2] doubleValue];
                if(j) {
                    auto prev=trace.stations.back();
                    metres+=std::hypot(gap(p,prev.p),z-prev.z);
                }
                trace.stations.push_back({p,z,metres,trace.joined?[clock[j/3]doubleValue]:metres});
                extend(trace.box,p);
            }
            extent=CGRectUnion(extent,trace.box);
        }
        for(NSDictionary *r in data[@"places"]) if(r[@"short"]) extend(extent,rot.at(r[@"at"]));
    }
    const Trace *trace(NSInteger key) const {
        auto it=tracks.find(key); return it==tracks.end()?nullptr:&it->second;
    }
};
} // namespace ucl_g3

#include <memory>
@interface UCL3Map : NSView
@property(nonatomic) BOOL small;
@property(nonatomic,copy) NSArray<NSDictionary *> *places;
@property(nonatomic,strong) NSDictionary *chosen,*destination;
@property(nonatomic,copy) NSString *caption;
@property(nonatomic) NSInteger active;
@property(nonatomic) NSPoint here, heading;
@property(nonatomic) double altitude,fraction;
@property(nonatomic,copy) void (^inspect)(NSDictionary *);
@property(nonatomic,copy) void (^scrub)(double);
- (void)attach:(std::shared_ptr<ucl_g3::Plan>)data;
- (void)fit;
- (void)home;
- (void)locate;
- (void)zoom:(CGFloat)factor;
@end

@implementation UCL3Map {
    std::shared_ptr<ucl_g3::Plan> _data;
    double _zoom;
    NSPoint _centre,_down,_previous;
    NSMutableArray<NSDictionary *> *_targets;
    BOOL _dragging;
}
- (BOOL)isFlipped {return YES;}
- (void)attach:(std::shared_ptr<ucl_g3::Plan>)data {
    _data=data; _zoom=_small?1.45:1; _centre=NSZeroPoint;
    self.accessibilityRole=_small?NSAccessibilityButtonRole:NSAccessibilityImageRole;
    self.accessibilityLabel=_small?@"打开校园导览":@"校园平面图，真北朝上";
    self.needsDisplay=YES;
}
- (BOOL)accessibilityPerformPress {
    if (_small && _inspect) { _inspect(nil); return YES; }
    return NO;
}
- (void)resetCursorRects {
    [super resetCursorRects];
    [self addCursorRect:self.bounds cursor:_small?NSCursor.pointingHandCursor:NSCursor.openHandCursor];
}
- (NSPoint)screen:(NSPoint)p {
    NSPoint c=_small?_here:_centre;
    return NSMakePoint(NSMidX(self.bounds)+(p.x-c.x)*_zoom,NSMidY(self.bounds)+(p.y-c.y)*_zoom);
}
- (NSPoint)metres:(NSPoint)p {
    NSPoint c=_small?_here:_centre;
    return NSMakePoint(c.x+(p.x-NSMidX(self.bounds))/_zoom,c.y+(p.y-NSMidY(self.bounds))/_zoom);
}
- (NSInteger)traceKey {
    if (_small && _destination && !_data->trace(_active) && _data->audited)
        return [_destination[@"section"]integerValue]==1?[_destination[@"key"]integerValue]:
            [_destination[@"route"]integerValue];
    if (_small || !_chosen) return _active;
    return [_chosen[@"section"] integerValue]==1?[_chosen[@"key"] integerValue]:[_chosen[@"route"] integerValue];
}
- (void)fitBounds:(CGRect)bounds limit:(double)limit {
    if (CGRectIsNull(bounds) || CGRectIsEmpty(bounds)) return;
    _centre=NSMakePoint(CGRectGetMidX(bounds),CGRectGetMidY(bounds));
    CGFloat width=std::max(90.,NSWidth(self.bounds)-128);
    CGFloat height=std::max(75.,NSHeight(self.bounds)-96);
    _zoom=std::clamp(std::min(width/std::max(1.,bounds.size.width),height/std::max(1.,bounds.size.height)),.035,limit);
    self.needsDisplay=YES;
}
- (void)fit {
    if (!_data) return;
    if (!_chosen) { [self home]; return; }
    CGRect b=CGRectNull;
    NSPoint p=_data->rot.at(_chosen[@"at"]);
    ucl_g3::Plan::extend(b,p);
    auto path=_data->trace([self traceKey]);
    if (path) b=CGRectUnion(b,path->box);
    if (_chosen[@"entry"]) ucl_g3::Plan::extend(b,_data->rot.at(_chosen[@"entry"]));
    if ([_chosen[@"section"] integerValue]!=1 && ucl_g3::gap(p,_here)<235) ucl_g3::Plan::extend(b,_here);
    if ([_chosen[@"at"][2] doubleValue]>80) b=CGRectUnion(b,_data->extent);
    [self fitBounds:b limit:std::min(5.3,std::max(1.2,NSHeight(self.bounds)/99.))];
}
- (void)home { if(_data)[self fitBounds:_data->extent limit:2.5]; }
- (void)locate { _centre=_here;_zoom=std::clamp(_zoom,2.15,6.0); self.needsDisplay=YES; }
- (void)zoom:(CGFloat)factor at:(NSPoint)p {
    if (_small) return;
    NSPoint a=[self metres:p]; _zoom=std::clamp(_zoom*factor,.035,31.);
    NSPoint b=[self metres:p]; _centre.x+=a.x-b.x; _centre.y+=a.y-b.y; self.needsDisplay=YES;
}
- (void)zoom:(CGFloat)factor { [self zoom:factor at:NSMakePoint(NSMidX(self.bounds),NSMidY(self.bounds))]; }
- (void)magnifyWithEvent:(NSEvent *)e {
    [self zoom:std::exp(e.magnification) at:[self convertPoint:e.locationInWindow fromView:nil]];
}
- (void)scrollWheel:(NSEvent *)e {
    CGFloat d=e.scrollingDeltaY*(e.hasPreciseScrollingDeltas?.011:.17);
    [self zoom:std::exp(std::clamp(d,-.65,.65)) at:[self convertPoint:e.locationInWindow fromView:nil]];
}
- (void)mouseDown:(NSEvent *)event {
    _down=_previous=[self convertPoint:event.locationInWindow fromView:nil]; _dragging=NO;
}
- (void)mouseDragged:(NSEvent *)event {
    if (_small) return;
    NSPoint p=[self convertPoint:event.locationInWindow fromView:nil];
    if (!_dragging && ucl_g3::gap(p,_down)<3) return;
    _dragging=YES; _centre.x+=(_previous.x-p.x)/_zoom; _centre.y+=(_previous.y-p.y)/_zoom;
    _previous=p; self.needsDisplay=YES;
}
- (void)mouseUp:(NSEvent *)event {
    if (!_inspect || _dragging || !_data) return;
    NSPoint p=[self convertPoint:event.locationInWindow fromView:nil];
    if (!NSPointInRect(p,self.bounds)) return;
    if (_small) { _inspect(nil); return; }
    if ([_chosen[@"section"] integerValue]==1 && _scrub) {
        if(auto route=_data->trace([self traceKey])) {
            double d=0,t=route->nearest([self metres:p],0,false,&d);
            if (d*_zoom<12) { _scrub(t); return; }
        }
    }
    for(NSDictionary *item in [_targets reverseObjectEnumerator]) {
        if(NSPointInRect(p,[item[@"box"] rectValue])) { _inspect(item[@"place"]);return; }
    }
    if (event.clickCount>=2) [self zoom:1.8 at:p];
}
- (void)base:(CGContextRef)ctx bounds:(CGRect)world {
    using namespace ucl_g3;
    CGContextSaveGState(ctx);
    NSPoint origin=[self screen:NSZeroPoint];
    CGContextTranslateCTM(ctx,origin.x,origin.y); CGContextScaleCTM(ctx,_zoom,_zoom);
    CGContextSetLineCap(ctx,kCGLineCapRound); CGContextSetLineJoin(ctx,kCGLineJoinRound);
    const unsigned bright[]={0xc6d7b3,0x90c1c6,0xfffdf6,0xfffdf6,0xf9f6ec,0xd3cdc0,0x91b1a2,0xe8e3d7};
    const unsigned dark[]={0x284a43,0x225671,0x577079,0x49626b,0x344a56,0x2a414e,0x486c70,0x182e39};
    const double weight[]={0,0,8.4,4.55,1.25,0,0,0};
    for(int layer=0;layer<8;layer++) {
        if (layer==4 && _zoom<.74) continue;
        NSColor *paint=color((_small?dark:bright)[layer]);
        if (weight[layer]) {
            [paint setStroke]; CGContextSetLineWidth(ctx,std::max(.8/_zoom,weight[layer]));
        } else {
            [paint setFill];
            [color(_small?0x85a5b1:0x56645e,.48) setStroke];
            CGContextSetLineWidth(ctx,.66/_zoom);
        }
        for(auto &pair:_data->layers[layer]) {
            const auto &tile=pair.second;
            if (!CGRectIntersectsRect(tile.box,world)) continue;
            CGContextAddPath(ctx,tile.path);
            if (weight[layer]) CGContextStrokePath(ctx);
            else if (layer>=5 && _zoom>.43) CGContextDrawPath(ctx,kCGPathFillStroke);
            else CGContextFillPath(ctx);
        }
    }
    // The faint network is drawn strictly from walks accepted by the audit.
    if (_data->audited && !_small && _zoom>.72) {
        [color(0x2d6057,.35) setStroke]; CGContextSetLineWidth(ctx,1.1/_zoom);
        CGFloat dots[]={1.55/_zoom,3.1/_zoom}; CGContextSetLineDash(ctx,0,dots,2);
        for(auto &pair:_data->tracks) {
            auto &t=pair.second;
            if (t.joined || t.stations.empty() || !CGRectIntersectsRect(t.box,world)) continue;
            auto a=t.stations.front().p; CGContextMoveToPoint(ctx,a.x,a.y);
            for(auto s:t.stations) CGContextAddLineToPoint(ctx,s.p.x,s.p.y);
        }
        CGContextStrokePath(ctx);
    }
    CGContextRestoreGState(ctx);
}
- (void)trace:(const ucl_g3::Trace *)path context:(CGContextRef)ctx {
    using namespace ucl_g3;
    if (!path || path->stations.empty()) return;
    CGContextSaveGState(ctx);
    CGContextSetLineJoin(ctx,kCGLineJoinRound); CGContextSetLineCap(ctx,kCGLineCapRound);
    NSPoint a=[self screen:path->stations.front().p],b=[self screen:path->stations.back().p];
    for(int pass=0;pass<2;pass++) {
        unsigned accent=_small?([self traceKey]==_active?0xf8bb73:0x81dfc7):0xc15025;
        [color(pass?accent:(_small?0x10202c:0xfff8e6),pass?1:.93) setStroke];
        CGContextSetLineWidth(ctx,(_small?2.:3.)+(pass?0:2.65));
        CGContextMoveToPoint(ctx,a.x,a.y);
        for(auto &s:path->stations) {
            NSPoint m=[self screen:s.p]; CGContextAddLineToPoint(ctx,m.x,m.y);
        }
        CGContextStrokePath(ctx);
    }
    if(!_small) {
        disk(a,6.5,color(0xfffaf0));disk(a,4.5,color(0x9d3f1b));disk(a,2.3,color(0xfffaf0));
        roundBox(NSMakeRect(b.x-4.6,b.y-4.6,9.2,9.2),2,color(0x9d3f1b),color(0xfff9eb));
        if ([_chosen[@"section"] integerValue]==1) {
            NSPoint m=[self screen:path->at(_fraction)];
            disk(m,9.6,color(0x60260f,.2));disk(m,7.3,color(0xfffbf1));disk(m,5.25,color(0xc15025));
        }
    }
    CGContextRestoreGState(ctx);
}
- (void)person:(NSPoint)at {
    using namespace ucl_g3;
    NSPoint n=_heading;
    double d=std::hypot(n.x,n.y);
    disk(at,_small?12:15,color(0x057fb3,.19));
    if (d>.0001) {
        n.x/=d; n.y/=d;
        double k=_small?15:19;
        NSBezierPath *w=[NSBezierPath bezierPath];
        [w moveToPoint:NSMakePoint(at.x+n.x*k,at.y+n.y*k)];
        [w lineToPoint:NSMakePoint(at.x-n.y*6,at.y+n.x*6)];
        [w lineToPoint:NSMakePoint(at.x+n.y*6,at.y-n.x*6)];
        [w closePath]; [color(_small?0x5be7ed:0x05628c) setFill]; [w fill];
        w.lineWidth=1.4;[color(0xfffdf6) setStroke];[w stroke];
    }
    disk(at,6.8,color(0xfffdf6));disk(at,4.8,color(_small?0x1792ad:0x006696));
}
- (void)streetNames:(CGContextRef)ctx {
    using namespace ucl_g3;
    if (_small || _zoom<1.2) return;
    NSDictionary *attrs=style(color(0x414e4a,.82),10.5);
    NSMutableSet *shown=[NSMutableSet set];
    for(auto &s:_data->labels) {
        NSPoint a=[self screen:s.a],b=[self screen:s.b];
        NSPoint p=NSMakePoint((a.x+b.x)*.5,(a.y+b.y)*.5);
        if(!NSPointInRect(p,NSInsetRect(self.bounds,35,26)) || [shown containsObject:s.name]) continue;
        if(gap(a,b)<[s.name sizeWithAttributes:attrs].width*.94) continue;
        [shown addObject:s.name]; double angle=std::atan2(b.y-a.y,b.x-a.x);
        if (angle>M_PI_2 || angle< -M_PI_2) angle+=M_PI;
        CGContextSaveGState(ctx); CGContextTranslateCTM(ctx,p.x,p.y); CGContextRotateCTM(ctx,angle);
        drawText(s.name,NSZeroPoint,attrs,YES);
        CGContextRestoreGState(ctx);
    }
}
- (void)pins {
    using namespace ucl_g3;
    _targets=[NSMutableArray array];
    NSRect safe=_small ? NSInsetRect(self.bounds,5,5) : NSInsetRect(self.bounds,7,7);
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds);
    NSMutableArray<NSValue *> *boxes=[NSMutableArray array];
    [boxes addObject:[NSValue valueWithRect:NSMakeRect(0,0,_small?34:52,42)]];
    [boxes addObject:[NSValue valueWithRect:NSMakeRect(0,h-34,w,34)]];
    if (!_small) [boxes addObject:[NSValue valueWithRect:NSMakeRect(w-55,0,55,186)]];
    NSPoint here=[self screen:_here];
    [boxes addObject:[NSValue valueWithRect:NSMakeRect(here.x-12,here.y-12,24,24)]];
    if(_small&&_destination) {
        NSPoint end=[self screen:_data->rot.at(_destination[@"at"])];
        double d=std::max(.001,gap(here,end));
        for(double s=0;s<=std::min(d,w);s+=7.) {
            double k=s/d;
            [boxes addObject:[NSValue valueWithRect:NSMakeRect(here.x+k*(end.x-here.x)-7.,here.y+k*(end.y-here.y)-7.,14,14)]];
        }
    }
    // Reserve the highlighted line before placing text so it never disappears
    // under a library label, even on the smaller notebook layout.
    if (auto route=_data->trace([self traceKey])) {
        for(size_t i=1;i<route->stations.size();i++) {
            NSPoint p=[self screen:route->stations[i-1].p],q=[self screen:route->stations[i].p];
            if (!NSIntersectsRect(NSInsetRect(NSMakeRect(std::min(p.x,q.x),std::min(p.y,q.y),
               std::abs(p.x-q.x),std::abs(p.y-q.y)),-5,-5),safe)) continue;
            int count=std::min(512,std::max(1,(int)std::ceil(gap(p,q)/10.)));
            for(int j=0;j<=count;j++){
                CGFloat k=j/(double)count;
                [boxes addObject:[NSValue valueWithRect:NSMakeRect(p.x+(q.x-p.x)*k-5,p.y+(q.y-p.y)*k-5,10,10)]];
            }
        }
    }
    BOOL (^freeBox)(NSRect)=^BOOL(NSRect candidate) {
        if (!NSContainsRect(safe,candidate)) return NO;
        for (NSValue *v in boxes) if(NSIntersectsRect(candidate,v.rectValue)) return NO;
        return YES;
    };
    NSDictionary *tag=style(color(0xfffcf0),_small?10.5:11.5,NSFontWeightSemibold);
    NSDictionary *selected=(!_small && _chosen && [_chosen[@"section"] integerValue]!=1)?_chosen:nil;
    NSInteger focus=[selected[@"key"] integerValue];
    NSPoint fp=NSZeroPoint;
    if(selected) {
        fp=[self screen:_data->rot.at(selected[@"at"])];
        if (selected[@"entry"]) {
            NSPoint e=[self screen:_data->rot.at(selected[@"entry"])];
            if(gap(e,fp)>12) {
                roundBox(NSMakeRect(e.x-5.2,e.y-5.2,10.4,10.4),2.4,color(0xfffbef),color(0x783114));
                roundBox(NSMakeRect(e.x-2.7,e.y-2.7,5.4,5.4),1.1,color(0x9b4121));
                [boxes addObject:[NSValue valueWithRect:NSMakeRect(e.x-8,e.y-8,16,16)]];
            }
        }
        [boxes addObject:[NSValue valueWithRect:NSMakeRect(fp.x-14,fp.y-23,28,35)]];
    }
    double referZ=_chosen?[_chosen[@"at"][2]doubleValue]:_altitude;
    if([_chosen[@"section"]integerValue]==1)if(auto t=_data->trace([self traceKey]))referZ=t->height(_fraction);
    NSRect focusLabel=NSZeroRect;
    NSString *focusName=selected[@"short"]?:selected[@"title"];
    if(selected && focusName.length<40) {
        CGFloat wTag=[focusName sizeWithAttributes:tag].width+15;
        for (int n=0;n<4;n++) {
            NSRect q=NSMakeRect(round(fp.x+(n==0?14:(n==1?-wTag-14:-wTag/2))),
                               round(fp.y+(n<2?-19:(n==2?-49:19))),wTag,22);
            if(freeBox(q)){focusLabel=q;[boxes addObject:[NSValue valueWithRect:q]];break;}
        }
    }
    for(NSDictionary *r in _places) {
        if (focus && [r[@"key"] integerValue]==focus) continue;
        NSPoint p=[self screen:_data->rot.at(r[@"at"])];
        if (!NSPointInRect(p,safe) || gap(p,here)<11 || (selected && gap(p,fp)<13)) continue;
        NSString *name=r[@"short"];
        if (!name && [r[@"kind"] isEqualToString:@"仅外观"])continue;
        if(!name && (_small || _zoom<4.2 || std::abs([r[@"at"][2]doubleValue]-referZ)>3.0)) continue;
        if(!name && [r[@"kind"] isEqualToString:@"远景"]) continue;
        if(!name) name=r[@"title"];
        CGFloat width=[name sizeWithAttributes:tag].width+13,height=_small?17:20;
        BOOL drawn=NO;
        for(int pos=0;pos<4;pos++) {
            NSRect box=NSMakeRect(round(p.x+(pos==0?7:(pos==1?-width-7:-width*.5))),
                   round(p.y+(pos<=1?-height*.5:(pos==2?-height-7:7))),width,height);
            if (!freeBox(NSInsetRect(box,-2,-2))) continue;
            roundBox(box,5,color(_small?0x122532:0x183334,.89));
            drawText(name,NSMakePoint(NSMidX(box),NSMidY(box)),tag,YES);
            [boxes addObject:[NSValue valueWithRect:box]];
            if(!_small)[_targets addObject:@{@"place":r,@"box":[NSValue valueWithRect:NSUnionRect(box,NSMakeRect(p.x-6,p.y-6,12,12))]}];
            drawn=YES; break;
        }
        NSRect dot=NSMakeRect(p.x-4,p.y-4,8,8);
        if(drawn || (!_small && _zoom>.68 && freeBox(dot))) {
            disk(p,3.65,color(0xfffbec));disk(p,2.55,color(0x274c49));
            [boxes addObject:[NSValue valueWithRect:dot]];
            if(!drawn)[_targets addObject:@{@"place":r,@"box":[NSValue valueWithRect:NSInsetRect(dot,-3,-3)]}];
        }
    }
    if(selected) {
        NSPoint p=NSMakePoint(fp.x,fp.y-10);
        disk(fp,6,color(0x602f19,.24));disk(p,9.6,color(0xfffcf1));disk(p,8.1,color(0xb74019));
        NSBezierPath *tip=[NSBezierPath bezierPath];
        [tip moveToPoint:NSMakePoint(fp.x-6,p.y+4)];[tip lineToPoint:NSMakePoint(fp.x,fp.y+1)];
        [tip lineToPoint:NSMakePoint(fp.x+6,p.y+4)];[tip closePath]; [tip fill];
        disk(p,3.25,color(0xfffcf1));
        if(!NSIsEmptyRect(focusLabel)) {
            roundBox(focusLabel,6,color(0xa43b16),color(0xfffaea));
            drawText(focusName,NSMakePoint(NSMidX(focusLabel),NSMidY(focusLabel)),tag,YES);
        }
    }
}
- (void)drawDestination:(NSPoint)here {
    if(!_small||!_destination)return;
    using namespace ucl_g3;
    NSPoint endpoint=[self screen:_data->rot.at(_destination[@"at"])];
    CGFloat dx=endpoint.x-here.x,dy=endpoint.y-here.y;
    CGFloat distance=std::hypot(dx,dy);
    if(distance<4.)return;
    CGFloat tx=(NSWidth(self.bounds)*.5-11.)/std::max(.001,std::abs(dx));
    CGFloat ty=(NSHeight(self.bounds)*.5-(dy>0?33.:10.))/std::max(.001,std::abs(dy));
    CGFloat stop=std::min({1.,tx,ty});
    NSPoint end=NSMakePoint(here.x+dx*stop,here.y+dy*stop);
    auto stroke=[NSBezierPath bezierPath];
    [stroke moveToPoint:here];[stroke lineToPoint:end];
    stroke.lineWidth=3.6;[color(0x16262c,.94)setStroke];[stroke stroke];
    CGFloat dash[]={3.,3.};[stroke setLineDash:dash count:2 phase:0];
    stroke.lineWidth=1.7;[color(0xffc47b)setStroke];[stroke stroke];
    disk(end,7.5,color(0x10212b));disk(end,6.1,color(0xffc47b));
    if(stop>.999){disk(end,3,color(0x9b3f18));return;}
    auto t=[NSBezierPath bezierPath];dx/=distance;dy/=distance;
    [t moveToPoint:NSMakePoint(end.x+4.6*dx,end.y+4.6*dy)];
    [t lineToPoint:NSMakePoint(end.x-3.3*dx-3.4*dy,end.y-3.3*dy+3.4*dx)];
    [t lineToPoint:NSMakePoint(end.x-3.3*dx+3.4*dy,end.y-3.3*dy-3.4*dx)];
    [t closePath];[color(0x683319)setFill];[t fill];
}
- (void)keyAndScale:(CGContextRef)ctx {
    using namespace ucl_g3;
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds);
    NSColor *ink=color(_small?0xedf9f8:0x203334);
    if (!_small) roundBox(NSMakeRect(w-45,8,36,(h<194?29:34)*4+33),16,color(0x142d37,.92));
    NSPoint n=_small?NSMakePoint(17,16):NSMakePoint(25,25);
    disk(n,_small?12:17,color(_small?0x0e222c:0xfffcf2,.94));
    drawText(@"N",NSMakePoint(n.x,n.y+(_small?3.2:4.5)),style(ink,_small?9:11,NSFontWeightBold),YES);
    NSBezierPath *arrow=[NSBezierPath bezierPath];
    [arrow moveToPoint:NSMakePoint(n.x-3,n.y-2)];[arrow lineToPoint:NSMakePoint(n.x,n.y-(_small?9:12))];
    [arrow lineToPoint:NSMakePoint(n.x+3,n.y-2)];[arrow closePath];
    [color(_small?0x73e3d7:0xb74019) setFill];[arrow fill];
    if(_small) {
        NSRect strip=NSMakeRect(0,h-25,w,25); [color(0x10212b,.96)setFill];NSRectFill(strip);
        drawText(@"G",NSMakePoint(14,h-12.5),style(color(0x80ded7),11,NSFontWeightBold),YES);
        NSString *s=_caption.length?_caption:@"校园导览";
        if(_destination&&!_data->trace(_active)){
            NSInteger route=[self traceKey];
            s=_data->trace(route)?[NSString stringWithFormat:@"关联步道 %ld · %@",(long)route,_destination[@"title"]]:
                [NSString stringWithFormat:@"指向 · %@",_destination[@"title"]];
        }
        NSMutableParagraphStyle *truncate=[NSMutableParagraphStyle new];
        truncate.lineBreakMode=NSLineBreakByTruncatingTail;
        [s drawInRect:NSMakeRect(28,h-19.4,w-34,16)
            withAttributes:@{NSFontAttributeName:[NSFont systemFontOfSize:11 weight:NSFontWeightSemibold],
             NSForegroundColorAttributeName:ink,NSParagraphStyleAttributeName:truncate}];
        return;
    }
    double metres=1;
    for (double v : {.5,1.,2.,5.,10.,20.,50.,100.,200.,500.,1000.,2000.}) if (v*_zoom<=62) metres=v;
    CGFloat pixels=metres*_zoom;
    NSRect bg=NSMakeRect(10,h-29,pixels+62,20);
    roundBox(bg,5,color(0xfffcf2,.93));
    CGContextSetStrokeColorWithColor(ctx,ink.CGColor); CGContextSetLineWidth(ctx,1.25);
    CGContextMoveToPoint(ctx,17,h-22);CGContextAddLineToPoint(ctx,17,h-17);
    CGContextAddLineToPoint(ctx,17+pixels,h-17);CGContextAddLineToPoint(ctx,17+pixels,h-22);CGContextStrokePath(ctx);
    drawText(metres==.5?@"0.5 m":distanceText(metres),NSMakePoint(24+pixels,h-19),style(ink,10));
    NSString *credit=w<450?@"© OpenStreetMap contributors":@"© OpenStreetMap contributors · ODbL 1.0";
    NSDictionary *attrs=style(ink,10);
    CGFloat len=[credit sizeWithAttributes:attrs].width+13;
    roundBox(NSMakeRect(w-len-10,h-29,len,20),5,color(0xfffcf2,.93));
    drawText(credit,NSMakePoint(w-10-len/2,h-19),attrs,YES);
}
- (void)drawRect:(NSRect)dirty {
    if(!_data) return;
    using namespace ucl_g3;
    CGContextRef ctx=NSGraphicsContext.currentContext.CGContext;
    CGContextSaveGState(ctx);
    NSRect b=self.bounds;
    [[NSBezierPath bezierPathWithRoundedRect:b xRadius:12 yRadius:12] addClip];
    [color(_small?0x182e39:0xe8e3d7)setFill];NSRectFill(b);
    NSPoint origin=[self metres:NSZeroPoint];
    CGRect world=CGRectInset(CGRectMake(origin.x,origin.y,NSWidth(b)/_zoom,NSHeight(b)/_zoom),-6,-6);
    [self base:ctx bounds:world]; [self streetNames:ctx];
    [self trace:_data->trace([self traceKey]) context:ctx]; [self pins];
    [self drawDestination:[self screen:_here]];
    [self person:[self screen:_here]]; [self keyAndScale:ctx];
    CGContextRestoreGState(ctx);
    roundBox(NSInsetRect(b,.5,.5),12,NSColor.clearColor,color(0xecfffc,_small?.43:.2));
}
@end

// Camera coordinates share the Blender world-space basis; the compass heading
// corrects for the London plan rotation. This plaque passes pointer events through.
@interface UCL3Readout : NSView
@property(nonatomic,copy) NSString *position,*direction;
@end
@implementation UCL3Readout
- (BOOL)isFlipped {return YES;}
- (NSView *)hitTest:(NSPoint)p {return nil;}
- (void)drawRect:(NSRect)r {
    using namespace ucl_g3;
    roundBox(NSInsetRect(self.bounds,.5,.5),9,color(0x10212b,.92),color(0xecfffc,.26));
    NSFont *font=[NSFont monospacedSystemFontOfSize:10.8 weight:NSFontWeightMedium];
    drawText(_position,NSMakePoint(9,14),@{NSFontAttributeName:font,NSForegroundColorAttributeName:color(0xe7f4ef)});
    drawText(_direction,NSMakePoint(9,30),@{NSFontAttributeName:font,NSForegroundColorAttributeName:color(0xa7dfdb)});
}
@end

// A section drawing complements the plan on multi-level walks: horizontal
// position is arc length, vertical position is the camera's local elevation.
@interface UCL3Section : NSView
- (void)trace:(const ucl_g3::Trace *)path fraction:(double)t;
@end
@implementation UCL3Section {
    std::vector<NSPoint> _points;
    double _fraction,_level,_range,_position,_remaining;
}
- (BOOL)isFlipped{return YES;}
- (void)trace:(const ucl_g3::Trace *)path fraction:(double)t {
    _points.clear();
    if(!path || path->stations.empty() || path->length()<=0)return;
    double low=1.e8,high=-1.e8;
    for(auto &p:path->stations){low=std::min(low,p.z);high=std::max(high,p.z);}
    _fraction=path->position(t);_level=path->height(t);_range=std::max(.5,high-low);
    _remaining=(1.-_fraction)*path->length();_position=.5-(_level-.5*(low+high))/_range;
    for(auto &p:path->stations)_points.push_back(NSMakePoint(p.d/path->length(),.5-(p.z-.5*(low+high))/_range));
    self.accessibilityLabel=[NSString stringWithFormat:@"步行剖面，当前位置相机高度 %.2f 米，剩余 %.1f 米",_level,_remaining];
    self.needsDisplay=YES;
}
- (void)drawRect:(NSRect)r {
    if(_points.empty())return;
    using namespace ucl_g3;
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds),pw=w-97;
    if(pw>40){
        NSBezierPath *p=[NSBezierPath bezierPath];
        for(size_t i=0;i<_points.size();i++) {
            NSPoint x=NSMakePoint(5+pw*_points[i].x,5+(h-10)*_points[i].y);
            if(i==0)[p moveToPoint:x];else[p lineToPoint:x];
        }
        [color(0x8fbbb5) setStroke];p.lineWidth=1.6;p.lineJoinStyle=NSLineJoinStyleRound;[p stroke];
        NSPoint mark=NSMakePoint(5+pw*_fraction,5+(h-10)*_position);
        disk(mark,4.3,color(0x172833));disk(mark,3.2,color(0xffc777));
    }
    drawText([NSString stringWithFormat:@"Z %+.2f m",_level],NSMakePoint(pw+17,h*.27),style(color(0xc2e2e0),11.5));
    drawText([NSString stringWithFormat:@"剩余 %.1f m",_remaining],NSMakePoint(pw+17,h*.75),style(color(0xa7c0c9),11.5));
}
@end

@interface UCL3Panel : NSView
@property(nonatomic) CGFloat divider, header;
@end
@implementation UCL3Panel
- (BOOL)isFlipped {return YES;}
- (void)mouseDown:(NSEvent *)e {}
- (void)drawRect:(NSRect)dirty {
    using namespace ucl_g3;
    NSRect b=self.bounds;
    [NSGraphicsContext saveGraphicsState];
    [[NSBezierPath bezierPathWithRoundedRect:b xRadius:20 yRadius:20]addClip];
    [color(0x172833)setFill];NSRectFill(b);
    [color(0x11202b)setFill];NSRectFill(NSMakeRect(0,_header,_divider,NSHeight(b)));
    [color(0x29404a)setFill];NSRectFill(NSMakeRect(0,_header,NSWidth(b),1));
    NSRectFill(NSMakeRect(_divider,_header,1,NSHeight(b)-_header));
    [NSGraphicsContext restoreGraphicsState];
    roundBox(NSInsetRect(b,.55,.55),20,NSColor.clearColor,color(0xc2dedf,.25));
}
@end

@interface UCL3Row : NSTableRowView
@end
@implementation UCL3Row
- (void)drawSelectionInRect:(NSRect)dirty {
    ucl_g3::roundBox(NSInsetRect(self.bounds,1,2),9,ucl_g3::color(0x284a50),ucl_g3::color(0x487977));
}
@end

@interface UCL3Cell : NSTableCellView
@property(nonatomic,strong) NSImageView *icon;
@property(nonatomic,strong) NSTextField *headline,*subtitle,*metres;
@end
@implementation UCL3Cell
- (instancetype)initWithFrame:(NSRect)r {
    if((self=[super initWithFrame:r])) {
        using namespace ucl_g3;
        _icon=[NSImageView new];
        _headline=label(13.5,color(0xf6f4e9),NSFontWeightSemibold);
        _subtitle=label(11.5,color(0xb2c6cd));
        _metres=label(11.5,color(0x9ed5cb),NSFontWeightMedium); _metres.alignment=NSTextAlignmentRight;
        for(NSView *v in @[_icon,_headline,_subtitle,_metres]) [self addSubview:v];
    }
    return self;
}
- (BOOL)isFlipped {return YES;}
- (void)layout {
    [super layout];
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds);
    CGFloat left=w<232?8:35;
    _icon.hidden=w<232; _icon.frame=NSMakeRect(8,(h-19)/2,19,19);
    _headline.frame=NSMakeRect(left,(h-34)/2,w-left-7,18);
    _subtitle.frame=NSMakeRect(left,(h-34)/2+19,w-left-62,16);
    _metres.frame=NSMakeRect(w-63,(h-34)/2+19,56,16);
}
@end


// A small layer-backed label follows the projected point. Its hit-test is
// transparent so dragging outside the map always reaches the walking view.
@interface UCL3Marker : NSView
@property(nonatomic,copy) NSString *name,*detail;
@property(nonatomic) NSPoint tip,arrow;
@property(nonatomic) BOOL compact,arrived,fixed,edge,inverted;
@end
@implementation UCL3Marker
- (BOOL)isFlipped{return YES;}
- (NSView *)hitTest:(NSPoint)p{return nil;}
- (void)drawRect:(NSRect)dirty {
    using namespace ucl_g3;
    auto accent=color(_fixed?0xffc184:0x89e9dc);
    auto ink=color(0x10232d,.95);
    NSPoint t=_tip;
    if(_compact){
        disk(t,7.25,ink);disk(t,5.7,color(0xf8fff8));disk(t,3.7,color(0x15877f));return;
    }
    NSRect card=NSMakeRect(2.,_inverted?35.:2.,NSWidth(self.bounds)-4.,45.);
    CGFloat tail=_inverted?NSMinY(card):NSMaxY(card);
    auto line=[NSBezierPath bezierPath];
    [line moveToPoint:NSMakePoint(std::clamp(t.x,12.,NSWidth(self.bounds)-12.),tail)];
    [line lineToPoint:t];
    line.lineWidth=3.25; [ink setStroke];[line stroke];
    line.lineWidth=1.25; [accent setStroke];[line stroke];
    roundBox(card,10.,ink,color(_fixed?0xedb77f:0x90cfca,.72));
    NSRect stripe=NSMakeRect(10.,card.origin.y+10.,2.6,25.);
    roundBox(stripe,1.3,accent);
    NSMutableParagraphStyle *fit=[NSMutableParagraphStyle new];
    fit.lineBreakMode=NSLineBreakByTruncatingTail;
    auto drawLine=[&](NSString *s,CGFloat y,CGFloat size,NSColor *tint,NSFontWeight weight) {
        NSDictionary *attributes=@{NSFontAttributeName:[NSFont systemFontOfSize:size weight:weight],
            NSForegroundColorAttributeName:tint,NSParagraphStyleAttributeName:fit};
        [s drawInRect:NSMakeRect(20.,card.origin.y+y,NSWidth(card)-25.,18.) withAttributes:attributes];
    };
    drawLine(_name,5.,13.2,color(0xfffbf2),NSFontWeightSemibold);
    drawLine(_detail,23.,11.3,accent,NSFontWeightMedium);
    disk(t,12.8,ink);disk(t,11.,accent);
    if(_edge) {
        CGFloat dx=_arrow.x,dy=_arrow.y;
        auto arrow=[NSBezierPath bezierPath];
        [arrow moveToPoint:NSMakePoint(t.x+8.*dx,t.y+8.*dy)];
        [arrow lineToPoint:NSMakePoint(t.x-5.4*dx-6.*dy,t.y-5.4*dy+6.*dx)];
        [arrow lineToPoint:NSMakePoint(t.x-2.6*dx,t.y-2.6*dy)];
        [arrow lineToPoint:NSMakePoint(t.x-5.4*dx+6.*dy,t.y-5.4*dy-6.*dx)];
        [arrow closePath];[ink setFill];[arrow fill];
    } else if(_arrived){
        auto check=[NSBezierPath bezierPath];
        [check moveToPoint:NSMakePoint(t.x-5.,t.y-.2)];[check lineToPoint:NSMakePoint(t.x-1.5,t.y+3.7)];
        [check lineToPoint:NSMakePoint(t.x+5.5,t.y-4.)];
        check.lineWidth=2.3;check.lineCapStyle=NSLineCapStyleRound;[ink setStroke];[check stroke];
    } else {
        disk(t,7.1,ink);disk(t,3.8,color(0xfffbef));
    }
}
@end

namespace ucl_g3 {
static simd_float3 coordinate(NSArray *a) {
    return simd_make_float3([a[0]floatValue],[a[1]floatValue],[a[2]floatValue]);
}
struct Sight {
    simd_float3 world,checkedAt;
    double checked=-1.;
    NSUInteger slot=0;
    bool indoor=false,allowed=false;
};
struct Aim {
    int node=-1;
    NSPoint screen{};
    float cost=0,distance=0;
};
} // namespace ucl_g3

@interface UCL3Compass : NSView
@property(nonatomic,copy) UCLGuideVisibilityCheck check;
@property(nonatomic,strong) NSDictionary *fixed,*focus;
@property(nonatomic,readonly) UCL3Marker *label;
- (void)load:(NSArray<NSDictionary *> *)catalogue;
- (void)position:(simd_float3)eye matrix:(simd_float4x4)vp;
@end

@implementation UCL3Compass {
    NSArray<NSDictionary *> *_catalogue;
    std::vector<ucl_g3::Sight> _nodes;
    std::vector<ucl_g3::Aim> _rank;
    ucl_g3::Sight _target;
    UCL3Marker *_label,*_second,*_third;
    NSTextField *_legend;
    double _lastCheck;
    int _current;
    BOOL _ready;
}
- (BOOL)isFlipped{return YES;}
- (NSView *)hitTest:(NSPoint)p{return nil;}
- (UCL3Marker *)label{return _label;}
- (instancetype)initWithFrame:(NSRect)rect {
    if(!(self=[super initWithFrame:rect]))return nil;
    self.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    for(int i=0;i<3;i++){
        UCL3Marker *tile=[[UCL3Marker alloc] initWithFrame:NSMakeRect(0,0,i?18:256,i?18:82)];
        tile.wantsLayer=YES;tile.hidden=YES;tile.compact=i>0;
        tile.tip=NSMakePoint(9,9);
        if(i==0){_label=tile;tile.accessibilityRole=NSAccessibilityStaticTextRole;}
        else if(i==1)_second=tile;
        else _third=tile;
        [self addSubview:tile];
    }
    _legend=ucl_g3::label(11.5,ucl_g3::color(0xe6f2ef),NSFontWeightMedium);
    _legend.wantsLayer=YES;_legend.alignment=NSTextAlignmentCenter;
    _legend.layer.backgroundColor=ucl_g3::color(0x112631,.93).CGColor;
    _legend.layer.cornerRadius=7.;_legend.layer.masksToBounds=YES;
    [self addSubview:_legend];
    return self;
}
- (void)layout {
    [super layout];
    _legend.frame=NSMakeRect(NSWidth(self.bounds)-253.,NSHeight(self.bounds)-79.,233.,23.);
}
- (void)load:(NSArray<NSDictionary *> *)catalogue {
    _nodes.clear();_rank.clear();_catalogue=[catalogue copy];
    NSUInteger i=0;
    for(NSDictionary *r in _catalogue){
        NSUInteger slot=i++;
        if([r[@"kind"]isEqual:@"远景"]||[r[@"cat"]isEqual:@"街区"]||[r[@"kind"]isEqual:@"历史复原"])continue;
        ucl_g3::Sight node{};
        node.world=ucl_g3::coordinate(r[@"at"]);node.slot=slot;
        node.indoor=[r[@"kind"]isEqual:@"室内选区"]||[r[@"kind"]isEqual:@"仅到门外"]||[r[@"kind"]isEqual:@"示意内景"];
        _nodes.push_back(node);
    }
    _rank.reserve(_nodes.size());
    _current=-1;_lastCheck=-1;_ready=YES;self.fixed=nil;
}
- (void)setFixed:(NSDictionary *)marker {
    _fixed=marker;_current=-1;_focus=nil;
    _target=ucl_g3::Sight{};
    if(marker)_target.world=ucl_g3::coordinate(marker[@"at"]);
    _second.hidden=_third.hidden=_label.hidden=YES;
    _lastCheck=-1;
}
- (void)setCheck:(UCLGuideVisibilityCheck)check {
    _check=[check copy];_lastCheck=-1;_target.checked=-1.;
    for(auto &node:_nodes)node.checked=-1.;
}
// One line test at a time, at most eight point samples per second. A lock
// can face a partition; it is then a bearing, not an object visible through it.
- (BOOL)clear:(ucl_g3::Sight&)node eye:(simd_float3)eye now:(double)now {
    if(!_check)return YES;
    float travelled=simd_distance(eye,node.checkedAt);
    bool stale=node.checked<0.||now-node.checked>.87||travelled>(_fixed?.36f:1.35f);
    if(stale && now-_lastCheck>=.126) {
        node.checked=now;_lastCheck=now;node.checkedAt=eye;
        node.allowed=_check(eye,node.world);travelled=0.f;
    }
    return node.allowed&&node.checked>=0.&&travelled<2.35f&&now-node.checked<1.46;
}
- (void)layoutLabel:(NSDictionary *)row point:(NSPoint)point direction:(NSPoint)arrow
                key:(NSString *)text fixed:(BOOL)locked arrive:(BOOL)arrive edge:(BOOL)edge {
    using namespace ucl_g3;
    const CGFloat W=NSWidth(self.bounds);
    NSSize size=_label.frame.size;
    BOOL invert=point.y<125;
    CGFloat left=std::clamp(round(point.x-size.width*.5),12.,W-size.width-12.);
    NSRect frame=NSMakeRect(left,round(point.y)-(invert?14.:68.),size.width,size.height);
    NSPoint tip=NSMakePoint(point.x-left,invert?14.:68.);
    BOOL redraw=_label.hidden||![_label.name isEqual:row[@"title"]]||![_label.detail isEqual:text]||
                _label.fixed!=locked||_label.edge!=edge||_label.arrived!=arrive||_label.inverted!=invert||
                gap(tip,_label.tip)>.6||gap(arrow,_label.arrow)>.02;
    if(!NSEqualRects(_label.frame,frame))_label.frame=frame;
    if(redraw) {
        _label.name=row[@"title"];_label.detail=text;_label.tip=tip;
        _label.fixed=locked;_label.edge=edge;_label.arrived=arrive;_label.inverted=invert;
        _label.arrow=arrow;
        _label.accessibilityLabel=[NSString stringWithFormat:@"%@，%@",_label.name,text];
        _label.needsDisplay=YES;
    }
    _label.hidden=NO;
}

- (void)position:(simd_float3)eye matrix:(simd_float4x4)vp {
    using namespace ucl_g3;
    if(self.hidden||!_ready)return;
    const CGFloat W=NSWidth(self.bounds),H=NSHeight(self.bounds);
    if(W<390||H<310){_focus=nil;_legend.hidden=_label.hidden=_second.hidden=_third.hidden=YES;return;}
    const bool tight=H<565||W<830;
    double now=NSProcessInfo.processInfo.systemUptime;
    CGRect safe=CGRectMake(27.,70.,W-54.,H-168.);
    CGRect mapArea=CGRectMake(0.,H-(tight?186.:220.),tight?216.:258.,222.);
    CGRect meterArea=CGRectMake(0.,H-121.,tight?471.:519.,126.);
    auto obstructed=[&](NSPoint p) {
        return NSPointInRect(p,mapArea)||NSPointInRect(p,meterArea);
    };
    auto project=[&](simd_float4 c) {
        auto w=std::max(.035f,std::abs(c.w));
        return NSMakePoint(.5*W*(1.+c.x/w),.5*H*(1.-c.y/w));
    };
    auto caption=[&](NSString *text){
        if(![_legend.stringValue isEqual:text])_legend.stringValue=text;
        _legend.hidden=W<710;
    };
    BOOL edge=NO,arrived=NO,hidden=NO,rear=NO;
    NSPoint arrow=NSZeroPoint,point=NSZeroPoint;
    simd_float3 target=eye;
    if(_fixed) {
        _focus=_fixed;
        target=_target.world;
        simd_float3 delta=target-eye;
        float metres=simd_length(delta);
        arrived=metres<1.35f&&std::abs(delta.z)<.87f;
        auto v=simd_mul(vp,simd_make_float4(target,1.f));
        point=project(v);
        if((arrived||v.w>.035f)&&metres>.12f&&metres<82.f)
            hidden=![self clear:_target eye:eye now:now];
        if(hidden)arrived=NO;
        rear=v.w<-.035f;
        if(arrived) {
            point=NSMakePoint(.5*W,145.);
        } else if(hidden||v.w<=.035f||!NSPointInRect(point,safe)||obstructed(point)){
            edge=YES;
            CGFloat dx=v.x*.5*W,dy=-v.y*.5*H;
            if(rear){
                // The target is behind the eye. Keep a left/right indication
                // except on the exact rear axis, where a turn-around is needed.
                if(std::abs(dx)<std::max(3.,W*.04*std::abs(v.w))) {dx=0;dy=1;}
                else dy=std::clamp(dy,-.53*std::abs(dx),.53*std::abs(dx));
            }
            if(std::hypot(dx,dy)<.01){dx=0.;dy=-1.;}
            double mag=std::hypot(dx,dy);dx/=mag;dy/=mag;
            arrow=NSMakePoint(dx,dy);
            CGFloat step=std::min((W*.5-28.)/std::max(.0001,std::abs(dx)),
                    (H*.5-(dy<0?77.:106.))/std::max(.0001,std::abs(dy)));
            point=NSMakePoint(.5*W+dx*step,.5*H+dy*step);
            if(obstructed(point)){
                point.y=std::min(point.y,point.x<NSWidth(mapArea)?NSMinY(mapArea)-19.:NSMinY(meterArea)-16.);
            }
            if(hidden&&std::abs(dx)<.36)point=NSMakePoint(W*.5,83.);
        }
        _second.hidden=_third.hidden=YES;
        caption(@"直线指路    ⌘↩ 前往    Esc 取消    I 隐藏");
    } else {
        _focus=nil; _rank.clear();
        for(size_t i=0;i<_nodes.size();++i) {
            auto& n=_nodes[i];
            auto d=n.world-eye;
            float dist=simd_length(d);
            if(!std::isfinite(dist)||dist<1.3f||dist>(n.indoor?(_check?48.f:21.f):89.f)||
               std::abs(d.z)>(n.indoor?(_check?6.f:2.26f):9.5f))continue;
            auto clip=simd_mul(vp,simd_make_float4(n.world,1.f));
            if(clip.w<.24f)continue;
            auto p=project(clip);
            if(!NSPointInRect(p,safe)||obstructed(p))continue;
            float h=std::hypot(clip.x/clip.w,clip.y/clip.w);
            if(h>1.055f)continue;
            float rating=h+.0058f*dist+.026f*std::abs(d.z)-(_current==(int)i?.069f:0);
            _rank.push_back({(int)i,p,rating,dist});
        }
        std::sort(_rank.begin(),_rank.end(),[](auto a,auto b){return a.cost<b.cost;});
        int n=0;NSPoint occupied[3]={};
        _current=-1;
        for(const auto& item:_rank) {
            auto& node=_nodes[item.node];
            if(n&&gap(occupied[0],item.screen)<102.)continue;
            if(n>1&&gap(occupied[1],item.screen)<42.)continue;
            if(n&&NSPointInRect(item.screen,NSInsetRect(_label.frame,-15.,-15.)))continue;
            if(![self clear:node eye:eye now:now])continue;
            if(!n) {
                _focus=_catalogue[node.slot];_current=item.node;point=item.screen;target=node.world;
            } else {
                UCL3Marker *small=n==1?_second:_third;
                NSPoint pt=item.screen;
                small.frame=NSMakeRect(round(pt.x)-9.,round(pt.y)-9.,18.,18.);
                small.hidden=NO;
            }
            occupied[n++]=item.screen;
            if(n==3)break;
        }
        if(n<2)_second.hidden=YES;
        if(n<3)_third.hidden=YES;
        caption(n?@"I 地点    ↩ 锁定方向    ⌘↩ 前往":@"I 地点已开    转动视角或按 G 搜索");
        if(!_focus){_label.hidden=YES;return;}
    }
    auto d=target-eye;
    double range=simd_length(d);
    NSString *level=std::abs(d.z)<1.35f ? @"": [NSString stringWithFormat:@"   %@ %.1f m",d.z>0?@"↑":@"↓",std::abs(d.z)];
    NSString *rangeLabel=range<10.?[NSString stringWithFormat:@"%.1f m",range]:distanceText(range);
    NSString *role=_focus[@"kind"]?:@"机位";
    if([role isEqual:@"室内选区"])role=@"室内";
    if(hidden)role=@"有遮挡";
    else if(rear)role=arrow.x>.08?@"右转":(arrow.x<-.08?@"左转":@"回头");
    else if(!_check||range>=82.)role=@"方位";
    NSString *note=arrived?@"已到所选位置":[NSString stringWithFormat:@"%@  ·  直线 %@%@",role,rangeLabel,level];
    NSString *subject=_focus[@"zh"];
    if(subject.length){
        if(subject.length>10 || level.length) {
            for(NSString *part in [subject componentsSeparatedByString:@" · "]) {
                if([part rangeOfCharacterFromSet:NSCharacterSet.letterCharacterSet].location==NSNotFound)continue;
                if([part canBeConvertedToEncoding:NSASCIIStringEncoding])continue;
                subject=part;break;
            }
        }
        if(subject.length<=(level.length?6:11))
            note=[note stringByAppendingFormat:@"   ·   %@",subject];
    }
    [self layoutLabel:_focus point:point direction:arrow key:note fixed:_fixed!=nil arrive:arrived edge:edge];
    if(!_second.hidden&&NSIntersectsRect(_second.frame,_label.frame))_second.hidden=YES;
    if(!_third.hidden&&NSIntersectsRect(_third.frame,_label.frame))_third.hidden=YES;
}
@end

@implementation UCLGuide {
    std::shared_ptr<ucl_g3::Plan> _plan;
    BOOL _visible,_loaded,_hud,_nearby,_suppress,_east;
    double _x,_y,_z,_lastDraw,_lastCaption;
    NSInteger _route;
    NSString *_name;
    UCLGuideJump _jump;
    UCL3Panel *_panel;
    UCL3Map *_map,*_mini;
    UCL3Readout *_readout;
    UCL3Compass *_compass;
    NSButton *_point;
    BOOL _headsUp,_poseReady;
    simd_float4x4 _projection;
    UCL3Section *_profile;
    NSSearchField *_query;
    NSSegmentedControl *_tabs;
    NSPopUpButton *_categories;
    NSScrollView *_scroll;
    NSTableView *_table;
    NSButton *_near,*_close,*_primary,*_entry,*_play,*_pathInfo;
    NSButton *_plus,*_minus,*_fit,*_locate,*_home;
    NSTextField *_brand,*_campus,*_live,*_title,*_detail,*_hint,*_elapsed,*_empty;
    NSSlider *_timeline;
    NSArray<NSDictionary *> *_rows,*_results;
    NSArray<NSString *> *_areas;
    NSInteger _pickerSection,_walkFilter;
    std::map<NSInteger,ucl_g3::Link> _links;
    NSDictionary<NSNumber *,NSDictionary *> *_walks;
    NSDictionary *_selection;
    id _monitor;
}
- (BOOL)isFlipped {return YES;}
- (BOOL)visible {return _visible;}

- (void)setVisibilityCheck:(UCLGuideVisibilityCheck)check { _compass.check=check; }
- (void)updateViewProjection:(simd_float4x4)vp {
    _projection=vp;
    if(!_poseReady){
        _poseReady=YES;
        if(_visible){[self syncButton];self.needsLayout=YES;}
    }
    if(_compass.hidden && !_visible) [self syncPins];
    if(!_compass.hidden)[_compass position:simd_make_float3(_x,_y,_z) matrix:_projection];
}
- (void)syncPins {
    BOOL show=_loaded&&_headsUp&&_poseReady&&_hud&&!_visible;
    if(_compass.hidden==show)_compass.hidden=!show;
    NSDictionary *destination=show?_compass.fixed:nil;
    if(_mini.destination!=destination){_mini.destination=destination;_mini.needsDisplay=YES;}
}
- (void)track:(NSDictionary *)target {
    _compass.fixed=target;_headsUp=target!=nil;
    if(_visible)[self dismiss];
    [self syncPins];
    if(!_compass.hidden)[_compass position:simd_make_float3(_x,_y,_z) matrix:_projection];
}
- (void)pointAction:(id)sender {
    if(!_visible||!_selection||!_poseReady)return;
    NSMutableDictionary *place=[_selection mutableCopy];
    NSInteger sec=[_selection[@"section"]integerValue],key=[_selection[@"key"]integerValue];
    if(sec==1){
        auto path=_plan->trace(key);
        if(!path||path->stations.empty())return;
        double t=_map.fraction;
        NSPoint q=path->at(t);
        // The orientation is orthonormal and self-inverse.
        NSPoint at=_plan->rot.plan(q.x,q.y);
        place[@"at"]=@[@(at.x),@(at.y),@(path->height(t))];
        place[@"kind"]=@"步道";
        place[@"action"]=@[@2,@(key),@(llround(t*([place[@"frames"]integerValue]-1)))];
    }
    if(sec==2) {place[@"action"]=@[@0,@(key),@0];place[@"kind"]=@"机位";}
    if(![place[@"action"]isKindOfClass:NSArray.class])return;
    [self track:[place[@"action"]isEqual:_compass.fixed[@"action"]]?nil:place];
}
- (void)syncButton {
    BOOL canPin=_poseReady&&_selection&&_hud&&![_selection[@"kind"]isEqual:@"远景"];
    _point.hidden=!canPin;
    if(canPin){
        NSInteger sec=[_selection[@"section"]integerValue];
        NSArray *act=_compass.fixed[@"action"];
        BOOL same=sec==0?[_selection[@"action"]isEqual:act]:
            (sec==1?([act[0]integerValue]==2&&[_selection[@"key"]isEqual:act[1]]&&
                [act[2]integerValue]==llround(_map.fraction*([_selection[@"frames"]integerValue]-1))):
            ([act[0]integerValue]==0 && [_selection[@"key"]isEqual:act[1]]));
        _point.title=same?@"取消指路":@"指路  ⌘L";
    }
}

- (BOOL)acceptsFirstResponder {return _visible;}
- (NSView *)hitTest:(NSPoint)p {
    if (!_loaded) return nil;
    NSView *v=[super hitTest:p];
    return (!_visible && v==self)?nil:v;
}
- (void)mouseDown:(NSEvent *)e { if (_visible)[self dismiss]; }
- (void)drawRect:(NSRect)dirty {
    if (_visible) { [ucl_g3::color(0x04111a,.61) setFill];NSRectFill(dirty); }
}
- (NSButton *)button:(NSString *)text action:(SEL)action {
    NSButton *b=[NSButton buttonWithTitle:text target:self action:action];
    b.bezelStyle=NSBezelStyleRounded; b.font=[NSFont systemFontOfSize:13 weight:NSFontWeightMedium];
    [_panel addSubview:b]; return b;
}
- (NSButton *)tool:(NSString *)symbol title:(NSString *)hint action:(SEL)action {
    NSButton *b=[NSButton buttonWithImage:ucl_g3::symbol(symbol,hint) target:self action:action];
    b.toolTip=hint; b.accessibilityLabel=hint; b.bezelStyle=NSBezelStyleCircular;
    if(action==@selector(mapTool:))b.bordered=NO;
    b.bezelColor=ucl_g3::color(0x21353e); b.contentTintColor=ucl_g3::color(0xf4f8f7);
    [_panel addSubview:b]; return b;
}
- (instancetype)initWithFrame:(NSRect)rect {
    if(!(self=[super initWithFrame:rect]))return nil;
    using namespace ucl_g3;
    self.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    self.appearance=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
    self.wantsLayer=YES; self.layer.backgroundColor=NSColor.clearColor.CGColor;
    _route=-1;
    _compass=[[UCL3Compass alloc]initWithFrame:self.bounds];
    _compass.hidden=YES;_compass.wantsLayer=YES;[self addSubview:_compass];
    _mini=[UCL3Map new]; _mini.small=YES; _mini.hidden=YES; _mini.wantsLayer=YES;
    _mini.toolTip=@"校园导览  G  ·  地点标记  I\n金色虚线为直线方向，浅绿线为目标关联步道。\n地图数据 © OpenStreetMap contributors, ODbL 1.0";
    [self addSubview:_mini];
    _readout=[UCL3Readout new];_readout.hidden=YES;_readout.wantsLayer=YES;[self addSubview:_readout];
    _panel=[UCL3Panel new]; _panel.hidden=YES; _panel.wantsLayer=YES; [self addSubview:_panel];
    _map=[UCL3Map new]; _map.wantsLayer=YES; [_panel addSubview:_map];
    _map.toolTip=@"真北朝上。点击地点名称选择，拖动平移，滚轮或捏合缩放。\n蓝点是当前位置，橙色是所选机位或路线。地图仅用于三维场景。\n© OpenStreetMap contributors · https://www.openstreetmap.org/copyright";
    _brand=label(13,color(0x8ee7d4),NSFontWeightBold); _brand.stringValue=@"UCL";
    _campus=label(22,color(0xfaf7ec),NSFontWeightSemibold);
    _live=label(13,color(0xabdddf),NSFontWeightMedium); _live.alignment=NSTextAlignmentRight;
    _title=label(21,color(0xfaf7ec),NSFontWeightSemibold);
    _detail=label(13,color(0xbdcfd5),NSFontWeightRegular);
    _empty=label(13,color(0xbae0da)); _empty.alignment=NSTextAlignmentCenter;
    _hint=label(11.5,color(0xb4cbd0),NSFontWeightMedium);
    _elapsed=label(12,color(0xf1ca95),NSFontWeightMedium);
    _elapsed.font=[NSFont monospacedDigitSystemFontOfSize:12 weight:NSFontWeightMedium];
    _elapsed.alignment=NSTextAlignmentRight;
    for(NSView *v in @[_brand,_campus,_live,_title,_detail,_empty,_hint,_elapsed]) [_panel addSubview:v];
    _close=[self tool:@"xmark" title:@"关闭导览  Esc" action:@selector(closeAction:)];
    _plus=[self tool:@"plus" title:@"放大" action:@selector(mapTool:)];
    _minus=[self tool:@"minus" title:@"缩小" action:@selector(mapTool:)];
    _fit=[self tool:@"scope" title:@"所选地点或路线" action:@selector(mapTool:)];
    _locate=[self tool:@"location.fill" title:@"我的位置" action:@selector(mapTool:)];
    _home=[self tool:@"map" title:@"校园全图" action:@selector(mapTool:)];

    _query=[NSSearchField new]; _query.delegate=self; _query.controlSize=NSControlSizeRegular;
    _query.font=[NSFont systemFontOfSize:14]; _query.sendsSearchStringImmediately=YES;
    _query.target=self; _query.action=@selector(searchFieldAction:);
    _query.accessibilityLabel=@"搜索校园地点、路线和机位";
    [_panel addSubview:_query];
    _tabs=[NSSegmentedControl segmentedControlWithLabels:@[@"地点",@"路线",@"机位"]
        trackingMode:NSSegmentSwitchTrackingSelectOne target:self action:@selector(tabChanged:)];
    _tabs.selectedSegment=0; _tabs.segmentStyle=NSSegmentStyleRounded;
    _tabs.accessibilityLabel=@"地点、路线或机位";
    _tabs.toolTip=@"⌘1 地点    ⌘2 路线    ⌘3 机位";
    [_panel addSubview:_tabs];
    _categories=[[NSPopUpButton alloc]initWithFrame:NSZeroRect pullsDown:NO];
    _categories.target=self; _categories.action=@selector(filterChanged:); _categories.accessibilityLabel=@"地点类别";
    [_panel addSubview:_categories];
    _near=[self button:@"附近优先" action:@selector(nearChanged:)];
    _near.toolTip=@"按模型中的位置和楼层差排序。显示的米数是水平直线距离。";
    _near.accessibilityLabel=@"按附近优先排序";
    _scroll=[NSScrollView new]; _scroll.drawsBackground=NO; _scroll.borderType=NSNoBorder;
    _scroll.hasVerticalScroller=YES; _scroll.autohidesScrollers=YES; _scroll.scrollerStyle=NSScrollerStyleOverlay;
    _table=[NSTableView new]; _table.dataSource=self; _table.delegate=self;
    _table.style=NSTableViewStylePlain; _table.backgroundColor=NSColor.clearColor;
    _table.headerView=nil; _table.intercellSpacing=NSZeroSize; _table.rowHeight=53;
    _table.allowsColumnReordering=NO; _table.allowsColumnResizing=NO;
    _table.allowsMultipleSelection=NO; _table.selectionHighlightStyle=NSTableViewSelectionHighlightStyleRegular;
    _table.focusRingType=NSFocusRingTypeNone; _table.target=self; _table.doubleAction=@selector(primaryAction:);
    _table.columnAutoresizingStyle=NSTableViewUniformColumnAutoresizingStyle;
    NSTableColumn *col=[[NSTableColumn alloc]initWithIdentifier:@"place"];
    col.minWidth=90; col.resizingMask=NSTableColumnAutoresizingMask; [_table addTableColumn:col];
    _scroll.documentView=_table; [_panel addSubview:_scroll];

    _point=[self button:@"指路  ⌘L" action:@selector(pointAction:)];
    _point.bezelColor=color(0x314652);_point.hidden=YES;
    _point.toolTip=@"关闭地图并锁定所选方向。提示为直线方位，未规划穿行路径。  ⌘L";
    _point.accessibilityLabel=@"在漫游中指向所选位置";
    _primary=[self button:@"前往" action:@selector(primaryAction:)];
    _primary.bezelColor=color(0x257368);_primary.toolTip=@"前往所选机位  ↩";
    _entry=[self button:@"到起点" action:@selector(doorAction:)];
    _entry.toolTip=@"定位到入口或步行起点  ⌘↩";
    _play=[self button:@"播放路线" action:@selector(playAction:)];
    _play.toolTip=@"从所选位置向前跟随步行路线  ⌥↩";
    _pathInfo=[self button:@"" action:@selector(revealRoute:)];
    _pathInfo.bordered=NO;_pathInfo.alignment=NSTextAlignmentLeft;
    _pathInfo.cell.lineBreakMode=NSLineBreakByTruncatingTail;
    _pathInfo.contentTintColor=color(0xf3c992);
    _timeline=[NSSlider sliderWithValue:0 minValue:0 maxValue:1 target:self action:@selector(slid:)];
    _timeline.continuous=YES; _timeline.accessibilityLabel=@"预览路线位置";
    _timeline.toolTip=@"拖动或点按地图上的路线，选择要前往的位置";
    [_panel addSubview:_timeline];
    _profile=[UCL3Section new];_profile.accessibilityRole=NSAccessibilityImageRole;
    _profile.toolTip=@"沿步行路线的相机高度变化。横轴为累计路程，纵轴按各路线单独缩放。";
    [_panel addSubview:_profile];

    __weak UCLGuide *weakSelf=self;
    _mini.inspect=^(NSDictionary * _unused){(void)_unused;[weakSelf toggle];};
    _map.inspect=^(NSDictionary *r){[weakSelf reveal:r];};
    _map.scrub=^(double t){[weakSelf setStation:t];};
    self.needsLayout=YES; return self;
}
- (BOOL)loadURL:(NSURL *)url jump:(UCLGuideJump)jump {
    if(!url.isFileURL || !jump)return NO;
    NSData *bytes=[NSData dataWithContentsOfURL:url];
    if(!bytes)return NO;
    NSDictionary *data=[NSJSONSerialization JSONObjectWithData:bytes options:0 error:nil];
    if (![data isKindOfClass:NSDictionary.class] || ![data[@"schema"] isEqual:@3] ||
         ![data[@"places"] isKindOfClass:NSArray.class] || ![data[@"places"] count] ||
         ![data[@"walks"] isKindOfClass:NSArray.class] || ![data[@"views"] isKindOfClass:NSArray.class] ||
         ![data[@"layers"] isKindOfClass:NSDictionary.class])return NO;
    auto plan=std::make_shared<ucl_g3::Plan>();
    NSMutableArray *rows=[NSMutableArray array],*places=[NSMutableArray array];
    NSMutableDictionary *walks=[NSMutableDictionary dictionary];
    @try {
        plan->read(data);
        NSInteger section=0;
        for (NSString *key in @[@"places",@"walks",@"views"]) {
            for (NSDictionary *source in data[key]) {
                if (![source[@"at"] isKindOfClass:NSArray.class] || [source[@"at"] count]!=3 ||
                    ![source[@"key"] isKindOfClass:NSNumber.class] || ![source[@"title"] isKindOfClass:NSString.class]) return NO;
                NSDictionary *row=ucl_g3::indexed(source,section,rows.count);
                [rows addObject:row];
                if (section==0) [places addObject:row];
                if (section==1) walks[row[@"key"]]=row;
            }
            section++;
        }
    } @catch (NSException *ex) { return NO; }
    if(_visible)[self dismiss];
    _jump=[jump copy];_plan=plan;_rows=rows;_walks=walks;
    _name=[data[@"label"] copy];_east=[data[@"campus"] isEqual:@"east"];
    _campus.stringValue=[NSString stringWithFormat:@"%@   ·   校园导览",_east?@"East":_name];
    _query.placeholderAttributedString=[[NSAttributedString alloc] initWithString:
        (walks[@3001]||walks[@3201])?@"地点、房间、联程或编号":(_east?@"地点、OPS、图书馆或编号":@"地点、SC、JBR、食堂或编号")
        attributes:@{NSForegroundColorAttributeName:ucl_g3::color(0xb9cacd),NSFontAttributeName:_query.font}];
    _query.stringValue=@""; _tabs.selectedSegment=0;
    _areas=[data[@"categories"] copy];_pickerSection=-1;_walkFilter=0;_links.clear();
    [_map attach:plan]; [_mini attach:plan];
    NSArray *sorted=[places sortedArrayUsingComparator:^NSComparisonResult(NSDictionary *a,NSDictionary *b) {
        return [(a[@"priority"]?:@1000) compare:(b[@"priority"]?:@1000)];
    }];
    _map.places=sorted; _mini.places=sorted;
    [_compass load:sorted];_headsUp=NO;_poseReady=NO;_mini.destination=nil;_compass.hidden=YES;
    _selection=nil;_map.chosen=nil;_loaded=YES; _lastDraw=0; _lastCaption=0;
    _readout.hidden=_mini.hidden=!_hud;
    self.needsLayout=YES;return YES;
}
- (void)layout {
    [super layout]; if(!_panel)return;
    const CGFloat W=NSWidth(self.bounds),H=NSHeight(self.bounds);
    BOOL tight=H<565 || W<830;
    CGFloat pad=tight?9:(W>=1050&&H>=660?26:16);
    CGFloat w=std::min(1260.,W-2*pad),h=std::min(800.,H-2*pad);
    if(w<490 || h<300)return;
    _panel.frame=NSMakeRect(round((W-w)*.5),round((H-h)*.5),w,h);
    CGFloat left=round(std::clamp(.33*w,226.,391.));
    CGFloat head=tight?44:61,margin=tight?11:18;
    _panel.divider=left; _panel.header=head; _panel.needsDisplay=YES;
    _mini.frame=NSMakeRect(18,H-56-(tight?110:144),tight?174:222,tight?110:144);
    _readout.frame=NSMakeRect(NSMaxX(_mini.frame)+8,H-56-44,246,44);

    _brand.frame=NSMakeRect(margin+3,round(head/2)-8,40,17);
    _campus.frame=NSMakeRect(margin+43,round(head/2)-15,297,30);
    _campus.font=[NSFont systemFontOfSize:tight?18:22 weight:NSFontWeightSemibold];
    _live.frame=NSMakeRect(314,round(head/2)-9,w-386,19);
    _close.frame=NSMakeRect(w-margin-30,round(head/2)-15,30,30);
    const CGFloat bar=left-2*margin;
    _query.frame=NSMakeRect(margin,head+margin,bar,26);
    _tabs.frame=NSMakeRect(margin-2,head+margin+34,bar+4,25);
    for (NSInteger i=0;i<3;i++)[_tabs setWidth:std::floor((bar-7)/3) forSegment:i];
    _categories.frame=NSMakeRect(margin-3,head+margin+66,bar-91,25);
    _near.frame=NSMakeRect(left-margin-88,head+margin+65,94,27);
    CGFloat sy=head+margin+100;
    _empty.frame=NSMakeRect(margin,sy+16,bar,23);
    _scroll.frame=NSMakeRect(margin-5,sy,bar+10,h-sy-margin+4);
    _table.tableColumns.firstObject.width=_scroll.contentSize.width;
    _table.rowHeight=tight?46:54;

    CGFloat px=left+margin, ww=w-px-margin;
    CGFloat base=h-(tight?129:176);
    _map.frame=NSMakeRect(px,head+margin,ww,base-head-margin);
    NSArray *tools=@[_locate,_home,_fit,_plus,_minus];
    CGFloat step=NSHeight(_map.frame)<194?29:34;
    for(NSInteger i=0;i<5;i++){
        NSButton *b=tools[i]; b.frame=NSMakeRect(w-margin-42,head+margin+9+i*step,30,30);
    }
    CGFloat tx=px+3,tw=ww-6;
    _point.frame=NSMakeRect(tx+tw-87.,base+(tight?4.:11.),92.,31.);
    _title.frame=NSMakeRect(tx,base+(tight?7:14),tw-(_point.hidden?0.:94.),27);
    _title.font=[NSFont systemFontOfSize:tight?18:21 weight:NSFontWeightSemibold];
    _detail.frame=NSMakeRect(tx,base+(tight?34:45),tw,20);
    _detail.font=[NSFont systemFontOfSize:tight?12:13];
    CGFloat lineY=base+(tight?58:73);
    _pathInfo.frame=NSMakeRect(tx,lineY,tw,22);
    _timeline.frame=NSMakeRect(tx,lineY,tw-113,22);
    _elapsed.frame=NSMakeRect(tx+tw-108,lineY+2,108,18);
    CGFloat y=h-(tight?42:70);
    CGFloat bw=std::floor(std::min(150.,(tw-10)/3));
    _primary.frame=NSMakeRect(tx-5,y,bw+8,32);
    _entry.frame=NSMakeRect(tx+bw+3,y,bw+8,32);
    _play.frame=NSMakeRect(tx+(_entry.hidden?1:2)*(bw+8)-5,y,bw+8,32);
    CGFloat profileWidth=tw-2*(bw+8)-19;
    _profile.frame=NSMakeRect(tx+tw-profileWidth,y,std::max(1.,profileWidth),32);
    _profile.hidden=_timeline.hidden || profileWidth<164;
    _hint.hidden=tight; _hint.frame=NSMakeRect(tx,h-30,tw,18);
    _hint.stringValue=ww>600 ? @"↑ ↓ 选取     ↩ 前往     ⌘↩ 入口     ⌥↩ 播放     ⌘4 附近路线     ⌘F 搜索     Esc 关闭"
       : @"↑ ↓ 选取     ↩ 前往     ⌘F 搜索     Esc 关闭";
}
- (void)mapTool:(id)sender {
    if(sender==_locate) [_map locate];
    if(sender==_fit) [_map fit];
    if(sender==_home) [_map home];
    if(sender==_plus || sender==_minus) [_map zoom:sender==_plus?1.6:.625];
}
- (void)closeAction:(id)sender { [self dismiss]; }
- (void)dealloc { if(_monitor) [NSEvent removeMonitor:_monitor]; }
- (void)viewWillMoveToWindow:(NSWindow *)win {
    if (!win && _visible)[self dismiss];
    [super viewWillMoveToWindow:win];
}
- (BOOL)dismiss {
    if(!_visible)return NO;
    if(_monitor){[NSEvent removeMonitor:_monitor];_monitor=nil;}
    _visible=NO;_panel.hidden=YES;_readout.hidden=_mini.hidden=!_hud;
    [self syncPins];_mini.needsDisplay=YES; [self.window makeFirstResponder:self.superview];
    self.needsDisplay=YES; return YES;
}
- (BOOL)toggle {
    if(!_loaded)return NO;
    if(_visible)return [self dismiss];
    _visible=YES; _panel.hidden=NO; _readout.hidden=_mini.hidden=YES; [self syncPins];self.needsDisplay=YES;
    self.needsLayout=YES;[self layoutSubtreeIfNeeded];
    NSDictionary *anchor=_headsUp?_compass.fixed:nil;
    if(anchor){
        NSInteger sec=[anchor[@"section"]integerValue];
        NSUInteger slot=[anchor[@"order"]unsignedIntegerValue];
        _query.stringValue=@"";_tabs.selectedSegment=sec;
        [_categories selectItemAtIndex:0];
        [self rebuildSelecting:slot<_rows.count?_rows[slot]:nil];
        if(sec==1)[self setStation:[anchor[@"action"][2]doubleValue]/std::max(1.,[anchor[@"frames"]doubleValue]-1.)];
    } else [self rebuildSelecting:_selection];
    [self.window makeFirstResponder:_query]; [_query selectText:nil];
    __weak UCLGuide *weakSelf=self;
    _monitor=[NSEvent addLocalMonitorForEventsMatchingMask:NSEventMaskKeyDown handler:^NSEvent *(NSEvent *key){
        UCLGuide *g=weakSelf;
        if(!g || !g.visible || key.window!=g.window) return key;
        return [g handleKeyEvent:key]?nil:key;
    }];
    return YES;
}
- (void)search:(NSString *)query {
    if(!_loaded)return;
    if(!_visible)[self toggle];
    _query.stringValue=query?:@""; _tabs.selectedSegment=0; [_categories selectItemAtIndex:0];
    [self rebuildSelecting:nil]; [_query selectText:nil];
}

- (void)updateX:(double)x y:(double)y z:(double)z dx:(double)dx dy:(double)dy
          route:(NSInteger)key hud:(BOOL)hud {
    if(!_loaded)return;
    _x=x;_y=y;_z=z;
    BOOL hudChange=_hud!=hud;_hud=hud;[self syncPins];
    if(_visible&&hudChange){[self syncButton];self.needsLayout=YES;}
    BOOL changed=key!=_route;
    _route=key;
    if(_mini.hidden!=(!_hud||_visible)) { _readout.hidden=_mini.hidden=!_hud||_visible;changed=YES; }
    if(!_hud && !_visible && !changed) {
        _map.here=_plan->rot.plan(x,y);_map.heading=_plan->rot.plan(dx,dy);_map.altitude=z;return;
    }
    double now=[NSProcessInfo processInfo].systemUptime;
    if(!changed && now-_lastDraw<.095)return;
    _lastDraw=now;
    NSPoint p=_plan->rot.plan(x,y),dir=_plan->rot.plan(dx,dy);
    if (changed || now-_lastCaption>.60) {
        _lastCaption=now;
        NSDictionary *near=nil; double best=65;
        for (NSDictionary *r in _map.places) {
            if ([r[@"kind"] isEqualToString:@"远景"]) continue;
            double d=ucl_g3::distance(r[@"at"],x,y,z,true);
            if(d<best){near=r;best=d;}
        }
        NSString *location=near?near[@"title"]:_name;
        NSString *live=near?[NSString stringWithFormat:@"蓝点附近   ·   %@",location]:@"蓝点   ·   当前位置";
        if(![_live.stringValue isEqualToString:live]) _live.stringValue=live;
        NSDictionary *walk=_walks[@(key)];
        NSString *caption=walk?[NSString stringWithFormat:@"%@   ·   %@",walk[@"key"],walk[@"title"]]:location;
        if(![_mini.caption isEqualToString:caption]) { _mini.caption=caption; changed=YES; }
    }
    if (changed || !_readout.position || ucl_g3::gap(p,_map.here)>.004 || ucl_g3::gap(dir,_map.heading)>.0008 || std::abs(_map.altitude-z)>.004) {
        _map.here=_mini.here=p; _map.heading=_mini.heading=dir;
        _map.altitude=_mini.altitude=z; _map.active=_mini.active=key;
        double d=std::hypot(dx,dy);
        _readout.position=[NSString stringWithFormat:@"X %+.2f  Y %+.2f  Z %+.2f m",x,y,z];
        double bearing=std::fmod(std::round((std::atan2(dir.x,-dir.y)*180/M_PI+360.)*10.)/10.,360.);
        _readout.direction=d>.0001?[NSString stringWithFormat:@"N %05.1f°  ·  XY (%+.2f, %+.2f)",bearing,dx/d,dy/d]:@"N   —     ·  XY (  —  ,   —  )";
        _readout.needsDisplay=YES;
        (_visible?_map:_mini).needsDisplay=YES;
    }
}
- (void)connections {
    _links.clear();
    NSPoint p=_plan->rot.plan(_x,_y);
    for(const auto &entry:_plan->tracks) {
        double d=0; auto &path=entry.second;
        double s=path.nearest(p,_z,true,&d);
        _links[entry.first]={d,s,(1-path.position(s))*path.length()};
    }
}
- (void)picker:(NSInteger)section {
    if(section==_pickerSection)return;
    _pickerSection=section; _walkFilter=0;
    [_categories removeAllItems];
    if(section==0) {
        [_categories addItemWithTitle:@"全部类别"];
        [_categories addItemsWithTitles:_areas];
    } else if(section==1) {
        [_categories addItemsWithTitles:@[@"全部路线",@"衔接点",@"20 m 内"]];
    } else [_categories addItemWithTitle:@"全部机位"];
    _categories.enabled=section!=2;
    _categories.toolTip=section==1?@"衔接点是与当前眼位相差不超过 16 厘米的路线位置。20 m 内按三维直线距离筛选，切换时会跳到所选路线。":@"选择要看的地点类别";
    _categories.accessibilityLabel=section==1?@"路线距离":@"地点类别";
}
- (void)showLinks {
    if(!_visible)[self toggle];
    _tabs.selectedSegment=1;_query.stringValue=@"";
    [self picker:1];[self connections];
    NSInteger index=0;
    for(auto &pair:_links) {
        auto &link=pair.second;
        if(link.overlaps() && pair.first!=_route) { index=1;break; }
        if(link.error<=20 && link.left>=.75) index=2;
    }
    [_categories selectItemAtIndex:index];
    if(!index && !_nearby)[self nearChanged:nil];
    else [self rebuildSelecting:nil];
    [self.window makeFirstResponder:_query];[_query selectText:nil];
}
- (void)tabChanged:(id)sender {
    [_categories selectItemAtIndex:0]; [self rebuildSelecting:nil];
}
- (void)filterChanged:(id)sender { [self rebuildSelecting:nil]; }
- (void)nearChanged:(id)sender {
    _nearby=!_nearby;
    _near.title=_nearby?@"✓  附近优先":@"附近优先";
    _near.bezelColor=_nearby?ucl_g3::color(0x257368):nil;
    [self rebuildSelecting:nil];
}
- (void)controlTextDidChange:(NSNotification *)note {
    if(note.object==_query) [self rebuildSelecting:nil];
}
- (void)searchFieldAction:(id)sender {
    // AppKit sends this on the clear button too. Return is handled separately
    // so editing or cancelling a search never triggers an accidental jump.
    if(!_query.stringValue.length)[self rebuildSelecting:nil];
}
- (void)rebuildSelecting:(NSDictionary *)wanted {
    using namespace ucl_g3;
    NSInteger section=_tabs.selectedSegment;
    [self picker:section];
    _walkFilter=section==1?_categories.indexOfSelectedItem:0;
    if(section==1)[self connections];
    NSString *filter=(section==0 && _categories.indexOfSelectedItem>0)?_categories.titleOfSelectedItem:nil;
    NSString *typed=_query.stringValue;
    if([typed rangeOfCharacterFromSet:[NSCharacterSet characterSetWithRange:NSMakeRange(0x3400,0x6c00)]].location!=NSNotFound)
        typed=[typed stringByApplyingTransform:@"Traditional-Simplified" reverse:NO]?:typed;
    NSString *q=clean(typed);
    for(NSString *prefix in @[@"university college london ",@"ucl "]) {
        if([q hasPrefix:prefix]&&q.length>prefix.length){
            q=[q substringFromIndex:prefix.length];break;
        }
    }
    NSString *flat=compact(q);
    for(NSString *prefix in @[@"cam",@"camera",@"机位",@"路线",@"route",@""]) {
        if(![flat hasPrefix:prefix] || flat.length<=prefix.length)continue;
        NSString *digits=[flat substringFromIndex:prefix.length];
        if([digits rangeOfCharacterFromSet:NSCharacterSet.decimalDigitCharacterSet.invertedSet].location!=NSNotFound) continue;
        NSString *normal=prefix.length?@"cam":@"";
        flat=[NSString stringWithFormat:@"%@%ld",normal,(long)digits.integerValue]; break;
    }
    NSArray *terms=[q componentsSeparatedByString:@" "];
    struct Hit { NSInteger num,rank;double metres; };
    std::vector<Hit> hits;
    NSInteger counts[3]={};
    // The default search also surfaces matching original camera titles and walks.
    for (NSDictionary *r in _rows) {
        NSInteger target=[r[@"section"] integerValue];
        if(target!=section && !(section==0 && q.length && !filter))continue;
        if(filter && ![filter isEqual:r[@"cat"]])continue;
        NSInteger quality=score(r,q,flat,terms); if(quality<0)continue;
        if(section==0 && q.length && target && quality!=1001)quality-=target==1?185:205;
        double d=_nearby?distance(r[@"at"],_x,_y,_z,true):0;
        if (_walkFilter) {
            NSInteger k=[r[@"key"]integerValue];
            auto &link=_links.at(k);
            if (link.left<.75 || (_walkFilter==1 ? !link.overlaps() : link.error>20))continue;
            d=link.error+(k==_route?30.:0.);
            if(_nearby) d+=.0001*distance(r[@"at"],_x,_y,_z,true);
        }
        hits.push_back({[r[@"order"] integerValue],quality,d}); counts[target]++;
    }
    std::sort(hits.begin(),hits.end(),[](auto a,auto b) {
        if(a.rank!=b.rank)return a.rank>b.rank;
        if(a.metres!=b.metres)return a.metres<b.metres;
        return a.num<b.num;
    });
    NSMutableArray *rows=[NSMutableArray arrayWithCapacity:hits.size()];
    for (auto &h:hits) [rows addObject:_rows[h.num]];
    _results=rows;
    NSArray *labels=@[@"地点",@"路线",@"机位"];
    for(NSInteger i=0;i<3;i++) {
        NSString *l=(i==section)?[NSString stringWithFormat:@"%@ %ld",labels[i],(long)counts[i]]:labels[i];
        if(i==0 && section==0 && q.length && !filter)l=[NSString stringWithFormat:@"结果 %lu",(unsigned long)rows.count];
        [_tabs setLabel:l forSegment:i];
    }
    _table.accessibilityLabel=[NSString stringWithFormat:@"共 %lu 条结果",(unsigned long)rows.count];
    _empty.hidden=rows.count!=0; _empty.stringValue=_walkFilter?@"这里没有匹配的步道":@"没有匹配项，请换个关键词";
    _scroll.hidden=!rows.count; _suppress=YES; [_table reloadData];
    NSUInteger idx=wanted?[rows indexOfObjectIdenticalTo:wanted]:NSNotFound;
    if (idx==NSNotFound)idx=0;
    if (rows.count) {
        [_table selectRowIndexes:[NSIndexSet indexSetWithIndex:idx] byExtendingSelection:NO];
        [_table scrollRowToVisible:idx];
    }
    _suppress=NO; [self show:rows.count?rows[idx]:nil];
}
- (NSInteger)numberOfRowsInTableView:(NSTableView *)tableView { return _results.count; }
- (NSTableRowView *)tableView:(NSTableView *)table rowViewForRow:(NSInteger)index {
    UCL3Row *r=[table makeViewWithIdentifier:@"g3row" owner:self];
    if(!r){r=[UCL3Row new];r.identifier=@"g3row";}
    return r;
}
- (NSView *)tableView:(NSTableView *)table viewForTableColumn:(NSTableColumn *)col row:(NSInteger)index {
    using namespace ucl_g3;
    UCL3Cell *cell=[table makeViewWithIdentifier:@"g3place" owner:self];
    if(!cell){ cell=[[UCL3Cell alloc]initWithFrame:NSMakeRect(0,0,col.width,table.rowHeight)];cell.identifier=@"g3place"; }
    NSDictionary *r=_results[index];
    NSString *glyph,*line;
    NSInteger sec=[r[@"section"] integerValue];
    if(sec==1){
        glyph=@"figure.walk";line=[NSString stringWithFormat:@"路线 %@   ·   %@   ·   %@",
            r[@"key"],clockTime([r[@"frames"]integerValue]-1),distanceText([r[@"length"]doubleValue])];
    } else if(sec==2){
        glyph=@"camera";line=[NSString stringWithFormat:@"机位 %@   ·   高度 %.1f m",r[@"key"],[r[@"at"][2]doubleValue]];
    } else {
        NSDictionary *icons=@{@"校园":@"building.columns",@"文化":@"theatermasks",@"教学":@"graduationcap",
                  @"生活":@"house",@"餐饮":@"cup.and.saucer",@"图书馆":@"book",@"街区":@"map"};
        glyph=icons[r[@"cat"]]?:@"mappin";
        NSString *status=r[@"kind"];
        if([status isEqualToString:@"室内选区"])status=@"室内";
        line=[NSString stringWithFormat:@"%@   ·   %@",status,r[@"zh"]];
    }
    cell.icon.image=symbol(glyph,r[@"cat"]?:@"");
    cell.icon.contentTintColor=sec==1?color(0xf3c88b):([r[@"kind"] isEqual:@"仅外观"]?color(0xc6c0b5):color(0x9ad9cf));
    cell.headline.stringValue=r[@"title"];cell.subtitle.stringValue=line;
    cell.metres.stringValue=distanceText(distance(r[@"at"],_x,_y,_z,false));
    if (_walkFilter && sec==1) {
        auto &link=_links.at([r[@"key"]integerValue]);
        cell.metres.stringValue=link.overlaps()?@"可衔接":[NSString stringWithFormat:@"%.1f m",link.error];
    }
    cell.toolTip=[NSString stringWithFormat:@"%@\n%@  ·  直线 %@",r[@"title"],line,cell.metres.stringValue];
    cell.accessibilityLabel=cell.toolTip;
    return cell;
}
- (void)tableViewSelectionDidChange:(NSNotification *)note {
    NSInteger k=_table.selectedRow;
    if(!_suppress && k>=0 && k<(NSInteger)_results.count) [self show:_results[k]];
}
- (void)reveal:(NSDictionary *)r {
    if(!r)return;
    _query.stringValue=@""; _tabs.selectedSegment=[r[@"section"]integerValue]; [_categories selectItemAtIndex:0];
    [self rebuildSelecting:r];
}
- (void)revealRoute:(id)sender {
    if(_selection[@"route"])[self reveal:_walks[_selection[@"route"]]];
}
- (void)show:(NSDictionary *)r {
    using namespace ucl_g3;
    _selection=r; _map.chosen=r;[self syncButton];
    NSInteger sec=[r[@"section"]integerValue];
    NSDictionary *track=(sec==1)?r:(r[@"route"]?_walks[r[@"route"]]:nil);
    _timeline.hidden=_elapsed.hidden=sec!=1;
    _play.hidden=!track;_entry.hidden=!r[@"door"]; _primary.hidden=!r;
    _pathInfo.hidden=!(track && sec!=1);
    _title.stringValue=r?r[@"title"]:@"未找到地点";
    _title.toolTip=r[@"title"];
    NSString *range=distanceText(distance(r[@"at"],_x,_y,_z,false));
    if (!r) {
        _detail.stringValue=_walkFilter?@"可切换到全部路线，或清空搜索栏。":@"试试英文名称、中文关键词或机位编号。";
    } else if (sec==1) {
        _detail.stringValue=[NSString stringWithFormat:@"%@ %@   ·   全长 %@   ·   距起点 %@   ·   %@",
           _plan->audited?@"步行":@"预览",r[@"key"],distanceText([r[@"length"] doubleValue]),range,
           _plan->audited?@"模型通行已核验":@"尚未核验"];
        if(r[@"legs"]){
            _detail.stringValue=[NSString stringWithFormat:@"联程 %@    ·    %@    ·    %lu 段    ·    ⇧ 加速   ⌥ 慢放",
                r[@"key"],distanceText([r[@"length"]doubleValue]),(unsigned long)[r[@"legs"]count]];
        }
        _primary.title=@"定位到此处";
        double fraction=0;
        if (_walkFilter) {
            auto &link=_links.at([r[@"key"]integerValue]);
            fraction=link.fraction;
            _detail.stringValue=[NSString stringWithFormat:@"步行 %@   ·   %@   ·   最近处 %.2f m   ·   全长 %@",
                r[@"key"],link.overlaps()?@"可衔接":@"邻近路线",link.error,distanceText([r[@"length"]doubleValue])];
        } else if ([r[@"key"] integerValue]==_route) {
            if(auto path=_plan->trace(_route))fraction=path->nearest(_map.here,_z,true);
        }
        [self setStation:fraction];
    } else if (sec==2) {
        _primary.title=@"前往机位";
        _detail.stringValue=[NSString stringWithFormat:@"机位 %@   ·   直线 %@   ·   模型高度 %.1f m",r[@"key"],range,[r[@"at"][2]doubleValue]];
    } else {
        NSString *kind=r[@"kind"];
        _primary.title=[kind isEqual:@"室内选区"]?@"进入室内":([kind isEqual:@"仅外观"]?@"查看外观":
                       ([kind isEqual:@"示意内景"]?@"查看样间":([kind isEqual:@"远景"]?@"查看远景":@"前往这里")));
        _detail.stringValue=[NSString stringWithFormat:@"%@   ·   %@   ·   直线 %@",kind,r[@"zh"],range];
    }
    if (!_entry.hidden) _entry.title=[r[@"door"][0] integerValue]==2?@"到步行起点":@"到入口附近";
    if (!_pathInfo.hidden) {
        _pathInfo.title=[NSString stringWithFormat:@"路线 %@   ›   %@",track[@"key"],track[@"title"]];
        _pathInfo.toolTip=[NSString stringWithFormat:@"在地图预览并选择起点\n%@",track[@"title"]];
    }
    if (track) {
        if(sec!=1)_play.enabled=YES;
        if(sec!=1)_play.title=[NSString stringWithFormat:@"播放  %@",clockTime([track[@"frames"]integerValue]-1)];
        _play.accessibilityLabel=[NSString stringWithFormat:@"播放路线 %@",track[@"title"]];
    }
    _detail.toolTip=_detail.stringValue;
    _map.accessibilityLabel=[NSString stringWithFormat:@"北向上地图，%@，%@",_title.stringValue,_detail.stringValue];
    [_map fit];_map.needsDisplay=YES;self.needsLayout=YES;
}
- (void)setStation:(double)fraction {
    if([_selection[@"section"] integerValue]!=1)return;
    NSInteger last=std::max((NSInteger)1,[_selection[@"frames"]integerValue]-1);
    NSInteger f=llround(last*std::clamp(fraction,0.,1.));
    _map.fraction=(double)f/last;_timeline.doubleValue=_map.fraction;_map.needsDisplay=YES;
    [self syncButton];
    _elapsed.stringValue=[NSString stringWithFormat:@"%@ / %@",ucl_g3::clockTime(f),ucl_g3::clockTime(last)];
    [_profile trace:_plan->trace([_selection[@"key"]integerValue]) fraction:_map.fraction];
    _timeline.accessibilityValueDescription=_elapsed.stringValue;
    _play.enabled=f<last;
    _play.title=[NSString stringWithFormat:@"%@  %@",f?@"从此播放":@"播放",ucl_g3::clockTime(last-f)];
    if(f==last)_play.title=@"已到终点";
}
- (void)slid:(id)sender { [self setStation:_timeline.doubleValue]; }
- (void)go:(NSInteger)action key:(NSInteger)key frame:(NSInteger)f {
    if (!_visible || !_jump || key<=0 || f<0)return;
    if ((action==2 || action==1) && f>=[_walks[@(key)][@"frames"]integerValue])return;
    [self track:nil]; _jump(action,key,f);
}
- (void)target:(NSArray *)v {
    if(v.count==3)[self go:[v[0]integerValue] key:[v[1]integerValue] frame:[v[2]integerValue]];
}
- (void)primaryAction:(id)sender {
    if(!_selection)return;
    NSInteger sec=[_selection[@"section"]integerValue],key=[_selection[@"key"]integerValue];
    if(sec==1) [self go:2 key:key frame:llround(_timeline.doubleValue*([_selection[@"frames"]integerValue]-1))];
    else if(sec==2)[self go:0 key:key frame:0];
    else [self target:_selection[@"action"]];
}
- (void)doorAction:(id)sender { if(!_entry.hidden)[self target:_selection[@"door"]]; }
- (void)playAction:(id)sender {
    if(_play.hidden || !_play.enabled || !_selection)return;
    NSInteger key=[_selection[@"section"]integerValue]==1?[_selection[@"key"]integerValue]:[_selection[@"route"]integerValue];
    NSInteger frame=[_selection[@"section"]integerValue]==1?llround(_timeline.doubleValue*([_selection[@"frames"]integerValue]-1)):0;
    if(_walks[@(key)])[self go:1 key:key frame:frame];
}
- (BOOL)handleKeyEvent:(NSEvent *)event {
    if(!_loaded || event.type!=NSEventTypeKeyDown)return NO;
    NSEventModifierFlags flags=event.modifierFlags;
    BOOL cmd=(flags&NSEventModifierFlagCommand)!=0,opt=(flags&NSEventModifierFlagOption)!=0;
    unsigned short code=event.keyCode;
    BOOL find=cmd && code==3;
    if(cmd && code==21 && !event.isARepeat){[self showLinks];return YES;}
    if(!_visible) {
        if(_hud && _poseReady && code==34 && !cmd&&!opt&&!(flags&NSEventModifierFlagControl)){
            if(!event.isARepeat){
                _headsUp=!_headsUp;[self syncPins];
                if(_headsUp)[_compass position:simd_make_float3(_x,_y,_z) matrix:_projection];
            }
            return YES;
        }
        if(!_compass.hidden){
            if(code==53){if(!event.isARepeat)[self track:nil];return YES;}
            if((code==36||code==76)&&!opt&&_compass.focus){
                if(event.isARepeat)return YES;
                NSDictionary *marker=_compass.focus;
                if(cmd){
                    NSArray *act=marker[@"action"];
                    if(act.count==3&&_jump){
                        [self track:nil];_jump([act[0]integerValue],[act[1]integerValue],[act[2]integerValue]);
                    }
                }else if(!_compass.fixed)[self track:marker];
                return YES;
            }
        }
        if(find || (code==5 && !cmd && !opt && !(flags&NSEventModifierFlagControl))) {
            if(!event.isARepeat){[self toggle];if(find)[self search:_query.stringValue];}
            return YES;
        }
        return NO;
    }
    NSTextView *ed=(NSTextView *)_query.currentEditor;
    if (ed && ed.hasMarkedText)return NO;
    if(cmd&&code==37&&!_point.hidden){if(!event.isARepeat)[self pointAction:nil];return YES;}
    if (find) {
        _tabs.selectedSegment=0;[_categories selectItemAtIndex:0];[self rebuildSelecting:nil];
        [self.window makeFirstResponder:_query]; [_query selectText:nil];return YES;
    }
    if (cmd && code>=18 && code<=20) { _tabs.selectedSegment=code-18; [self tabChanged:nil]; return YES; }
    if (code==53) return [self dismiss];
    if (code==36 || code==76) {
        if(cmd)[self doorAction:nil];
        else if(opt)[self playAction:nil];
        else if([self.window.firstResponder isKindOfClass:NSButton.class])return NO;
        else [self primaryAction:nil];
        return YES;
    }
    if ((code==126 || code==125) && _results.count && !cmd && !opt &&
        self.window.firstResponder!=_timeline && self.window.firstResponder!=_categories) {
        NSInteger index=std::clamp(_table.selectedRow+(code==126?-1:1),(NSInteger)0,(NSInteger)_results.count-1);
        [_table selectRowIndexes:[NSIndexSet indexSetWithIndex:index]byExtendingSelection:NO];
        [_table scrollRowToVisible:index];return YES;
    }
    if (!ed && !cmd && !opt && !(flags&NSEventModifierFlagControl)) {
        if(code==5 && !event.isARepeat)return [self dismiss];
        if(code!=48 && code!=49 && code<115 && event.characters.length>0 &&
            [event.characters characterAtIndex:0]>=32 && [event.characters characterAtIndex:0]<0xf700) {
            [self.window makeFirstResponder:_query];[_query selectText:nil];
            [_query.currentEditor keyDown:event];return YES;
        }
    }
    return NO;
}
@end
