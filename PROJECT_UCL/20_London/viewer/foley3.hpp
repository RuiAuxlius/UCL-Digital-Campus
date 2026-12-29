// Included inside ucl_sound3. All source clips are prepared offline by
// score/walk_banks.py. Allocation, validation and disk access precede play.
struct AcousticBank {
    static constexpr unsigned limit=144;
    struct Piece {
        std::vector<int16_t> data;
        unsigned count=0;
        float mono(unsigned n)const noexcept{return data[n]*(1.f/32768.f);}
        Stereo stereo(unsigned n)const noexcept{return {mono(n*2),mono(n*2+1)};}
    };
    std::array<Piece,limit> pieces;
    std::array<unsigned,7> start{};
    static std::unique_ptr<AcousticBank> read(const std::string& file){
        std::ifstream input(file,std::ios::binary|std::ios::ate);
        if(!input)return {};
        auto size=input.tellg();
        if(size<=16||size>58*1024*1024)return {};
        input.seekg(0);
        char head[8];uint32_t count,rate;
        auto get=[&](uint32_t& v){return bool(input.read(reinterpret_cast<char*>(&v),4));};
        if(!input.read(head,8)||memcmp(head,"S3AC0001",8)||!get(count)||!get(rate)
           ||rate!=48000||count<9||count>limit)return {};
        auto b=std::make_unique<AcousticBank>();unsigned prev=0;
        for(unsigned i=0;i<count;i++){
            uint32_t k,n;
            if(!get(k)||!get(n)||k>5||k<prev||k>prev+1)return {};
            if(i<3?(k!=i||n<24000||n>4800000):(k<3||n<2048||n>28000))return {};
            if(k!=prev)b->start[k]=i;
            auto& piece=b->pieces[i];
            piece.count=n;piece.data.resize(n*(k<3?2:1));
            if(!input.read(reinterpret_cast<char*>(piece.data.data()),piece.data.size()*2))return {};
            prev=k;
        }
        if(prev!=5||input.tellg()!=size)return {};
        for(unsigned j=0;j<6;j++)if(b->pieces[b->start[j]].count==0)return {};
        b->start[6]=count;
        return b;
    }
};
struct Soundwalk {
    using Clip=AcousticBank::Piece;
    struct Contact {
        const Clip* sole=nullptr;
        float progress=0,speed=1,gain=0,pan=0;
        Stereo next()noexcept{
            if(!sole)return {};
            unsigned i=unsigned(progress);
            if(i+1>=sole->count){sole=nullptr;return {};}
            float s=mix(sole->mono(i),sole->mono(i+1),progress-i)*gain;
            progress+=speed;
            return {s*(1.f-pan),s*(1.f+pan)};
        }
    };
    std::unique_ptr<AcousticBank> bank;
    std::array<unsigned,3> offset{};
    Random rng{0x61d9c3a7};
    unsigned last=0;
    Contact contacts[3];
    float streetL=0,streetR=0,breeze=0;
    bool load(const std::string& path,int seed=0){
        for (auto& c:contacts)c=Contact{};
        streetL=streetR=0;last=0;
        bank=AcousticBank::read(path);
        if(!bank)return false;
        for(int i=0;i<3;i++)offset[i]=uint32_t(seed*33731u+67163u*i)%(2*bank->pieces[i].count);
        rng.s^=uint32_t(seed)*314159u;
        return true;
    }
    void step(const std::array<float,Count>& p,unsigned n)noexcept{
        if(!bank)return;
        bool wood=rng.between(0,1)<.87f*p[Room]*sat(.22f+.72f*p[Quiet]+.72f*p[Stage]);
        bool stair=rng.between(.02f,1.f)<sat(.153f+.95f*p[Riser]+.46f*p[Room]);
        int palette=wood?5:stair?4:3;
        auto& first=bank->start;
        unsigned lo=first[palette],num=first[palette+1]-lo;
        unsigned i=lo+unsigned(rng.between(0,float(num)))%num;
        if(i==last)i=lo+(i-lo+1)%num;
        last=i;
        Contact& c=contacts[n%3];
        c.sole=&bank->pieces[i];c.progress=0;
        c.speed=rng.between(.91f,1.034f)*(n%2?1.019f:.989f);
        c.gain=.0223f*rng.between(.74f,1.13f)*(n%2?.953f:1.016f)*
               (1.f-.43f*p[Quiet]-.16f*p[Stage]-.21f*p[Flakes]);
        c.pan=(n%2?1.f:-1.f)*rng.between(.09f,.235f);
    }
    Stereo padding()noexcept{
        Stereo x{};
        for(auto& c:contacts)x+=c.next();
        return x;
    }
    Stereo layer(unsigned track)noexcept{
        auto &k=offset[track];const auto& clip=bank->pieces[track];
        unsigned base=k>>1;
        auto a=clip.stereo(base);
        if(k&1){
            a+=clip.stereo(base+1==clip.count?0:base+1);
            a=a*.5f;
        }
        if(++k==2*clip.count)k=0;
        return a;
    }
    static Stereo angle(Stereo x,float f)noexcept{return {x.l*(1.f-f),x.r*(1.f+f)};}
    Stereo landscape(const std::array<float,Count>& p)noexcept{
        if(!bank)return {};
        auto street=layer(0),grove=layer(1),water=layer(2);
        // Occlusion dulls the distant crowd behind the colonnade, while
        // social spaces open onto another part of the sound field.
        float focus=sat(p[Street]*.74f+p[Social]*.56f);
        float alpha=.048f+.143f*focus;
        streetL+=alpha*(street.l-streetL);streetR+=alpha*(street.r-streetR);
        float city=.0089f*p[City]+.0113f*p[Street]+.0157f*p[Social];
        Stereo base=angle({streetL,streetR},.31f*p[RoadPan]+.27f*p[SocialPan])*city;
        base+=angle(grove,p[TreePan]*.471f)*(.0108f*p[Birds]);
        base+=angle(water,p[RiverPan]*.51f)*(.0132f*p[River]);
        return base;
    }
};
