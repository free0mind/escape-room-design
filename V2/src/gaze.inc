<!doctype html><html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>眼位全景　/　十二号站 02</title><meta name="theme-color" content="#0a1010">
<style>
:root{--ink:#f3eddf;--muted:#9caca6;--sea:#a8ded1;--accent:#f27d60;--hair:#b9d0cb2e;--bg:#0e1515;--mono:"SFMono-Regular","Menlo",Consolas,monospace;color-scheme:dark}
*{box-sizing:border-box;scrollbar-width:thin;scrollbar-color:#44625e #10201d}
body{margin:0;font:14px/1.55 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);background:var(--bg);height:100svh;min-height:615px;display:flex;flex-direction:column}
a,button,summary{text-decoration:none;padding:0;cursor:pointer;color:inherit;font:inherit;background:none;border:0}
button,a{display:inline-flex;align-items:center;justify-content:center;line-height:1.3;white-space:nowrap}
a:hover,button:not(:disabled):hover{color:var(--sea)}:focus-visible{outline:2px solid var(--sea);outline-offset:3px}
input{cursor:pointer;margin:0;accent-color:var(--sea)}[hidden]{display:none!important}
nav,.row,.tools,header,footer,.right,.left{display:flex;align-items:center}header,footer,.row{justify-content:space-between}
header{min-height:68px;width:100%;gap:20px;border-bottom:1px solid var(--hair);padding:0 clamp(16px,2.8vw,68px)}
.left{gap:13px;font-size:18px;font-weight:650;letter-spacing:.05em}.brand{color:var(--accent);font:700 22px/1 var(--mono);border-bottom:2px solid;padding-bottom:1px}
.left small{font-size:13px;color:var(--muted);font-weight:400;margin-left:6px;padding-left:17px;border-left:1px solid var(--hair);letter-spacing:2px}
.right{gap:24px;font-size:13px;color:var(--muted)}.right a:last-child{color:var(--sea)}
header .right b{color:var(--accent);margin-left:8px;font-weight:400}
.tools{gap:8px}.segment{display:flex;align-items:stretch;border:1px solid var(--hair);padding:3px;gap:4px}
.segment button,.soft{font-size:13px;min-height:33px;min-width:65px;padding:6px 14px;letter-spacing:.04em}
.segment button[aria-pressed=true]{background:#b6d8cd;color:#13211f;font-weight:600}
main{display:flex;flex-direction:column;flex:1;min-height:0}
#stage{background:#000;position:relative;flex:1;min-height:300px;overflow:hidden;isolation:isolate}
#eye{width:100%;height:100%;display:block;position:absolute;inset:0;cursor:grab;touch-action:none;outline-offset:-3px}
#eye.hold{cursor:grabbing}
#hud{position:absolute;inset:0;pointer-events:none;transition:opacity .17s}
#name,#plan,.toolsPanel,#letters,#shade,.turn,#readout{position:absolute}
#name{left:clamp(15px,2.8vw,68px);top:clamp(16px,3.5vh,50px);color:var(--ink);text-shadow:0 1px 8px #000,1px 1px 12px #0008}
.plate{display:flex;gap:12px;align-items:center;font:12px/1.4 var(--mono);letter-spacing:1px}
.plate b{color:#ff997f;border-bottom:2px solid;padding-bottom:2px;font-weight:600}
.plate i{font-style:normal;font:500 13px/1.5 "PingFang SC","Microsoft YaHei",sans-serif;color:#e4e9e0}
h1{margin:9px 0 0;font:600 clamp(22px,2.28vw,40px)/1.28 "Songti SC",SimSun,serif;letter-spacing:.12em}
#shade{background:linear-gradient(180deg,#0008,transparent 24%,transparent 66%,#0007);inset:0;z-index:-1}
#plan{right:clamp(15px,2.8vw,68px);top:clamp(16px,3.5vh,50px);display:grid;gap:5px;background:#0a1414d9;border:1px solid #cfe5db38;padding:11px 14px 10px;pointer-events:auto}
#map{display:block;width:clamp(122px,12vw,188px);aspect-ratio:1.51}
#plan figcaption{display:flex;align-items:center;justify-content:space-between;color:#b3cbc5;font:11px/1.5 var(--mono);letter-spacing:.5px}
#plan figcaption span:first-child{font-family:sans-serif;letter-spacing:2px}.fold{background:#0a1414a6;border:1px solid var(--hair);padding:4px;color:#e2ebe8;pointer-events:auto}
#plan.folded{border:0;background:transparent;padding:0}#plan.folded #map,#plan.folded #legend{display:none}
#plan:not(.folded) .fold{position:absolute;right:-1px;bottom:-33px}
#letters{left:clamp(15px,2.8vw,68px);bottom:18px;max-width:min(620px,62%);font-size:14px;line-height:1.75;letter-spacing:.03em;color:#f4f3ee;text-shadow:0 1px 5px #000,0 0 12px #000}
#letters time{color:var(--sea);font:13px var(--mono);letter-spacing:1px;display:block;margin-bottom:4px}
.toolsPanel{right:clamp(15px,2.8vw,68px);bottom:19px;display:flex;gap:7px;align-items:center;pointer-events:auto}
.toolsPanel button{height:35px;background:#0f1615cf;backdrop-filter:blur(15px);border:1px solid #d2e0d049;color:var(--ink);font-size:13px;padding:0 12px}
#readout{top:50%;left:50%;transform:translate(-50%,-50%);font:14px/1.5 var(--mono);border:1px solid var(--hair);background:#0a1111;color:var(--sea);padding:10px 18px;z-index:2}
#readout a{font-family:sans-serif;text-decoration:underline}
#split{position:absolute;left:50%;top:0;bottom:0;width:44px;margin-left:-22px;pointer-events:auto;touch-action:none;cursor:ew-resize;display:grid;place-items:center}
#split:before{content:'';position:absolute;top:0;bottom:0;left:50%;width:1.5px;background:#e7e2d6;box-shadow:0 0 4px #101615}
#split span{position:relative;z-index:1;width:38px;height:38px;border-radius:50%;border:1px solid #eedfc6ad;background:#122422e6;color:var(--ink);line-height:35px;text-align:center;letter-spacing:1.5px;font-size:17px}
#dock{border-top:1px solid var(--hair);padding:13px clamp(15px,2.8vw,68px);background:#101b1b;gap:10px;flex-wrap:wrap}
#dock .tools{gap:clamp(9px,1.47vw,23px)}.tools .soft{min-width:auto;background:#23332f;border:1px solid #30453f;font-size:13px}
.control{color:var(--muted);font-size:13px;display:flex;gap:11px;align-items:center}
.control input{width:clamp(110px,14vw,250px)}.control output{min-width:36px;color:var(--sea);font-family:var(--mono);font-size:14px}
.knob{font:18px/1 var(--mono);color:var(--sea);width:28px;height:30px}
.tools a{font-size:13px;color:var(--sea)}
#tape{margin:0;padding:12px clamp(13px,2.8vw,68px) 16px;gap:9px;display:grid;grid-template-columns:repeat(8,minmax(93px,1fr));overflow-x:auto;flex:none;align-items:stretch}
#tape button{position:relative;display:flex;flex-direction:column;align-items:stretch;gap:7px;white-space:normal;text-align:left;justify-content:flex-start;min-width:0;padding:0 0 5px;border-bottom:2px solid transparent;color:#a4b6b0}
#tape button strong{display:flex;gap:7px;align-items:flex-start;font-size:13px;font-weight:500;padding-inline:2px;line-height:1.35}
#tape button b{font:12px/1.45 var(--mono);color:#9db2ac}
#tape button img{display:block;width:100%;object-fit:cover;height:clamp(58px,8.1vh,108px);opacity:.63}
#tape button[aria-pressed=true]{color:var(--ink);border-color:var(--accent)}
#tape button[aria-pressed=true] img,#tape button:hover img{opacity:1}#tape button[aria-pressed=true] b{color:var(--accent)}
#guide{position:absolute;bottom:14px;right:12px;background:#0a151688;padding:9px;color:#e0dfd8;border:1px solid var(--hair);font-size:12px}
body.focused header,body.focused #tape,body.focused #dock,body.focused #hud{display:none}
body.focused{height:100dvh;min-height:240px;overflow:hidden}
.hint,.mini{color:var(--muted);font-size:12px}
@media(max-width:1160px){.right{gap:16px}.left small{display:none}.control input{width:125px}.toolsPanel button{font-size:12px;padding:0 10px}.segment button{min-width:60px}}
@media(max-width:900px){header{min-height:59px;gap:12px;padding-inline:15px}.right a:nth-child(2){display:none}.left{font-size:17px;gap:8px}.right{gap:13px}.segment button{padding:5px 9px;min-width:50px}.mini{display:none}#tape{grid-template-columns:repeat(8,127px)}#dock{gap:10px}.hint{display:none}#letters{max-width:49%;font-size:13px;bottom:16px;line-height:1.5}#plan{padding:9px}#plan:not(.folded) .fold{bottom:-32px}}
@media(max-width:700px){.left{font-size:15px;letter-spacing:0}.brand{font-size:18px}.right{display:none}#plan{right:11px;top:16px;background:#091312be}#map{width:105px}#plan figcaption{font-size:10px}#hud h1{font-size:21px;margin-top:7px}
#letters{max-width:calc(100% - 32px);font-size:13px;bottom:64px}#letters time{font-size:12px}
.toolsPanel{bottom:13px;right:auto;left:15px;gap:6px}.toolsPanel button{height:32px;font-size:12px}
#dock{padding:11px 15px}#dock .tools{gap:13px}.control input{width:126px}.control output{font-size:13px}#dock .tools button{font-size:12px;padding-inline:8px}#tape{padding-top:5px;padding-bottom:max(10px,env(safe-area-inset-bottom));grid-template-columns:repeat(8,111px);gap:8px}#tape button strong{font-size:12px;gap:5px}#tape button img{height:55px}.mini{display:inline}.hint{display:none}.plate{letter-spacing:0;font-size:11px;gap:6px}.plate i{font-size:12px}
}
@media(max-width:410px){.left{font-size:14px}.segment button{font-size:12px;padding:4px 6px;min-width:48px;min-height:30px}.segment{gap:2px}.mini{display:none}.toolsPanel button{padding-inline:9px}.toolsPanel{gap:5px}#dock .tools{gap:10px}#dock .tools a{font-size:12px}#letters{bottom:58px}}
@media(max-height:590px) and (orientation:landscape){body{height:100dvh;min-height:300px}header{min-height:0;padding-block:6px}.segment button{min-height:24px}#tape{display:none}#stage{min-height:190px}#plan{display:none}#letters{font-size:11px;bottom:9px;max-width:49%}.toolsPanel{right:13px;bottom:10px;left:auto}.toolsPanel button{padding-inline:9px;height:31px}#dock{padding-block:3px}.mini,.hint{display:none}#dock .tools{gap:10px}.left small{display:none}}
#plan,.toolsPanel{z-index:3}#letters,#name{z-index:2}
#dock #compare{display:none}
@media(max-width:700px){#dock #compare{display:inline-flex}#dock .tools{gap:13px}}
#file{color:var(--sea);font-size:13px}
#letters{background:linear-gradient(90deg,rgba(5,10,10,.58),transparent);padding:4px 17px 4px 0}
@media(max-width:380px){#dock #compare,#dock #file{font-size:12px}}
</style></head><body>
<header><div class="left"><b class="brand">12</b>眼位全景<small>十二号站　/　02</small></div>
<div class="segment" id="light"><button data-view="D" aria-pressed="true">体验光</button><button data-view="B">工作光</button><button data-view="X">明暗对比</button></div>
<div class="right"><a href="../index.html">总览</a><a id="seats" href="../03_CAD/走位检查.html">站位</a><a id="clip" href="../08_预演/两版对照.html">看动画<b>↗</b></a></div></header>
<main>
<div id="stage">
 <canvas id="eye" tabindex="0" aria-label="球形全景。拖动或按方向键环视，双击回正"></canvas>
 <div id="readout" role="status">载入全景</div>
 <div id="hud">
  <div id="shade"></div>
  <div id="name"><div class="plate"><b id="tag">03</b><i id="place">洗印室</i></div><h1 id="shot"></h1></div>
  <div id="plan"><canvas id="map" width="453" height="300" aria-label="俯视图和当前视线"></canvas><figcaption id="legend"><span>眼高</span><span id="height"></span></figcaption><button id="fold" class="fold">收起地图</button></div>
  <div id="letters"><time id="now"></time><span id="line"></span></div>
  <div class="toolsPanel"><button id="reverse">看窗缝</button><button id="frame">原分镜</button><button id="home">回正</button><button id="focus">净画面</button></div>
  <div id="split" role="slider" aria-label="左侧工作光，右侧体验光" aria-valuemin="3" aria-valuemax="97" aria-valuenow="50" tabindex="0" hidden><span>‹ ›</span></div>
 </div>
 <button id="guide" hidden>显示界面</button>
</div>
<div class="row" id="dock">
 <div class="tools"><button class="knob" id="previous" title="上一眼位" aria-label="上一眼位">‹</button><button class="knob" id="next" title="下一眼位" aria-label="下一眼位">›</button><label class="control">视野 <input id="angle" type="range" min="31" max="114" step="1" value="82"><output id="fov">82°</output></label></div>
 <div class="tools"><span class="hint">拖动环视　·　双击回正</span><a id="camera" href="../02_时间轴/全场联排.html">进联排 ↗</a><a class="mini" id="compare" href="../08_预演/两版对照.html">看动画 ↗</a><button id="file">保存全景图</button></div>
</div>
<nav aria-label="选择八个瞬间" id="tape"></nav>
</main>
§BANK§
<script>
'use strict';
const meta=§DATA§;
const $=q=>document.querySelector(q),eye=$('#eye'),stage=$('#stage'),split=$('#split'),clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),deg=Math.PI/180;
const q=new URLSearchParams(location.hash.slice(1)),p2=x=>String(x).padStart(2,'0'),ts=$('#tape'),items=meta.list;
let id=0,shot,pending=0,book=0,field=82,yaw=0,pitch=0,cut=.5,ready=false,style='D',fixed=null,anim=0,mapOff=innerWidth<=550;
const gl=eye.getContext('webgl',{alpha:false,preserveDrawingBuffer:true,antialias:false,depth:false,powerPreference:'low-power'});
const pathElements=Object.fromEntries([...document.querySelectorAll('a[href]')].map(a=>[a.id,a.getAttribute('href')]));
const shaders=[
 'attribute vec2 square;varying vec2 tex;void main(){gl_Position=vec4(square.xy,0.,1.);tex=square;}',
 `precision highp float;
 varying vec2 tex;
 uniform sampler2D work;
 uniform sampler2D play;
 uniform vec2 angles;
 uniform vec2 fov;
 uniform float edge;
 const float PI=3.141592653589793;
 void main(){
   vec2 p=tex*fov;
   float up=p.y*cos(angles.y)+sin(angles.y);
   float front=cos(angles.y)-p.y*sin(angles.y);
   float a=atan(p.x,front)+angles.x;
   float b=atan(up,length(vec2(p.x,front)));
   vec2 uv=vec2(fract(.5+a/(2.*PI)),.5-b/PI);
   vec3 col=tex.x<edge?texture2D(work,uv).rgb:texture2D(play,uv).rgb;
   gl_FragColor=vec4(col,1.);
 }`];
let program,buffers=[],cpu=!gl,ctx,slow=[];
function init(){
 if(cpu){ctx=eye.getContext('2d',{alpha:false});return}
 const g=gl;program=g.createProgram();
 for(let i=0;i<2;i++){
   let s=g.createShader(i?g.FRAGMENT_SHADER:g.VERTEX_SHADER);
   g.shaderSource(s,shaders[i]);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
   g.attachShader(program,s)
 }
 g.linkProgram(program);if(!g.getProgramParameter(program,g.LINK_STATUS))throw Error('Link failed');
 g.useProgram(program);const a=g.getAttribLocation(program,'square');
 const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);
 g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,1,-1,-1,1,1,1,-1]),g.STATIC_DRAW);
 g.enableVertexAttribArray(a);g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);
 for(let i=0;i<2;i++){
   const t=g.createTexture();g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t);
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);
   g.uniform1i(g.getUniformLocation(program,i?'play':'work'),i);buffers[i]=t
 }
}
function position(){
 let w=eye.clientWidth,h=eye.clientHeight,x=Math.tan(field*.5*deg),y=x*h/w;
 if(h>w*1.24&&!fixed){y=x*1.24;x=y*w/h}
 let scale=Math.min(Math.min(2,window.devicePixelRatio||1),(cpu?822:2690)/Math.max(w,h));
 return {w:Math.max(1,Math.round(w*scale)),h:Math.max(1,Math.round(h*scale)),x,y}
}
function fallbackView({w,h,x,y},v){
 let result=ctx.createImageData(w,h),out=new Uint32Array(result.data.buffer),W=slow[0].w,H=W/2;
 let sn=Math.sin(pitch*deg),cs=Math.cos(pitch*deg),a=2*x/w;
 let left=slow[0].pixels,right=slow[1].pixels;
 for(let j=0;j<h;j++){
   let py=y*(1-2*(j+.5)/h),d=cs-py*sn,b=py*cs+sn;
   for(let i=0;i<w;i++){
     let t=(i+.5)*a-x;
     let u=Math.floor(W*(.5+yaw/360+Math.atan2(t,d)/(2*Math.PI))),r=Math.floor(H*(.5-Math.atan2(b,Math.sqrt(t*t+d*d))/Math.PI));
     let src=i<v*w?left:right;out[j*w+i]=src[W*clamp(r,0,H-1)+((u%W)+W)%W];
   }
 }
 ctx.putImageData(result,0,0)
}
function draw(){
 pending=0;if(!ready)return;
 const dims=position(),{w,h,x,y}=dims;
 if(eye.width!==w||eye.height!==h){eye.width=w;eye.height=h}
 let mix=style==='X'?cut:style==='B'?1:0;
 if(cpu)fallbackView(dims,mix);
 else{
   gl.viewport(0,0,w,h);let l=k=>gl.getUniformLocation(program,k);
   gl.uniform2f(l('angles'),yaw*deg,pitch*deg);gl.uniform2f(l('fov'),x,y);
   gl.uniform1f(l('edge'),mix*2-1);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)
 }
 map(Math.atan(x));
 $('#fov').textContent=Math.round(Math.atan(x)*2/deg)+'°';
 if(!fixed&&eye.clientHeight>eye.clientWidth*1.24)$('#fov').textContent=Math.round(field)+'°';
 $('#angle').value=Math.round(field)
}
function schedule(){if(!pending)pending=requestAnimationFrame(draw)}
function map(half){
 if(mapOff)return;
 const box=$('#map'),c=box.getContext('2d'),[x,y]=shot.origin;
 c.save();c.clearRect(0,0,box.width,box.height);c.translate(4.5,298);c.scale(29.6,-29.6);
 c.fillStyle='#1d3536';
 for(let z of meta.space){
    c.beginPath();for(let [u,v] of z)c.lineTo(u,v);c.closePath();c.fill()
 }
 c.strokeStyle='#95aaa3';
 for(let [a,b,u,v,t] of meta.walls){c.lineWidth=Math.max(.11,t);c.beginPath();c.moveTo(a,b);c.lineTo(u,v);c.stroke()}
 let f=(shot.head-yaw)*deg;
 c.fillStyle='#eda96cb0';c.beginPath();c.moveTo(x,y);c.arc(x,y,2.02,f-half,f+half);c.closePath();c.fill();
 c.strokeStyle='#ffe0ac';c.lineWidth=.071;c.beginPath();c.moveTo(x,y);c.lineTo(x+Math.cos(f)*2.52,y+Math.sin(f)*2.52);c.stroke();
 c.fillStyle='#ed664c';c.strokeStyle='#f9eee3';c.beginPath();c.arc(x,y,.25,0,Math.PI*2);c.fill();c.stroke();
 c.restore();$('#height').textContent=shot.origin[2].toFixed(2)+' m'
}
function fold(n){mapOff=n;$('#plan').classList.toggle('folded',n);$('#fold').textContent=n?'看地图':'收起地图';schedule()}
function metaSource(k){return 'data:image/jpeg;base64,'+document.getElementById('src-'+k).textContent.trim()}
function fetchEye(i,mode){return new Promise((ok,no)=>{const img=new Image();img.onload=()=>ok(img);img.onerror=no;img.src=metaSource(mode+i)})}
function upload(images){
 let max=cpu?2048:gl.getParameter(gl.MAX_TEXTURE_SIZE);
 for(let j=0;j<2;j++){
   let img=images[j];
   if(img.width>max||cpu){
     let flat=document.createElement('canvas');flat.width=Math.min(max,img.width);flat.height=flat.width/2;
     let c=flat.getContext('2d');c.drawImage(img,0,0,flat.width,flat.height);
     if(cpu){slow[j]={w:flat.width,pixels:new Uint32Array(c.getImageData(0,0,flat.width,flat.height).data.buffer)};continue}
     img=flat
   }
   gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,buffers[j]);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
   if((img.width&(img.width-1))===0){
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.generateMipmap(gl.TEXTURE_2D)
   }
 }
}
function mark(){
 try{history.replaceState(null,'','#id='+id+'&view='+style)}catch{}
}
function setStyle(k){
 style=['D','B','X'].includes(k)?k:'D';split.hidden=style!=='X';
 for(let b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',String(style===b.dataset.view));
 $('#file').textContent=style==='X'?'保存左图':'保存全景图';mark();schedule()
}
function stopMove(){cancelAnimationFrame(anim);anim=0}
function jump(az,el,phi,duration=0){
 stopMove();let t0=performance.now(),a=yaw,b=pitch,c=field;
 let p=((az-a+540)%360+360)%360-180;
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)duration=0;
 const at=t=>{
  let n=duration?clamp((t-t0)/duration,0,1):1,d=n*n*(3-2*n);
  yaw=a+p*d;pitch=b+(el-b)*d;field=c+(phi-c)*d;
  schedule();if(n<1)anim=requestAnimationFrame(at);else{yaw=az;anim=0}
 };
 at(t0)
}
function home(now){
 fixed=false;$('#line').textContent=shot.look;jump(0,shot.pitch,82,now?0:390)
}
const tabs=items.map(row=>{
 let b=document.createElement('button');b.innerHTML=`<img alt="" src="data:image/jpeg;base64,${row.rgba}"><strong><b>${p2(row.id)}</b>${row.shot}</strong>`;
 b.setAttribute('aria-label',p2(row.id)+' '+row.shot);ts.append(b);b.onclick=()=>choose(row.id);return b
});
function select(i){
 tabs.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j+1)));
 let button=tabs[i-1];ts.scrollLeft+=button.getBoundingClientRect().left+button.clientWidth/2-ts.clientWidth/2;
 $('#tag').textContent=p2(i);$('#place').textContent=shot.place;$('#shot').textContent=shot.shot;
 $('#now').textContent=shot.at+'  /  '+shot.cue;
 $('#reverse').textContent=shot.turn;
 $('#clip').href=$('#compare').href=pathElements.clip+'#id='+i;
 $('#camera').href=pathElements.camera+'#t='+shot.sec.toFixed(2)+'&view=player&lane='+shot.route+'&p='+shot.guest;
 $('#seats').href=pathElements.seats+'#id='+i+'&p='+shot.guest;
 mark()
}
async function choose(i){
 const k=++book;
 stopMove();ready=false;id=clamp(Math.trunc(Number(i)||1),1,8);shot=items[id-1];
 $('#readout').hidden=false;$('#readout').textContent='载入全景　'+p2(id);eye.style.opacity='0.29';
 eye.removeAttribute('data-ready');home(true);select(id);
 try{
    const a=await Promise.all([fetchEye(id,'B'),fetchEye(id,'D')]);
    if(k!==book)return;
    upload(a);ready=true;draw();eye.style.opacity='1';eye.dataset.ready=String(id);
    $('#readout').hidden=true
 }catch(e){$('#readout').textContent='载入失败，请用现代浏览器打开解压后的文件。';console.warn(e)}
}
function drag(dx,dy){
 stopMove();const {x,y}=position();
 yaw-=2*Math.atan(x)/deg*dx/eye.clientWidth;
 pitch=clamp(pitch+2*Math.atan(y)/deg*dy/eye.clientHeight,-88.8,88.8);
 schedule()
}
function zoom(val){
 stopMove();fixed=false;field=clamp(val,31,114);schedule()
}
function next(d){choose((id-1+d+8)%8+1)}
const fingers=new Map();let pinch=0;
eye.addEventListener('pointerdown',e=>{
 stopMove();eye.focus({preventScroll:true});eye.setPointerCapture(e.pointerId);
 fingers.set(e.pointerId,[e.clientX,e.clientY]);pinch=0;eye.classList.add('hold')
});
eye.addEventListener('pointermove',e=>{
 if(!fingers.has(e.pointerId))return;
 let [x,y]=fingers.get(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY]);
 if(fingers.size===1)drag(e.clientX-x,e.clientY-y);
 else{
  let [a,b]=fingers.values();let d=Math.hypot(a[0]-b[0],a[1]-b[1]);
  if(pinch>0&&d>1)zoom(field*pinch/d);pinch=d
 }
});
for(let v of ['pointerup','pointercancel','lostpointercapture'])eye.addEventListener(v,e=>{fingers.delete(e.pointerId);if(!fingers.size)eye.classList.remove('hold');pinch=0});
eye.addEventListener('dblclick',()=>home(false));
eye.addEventListener('wheel',e=>{e.preventDefault();zoom(field+Math.sign(e.deltaY)*3.6)},{passive:false});
function at(x){
 cut=clamp(x,.03,.97);split.style.left=(cut*100)+'%';split.setAttribute('aria-valuenow',Math.round(cut*100));schedule()
}
split.onpointerdown=e=>{split.setPointerCapture(e.pointerId)};
split.onpointermove=e=>{if(split.hasPointerCapture(e.pointerId))at((e.clientX-stage.getBoundingClientRect().left)/stage.clientWidth)};
split.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();at(cut+(e.key==='ArrowRight'?.04:-.04))}};
function focused(y){document.body.classList.toggle('focused',y);$('#guide').hidden=!y;schedule()}
$('#focus').onclick=()=>focused(true);$('#guide').onclick=()=>focused(false);
$('#previous').onclick=()=>next(-1);$('#next').onclick=()=>next(1);
$('#home').onclick=()=>home(false);
$('#reverse').onclick=()=>{fixed=false;$('#line').textContent=shot.hint;jump(shot.az,shot.el,74,640)};
$('#frame').onclick=()=>{fixed=true;$('#line').textContent=shot.look;jump(0,shot.pitch,shot.hfov,420)};
$('#angle').oninput=e=>zoom(+e.target.value);
$('#file').onclick=e=>{
 e.preventDefault();let a=document.createElement('a'),letter=style==='D'?'D':'B';
 a.download='ST12_360_'+p2(id)+'_'+letter+'.jpg';a.href=metaSource(letter+id);a.click()
};
$('#fold').onclick=()=>fold(!mapOff);
for(let b of document.querySelectorAll('[data-view]'))b.onclick=()=>setStyle(b.dataset.view);
addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.defaultPrevented||e.target.matches('input'))return;
 let used=true;
 if(e.key==='Escape')focused(false);
 else if(e.key==='ArrowLeft')drag(49,0);
 else if(e.key==='ArrowRight')drag(-49,0);
 else if(e.key==='ArrowUp')drag(0,44);
 else if(e.key==='ArrowDown')drag(0,-44);
 else if(e.key==='[')next(-1);
 else if(e.key===']')next(1);
 else if(e.key==='Home')home(false);
 else if(/^[1-8]$/.test(e.key))choose(+e.key);
 else if(e.key.toLowerCase()==='l')setStyle(style==='B'?'D':'B');
 else used=false;
 if(used)e.preventDefault()
});
new ResizeObserver(schedule).observe(stage);
eye.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;$('#readout').hidden=false;$('#readout').textContent='图形缓冲恢复中'});
eye.addEventListener('webglcontextrestored',()=>{init();choose(id)});
addEventListener('hashchange',()=>{const key=new URLSearchParams(location.hash.slice(1));choose(+key.get('id')||3);setStyle(key.get('view'))});
init();fold(mapOff);choose(+q.get('id')||3);setStyle(q.get('view'));
</script></body></html>
