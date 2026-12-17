/* Follow two selected audience members on one master clock. Both optics
   are drawn from the station asset bank, with one shared WebGL context. */
(()=>{
'use strict';
const {h,R,cap,all,$,esc,playIcon,clock,time,seconds,lane,icon,file,param,select,playhead,pickLine,digital,active,shref,writeHash,plan,stage,Floor,View,Clock,Projector,Optical}=S;
const q=param(),groups=['贯通','北侧','内循环'],deck=$('#deck'),showback=$('#path');
let n=[4,5,6,7].includes(+q.n)?+q.n:7,prod=plan(groups.includes(q.v)?q.v:'贯通'),solo=-1,blocks=q.blocks!=='0';
const c=new Clock({t:isFinite(seconds(q.t))?seconds(q.t):1604.52,lane:q.lane});
const who=()=>h.plot.team[n].map(v=>'P'+v);
let looping=null,lastPulse=-900,lastMark='',stamp='',frozen=null,planStamp='',busy=false;
const laneLabel=k=>lane(k)==='A'?'西 · A':'东 · B';

const input=$('#num'),main=$('#whole'),fine=$('#fine'),run=$('#run');
const pressed=(el,value)=>el.setAttribute('aria-pressed',String(value));
const set=(el,str)=>{if(el.textContent!==str)el.textContent=str};
function notify(v){if(!v.error)render('image')}
function slots(id,p){
 const w=document.createElement('section');
 w.className='walker';w.setAttribute('aria-label',id?'右画面':'左画面');
 deck.append(w);
 w.innerHTML=`<div class="bar"><div class="tools">
 <select aria-label="${id?'右':'左'}画面玩家"></select><span class="spot"></span><span class="small bearing"></span></div>
 <div class="tools"><button class="btn lamp" title="切换工作光和体验光">工作光</button><button class="btn reset" title="恢复默认视线">回正</button><button class="icon soloBtn" title="单独跟随" aria-label="单独跟随">${icon('frame')}</button></div></div>
 <div class="vista"><canvas class="orbit camera" aria-label="${id?'右':'左'}眼位，可拖动转头"></canvas><canvas class="flat" hidden></canvas>
 <video muted playsinline hidden preload="metadata"></video><div class="stamp"></div><span class="loader">加载站内景物…</span><div class="sub" hidden></div></div>
 <div class="readback"><b></b><span></span><a href="#">联排 ↗</a></div>`;
 const find=sel=>w.querySelector(sel),el=find('select'),cam=new View(find('.camera')),flat=new Floor(find('.flat'));
 const live=find('video'),movie=new Projector(live),hint=find('.stamp');
 const holder=document.createElement('article');$('#content').append(holder);
 const item={w,cam,holder,el,find,flat,p,id,night:false,live,movie,stage:null,sub:find('.sub'),cue:find('.readback b'),name:find('.readback span'),spot:find('.spot'),status:find('.bearing'),hint,loader:find('.loader'),lamp:find('.lamp'),reset:find('.reset'),link:find('.readback a')};
 item.optical=new Optical(()=>notify(item.optical));
 cam.immersive=true;cam.opts={turn:0,tilt:0,zoom:1};
 cam.refresh=()=>{showOne(item,true);links(c.t)};
 cam.c.ondblclick=()=>cam.reset();
 el.onchange=()=>{item.p=el.value;cam.reset(false);onChoice()};
 item.lamp.onclick=()=>{item.night=!item.night;render('light')};
 item.reset.onclick=()=>cam.reset();
 find('.soloBtn').onclick=()=>toggleSolo(solo===id?-1:id);
 return item
}
const configs=[slots(0,q.a||'P1'),slots(1,q.b||'P4')];
configs.forEach((u,id)=>{
 u.night=(q.light||'BB')[id]==='D';
 const [y,z,r]=(q['aim'+id]||'0,0,1').split(',').map(Number);
 if([y,z,r].every(Number.isFinite))u.cam.opts={turn:y%360,tilt:cap(z,-54,54),zoom:cap(r,.46,4.83)}
});
const mini=new Floor($('#plan'),v=>{if(!who().includes(v))return;anchor().p=v;anchor().cam.reset(false);onChoice()});
const anchor=()=>configs[solo<0?0:solo];
function toggleSolo(i){
 solo=i;deck.classList.toggle('solo',solo>=0);
 for(let u of configs){
   u.w.hidden=i>=0&&u.id!==i;
   u.cam.width=solo>=0?1480:990;u.cam.dpi=solo>=0?1.6:1.34;
   const text=i===u.id?'恢复双画面':'单独跟随';
   const b=u.find('.soloBtn');pressed(b,i===u.id);b.setAttribute('aria-label',text);b.title=text;
   if(u.w.hidden){u.optical.clear();u.movie.sync('',0,false);u.live.pause()}
 }
 if(!c.audible)c.route(lane(anchor().p));restartRange();render('layout')
}
function onChoice(){
 const keys=who();
 for(let s of configs){
  if(!keys.includes(s.p)){s.p=keys.find(v=>lane(s.p)===lane(v))||keys[s.id];s.cam.reset(false)}
  s.el.innerHTML=keys.map(k=>'<option>'+k+'</option>').join('');s.el.value=s.p;
  s.w.classList.toggle('b',lane(s.p)==='B');s.spot.textContent=laneLabel(s.p);
 }
 $('.refs b').textContent=n+' 人路径';
 $('#castSize').value=n;showback.value=prod.edition;
 restartRange();render('choice')
}
function showOne(s,force=false){
 if(s.w.hidden)return;
 let t=c.t,route=lane(s.p),spot=prod.section(t,route),opt=active(t,route),media=digital(t,route);
 const outside=t>=3930,caption=pickLine(spot,t),cam=s.cam;
 s.stage=spot;
 const closing=outside&&media&&S.allfiles.has(media.path);
 s.live.hidden=!closing;cam.c.hidden=!!closing||!!s.fallback;s.flat.c.hidden=!!closing||!s.fallback;
 const eyeTime=outside?'放映':opt?'动作 '+String(opt.id).padStart(2,'0'):'走位';
 set(s.lamp,s.night?'体验光':'工作光');pressed(s.lamp,s.night);
 s.reset.disabled=s.lamp.disabled=outside||!!s.fallback;
 set(s.cue,spot.id);set(s.name,spot.title);
 set(s.status,h.rooms[spot.zone]||spot.zone);
 set(s.hint,(s.fallback&&!closing?'平面　':eyeTime+'　')+(outside?media?.id||'尾声':s.p));
 set(s.sub,caption?caption.voice+'　'+caption.text:'');s.sub.hidden=!caption;
 if(closing){
    s.optical.clear();s.movie.sync(file(media.path),t-media.start,c.run&&c.speed===1,force);
 }else{
    if(s.movie.src)s.movie.sync('',0,false,true);
    if(s.fallback){
      s.flat.draw(t,{prod,n,focus:s.p,lane:route,traces:[s.p],labels:true,sets:true,trail:28,future:16});
    }else if(cam.engine){
      const opts={...stage(prod,t,n,s.p,{lane:route,blocks}),...cam.opts,night:s.night?1:0};
      s.optical.feed(media,t,c.run&&c.speed===1,force,opts);
      cam.drawEx(opts)
    }
 }
 const cue=s.cueKey;
 if(cue!==spot.id||force){
   const v=spot;
   s.holder.innerHTML=`<b>${esc(s.p)}　/　${esc(v.id)}</b><h2>${esc(v.title)}</h2>
     <p>${esc(v.player)}</p><p class="note">${esc(v.light)}</p>`;
   s.cueKey=spot.id;
 }
}
function range(){
 let t=c.t,a=prod.section(t,lane(anchor().p));
 return [a.start,a.end]
}
function restartRange(){
 looping=null;c.clear();pressed($('#repeat'),false);set($('#repeat'),'循环本段')
}
function links(t){
 const options=s=>({p:s.p,n,dark:s.night?1:0,blocks:blocks?1:0});
 for(let s of configs)s.link.href=shref(t,lane(s.p),'player',prod.edition,options(s));
 $('#desk').href=anchor().link.getAttribute('href');
 const [aim0,aim1]=configs.map(s=>{let o=s.cam.opts;return [(o.turn||0)%360,o.tilt||0,o.zoom||1].map(x=>+x.toFixed(3)).join(',')});
 let key=[t,n,prod.edition,blocks,...configs.map(s=>s.p+s.night),solo,c.lane,aim0,aim1].join('/');
 if(key!==lastMark){
   lastMark=key;
   writeHash({t:+t.toFixed(2),v:prod.edition,n,a:configs[0].p,b:configs[1].p,blocks:blocks?1:0,light:configs.map(s=>s.night?'D':'B').join(''),lane:c.lane,solo,aim0,aim1})
 }
}
function render(why){
 if(busy||!configs.length)return;
 const now=performance.now(),frame=why==='frame',force=!frame&&why!=='image',t=c.t;
 if(frame&&now-lastPulse<(solo<0?67:46))return;
 busy=true;
 try{
   lastPulse=now;
   for(let s of configs)showOne(s,force);
   const [start,end]=frozen||looping||range();
   if(force||planStamp!==Math.floor(t*2)||why==='layout'){
     mini.draw(t,{prod,n,lane:lane(anchor().p),sets:true,focus:anchor().p,traces:Array.from(new Set(configs.map(s=>s.p))),labels:true,trail:24,future:17});
     planStamp=Math.floor(t*2);links(t)
   }
   if(document.activeElement!==input)setValue(input,clock(t));
   setValue(main,t);fine.min=start;fine.max=end;setValue(fine,t);S.autoRange(fine);S.autoRange(main);
   set($('#tempo'),time(start)+'–'+time(end));
   const state=[c.run,c.lane,c.speed,c.audible,blocks].join('-');
   if(stamp!==state||force){
    playIcon(run,c.run);
    select('#listen button',c.audible?c.lane:'off');
    set($('#state'),c.speed!==1?'变速静音':c.live?'播放声场':c.audible?'已选声道':'环境与配乐');
    set($('#crowd'),blocks?'隐去同伴':'显示同伴');pressed($('#crowd'),!blocks);stamp=state
   }
   if(!frame)links(t);
 }finally{busy=false}
}
function setValue(el,x){if(el.value!==String(x))el.value=x}
function seek(t){
 if(!Number.isFinite(t))return;
 if(looping&&(t<looping[0]||t>=looping[1]))restartRange();
 c.seek(cap(t,0,4200))
}
function step(i){
 const list=prod.lanes[lane(anchor().p)];
 let j=S.at(list,c.t,k=>k.start);
 seek(list[cap(j+i,0,list.length-1)].start)
}
function bind(){
 c.update=(_,why)=>render(why);
 $('#castSize').onchange=e=>{n=+e.target.value;onChoice()};
 $('#path').onchange=e=>{prod=plan(e.target.value);onChoice()};
 $('#crowd').onclick=()=>{blocks=!blocks;render('blocks')};
 $('#swap').onclick=()=>{
  for(let key of ['p','night']){const a=configs[0][key];configs[0][key]=configs[1][key];configs[1][key]=a}
  const [a,b]=configs.map(s=>s.cam.opts);configs[0].cam.opts=b;configs[1].cam.opts=a;onChoice()
 };
 $('#jump').onsubmit=e=>{
  e.preventDefault();const v=seconds(input.value);
  if(!Number.isFinite(v)||v<0||v>4200){S.toast('请输入 00:00 至 70:00 的场内时间。');return}
  input.blur();seek(v)
 };
 input.onfocus=()=>input.select();input.onblur=()=>setTimeout(()=>{if(document.activeElement!==input)setValue(input,clock(c.t))},40);
 run.onclick=()=>c.toggle();$('#prev').onclick=()=>step(-1);$('#after').onclick=()=>step(1);
 $('#rate').onchange=e=>c.rate(+e.target.value);
 $('#repeat').onclick=()=>{
   if(looping){restartRange();return}
   looping=range();pressed($('#repeat'),true);set($('#repeat'),'结束循环');c.segment(...looping,true)
 };
 for(let b of all('#listen button'))b.onclick=()=>{
  let v=b.dataset.value;c.mute(false);
  if(v!=='off'){c.route(v);c.mute(true);if(c.speed===1&&!c.run)c.play()}
 };
 main.oninput=()=>seek(+main.value);fine.oninput=()=>seek(+fine.value);
 fine.onpointerdown=()=>frozen=range();
 const end=()=>{if(frozen){frozen=null;render('stamp')}};
 window.addEventListener('pointerup',end);window.addEventListener('pointercancel',end);
 for(let b of all('[data-go]'))b.onclick=()=>{
    if(+b.dataset.go===1598){configs[0].p='P1';configs[1].p='P4';for(let s of configs)s.cam.reset(false);toggleSolo(-1);onChoice()}
    restartRange();seek(+b.dataset.go)
 };
 $('#ticks').innerHTML=h.cues.filter(q=>q.cut).map(q=>`<i style="left:${100*q.start/4200}%"></i>`).join('');
 addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||e.target.matches('input,select,button,textarea')||e.defaultPrevented)return;
    if(e.code==='Space'){e.preventDefault();c.toggle()}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(c.t+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?10:1))}
    if(e.key==='['||e.key===']')step(e.key==='['?-1:1)
 });
 new ResizeObserver(()=>{if(!busy)render('size')}).observe(deck)
}
function boot(){
 bind();onChoice();
 toggleSolo(['0','1'].includes(q.solo)?Number(q.solo):-1);
 if(['A','B'].includes(q.lane))c.route(q.lane);
 configs.forEach(s=>{
    s.cam.setup().catch(()=>{s.fallback=true;s.loader.hidden=true}).finally(()=>{s.loader.hidden=true;render('ready')})
 });
 window.duet={c,configs,seek,render,read:()=>({t:c.t,n,solo,blocks,run:c.run,heard:c.audible?c.lane:'off',live:c.live,roles:configs.map(s=>s.p),lights:configs.map(s=>s.night),paths:prod.edition,where:configs.map(s=>s.stage?.id),optics:configs.map(s=>s.optical.visible?s.optical.key:null),looping})}
}
boot()
})();
