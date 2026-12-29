// Only match disjoint components. Never collapse across the mid-air gap
// between adjacent blades or delete an entire blade. Geometry and shading
// in the archive, shadows, photos, stationary views and films are unchanged.
#pragma once
#include "blade_table3.hpp"
#include <map>
namespace ucl_blades {
struct Catalogue{
 std::map<std::string,std::pair<std::string,std::string>> dictionary;
 std::vector<uint32_t> suffix,mid,far;
 unsigned packets=0,changed=0;
 bool active=true;
 Catalogue(){
  if(auto s=getenv("UCL_BLADE_LOD"))active=atoi(s)!=0;
  for(const auto& b:leaves)dictionary[b.before]={b.mid,b.far};
 }
 void drop(){
  std::vector<uint32_t>().swap(suffix);
  std::vector<uint32_t>().swap(mid);
  std::vector<uint32_t>().swap(far);
 }
 static void append(std::vector<uint32_t>& v,const std::string& s,unsigned base){
  for(char c:s)v.push_back(base+unsigned(c>'9'?c-'A'+10:c-'0'));
 }
 bool select(const uint32_t* in,uint32_t size,uint32_t count){
  // Only open leaf packets. Skip unrelated flower geometry and trees
  // already using very light four-triangle blades.
  if(!active||count<1800||count>155000||size<2.32f*count||size>3.22f*count)return false;
  suffix.resize(size/3+1);suffix.back()=count;
  for(size_t t=size/3;t-->0;){
   auto p=in+3*t;
   suffix[t]=std::min(std::min(p[0],p[1]),std::min(p[2],suffix[t+1]));
  }
  mid.clear();far.clear();mid.reserve(size);far.reserve(size);
  std::string word;word.reserve(48);
  unsigned first=0,base=0,high=0,resolved=0;
  for(unsigned i=0;i<size;i+=3){
   high=std::max(high,std::max(in[i],std::max(in[i+1],in[i+2])));
   if(high+1!=suffix[i/3+1])continue;
   unsigned next=i+3;
   bool use=false;
   if(next-first>=18&&next-first<=48&&high-base<16){
    word.clear();
    for(unsigned k=first;k<next;++k)word+="0123456789ABCDEF"[in[k]-base];
    auto it=dictionary.find(word);
    if(it!=dictionary.end()){
      append(mid,it->second.first,base);append(far,it->second.second,base);
      use=true;++resolved;
    }
   }
   if(!use){
    mid.insert(mid.end(),in+first,in+next);
    far.insert(far.end(),in+first,in+next);
   }
   first=next;base=high+1;
  }
  if(first!=size||far.size()>size*.89||mid.empty()||far.empty()||mid.size()%3||far.size()%3)return false;
  if(*std::max_element(far.begin(),far.end())>=count||*std::max_element(mid.begin(),mid.end())>=count)return false;
  packets++;changed+=resolved;
  return true;
 }
};
}

