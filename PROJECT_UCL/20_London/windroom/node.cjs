// Common JS adapter solely for offline checkpoints, numerical tests and packaging.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const W=path.join(__dirname,'../tmp/Wind')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8')
const site=JSON.parse(read('site.json'))
function load(names,out){
 const code=names.map(n=>read(n+'.js')).join('\n;\n')
 return vm.runInThisContext('(()=>{'+code+'\nreturn {'+out+'}})()')
}
function fabric(detail=false){
 const f=fs.readFileSync(path.join(W,'grid.bin')),data={}
 const forms={'<f4':Float32Array,'|u1':Uint8Array,'<u2':Uint16Array}
 for(let [k,[offset,length,format]] of Object.entries(site.archive.shape))
  data[k]=new forms[format](f.buffer,f.byteOffset+offset,length)
 if(detail){
  const cfg=JSON.parse(fs.readFileSync(path.join(W,'detail.grid.json')))
  return {...site,...data,...cfg,flags:Uint8Array.from(fs.readFileSync(path.join(W,'detail.flags')))}
 }
 return {...site,...data}
}
module.exports={W,load,fabric,site}
if(require.main===module){
 const {Flow}=load(['kernel','wind'],'Flow'),g=fabric(),b=new Flow(g)
 const out=process.argv[3],n=+process.argv[2]||8
 b.reset(+(process.argv[4]||3.7),+(process.argv[5]||230.))
 const t=performance.now()
 for(let i=1;i<=n;i++){
  b.step()
  if(!(i%150)||i===n)console.log(i,((performance.now()-t)/i).toFixed(1)+' ms/step',b.stats)
 }
 if(out){
  let a=b.measures()
  fs.writeFileSync(path.join(W,out),Buffer.from(a.buffer))
  fs.writeFileSync(path.join(W,out+'.json'),JSON.stringify({dir:b.from,speed:b.speed,dt:b.dt,n,stats:b.stats},null,1))
 }
}
