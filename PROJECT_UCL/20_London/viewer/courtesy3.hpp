// Coordinate only this project's interactive walk and its optional
// local offline renderers. No writes, daemon or OS-wide preference.
// Advisory locks are released automatically on process exit.
#pragma once
#include <sys/file.h>
struct Courtesy3{
 int fd=-1;
 double touched=0;
 void touch(){touched=CACurrentMediaTime();}
 void drop(){
  if(fd>=0){flock(fd,LOCK_UN);close(fd);fd=-1;}
 }
 void state(bool usingView){
  if(lap3.active||debugWindow)return;
  if(!usingView){drop();return;}
  if(fd>=0)return;
  NSString* file=[NSBundle.mainBundle pathForResource:@"Origin" ofType:@"json"];
  if(!file)return;
  fd=open(file.fileSystemRepresentation,O_RDONLY|O_CLOEXEC);
  if(fd>=0&&flock(fd,LOCK_SH|LOCK_NB)){close(fd);fd=-1;}
 }
 ~Courtesy3(){drop();}
};
static Courtesy3 foreground3;
