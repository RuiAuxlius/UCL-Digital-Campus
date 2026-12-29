/* Read the archived Greater London OSM PBF in a single thread and bounded memory.
 * Three passes: (1) public name/address tags, (2) nearby footprints and street
 * lines, (3) requested way nodes. No contributor or contact fields are read.
 * Schema https://github.com/openstreetmap/OSM-binary/tree/master/osmpbf
 * Usage: extract london.osm.pbf find|box|nodes|ways selectors.txt > rows.tsv
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <ctype.h>
#include <math.h>
#include <zlib.h>
#define CAP (32u<<20)
#define NKEY (1u<<18)
#define NHASH (1u<<21)
#define REQUIRE(x) do{if(!(x)){fprintf(stderr,"Invalid extraction input at %d\n",__LINE__);exit(2);}}while(0)
typedef unsigned char Byte1;
typedef struct {const Byte1 *p,*e;} Slice;
typedef struct {int k; uint64_t value; Slice sub;} Field;
static inline uint64_t get(Slice *s){
    uint64_t n=0;
    for(int i=0;i<70 && s->p<s->e;i+=7){
        unsigned c=*s->p++; n|=(uint64_t)(c&127)<<i;
        if(c<128)return n;
    }
    REQUIRE(0);return 0;
}
static inline int64_t zig(uint64_t v){return (int64_t)(v>>1)^-(int64_t)(v&1);}
static int next(Slice *s,Field *f){
    if(s->p==s->e)return 0;
    unsigned k=(unsigned)get(s); f->k=k>>3; f->value=0; f->sub=(Slice){0};
    switch(k&7){
    case 0:f->value=get(s);break;
    case 2:{
        uint64_t n=get(s);REQUIRE(n<=(uint64_t)(s->e-s->p));
        f->sub=(Slice){s->p,s->p+n};s->p+=n;break;
    }
    case 1:REQUIRE(s->e-s->p>=8);s->p+=8;break;
    case 5:REQUIRE(s->e-s->p>=4);s->p+=4;break;
    default:REQUIRE(0);
    }
    return 1;
}

static int mode; /* 0 keyword, 1 bbox, 2 coordinates, 3 explicit way */
static int gran;
static int64_t oy,ox;
static int64_t wanted[NHASH];
static unsigned count;
static inline int contains(int64_t n,int insert){
    uint32_t i=(uint32_t)(((uint64_t)n*UINT64_C(11400714819323198485))>>43);
    while(wanted[i]&&wanted[i]!=n)i=(i+1u)&(NHASH-1u);
    if(wanted[i])return 1;
    if(insert){wanted[i]=n;REQUIRE(++count<NHASH*3/4);}
    return 0;
}
typedef struct {double x,y,w,h;} Box;
static Box boxes[1024];
static char phrases[512][192];
static int total;
static const char *allowed[]={"name","name:en","old_name","alt_name","official_name",
 "addr:street","addr:housenumber","addr:housename","addr:postcode","addr:place",
 "building","building:part","building:levels","building:min_level","building:material",
 "building:colour","building:use","min_height","roof:shape","roof:height","roof:material",
 "roof:colour","roof:levels","roof:orientation","height","historic","start_date",
 "amenity","office","highway","landuse","type","building:architecture","architectural:style",
 "construction","heritage","ref:GB:nhle","disused:building","building:roof:shape",NULL};
