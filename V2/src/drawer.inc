/* Standalone object viewer. Reuse one WebGL context: opening the turntable
 pauses the field camera, closing restores its exact previous position. */
(()=>{
'use strict';
function awaitViewer(){
 if(window.scout)return init(scout);
 if(document.querySelector('#loadmsg').textContent.includes('未能打开'))return;
 setTimeout(awaitViewer,45)
}
function init(s){
 const g=s.engine,h=g.db,$=q=>document.querySelector(q),all=q=>[...document.querySelectorAll(q)],cl=ST12.clamp;
 const dlg=$('#cabinet'),holder=$('#turntable'),c=$('#object'),bones=$('#rig');
 const menu=$('#section'),sel=$('#asset'),act=$('#kit-act'),rig=$('#kit-bones'),spin=$('#kit-spin'),quick=$('#kitQuick');
 const sheets=['重点选看','人物','主场道具','手持与替件','旧卷片场','全部'];
 const featured=['M','N','L','V','U','Y21','E02','E03','A02','C03','Y04','J1','J3','J4','T1a','T2a','H17','B07','A15','Y25','Y03','Z01','Z14'];
 const index=Object.keys(h.objects).filter(k=>h.objects[k].file).sort((a,b)=>a.localeCompare(b,'en',{numeric:true}));
 if(index.length!==232)throw Error('模型索引不完整');
 const roles=Object.keys(h.anim);
 const catalog=[featured,['M','N','L','V','U'],index.filter(k=>!h.objects[k].shelf&&!roles.includes(k)),index.filter(k=>/^Y\d/.test(k)),index.filter(k=>/^Z\d/.test(k)),index];
 const note={M:'窄铝筒从肩架挑高。转到背后，可以看到两道接缝间的软管。',N:'阿妮亚在井下第一次出现。进了值班厅，她先看见的是桌上的电话。',L:'莉达没有台词。她靠一双手和一件件熟悉的事，让姐姐认出自己。',V:'维克托戴着缺角的方戒。旧录影里也有这只手。',U:'低窗里的另一双手。用衬衣和替臂改变轮廓。',E02:'电话昨夜响过。答录机里只有短短一声。',J1:'三处支点和一截藏在衣背的替袖。回到候车室，从玻璃外看。',J4:'网边挂住半截灰巾。阿妮亚身上还留着另外一半。',Z01:'已离开站外公路的实习车。它只出现在旧影像里，不占主题内的面积。'};
 const verbs={idle:'站立',step:'步行',touch:'右手',left:'左手',look:'转头',block:'展开',beckon:'带路',seat:'坐下',crouch:'俯身'};
 const put=(el,pairs)=>el.replaceChildren(...pairs.map(([k,name])=>new Option(name,k)));
 put(menu,sheets.map((z,i)=>[i,z+' · '+catalog[i].length]));
 const featuredButtons=[['M','铝罐'],['N','阿妮亚'],['L','莉达'],['E02','电话'],['C03','相机'],['Y04','方戒'],['Z01','实习车']];
 for(const [id,text] of featuredButtons){
   const b=document.createElement('button');b.textContent=text;b.dataset.pick=id;quick.append(b);
   b.onclick=()=>select(id,0)
 }
 let id='M',choice=0,skin='beauty',spinOn=false,showRig=false,phase=0,zoom=1,yaw=0,elev=0,raf=0,stamp=0,runAt=0;
 const held=new Map();
 function reset(){
   let m=h.objects[id];zoom=1;let base=m.yaw??0;
   yaw=base+(id==='Z01'?42:23);elev=roles.includes(id)?7:(m.elev??19);
   if(['A15','H19','B06','Y25','Y07'].includes(id))elev=52;
   if(/^T[12][ab]$/.test(id))elev=14;
   if(id==='Y04')elev=29;
   phase=.21;runAt=0;schedule()
 }
 const mode=b=>skin===b;
 function sync(){
   all('[data-pick]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pick===id)));
   all('[data-skin]').forEach(b=>b.setAttribute('aria-pressed',String(mode(b.dataset.skin))));
   rig.setAttribute('aria-pressed',String(showRig));spin.setAttribute('aria-pressed',String(spinOn));
   spin.textContent=spinOn?'停转':'自转';
 }
 function select(key='M',section=0){
   id=key;const m=h.objects[id];if(!m||!m.file)return;
   if(!catalog[section]?.includes(id))section=catalog.findIndex((a,i)=>i>0&&a.includes(id));
   const list=catalog[section];choice=section;
   if(menu.value!==String(section)||!sel.options.length||sel.options.length!==list.length){
      menu.value=String(section);put(sel,list.map(k=>[k,k+'　'+h.objects[k].title]));
   }else if(![...sel.options].some(x=>x.value===id)){
      put(sel,list.map(k=>[k,k+'　'+h.objects[k].title]))
   }
   sel.value=id;
   $('#kit-id').textContent=id+'   /   '+(m.shelf?'陈列位':(m.zone||'主场'));
   $('#kit-title').textContent=m.title;
   $('#kit-meta').textContent=m.size.map(v=>Math.round(1000*v)).join(' × ')+' mm　'+(roles.includes(id)?'37 骨':Number(m.tris).toLocaleString('en')+' 面');
   $('#kit-count').textContent=(list.indexOf(id)+1)+' / '+list.length;
   $('#kit-voice').textContent=note[id]||'';
   const person=roles.includes(id);
   rig.hidden=act.hidden=!person;
   put(act,person?[['hold','静姿'],...Object.keys(h.anim[id]).map(k=>[k,verbs[k]||k])]:[]);
   showRig=spinOn=false;
   sync();reset();
 }
 function joints(result,state){
   if(!showRig||!Rest[id]){bones.hidden=true;return}
   bones.hidden=false;
   const k=state.motion[id],m=g.cycle(id,k),vp=result.projection;
   const ctx=bones.getContext('2d');
   bones.width=c.width;bones.height=c.height;
   const comb=(t,p)=>{
      let a=[...p,1],v=[0,0,0,0];
      for(let i=0;i<4;i++)for(let j=0;j<4;j++)v[i]+=t[4*j+i]*a[j];
      return [v[0]/v[3],v[1]/v[3],v[2]/v[3]]
   };
   for(let i=0;i<Rest[id].length;i++){
      const b=Rest[id][i],part=m.subarray(i*16,i*16+16);
      const proj=p=>{const a=comb(vp,comb(part,p));return [(1+a[0])*c.width*.5,(1-a[1])*c.height*.5]};
      const a=proj(b.a),v=proj(b.b);
      ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...v);
      ctx.strokeStyle='#101813bd';ctx.lineWidth=4.2;ctx.stroke();
      ctx.strokeStyle=b.name.endsWith('.R')?'#94ffdb':b.name.endsWith('.L')?'#fd9f6f':'#fbedc9';ctx.lineWidth=1.76;ctx.stroke();
      ctx.beginPath();ctx.arc(...a,2.42,0,2*Math.PI);ctx.fillStyle=ctx.strokeStyle;ctx.fill()
   }
 }
 function draw(move=false){
    if(!dlg.open)return;
    const w=holder.clientWidth,t=holder.clientHeight;if(!(w&&t))return;
    const px=Math.min(devicePixelRatio,1.76,Math.sqrt((move?534000:1830000)/(w*t)));
    const x=Math.floor(w*px),y=Math.floor(t*px);
    if(x!==c.width||y!==c.height){c.width=x;c.height=y}
    const pose=roles.includes(id),m=h.objects[id];
    // Long characters can use the vertical field, rather than being fitted
    // to a landscape sphere in a portrait viewport.
    const safe=matchMedia('(max-width:740px) and (min-height:521px)').matches?cl((t-148)/(t*.801),.65,1):1;
    const body=pose?.92*safe/Math.min(1,Math.max(.51,w/t)):1;
    const opt={id,yaw,elev,zoom:zoom*body,inspection:skin};
    if(pose){
       let k=act.value==='hold'?'idle':act.value;
       let u=k==='step'||k==='idle'?phase:.5-.5*Math.cos(phase*Math.PI*2);
       opt.motion={[id]:[k,u]}
    }
    const result=g.render(c,opt);joints(result,opt);
    return result
 }
 function schedule(){if(dlg.open&&!raf)raf=requestAnimationFrame(tick)}
 function tick(t){
   raf=0;if(!dlg.open)return;
   const dt=stamp?cl((t-stamp)/1000,0,.097):0;
   const move=spinOn||held.size||(!act.hidden&&act.value!=='hold');
   if(!held.size&&spinOn)yaw+=dt*23;
   if(!act.hidden&&act.value!=='hold')phase=(phase+dt/(act.value==='step'?1.11:3.15))%1;
   draw(move);stamp=move?t:0;
   if(move)schedule()
 }
 function show(key){
     if(!$('#curtain').hidden)$('#curtain').click();
     window.StationPocketOpen=true;
     s.stop();if(!dlg.open)dlg.showModal();
     skin='beauty';select(index.includes(key)?key:'M');
     schedule()
 }
 document.querySelectorAll('.pack-open').forEach(b=>{b.disabled=false;b.onclick=()=>show(id)});
 $('#objectCard').addEventListener('click',e=>{e.preventDefault();show($('#code').textContent.split(' ')[0])});
 $('#resume').onclick=()=>dlg.close();
 dlg.addEventListener('close',()=>{
    window.StationPocketOpen=false;
    held.clear();stamp=0;spinOn=false;cancelAnimationFrame(raf);raf=0;
    bones.hidden=true;s.draw()
 });
 menu.onchange=()=>{
    const k=+menu.value;sel.replaceChildren();select(catalog[k][0],k)
 };
 sel.onchange=()=>select(sel.value,+menu.value);
 function shift(n){const list=catalog[choice];select(list[(list.indexOf(id)+n+list.length)%list.length],choice)}
 $('#kit-prev').onclick=()=>shift(-1);$('#kit-next').onclick=()=>shift(1);
 $('#kit-back').onclick=reset;
 function scale(v){zoom=cl(v,.35,5.5);schedule()}
 $('#kit-closer').onclick=()=>scale(zoom*1.23);
 $('#kit-farther').onclick=()=>scale(zoom/1.23);
 spin.onclick=()=>{spinOn=!spinOn;sync();schedule()};
 rig.onclick=()=>{showRig=!showRig;sync();schedule()};
 act.onchange=()=>{if(act.value==='hold')phase=.21;schedule()};
 all('[data-skin]').forEach(b=>b.onclick=()=>{skin=b.dataset.skin;sync();schedule()});
 c.addEventListener('wheel',e=>{if(!e.ctrlKey){e.preventDefault();scale(zoom*Math.exp(-.0014*e.deltaY))}},{passive:false});
 c.ondblclick=reset;
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);held.set(e.pointerId,[e.clientX,e.clientY]);schedule()};
 c.onpointermove=e=>{
    if(!held.has(e.pointerId))return;
    const a=held.get(e.pointerId),x=e.clientX,y=e.clientY;
    if(held.size>1){
       const b=[...held.values()].find(v=>a!==v),v=Math.hypot(a[0]-b[0],a[1]-b[1]);
       if(v>9)scale(zoom*Math.hypot(x-b[0],y-b[1])/v)
    }else{yaw-=(x-a[0])*.34;elev=cl(elev+(y-a[1])*.33,-86,89)}
    held.set(e.pointerId,[x,y]);schedule()
 };
 for(const tag of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(tag,e=>{held.delete(e.pointerId);schedule()});
 dlg.addEventListener('keydown',e=>{
   if(e.target.tagName==='SELECT')return;
   if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();shift(e.key==='ArrowRight'?1:-1)}
 });
 new ResizeObserver(schedule).observe(holder);
 window.fieldKit={index,draw,show,select,inspect:()=>({id,choice,zoom,yaw,elev,phase,skin})}
}
awaitViewer()
})();
