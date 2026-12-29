// Native screening verification. Decode every sample using AVFoundation.
// The run never displays a window, writes a video or sends audio to a device.
#import <Foundation/Foundation.h>
#import <AVFoundation/AVFoundation.h>
#import <CoreVideo/CoreVideo.h>
#import <CommonCrypto/CommonDigest.h>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <algorithm>
#include <vector>

static void check(bool x,NSString *what) {
    if(!x){fprintf(stderr,"%s\n",what.UTF8String);exit(1);}
}
static NSString *digest(CC_SHA256_CTX &ctx) {
    unsigned char bytes[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256_Final(bytes,&ctx);
    NSMutableString *s=[NSMutableString stringWithCapacity:64];
    for(unsigned char b:bytes)[s appendFormat:@"%02x",(int)b];
    return s;
}
static AVAssetReader *openTrack(AVURLAsset *asset,AVAssetTrack *track,NSDictionary *attrs,AVAssetReaderTrackOutput **stream) {
    NSError *error=nil;
    AVAssetReader *reader=[[AVAssetReader alloc]initWithAsset:asset error:&error];
    check(reader!=nil,[NSString stringWithFormat:@"Cannot open reader: %@",error]);
    *stream=[[AVAssetReaderTrackOutput alloc]initWithTrack:track outputSettings:attrs];
    (*stream).alwaysCopiesSampleData=NO;
    check([reader canAddOutput:*stream],@"Unsupported track settings");
    [reader addOutput:*stream];
    check([reader startReading],[NSString stringWithFormat:@"Cannot start %@",reader.error]);
    return reader;
}
static NSDictionary *picture(AVURLAsset *f,int frames,int w,int h,bool ten) {
    NSArray *a=[f tracksWithMediaType:AVMediaTypeVideo];check(a.count==1,@"Expect one video track");
    AVAssetTrack *track=a.firstObject;
    CGSize size=track.naturalSize;
    check(lround(size.width)==w&&lround(size.height)==h,@"Incorrect presentation aperture");
    check(fabs(track.nominalFrameRate-24.)<.001,@"Not 24 fps");
    AVAssetReaderTrackOutput *v=nil;
    OSType pix=ten?kCVPixelFormatType_420YpCbCr10BiPlanarVideoRange:kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange;
    AVAssetReader *r=openTrack(f,track,@{(id)kCVPixelBufferPixelFormatTypeKey:@(pix)},&v);
    int n=0;double lo=300.,hi=0.,least=256.,most=0.;
    std::array<uint64_t,4> bitcount={};
    std::array<uint16_t,128*54> old={};
    int topOfCut=-1;
    for(;;) @autoreleasepool {
        CMSampleBufferRef b=[v copyNextSampleBuffer];if(!b)break;
        CMTime pts=CMSampleBufferGetPresentationTimeStamp(b);
        check(CMTIME_IS_NUMERIC(pts)&&CMTimeCompare(pts,CMTimeMake(n,24))==0,
            [NSString stringWithFormat:@"Invalid PTS at picture %d: %.6f",n,CMTimeGetSeconds(pts)]);
        CVPixelBufferRef p=CMSampleBufferGetImageBuffer(b);
        check(p&&CVPixelBufferGetPixelFormatType(p)==pix,@"Unexpected decode format");
        int bw=(int)CVPixelBufferGetWidthOfPlane(p,0),bh=(int)CVPixelBufferGetHeightOfPlane(p,0);
        check(bw>=w&&bw<=w+64&&bh>=h&&bh<=h+64,@"Unexpected plane size");
        check(CVPixelBufferLockBaseAddress(p,kCVPixelBufferLock_ReadOnly)==kCVReturnSuccess,@"No luma plane");
        size_t stride=CVPixelBufferGetBytesPerRowOfPlane(p,0);
        auto *raw=(const unsigned char *)CVPixelBufferGetBaseAddressOfPlane(p,0);
        check(raw!=nullptr,@"Empty base address");
        double avg=0.,diff=0.;
        for(int j=0;j<54;j++) {
            int y=(2*j+1)*h/(2*54);
            auto *row=raw+y*stride;
            for(int i=0;i<128;i++){
                int x=(2*i+1)*w/(2*128);
                unsigned short value=ten?(((const uint16_t*)row)[x]>>6):((unsigned short)row[x]<<2);
                bitcount[value&3]++;
                avg+=value;
                diff+=std::abs((int)old[j*128+i]-(int)value);
                old[j*128+i]=value;
            }
        }
        CVPixelBufferUnlockBaseAddress(p,kCVPixelBufferLock_ReadOnly);
        CFRelease(b);
        avg/=4.*old.size();diff/=4.*old.size();
        lo=std::min(avg,lo);hi=std::max(avg,hi);
        if(n) {
            if(diff>most){most=diff;topOfCut=n;}
            least=std::min(diff,least);
        }
        n++;
    }
    check(r.status==AVAssetReaderStatusCompleted,[NSString stringWithFormat:@"Video stopped after %d: %@",n,r.error]);
    check(n==frames,[NSString stringWithFormat:@"Expected %d frames; decoded %d",frames,n]);
    if(ten)for(uint64_t z:bitcount)check(z>old.size(),@"Missing low-order luma precision");
    return @{@"frames":@(n),@"size":@[@(w),@(h)],@"fps":@24,@"pixel_format":(ten?@"x420":@"420v"),
          @"low_bits":@[@(bitcount[0]),@(bitcount[1]),@(bitcount[2]),@(bitcount[3])],
          @"min_luma":@(lo),@"max_luma":@(hi),@"min_change":@(least),@"max_change":@(most),@"largest_cut":@(topOfCut)};
}

static NSDictionary *listen(AVURLAsset *f,int frames) {
    NSArray *a=[f tracksWithMediaType:AVMediaTypeAudio];check(a.count==1,@"Expect one sound track");
    AVAssetTrack *track=a.firstObject;AVAssetReaderTrackOutput *v=nil;
    NSDictionary *attrs=@{AVFormatIDKey:@(kAudioFormatLinearPCM), AVLinearPCMBitDepthKey:@24,
        AVLinearPCMIsBigEndianKey:@NO, AVLinearPCMIsFloatKey:@NO,AVLinearPCMIsNonInterleaved:@NO};
    AVAssetReader *r=openTrack(f,track,attrs,&v);
    int64_t n=0;int largestGap=0;
    CC_SHA256_CTX ctx;CC_SHA256_Init(&ctx);
    unsigned int peak=0;
    std::vector<uint8_t> chunk;
    for(;;) @autoreleasepool {
        CMSampleBufferRef b=[v copyNextSampleBuffer];if(!b)break;
        const AudioStreamBasicDescription *d=CMAudioFormatDescriptionGetStreamBasicDescription(CMSampleBufferGetFormatDescription(b));
        check(d&&d->mChannelsPerFrame==2&&d->mSampleRate==48000&&d->mBytesPerFrame==6,@"Expected PCM 24 bit at 48 kHz, two channels");
        double start=CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(b))*48000;
        largestGap=std::max(largestGap,(int)llabs(llround(start)-n));
        CMBlockBufferRef block=CMSampleBufferGetDataBuffer(b);
        size_t size=CMBlockBufferGetDataLength(block);
        n+=CMSampleBufferGetNumSamples(b);
        check(size==6*CMSampleBufferGetNumSamples(b),@"Invalid PCM byte count");
        chunk.resize(size);
        check(CMBlockBufferCopyDataBytes(block,0,size,chunk.data())==0,@"No PCM bytes");
        CC_SHA256_Update(&ctx,chunk.data(),(CC_LONG)size);
        for(size_t i=0;i<size;i+=3) {
            unsigned q=chunk[i]+(chunk[i+1]<<8)+(chunk[i+2]<<16);
            peak=std::max(peak,q>=8388608U?16777216U-q:q);
        }
        CFRelease(b);
    }
    check(r.status==AVAssetReaderStatusCompleted,[NSString stringWithFormat:@"Sound decode stopped: %@",r.error]);
    check(llabs(n-frames*2000LL)<=2048&&largestGap<=2048&&peak>1000,
       [NSString stringWithFormat:@"Audio duration, gap or peak out of range: %lld / %d / %u",(long long)n,largestGap,peak]);
    return @{@"stereo_samples":@(n),@"offset":@(largestGap),@"peak":@(peak),@"sha256":digest(ctx)};
}
int main(int argc,const char **argv) {
 @autoreleasepool {
    check(argc==6,@"usage: screen movie frames width height depth");
    NSString *path=[NSString stringWithUTF8String:argv[1]];
    AVURLAsset *asset=[AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:path]
        options:@{AVURLAssetPreferPreciseDurationAndTimingKey:@YES}];
    int n=atoi(argv[2]),w=atoi(argv[3]),h=atoi(argv[4]);bool ten=atoi(argv[5])==10;
    check(asset.playable,@"AVFoundation cannot play this file");
    NSDictionary *video=picture(asset,n,w,h,ten);
    NSDictionary *audio=listen(asset,n);
    NSDictionary *result=@{@"video":video,@"audio":audio,@"playable":@YES,@"name":path.lastPathComponent};
    NSData *d=[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingSortedKeys error:nil];
    fwrite([d bytes],1,d.length,stdout);fputc('\n',stdout);
 }
 return 0;
}
