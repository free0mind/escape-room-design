/* Audit the actual rendered sightlines, including all the other students.
   Uses the same indexed vertices, skinning matrices and camera projections as
   the browser walk. Off-screen non-MS render target for unambiguous pixel masks. */
const {run,checkPage,assert,names,check}=require('./proofsites.cjs'),fs=require('fs'),path=require('path');
names.duet='04_Blender/逐人跟场.html';
const dest=path.resolve(check,'../audience');
fs.mkdirSync(dest,{recursive:true});
const vertex='#version 300 es\n'+`precision highp float;
layout(location=0) in vec3 p;
layout(location=3) in float mat;
layout(location=4) in float boneIndex;
uniform mat4 vp, obj, skeleton[38];
uniform bool rig;
uniform float precisionUnit;
flat out int bone;
flat out int sampleMat;
void main(){
 mat4 D=obj;
 if(rig)D*=skeleton[int(boneIndex)];
 vec4 loc=D*vec4(p*precisionUnit+vec3(7.5,5.,1.5),1.);
 sampleMat=int(mat);bone=int(boneIndex);gl_Position=vp*loc;
}`;
const fragment=`#version 300 es
precision highp float;
precision highp int;
flat in int bone;
flat in int sampleMat;
uniform int focusType, onlyPart, figure, ruby;
out vec4 outColor;
void main(){
 bool a=false,b=false;
 bool R=bone>=7&&bone<18;
 bool L=bone>=20&&bone<31;
 if(focusType==1){a=figure==1||figure==2;b=figure==2;}
 if(focusType==2){a=figure==3;b=a&&sampleMat==ruby;}
 if(focusType==3){a=figure==4&&bone==4;b=a;}
 if(focusType==4){a=figure==5&&R;b=a&&bone!=7;}
 if(focusType==5){a=(figure==5&&L)||figure==6;b=figure==5&&L;}
 if(focusType==6){a=figure==5&&(bone==2||bone==3||bone==4);b=figure==5&&bone==3;}
 if(focusType==7){a=figure==5&&R;b=a&&bone>=10&&bone<=13;}
 if(focusType==9){a=figure==11;b=a&&sampleMat==ruby;}
 if(focusType==8){a=(figure==5&&L)||(figure==7&&R);b=figure==5&&L;}
 if(onlyPart>0&&!a)discard;
 outColor=vec4(a?1.:0.,b?1.:0.,float(figure)/255.,1.);
}`;
async function install({w,h,vs,fs}){
  const E=window.duet.configs[0].cam.engine,g=E.gl,C=E.canvas;
  const program=g.createProgram();
  for(const [type,txt] of [[g.VERTEX_SHADER,vs],[g.FRAGMENT_SHADER,fs]]){
    const s=g.createShader(type);g.shaderSource(s,txt);g.compileShader(s);
    if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
    g.attachShader(program,s)
  }
  g.linkProgram(program);if(!g.getProgramParameter(program,g.LINK_STATUS))throw Error(g.getProgramInfoLog(program));
  let fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);
  for(const [chan,fmt] of [[g.COLOR_ATTACHMENT0,g.RGBA8],[g.DEPTH_ATTACHMENT,g.DEPTH_COMPONENT24]]){
    const r=g.createRenderbuffer();g.bindRenderbuffer(g.RENDERBUFFER,r);
    g.renderbufferStorage(g.RENDERBUFFER,fmt,w,h);g.framebufferRenderbuffer(g.FRAMEBUFFER,chan,g.RENDERBUFFER,r);
  }
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('mask framebuffer');
  g.bindFramebuffer(g.FRAMEBUFFER,null);
  const byStart=new Map();
  const key=o=>o.name==='J1-Palm0'?1:o.name==='J1-Palm1'?2:o.name==='J5-Band'?3:o.id==='M'?4:o.id==='L'?5:o.name==='J4-Scarf'?6:o.id==='N'?7:o.id==='V'?8:o.id==='U'?9:o.id==='Y02'?11:o.guest||o.id==='G'?10:0;
  for(let v of E.batches){if(byStart.has(v.start*4)&&byStart.get(v.start*4)!==key(v))throw Error('part map');byStart.set(v.start*4,key(v))}
  const locations=Object.fromEntries(['figure','focusType','onlyPart','ruby'].map(k=>[k,g.getUniformLocation(program,k)]));
  const draw=g.drawElements,mask=new Uint8Array(w*h*4);
  const prod=S.plan('贯通');
  const store=new Map();
  function meter(){
    let a=0,b=0,sx=0,sy=0,minX=w,minY=h,maxX=0,maxY=0,peers=0;
    for(let i=0;i<mask.length;i+=4){
      if(mask[i]===255){const ix=i>>2,x=ix%w,y=h-1-Math.floor(ix/w);
        a++;sx+=x;sy+=y;
        if(x<minX)minX=x;if(x>maxX)maxX=x;if(y<minY)minY=y;if(y>maxY)maxY=y
        if(mask[i+1]===255)b++;
      }
      if(mask[i+2]===10)peers++
    }
    return {a,b,x:a?Math.round(sx/a):null,y:a?Math.round(sy/a):null,box:a?[minX,minY,maxX,maxY]:[],peers}
  }
  const roles=['',['J1'],['J5'],['M'],['L'],['J4','L'],['L'],['L'],['L','N'],['Y02']];
  window.auditPose=({n,t,p,delta=0,m=7,offset=[0,0],turn=0,photo=true,step={},anchor=null,prop=null})=>{
    const key=String(n)+p;
    let opt=S.stage(prod,t,m,p,{lane:S.lane(p),blocks:true});
    if(n<9&&opt.cut!==n)throw Error('cue '+key+' '+t);
    let [slot,portal,point]=S.h.plot.view[n===9?4:n-1];
    if(prop){
       let [x,y,z]=prop;
       const e=E.db.objects.Y02.anchor;
       const m=new Float32Array([0,0,-1,0,1,0,0,0,0,-1,0,0,x,y,z,1]);
       opt.lift={Y02:m};
       if(opt.positions.N)opt.positions.N[2]=-155;
       point=prop
    }
    opt.first.eye[2]=(['V2','V7'].includes(portal)?1.54:1.195)+delta/1000;
    opt.first.eye[0]+=offset[0];opt.first.eye[1]+=offset[1];
    for(let [k,[dx,dy]] of Object.entries(step)){
       if(k===p){opt.first.eye[0]+=dx;opt.first.eye[1]+=dy}
       else if(opt.positions[k]){
           const x=opt.positions[k].slice();x[0]+=dx;x[1]+=dy;opt.positions[k]=x
       }
    }
    if(turn&&opt.lift?.Y02){
      const r=turn*Math.PI/180,d=Math.cos(r),s=Math.sin(r);
      let z=opt.lift.Y02,at=ST12_PASS[Math.round((t-2076)*24)].hand;
      for(let j of [0,4,8,12]){
        const x0=j===12?at[0]:0,y0=j===12?at[1]:0,x=z[j]-x0,y=z[j+1]-y0;
        z[j]=d*x-s*y+x0;z[j+1]=s*x+d*y+y0
      }
    }
    if(anchor!==null)opt.parts={'J4-Scarf':ST12.shift(...anchor)};
    let {eye,aim,projection}=E.frame(opt,w,h);
    const ray=[...point,1],dot=j=>ray.reduce((x,v,i)=>x+v*projection[4*i+j],0);
    let ref=[Math.round(w*(1+dot(0)/dot(3))/2),Math.round(h*(1-dot(1)/dot(3))/2)];
    const hero=E.prog,ids=E.U;C.width=w;C.height=h;
    let still=photo?(E.render(C,opt),C.toDataURL('image/jpeg',.923)):null;
    let all,alone,only,by;
    try{
      E.prog=program;E.U={};g.useProgram(program);g.bindFramebuffer(g.FRAMEBUFFER,fb);
      g.uniform1i(locations.focusType,n);
      g.uniform1i(locations.ruby,E.db.materials.findIndex(v=>v.name===(n===9?'chalk':'ruby')));
      g.drawElements=function(mode,count,type,at){
         if(!byStart.has(at))throw Error('index '+at);
         g.uniform1i(locations.figure,byStart.get(at));
         return draw.call(g,mode,count,type,at)
      };
      function compute(settings,isolate){
        g.uniform1i(locations.onlyPart,isolate?1:0);
        E.render(C,{...settings,glass:false});
        g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,mask);
        const code=g.getError();if(code!==0)throw Error('gpu '+code);
        return meter()
      }
      all=compute(opt,false);
      const withCrowd=mask.slice();
      const hidden=new Set([...opt.hide,'P1','P2','P3','P4','P5','P6','P7']);
      alone=compute({...opt,hide:hidden},false);
      only=compute({...opt,include:new Set(roles[n])},true);
      by={};
      for(let i=0;i<mask.length;i+=4)if(mask[i]===255&&withCrowd[i]===0){
        let tag=withCrowd[i+2];by[tag]=(by[tag]||0)+1
      }
      if(all.a>alone.a||alone.a>only.a||alone.peers||only.peers)throw Error('mask ordering '+JSON.stringify({all,alone,only}));
    }finally{
      g.drawElements=draw;g.bindFramebuffer(g.FRAMEBUFFER,null);E.U=ids;E.prog=hero;g.useProgram(hero)
    }
    return {n,t,p,m,delta,offset,step,anchor,prop,eye,aim,ref,all,alone,only,by,still};
  };
  return S.h.plot.view.map(([ts])=>S.seconds(ts));
}
run(async b=>{
 const {p,finish}=await checkPage(b,'duet',1376,853,'','auditPose');
 await p.waitForFunction(()=>window.duet?.configs?.every(u=>u.cam.done),null,{timeout:65000});
 const w=1280,h=720,ts=await p.evaluate(install,{w,h,vs:vertex,fs:fragment});
 let runs=process.argv.slice(2);
 for(const run of runs.length?runs:['0']){
   const list=[];
   let jobs=[];
   if(run==='extra')jobs=JSON.parse(fs.readFileSync(path.join(dest,'job.json')));
   else if(run==='hold'||run==='hem'){
     const timing=run==='hold'?Array.from({length:25},(_,i)=>2076+(63+i)/24):[2077.42,2078.19,2078.66,2079,2079.4,2079.75,2080.1,2080.84];
     for(let t of timing)for(let i=1;i<=7;i++)for(let delta of [-100,0,100]){
       const prefix=(run==='hold'?'hold':'lift')+Math.round((t-2076)*100)+'_'+delta+'_';
       jobs.push({n:9,t,p:'P'+i,delta,prefix,photo:run==='hem'&&(!delta||(t===2079&&delta===-100))});
     }
   }
   else for(let n=1;n<=8;n++)for(let seat of n===3?[1,2,3]:n===4?[4,5,6,7]:[1,2,3,4,5,6,7]){
     jobs.push({n,t:ts[n-1],p:'P'+seat,delta:Number(run),photo:run==='0'})
   }
   for(let job of jobs){
    let z=await p.evaluate(job=>auditPose(job),job);
    let {n,t,p:seat,all,alone,only,still}=z;
    if(still)fs.writeFileSync(path.join(dest,(job.prefix||'')+n+seat+'.jpg'),Buffer.from(still.split(',')[1],'base64'));
    delete z.still;list.push({...z,task:job.prefix});
    console.log('EYE',run,n,seat,t,'seen',all.a,'part',all.b,'bare',alone.a,'max',only.a,'other',z.by[10]||0,'center',all.x,all.y)
   }
   fs.writeFileSync(path.join(dest,'pixels-'+run+'.json'),JSON.stringify({w,h,list}))
 }
 await finish();
}).catch(e=>{console.error(e);process.exitCode=1})
