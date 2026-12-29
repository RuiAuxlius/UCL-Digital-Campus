// Included in Engine after its basic Metal allocation helpers.
// An empty set leaves the original surface-only calculation unchanged.
 Work frontSky,frontSun,frontStart,frontHeat;
 Buffer wallTable,wallList,wallRows,wallHeat,wallCal,wallSVF;
 unsigned wallCount=0;
 void clearWalls(){
  wallTable=wallList=wallRows=wallHeat=wallCal=wallSVF=nil;
  wallCount=0;
 }
 void walls(){
  if(wallCount||inputs.test)return;
  fs p=folder/"assets"/(region+".walls");
  if(!std::filesystem::exists(p))return;
  ifstream src(p,ios::binary);
  uint32_t f[8];Header d{};
  src.read((char*)f,32);src.read((char*)&d,40);
  require(src.good()&&f[0]==0x57434c36u&&f[6]==32&&f[7]==1,"Incompatible façade samples");
  require(!memcmp(&d,&head,sizeof(Header))&&head.extra==4,"Surface and façade domains do not match");
  require(f[1]*2u==unsigned(head.w)&&f[2]*2u==unsigned(head.h)&&f[3]>0&&f[3]<=640,"Façade layout changed");
  unsigned n=f[4],refs=f[5];
  require(n>0&&n<1700000&&refs>=n+4&&refs<9000000,"Invalid number of façade elements");
  unsigned ranges=4*(head.w/2)*(head.h/2);
  require(std::filesystem::file_size(p)==72ull+ranges*8ull+refs*4ull+n*32ull,"Incomplete surface layer");
  auto read=[&](size_t len,NSString* name){
   Buffer b=block(len,true,name);src.read((char*)b.contents,len);
   require(src.good(),"Read failed on wall records");return b;
  };
  wallTable=read(ranges*8ul,@"Sparse wall ranges");
  wallList=read(refs*4ul,@"Façade vertical lookup");
  wallRows=read(n*32ul,@"Oriented surface elements");
  const unsigned *T=(const unsigned*)wallTable.contents;
  const unsigned *I=(const unsigned*)wallList.contents;
  const float* R=(const float*)wallRows.contents;
  for(int i=0;i<4;i++)require(I[i]==f[i+1],"Incorrect wall grid metadata");
  for(unsigned i=0;i<ranges;i++){
   unsigned lo=T[2*i+1]&65535u,hi=T[2*i+1]>>16;
   if(hi<lo || hi>f[3]||hi-lo>refs||T[2*i]>refs-(hi-lo))throw runtime_error("Incomplete vertical run");
  }
  for(unsigned i=4;i<refs;i++)if(I[i]>n)throw runtime_error("Invalid façade element");
  for(unsigned i=0;i<n;i++){
   const float *v=R+8*i;
   for(int k=0;k<8;k++)if(!isfinite(v[k]))throw runtime_error("Non-finite façade parameter");
   if(v[5]<0.f||v[5]>11.f||v[5]!=floorf(v[5])||v[4]<0.f||v[4]>head.dx*1.1f)
    throw runtime_error("Invalid wall assembly or probe offset");
  }
  wallHeat=block(n*sizeof(Heat),true,@"Wall cell temperatures");
  wallCal=block(n*sizeof(Panel),true,@"Wall energy balance");
  wallSVF=block(n*sizeof(float),true,@"Wall sky fraction");
  if(!frontSky){
   frontSky=kernel(@"wallHorizon");frontSun=kernel(@"wallRadiation");
   frontStart=kernel(@"wallInitial");frontHeat=kernel(@"wallConduction");
  }
  wallCount=n;uniform.control.w=float(n);
 }
 void wallRun(Cmd c,Work k,initializer_list<Buffer> args){
  id<MTLComputeCommandEncoder> e=[c computeCommandEncoder];
  [e setComputePipelineState:k];[e setBytes:&uniform length:sizeof(Uniform) atIndex:0];
  unsigned i=1;for(Buffer b:args){[e setBuffer:b offset:0 atIndex:i];i++;}
  [e dispatchThreads:MTLSizeMake(wallCount,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
  [e endEncoding];
 }
