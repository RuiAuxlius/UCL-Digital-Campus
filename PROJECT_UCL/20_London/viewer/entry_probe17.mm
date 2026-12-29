#include "rooms17.hpp"
int main(int argc,char** argv){
 @autoreleasepool{
  if(argc!=3)return 2;
  NSString* dir=[NSString stringWithUTF8String:argv[1]];
  auto url=[NSURL fileURLWithPath:dir isDirectory:YES];
  return interiorTest17(url,[NSString stringWithUTF8String:argv[2]]);
 }
}
