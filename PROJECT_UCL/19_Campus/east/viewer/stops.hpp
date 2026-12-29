// Public paths only. Each stop uses the location and viewing direction of a
// specific exported Blender frame, in the separate east campus metric grid.
static size_t mainViews=0;
static void addLandings(){
    mainViews=marks.size();
    struct Stop{int key,walk,frame;const char* title;};
    const Stop stops[]={
        {201,90,1,"Marshgate   /   南段河岸"},
        {202,90,655,"Marshgate   /   临河步道"},
        {203,90,1600,"Thornton Bridge   /   西岸桥头"},
        {204,90,2537,"Thornton Bridge   /   水上视野"},
        {205,90,3360,"Thornton Bridge   /   东岸桥头"},
        {206,91,365,"Iron Bridge   /   桥中"},
        {207,91,1250,"Iron Bridge   /   西岸转角"},
        {208,92,455,"Marshgate   /   临河入口"},
        {209,93,220,"One Pool Street   /   北门前庭"}
    };
    for(const auto& s:stops)for(const auto& t:walks){
        if(t.key==s.walk&&t.frames.size()>=s.frame)
           marks.push_back({s.key,s.title,t.frames[s.frame-1]});
    }
    fprintf(stderr,"Added %zu path stops from %zu routes.\n",marks.size()-mainViews,walks.size());
}
