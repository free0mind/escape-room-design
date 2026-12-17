/* ST12 · Gallery | native Blender meshes with no third-party graphics engine */
(()=>{
'use strict';
const where=new URL('.',document.currentScript.src).href;
const VTX=`#version 300 es
precision highp float;
layout(location=0) in vec3 p;
layout(location=1) in vec2 map;
layout(location=2) in vec3 n;
layout(location=3) in float mat;
layout(location=4) in float boneIndex;
layout(location=5) in float occlusion;
uniform mat4 vp, obj, skeleton[38];
uniform bool rig;
uniform float precisionUnit;
out vec3 point, nor;
out vec2 uv;
out float occ;
flat out int index;
void main(){
  mat4 D=obj;
  if(rig)D*=skeleton[int(boneIndex)];
  vec4 loc=D*vec4(p*precisionUnit+vec3(7.5,5.,1.5),1.);
  point=loc.xyz;
  nor=normalize(mat3(D)*n);
  uv=map;
  occ=occlusion;
  index=int(mat);
  gl_Position=vp*loc;
}`,
FRAG=`#version 300 es
precision highp float;
precision highp sampler2DArray;
uniform sampler2DArray textures;
uniform sampler2D params,ground;
uniform vec3 eye;
uniform float open, exposure, night, clipZ;
uniform vec3 focus;
uniform int flags;
uniform vec3 tint;
uniform int coatIndex, inspection;
in vec3 point,nor;
in vec2 uv;
in float occ;
flat in int index;
out vec4 color;
vec3 normals(vec3 m, float f){
 vec3 dx=dFdx(point),dy=dFdy(point);
 vec3 a=cross(dy,m),b=cross(m,dx);
 float det=dot(dx,a);
 vec3 grad=sign(det)*(dFdx(f)*a+dFdy(f)*b);
 return normalize(max(1.e-9,abs(det))*m-grad);
}
vec3 aces(vec3 x){
 return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
}
void main(){
 if(point.z>clipZ)discard;
 if(inspection==2){
    float z=abs(dot(normalize(nor),normalize(eye-point)));
    color=vec4(mix(vec3(.3,.57,.53),vec3(.93,.82,.56),z*z),.86);return;
 }
 if(inspection==3){
    vec3 n=normalize(nor);
    float b=.289+.57*abs(dot(n,normalize(vec3(-.6,-.5,.66))))+.17*abs(dot(n,normalize(eye-point)));
    color=vec4(vec3(.98,.91,.79)*b*(.32+.68*occ),1.);return;
 }
 vec4 v=texelFetch(params,ivec2(0,index),0),data=texelFetch(params,ivec2(1,index),0);
 vec4 extra=texelFetch(params,ivec2(2,index),0);
 vec3 base=v.rgb;
 if(index==coatIndex)base*=tint;
 float metallic=data.x,rough=data.y,alpha=data.z,glow=data.w;
 float sheet=v.w,amp=extra.y;
 vec2 duv=uv;
 if(sheet>=0.)base*=pow(max(vec3(.0001),texture(textures,vec3(duv,sheet)).rgb),vec3(2.16));
 vec3 N=normalize(nor);
 vec3 ep=eye-point;
 float dist=length(ep);
 vec3 V=normalize(ep);
 if(dot(N,V)<0.)N=-N;
 if(extra.x>=0.){
  vec2 surfaceDetail=texture(textures,vec3(duv,extra.x)).rg;
  rough=clamp(rough+surfaceDetail.g-.5,.13,1.);
  N=mix(N,normals(N,surfaceDetail.x*amp),.68);
 }
 float ndv=max(dot(N,V),.0);
 float rim=pow(1.-min(1.,ndv),3.4);
 vec3 floorTone=vec3(1);
 bool solo=(flags==1);
 float ao=clamp(occ,.0,1.);
 float modAO=mix(.34,1.0,ao*ao);
 if(!solo&&point.z<.04){
  float contact=texture(ground,point.xy/vec2(15,10)).r;
  modAO=mix(modAO, mix(.21,1.0,contact*contact),1.-smoothstep(.01,.04,point.z));
 }else if(!solo && metallic<.1 && amp>.0029){
  modAO=mix(.61,.94,ao);
  modAO*=.59+.41*smoothstep(0.,.38,point.z);
 }
 vec3 key=normalize(vec3(-.39,-.60,.77)),fill=normalize(vec3(.37,.87,.37));
 vec3 refl=reflect(-V,N);
 float sun=clamp(dot(N,key),0.,1.);
 float sky=clamp(N.z*.54+.48,.0,1.);
 vec3 soft=mix(vec3(.48,.411,.341),vec3(.799,.916,1.),sky)*.47;
 vec3 lamp=vec3(1.09,.843,.581)*(.101+.91*sun)+vec3(.432,.648,.721)*max(0.,dot(N,fill))*.532;
 if(!solo){
   float bounce=.58+.42*smoothstep(-.30,2.3,point.z);
   vec2 q=point.xy;
   float grid=.51+.49*cos(q.x*1.492+.38)*cos(q.y*1.13-.64);
   lamp*=.52+.35*max(N.z,0.);
   lamp+=vec3(.75,.492,.247)*clamp(grid*.85+.05,0.,1.);
   soft*=vec3(.775,.898,.993)*bounce;
 }
 vec3 lit=soft+lamp+vec3(.16)*ndv;
 vec3 highlights=pow(max(0.,dot(N,normalize(key+V))),mix(76.,7.,rough))*vec3(.95,.813,.659);
 highlights+=pow(max(0.,dot(N,normalize(fill+V))),mix(96.,12.,rough))*vec3(.46,.57,.68);
 vec3 diffuse=base*lit*mix(1.,.45,metallic);
 vec3 F=mix(vec3(.033),base,metallic);
 vec3 curv=mix(vec3(.039,.026,.013),vec3(.566,.664,.769),smoothstep(-.04,.31,refl.z));
 curv+=vec3(.91,.722,.478)*(1.-smoothstep(.01,.09+.36*rough,abs(refl.z-.55)));
 vec3 specular=F*(highlights*1.82+curv*mix(1.,.49,rough));
 vec3 c=(diffuse+specular)*modAO;
 c+=vec3(.312,.418,.503)*rim*(solo?.14:.047)*ao;
 if(night>0.){
    float l1=exp(-2.33*length((point-focus)*vec3(.93,1.12,1.57)));
    float l2=exp(-1.32*dist);
    float direct=l1*.437+l2*.013;
    c=mix(c,c*vec3(.538,.727,.96)*(.000074+direct),night);
    glow*=mix(1.,.004,night);
 }
 c+=base*glow*.62;
 c=pow(aces(c*exposure),vec3(1./2.2));
 if(alpha<.1){c=mix(vec3(.27,.409,.46),vec3(.77,.83,.87),rim);alpha=.045+.27*rim;}
 color=vec4(c*mix(1.,.76,night),alpha);
}`;
const PI=Math.PI,rad=PI/180,clamp=(x,a,b)=>Math.min(Math.max(x,a),b);
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),dot=(a,b)=>a.reduce((r,x,i)=>r+x*b[i],0);
const mag=a=>Math.hypot(...a),div=(a,t)=>a.map(x=>x/t),unit=a=>div(a,mag(a)||1);
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
const I=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
function mult(m,n){
 let a=new Float32Array(16);
 for(let i=0;i<16;i++){
  let r=i&3,c=i&12;
  a[i]=m[r]*n[c]+m[r+4]*n[c+1]+m[r+8]*n[c+2]+m[r+12]*n[c+3];
 }return a;
}
// Bounds use the decoded, quantized vertices and rigid joint indices fed to
// the shader. Never cull across a joint seam. Take the union of the animated
// joint boxes in object space, then test the *whole* draw against each plane.
function packBounds(geo,db,batches){
 const pos=new Int16Array(geo,0,db.nv*8),ints=new Uint32Array(geo,db.nv*16,db.ni),bytes=new Uint8Array(geo);
 const start=()=>[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];
 for(let item of batches){
   const keys=[],all=start(),stop=item.start+item.count;
   for(let j=item.start;j<stop;j++){
     const v=ints[j],base=8*v,k=item.actor?bytes[2*base+14]:0;
     const x=pos[base],y=pos[base+1],z=pos[base+2];
     const b=item.actor?(keys[k]??=start()):all;
     if(x<b[0])b[0]=x;if(x>b[3])b[3]=x;
     if(y<b[1])b[1]=y;if(y>b[4])b[4]=y;
     if(z<b[2])b[2]=z;if(z>b[5])b[5]=z;
   }
   if(item.actor)for(const b of keys)if(b)for(let i=0;i<3;i++){
     all[i]=Math.min(all[i],b[i]);all[i+3]=Math.max(all[i+3],b[i+3])
   }
   const finish=(b,k=0)=>{
     const f=.5/item.scale;
     return [(b[0]+b[3])*f+7.5,(b[1]+b[4])*f+5,(b[2]+b[5])*f+1.5,
             (b[3]-b[0])*f+.001,(b[4]-b[1])*f+.001,(b[5]-b[2])*f+.001,k*16]
   };
   item.box=finish(all);item.bind=keys.map(finish).filter(Boolean)
 }
}
function posedBox(item,p){
 if(!p||!item.bind.length)return item.box;
 const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
 for(const b of item.bind){
  for(let axis=0;axis<3;axis++){
   const i=b[6]+axis,x=p[i],y=p[i+4],z=p[i+8];
   const c=x*b[0]+y*b[1]+z*b[2]+p[i+12];
   const e=Math.abs(x)*b[3]+Math.abs(y)*b[4]+Math.abs(z)*b[5];
   lo[axis]=Math.min(lo[axis],c-e);hi[axis]=Math.max(hi[axis],c+e)
  }
 }
 return [(lo[0]+hi[0])*.5,(lo[1]+hi[1])*.5,(lo[2]+hi[2])*.5,
         (hi[0]-lo[0])*.5,(hi[1]-lo[1])*.5,(hi[2]-lo[2])*.5]
}
function outOfFrame(b,m){
 for(let a=0;a<3;a++)for(let s=-1;s<=1;s+=2){
  const x=m[3]+s*m[a],y=m[7]+s*m[a+4],z=m[11]+s*m[a+8],w=m[15]+s*m[a+12];
  const c=x*b[0]+y*b[1]+z*b[2]+w,e=Math.abs(x)*b[3]+Math.abs(y)*b[4]+Math.abs(z)*b[5];
  if(c+e<-.002)return true
 }
 return false
}
function shift(x=0,y=0,z=0,r=0){
 let c=Math.cos(r),s=Math.sin(r);
 return new Float32Array([c,s,0,0,-s,c,0,0,0,0,1,0,x,y,z,1]);
}
function around(A,mat){
 const m=mult(shift(...A),mat);
 return mult(m,shift(-A[0],-A[1],-A[2]));
}
function scale(x,y,z){let q=I.slice();q[0]=x;q[5]=y;q[10]=z;return q;}
function view(eye,to,up=[0,0,1]){
 let z=unit(sub(eye,to)),x=unit(cross(up,z)),y=cross(z,x);
 return [x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1];
}
function persp(fovy,aspect,near,far){
 let s=1/Math.tan(fovy/2),p=near-far;
 return [s/aspect,0,0,0,0,s,0,0,0,0,(near+far)/p,-1,0,0,near*2*far/p,0];
}
function ortho(h,asp){
 return [2/(h*asp),0,0,0,0,2/h,0,0,0,0,-.02,0,0,0,-1,1];
}
function camera(yaw,elev,z,aim){
 return [aim[0]+Math.sin(rad*yaw)*Math.cos(rad*elev)*z,aim[1]-Math.cos(rad*yaw)*Math.cos(rad*elev)*z,aim[2]+Math.sin(rad*elev)*z];
}
const script=name=>new Promise((resolve,reject)=>{
 let tag=document.createElement('script');
 tag.src=where+name+'.js';
 tag.onload=resolve;tag.onerror=()=>reject(Error('无法打开 '+name+'.js'));
 document.head.appendChild(tag);
});
async function expand(base){
 let bytes;
 if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(base);
 else{let s=atob(base);bytes=new Uint8Array(s.length);for(let i=0;i<s.length;i++)bytes[i]=s.charCodeAt(i);}
 const pipe=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
 return new Response(pipe).arrayBuffer();
}
function shader(g,txt,which){
 const s=g.createShader(which);g.shaderSource(s,txt);g.compileShader(s);
 if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));return s;
}
class Stage{
 constructor(){
   const C=this.canvas=document.createElement('canvas');let gl=this.gl=C.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:true,premultipliedAlpha:false});
   if(!gl)throw Error('需要 WebGL 2。可直接打开同页的相机图和视频。');
   this.addOn=window.StationSurvey;
   this.prog=gl.createProgram();
   gl.attachShader(this.prog,shader(gl,VTX,gl.VERTEX_SHADER));
   gl.attachShader(this.prog,shader(gl,this.addOn?this.addOn.fragment(FRAG):FRAG,gl.FRAGMENT_SHADER));gl.linkProgram(this.prog);
   if(!gl.getProgramParameter(this.prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(this.prog));
   gl.useProgram(this.prog);
   this.U={};this.uniform('params','1i',1);this.uniform('ground','1i',2);this.uniform('textures','1i',0);
   gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
   gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
   gl.disable(gl.CULL_FACE);
 }
 uniform(name,kind,...args){
   if(!Object.hasOwn(this.U,name))this.U[name]=this.gl.getUniformLocation(this.prog,name);
   this.gl['uniform'+kind](this.U[name],...args);
 }
 async setup(){
  const h=this.db=window.StationGeo,g=this.gl,canvas=this.canvas;
  const [geo,poses,shadow]=await Promise.all([expand(h.assetPayload),expand(h.motionPayload),expand(h.shadowPayload)]);
  if(this.addOn)await this.addOn.prepare(this,h,geo,expand);
  this.poses=new Float32Array(poses);
  if(geo.byteLength!==16*h.nv+4*h.ni)throw Error('三维数据长度异常');
  this.geometry=geo;this.inspectBuffer=null;this.wireKey='';
  const vao=this.vao=g.createVertexArray();g.bindVertexArray(vao);
  function buffer(mode,data){let buf=g.createBuffer();g.bindBuffer(mode,buf);g.bufferData(mode,data,g.STATIC_DRAW);}
  buffer(g.ARRAY_BUFFER,new Uint8Array(geo,0,h.nv*16));
  buffer(g.ELEMENT_ARRAY_BUFFER,new Uint32Array(geo,h.nv*16,h.ni));
  [[3,g.SHORT,0,0],[2,g.HALF_FLOAT,0,6],[3,g.BYTE,1,10],[1,g.UNSIGNED_BYTE,0,13],[1,g.UNSIGNED_BYTE,0,14],[1,g.UNSIGNED_BYTE,1,15]].forEach(([size,type,n,i],j)=>{
    g.enableVertexAttribArray(j);g.vertexAttribPointer(j,size,type,n,16,i);
  });
  const params=new Float32Array(h.materials.length*12);
  h.materials.forEach((v,i)=>{
     const strength=({board:.0032,plaster:.0067,tilewall:.0061,tile:.004,clinic:.006,ochre:.006,dark:.0057,rustfloor:.0056,slab:.003})[v.name]??.00172;
     params.set([...v.c,v.tex,v.metal,v.rough,v.alpha,v.glow,v.height,strength,0,0],12*i);
  });
  function texture(unit,target,filter){
      g.activeTexture(g.TEXTURE0+unit);g.bindTexture(target,g.createTexture());
      g.texParameteri(target,g.TEXTURE_MIN_FILTER,filter);
      g.texParameteri(target,g.TEXTURE_MAG_FILTER,filter===g.NEAREST?g.NEAREST:g.LINEAR);
  }
  texture(1,g.TEXTURE_2D,g.NEAREST);g.texImage2D(g.TEXTURE_2D,0,g.RGBA32F,3,h.materials.length,0,g.RGBA,g.FLOAT,params);
  texture(2,g.TEXTURE_2D,g.LINEAR);g.texImage2D(g.TEXTURE_2D,0,g.R8,900,600,0,g.RED,g.UNSIGNED_BYTE,new Uint8Array(shadow));
  texture(0,g.TEXTURE_2D_ARRAY,g.LINEAR_MIPMAP_LINEAR);
  const side=matchMedia('(max-width: 640px)').matches?256:512;g.texStorage3D(g.TEXTURE_2D_ARRAY,side===512?10:9,g.RGBA8,side,side,h.tex.length);
  const matC=document.createElement('canvas');matC.width=matC.height=side;const ctx=matC.getContext('2d',{willReadFrequently:true});ctx.imageSmoothingQuality='high';
  ctx.setTransform(1,0,0,-1,0,side);
  for(let i=0;i<h.tex.length;i++){
    const img=new Image();img.src=window.StationTex[i];
    await img.decode();
    ctx.drawImage(img,0,0,side,side);
    g.texSubImage3D(g.TEXTURE_2D_ARRAY,0,0,0,i,side,side,1,g.RGBA,g.UNSIGNED_BYTE,ctx.getImageData(0,0,side,side).data);
  }
  g.generateMipmap(g.TEXTURE_2D_ARRAY);
  const e=g.getError();if(e)throw Error('初始化三维资源失败 '+e);
  this.batches=h.parts.map(([id,name,ch,start,count,scale,glass])=>({id,name,ch,start,count,scale,glass,actor:!!h.bones[id],over:/^(PIP-|LP-|RF-)/.test(id)})).sort((a,b)=>a.glass-b.glass);
  packBounds(geo,h,this.batches);
  // The packed scene and textures are shared between views, including dual POV.
  // Clear the Base64 transport buffers once geometry and all GPU textures exist.
  delete h.assetPayload;delete h.shadowPayload;delete h.motionPayload;
  window.StationTex=null;
  const template=this.batches.find(m=>m.id==='G');
  if(template)for(let i=1;i<=7;i++)this.batches.unshift({...template,id:'P'+i,guest:true});
  this.uniform('coatIndex','1i',h.materials.findIndex(m=>m.name==='visitorCoat'));
  return this;
 }
 motionPose(key,action,time){
   const [idx,m]=this.db.anim[key][action]||this.db.anim[key].idle;
   const t=clamp(time,0,1)*(m-1),i=Math.floor(t),v=t-i;
   let base=idx+i*592,span=this.poses.subarray(base,base+592);
   if(v<1e-6||i===m-1)return span;
   let a=new Float32Array(592);
   for(let j=0;j<592;j++)a[j]=span[j]+(this.poses[base+592+j]-span[j])*v;
   return a;
 }
 cycle(key,action){
   if(!action||!this.db.anim?.[key])return null;
   let [tag,pos,gain=1,other='idle',time=.25]=action;
   let a=this.motionPose(key,tag,pos);
   if(gain>=1)return a;
   let b=this.motionPose(key,other,time);
   let v=new Float32Array(592);
   for(let j=0;j<592;j++)v[j]=b[j]+gain*(a[j]-b[j]);
   return v;
 }
 sample(number,t,name){
  let a=this.db.motion[number]?.channels[name];if(!a)return;
  let [n,idx]=a;let frames=clamp(t*12,0,120),sample=Math.floor(frames),ratio=frames-sample;
  let d=idx+sample*16*n;
  let s=this.poses.subarray(d,d+n*16);
  if(ratio<1e-6||sample===120)return s;
  let values=new Float32Array(16*n);
  if(name.startsWith('LOC-J5-Tile')&&Math.abs(this.poses[d+16+14]-s[14])>1.0)ratio=ratio<.5?0:1;
  for(let i=0;i<16*n;i++)values[i]=s[i]+ratio*(this.poses[d+16*n+i]-s[i]);
  return values;
 }

 playerCamera(n,t){
  let data=this.db.motion[n].cam;
  let f=clamp(t*12,0,120),i=Math.floor(f),v=f-i;
  const [lens,...m]=data[i].map((x,j)=>i===120?x:x+(data[i+1][j]-x)*v);
  let eye=m.slice(12,15);
  return {eye,aim:sub(eye,m.slice(8,11)),up:m.slice(4,7),lens};
 }
 frame(opt,w,h){
  let {id=null,cut=0,time=0,scene,first,player=false,world=false,night=0}=opt;
  const db=this.db,aspect=w/h;
  let solo=id&&db.objects[id]?.file,ob=solo?db.objects[id]:null;
  const alone=solo&&(!opt.group||opt.group.length===1);
  let yaw=opt.yaw??(solo?ob.yaw+19:-23),elev=opt.elev??(solo?(ob.elev??17):53),zoom=opt.zoom||1;
  let aim=opt.center||opt.target||(solo?ob.target:[7.5,5,1.2]);
  let fov=opt.fov??(solo?32:35);
  let span=opt.span??(solo?Math.max(Math.hypot(...ob.size),.04):19.72);
  let z=(opt.dist??(span/(2*Math.tan(fov*rad/2))*(solo?1.07:1.046)*Math.max(1,1/aspect)))/zoom;
  let eye=camera(yaw,elev,z,aim),up=[0,0,1],full=false,loc;
  if(scene&&db.survey[scene])loc=db.survey[scene];
  if(cut&&player)loc=this.playerCamera(cut,time);
  if(first)loc=first;
  if(loc){
   eye=loc.eye.slice();aim=loc.aim.slice();full=true;up=loc.up||up;
   if(opt.turn||opt.tilt){
     let d=sub(aim,eye);let a=Math.atan2(d[1],d[0])-rad*(opt.turn||0),ph=Math.atan2(d[2],Math.hypot(d[0],d[1]))+rad*(opt.tilt||0);
     let c=Math.cos(ph);aim=add(eye,[Math.cos(a)*c,Math.sin(a)*c,Math.sin(ph)]);
   }
   fov=2*Math.atan(18/(loc.lens||20)/Math.min(2.1,Math.max(1,aspect)))/rad/zoom;
   if(loc.fov)fov=loc.fov/zoom;
  }
  if(opt.eye)eye=opt.eye;
  let proj=opt.ortho?ortho(span/zoom,aspect):persp(fov*rad,aspect,full?.035:solo?.0015:.1,full?35:solo?Math.max(22,span*6/zoom):110);
  let projection=mult(proj,view(eye,aim,up));
  return {solo:!!solo,span,eye,aim,projection,full,night};
 }
 render(dest,opt={}){
  const h=this.db,g=this.gl,C=this.canvas;
  let w=dest.width||1024,height=dest.height||700;
  if(C.width!==w||C.height!==height){C.width=w;C.height=height;}
  let {solo,span,eye,aim,projection,full,night}=this.frame(opt,w,height);
  g.viewport(0,0,w,height);
  g.clearColor(...(opt.bg||[0,0,0,0]));g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  this.uniform('vp','Matrix4fv',false,projection);
  if(this.addOn)this.addOn.frame(this,opt,eye,aim);
  this.uniform('eye','3fv',eye);this.uniform('focus','3fv',opt.focus||aim);
  this.uniform('clipZ','1f',opt.clip??200);
  this.uniform('flags','1i',solo?1:0);
  const wire=solo&&opt.inspection==='wire'&&!opt.group;
  this.uniform('inspection','1i',wire?2:opt.inspection==='clay'?3:0);
  if(wire){this.oldEB=g.getParameter(g.ELEMENT_ARRAY_BUFFER_BINDING);this.wire(opt.id)}
  this.uniform('night','1f',night);
  this.uniform('exposure','1f',opt.exposure??(solo?1.041:full?.86:1.02));
  let seq=opt.cut||0,u=opt.time||0;
  let clips=opt.clips??{};
  const only=opt.group?new Set(opt.group):(solo?new Set([opt.id,...(opt.id==='J3'?['B04']:[])]):null);
  const mask=opt.hide||new Set(),code=seq&&h.motion[seq],size=opt.explode||0;
  let glass=0,tally=0,precisionUnit=0,skipped=0,visible=0;
  this.uniform('tint','3fv',[1,1,1]);
  for(const item of this.batches){
   let {id:k,name,ch,start,count,actor,over}=item;
   if(only&&!only.has(k))continue;
   if(item.guest&&!opt.positions?.[k])continue;
   if(!only&&(k.startsWith('DK')||(h.objects[k]?.shelf&&!opt.lift?.[k])))continue;
   if(!only&&(over&&!full||mask.has(k)||opt.include&&!opt.include.has(k)))continue;
   if(!only&&actor&&((opt.cast===false)||(code&&!code.ids.includes(k)&&!item.guest&&!opt.dual)||(opt.positions&&!opt.positions[k]&&!(code?.ids?.includes(k)||opt.clips?.[k]))||(opt.visible&&!opt.visible.includes(k))))continue;
   if(opt.open&&name.includes('-Guard'))continue;
   if(opt.isolate&&(!name.includes(opt.isolate)))continue;
   if(opt.glass===false&&item.glass)continue;
   let mat=I,bones=null,sample=clips[k]??[seq,u],extra=opt.mats?.[k];
   if(ch?.startsWith('RK-')){
     let f=clamp(Math.round(opt.unit??(180+24*u)),0,480),idx=h.rack[ch];
     if(opt.omit?.includes(name))continue;
     if(opt.guard&&[4,5,21,23].includes(+name.slice(-2))&&f>=180&&f<421){
       if(name.endsWith('21')||name.endsWith('23'))idx=h.rack[ch.slice(0,-2)+'20'];
       else f=0;
     }
     mat=this.poses.subarray(idx+16*f,idx+16*f+16);
   }else if(ch){
     let pose=sample[0]&&this.sample(sample[0],sample[1],ch);
     if(actor&&pose){bones=pose;}
     else if(pose)mat=pose;
     else if(h.sheet[ch])mat=around(h.sheet[ch],scale(1,1,.007));
     if(h.sheet[ch]){
       let s=ch.endsWith('White')?opt.white:opt.gate;
       if(s!==undefined)mat=around(h.sheet[ch],scale(1,1,Math.max(.007,s)));
     }
   }
   if(actor&&opt.positions?.[k]&&!bones){
     let p=opt.positions[k],info=h.objects[item.guest?'G':k],ang=(p[2]??info.yaw)*rad-info.yaw*rad;
     mat=mult(shift(p[0],p[1],p[3]||0,ang),shift(...info.anchor.map(x=>-x)));
   }
   if(actor&&!bones&&opt.motion?.[k]){
     const pose=this.cycle(item.guest?'G':k,opt.motion[k]);
     if(pose){bones=pose;}
   }
   if(k==='N'&&opt.present){
     const {weight,target}=opt.present;
     if(weight>=1)bones=target;
     else{
       const joint=new Float32Array(target.length);
       for(let q=0;q<joint.length;q+=16){
          const B=bones?mult(mat,bones.subarray(q,q+16)):mat;
          for(let j=0;j<16;j++)joint[q+j]=B[j]*(1-weight)+target[q+j]*weight
       }
       bones=joint
     }
     mat=I
   }
   if(item.guest){
     let cs=[[1.1,1.06,.97],[1.32,.63,.54],[.68,.795,.94],[1.999,1.064,.631],[.96,1.09,1.371],[.67,.73,.97],[1.69,.88,.813]];
     this.uniform('tint','3fv',cs[+k[1]-1]);
   }
   if(size){
     let explode;
     if(name.includes('-Seat'))explode=[0,0,.47];
     else if(name.includes('-Guard')){
       let a=rad*h.objects[k].yaw;
       explode=[.41*Math.sin(a),-.41*Math.cos(a),.04];
     }else if(name.includes('-Carrier'))explode=[0,0,.25];
     if(explode)mat=mult(shift(...explode.map(x=>size*x)),mat);
   }
   if(extra)mat=mult(extra,mat);
   if(opt.parts?.[name])mat=mult(opt.parts[name],mat);
   if(opt.lift?.[k])mat=mult(opt.lift[k],shift(...h.objects[k].anchor.map(v=>-v)));
   if(full&&opt.cull!==false&&outOfFrame(posedBox(item,bones),mat===I?projection:mult(projection,mat))){
      skipped+=count;continue
   }
   if(item.glass&&!glass){g.enable(g.BLEND);g.depthMask(false);glass=1;}
   if(precisionUnit!==item.scale){precisionUnit=item.scale;this.uniform('precisionUnit','1f',1/precisionUnit);}
   if(bones)this.uniform('skeleton[0]','Matrix4fv',false,bones);
   visible++;
   this.uniform('obj','Matrix4fv',false,mat);this.uniform('rig','1i',bones?1:0);
   if(wire)g.drawElements(g.LINES,count*2,g.UNSIGNED_INT,item.lineStart*4);
   else g.drawElements(g.TRIANGLES,count,g.UNSIGNED_INT,start*4);tally+=count;
  }
  g.depthMask(true);g.disable(g.BLEND);
  if(wire)g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,this.oldEB);
  if(opt.lightBox)opt.lightBox(this,projection,night);
  if(dest!==C){
    let ctx=dest.getContext('2d');ctx.clearRect(0,0,w,height);ctx.drawImage(C,0,0);
  }
  return {eye,aim,projection,triangles:tally/3,skipped:skipped/3,visible};
 }
 surfaces(id){
    const idx=new Uint8Array(this.geometry);
    const ic=new Uint32Array(this.geometry,this.db.nv*16,this.db.ni);
    const group={};let tris=0;
    for(let obj of this.batches)if(obj.id===id)for(let j=obj.start;j<obj.start+obj.count;j+=3){
      let mat=idx[ic[j]*16+13];group[mat]=(group[mat]||0)+1;tris++
    }
    return Object.entries(group).map(([index,n])=>({...this.db.materials[index],n,frac:n/Math.max(1,tris)})).sort((a,b)=>b.n-a.n)
 }
 wire(id){
    let g=this.gl;if(!this.inspectBuffer)this.inspectBuffer=g.createBuffer();
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,this.inspectBuffer);
    if(this.wireKey===id)return;
    this.wireKey=id;
    const ic=new Uint32Array(this.geometry,this.db.nv*16,this.db.ni);
    const parts=this.batches.filter(m=>m.id===id||id==='J3'&&m.id==='B04');
    let num=parts.reduce((n,v)=>n+v.count,0)*2;
    let o=new Uint32Array(num),i=0;
    for(let p of parts){
       p.lineStart=i;
       for(let j=p.start;j<p.start+p.count;j+=3){
          o[i++]=ic[j];o[i++]=ic[j+1];o[i++]=ic[j+1];o[i++]=ic[j+2];o[i++]=ic[j+2];o[i++]=ic[j]
       }
    }
    g.bufferData(g.ELEMENT_ARRAY_BUFFER,o,g.STREAM_DRAW)
 }
 interactive(canvas,options,changed){
   const render=()=>{this.render(canvas,options);changed?.(options);};
   const down=new Map();let last=0;
   function grab(e){canvas.setPointerCapture(e.pointerId);down.set(e.pointerId,[e.clientX,e.clientY]);last=0;}
   function drag(e){
    if(!down.has(e.pointerId))return;
    let [x,y]=down.get(e.pointerId),dx=e.clientX-x,dy=e.clientY-y;
    down.set(e.pointerId,[e.clientX,e.clientY]);
    if(down.size===1){
      if(options.scene||options.first){
        options.turn=(options.turn||0)-dx*.27;options.tilt=clamp((options.tilt||0)+dy*.25,-54,54);
      }else{
        options.yaw=(options.yaw??-23)-dx*.32;
        options.elev=clamp((options.elev??53)+dy*.29,-53,89.93);
      }
    }else{
     let [a,b]=Array.from(down.values());let len=mag(sub(a,b));
     if(last)options.zoom=clamp((options.zoom||1)*len/last,.42,4);
     last=len;
    }render();
   }
   function finish(e){down.delete(e.pointerId);last=0;}
   canvas.style.touchAction='none';
   canvas.addEventListener('pointerdown',grab);
   canvas.addEventListener('pointermove',drag);
   for(let e of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(e,finish);
   canvas.addEventListener('wheel',e=>{if(!(e.ctrlKey||e.metaKey||document.activeElement===canvas))return;
     e.preventDefault();options.zoom=clamp((options.zoom||1)*Math.exp(-.001*e.deltaY),.60,3.2);render();
   },{passive:false});
   render();return render;
 }
}
let pending;
const load=()=>pending??=(async()=>{
 await Promise.all([window.StationGeo||script('geometry'),window.StationTex||script('surfaces')]);
 const stage=new Stage();return await stage.setup();
})();
window.ST12={load,view,camera,persp,ortho,around,mult,shift,unit,mag,sub,add,scale,rad,clamp};
})();
