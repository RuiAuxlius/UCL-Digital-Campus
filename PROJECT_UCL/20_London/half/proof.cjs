// Offline binary and synchronisation checks. No server, no DOM or GPU.
"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),zlib=require("node:zlib"),path=require("node:path");
const crypto=require("node:crypto");
global.window={};
require("../stage/vectors.js");
require("./piano.js");
require("./section.js");
const m=window.SECTION,grid=JSON.parse(fs.readFileSync(path.join(__dirname,"half-fit.json")));
const raw=zlib.gunzipSync(Buffer.from(window.BLOB,"base64"));
assert.equal(raw.length,m.vertices*24+m.triangles*12+4*m.map[0]*m.map[1]);
assert.equal(crypto.createHash("sha256").update(raw).digest("hex"),m.sha256);
const tri=new Uint32Array(raw.buffer,raw.byteOffset+24*m.vertices,m.triangles*3);
const seen=new Map(),vec=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
for(let i=0;i<m.vertices;i++){
 const k=raw[i*24+15];seen.set(k,(seen.get(k)||0)+1);
 let x=vec.getFloat32(i*24,true),y=vec.getFloat32(i*24+4,true),z=vec.getFloat32(i*24+8,true);
 assert(Math.abs(x)<7&&Math.abs(y)<2&&z>=-.23&&z<2.2);
 if(k>=21&&k<=108)assert(Math.abs(m.keys[k][0]-x)<.0121);
}
for(let j=0;j<tri.length;j+=3){
 const tag=raw[24*tri[j]+15];
 for(let k=0;k<3;k++){
   assert(tri[j+k]<m.vertices);assert.equal(raw[24*tri[j+k]+15],tag)
 }
}
assert.equal(m.stations.length,15);assert.equal(m.repeaters.length,80);
const lights="abcdef bc abdeg abcdg bcfg acdfg acdefg abc abcdefg abcdfg".split(" ");
for(let b=0;b<80;b++){
 const bar=(b>>2)+1,step=b%4+1;
 const display=[Math.floor(bar/10),bar%10,step].flatMap((d,i)=>[..."abcdefg"].map(s=>Number(lights[d].includes(s))));
 for(let k=0;k<m.repeaters[b].length;k++)assert(seen.get(121+k)>12);
 assert.deepEqual(m.repeaters[b],display)
}
let count=0,maxError=0,whites=0;
for(let pitch=21;pitch<=108;pitch++){
 assert(seen.get(pitch)>8);
 if(!m.keys[pitch][1])whites++;
 for(const [time,dur,vel,part]of m.events[pitch]){
   const a=window.BT.curve(m.tracks[pitch],time*24+1),goal=m.keys[pitch][2]*(.924+Math.min(.076,vel*.001));
   maxError=Math.max(maxError,Math.abs(a-goal));
   assert([0,1].includes(part)&&time>0&&time<60&&dur>0);
   count++;
 }
}
assert.equal(count,198);assert.equal(count,grid.attacks);assert.equal(whites,52);assert.equal(grid.overlap_pairs,0);assert(maxError<.00004);
let lowest=1,peaks=0,roots=[];
for(let q of window.SAMPLES){
 const bytes=Buffer.from(q.s,"base64");assert(bytes.length>32000);
 const d=new Int16Array(bytes.buffer,bytes.byteOffset,bytes.length/2);
 let mx=0,sum=0;
 for(const v of d){mx=Math.max(mx,Math.abs(v));sum+=v*v}
 const rms=Math.sqrt(sum/d.length)/32768;
 assert(mx<32767&&rms>.002&&Math.abs(q.m-q.k)<.84);roots.push(q.k);
 lowest=Math.min(rms,lowest);peaks=Math.max(mx/32768,peaks)
}
const out={sha256:m.sha256,positions:m.vertices,triangles:m.triangles,occlusion_map:m.map,stations:grid.stations.length,keys:88,whites,accidentals:88-whites,attacks:count,physical_travel_mm:grid.keystroke_range_mm,max_attack_error_rad:maxError,repeaters:6,display_states:m.repeaters.length,audio_sample_roots:roots,min_sample_rms:lowest,peak_sample:peaks};
console.log(JSON.stringify(out,null,1));
if(process.argv.includes("--check"))assert.deepEqual(JSON.parse(fs.readFileSync(path.join(__dirname,"data-check.json"))),out);
else fs.writeFileSync(path.join(__dirname,"data-check.json"),JSON.stringify(out,null,2)+"\n");
