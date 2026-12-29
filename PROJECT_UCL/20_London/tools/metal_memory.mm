// Prints the preferred working set for the default GPU, in bytes.
// Only queries the descriptor. No command queues, allocations or shaders.
#import <Metal/Metal.h>
#include <cstdio>
int main(){
 @autoreleasepool {
  id<MTLDevice> gpu=MTLCreateSystemDefaultDevice();
  if(!gpu)return 1;
  auto recommended=(unsigned long long)gpu.recommendedMaxWorkingSetSize;
  std::printf("%llu\n",recommended);
  return recommended ? 0 : 2;
 }
}
