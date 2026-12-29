// Four-neighbour connectivity for a radius-expanded walker.
// All stairs are traversed in both directions. No jump links.
#include <algorithm>
#include <fstream>
#include <cstdint>
#include <iostream>
#include <vector>
#include <array>
#include <cmath>
#include <queue>
#include <limits>
using namespace std;
struct Ray{int16_t x,y,z;};
int main(int argc,char** argv){
 if(argc!=5)return 1;
 int w=atoi(argv[1]),h=atoi(argv[2]);ifstream f(argv[3],ios::binary|ios::ate);
 if(!f)return 2;
 int n=int(f.tellg()/sizeof(Ray));f.seekg(0);
 vector<Ray> a(n);f.read((char*)a.data(),n*sizeof(Ray));if(!f)return 3;
 vector<int> bucket(w*h+1),root(n),size(n,1);
 for(auto &p:a)bucket[p.x+p.y*w+1]++;
 for(int i=0;i<w*h;i++)bucket[i+1]+=bucket[i];
 for(int i=0;i<n;i++)root[i]=i;
 auto get=[&](int i){
  while(root[i]!=i){root[i]=root[root[i]];i=root[i];}
  return i;
 };
 for(int i=0;i<n;i++){
  int b=a[i].x+w*a[i].y;
  if(b<0||b>=w*h||i<bucket[b]||i>=bucket[b+1])return 4;
  for(int u:{b-w,b-1}){
   if(u<0||(u==b-1&&a[i].x==0))continue;
   for(int j=bucket[u];j<bucket[u+1];j++){
    if(abs(a[i].z-a[j].z)>194)continue;
    int x=get(j),y=get(i);if(x==y)continue;
    if(size[x]<size[y])swap(x,y);root[y]=x;size[x]+=size[y];
   }
  }
 }
 // Stable numbers, sorted by descending component area.
 vector<int> ids;
 for(int i=0;i<n;i++)if(get(i)==i)ids.push_back(i);
 sort(ids.begin(),ids.end(),[&](int x,int y){return size[x]==size[y]?x<y:size[x]>size[y];});
 for(int k=0;k<int(ids.size());k++)size[ids[k]]=k;
 for(int i=0;i<n;i++)root[i]=size[root[i]];
 ofstream out(argv[4],ios::binary);out.write((char*)root.data(),root.size()*4);
 if(!out)return 5;
 int start,end;auto link=[&](int i,int u){
  int b=a[i].x+w*a[i].y+u;
  if(b<0||b>=w*h)return -1;
  for(int j=bucket[b];j<bucket[b+1];j++)if(abs(a[j].z-a[i].z)<=194)return j;
  return -1;
 };
 // Compute a short distance to obstructions, used to keep the path
 // near aisle centres. This is distinct from hard clearance.
 vector<signed char> margin(n,15);queue<int> open;
 for(int i=0;i<n;i++)for(int u:{-w,w,-1,1})if(link(i,u)==-1){
  open.push(i);margin[i]=0;break;
 }
 while(!open.empty()){
  int x=open.front();open.pop();
  if(margin[x]>=14)continue;
  for(int u:{-w,w,-1,1}){
   int y=link(x,u);if(y<0||margin[y]<=margin[x]+1)continue;
   margin[y]=margin[x]+1;open.push(y);
  }
 }
 while(cin>>start>>end){
  if(start<0||end<0||start>=n||end>=n||root[start]!=root[end])return 6;
  vector<float> cost(n,numeric_limits<float>::max());cost[start]=0;
  vector<int> prev(n,-1);
  vector<bool> closed(n,false);
  using Candidate=pair<float,int>;
  priority_queue<Candidate,vector<Candidate>,greater<Candidate>> next;
  next.push({0.f,start});
  while(!next.empty()){
   int i=next.top().second;next.pop();
   if(i==end)break;if(closed[i])continue;closed[i]=true;
   for(int dx=-1;dx<=1;dx++)for(int dy=-1;dy<=1;dy++){
    if(!dx&&!dy)continue;
    int j=link(i,dx+dy*w);if(j<0||closed[j])continue;
    int rise=abs(a[j].z-a[i].z);
    bool diag=dx&&dy;
    if(diag){
     int l=link(i,dx),r=link(i,dy*w);
     if(l<0||r<0||abs(a[l].z-a[j].z)>194||abs(a[r].z-a[j].z)>194)continue;
    }
    int b=margin[j];float e=cost[i]+(diag?1.41421356f:1.f)*(1.f+.57f*expf(-b*.271f))+rise*.0045f;
    if(e>=cost[j])continue;
    cost[j]=e;prev[j]=i;
    int xx=abs(a[j].x-a[end].x),yy=abs(a[j].y-a[end].y);
    next.push({e+max(xx,yy)+min(xx,yy)*.4142135f,j});
   }
  }
  if(prev[end]<0)return 7;
  vector<int> path;
  for(int i=end;i>=0;i=prev[i])path.push_back(i);
  for(auto it=path.rbegin();it!=path.rend();it++)cout<<*it<<" ";
  cout<<"\n";
 }
}

// Optional guided segments. Each returned step must be playable by the
// same neighbour test as manual navigation. Diagonals need both shoulders.

