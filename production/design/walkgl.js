// Independent local space rehearsal. All times here are seconds from the same stage clock.
const PI=Math.PI,rad=PI/180,{sin,cos,sqrt,atan2,hypot,abs,max,min}=Math,
 sat=(t,a=0,b=1)=>min(b,max(a,t)),smooth=x=>(x=sat(x),x*x*(3-2*x)),lin=(a,b,k)=>a+(b-a)*k,
 ease=(t,a,b)=>smooth((t-a)/(b-a)),short=a=>atan2(sin(a),cos(a)),ang=(a,b,k)=>a+short(b-a)*k,
 interval=(t,a,b,d=.7)=>min(ease(t,a-d,a),ease(t,b+d,b)),
 stable=(q,u,t)=>q.map((x,i)=>lin(x,u[i],t)),norm=(x,y)=>Math.hypot(x,y);
function sample(seq,t,soft=false,hold=false){
 let len=seq.length,a=0,b=len-1;
 if(t<seq[0][0])return hold?seq[0].slice(1):null;
 if(t>=seq[b][0])return t===seq[b][0]||hold?seq[b].slice(1):null;
 while(b-a>1){let mid=(a+b)>>1;if(seq[mid][0]<=t)a=mid;else b=mid}
 let f=(t-seq[a][0])/(seq[b][0]-seq[a][0]);
 return stable(seq[a].slice(1),seq[b].slice(1),soft?smooth(f):f)
}
function doorFrac(group,t){
 for(let [a,b,c,d] of group.t){
  if(t>=a&&t<b)return (t-a)/(b-a);
  if(t>=b&&t<=c)return 1;
  if(t>c&&t<d)return (d-t)/(d-c)
 }
 return 0
}
function seatMove(t,still){
 function part(knots,T){return T<0||T>10?0:sample(knots,T,true)[0]}
 let angle=still?0:-rad*(part(S.roll,t-790)+.6*part(S.roll,t-910)),
     up=still?0:.001*(part(S.heave,t-2430)+.4*part(S.heave,t-2660));
 return [angle,up]
}
function groupAt([x,y]){
 return y<=4.2?(x<4.8?'R1':x<10.2?'R2':'R3'):y<5.8?'K':x>10.2?'R4':x>4.8?'R5':'R6'
}
function direction(pos,pt,fallback=0){
 let x=pt[0]-pos[0],y=pt[1]-pos[1],d=hypot(x,y);
 return [d<.03?fallback:atan2(y,x),atan2(pt[2]-pos[2],max(.26,d))]
}
function velocity(tr,t){
 let a=sample(tr,t-.65,false,true),b=sample(tr,t+.95,false,true);
 let dx=b[0]-a[0],dy=b[1]-a[1],v=hypot(dx,dy);
 return [atan2(dy,dx),v]
}
function focusPos(t,k,tr){
 if(k==='P26'){
  let v=sample(S.basin,t);return v?[v[0],v[1],v[2]+.097]:S.focus.P26
 }
 if(k==='G3'&&t>1583&&t<1594)return [12.09,4.9,1.724+.372*interval(t,1584.2,1589.9,.9)];
 if(k==='G5'&&t>=2760&&t<2968){
  let p=sample(tr.P.p,t);if(p)return [p[0],p[1],1.44]
 }
 if(k==='G6'&&t>=3235&&t<3255)return [3.01,4.97,1.064];
 if(S.focus[k])return S.focus[k];
 let p=sample(tr[k].p,t,false,true);
 return [p[0],p[1],k==='V'?1.525:1.55]
}
function seating(m,t){
 let [lo,hi]=m.sit;
 return max(interval(t,...lo,.81),interval(t,...hi,.81))
}
function moveEye(pos,m,t,device,low,other=false){
 let sit=seating(m,t),h=lin(low?(other?1.70:1.40):1.55,low?(other?1.34:1.07):1.22,sit);
 let [x,y]=pos;
 let [a,z]=device;
 if(m.T<7&&sit){
  if(t<1400){
   let axis=m.T<4?5.74:7.40,d=x-axis;
   x=axis+cos(a)*d+sin(a)*(h-.237);h=.237-sin(a)*d+cos(a)*(h-.237)
  }else h+=z
 }
 return [x,y,h]
}
function visual(t,p,tr,m,Q,seg,room,aTracks){
 const q=Q[seg],last=Q[Math.max(seg-1,0)],k=q[6],a=sample(tr,t,false,true);
 let aim=focusPos(t,k,aTracks),[yaw,tilt]=direction(p,aim);
 let old=direction(p,focusPos(t,last[6],aTracks));
 let f=ease(t,q[0],q[0]+1.47);
 yaw=ang(old[0],yaw,f);tilt=lin(old[1],tilt,f);
 let [heading,speed]=velocity(tr,t);
 const satPose=seating(m,t);
 if(satPose>.001){
   let to=t<1400?S.focus.G2:S.focus.G5;
   if(['D23','D56','D45'].includes(k))yaw=ang(yaw,direction(p,to)[0],satPose)
 }
 // While moving, look towards the next unobstructed leg. Ease into each turn.
 let beforeSeat=max(...m.sit.map(([start,end])=>interval(t,start-.84,end+.06,1.5)));
 const advancing=(ease(speed,.024,.36))*(1-max(beforeSeat,satPose));
 if(advancing){
   let future=sample(tr,t+1.45,false,true);
   if(norm(future[0]-a[0],future[1]-a[1])>.096)heading=ang(heading,atan2(future[1]-a[1],future[0]-a[0]),.59);
   yaw=ang(yaw,heading,advancing);tilt=lin(tilt,-.121,advancing)
 }
 if(room==='K'&&speed<.031){let k=room==='K'&&p[0]<13.28?PI:PI/2;yaw=ang(yaw,k,ease(.031-speed,0,.031))}
 return [yaw,sat(tilt,-.54,.56),advancing]
}
// Precompute a seekable look direction. The camera turns independently of the
// walking track, including the moment when a guest steps back into a chair.
// Unwrapped, rate-limited headings make scrubbing and playing agree at each time.
const bearings=new Map();
function eyeTurn(n,w,t,low,still){
 const key=[n,w,+low,+still].join('/'),rate=5;
 let table=bearings.get(key);
 if(!table){
    const run=S.runs[n],tr=run.tracks[w].p,m=run.mapping[w],Q=timelines[w[0]],len=4200*rate+1;
    const raw=new Float32Array(len*2),mov=new Float32Array(len*2),curves=new Float32Array(len*2);
    let seg=0;
    for(let i=0;i<len;i++){
       let tm=sat(i/rate,tr[0][0],tr.at(-1)[0]);
       while(tm>=Q[seg][1]&&seg<Q.length-1)seg++;
       let pos=sample(tr,tm,false,true),eye=moveEye(pos,m,tm,seatMove(tm,still),low);
       let v=visual(tm,eye,tr,m,Q,seg,groupAt(pos),run.tracks);
       raw[2*i]=v[0];raw[2*i+1]=v[1]
    }
    let yr=raw[0],pr=raw[1],prev=0;
    for(let i=0;i<len;i++){
       let y=0,x=0,p=0;
       for(let q=-2;q<=2;q++){
         let j=2*sat(i+q+3,0,len-1),wgt=3-abs(q);
         y+=sin(raw[j])*wgt;x+=cos(raw[j])*wgt;p+=raw[j+1]*wgt
       }
       let da=short(atan2(y,x)-yr);
       if(abs(da)>2.78&&abs(prev)>.105&&prev*da<0)da+=prev>0?PI*2:-PI*2;
       prev=sat(da,-76*rad/rate,76*rad/rate);yr+=prev;
       pr+=sat(p/9-pr,-36*rad/rate,36*rad/rate);
       mov[i*2]=yr;mov[i*2+1]=pr
    }
    for(let i=0;i<len;i++)for(let h=0;h<2;h++){
       let s=0;
       for(let q=-3;q<=3;q++)s+=mov[2*sat(i+q,0,len-1)+h]*(4-abs(q));
       curves[2*i+h]=s/16
    }
    table=curves;
    if(bearings.size>14)bearings.delete(bearings.keys().next().value);
    bearings.set(key,table)
 }
 const x=t*rate,i=Math.floor(x),j=min(i+1,table.length/2-1);
 return [short(lin(table[2*i],table[2*j],x-i)),lin(table[2*i+1],table[2*j+1],x-i)]
}
function atClock(n,w,t,low=false,still=false){
 const r=S.runs[n],ts=r.tracks,m=r.mapping[w],tr=ts[w].p,side=w[0],seq=timelines[side];
 let s=seq.findIndex(q=>q[0]<=t&&t<q[1]);if(s<0)s=seq.length-1;
 let cue=seq[s],beat=cue[7].find(v=>v[0]<=t&&t<v[1])||cue[7].at(-1);
 let a=tr[0][0],b=tr.at(-1)[0],present=(t>=a&&t<=b);
 let sampleTime=sat(t,a,b),pos=sample(tr,sampleTime,false,true);
 let here=groupAt(pos),eq=seatMove(t,still),h=moveEye(pos,m,t,eq,low);
 let look=eyeTurn(n,w,sampleTime,low,still);
 let people=[];
 for(let [k,v] of Object.entries(ts)){
    let xy=sample(v.p,t);if(!xy||k===w||xy[0]<=-.045||xy[0]>15.01)continue;
    let guest=Boolean(r.mapping[k]),zone=groupAt(xy),[heading,speed]=velocity(v.p,t),satPos=0;
    let ang0=0,id=v.role;
    if(guest||k.includes('尾')){
      if(guest)satPos=seating(r.mapping[k],t);
      let key=timelines[k[0]]?.[s]?.[6]||cue[6];
      if(guest&&timelines[k[0]][s].slice(0,2).join()!==cue.slice(0,2).join())key=timelines[k[0]].find(a=>a[0]<=t&&t<a[1])?.[6]||key;
      let at=zone==='K'?S.focus[k[0]==='B'?'S4':'S5']:focusPos(t,key,ts);
      ang0=atan2(at[1]-xy[1],at[0]-xy[0]);
      if(satPos>0)ang0=ang(ang0,t<1400?PI/2:-PI/2,satPos)
    }else if(k[0]==='K'){
      ang0=t<1650?-PI/2:PI/2;
      if(k==='K07'||k==='K10'&&t<2963||k==='K13')ang0=PI;
      if(k==='K08')ang0=0;
      if(k==='K14')ang0=ang(PI/2,0,interval(t,3723,3757,4.6));
      if(k==='K05')ang0=ang(-PI/2,PI,interval(t,1587,1605,4.0))
    }else{
      let mark={R1:[2.25,1.95],R2:[7.53,.97],R3:[12.21,2.32],R4:[11.99,7.50],R5:[7.48,8.88],R6:[3.46,7.65],K:[7.,6.46]}[zone];
      if(k==='F'&&(t>=1710&&t<1814||t>3723&&t<4006))mark=t<2000?S.focus.G4:t<3840?S.focus.G6:S.focus.H10;
      if(k==='V'&&t<380&&zone==='K')mark=[2.83,3.82];
      if(k==='P'&&zone==='K')mark=[8.51,5.82];
      if(k==='F'&&t>2520&&t<2652)mark=S.focus.G5;
      ang0=atan2(mark[1]-xy[1],mark[0]-xy[0])
    }
    let facing=ang(ang0,heading,ease(speed,.032,.43)*(1-satPos));
    people.push({key:k,p:xy,guest,seat:satPos,role:id,zone,facing,phase:speed,actor:v.actor})
 }
 let stage=S.shift.find(([a,b])=>a<=t&&t<b);
 let mask=stage&&stage[2][0]==='V'?stage[2][1]:null;
 return {t,n,w,side,m,people,a,b,pos:h,here,look,seat:seating(m,t),cue,beat,eq,low,mask,stage,present:present&&!(here==='R6'&&pos[0]<.02),seg:s}
}
const timelines={A:S.clock.filter(o=>o[3]!=='B'),B:S.clock.filter(o=>o[3]!=='A')};
const ID=()=>[1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1],
 T=(x=0,y=0,z=0)=>[1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1],
 Scale=(x,y,z)=>[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1],
 Rz=a=>[cos(a),sin(a),0,0,-sin(a),cos(a),0,0,0,0,1,0,0,0,0,1],
 Ry=a=>[cos(a),0,-sin(a),0,0,1,0,0,sin(a),0,cos(a),0,0,0,0,1],
 Rx=a=>[1,0,0,0,0,cos(a),sin(a),0,0,-sin(a),cos(a),0,0,0,0,1],
 dot=(u,v)=>u[0]*v[0]+u[1]*v[1]+u[2]*v[2],
 mp=(m,v)=>[0,1,2].map(i=>m[i]*v[0]+m[4+i]*v[1]+m[8+i]*v[2]+m[12+i]),
 mul=(a,b)=>{let c=[];for(let j=0;j<4;j++)for(let i=0;i<4;i++)c.push(a[i]*b[j*4]+a[i+4]*b[j*4+1]+a[i+8]*b[j*4+2]+a[i+12]*b[j*4+3]);return c},
 stack=(...seq)=>seq.reduce(mul),
 around=(p,v)=>stack(T(...p),v,T(...p.map(x=>-x)));
