function view(dir,elev,center,extent,aspect,deep,shift=[0,0]){
 let a=Math.cos(dir),b=Math.sin(dir),x=Math.sin(elev),y=Math.cos(elev);
 let u=[a,b,0],v=[-b*x,a*x,y],w=[b*y,-a*y,x];
 let mat=[],dot=r=>r.reduce((t,z,j)=>t+z*center[j],0);
 for(let j=0;j<3;j++)mat.push(u[j]/extent/aspect,v[j]/extent,-w[j]/deep,0);
 mat.push(-dot(u)/extent/aspect+shift[0],-dot(v)/extent+shift[1],dot(w)/deep,1);
 return {m:mat,u,v,w};
}

const vs=`#version 300 es
precision highp float;
layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 color;
layout(location=3) in vec4 matt;
uniform mat4 p;
uniform mat4 world;
uniform mat4 light;
uniform vec3 center;
uniform float scl;
out vec3 N,RGB,VT,bary;
out vec4 params;
out vec3 lightpos;
void main(){
 vec3 v=pos*scl+center;
 VT=(world*vec4(v,1)).xyz;
 N=mat3(world)*normal;RGB=color;params=matt;
 bary=vec3(0);bary[gl_VertexID%3]=1.;
 lightpos=(light*vec4(VT,1)).xyz*.5+.5;
 gl_Position=p*vec4(VT,1);
}`;
const depthFS=`#version 300 es
precision highp float;
in vec3 VT;
uniform float cut;
void main(){if(VT.z>cut)discard;}`;
const fs=`#version 300 es
precision highp float;
in vec3 N,RGB,VT,bary,lightpos;
in vec4 params;
uniform vec3 sun,eye;
uniform float wire,cut,state,pick,base,scale;
uniform highp sampler2DShadow tex;
out vec4 pixel;
float shadow(vec3 q,float d){
 float k=0.;
 float bias=max(.00062,.00135*(1.-d));
 for(int i=-1;i<=1;i++){
  for(int j=-1;j<=1;j++){k+=texture(tex,q+vec3(float(i)*.00078,float(j)*.00078,-bias));}
 }
 return k/9.;
}
void main(){
 if(VT.z>cut)discard;
 if(pick>0.){pixel=vec4(pick/255.,0.,0.,1.);return;}
 vec3 n=normalize(N);if(dot(n,eye)<-.10)n=-n;
 float des=clamp(dot(n,sun),0.,1.);
 float bounce=.68+.32*dot(n,normalize(vec3(1.,.3,.46)));
 float sh=shadow(lightpos,des);
 float grain=fract(sin(dot(floor(VT*1270.),vec3(1.72,22.3,9.7)))*394.75);
 float rough=params.g,metal=params.r;
 vec3 halfv=normalize(eye+sun);
 float lobe=pow(clamp(dot(n,halfv),0.,1.),mix(68.,9.,rough));
 float fres=pow(1.-clamp(dot(n,eye),0.,1.),3.5);
 float edge=clamp(dot(n,normalize(vec3(.52,.9,.2))),0.,1.);
 float height=smoothstep(0.,1.,max(0.,(VT.z-base)/scale));
 vec3 illum=vec3(.68,.79,.93)*(.66+bounce*.19)+vec3(1.,.94,.78)*(.48*des*sh+.09)+vec3(.41,.35,.30)*edge*.49;
 illum*=.95+.07*height;
 vec3 col=RGB*illum*(1.+params.a*.087*(grain-.5))*(.82+.18*sh)+vec3(.15,.23,.25)*fres;
 col+=vec3(.93,.91,.82)*lobe*(.15+.32*metal)*sh+RGB*.36*params.b;
 col+=(.085*metal)*vec3(.6,.82,1.)*pow(.5+.5*n.z,3.);
 if(state==1.)col=mix(col,vec3(1.,.41,.12),.43)+.1;
 if(state<0.)col*=.59;
 vec3 d=fwidth(bary);vec3 w=smoothstep(vec3(0.),d*.97,bary);
 float line=1.-min(min(w.x,w.y),w.z);
 if(wire>0.)col=mix(col,vec3(.10,.82,.79),line*.75);
 pixel=vec4(col,1.);
}`;
function create(vertex,fragment){
 const r=gl.createProgram();
 for(const [kind,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
  const shader=gl.createShader(kind);gl.shaderSource(shader,src);gl.compileShader(shader);
  if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(shader));
  gl.attachShader(r,shader);
 }
 gl.linkProgram(r);if(!gl.getProgramParameter(r,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(r));
 let u={};for(let name of 'p world light center scl cut wire eye sun base scale state pick tex'.split(' '))u[name]=gl.getUniformLocation(r,name);
 return {r,u};
}
async function loadMesh(){
 gl=can.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true});
 if(!gl||typeof DecompressionStream!=='function')throw Error('本机暂不支持交互网格');
 prog=create(vs,fs);depthProgram=create(vs,depthFS);
 const raw=Uint8Array.from(atob(data),v=>v.charCodeAt(0));
 const ab=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 if(ab.byteLength!==Object.values(scene).reduce((n,x)=>n+x.total,0)*16)throw Error('模型大小与记录不符');
 const g=gl,b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,ab,g.STATIC_DRAW);
 for(const [j,n,ty,d] of [[0,3,g.SHORT,0],[1,3,g.BYTE,6],[2,3,g.UNSIGNED_BYTE,9],[3,4,g.UNSIGNED_BYTE,12]]){
   g.enableVertexAttribArray(j);g.vertexAttribPointer(j,n,ty,true,16,d);
 }
 g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);
 smap=g.createTexture();g.bindTexture(g.TEXTURE_2D,smap);
 g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,1536,1536,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);
 for(const [key,val] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE],[g.TEXTURE_COMPARE_FUNC,g.LEQUAL]])g.texParameteri(g.TEXTURE_2D,key,val);
 fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,smap,0);g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
 if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('无法启用阴影');
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.disable(g.DITHER);
 ready=true;dollar('wait').hidden=true;root.dataset.ready='mesh';draw(true)
}


