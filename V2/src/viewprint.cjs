/* Check the picture inside each physical aperture from the standing / seated
   students. Use the same depth buffer as optics.js. White = projection plane,
   green = centre. Deliberate light loss, transparency and reflection separate. */
const {run,checkPage,assert,names,check}=require('./proofsites.cjs'),fs=require('fs'),path=require('path');
names.duet='04_Blender/逐人跟场.html';
const source=fs.readFileSync(path.join(__dirname,'optics.js'),'utf8');
const vs=source.split('const vertex=`')[1].split('`;')[0];
const dest=path.resolve(check,'../apertures');
fs.mkdirSync(dest,{recursive:true});
const jobs=[
  ['Q0a',26],['Q0b',104],['Q0b',113],['Q0b',124],['Q0c',333],['Q1a',1361],['Q1a',1443],['Q1a',1492],['Q1a',1540],['Q1b',1682],
  ['Q2a',1276],['Q2b',1417],['Q2b',1496],['Q2c',1653],
  ['Q3a',785],['Q3a',812],['Q3a',849],['Q3b',1914],['Q3b',1946],['Q3b',1958],['Q3b',1996],
  ['Q5a',957],['Q5b',1040],['Q5c',2267],['Q5c',2305],['Q5c',2314],['Q5c',2318],['Q5c',2327],['Q5d',2540],['Q5d',2546],['Q5d',2550],['Q5d',2555]
];
function prepare({w,h,vs,experiment}){
  const E=duet.configs[0].cam.engine,C=E.canvas,g=E.gl;
  const frag=`#version 300 es
precision highp float;
in vec2 uv;
out vec4 color;
void main(){
 vec2 mid=abs(uv-.5);
 color=vec4(1.,(max(mid.x,mid.y)<.2?1.:0.),0.,1.);
}`;
  const pg=g.createProgram();
  for(let [type,src]of [[g.VERTEX_SHADER,vs],[g.FRAGMENT_SHADER,frag]]){
    const s=g.createShader(type);g.shaderSource(s,src);g.compileShader(s);if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));g.attachShader(pg,s);
  }
  g.linkProgram(pg);if(!g.getProgramParameter(pg,g.LINK_STATUS))throw Error('link');
  const loc=Object.fromEntries(['center','height','across','camera'].map(k=>[k,g.getUniformLocation(pg,k)])),vao=g.createVertexArray(),buf=new Uint8Array(w*h*4);
  const prod=S.plan('贯通');
  window.readApertures=([id,t])=>{
    const roll=S.R.media.find(v=>v.id===id);
    if(!roll||!(t>=roll.start&&t<roll.end))throw Error('bad window '+id+' '+t);
    const tag=roll.edits[S.at(roll.edits,t)][1];
    if(tag==='off')return [];
    const seats=roll.track==='B'?[4,5,6,7]:roll.track==='A'?[1,2,3]:[1,2,3,4,5,6,7];
    let planes=S.field(id,t);
    if(Array.isArray(experiment[id])){
       planes=experiment[id].map(([x,y,z,deg,w,h])=>{
          let a=deg*Math.PI/180;return {center:[x,y,z],across:[w*Math.cos(a),w*Math.sin(a),0],height:h}
       })
    }
    const rows=[];C.width=w;C.height=h;
    if(typeof experiment[id]==='number')for(let p of planes)p.center[2]+=experiment[id];
    for(let j of seats){
      const player='P'+j;
      const V=S.stage(prod,t,7,player,{lane:S.lane(player),blocks:true});
      const face=experiment.face||null;
      if(face)V.first.aim=(planes[face[j-1]]||planes[0]).center;
      const hidden=new Set([...V.hide,'P1','P2','P3','P4','P5','P6','P7']);
      const alone={...V,hide:hidden};
      const A=V.first.aim,X=V.first.eye;
      const meters=planes.map((o,i)=>({player,k:id,time:t,tag,i,eye:X,aim:A,where:o.center}));
      function meter(projection,o){
         g.clearColor(0,0,0,1);g.clear(g.COLOR_BUFFER_BIT);
         g.uniformMatrix4fv(loc.camera,false,projection);
         g.uniform3fv(loc.center,o.center);g.uniform1f(loc.height,o.height);
         g.uniform3fv(loc.across,o.across);
         g.drawArrays(g.TRIANGLE_STRIP,0,4);
         g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,buf);
         let a=0,b=0;for(let j=0;j<buf.length;j+=4){if(buf[j]>128)a++;if(buf[j+1]>128)b++}
         const err=g.getError();if(err)throw Error('gl '+err);
         return [a,b];
      }
      for(let [key,opt]of [['current',V],['alone',alone]]){
        const lightBox=(engine,proj)=>{
          g.useProgram(pg);g.bindVertexArray(vao);g.depthMask(false);
          for(let j=0;j<planes.length;j++){
             const o=planes[j],r=meters[j],f={...V.first,aim:o.center};
             const straight=E.frame({...opt,first:f},w,h).projection;
             g.enable(g.DEPTH_TEST);
             r[key]=meter(proj,o);
             if(key==='current'){
                g.disable(g.DEPTH_TEST);r.crop=meter(proj,o);r.raw=meter(straight,o)
             }
          }
          g.enable(g.DEPTH_TEST);g.depthMask(true);g.bindVertexArray(E.vao);g.useProgram(E.prog)
        }
        E.render(C,{...opt,glass:false,lightBox})
      }
      for(const m of meters){
         if(m.current[0]>m.alone[0]||m.alone[0]>m.crop[0])throw Error(JSON.stringify(m));
         rows.push(m)
      }
    }
    return rows;
  }
}
run(async b=>{
 const {p,finish}=await checkPage(b,'duet',1344,785,'','apertures');
 await p.waitForFunction(()=>window.duet?.configs?.every(v=>v.cam.done),null,{timeout:65000});
 const experiment=JSON.parse(process.argv[2]||'{}');
 const h=360,w=640;
 await p.evaluate(prepare,{w,h,vs,experiment});
 const results=[];
 for(let job of jobs){
   if((experiment.only&&!experiment.only.includes(job[0]))||(experiment.when&&!experiment.when.includes(job[1])))continue;
   const list=await p.evaluate(job=>readApertures(job),job);
   results.push(...list);console.log('screen',...job,list.length);
 }
 fs.writeFileSync(path.join(dest,(process.argv[3]||'baseline')+'.json'),JSON.stringify(results));
 await finish()
}).catch(e=>{console.error(e);process.exitCode=1})