function viewpoint(pos,yaw,tilt,aspect,fov,roll=0){
 const c=cos(yaw),s=sin(yaw),a=cos(tilt),b=sin(tilt);
 const f=[c*a,s*a,b],r=[s,-c,0],u=[-c*b,-s*b,a];
 const x=r.map((x,i)=>x*cos(roll)+u[i]*sin(roll)),y=u.map((val,i)=>val*cos(roll)-r[i]*sin(roll));
 const t=Math.tan(fov*rad*.5),sx=1/t,sy=aspect/t;
 const ne=.042,fa=24,k=(fa+ne)/(fa-ne),q=2*fa*ne/(fa-ne);
 const m=[];
 for(let i=0;i<3;i++)m.push(x[i]*sx,y[i]*sy,f[i]*k,f[i]);
 let d=dot(f,pos);
 m.push(-dot(x,pos)*sx,-dot(y,pos)*sy,-d*k-q,-d);
 return {m,f,x,y,sx,sy}
}
async function setup(can) {
 const g=can.getContext('webgl2',{antialias:true,alpha:false,preserveDrawingBuffer:true});
 if(!g||typeof DecompressionStream!=='function')throw Error('此设备未启用 WebGL 2 或解压功能');
 const pg=g.createProgram();
 const vs=`#version 300 es
 precision highp float;
 layout(location=0) in vec3 pos;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec3 dye;
 layout(location=3) in vec4 mat;
 uniform mat4 vp,model;
 uniform float radius;
 uniform vec3 centre,tint;
 out vec3 P,N,C,local;
 out vec4 material;
 void main(){
   local=pos*radius+centre;
   P=(model*vec4(local,1.)).xyz;
   gl_Position=vp*vec4(P,1.);
   C=dye*tint;
   N=normalize(mat3(model)*normal);
   material=mat;
 }`;
 const fs=`#version 300 es
 precision highp float;
 in vec3 P,N,C,local;
 in vec4 material;
 out vec4 pixel;
 uniform vec3 eye,target;
 uniform float amb;
 uniform sampler2D archive;
 uniform vec4 tile;
 uniform vec2 screenSize;
 uniform vec2 focus;
 float hash(vec3 p){
   p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
 }
 float text(vec3 p){
   vec3 i=floor(p);vec3 f=fract(p);f=f*f*(3.-2.*f);
   return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+1.),f.x),f.y),f.z);
 }
 void main(){
   if(tile.z>.001){
     vec2 uv=vec2(local.x,-local.z)/screenSize+.5;
     vec3 movie=texture(archive,tile.xy+clamp(uv,.009,.991)*tile.zw).rgb;
     movie*=.915+.085*cos(uv.y*6.283*96.);
     pixel=vec4(movie*(.737+.25*amb),1.);return;
   }
   float d=distance(P,eye);
   vec3 v=(eye-P)/max(d,.0001),n=normalize(N);
   if(dot(v,n)<0.)n=-n;
   float up=clamp(.5+.5*n.z,0.,1.);
   vec3 spot=vec3(focus,3.094)-P;
   float a=clamp(dot(normalize(spot),n),0.,1.);
   vec3 neo=vec3(.78,.96,1.)*(.49+.34*up+.27*a);
   vec3 h=normalize(vec3(-.614,.55,.596)+v);
   float f=pow(max(1.-dot(v,n),0.),3.0);
   float gloss=pow(max(0.,dot(n,h)),mix(70.,9.,material.y));
   float worn=material.a*(.36*text(P*4.5)+.25*text(P*17.)-.327)+.025*(hash(floor(P*710.))-.5);
   vec3 lamp=vec3(.95,.46,.185)*(max(0.,dot(n,normalize(vec3(.31,-.6,.67))))*.34);
   vec3 col=C*(neo+lamp)*(.893+.152*min(1.,1.36*P.z)+worn);
   col+=vec3(.66,.87,1.)*((.082+.43*material.x)*gloss+f*.116);
   float hit=length(P-target);
   float pool=1.-smoothstep(.25,3.53,hit);
   col*=1.-.21*smoothstep(1.,7.55,d);
   vec3 dark=col*(.036+pool*.437)+pow(pool,4.)*f*vec3(.025,.087,.092);
   dark+=vec3(.014,.022,.024)*max(0.,1.-d*.33);
   col=mix(dark,col*(.92+.11*pool),amb);
   col+=material.b*C*(.064+.148*amb);
   pixel=vec4(clamp(col,vec3(0.),vec3(1.)),1.);
 }`;
 for(const [type,src] of [[g.VERTEX_SHADER,vs],[g.FRAGMENT_SHADER,fs]]){
   let sh=g.createShader(type);g.shaderSource(sh,src);g.compileShader(sh);
   if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));g.attachShader(pg,sh)
 }
 g.linkProgram(pg);
 if(!g.getProgramParameter(pg,g.LINK_STATUS))throw Error(g.getProgramInfoLog(pg));
 g.useProgram(pg);
 let u=Object.fromEntries('model vp radius centre tint eye amb target archive tile screenSize focus'.split(' ').map(k=>[k,g.getUniformLocation(pg,k)]));
 const raw=Uint8Array.from(atob(stream),v=>v.charCodeAt(0));
 const ab=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 if(ab.byteLength!==Object.values(S.parts).reduce((n,x)=>n+x.total,0)*16)throw Error('网格不完整');
 const buffer=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,buffer);g.bufferData(g.ARRAY_BUFFER,ab,g.STATIC_DRAW);
 for(const [j,n,ty,d] of [[0,3,g.SHORT,0],[1,3,g.BYTE,6],[2,3,g.UNSIGNED_BYTE,9],[3,4,g.UNSIGNED_BYTE,12]]){
   g.enableVertexAttribArray(j);g.vertexAttribPointer(j,n,ty,true,16,d)
 }
 g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);g.activeTexture(g.TEXTURE0);g.uniform1i(u.archive,0);
 const slides={};
 for(let [key,[start,end,sps,col,row,src]] of Object.entries(S.media)){
    let tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,tex);
    let img=new Image();img.src='data:image/jpeg;base64,'+src;await img.decode();
    g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,img);
    for(let [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);
    slides[key]={start,end,sps,col,row,tex}
 }
 const A=S.parts;
 const staticKeys=Object.keys(A).filter(k=> k.startsWith('frame/')||k==='ceiling'||k==='H11'||k==='H12'||k==='H13'||(!k.includes('/')&&k!=='P26'&&/^[GPQJLT]\d/.test(k)));
 const same=[1.,1.,1.];
 let camera,review,eye,count=0,tri=0;
 function draw(k,m=null,color=same){
   let part=A[k];
   if(!part)throw Error('场内缺件 '+k);
   m=m||part.matrix;
   let r=part.r*1.734*max(hypot(...m.slice(0,3)),hypot(...m.slice(4,7)),hypot(...m.slice(8,11)));
   let c=mp(m,part.c).map((q,i)=>q-eye[i]);
   let d=dot(camera.f,c);
   if(d+r<0.01||abs(dot(c,camera.x))*camera.sx>d+r*(1+camera.sx)||abs(dot(c,camera.y))*camera.sy>d+r*(1+camera.sy))return;
   g.uniformMatrix4fv(u.model,false,m);g.uniform1f(u.radius,part.r);
   g.uniform3fv(u.centre,part.c);g.uniform3fv(u.tint,color);
   g.drawArrays(g.TRIANGLES,part.first,part.total);count++;tri+=part.total/3
 }
 function box(p,d,col,rot=0,parent=ID()){
   draw('cube',stack(parent,T(...p),Rz(rot),Scale(...d)),col)
 }
 function movie(id,t,body,pose,w,h){
   const {start,end,sps,col,row,tex}=slides[id];
   if(t>=start&&t<end){
     const i=Math.floor((t-start)*sps);
     g.bindTexture(g.TEXTURE_2D,tex);
     g.uniform4f(u.tile,(i%col)/col,Math.floor(i/col)/row,1/col,1/row);
     g.uniform2f(u.screenSize,w,h);draw(body,pose);
     g.uniform4f(u.tile,0,0,0,0)
   }else if(id!=='G6V')draw(body,pose,[.21,.19,.183])
 }
 function mechanisms(z){
   let {t,eq,here,mask}=z;
   for(let j of ['P14','P22']){
      let w=S.tubes[j];movie(j,t,j+'/screen',w.pos,w.dim[0],w.dim[2])
   }
   if(here==='R6')movie('G6V',t,'cube',stack(T(3.03,5.612,1.50),Rz(PI),Scale(2.096,.007,1.572)),1,1);
   for(let i of [-1,1]){
      let k='P16/'+i;
      draw(k,mul(A[k].matrix,around([.237*1.34*i,-.299,1.4611],Ry(-(sat(t,1690,1770)-1690)*1.9062))))
   }
   // Every shutter and the four independently moving seat tops originate from the assembly itself.
   for(let i=0;i<12;i++){
      let k='G3/'+(450+192*i);
      let theta=8+5*interval(t,1501,1610,1)+86*interval(t,1583.77,1610,2.78);
      draw(k,mul(T(...A[k].matrix.slice(12,15)),Rx(theta*rad)))
   }
   let gate=.09*interval(t,3163.3,3164.75,2.56)+ease(t,3922,3922+85/24);
   for(let j of [-1,1])for(let i=0;i<3;i++){
      let k='G6/'+j+'/'+i;
      draw(k,mul(T(j*i*.385*gate,0,0),A[k].matrix))
   }
   for(let k of ['T1A','T1B','T2A','T2B']){
      let id=k+'/top',base=A[id].matrix,tilt=around([base[12],base[13],.237],Ry(eq[0]));
      draw(id,mul(k[1]==='1'?tilt:T(0,0,eq[1]),base))
   }
   if(here!=='K'){
      draw('set/'+here);
      const id=here[1];
      if(['2','5'].includes(id)){
         let active=id==='2'?(t>=710&&t<847||t>=910&&t<926):(t>=2290&&t<2457||t>=2620&&t<2674);
         let move=id==='2'?sat(t-710,0,137)*.361+sat(t-910,0,16)*.236:-sat(t-2430,0,27)*.574-sat(t-2660,0,14)*.26;
         if(active)for(let j=0;j<7;j++){
            let k='slide/G'+id+'/'+j,m=A[k].matrix.slice();m[14]=-.99+((j*.75+move+52.5)%5.25);
            draw(k,m)
         }
      }
   }
   // The sight into the shared lane is closed from either side while that bay is idle.
   let open={1:(t>=229&&t<470),2:(t>=636&&t<1008),3:(t>=1500&&t<1613),4:(t>=1680&&t<1840),5:(t>=2272&&t<=2979),6:(t>=3150&&t<3960)};
   for(let k=1;k<=6;k++){
     let [x,y,w]=S.windows['V'+k];
     if(here==='K'||here[1]!==String(k)||!open[k]){
        let sig=k>3?-1:1;
        box([x,y+sig*.091,1.578],[w-.061,.013,2.536],[.026,.034,.041])
     }
   }
   if(t>=2953)draw('H6');if(t>=2950)draw('H9');
   if(t>=3860)draw('H10');
   if(t>=364.6&&t<366.04){
       let a=ease(t,364.6,366.04);
       draw('H7',mul(T(3.28+.827*a,4.39,1.15+1.04*a),Ry(.77*a)))
   }
   let bp=sample(S.basin,t);draw('P26',bp?T(...bp):null)
 }
 function leaves(t){
    for(let [k,L] of Object.entries(S.leaves)){
      let a=doorFrac(L,t)*PI/2,h=k.startsWith('D')?2.332:2.798;
      for(let w of L.wings){
        let dir=w.ax.map((v,i)=>v*cos(a)+w.normal[i]*sin(a)),yaw=atan2(dir[1],dir[0]);
        let m=mul(T(...w.origin),Rz(yaw)),q=w.span*.5;
        box([q,0,h*.5],[w.span,.046,h],[.145,.287,.278],0,m);
        box([q,0,h*.68],[w.span-.076,.048,h*.398],[.117,.211,.236],0,m);
        for(let j of [-1,1])box([q,j*.022,.383],[w.span-.072,.004,.27],[.225,.29,.27],0,m);
        box([w.span-.102,0,1.048],[.067,.061,.27],[.604,.425,.188],0,m);
        box([q,0,.125],[w.span-.01,.051,.14],[.093,.12,.126],0,m)
      }
    }
    for(let k of ['E1','E6']){
      let [x,y,w]=S.doors[k];
      let keep=k==='E1'?1-ease(t,29,32):ease(t,4095,4100);
      let h=2.348,yaw=k==='E1'?0:PI/2;
      let o=stack(T(x,y),Rz(yaw),T(-w*.5+.055),Rz((k==='E1'?-1:1)*keep*PI/2));
      box([(w-.11)/2,0,h*.5],[w-.11,.052,h],[.12,.234,.249],0,o);
      box([(w-.11)/2,0,1.04],[w-.18,.099,.064],[.493,.51,.46],0,o)
    }
    box([1.02,-1.42,1.485],[4,.04,2.97],[.017,.019,.022]);
    box([-1.33,8.52,1.485],[.04,3.77,2.97],[.046,.065,.068])
 }
 function people(z,guests){
   let {t,people,eq}=z;
   for(let p of people){
     let {key,role,seat,phase,facing}=p,[x,y]=p.p,actor=p.actor;
     if(p.guest&&!guests)continue;
     let axis=Rz(facing+PI/2);
     let root=mul(T(x,y),axis);
     if(p.guest||key.includes('尾')){
        let m=S.runs[z.n].mapping[key];
        let h=lin(z.low?1.70:1.55,z.low?1.34:1.22,seat);
        if(seat&&m.T<7)root=mul(t<1400?around([m.T<4?5.74:7.40,y,.237],Ry(eq[0])):T(0,0,eq[1]),root);
        let tint=key.includes('尾')?[.454,.39,.44]:key.startsWith('A')?[.85,1.027,1.12]:[1.174,.828,.74];
        draw('coat',stack(root,T(0,0,h),Scale(1,1,1+.14*(1-seat)*(h-1.55))),tint);
        if(seat>.5)draw('knees',mul(root,Scale(1,1,h/1.22)));
        else draw('feet',mul(root,Scale(1,1,h/1.55)));
        continue
     }
     if(key[0]==='K'&&z.here!=='K'&&z.here[1]!==z.mask)continue;
     let arm=role==='臂';
     if(arm){
        if(key==='K02'&&!(t>=353&&t<370)||key==='K04'&&!(t>=866&&t<893))continue;
        role='L'
     }
     let {effect,keys}=rigAt(p,t);
     for(let [bone,m] of Object.entries(effect))draw(keys[bone][0],m)
   }
 }
 function paint(z,look,mode){
   eye=z.pos;count=0;tri=0;
   const here=S.rooms[z.here];
   let target=focusPos(z.t,z.cue[6],S.runs[z.n].tracks);
   let size=can.getBoundingClientRect(),density=min(window.devicePixelRatio||1,mode.running?1.:1.45);
   density=min(density,sqrt((mode.running?815000:1640000)/(size.width*size.height)));
   let w=max(1,Math.round(size.width*density)),h=max(1,Math.round(size.height*density));
   if(can.width!==w||can.height!==h){can.width=w;can.height=h}
   let fov=sat(mode.fov+(w/h<1?-12:0),58,112);
   let roll=z.m.T===7?0:-z.eq[0]*sin(look[0]);
   camera=viewpoint(eye,look[0],look[1],w/h,fov,roll);
   g.viewport(0,0,w,h);g.clearColor(.021,.03,.036,1);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   g.uniform3fv(u.eye,eye);g.uniformMatrix4fv(u.vp,false,camera.m);
   g.uniform1f(u.amb,mode.lowlight?0:1);g.uniform3fv(u.target,target);
   g.uniform2f(u.focus,(here[1]+here[3])/2,(here[2]+here[4])/2);
   for(let k of staticKeys)draw(k);
   leaves(z.t);mechanisms(z);people(z,mode.friends);
   return {count,tri,w,h,fov}
 }
 can.addEventListener('webglcontextlost',ev=>{ev.preventDefault();warning('绘图设备已中断，请重新打开当前页。')},{once:true});
 return paint;
}
