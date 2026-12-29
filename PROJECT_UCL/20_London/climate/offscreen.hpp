// Portable graphics output for scientific checks and publication figures.
#pragma once
#include "field.hpp"
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
namespace UCL {
struct Canvas{
 int w,h;Tex surface=nil;
 Canvas(id<MTLDevice> gpu,int width,int height):w(width),h(height){
  auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm width:w height:h mipmapped:NO];
  d.storageMode=MTLStorageModeShared;d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
  surface=[gpu newTextureWithDescriptor:d];require(surface!=nil,"Metal map export failed");
 }
 MTLRenderPassDescriptor* pass(){
  auto p=[MTLRenderPassDescriptor renderPassDescriptor];auto a=p.colorAttachments[0];
  a.texture=surface;a.loadAction=MTLLoadActionDontCare;a.storeAction=MTLStoreActionStore;
  return p;
 }
 void save(fs p){
  vector<unsigned char> pixels(w*h*4);
  [surface getBytes:pixels.data() bytesPerRow:4*w fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
  auto color=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
  auto ctx=CGBitmapContextCreate(pixels.data(),w,h,8,w*4,color,uint32_t(kCGBitmapByteOrder32Little)|uint32_t(kCGImageAlphaNoneSkipFirst));
  auto image=CGBitmapContextCreateImage(ctx);
  auto url=[NSURL fileURLWithPath:[NSString stringWithUTF8String:p.c_str()]];
  auto dst=CGImageDestinationCreateWithURL((__bridge CFURLRef)url,CFSTR("public.png"),1,nil);
  require(dst!=nil,"Bad PNG path");
  CGImageDestinationAddImage(dst,image,nil);auto ok=CGImageDestinationFinalize(dst);
  CFRelease(dst);CGImageRelease(image);CGContextRelease(ctx);CGColorSpaceRelease(color);
  require(ok,"Could not encode PNG");
 }
};
}
