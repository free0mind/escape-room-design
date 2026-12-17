/* Station 12 / Prompt desk: a rehearsal reader, never show control. */
(()=>{'use strict';
const {h,R,$,all,esc,cap,at,lerp,pad,time,clock,seconds,round,icon,select,who,hue,lane,roles,plan,roomImg,shref,addr,homeCode,file,allfiles,stop,toast,param,writeHash,redraw,hydrate,setupModals,openModal,adjustInputs,playIcon,autoRange,tools,stage,active,digital,Floor,View,Clock,Voices,Projector,Tape,Tracks,allowed,points,prim,pickLine,playhead,relevant,chooseDrop}=S;
let saved=param(),editions=['贯通','北侧','内循环'],modes=['plan','world','player','screen'];
let ed=editions.includes(saved.v)?saved.v:editions[0],prod=plan(ed),n=[4,5,6,7].includes(+saved.n)?+saved.n:7;
let mode='plan',focus='P1',currentPanel='paths',person=roles.includes(saved.actor)?saved.actor:'V';
let traces=true,edge=false,light=false,blocks=true,dim=false,lastCue='',lastBeat='',lastPage='',lastPose=-1,filmMode='',lastMeta='',panelStamp='',switched=false;
let player=saved.p,waiting=false,emitTimer=0;
const vocals=new Voices(loadTakes);
const c=new Clock({t:seconds(saved.t),lane:saved.lane,voices:vocals}),floor=new Floor($('#floor'),choose),view=new View($('#camera'));
const tape=new Tape($('#progress'),c),track=new Tracks(c,prod),project=new Projector($('#screenVideo'));
const stops=new Floor($('#focusMap')),optical=new S.Optical(()=>pose(true));
track.onSwap=()=>route(c.lane==='A'?'B':'A');
const guests=()=>h.plot.team[n].map(x=>'P'+x);
function enrol(){
 const available=guests();
 if(!available.includes(player)||lane(player)!==c.lane)player=available.find(k=>lane(k)===c.lane);
 if(!roles.includes(focus)||!available.includes(player))focus=player;
 $('#seat').innerHTML=available.map(k=>`<option value="${k}">${k} · ${lane(k)} 路</option>`).join('');$('#seat').value=player;
 $('#party').value=n;$('#edition').value=ed;
 $('#legend').innerHTML=roles.map(k=>`<button data-k="${k}" style="--c:${hue(k)}"><small>${k}</small>${who(k)}</button>`).join('')+'<i class="vr"></i><button data-k="P1" style="--c:var(--ice)">A 路</button><button data-k="P4" style="--c:var(--amber)">B 路</button>';
 for(let b of all('#legend button'))b.onclick=()=>choose(b.dataset.k);
 $('#variantNote').textContent=(ed==='贯通'?'北、东两侧另计后台空间':ed==='北侧'?'北侧工作带与外口侧袋另计':'调度在主题区内完成，店务空间另计')+'　·　'+guests().filter(x=>lane(x)==='A').length+' + '+guests().filter(x=>lane(x)==='B').length+' 分队';
 select('#lanes button',c.lane);select('#legend button',focus,'k');
}
function choose(k){
 focus=k;
 if(k[0]==='P'){player=k;route(lane(k),k)}
 else{traces=true;styles();select('#legend button',k,'k');pose(true)}
}
function route(l,selected){
 if(!['A','B'].includes(l))return;
 player=selected||guests().find(k=>lane(k)===l);focus=player;
 c.route(l);enrol();refreshLists();render(true)
}
function updatePlan(v){
 ed=v;prod=plan(ed);track.prod=prod;lastCue='';panelStamp='';
 enrol();refreshLists();render(true)
}
function changeMode(v){
 if(!modes.includes(v))v='plan';
 mode=v;
 $('#floor').hidden=v!=='plan';view.c.hidden=!['world','player'].includes(v);$('#filmPanel').hidden=v!=='screen';
 $('#seatSelect').hidden=v!=='player';$('#walkPins').hidden=view.c.hidden;
 for(let k of ['edge','light'])$('#'+k).hidden=v!=='plan';
 $('#actors').hidden=!['plan','world'].includes(v);
 $('#actors').textContent=v==='world'?'人名':'轨迹';
 $('#night').hidden=!['player','screen'].includes(v);
 $('#guest').hidden=v!=='player';
 $('#legend').hidden=v!=='plan';$('#instruction').hidden=!['player','world'].includes(v);
 $('#instruction').textContent=v==='world'?'拖动旋转　/　按住 Ctrl 或 ⌘ 缩放':'拖动转头　/　双击回正';
 $('#watchBadge').hidden=v==='screen';$('#screenText').hidden=true;
 $('#arena').classList.toggle('gridBg',v==='world');
 const marks=$('.castPoints',$('#arena'));if(marks)marks.hidden=v!=='world'||!traces;
 if(!view.c.hidden){
   view.immersive=v==='player';baseline(false);
   if(!view.engine){
     $('.loader').hidden=false;
     view.setup().then(()=>{$('.loader').hidden=true;pose(true)}).catch(()=>{changeMode('plan');toast('请开启 WebGL 2，再试三维预演。')});
   }
 }else $('.loader').hidden=true;
 select('#views button',mode);styles();pose(true);remember()
}
function styles(){
 for(let [k,v] of Object.entries({actors:traces,guest:blocks,edge:edge,light:light,night:dim})){
   const a=$('#'+k);a.classList.toggle('active',v);a.setAttribute('aria-pressed',v)
 }
}
function baseline(now=true){
 view.opts=mode==='world'?{yaw:-18,elev:64,zoom:1.12}:{turn:0,tilt:0,zoom:1};
 if(now)pose(true)
}
function remember(){
 let data={t:round(c.t),lane:c.lane,view:mode,v:ed,n,p:player};
 if(currentPanel!=='paths')data.tab=currentPanel;
 if(currentPanel==='sides')data.actor=person;
 if(dim)data.dark=1;
 writeHash(data)
}
view.refresh=()=>pose(true);view.c.ondblclick=()=>baseline();tools(view,'#walkPins',baseline);
let noteTime=0;
function pose(force=false){
 let t=c.t,l=c.lane,loc=prod.section(t,l),status=active(t,l),digitalCue=digital(t,l);
 const now=performance.now();
 if(!force&&c.run&&now-lastPose<(mode==='plan'?32:mode==='screen'?30:41))return;
 lastPose=now;
 const spot=playhead(loc.sounds,t,b=>b.at);
 const lamp=spot&&t-spot.at<1.74&&R.sound.location[loc.id+'_'+spot.at+'_'+spot.id];
 const shot=mode==='player'||mode==='world';
 const reveal=mode==='screen'||mode==='player'&&t>=3930;
 if(!shot||reveal)optical.clear();
 if(!reveal){project.sync(null,0,false);$('#filmPanel').hidden=true}
 if(mode==='plan'){
   floor.draw(t,{prod,n,edge,light,spot:lamp,lane:l,focus,labels:true,traces:traces?Array.from(new Set([focus,'P1','P4',...Object.keys(loc.actions)])):null,trail:32,future:22,sets:true});
   let tag=roles.includes(focus)?who(focus):'学生 '+focus;
   $('#watchBadge').textContent='跟随  /  '+tag+'　·　'+h.rooms[loc.zone];
 }else if(shot&&view.engine&&!reveal){
   const subjective=mode==='player';
   let current=stage(prod,t,n,subjective?player:null,{lane:l,blocks:subjective?blocks:true});
   let opt={...current,...view.opts,night:subjective&&dim?1:0};
   const name=status?'分镜 '+pad(status.id):'走位';
   $('#watchBadge').textContent=(subjective?(dim?'压光':'工作光')+'  ·  '+name:'三维走位  ·  '+h.rooms[loc.zone]);
   optical.feed(digitalCue,t,c.run&&c.speed===1&&!c.capture,force,opt);
   let frame=view.drawEx(opt);
   if(frame&&!subjective)S.pointers(view.c,frame,opt.positions,{hide:!traces,words:true,numbers:true});
 }
 if(reveal){
   let path,label,local=0;
   $('#filmPanel').hidden=false;
   if(status){
     path=dim?status.dark:status.bright;label='片段 '+pad(status.id)+'   /   '+status.name+(dim?'  ·  压光':'  ·  工作光');local=t-status.start
   }else if(digitalCue){
     path=digitalCue.path;label=digitalCue.id+'   /   '+digitalCue.title+'   ·   放映画面';local=t-digitalCue.start
   }
   if(path&&!allfiles.has(path))path='';
   const shown=!!path;
   $('#screenVideo').hidden=!shown;$('#holdFrame').hidden=shown;
   if(!shown){
     const zone=R.rooms[loc.zone]?loc.zone:'H',src=roomImg(zone,dim?'dark':'bright');
     let el=$('#holdFrame');if(el.getAttribute('src')!==src)el.src=src;
     label='机位静帧   /   '+h.rooms[loc.zone]
   }
   if(label!==filmMode){$('#take').textContent=label;filmMode=label}
   project.sync(shown?file(path):'',local,c.run&&c.speed===1&&!c.capture,force);
   if(t>=4199.97&&t>=4200&&!shown)$('#holdFrame').style.opacity=0;else $('#holdFrame').style.opacity=1
 }
 const caption=(mode==='player'||mode==='screen')&&pickLine(loc,t);
 let sub=$('#screenText');sub.hidden=!caption;if(caption){let text=caption.voice+'　'+caption.text;if(text!==sub.textContent)sub.textContent=text}
 if(mode==='player'){
    for(let k of ['seatSelect','walkPins','instruction','watchBadge'])$('#'+k).hidden=reveal
 }
}
function jump(target,l){
 if(l&&l!=='ALL'&&l!==c.lane)route(l);
 c.clear();c.seek(target)
}
function sibling(inc){
 let a=prod.lanes[c.lane],i=at(a,c.t,q=>q.start),j=cap(i+inc,0,a.length-1);
 jump(a[j].start)
}
function memo(title,info,cls=''){return `<div class="part ${cls}"><span>${title}</span><p>${info}</p></div>`}
function timelineLabel(line){return h.roles[line]||line}
function sidecard(q,t,l){
 const id=ed+q.id+l,change=lastCue!==id;
 if(change){
   $('#sceneId').textContent=q.id;$('#chapter').textContent=q.chapter;$('#clockWindow').textContent=time(q.start)+' — '+time(q.end);
   $('#cueTitle').textContent=q.title;
   $('#infoBadge').innerHTML=`<span class="label"><i class="dot" style="color:${hue(l)}"></i> ${q.track==='ALL'?'合队':l+' 路'}　/　${h.rooms[q.zone]}</span><small class="${q.near.length?'warm':'ice'}">${q.near.length?q.near.map(who).join('、')+' 在身旁':'自主 / 观演'}</small>`;
   $('#playerCopy').textContent=q.player;
   const list=prod.lanes[l],next=list[at(list,t,z=>z.start)+1];
   $('#next').innerHTML=next?`<button data-at="${next.start}"><small>下一段</small><time>${next.clock}</time><b>${next.title}</b>${icon('next')}</button>`:'<div class="note">尾声　/　末帧留黑</div>';
   lastCue=id
 }
 const last=q.beats.filter(b=>b.at<=t),line=pickLine(q,t);
 let film=digital(t,l),tid=film?at(film.edits,t):-1;
 const stamp=[id,last.length,line?.id,film?.id,tid].join();
 if(stamp===lastBeat)return;
 lastBeat=stamp;
 const mr=type=>last.filter(b=>b.track===type).at(-1);
 const actors=Object.keys(q.actions).map(k=>[k,mr(k)]).filter(a=>a[1]).sort((a,b)=>b[1].at-a[1].at);
 let commentary=actors.slice(0,2).map(([k,b])=>memo('<i style="color:'+hue(k)+'">'+who(k)+'</i>',esc(b.desc))).join('');
 commentary+=memo('灯光',esc(q.light));
 const noise=mr('音效'),gear=mr('设备');
 commentary+=memo('声音',esc(h.music[q.music]||'留白')+(noise?'　·　'+esc(noise.desc):''));
 if(gear)commentary+=memo('设备',esc(gear.desc));
 if(film)commentary+=memo('放映',`<button data-screen="y" class="miniLink">${film.id}　${esc(film.edits[tid][2])} ${icon('arrow')}</button>`);
 $('#brief').innerHTML=commentary;
 let imminent=q.lines.find(v=>v.at>t),v=line||imminent;
 $('#callNow').innerHTML=v?`<small class="${line?'hot':'fade'}">${line?'正在说':'待入'}　${time(v.at)} · ${v.voice} · ${v.kind}</small><b>${esc(v.text)}</b>`:
 `<div class="guard"><span>场监</span>${esc(q.guard)}</div>`;
}
function render(force=false){
 const t=c.t,l=c.lane,q=prod.section(t,l);
 if(document.activeElement!==$('#now'))$('#now').value=clock(t);
 if(force||!c.run||t>=4200||performance.now()-emitTimer>1030){remember();emitTimer=performance.now()}
 const stat=[c.run,l,c.speed,c.audible,c.loop].join('.');
 if(lastMeta!==stat){
   playIcon($('#start'),c.run,false);select('#speeds button',c.speed);
   const sound=$('#enableSound');sound.innerHTML=icon(c.audible&&c.speed===1?'volume':'mute')+l+' 路'+(c.speed!==1?' · 倍速静音':c.audible?' · 已开启':' · 声音');
   sound.classList.toggle('active',c.audible&&c.speed===1);sound.setAttribute('aria-pressed',c.audible);$('#again').classList.toggle('active',!!c.loop);
   $('#mixState').textContent=c.speed!==1?'加速查看 / 恢复原速可听声音':'声音含配乐与拟音，演员口白见字幕和录本';lastMeta=stat
 }
 sidecard(q,t,l);pose(force);tape.paint();track.paint(force);sheet(force)
}
c.update=(_,type)=>render(type!=='frame');
const paths=[
 [67,'第四件棉衣','P1','H · 候车室','看队尾能不能从肩口上方看见那双手。',1],
 [557,'砌死的井门','V','X · 升降井','同一间井舱承担上行与下行。注意教授横到窗心的时机。',2],
 [733,'井下第一次见面','N','E · 值班厅','阿妮亚首次进入玩家视线。此前的候场和换位都在墙后。'],
 [1164,'从同一队变成两队','P4','E · 岔口','看两名带领者分别照顾队尾。分路前后都不需要观众回答。'],
 [1604,'西窗下的铝罐','M','A · 洗印室','盔顶刚好处在窄亮边上。此时东边病房和西边同时动作。',3,'A'],
 [1604,'东窗伸出的手','L','B · 隔离病房','睡过人的枕头被接住。走内循环时复看手部取影。',4,'B'],
 [1890,'交回证物','P1','E · 值班厅','从两侧回到同一张桌前，听对方那张照片后面的录音。'],
 [2070,'划过铁网的围巾','V','E · 回风窗','教授屈膝自行消失，软网把视线留在前景。',5],
 [2472,'两端同时来人','L','E · 回风窗','白色的背留给观众。两边的来物只在各自的隔景区出现。',6],
 [3079,'抬起两根手指','P6','C · 放映厅','先从第六席看，再试第一席。背光里的人不必露出脸。',7],
 [3553,'姐妹隔窗','N','C · 放映厅','玩家和阿妮亚终于在同一面。核对最左端的掌影。',8],
 [3892,'留下相机','N','H · 候车室','追随红衣回到站窗，镜头留给最后一段无声回看。']
];
let chosen=4,sideCursor=0;
function favourites(){
 $('#favorites').innerHTML=paths.map(([t,s,k,z,tip,i,l],j)=>`<button data-path="${j}"><time>${time(t)}</time><b>${s}</b><span style="color:${hue(k)}">${k}</span></button>`).join('');
 for(let b of all('[data-path]'))b.onclick=()=>{chosen=+b.dataset.path;choosePath(true)}
}
function choosePath(doSeek=false){
 const [t,title,k,z,note,id,lane0]=paths[chosen],l=lane0||c.lane;
 if(doSeek){
  c.pause();jump(t,l);
  if(guests().includes(k)&&lane(k)===l)player=k;
  focus=k;enrol();focus=k;select('#legend button',k,'k');pose(true);
 }
 let a=prod.section(t,l);
 select('#favorites button',chosen,'path');
 $('#fTime').textContent=time(t)+'　/　'+z;
 stops.draw(t,{prod,lane:l,n,labels:true,traces:[...new Set([k,'P1','P4',...Object.keys(a.actions)])],trail:45,future:45,focus:k,sight:id,light:false,edge:false});
 $('#pathText').innerHTML=`<div class="grow"><b>${title}</b><p class="note">${note}</p></div><div class="tools"><button class="btn compact" id="peek">${icon('play')} 联排</button>${id?'<a href="'+addr('两版对照')+'#id='+id+'" class="tx">预演 '+icon('arrow')+'</a>':''}</div>`;
 $('#peek').onclick=()=>{
   let stamp=id?R.vid[id-1].start:t;
   jump(stamp,l);changeMode('player');window.scrollTo({top:0,behavior:'smooth'});c.rate(1);c.play()
 }
}
function sceneCard(q){
 const item=(k,v)=>`<div><span>${k}</span><b>${v}</b></div>`;
 let notes=q.lines.map(v=>`<button class="readLine" data-at="${v.at}" data-l="${q.track}"><time>${time(v.at)}</time><span>${v.voice} · ${v.kind}</span><b>${esc(v.text)}</b><small>${esc(v.how)}</small></button>`).join('');
 const picked=prod.contacts.filter(x=>x.cue===q.id);
 return `<article class="scriptPage"><header><div><span class="eyebrow">${q.track==='ALL'?'合':q.track+' 路'}　 /　${h.rooms[q.zone]}　 /　${q.id}</span><h3>${esc(q.title)}</h3></div><button class="tx" data-at="${q.start}" data-l="${q.track}">${q.clock} – ${time(q.end)} ${icon('repeat')}</button></header>
 <p>${esc(q.player)}</p>
 <div class="scriptParts">${Object.entries(q.actions).map(([k,v])=>item('<i style="color:'+hue(k)+'">'+who(k)+'</i>',esc(v).replaceAll('→','　→　'))).join('')}
 ${item('灯光',esc(q.light)+' <small>'+R.lightcue[q.id].join(' ')+'</small>')}
 ${item('配乐',q.music+' '+h.music[q.music])}
 ${q.sounds.length?item('拟音',q.sounds.map(s=>time(s.at)+'　'+s.id+' '+esc(s.name)).join('<br>')):''}
 ${q.devices.length?item('设备',q.devices.map(s=>time(s.at)+'　'+s.id+' '+esc(s.call)).join('<br>')):''}
 ${picked.length?item('取放',picked.map(s=>time(s.at)+'　'+s.roles+' '+s.prop+'　'+esc(s.how)).join('<br>')):''}
 ${item('场监',esc(q.guard))}</div>
 <div class="readLines">${notes||'<span class="micro">无台词</span>'}</div>
 <div class="tags">${q.props.map(s=>h.pivots[s]?`<a href="${addr('三维图鉴')}#id=${s}" class="tag">${s}  ${h.pivots[s].title} ${icon('arrow')}</a>`:`<span class="tag">${s}</span>`).join('')}</div>
 </article>`
}
function sideRoles(){
 $('#sideRole').innerHTML=roles.map(k=>`<button data-value="${k}">${who(k)}</button>`).join('');
 for(let b of all('#sideRole button'))b.onclick=()=>{person=b.dataset.value;sides(true);remember()}
}
function sides(center=false){
 const s=prod.plot.stats.find(r=>r[0]===person);
 select('#sideRole button',person);
 const cueRows=prod.cues.filter(q=>q.actions[person]||q.lines.some(v=>v.role===person));
 $('#sideName').textContent=who(person)+'　/　'+ed;
 $('#sideStats').textContent=cueRows.length+' 段　·　'+s[3]+' m　·　'+prod.hold[person].length+' 个手部提示';
 $('#sidePDF').href=file('01_剧本/演员分本'+(ed==='贯通'?'':'_'+ed)+'.pdf');
 let best=cueRows.findIndex(q=>q.end>c.t);
 if(best<0)best=cueRows.length-1;
 let first=cap(best-2,0,Math.max(0,cueRows.length-6));
 if(!center&&sideCursor===best&&lastPage===ed+person)return;sideCursor=best;lastPage=ed+person;
 $('#sidePage').innerHTML=`<div class="tableWrap"><table><thead><tr><th>场记 / 时间</th><th>人物动作</th><th>本段台词</th><th>取放与停留</th></tr></thead><tbody>${cueRows.map((q,j)=>{
    const hot=q.start<=c.t&&q.end>c.t;
    return `<tr data-idx="${j}" class="${hot?'here':j===best?'standby':''}"><td><button data-at="${q.start}" data-l="${q.track}"><time>${q.clock}</time><strong>${q.track==='ALL'?'':q.track+' · '}${q.title}</strong><small>${q.id} / ${h.rooms[q.zone]}</small></button></td><td>${esc(q.actions[person]||'').replaceAll('→','<br>')}</td><td>${q.lines.filter(v=>v.role===person).map(v=>`<span class="speech"><time>${time(v.at)}</time> ${esc(v.text)}<small>${esc(v.how)}</small></span>`).join('')||'—'}</td><td>${prod.hold[person].filter(r=>r.cue===q.id).map(r=>r.clock+' · '+esc(r.prop)+'<br>'+esc(r.how)).join('<br>')||'—'}</td></tr>`
 }).join('')}</tbody></table></div>`;
 let row=$('#sidePage tr[data-idx="'+first+'"]'),pane=$('#sidePage .tableWrap');
 if(row)pane.scrollTop=Math.max(0,row.offsetTop-44)
}
function findRows(){
 const type=$('#filterType').value,word=homeCode($('#filterText').value);
 const found=prod.lanes[c.lane].filter(q=>{
   if(word&&!homeCode([q.title,q.id,q.chapter,q.player,h.rooms[q.zone],...q.beats.map(b=>timelineLabel(b.track)+b.desc),...q.props].join('')).includes(word))return false;
   return !type||type==='near'&&q.near.length||type==='solo'&&!q.near.length||type==='split'&&q.track!=='ALL'||type==='line'&&q.lines.length||type==='film'&&q.cut
 });
 $('#filterTotal').textContent=c.lane+' 路　'+found.length+' 段';
 $('#orderList').innerHTML=found.length?`<table><thead><tr><th>时点</th><th>场记</th><th>地点</th><th>身旁</th><th>玩家活动</th></tr></thead><tbody>${found.map(q=>`<tr><td><button data-at="${q.start}"><time>${q.clock}</time>${icon('arrow')}</button></td><td>${q.title}<small>${q.id}</small></td><td>${h.rooms[q.zone]}</td><td>${q.near.map(who).join('、')||'自主'}</td><td>${esc(q.player)}</td></tr>`).join('')}</tbody></table>`:'<p class="empty">当前路线没有匹配的场次。</p>'
}
function loadTakes(){
 $('#howMany').textContent='已载入 '+Object.keys(vocals.items).length+' / 14'+(Object.keys(vocals.spans).length?'　剪点 '+Object.keys(vocals.spans).length:'');
 $('#takes').innerHTML=prim.map(v=>`<span class="tag ${vocals.items[v.id]?'ok':''}">${v.id}</span>`).join('')+vocals.errors.map(e=>'<p class="note">'+esc(e)+'</p>').join('');
 $('#clearVO').hidden=!Object.keys(vocals.items).length&&!Object.keys(vocals.spans).length
}
function sheet(force){
 let qs=prod.cues.filter(q=>q.start<=Math.min(4199.999,c.t)&&q.end>Math.min(4199.999,c.t)),key=currentPanel+ed+qs.map(q=>q.id).join(',');
 if(currentPanel==='scene'&&(key!==panelStamp||force)){
    $('#scene').classList.toggle('parallelScripts',qs.length>1);$('#scene').innerHTML=qs.map(sceneCard).join('');panelStamp=key
 }
 if(currentPanel==='sides')sides(force)
}
function refreshLists(){
 if(currentPanel==='order')findRows();
 if(currentPanel==='paths')choosePath();
 sheet(true)
}
function tab(k){
 if(!['paths','scene','sides','order','vocals'].includes(k))return;
 currentPanel=k;select('#tabs button',k);for(let p of all('.panel',$('#log')))p.hidden=p.id!==k;
 refreshLists();remember()
}
function setup(){
 chooseDrop('#drop',vocals,'#vocalsIn');loadTakes();
 $('#clearVO').onclick=()=>{vocals.drop();vocals.errors=[];loadTakes()};
 $('#goCurrent').onclick=()=>sides(true);
 $('#filterType').onchange=$('#filterText').oninput=findRows;
 $('#edition').onchange=e=>updatePlan(e.target.value);
 $('#party').onchange=e=>{n=+e.target.value;enrol();render(true);choosePath()};
 $('#seat').onchange=e=>choose(e.target.value);
 const controls={lanes:route,speeds:v=>c.rate(+v),views:changeMode,tabs:tab};
 for(let [id,cb]of Object.entries(controls))for(let b of all('#'+id+' button'))b.onclick=()=>cb(b.dataset.value);
 $('#next').addEventListener('click',()=>sibling(1));
 $('#log').addEventListener('click',e=>{
  let b=e.target.closest('[data-at]');if(!b)return;
  c.pause();jump(+b.dataset.at,b.dataset.l);
  if(b.closest('#order')||b.closest('#sides')||!b.isConnected)window.scrollTo({top:0,behavior:'smooth'})
 });
 $('#brief').addEventListener('click',e=>{if(e.target.closest('[data-screen]'))changeMode('screen')});
 $('#bookmark').onclick=async()=>{
   remember();
   try{await navigator.clipboard.writeText(location.href);toast('已复制本地联排链接。')}catch{toast('时间点已写进地址栏，可直接复制。')}
 };
 $('#actors').onclick=()=>{traces=!traces;styles();pose(true)};
 $('#light').onclick=()=>{light=!light;styles();pose(true)};
 $('#edge').onclick=()=>{edge=!edge;styles();pose(true)};
 $('#guest').onclick=()=>{blocks=!blocks;styles();pose(true)};
 $('#night').onclick=()=>{dim=!dim;styles();pose(true);remember()};
 $('#start').onclick=()=>c.toggle();$('#back').onclick=()=>sibling(-1);$('#jump').onclick=()=>sibling(1);
 $('#enableSound').onclick=()=>c.mute(!c.audible);
 $('#gain').oninput=e=>{c.volume(+e.target.value);if(!c.audible&&c.level>0)c.mute(true)};
 $('#again').onclick=()=>{
   if(c.loop){c.clear();render(true);return}
   const q=prod.section(c.t,c.lane);c.segment(q.start,q.end,true)
 };
 $('#hints').onclick=()=>openModal('#helpDesk');
 $('#jumpTo').onsubmit=e=>{stop(e);const t=seconds($('#now').value);$('#now').blur();if(!Number.isFinite(t)||t>4200||t<0){toast('请填 00:00 到 70:00 之间的时间。');render(true);return}jump(t)};
 $('#now').onfocus=e=>e.target.select();$('#now').ondblclick=e=>e.target.select();$('#now').onblur=e=>setTimeout(()=>{if(document.activeElement!==e.target)e.target.value=clock(c.t)},16);
 document.addEventListener('keydown',e=>{
   if($('dialog[open]')||e.metaKey||e.ctrlKey||e.altKey||e.defaultPrevented||e.target.matches('input,select,textarea,[contenteditable]'))return;
   if(e.code==='Space'&&e.target.matches('button'))return;
   if(e.code==='Space'){stop(e);c.toggle()}
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){stop(e);c.seek(c.t+(e.shiftKey?10:1)*(e.key==='ArrowLeft'?-1:1))}
   if(e.key==='['||e.key===']'){stop(e);sibling(e.key===']'?1:-1)}
 });
 document.addEventListener('fullscreenchange',()=>requestAnimationFrame(()=>pose(true)));
 window.addEventListener('hashchange',()=>{
   let a=param();if(!a.t)return;
   c.pause();if(editions.includes(a.v))updatePlan(a.v);
   if(['A','B'].includes(a.lane))route(a.lane,a.p);
   changeMode(a.view);jump(seconds(a.t));if(a.tab)tab(a.tab)
 });
 sideRoles();favourites();enrol();setupModals();adjustInputs();dim=saved.dark==='1';
 tab(saved.tab||'paths');changeMode(saved.view||'plan');render(true);
 redraw(()=>{pose(true);tape.paint()},$('#arena'),$('#progress'));
 redraw(()=>{if(currentPanel==='paths')choosePath()},$('#focusMap'));
}
setup();
window.Rehearsal={c,optical,track,tape,vocals,view,floor,pose,render,route,jump,tab,changeMode,updatePlan,choose,choosePath,read:()=>({mode,ed,player,focus,n,dim,traces,light,blocks,edge,currentPanel,person}),get prod(){return prod}};
})();
