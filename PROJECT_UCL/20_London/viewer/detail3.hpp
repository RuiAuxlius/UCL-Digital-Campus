// Draw a less dense triangulation of repeated ornament only when its
// projected grid spacing is subpixel. Selection depends on distance,
// view angle, display resolution and instance scale. Uses original points,
// colours, transforms and normals. No new vertices, no file on disk.
#pragma once
#include "blades3.hpp"
static B reliefIndex3=nil;
struct Detail3{
 struct Cut{uint32_t bytes=0,count=0;float span=0;};
 struct Levels{Cut cut[3];};
 struct Cell{uint64_t key=0;uint32_t representative=0;float error=0;};
 vector<Levels> table;
 vector<uint32_t> indices,slots;
 vector<Cell> cells;
 static constexpr size_t bit=size_t(1)<<62;
 ucl_blades::Catalogue leaves;
 bool distantBlades=true;
 unsigned leafIndices=0;
 Detail3(){table.emplace_back();}
 unsigned blade(const uint8_t* archive,const Batch& b,const Mesh* header){
  if(!(header->pad&Foliage)||!leaves.select((const uint32_t*)(archive+b.indices),b.ni,header->nv))return 0;
  Levels row;
  auto add=[&](const vector<uint32_t>& data,int slot,float spacing){
   if(data.size()>b.ni*.9)return;
   row.cut[slot]={unsigned(indices.size()*4),unsigned(data.size()),spacing};
   indices.insert(indices.end(),data.begin(),data.end());
   leafIndices+=unsigned(data.size());
  };
  add(leaves.mid,0,.0145f);add(leaves.far,1,.036f);
  table.push_back(row);return unsigned(table.size()-1);
 }
 unsigned prepare(const uint8_t* archive,const Batch& b,const Mesh* header,float3 origin,float3 halfWidth){
  const int kind=int(b.col.w+.5f);
  if(kind==4)return blade(archive,b,header);
  bool capital=kind==35;
  float side=simd_reduce_max(halfWidth)*2;
  if((!capital&&(b.number<5||uint64_t(b.ni)*b.number<40000))||
     !(capital||kind==0||kind==7||kind==8||kind==11||kind==13||kind==15||kind==18)||
     b.ni<900||header->nv>150000||side<.035f||side>28.f||indices.size()-leafIndices>6250000u)return 0;
  auto raw=(const float*)(archive+b.points);auto ix=(const uint32_t*)(archive+b.indices);
  size_t n=1;while(n<header->nv*2)n*=2;
  slots.resize(header->nv);cells.resize(n);
  Levels levels;
  for(int k=0;k<3;k++){
   float scale=std::min(side/(k==0?11.f:k==1?6.5f:4.4f),
      (capital?(k==0?.011f:k==1?.023f:.048f):(k==0?.021f:k==1?.049f:.102f)));
   if(kind==8)scale*=1.9f;
   std::fill(cells.begin(),cells.end(),Cell{});
   for(uint32_t j=0;j<header->nv;++j){
    float3 v=(float3{raw[j*4],raw[j*4+1],raw[j*4+2]}-origin)/scale;
    auto q=simd::floor(v);
    float error=length_squared(v-q-.5f);
    uint64_t key=(uint64_t(q.x)+1)|(uint64_t(q.y)<<20)|(uint64_t(q.z)<<40);
    uint64_t h=key*0x9e3779b97f4a7c15ull;h^=h>>28;h^=h>>17;
    uint32_t at=uint32_t(h&(n-1));
    while(cells[at].key&&cells[at].key!=key)at=(at+1)&(n-1);
    auto& cell=cells[at];
    if(!cell.key||error<cell.error)cell={key,j,error};
    slots[j]=at;
   }
   auto start=indices.size();
   for(uint32_t i=0;i<b.ni;i+=3){
    auto a=slots[ix[i]],c=slots[ix[i+1]],d=slots[ix[i+2]];
    if(a==c||c==d||a==d)continue;
    indices.push_back(cells[a].representative);indices.push_back(cells[c].representative);indices.push_back(cells[d].representative);
   }
   unsigned count=unsigned(indices.size()-start);
   if(count<24||count>b.ni*.81f){indices.resize(start);continue;}
   levels.cut[k]={unsigned(start*4),count,scale};
  }
  if(!levels.cut[0].count&&!levels.cut[1].count&&!levels.cut[2].count)return 0;
  table.push_back(levels);return unsigned(table.size()-1);
 }
 void finish(){
  fprintf(stderr,"Tree canopies / %u meshes • %u blades • %.2f MiB of indices\n",leaves.packets,leaves.changed,leafIndices/262144.);
  leaves.drop();
  if(!indices.empty())reliefIndex3=[gpu newBufferWithBytes:indices.data() length:indices.size()*4 options:MTLResourceStorageModeShared];
  fprintf(stderr,"Relief / %zu repeated shapes • %.1f MiB of indices\n",table.size()-1,indices.size()/262144.);
  vector<uint32_t>().swap(indices);vector<uint32_t>().swap(slots);vector<Cell>().swap(cells);
 }
 Batch choose(const Cluster& q,float worldPerPixel,bool cruise)const{
  Batch b=q.part;
  if(!q.lod||!reliefIndex3||((!cruise||!distantBlades)&&q.part.col.w==4))return b;
  auto& choices=table[q.lod];
  for(int i=2;i>=0;--i){
   auto& g=choices.cut[i];
   if(!g.count||g.span*q.stretch>worldPerPixel)continue;
   b.ni=g.count;b.indices=bit|g.bytes;break;
  }
  return b;
 }
};