function batch(camera,shadow,pick=false){
 let g=gl,{r,u}=shadow?depthProgram:prog;
 g.useProgram(r);
 g.uniformMatrix4fv(u.p,false,shadow?camera.sun.m:camera.cam.m);
 g.uniform1f(u.cut,all?+dollar('slice').value:100);
 if(!shadow){
  g.uniform3fv(u.eye,camera.cam.w);g.uniform3fv(u.sun,camera.sun.w);
  g.uniformMatrix4fv(u.light,false,camera.sun.m);
  g.uniform1f(u.wire,wire?1:0);g.uniform1f(u.base,all?0:scene[sel].min[2]);g.uniform1f(u.scale,all?2.27:scene[sel].r);
  g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,smap);g.uniform1i(u.tex,0);
 }
 for(const id of objects()){
  const it=scene[id];
  g.uniformMatrix4fv(u.world,false,all?it.matrix:ident);
  g.uniform3fv(u.center,it.c);g.uniform1f(u.scl,it.r);
  if(!shadow){g.uniform1f(u.pick,pick?codes.indexOf(id)+1:0);g.uniform1f(u.state,all&&sel?(sel===id?1:-1):0)}
  g.drawArrays(g.TRIANGLES,it.first,it.total);
 }
}

let pending=0;
function draw(change=false){
 needsDepth=needsDepth||change;
 if(!ready||pending)return;
 pending=requestAnimationFrame(()=>{
  pending=0;
  let g=gl,dpr=Math.min(2,window.devicePixelRatio||1);
  let w=Math.max(1,Math.floor(root.clientWidth*dpr)),h=Math.max(1,Math.floor(root.clientHeight*dpr));
  if(can.width!==w||can.height!==h){paint.width=can.width=w;paint.height=can.height=h}
  shot=frame();
  if(needsDepth){
    g.bindFramebuffer(g.FRAMEBUFFER,fb);g.viewport(0,0,1536,1536);g.clear(g.DEPTH_BUFFER_BIT);batch(shot,true);
    needsDepth=false;
  }
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,w,h);g.clearColor(0,0,0,0);
  g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  batch(shot,false);joints(shot.cam);root.dataset.view=all?'all':sel;
 });
}
