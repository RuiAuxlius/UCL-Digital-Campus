// Extra stops use the nearest stable landing in a physical route. Each
// coordinate and camera orientation is taken from one real animation frame.
static size_t mainViews=0;
static void addLandings(){
    mainViews=marks.size();
    struct Landing {int id;const char* match;float z;const char* label;};
    static const Landing stops[]={
        {201,"lower commons",-5.80,"Student Centre   /   B2   静思室"},
        {202,"lower commons",-2.11,"Student Centre   /   B1   学习区"},
        {203,"Gordon Street to the Japanese Garden",1.65,"Student Centre   /   G   门厅"},
        {204,"rising through the atrium",4.69,"Student Centre   /   M   夹层"},
        {205,"rising through the atrium",8.83,"Student Centre   /   1   学习区"},
        {206,"rising through the atrium",12.70,"Student Centre   /   2   安静学习区"},
        {207,"rising through the atrium",16.56,"Student Centre   /   3   咖啡区"},
        {208,"rising through the atrium",20.40,"Student Centre   /   4   屋顶露台"},
        {211,"Malet Place to the Research Grid",1.94,"Science Library   /   G   服务台"},
        {212,"Malet Place to the Research Grid",5.55,"Science Library   /   1   生命科学"},
        {213,"Malet Place to the Research Grid",9.15,"Science Library   /   2   医学"},
        {214,"Malet Place to the Research Grid",12.75,"Science Library   /   3   数学"},
        {215,"Malet Place to the Research Grid",16.38,"Science Library   /   4   Research Grid"},
        {221,"street to archaeology library",2.11,"Archaeology   /   G   入口"},
        {222,"street to archaeology library",6.30,"Archaeology   /   1   楼梯平台"},
        {223,"street to archaeology library",9.62,"Archaeology   /   2   楼梯平台"},
        {224,"street to archaeology library",12.94,"Archaeology   /   3   楼梯平台"},
        {225,"street to archaeology library",16.26,"Archaeology   /   4   楼梯平台"},
        {226,"street to archaeology library",19.58,"Archaeology   /   5   图书馆"},
        {231,"three-level study stair",1.69,"Newsam Library   /   下层"},
        {232,"three-level study stair",5.53,"Newsam Library   /   中层"},
        {233,"three-level study stair",9.32,"Newsam Library   /   上层"},
        {241,"Membership to Flaxman",2.32,"Main Library   /   入口"},
        {242,"Membership to Flaxman",7.07,"Main Library   /   Flaxman Gallery"},
        {243,"Portico to Donaldson",8.19,"Main Library   /   Donaldson 阅览室"},
        {251,"lodge to collection",2.37,"Cruciform   /   门厅"},
        {252,"lodge to collection",-.85,"Cruciform   /   地下学习中心"}
    };
    for(const auto& stop:stops){
        for(const auto &walk:walks){
            if(walk.title.find(stop.match)==string::npos)continue;
            int best=-1,run=0,longest=0;
            for(int i=0;i<walk.frames.size();i++){
                run=fabsf(walk.frames[i].eye.z-stop.z)<.075f?run+1:0;
                if(run>longest){longest=run;best=i-run/2;}
            }
            if(best>=0&&longest>6){
                marks.push_back({stop.id,stop.label,walk.frames[best]});
            }
            break;
        }
    }
    fprintf(stderr,"Added %zu floor stops from %zu routes.\n",marks.size()-mainViews,walks.size());
}
