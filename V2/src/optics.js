/* A projection has a three-dimensional aperture. Its plane depth-tests
   against hands, walls, students, and the edge of the actual opening. */
(()=>{
'use strict';
const {h,R,Projector,cap,digital,file,allfiles,at}=S;
const vertex=`#version 300 es
precision highp float;
uniform mat4 camera;
uniform vec3 center,across;
uniform float height;
out vec2 uv;
void main(){
 float x=float(gl_VertexID&1), y=float((gl_VertexID>>1)&1);
 vec3 p=center+across*(x-.5)+vec3(0.,0.,height*(.5-y));
 gl_Position=camera*vec4(p,1.);
 uv=vec2(x,y);
}`;
const fragment=`#version 300 es
precision highp float;
uniform sampler2D film;
uniform vec4 tone;
in vec2 uv;
out vec4 color;
void main(){
 vec3 c=texture(film,uv).rgb;
 vec2 m=min(uv,1.-uv);
 float mask=smoothstep(.0001,tone.z,min(m.x,m.y));
 float a=mix(1.,smoothstep(.02,.37,dot(c,vec3(.22,.67,.11))),tone.w);
 color=vec4(c*tone.x*(1.-.21*dot(uv-.5,uv-.5)),tone.y*a*mask);
}`;
function make(gl){
 let pg=gl.createProgram();
 for(let [src,type] of [[vertex,gl.VERTEX_SHADER],[fragment,gl.FRAGMENT_SHADER]]){
   let sh=gl.createShader(type);gl.shaderSource(sh,src);gl.compileShader(sh);
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
   gl.attachShader(pg,sh);gl.deleteShader(sh)
 }
 gl.linkProgram(pg);if(!gl.getProgramParameter(pg,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pg));
 const t=gl.createTexture();gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,t);
 for(let field of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])gl.texParameteri(gl.TEXTURE_2D,field,gl.LINEAR);
 for(let field of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,field,gl.CLAMP_TO_EDGE);
 let loc={};for(let k of ['camera','film','center','across','height','tone'])loc[k]=gl.getUniformLocation(pg,k);
 return {pg,t,loc,vao:gl.createVertexArray()}
}
const queue=new Map(),blobs=new Map();
ST12.receive=(key,enc)=>{
 const recv=queue.get(key);if(!recv)return;
 const ascii=atob(enc);
 const bytes=new Uint8Array(ascii.length);
 for(let i=0;i<ascii.length;i++)bytes[i]=ascii.charCodeAt(i);
 const src=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}));
 blobs.set(key,src);queue.delete(key);recv.ready(src);
};
function inline(id){
 if(blobs.has(id))return Promise.resolve(blobs.get(id));
 if(queue.has(id))return queue.get(id).job;
 const src='04_Blender/交互/放映/'+id+'.js';
 if(!allfiles.has(src))return Promise.resolve(null);
 let v={};v.job=new Promise((ok,bad)=>{v.ready=ok;v.bad=bad});queue.set(id,v);
 let js=document.createElement('script');js.src=file(src);
 js.onload=()=>js.remove();js.onerror=()=>{js.remove();v.ready(null);queue.delete(id)};
 document.head.appendChild(js);return v.job
}
function plane(center,yaw,width,height,alpha=.94,edge=.022,key=0,gain=1){
 let a=yaw*Math.PI/180;return {center,across:[Math.cos(a)*width,Math.sin(a)*width,0],height,alpha,edge,key,gain}
}
function monitor(k,w){
 let {anchor,yaw}=h.pivots[k],r=yaw*Math.PI/180;
 const rotate=(x,y)=>[anchor[0]+x*Math.cos(r)-y*Math.sin(r),anchor[1]+x*Math.sin(r)+y*Math.cos(r),anchor[2]+.212];
 return plane(rotate(-.036,-.2175),yaw,w-.175,.272,1,.004,0,1.04)
}
function field(id,t){
 switch(id){
 case 'Q0a':return [plane([1.856,3.339,1.826],0,2.73,1.83,.69,.082,.52)];
 case 'Q0b':return [plane([.298,1.462,1.82],90,1.15,.802,.88,.023)];
 case 'Q0c':return [plane([1.956,.325,1.993],180,2.87,2.05,.52,.145,.75)];
 case 'Q1a':case 'Q1b':return [plane([3.585,8.477,1.568],0,1.666,1.251,.94,.019),monitor('A03',.659)];
 case 'Q2a':case 'Q2b':case 'Q2c':return [monitor('B05',.596),plane([11.95,9.21,1.54],0,1.57,1.18,.90,.036)];
 case 'Q3a':case 'Q3b':return [plane([6.56,5.179,1.865],180,.84,.63,.94,.027)];
 case 'Q5a':return [plane([7.641,8.455,1.536],0,2.89,1.99,.71,.05,.94,1.25)];
 case 'Q5b':return [plane([7.99,5.276,1.353],180,1.204,.924,.81,.057)];
 case 'Q5c':{
   if(t<2303)return [plane([7.986,5.267,.81],180,1.18,.81,.94,.049)];
   // First the side window. The split wall masks the two distinct returns.
   // No frame is drawn across the open doorway G6.
   let r=[],mix=S.ramp(t,2312.76,2313.56);
   if(mix<1)r.push(plane([8.807,4.5,1.423],90,1.006,.755,.93*(1-mix),.052,.08));
   if(mix>0){
      r.push(plane([9.894,7.10,1.82],31.4922,1.032,.774,.81*mix,.11,.13));
      r.push(plane([10.787,6.762,1.593],-45,.928,.696,.8*mix,.12,.15))
   }
   return r
 }
 case 'Q5d':return [plane([8.807,4.5,1.423],90,1.006,.755,.86,.065,.94),plane([10.787,6.762,1.593],-45,.928,.696,.69,.08,.93)];
 default:return []
 }
}
class Optical {
 constructor(draw){
   this.v=document.createElement('video');this.v.preload='auto';this.v.muted=true;this.v.playsInline=true;
   this.projector=new Projector(this.v);this.key=null;this.last=null;this.ready='';this.visible=false;this.turn=0;
   const touch=()=>{this.last=null;if(this.visible&&!this.projector.run)requestAnimationFrame(draw)};
   this.v.addEventListener('loadeddata',touch);this.v.addEventListener('seeked',touch);
   this.error=false;
   this.show=(engine,projection,night)=>this.display(engine,projection,night)
 }
 clear(){
   this.visible=false;this.v.pause();this.projector.run=false
 }
 feed(m,t,run,force,opts){
   if(!m||this.error||m.id==='Q4a'){this.clear();return}
   const key=m.id,tag=m.edits[at(m.edits,t)]?.[1];
   if(tag==='off'||key==='Q5e'){this.clear();return}
   this.planes=field(key,t);
   if(!this.planes.length)return this.clear();
   this.visible=true;this.timer=t-m.start;this.go=run;
   if(this.key!==key){
     this.key=key;this.ready=null;this.v.pause();
     inline(key).then(url=>{
       if(url&&this.key===key){
          this.ready=url;this.projector.sync(url,this.timer,this.visible&&this.go,true)
       }
     }).catch(()=>{this.error=true})
   }
   if(this.ready){
      this.projector.sync(this.ready,this.timer,run,force);
      if(this.v.readyState>=2&&Math.abs(this.timer-this.v.currentTime)<.9)opts.lightBox=this.show
   }
 }
 display(engine,projection,night){
   if(this.error||!this.ready||!this.visible||this.v.readyState<2)return;
   let gl=engine.gl;
   try{
    const {pg,t,loc,vao}=this.gpu??=make(gl);
    gl.useProgram(pg);gl.bindVertexArray(vao);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,t);
    gl.uniform1i(loc.film,3);gl.uniformMatrix4fv(loc.camera,false,projection);
    const stamp=this.key+'_'+Math.floor(this.v.currentTime*12);
    if(stamp!==this.last){gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,this.v);this.last=stamp}
    gl.depthMask(false);gl.enable(gl.BLEND);
    for(const o of this.planes){
      gl.uniform3fv(loc.center,o.center);gl.uniform3fv(loc.across,o.across);gl.uniform1f(loc.height,o.height);
      gl.uniform4f(loc.tone,o.gain*(1-night*.62),o.alpha,o.edge,o.key);
      gl.drawArrays(gl.TRIANGLE_STRIP,0,4)
    }
   }catch(e){this.error=true;this.clear();console.warn('监视器暂时改用静态画面',e.message)}
   finally{gl.depthMask(true);gl.disable(gl.BLEND);gl.useProgram(engine.prog);gl.bindVertexArray(engine.vao);gl.activeTexture(gl.TEXTURE0)}
 }
}
Object.assign(S,{Optical,field});
})();
