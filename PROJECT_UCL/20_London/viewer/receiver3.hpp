// A reflected sample can affect the composite only when the primary ray
// first lands on a wet surface. light() restricts it to [-.185, .21] m.
// Look for blocked receiver rays in the existing opaque depth hierarchy.
// Only invoked for walking surfaces. Handles steep pitch and a rolled camera.
// The function is included inside Cover3 after the declaration of Layer.
bool receiverEnabled=true;
int denied=0;
void restrictWater(const Shot& shot){
    constexpr int X=Layer::X,Y=Layer::Y;
    denied=0;
    if(shot.eye.z<.49f||W<864||!main.count)return;
    float d[4];
    for(int j=0;j<4;j++){
        const auto v=shot.inv.columns[j];
        d[j]=v.z-shot.eye.z*v.w;
        if(!std::isfinite(d[j]))return;
    }
    // Perspective projection: dz for one unit of clip.w, independent of z/w.
    if(fabsf(d[2])>.0025f)return;
    float edge=shot.eye.z-.288f;
    float margin=fabsf(d[0])*(1.3f/X)+fabsf(d[1])*(1.3f/Y)+fabsf(d[2])+.002f;
    // Interpolation and distortion of the five-tap mirror in contact().
    // Keep a further two columns and three rows (beyond hides' own rim).
    // Any uncovered or uncertain cell in the support keeps the sample.
    alignas(64) uint8_t horizontal[Y][X]={};
    for(int y=0;y<Y;y++){
        float threshold=margin-d[3]-d[1]*(2.f*(y+.5f)/Y-1.f);
        auto near=main.z[0][y];
        uint8_t row[X]={};
        for(int x=0;x<X;x++){
            float b=threshold-d[0]*(2.f*(x+.5f)/X-1.f);
            row[x]=near[x]*edge>b;
        }
        for(int x=2;x<X-2;x++)horizontal[y][x]=row[x-2]&row[x-1]&row[x]&row[x+1]&row[x+2];
    }
    for(int y=3;y<Y-3;y++)for(int x=2;x<X-2;x++){
        if(horizontal[y-3][x]&horizontal[y-2][x]&horizontal[y-1][x]&horizontal[y][x]&
           horizontal[y+1][x]&horizontal[y+2][x]&horizontal[y+3][x]){
            water.z[0][y][x]=2.f;
            denied++;
        }
    }
    if(denied&&!water.count)water.count=1;
}
