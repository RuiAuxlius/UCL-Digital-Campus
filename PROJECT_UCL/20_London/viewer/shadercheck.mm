// Compile a shader library without loading any scene geometry or submitting
// GPU work. Useful on shared-memory machines while an exposure is in progress.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
int main(int argc,char**argv) {
 @autoreleasepool {
    if(argc<2)return 2;
    auto gpu=MTLCreateSystemDefaultDevice();
    if(!gpu)return 3;
    NSError* err=nil;
    NSString* source=[NSString stringWithContentsOfFile:[NSString stringWithUTF8String:argv[1]] encoding:NSUTF8StringEncoding error:&err];
    if(!source){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);return 4;}
    auto withScene=[@"#define UCL_MOTION_STUDIO 1\n" stringByAppendingString:source];
    auto lib=[gpu newLibraryWithSource:withScene options:nil error:&err];
    if(!lib){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);return 5;}
    printf("Metal library %lu functions on %s\n",(unsigned long)lib.functionNames.count,gpu.name.UTF8String);
    for(int i=2;i+1<argc;i+=2){
        MTLRenderPipelineDescriptor *pipe=[MTLRenderPipelineDescriptor new];
        pipe.vertexFunction=[lib newFunctionWithName:[NSString stringWithUTF8String:argv[i]]];
        pipe.fragmentFunction=[lib newFunctionWithName:[NSString stringWithUTF8String:argv[i+1]]];
        if(!pipe.vertexFunction||!pipe.fragmentFunction)return 6;
        pipe.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
        pipe.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;
        auto result=[gpu newRenderPipelineStateWithDescriptor:pipe error:&err];
        if(!result){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);return 7;}
        printf("linked %s + %s\n",argv[i],argv[i+1]);
    }
    return 0;
 }
}