static Slice words[NKEY];static int permitted[NKEY];static int match[NKEY];static unsigned nw;
static int equal(Slice w,const char *q){
    return w.e-w.p==(long)strlen(q)&&!memcmp(w.p,q,(size_t)(w.e-w.p));
}
static int clean(char *dst,Slice w){
    int n=0;
    for(;w.p<w.e&&n<510;w.p++)if(isalnum(*w.p))dst[n++]=(char)tolower(*w.p);
    dst[n]=0;return n;
}
static void table(Slice s){
    Field f;nw=0;
    while(next(&s,&f))if(f.k==1){
        REQUIRE(nw<NKEY);words[nw]=f.sub;
        permitted[nw]=-1;
        for(int j=0;allowed[j];++j)if(equal(f.sub,allowed[j])){permitted[nw]=j;break;}
        match[nw]=0;
        if(mode==0){
            char label[512];
            if(clean(label,f.sub)>=4)for(int j=0;j<total;++j)if(strstr(label,phrases[j])){match[nw]=1;break;}
        }
        ++nw;
    }
}
static void word(unsigned i){
    REQUIRE(i<nw);
    for(Slice s=words[i];s.p<s.e;++s.p)putchar(*s.p<32?' ':*s.p);
}
typedef struct {int hit,nb,physical; unsigned k[100],v[100];} Tags;
static inline void pair(Tags *t,unsigned key,unsigned val){
    REQUIRE(key<nw&&val<nw);int id=permitted[key];
    if(id<0||t->nb>=100)return;
    if(id<10&&match[val])t->hit=1;
    t->k[t->nb]=key;t->v[t->nb++]=val;
    if(id==10||id==11||id==29||id==30||id==27||id==37)t->physical=1;
}
static void tags(const Tags *t){
    for(int i=0;i<t->nb;i++){putchar('\t');word(t->k[i]);putchar('=');word(t->v[i]);}
    putchar('\n');
}
static void node(int64_t id,int64_t lon,int64_t lat,Tags *t){
    if(!mode&&!t->hit)return;
    if(mode==2&&!contains(id,0))return;
    double x=(ox+gran*lon)*1e-9,y=(oy+gran*lat)*1e-9;
    if(mode==1){
        int i=0;
        while(i<total){Box *b=boxes+i;if(fabs(b->x-x)<b->w&&fabs(b->y-y)<b->h)break;++i;}
        if(i==total)return;
        contains(id,1);if(!t->nb)return;
    }
    if(mode==2){printf("%lld\t%.7f\t%.7f\n",(long long)id,x,y);return;}
    printf("n%lld\t%.7f,%.7f",(long long)id,x,y);tags(t);
}
static void dense(Slice s){
    Field f;Slice i={0},x={0},y={0},a={0};
    while(next(&s,&f)){
        if(f.k==1)i=f.sub;else if(f.k==8)y=f.sub;else if(f.k==9)x=f.sub;else if(f.k==10)a=f.sub;
    }
    int64_t n=0,e=0,w=0;
    while(i.p<i.e){
        n+=zig(get(&i));e+=zig(get(&x));w+=zig(get(&y));
        Tags t;t.hit=t.nb=t.physical=0;
        if(mode!=2)while(a.p<a.e){unsigned k=(unsigned)get(&a);if(!k)break;pair(&t,k,(unsigned)get(&a));}
        node(n,e,w,&t);
    }
}
static void object(Slice s,int kind){
    Field f;Slice k={0},v={0},refs={0},roles={0},types={0};
    int64_t id=0,lat=0,lon=0;
    while(next(&s,&f)){
        if(f.k==1)id=f.value;else if(f.k==2)k=f.sub;else if(f.k==3)v=f.sub;
        else if(kind==1){if(f.k==8)lat=zig(f.value);if(f.k==9)lon=zig(f.value);}
        else if(kind==3&&f.k==8)refs=f.sub;
        else if(f.k==9)refs=f.sub;else if(f.k==8)roles=f.sub;else if(f.k==10)types=f.sub;
    }
    if(mode==3&&!contains(id,0))return;
    Tags t;t.hit=t.nb=t.physical=0;
    if(mode!=2)while(k.p<k.e)pair(&t,(unsigned)get(&k),(unsigned)get(&v));
    if(kind==1){node(zig(id),lon,lat,&t);return;}
    if(!mode&&!t.hit)return;
    if(mode==1){
        /* OSM sorts nodes, ways, then relations. Keep the candidate way
         * IDs in a disjoint namespace even for untagged member ways. */
        int64_t q=0;int found=0;Slice types_copy=types;
        if(kind==4&&!t.physical)return;
        for(Slice r=refs;r.p<r.e;){
            q+=zig(get(&r));
            if(kind==4&&get(&types_copy)!=1)continue;
            if(contains(kind==3?q:-q,0)){found=1;break;}
        }
        if(!found)return;
        if(kind==3)contains(-id,1);
        if(!t.physical)return;
    }
    printf("%c%lld\t",kind==3?'w':'r',(long long)id);
    int64_t q=0;
    while(refs.p<refs.e){
        q+=zig(get(&refs));
        if(kind==4){
            unsigned role=(unsigned)get(&roles);int type=(int)get(&types);REQUIRE(type>=0&&type<=2);
            printf("%c%lld:","nwr"[type],(long long)q);word(role);
        }else printf("%lld",(long long)q);
        if(refs.p<refs.e)putchar(',');
    }
    tags(&t);
}
static void data(Slice s){
    Slice all=s,strings={0};gran=100;oy=ox=0;
    Field f;
    while(next(&s,&f)){
        if(f.k==1)strings=f.sub;
        if(f.k==17)gran=(int)f.value;
        if(f.k==19)oy=(int64_t)f.value;
        if(f.k==20)ox=(int64_t)f.value;
    }
    if(mode!=2)table(strings);
    while(next(&all,&f))if(f.k==2){
        Slice g=f.sub;Field item;
        while(next(&g,&item)){
            if(item.k<1||item.k>4)continue;
            if(mode==2&&item.k>2)continue;
            if(mode==3&&item.k!=3)continue;
            if(item.k==2)dense(item.sub);
            else object(item.sub,item.k);
        }
    }
}
static Byte1 buf[CAP],unzipped[CAP];
int main(int argc,char **argv){
    REQUIRE(argc==4);
    FILE *p=fopen(argv[1],"rb"),*query=fopen(argv[3],"r");REQUIRE(p&&query);
    mode=!strcmp(argv[2],"box")?1:!strcmp(argv[2],"nodes")?2:!strcmp(argv[2],"ways")?3:0;
    if(mode==0){
        char line[512],label[512];
        while(fgets(line,sizeof line,query)){
            if(*line=='#'||*line=='\n')continue;
            Slice s={(Byte1*)line,(Byte1*)line+strlen(line)};
            int n=clean(label,s);REQUIRE(total<512&&n>=4&&n<192);strcpy(phrases[total++],label);
        }
    }else if(mode==1){
        Box b;
        while(fscanf(query,"%lf%lf%lf%lf",&b.x,&b.y,&b.w,&b.h)==4){REQUIRE(total<1024);boxes[total++]=b;}
    }else{long long n;while(fscanf(query,"%lld",&n)==1)contains((int64_t)n,1);}
    fclose(query);Byte1 four[4];
    while(fread(four,1,4,p)==4){
        unsigned h=four[0]*16777216u+four[1]*65536u+four[2]*256u+four[3];
        REQUIRE(h>0&&h<65536&&fread(buf,1,h,p)==h);
        Slice header={buf,buf+h};
        Field f;int use=0;unsigned n=0;
        while(next(&header,&f)){
            if(f.k==1)use=equal(f.sub,"OSMData");
            if(f.k==3)n=f.value;
        }
        REQUIRE(n>0&&n<CAP&&fread(buf,1,n,p)==n);if(!use)continue;
        Slice blob={buf,buf+n};
        while(next(&blob,&f)){
            if(f.k==1)data(f.sub);
            if(f.k==3){
                uLongf raw=CAP;
                REQUIRE(uncompress(unzipped,&raw,f.sub.p,(uLong)(f.sub.e-f.sub.p))==Z_OK);
                data((Slice){unzipped,unzipped+raw});
            }
        }
    }
    fclose(p);fprintf(stderr,"OSM local extraction • %u selected node or way IDs\n",count);
}
