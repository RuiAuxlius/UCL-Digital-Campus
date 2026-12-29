// Save a completed synchronous state in three standard forms. Field grids
// are ordered by increasing local Y, then X. A snapshot is read-only.
#pragma once
#include "offscreen.hpp"
#include <locale>
#include <cstdio>
#include <cmath>
#include <sstream>
namespace UCL {
static string digits(int d,int n=2){
 stringstream s;s<<setfill('0')<<setw(n)<<d;return s.str();
}
static string dateISO(Inputs a){
 int month=1,d=a.day;
 int days[]={31,28+int(leap(a.year)),31,30,31,30,31,31,30,31,30,31};
 while(month<12&&d>days[month-1]){d-=days[month-1];month++;}
 return to_string(a.year)+"-"+digits(month)+"-"+digits(d);
}
static string clockISO(float utc){
 int mins=int(floor(utc*60+.00011f))%1440;
 return digits(mins/60)+":"+digits(mins%60);
}
static string exportDescription(const Field& f,const string& source){
 auto& e=f.e;auto& h=e.head;auto& a=e.inputs;
 auto s=solar(a);
 auto v=e.uniform;
 ostringstream q;
 q.imbue(locale::classic());q<<setprecision(12);
 q<<"{\n  \"format\": \"UCL.Field.1\",\n  \"district\": \""<<e.region<<"\",\n";
 q<<"  \"projection\": {\"origin_lat\": "<<latitude<<", \"origin_lon\": "<<longitude<<", \"axis_Y_bearing\": 55.7, \"bottom_left_xy\": ["<<h.x<<","<<h.y<<"], \"datum\": \"Quad local floor, metres\"},\n";
 q<<"  \"grid\": {\"nx\": "<<v.n.x<<", \"ny\": "<<v.n.y<<", \"nz\": "<<v.n.z<<", \"dx\": "<<h.dx<<", \"w\": "<<h.w<<", \"h\": "<<h.h<<", \"ds\": "<<h.ds<<", \"plane_centre_m\": "<<f.plane<<"},\n";
 q<<"  \"forcing\": {\"date\": \""<<dateISO(a)<<"\", \"utc_h\": "<<a.utc<<", \"day_of_year\": "<<a.day<<", \"source\": \""<<source<<"\", \"wind_10m_ms\": "<<a.wind<<", \"from_deg\": "<<a.from<<", \"cloud\": "<<a.cloud<<", \"trees\": "<<a.canopy<<", \"outside_C\": "<<a.ext<<", \"inside_C\": "<<a.room<<", \"ground_C\": "<<a.ground<<", \"insulation_m\": "<<a.insulation<<", \"DNI\": "<<s.DNI<<", \"DHI\": "<<s.DHI<<"},\n";
 q<<"  \"sun\": {\"bearing_deg\": "<<s.bearing<<", \"altitude_deg\": "<<s.elev<<", \"toward_local\": ["<<s.beam.x<<","<<s.beam.y<<","<<s.beam.z<<"]},\n";
 q<<"  \"state\": {\"steps\": "<<e.ticks<<", \"tau\": "<<a.tau<<", \"alarms\": "<<e.alarms()<<", \"wind_s\": "<<e.fluidTime<<", \"heat_s\": "<<e.thermalTime<<", \"day_progress\": "<<f.completedSky<<", \"day_intervals\": "<<f.skyIntervals<<"},\n";
 q<<"  \"facades\": {\"samples\": "<<e.wallCount<<", \"step_m\": "<<.5f*h.dx<<", \"format\": \"UCLWLL01\"},\n";
 q<<"  \"assembly\": [";
 for(int j=0;j<(e.wallCount?12:10);j++){
  if(j)q<<",";
  auto m=catalog(a.insulation)[j];
  q<<"{\"surface\":\""<<matnames[j]<<"\",\"absorptivity\":"<<m.surface.x<<",\"emissivity\":"<<m.surface.y<<",\"h_back\":"<<m.surface.z<<",\"layers_d_k_rhoCp\":[";
  for(int k=0;k<8;k++){
   if(k)q<<",";
   q<<"["<<(k<4?m.dim0[k]:m.dim1[k-4])<<","<<(k<4?m.k0[k]:m.k1[k-4])<<","<<(k<4?m.cap0[k]:m.cap1[k-4])<<"]";
  }
  q<<"]}";
 }
 q<<"],\n  \"interpretation\": \"Urban microclimate scenarios. Elevations and surface assemblies inferred. Separate thickness balances on top surfaces and optional wall planes. Boundary setpoints for indoor air. Constant cloud fraction over daily calculation.\",\n";
 q<<"  \"credit\": \"PROJECT UCL | © OpenStreetMap contributors ODbL 1.0 | © Environment Agency copyright and/or database right | Contains OS data © Crown copyright and database right OGL 3.0\"\n}";
 return q.str();
}
static void exportCSV(const Field& f,fs target){
 ofstream out(target);require(out.good(),"Measurement table cannot be opened");
 out.imbue(locale::classic());out<<fixed<<setprecision(6);
 auto& e=f.e;auto& h=e.head;auto n=e.uniform.n;
 out<<"x_m,y_m,plane_m,solid,vx_ms,vy_ms,vz_ms,speed_ms,density_ratio,roof_m,crown_m,material,sky_fraction,sun_transmittance,beam_Wm2,diffuse_Wm2,shortwave_Wm2,daily_equivalent_h,daily_kWhm2,surface_C,back_flux_Wm2,front_flux_Wm2,convection_Wm2K";
 for(int i=0;i<8;i++)out<<",T"<<i+1<<"_C";
 out<<"\n";
 for(unsigned y=0;y<n.y;y++)for(unsigned x=0;x<n.x;x++){
  auto a=f.probe({h.x+h.dx*(x+.5f),h.y+h.dx*(y+.5f)});
  auto& q=a.panel;auto& t=a.distribution;
  out<<a.xy.x<<','<<a.xy.y<<','<<a.slice<<','<<int(a.solid)<<',';
  if(a.solid)out<<",,,,,";
  else out<<a.velocity.x<<','<<a.velocity.y<<','<<a.velocity.z<<','<<a.speed()<<','<<a.velocity.w<<',';
  out<<a.height<<','<<a.crown<<','<<matnames[a.mat]<<','<<a.svf<<','<<q.rad.w<<','<<q.rad.x<<','<<q.rad.y<<','<<q.rad.z<<',';
  if(f.completedSky==f.skyIntervals)out<<a.day.y<<','<<a.day.z<<',';
  else out<<",,";
  out<<q.state.x<<','<<q.state.y<<','<<q.state.z<<','<<q.state.w;
  for(int i=0;i<8;i++)out<<','<<(i<4?t.outer[i]:t.inner[i-4]);
  out<<"\n";
 }
 require(out.good(),"Incomplete climate CSV");
}
static void writeSensors(const Field& f,fs path,Probe a,Probe b){
 ofstream out(path);require(out.good(),"Sensor table cannot be opened");
 out.imbue(locale::classic());out<<fixed<<setprecision(7);
 out<<"key,kind,facade_id,x_m,y_m,z_m,normal_deg,air_z_m,air_available,vx_ms,vy_ms,vz_ms,material,sky_fraction,sun_transmittance,direct_Wm2,indirect_Wm2,total_Wm2,equiv_hours,daily_kWhm2,surface_C,rear_Wm2,front_Wm2,h_Wm2K";
 for(int i=1;i<=8;i++)out<<",T"<<i<<"_C";
 out<<"\n";
 for(int j=0;j<2;j++){
  const Probe& v=j?b:a;if(!v.valid)continue;
  out<<(j?'B':'A')<<','<<(v.facade>=0?"wall":"top")<<',';
  if(v.facade>=0)out<<v.facade;
  out<<','<<v.xy.x<<','<<v.xy.y<<','<<v.height<<',';
  if(v.facade>=0)out<<v.outward;
  out<<','<<v.slice<<','<<int(!v.solid)<<',';
  if(v.solid)out<<",,,";
  else out<<v.velocity.x<<','<<v.velocity.y<<','<<v.velocity.z<<',';
  out<<matnames[v.mat]<<','<<v.svf<<','<<v.panel.rad.w<<','<<v.panel.rad.x<<','<<v.panel.rad.y<<','<<v.panel.rad.z<<',';
  if(f.completedSky==f.skyIntervals)out<<v.day.y<<','<<v.day.z<<',';else out<<",,";
  out<<v.panel.state.x<<','<<v.panel.state.y<<','<<v.panel.state.z<<','<<v.panel.state.w;
  for(int i=0;i<8;i++)out<<','<<(i<4?v.distribution.outer[i]:v.distribution.inner[i-4]);
  out<<'\n';
 }
 out.flush();require(out.good(),"Incomplete sensor export");
}
// The light snapshot includes the whole three-dimensional velocity field,
// plus exact topography, temperatures, sky fluxes and daily integrals.
static void snapshot(const Field& f,fs out,const string& source){
 std::filesystem::create_directories(out);
 auto& e=f.e;
 {ofstream o(out/"conditions.json");o<<exportDescription(f,source);require(o.good(),"Metadata write failed");}
 exportCSV(f,out/"samples.csv");
 ofstream b(out/"state.field",ios::binary);
 require(b.good(),"Field buffer write failed");
 b.write("UCLFLD01",8);
 for(auto v:{e.terrain,e.mask,e.flow,e.cal,e.heat,e.svf,f.energy})
  b.write(static_cast<const char*>(v.contents),v.length);
 b.flush();require(b.good(),"Field buffer incomplete");
 if(e.wallCount){
  ofstream w(out/"facades.field",ios::binary);
  require(w.good(),"Wall data cannot be opened");
  w.write("UCLWLL01",8);
  for(auto v:{e.wallRows,e.wallCal,e.wallHeat,e.wallSVF,f.wallEnergy})
   w.write(static_cast<const char*>(v.contents),v.length);
  w.flush();require(w.good(),"Wall data incomplete");
 }
}
}
