// Validate every buffer and skin with the Khronos glTF validator.
// NODE_PATH=$PWD/.build/v2/gltfcheck/node_modules node V2/src/checkglb.cjs
const fs=require('fs'),path=require('path'),validator=require('gltf-validator'),assert=require('assert/strict');
const base=path.resolve(__dirname,'../deliverables/04_Blender/通用模型');
const fm=path.resolve(__dirname,'../../.build/v2/gpu');
async function run(){
 let err=0;
 for(const n of fs.readdirSync(base).filter(n=>n.endsWith('.glb'))){
    let bin=fs.readFileSync(path.join(base,n)),doc=JSON.parse(bin.subarray(20,20+bin.readUInt32LE(12)).toString());
    assert.equal(doc.buffers[0].uri,undefined);assert(doc.images.every(im=>typeof im.bufferView==='number'&&!im.uri));
    const result=await validator.validateBytes(bin,{uri:n,maxIssues:4000});
    const {messages,numErrors,numWarnings,numInfos,numHints}=result.issues;
    let items={};for(let m of messages){items[m.code]=(items[m.code]||0)+1}
    console.log(n,numErrors,numWarnings,numInfos,numHints,JSON.stringify(items).slice(0,480));
    if(numErrors||numWarnings)console.log(messages.filter(x=>x.severity<=1).slice(0,1));
    fs.writeFileSync(path.join(fm,n.split('_')[0]+'-validator.json'),JSON.stringify(result));
    err+=numErrors+numWarnings;
 }
 assert.equal(err,0)
}
run().catch(e=>{console.error(e);process.exitCode=1})
