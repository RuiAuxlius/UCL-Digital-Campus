// Included inside the voxel zone. Optional diffuse colour transfer.
// A transport sweep carries radiance through free cells to the next
// opaque voxel. The 26 projected solid angles have distinct quadrature
// weights. The tilted upper directions retain sky transmitted by openings.
// Only geometric distance and field energy are baked. The viewer varies
// the sky's contribution and white balance at the photographed hour.
struct Flux {
 float r=0,g=0,b=0,day=0;
 Flux operator*(float s)const{return {r*s,g*s,b*s,day*s};}
 Flux operator+(const Flux& x)const{return {r+x.r,g+x.g,b+x.b,day+x.day};}
};
void colour(std::ofstream& out,const std::vector<float>& direct,
            const std::vector<float>& ambient)const{
 std::vector<Flux> incoming(solid.size());
 // The preceding two z slices suffice even for a descending sweep.
 std::vector<Flux> line(slab*2);
 std::vector<Flux> patch(solid.size());
 int idx[6]={-1,1,-W,W,-slab,slab};
 for(int z=1;z<depth-1;z++)for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
    int n=at(x,y,z);if(!solid[n])continue;
    float l=0,w=0;
    for(int d:idx)if(!solid[n+d]){
       float t=direct[n+d];
       l+=(t/(.75f+t))*(1.17f-.64f*ambient[n+d]);w++;
    }
    float v=(.022f+.9f*l/max(1.f,w))/65025.f;
    auto a=tint[n];
    patch[n]={a[0]*a[0]*v,a[1]*a[1]*v,a[2]*a[2]*v,0.f};
 }
 auto integrate=[&](int iteration) {
  for(int dz=-1;dz<=1;dz++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
   if(!dx&&!dy&&!dz)continue;
   float d=sqrtf(float(dx*dx+dy*dy+dz*dz));
   float decay=expf(-pitch*d/(iteration?5.4f:10.835f));
   // Three latitude bands and six cardinal directions. Normalise to
   // unit gain over the sphere. Day travels separately from lamps.
   float weight=(d<1.1f?.04681f:d<1.5f?.03799f:.03291f);
   for(int k=0;k<depth;k++){
    int z=dz<0?depth-1-k:k;
    for(int j=0;j<H;j++){
     int y=dy<0?H-1-j:j;
     bool borderZ=z-dz<0||z-dz>=depth,borderY=y-dy<0||y-dy>=H;
     int row=(z&1)*slab+y*W;
     int previous=((z-dz)&1)*slab+(y-dy)*W-dx;
     float daylight=dz<0?.55f+.45f/d:dz==0?.26f:.035f;
     Flux exterior={0.f,0.f,0.f,iteration?0.f:daylight};
     if(z-dz<0)exterior={};
     for(int i=0;i<W;i++){
      int x=dx<0?W-1-i:i,n=at(x,y,z);
      if(solid[n]){line[row+x]=patch[n];continue;}
      Flux t=(borderZ||borderY||x-dx<0||x-dx>=W)?exterior:line[previous+x]*decay;
      line[row+x]=t;
      incoming[n]=incoming[n]+t*weight;
     }
    }
   }
  }
 };
 integrate(0);
 // Gather one extra diffuse bounce from the six connected air cells.
 // Opaque surfaces have a distinct outgoing spectrum. A red seat
 // contributes red radiation to the underside of the next seat.
 for(int z=1;z<depth-1;z++)for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
    int n=at(x,y,z);if(!solid[n])continue;
    Flux f;float a=0;
    for(int d:idx)if(!solid[n+d]){f=f+incoming[n+d];a+=1;}
    const auto c=tint[n];
    float w=.69f/(65025.f*max(a,1.f));
    float g=(c[0]*c[0]+c[1]*c[1]+c[2]*c[2])*(1.f/3.f);
    patch[n]={w*f.r*c[0]*c[0],w*f.g*c[1]*c[1],w*f.b*c[2]*c[2],w*f.day*g};
 }
 integrate(1);
 // Interpolate across short spans of free space. Extrapolate the air
 // values one cell into the wall to protect thin back-to-back panels.
 for(int j=0;j<5;j++){
  for(int z=1;z<depth-1;z++)for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
    int n=at(x,y,z);
    float weight=solid[n]?0.f:3.f;Flux f=incoming[n]*weight;
    for(int d:idx){
      float a=solid[n+d]?.047f:1.f;
      f=f+incoming[n+d]*a;weight+=a;
    }
    patch[n]=f*(1.f/weight);
  }
  incoming.swap(patch);
 }
 auto energy=[](float t){return (unsigned char)(255.f*sqrtf(std::clamp(t*2.f,0.f,1.f))+.5f);};
 std::vector<unsigned char> packed(solid.size()*4);size_t end=solid.size()*2;
 double sky=0,red=0,blue=0;
 for(size_t j=0;j<solid.size();j++){
    Flux f=incoming[j];
    packed[2*j]=energy(f.r);packed[2*j+1]=energy(f.g);
    packed[2*j+end]=energy(f.b);packed[2*j+end+1]=energy(f.day);
    sky+=f.day;red+=f.r;blue+=f.b;
 }
 std::cout<<"Local transport "<<start<<"  red "<<red/incoming.size()<<" blue "<<blue/incoming.size()<<" sky "<<sky/incoming.size()<<std::endl;
 out.write((char*)packed.data(),packed.size());
}
