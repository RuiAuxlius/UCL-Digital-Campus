// CC0 tevy meshopt+KTX2 to uncompressed GLB for the Blender glTF importer.
// Preserves base-level texture pixels, original skinning weights, UVs and keyframes.
const path = require("node:path"), fs = require("node:fs"), assert = require("node:assert/strict")
const {MeshoptDecoder} = require("meshoptimizer"), {PNG} = require("pngjs")
const assets = path.resolve(__dirname,"../../data/cast")
const basis = path.resolve(__dirname,"node_modules/three/examples/jsm/libs/basis")
const cache = path.resolve(__dirname,"../../tests/cast")
fs.mkdirSync(cache,{recursive:true})
const adapter = path.join(cache, "basis.cjs")
fs.copyFileSync(path.join(basis,"basis_transcoder.js"),adapter)
async function run(){
 const decoder = await require(adapter)({wasmBinary:fs.readFileSync(path.join(basis,"basis_transcoder.wasm"))})
 decoder.initializeBasis()
 await MeshoptDecoder.ready
 function raster(data){
   const file = new decoder.KTX2File(new Uint8Array(data))
   try {
     assert(file.isValid() && file.startTranscoding())
     const width=file.getWidth(),height=file.getHeight()
     const rgba = new Uint8Array(file.getImageTranscodedSizeInBytes(0,0,0,13))
     assert.equal(rgba.length,4*width*height)
     assert(file.transcodeImage(rgba,0,0,0,13,0,-1,-1))
     return PNG.sync.write({width,height,data:Buffer.from(rgba)},{colorType:file.getHasAlpha()?6:2,deflateLevel:4})
   } finally {file.close(); file.delete()}
 }
 for(const name of fs.readdirSync(assets).filter(n=>n.endsWith(".glb") && (!process.argv[2] || n.endsWith(process.argv[2]+".glb")))){
   const input = fs.readFileSync(path.join(assets,name))
   const n = input.readUInt32LE(12)
   const g=JSON.parse(input.subarray(20,20+n).toString())
   const bin=input.subarray(28+n)
   let offset=0, blocks=[]
   const slice = v=>bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength)
   for(const [i,v] of g.bufferViews.entries()){
     const m=v.extensions?.EXT_meshopt_compression, im=g.images.find(x=>x.bufferView===i)
     let data
     if(im){
       assert.equal(im.mimeType,"image/ktx2")
       data=raster(slice(v))
       im.mimeType="image/png"
     }else if(m){
       data=Buffer.alloc(m.count*m.byteStride)
       MeshoptDecoder.decodeGltfBuffer(data,m.count,m.byteStride,slice(m),m.mode,m.filter || "NONE")
       delete v.extensions
     }else{
       assert.equal(v.buffer,0)
       data=slice(v)
     }
     Object.assign(v,{buffer:0,byteOffset:offset,byteLength:data.length})
     const p=Buffer.alloc((4-data.length%4)%4)
     blocks.push(data,p);offset+=data.length+p.length
   }
   g.textures.forEach(t=>{t.source=t.extensions.KHR_texture_basisu.source;delete t.extensions})
   g.buffers=[{byteLength:offset}]
   for(const k of ["extensionsRequired","extensionsUsed"]) g[k]=g[k].filter(t=>t!=="KHR_texture_basisu"&&t!=="EXT_meshopt_compression")
   const str=Buffer.from(JSON.stringify(g)), hdr=Buffer.concat([str, Buffer.alloc((4-str.length%4)%4,32)])
   const header=Buffer.alloc(20),bc=Buffer.alloc(8)
   header.write("glTF");header.writeUInt32LE(2,4);header.writeUInt32LE(28+hdr.length+offset,8);header.writeUInt32LE(hdr.length,12);header.write("JSON",16)
   bc.writeUInt32LE(offset);bc.write("BIN",4)
   fs.writeFileSync(path.join(cache,name),Buffer.concat([header,hdr,bc,...blocks]))
   console.log(name,offset)
 }
}
run().catch(err=>{console.error(err);process.exitCode=1})
