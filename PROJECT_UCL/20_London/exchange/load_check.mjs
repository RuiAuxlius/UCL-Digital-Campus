/** Independent static scene graph smoke test with the project's local Three.js loader.
 * Mesh attributes, transforms and bounds are parsed by Three.js. This is not a browser.
 * No image renderer: only the JPEG headers are inspected here. validate.py reads the pixels.
 */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {GLTFLoader} from '../tools/transcode/node_modules/three/examples/jsm/loaders/GLTFLoader.js';
import {Box3,REVISION} from '../tools/transcode/node_modules/three/build/three.module.js';
globalThis.self=globalThis;
globalThis.createImageBitmap=async blob=>{
    const b=Buffer.from(await blob.arrayBuffer());
    assert.equal(b.readUInt16BE(0),0xffd8);
    for(let i=2;i<b.length;){
        assert.equal(b[i],0xff);
        const marker=b[i+1];
        if([0xc0,0xc1,0xc2].includes(marker)){
            const width=b.readUInt16BE(i+7),height=b.readUInt16BE(i+5);
            assert(width>0&&height>0);
            return {width,height,close(){}};
        }
        i+=2+b.readUInt16BE(i+2);
    }
    throw new Error('No JPEG size');
};
const raw=process.argv.slice(2);
const field=raw[0]==='--field';
if(field)raw.shift();
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../17_Exports/London',field?'Field':'.');
const index=JSON.parse(fs.readFileSync(path.resolve(root,'index.json'),'utf8'));
const proofs=['B01','B05','B06','B07','B10','B11','B13','E02','E03','L01'];
const paths=raw.length?raw:index.parts.filter(p=>field||proofs.includes(p.part.split('_')[0])).map(p=>path.resolve(root,p.file));
async function check(asset){
    const b=fs.readFileSync(asset);
    const data=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
    assert.equal(data.buffers.length,1);
    assert(!data.buffers.some(x=>x.uri));
    assert(!(data.images||[]).some(x=>x.uri));
    assert(!data.extensionsUsed);
    const report=JSON.parse(fs.readFileSync(path.resolve(path.dirname(asset),'index.json'),'utf8')).parts.find(r=>r.file===path.basename(asset));
    assert.equal(report.bytes,b.length);
    const bytes=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);
    const {scene}=await new GLTFLoader().parseAsync(bytes,'');
    scene.updateMatrixWorld(true);
    const used=new Set();let draws=0,placed=0,stored=0;
    scene.traverse(obj=>{
        assert(obj.matrixWorld.elements.every(Number.isFinite));
        if(!obj.isMesh)return;
        draws++;
        assert(obj.geometry.index);
        const count=obj.geometry.index.count/3;
        placed+=count;
        if(!used.has(obj.geometry)){
            stored+=count;used.add(obj.geometry);
            const p=obj.geometry.getAttribute('position');
            assert(p&&p.count>0);
            if(obj.material.map){assert(obj.geometry.getAttribute('uv'));assert(obj.material.map.image.width);}
        }
    });
    assert.equal(stored,report.triangles);
    assert.equal(placed,report.placedTriangles);
    const bounds=new Box3().setFromObject(scene);
    assert(!bounds.isEmpty());
    const lo=bounds.min.toArray(),hi=bounds.max.toArray();
    for(let j=0;j<3;j++){
        assert(lo[j]>=report.boundsGlTF[0][j]-.001);
        assert(hi[j]<=report.boundsGlTF[1][j]+.001);
    }
    const out={file:report.file,sha256:report.sha256,threeRevision:REVISION,triangles:stored,placedTriangles:placed,
      uniqueGeometries:used.size,meshObjects:draws,worldBounds:[lo,hi].map(v=>v.map(x=>Number(x.toFixed(4))))};
    console.log('OK',report.file,draws,'objects',used.size,'geometries',placed,'placed triangles');
    return out;
}
const out=[];
for(const asset of paths){out.push(await check(asset));if(global.gc)global.gc();}
if(!raw.length)fs.writeFileSync(path.join(root,'load_check.json'),JSON.stringify(out,null,1)+'\n');

