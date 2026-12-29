// Independent, offline Khronos validator. Every issue remains enabled.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),validator=require('gltf-validator');
const args=process.argv.slice(2);
const field=args[0]==='--field';
if(field)args.shift();
const out=path.resolve(__dirname,'../../17_Exports/London',field?'Field':'.');
const paths=args.length ? args.map(p=>path.resolve(p)) :
    JSON.parse(fs.readFileSync(path.join(out,'index.json'),'utf8')).parts.map(p=>path.join(out,p.file));
const reports=[];
(async()=>{
  for(const p of paths){
    const file=path.basename(p),bytes=fs.readFileSync(p);
    const sha256=crypto.createHash('sha256').update(bytes).digest('hex');
    const data=await validator.validateBytes(bytes,{format:'glb',uri:file,maxIssues:1000});
    const {numErrors,numWarnings,numHints,numInfos,messages,truncated}=data.issues;
    const stats={file,sha256,version:data.validatorVersion,numErrors,numWarnings,numHints,numInfos,truncated,codes:{}};
    for(const msg of messages)stats.codes[msg.code]=(stats.codes[msg.code]||0)+1;
    console.log(file,numErrors,'errors',numWarnings,'warnings',numHints,'hints',numInfos,'info',stats.codes);
    if(numErrors||numWarnings||truncated){process.exitCode=1;console.log(messages.filter(x=>x.severity<2).slice(0,4));}
    reports.push(stats);
    if (global.gc) global.gc();
  }
  if(!args.length)fs.writeFileSync(path.join(out,'khronos.json'),JSON.stringify(reports,null,1)+'\n');
})().catch(e=>{console.error(e);process.exitCode=1;});

