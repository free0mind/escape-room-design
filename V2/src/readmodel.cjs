/* Load the actual binary files with a second engine in an offline page.
   All paths are intercepted in memory, including the import map. */
const {run,href,check,out,assert,wait}=require('./proofsites.cjs');
const fs=require('fs'),path=require('path');
let here=path.join(check,'../gpu'),files=path.join(out,'04_Blender/通用模型'),three=path.join(check,'../gltfcheck/node_modules/three');
const markup=`<!doctype html><html><style>body{margin:0}</style>
<script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>
<script type="module">
import * as T from 'three';
import {GLTFLoader} from '/examples/jsm/loaders/GLTFLoader.js';
import {RoomEnvironment} from '/examples/jsm/environments/RoomEnvironment.js';
const draw=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
draw.setSize(innerWidth,innerHeight);draw.setClearColor('#263433');document.body.append(draw.domElement);
const room=new T.PMREMGenerator(draw).fromScene(new RoomEnvironment(),.022);
window.sample=async function(k,src){
 const glb=await new GLTFLoader().loadAsync(src);
 const scene=glb.scene;scene.environment=room.texture;scene.environmentIntensity=1.24;
 let lite=new T.HemisphereLight(0xe1eeee,0x99835f,1.06);scene.add(lite);
 for(let [n,q,x,y,z]of [[0xffebd9,2.21,-2,4,1],[0xb2ddf3,.75,2,1,-1]]){
    let l=new T.DirectionalLight(n,q);l.position.set(x,y,z);scene.add(l)
 }
 let trio=0, skins=new Set(),n=0,refs=new Set(),joints=new Set(),assets=[],cameras=[];
 scene.traverse(el=>{
   if(el.userData.asset)assets.push(el.userData.asset);
   if(el.isBone)joints.add(el);
   if(el.isMesh){
      n++;trio+=el.geometry.index.count/3;
      if(el.skeleton)skins.add(el.skeleton);
      if(el.material.map)refs.add(el.material.map.uuid);
      if(el.material.normalMap)refs.add(el.material.normalMap.uuid);
   }
   if(el.isCamera)cameras.push(el);
 });
 let cam=new T.PerspectiveCamera(32,innerWidth/innerHeight,.02,160);
 const mixer=new T.AnimationMixer(scene);
 let bounds=new T.Box3().setFromObject(scene,true),mid=bounds.getCenter(new T.Vector3()),ext=bounds.getSize(new T.Vector3());
 let radius=Math.max(ext.x*innerHeight/innerWidth,ext.y,ext.z)*2.36;
 if(k==='ST12'){cam.position.set(-10.6,23.77,11.81);mid.set(0,.6,0)}
 else if(k==='CAST'){cam.position.set(.03,1.42,6.68);mid.set(0,1.235,0)}
 else if(k==='DESK'){cam.position.set(0,12.16,8.78);mid.y=.1}
 else{cam.position.set(-1.36,1.65,-3.14);mid.set(0,.52,0)}
 cam.lookAt(mid);cam.updateProjectionMatrix();
 const all=[];
 function drawView(tag,camera){
    scene.updateMatrixWorld(true);
    scene.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false});
    draw.render(scene,camera);
    const inspect=draw.getContext();
    if(inspect.isContextLost()||!draw.info.render.triangles)throw Error(JSON.stringify({k,lost:inspect.isContextLost(),draw:draw.info.render.triangles,n,trio,roots:glb.scenes.map(s=>s.children.length),cams:cameras.length}));
    all.push([tag,draw.domElement.toDataURL('image/jpeg',.94).split(',')[1]])
 }
 drawView(k+'-base',cam);
 let states=[];
 for(let [idx,clip]of glb.animations.entries()){
    const action=mixer.clipAction(clip);mixer.stopAllAction();
    action.reset();action.setLoop(T.LoopOnce);action.clampWhenFinished=true;action.play();
    let t=k==='ST12'?[7.25,4.375,6.14,6.16,5.41,5.9,6.69,3.24][idx]:k.startsWith('T')?(idx===0?3.8:5.8):1.07;
    mixer.setTime(t);scene.updateMatrixWorld(true);
    let ct=0;
    for(let jt of joints){if(!jt.matrixWorld.elements.every(Number.isFinite))throw Error(jt.name);ct+=1}
    if(k==='ST12'){
        let c=cameras[idx];if(!c)throw Error('missing camera '+idx);
        drawView(k+'-'+(idx+1),c);
    }else if(idx<4||k==='CAST'&&idx>=7)drawView(k+'-'+(idx+1),cam);
    states.push([clip.name,clip.duration,clip.tracks.length,ct]);
 }
 return {all,stats:{k,n,assets:assets.length,skins:skins.size,joints:joints.size,trio,pics:refs.size,cams:cameras.length,ext:ext.toArray(),states}}
}
</script></html>`;
async function test(b,k){
 let errs=[],p=await b.newPage({viewport:{width:960,height:540},offline:true});
 p.on('pageerror',e=>{console.log('ERR',e.message);errs.push(e.message)});
 p.on('console',u=>{if(['warning','error'].includes(u.type())&&!/GPU stall|Automatic fallback|WebGL context creation|deprecated|ReadPixels/.test(u.text())){if(errs.length<2)console.log('CONSOLE',u.text().slice(0,230));errs.push(u.text())}});
 let asset=fs.readdirSync(files).find(n=>n.startsWith(k+'_')&&n.endsWith('.glb'));assert(asset);
 await p.route('**/*',async route=>{
    const pathname=new URL(route.request().url()).pathname;
    if(pathname==='/')return route.fulfill({contentType:'text/html',body:markup});
    if(pathname==='/model.glb')return route.fulfill({contentType:'model/gltf-binary',path:path.join(files,asset)});
    if(/^\/(examples\/jsm|build)\/[\w.\/-]+\.js$/.test(pathname))return route.fulfill({contentType:'text/javascript',path:path.join(three,pathname)});
    return route.abort()
 });
 await p.goto('https://viewer.localhost/');await p.waitForFunction(()=>window.sample!==undefined);
 const {all,stats}=await p.evaluate(k=>window.sample(k,'/model.glb'),k);
 for(let [name,data]of all)fs.writeFileSync(path.join(here,'r-'+name+'.jpg'),Buffer.from(data,'base64'));
 fs.writeFileSync(path.join(here,'r-'+k+'.json'),JSON.stringify({...stats,errs}));
 console.log('GLB',k,stats.assets,stats.skins,stats.joints,stats.cams,stats.trio,stats.ext.map(x=>x.toFixed(2)),stats.states.length,'ERR',errs.length);
 await p.close();assert.equal(errs.length,0,errs[0]);
 assert(stats.n>=1&&stats.trio>30000&&stats.pics>=8)
 if(k==='ST12')assert.equal(stats.cams,8)
 if(k==='CAST')assert.equal(stats.joints,222);
}
run(async b=>{const args=process.argv.slice(2);for(let k of args.length?args:['CAST','ST12','DESK','T1','T2'])await test(b,k)}).catch(e=>{console.error(e);process.exitCode=1});
