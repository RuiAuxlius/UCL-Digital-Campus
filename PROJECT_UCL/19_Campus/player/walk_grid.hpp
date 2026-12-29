// Multi-storey spatial query over the real evaluated triangles. Each triangle is
// held once, using a nested 2D grid for vertically stacked floors and stairs.
#pragma once
#include <unordered_map>
#include <array>
#include <cmath>
#include <cstdint>
struct F3 {float x,y,z;};
struct Face {F3 a,b,c;};
struct CellGrid {
    float scale;
    std::unordered_map<uint64_t,std::vector<uint32_t>> cells;
    static uint64_t code(int x,int y){return (uint64_t(uint32_t(x))<<32)|uint32_t(y);}
    explicit CellGrid(float s):scale(1.f/s){}
    void push(uint32_t tid,float x,float y,float X,float Y){
        int l=int(floorf((x-.22f)*scale)),r=int(floorf((X+.22f)*scale));
        int t=int(floorf((y-.22f)*scale)),b=int(floorf((Y+.22f)*scale));
        for(int j=t;j<=b;++j)for(int i=l;i<=r;++i)cells[code(i,j)].push_back(tid);
    }
    template<class Fun> bool visit(float x,float y,const Fun &f)const{
        auto it=cells.find(code(int(floorf(x*scale)),int(floorf(y*scale))));
        if(it!=cells.end())for(auto j:it->second)if(f(j))return true;
        return false;
    }
};
struct WalkGrid {
    CellGrid grid[3]={CellGrid(1.6f),CellGrid(10.f),CellGrid(80.f)};
    std::vector<Face> faces;
    // The hardware is shared with the renderer; coalesce tiny furniture detail
    // but retain large vertical rails, glass, ceiling soffits and floor steps.
    void add(F3 a,F3 b,F3 c){
        float x=std::min(a.x,std::min(b.x,c.x)), X=std::max(a.x,std::max(b.x,c.x));
        float y=std::min(a.y,std::min(b.y,c.y)), Y=std::max(a.y,std::max(b.y,c.y));
        float z=std::min(a.z,std::min(b.z,c.z)), Z=std::max(a.z,std::max(b.z,c.z));
        if(z>52.f||Z< -13.f)return;
        float s=std::max(X-x,Y-y);
        if(s<.18f&&Z-z<.39f)return;
        float u=b.x-a.x,v=b.y-a.y,w=b.z-a.z, U=c.x-a.x,V=c.y-a.y,W=c.z-a.z;
        float nx=v*W-w*V,ny=w*U-u*W,nz=u*V-v*U;
        float area2=nx*nx+ny*ny+nz*nz;
        if(area2<.00092f)return;
        if(s>2500.f||!std::isfinite(s)||!std::isfinite(z))return;
        grid[s<4?0:s<27?1:2].push((uint32_t)faces.size(),x,y,X,Y);
        faces.push_back({a,b,c});
    }
    void bake(const uint8_t* data,const std::vector<Batch>& batches){
        faces.reserve(480000);
        for(const auto &batch:batches){
            if(batch.col.w==4||batch.col.w==17||batch.col.w==19)continue;
            const auto* v=reinterpret_cast<const float*>(data+batch.points);
            const auto* m=reinterpret_cast<const float4x4*>(data+batch.xf);
            const auto* index=reinterpret_cast<const uint32_t*>(data+batch.indices);
            uint32_t nv=uint32_t((batch.xf-batch.points)/16);
            std::vector<F3> points(nv);
            for(uint32_t inst=0;inst<batch.number;inst++){
                auto M=m[inst];
                for(uint32_t j=0;j<nv;j++){
                    float4 p=M*float4{v[4*j],v[4*j+1],v[4*j+2],1.f};points[j]={p.x,p.y,p.z};
                }
                for(uint32_t k=0;k+2<batch.ni;k+=3){
                    auto a=index[k],b=index[k+1],c=index[k+2];
                    if(a<nv&&b<nv&&c<nv)add(points[a],points[b],points[c]);else fail("Invalid index in scene mesh");
                }
            }
        }
        fprintf(stderr,"Support grid • %zu retained triangles, %zu + %zu + %zu buckets\n",faces.size(),grid[0].cells.size(),grid[1].cells.size(),grid[2].cells.size());
    }
    template<class Fun> bool query(float x,float y,const Fun &fn)const{
        auto read=[&](uint32_t ix){return fn(faces[ix]);};
        for(const auto& g:grid)if(g.visit(x,y,read))return true;
        return false;
    }
    static bool under(const Face &t,float x,float y,float &z,bool steep=false){
        float ax=t.b.x-t.a.x,ay=t.b.y-t.a.y,bx=t.c.x-t.a.x,by=t.c.y-t.a.y;
        float den=ax*by-bx*ay;
        if(fabsf(den)<1.e-7f)return false;
        float u=((x-t.a.x)*by-(y-t.a.y)*bx)/den;
        float v=((y-t.a.y)*ax-(x-t.a.x)*ay)/den;
        if(u<-.0001f||v<-.0001f||u+v>1.0001f)return false;
        float az=t.b.z-t.a.z,bz=t.c.z-t.a.z;
        if(!steep){
            float dx=(az*by-bz*ay)/den,dy=(ax*bz-bx*az)/den;
            if(dx*dx+dy*dy>.96f)return false;
        }
        z=t.a.z+u*az+v*bz;return true;
    }
    float level(float x,float y,float expect,float lo=.42f,float hi=.284f)const{
        float best=-999.f;
        query(x,y,[&](const Face &t){
            float z;
            if(under(t,x,y,z)&&z>best&&z>expect-lo&&z<=expect+hi)best=z;
            return false;
        });
        return best;
    }
    bool covered(float3 pos)const{
        return query(pos.x,pos.y,[&](const Face &t){
            float z;
            return under(t,pos.x,pos.y,z)&&z>pos.z+.13f&&z<pos.z+45.f;
        });
    }
    static float sqd(float x,float y,float X,float Y){
        float u=X-x,v=Y-y;float f=std::clamp((-x*u-y*v)/(u*u+v*v+1.e-12f),0.f,1.f);
        x+=u*f;y+=v*f;return x*x+y*y;
    }
    static bool cut(const Face &t,float x,float y,float z,float radius){
        float xs[3],ys[3];int count=0;
        auto edge=[&](const F3& a,const F3& b){
            if((a.z>z)==(b.z>z))return;
            float f=(z-a.z)/(b.z-a.z);xs[count]=a.x+f*(b.x-a.x)-x;ys[count]=a.y+f*(b.y-a.y)-y;count++;
        };
        edge(t.a,t.b);edge(t.b,t.c);edge(t.c,t.a);
        return count==2&&sqd(xs[0],ys[0],xs[1],ys[1])<radius*radius;
    }
    bool clear(float x,float y,float foot,float radius=.142f)const{
        return !query(x,y,[&](const Face& t){
            if((t.a.z<=foot+.306f&&t.b.z<=foot+.306f&&t.c.z<=foot+.306f)||(t.a.z>=foot+1.79f&&t.b.z>=foot+1.79f&&t.c.z>=foot+1.79f))return false;
            if((fabsf(t.a.z-t.b.z)+fabsf(t.a.z-t.c.z))<.015f){
                float z;return under(t,x,y,z,true)&&z>foot+.34f&&z<foot+1.765f;
            }
            return cut(t,x,y,foot+.475f,radius)||cut(t,x,y,foot+.857f,radius)||cut(t,x,y,foot+1.166f,radius)||cut(t,x,y,foot+1.587f,radius);
        });
    }
};
static WalkGrid worldGrid;
