/* A separate first-person light pass. Intentionally excluded from show,
   equipment, gallery, timed player viewpoints and rehearsal page renders. */
(()=>{
'use strict';
const info=StationScout;
const pre=`
uniform highp usampler2DArray field;
uniform vec4 site[18],hue[18];
uniform vec3 viewaxis;
uniform int hand,quality;
float oneTap(ivec3 address,float threshold){
 return step(threshold,float(texelFetch(field,address,0).x));
}
// Instead of relying on WebGL cube-map array extensions, each light has
// six integer depth sheets, generated at the lamp in world coordinates.
float maskAt(vec3 line,float nl,int k){
 vec3 a=abs(line);vec2 p;int face;float d;
 if(a.x>max(a.y,a.z)){face=line.x>0.?0:1;p=line.yz;d=a.x;}
 else if(a.y>a.z){face=line.y>0.?2:3;p=line.xz;d=a.y;}
 else{face=line.z>0.?4:5;p=line.xy;d=a.z;}
 int layer=k*6+face;
 vec2 f=clamp((p/max(.00001,d)+1.)*128.-.5,vec2(0.),vec2(254.999));
 ivec3 at=ivec3(ivec2(f),layer);
 float bias=.004+d*(.0024+.008*min(3.,1./max(nl,.01)-.88));
 float depth=(d-bias)*4096.;
 if(quality==0)return oneTap(ivec3(ivec2(f+.5),layer),depth);
 vec2 w=fract(f);
 float x0=mix(oneTap(at,depth),oneTap(at+ivec3(1,0,0),depth),w.x);
 float x1=mix(oneTap(at+ivec3(0,1,0),depth),oneTap(at+ivec3(1,1,0),depth),w.x);
 return mix(x0,x1,w.y);
}
vec3 brdf(vec3 N,vec3 V,vec3 L,vec3 albedo,float ndl,float ndv,vec3 F,float metal,float rough){
  vec3 H=normalize(L+V);
  float nh=max(.0,dot(N,H)),vh=max(.0,dot(V,H));
  float a=rough*rough;float a2=a*a;
  float d=nh*nh*(a2-1.)+1.;
  float k=.125*(rough+1.)*(rough+1.);
  float vis=(ndl*(1.-k)+k)*(ndv*(1.-k)+k);
  vec3 fres=F+(1.-F)*pow(1.-min(vh,1.),5.);
  vec3 spec=(a2/(max(.0001,d*d)*max(.001,4.*vis)))*fres;
  return (albedo*mix(.96,.022,metal)*(1.-fres)+min(vec3(5.),spec))*ndl;
}
`;
const pass=`
 if(flags==0 && hand>=0){
   vec3 room=vec3(.126,.152,.168)*(.56+.44*sky);
   float bounce=.69+.31*smoothstep(.0,.78,point.z);
   vec3 warm=vec3(.072,.047,.022)*(.55+.45*dot(N,normalize(vec3(.6,.8,.1))));
   c=(base*(room+warm)*mix(1.,.21,metallic)*bounce+F*curv*.37)*modAO;
   float g=clamp(rough,.21,.93);
   vec3 emit=vec3(.0);
   vec3 N0=normalize(nor);if(dot(N0,V)<.0)N0=-N0;
   // In inspection mode the operator's torch is at the camera. A visible
   // fragment already lies on an unobstructed ray from that same point.
   if(hand==0){
    vec3 lum=vec3(0.);
    for(int s=0;s<18;s++){
      vec3 ray=site[s].xyz-point;
      float rr=dot(ray,ray),edge=rr*site[s].w;
      if(edge>1.)continue;
      vec3 L=ray*inversesqrt(max(rr,.00001));
      float ndl=max(0.,dot(N,L));
      if(ndl<.002)continue;
      float cone=s<11?(.073+.927*smoothstep(-.08,.59,L.z)):1.;
      float fade=1.-edge*edge;fade=fade*fade;
      float gain=maskAt(-ray,max(dot(N0,L),.027),s);
      vec3 E=hue[s].rgb*((cone*fade)/(.49+rr));
      lum+=brdf(N,V,L,base,ndl,ndv,F,metallic,g)*E*gain;
      if(s<11&&rr<.264)emit+=hue[s].xyz*.23*(1.-smoothstep(.0,.264,rr));
    }
    c+=lum*mix(.39,1.,ao);
    c+=base*glow*(.37+emit*.65);
    c=mix(c,vec3(.19,.233,.258),.19*smoothstep(.87,10.5,dist));
   }else{
    vec3 axis=-viewaxis;
    float h=dot(axis,V);
    float fall=clamp((h-.806)*7.35,0.,1.);
    float chip=.89+.11*cos(70.*(1.-h));
    float beam=(.015+.32*fall+.37*smoothstep(.88,.97,h)+.31*smoothstep(.942,.999,h));
    float power=4.8*chip*beam*beam/(1.26+dist*dist);
    vec3 colorC=vec3(.98,.939,.79);
    vec3 lit=brdf(N,V,V,base,ndv,ndv,F,metallic,max(.33,g));
    c=c*vec3(.019,.029,.043)+lit*power*colorC*mix(.66,1.,ao)+base*glow*.006;
   }
   c+=.022*rim*ao*vec3(.45,.55,.64)*(hand==0?1.:.028);
   c=pow(aces(c*exposure),vec3(1./2.2));
   if(alpha<.1){c=mix(vec3(.10,.231,.25),vec3(.61,.73,.76),rim);alpha=.018+.14*rim;if(hand!=0)c*=.34;}
   color=vec4(c,alpha);
   return;
 }
`;
function fragment(src){
 if(info.depth!==256||info.lamps.length!==18)throw Error('检查灯光尺寸');
 return src.replace('vec3 normals(',pre+'\nvec3 normals(')
           .replace('if(night>0.){',pass+'\nif(night>0.){');
}
async function prepare(stage,h,bin,expand){
 const g=stage.gl,n=info.lamps.length;
 const [atlas,free,shell]=await Promise.all([info.shadow,info.free,info.shell].map(expand));
 delete info.shadow;
 if(atlas.byteLength!==12*n*256*256)throw Error('检查灯光数据');
 info.free=new Uint8Array(free);info.shell=new Uint8Array(shell);
 g.activeTexture(g.TEXTURE3);
 const tex=g.createTexture(),target=g.TEXTURE_2D_ARRAY;g.bindTexture(target,tex);
 g.texParameteri(target,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(target,g.TEXTURE_MAG_FILTER,g.NEAREST);
 g.texImage3D(target,0,g.R16UI,256,256,n*6,0,g.RED_INTEGER,g.UNSIGNED_SHORT,new Uint16Array(atlas));
 stage.uniform('field','1i',3);
 stage.uniform('site[0]','4fv',new Float32Array(info.lamps.flatMap(([,p,,r])=>[...p,1/(r*r)])));
 stage.uniform('hue[0]','4fv',new Float32Array(info.lamps.flatMap(([,,rgb])=>[...rgb,1])));
 const vert=new Uint8Array(bin),faces=new Uint32Array(bin,h.nv*16,h.ni);
 for(const [id,[old,k,data]] of Object.entries(info.keyart)){
    const i=h.materials.length,j=h.tex.length;
    if(i>=255)throw Error('表面索引过长');
    window.StationTex[j]=data;h.tex[j]=k+'.jpg';
    h.materials.push({...h.materials[old],name:'finish.'+k,tex:j,i});
    let touched=0;
    for(const [ref,,,first,count]of h.parts)if(ref===id){
      for(let t=first;t<first+count;t++){
        const b=16*faces[t]+13;
        if(vert[b]===old){vert[b]=i;touched++}
      }
    }
    if(!touched)throw Error(id+' 纸面索引失配');
 }
 delete info.keyart;
}
function frame(s,o,eye,aim){
 s.uniform('hand','1i',o.scout??-1);
 s.uniform('viewaxis','3fv',ST12.unit(ST12.sub(aim,eye)));
 s.uniform('quality','1i',o.moving?0:1);
}
window.StationSurvey={prepare,frame,fragment}
})();
