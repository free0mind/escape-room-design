
(()=>{
'use strict';
const {R,h,$,all,icon,cap,select,redraw,playIcon,autoRange,time,pad,esc,dist,at,clock,seconds,plan,shref,homeCode,writeHash,param,toast,packTakes,bus,points,prim,Clock,Tape,Floor,Voices,chooseDrop,playhead,pickLine,allowed}=S;
const s=R.sound,folder='声场/',init=param(),prod=plan();
const library=[...s.fx,...s.music],get=k=>library.find(x=>x.id===k),id=k=>k.id;
const vocal=new Voices(ready),c=new Clock({t:init.t==null?1598:seconds(init.t),lane:init.lane,voices:vocal});
const floor=new Floor($('#floor')),tape=new Tape($('#graph'),c);
const one=new Audio(),single=$('#strip'),meter=$('#sound');
let filter=init.fx&&get(init.fx)?init.fx[0]:'F',current=init.fx&&get(init.fx)||get('F04'),a=0;
let line=points.find(x=>x.id===init.r)||points[0],stamp='',prior='',soloTask,voTask,levels=[],live=false,moving=false;
const routeEntries=(l,fx)=>s.cues[l][fx?'fx':'music'];
function memo(){writeHash({t:c.t.toFixed(1),lane:c.lane,fx:current.id,r:line.id})}
function sizes(el){
 const w=el.clientWidth,h=el.clientHeight,d=1.75;
 if(!w||!h)return null;
 el.width=Math.round(w*d);el.height=Math.round(h*d);let g=el.getContext('2d');g.scale(d,d);return {g,w,h}
}
function showRole(){
 let q=prod.section(c.t,c.lane),v=pickLine(q,c.t);
 if(!v){
  let items=prod.lanes[c.lane],prev=items[items.indexOf(q)-1];
  v=prev&&pickLine(prev,c.t)
 }
 if(v){
  let spoken=v.kind==='录音',found=spoken&&vocal.get(points.find(p=>p.id===v.id));
  $('#actor').textContent=v.id+'   /   '+v.voice+'　'+(spoken?found?'录音已载入':'录音留位':'现场对白');
  $('#dialogue').textContent=v.text;
  $('#dialogue').classList.add('words')
 }else{
  $('#dialogue').classList.remove('words');
  $('#actor').textContent='此处无台词';
  let b=playhead(q.beats.filter(e=>e.track==='玩家'||e.track==='灯光'),c.t,u=>u.at);
  $('#dialogue').textContent=b?.desc||q.light
 }
}
function cue(l){return playhead(routeEntries(l,true),c.t,x=>+x['秒'])}
function floorNow(){
 const l=c.lane,t=c.t,focus=l==='A'?'P1':'P4',ev=cue(l),currentVoice=points.find(v=>v.at<=t&&v.at+v.seconds>t&&allowed(v.track,l));
 let peak=(currentVoice||ev&&+ev['秒']+Math.max(1.8,+ev['干声秒'])>t);
 let key=currentVoice?.speaker||ev?.['主点'],spot=peak&&key;
 const marks=floor.draw(t,{focus,n:7,solo:focus,fov:true,lane:l,spot,labels:false,sets:false,glow:false,seats:false});
 let v=R.physical[spot];
 if(v){
   floor.line([marks[focus],v.pos],'#ffd6a1e0',floor.dpi*1.54,[4*floor.dpi,3*floor.dpi]);
   $('#where').textContent=key+'  /  '+dist(marks[focus],v.pos).toFixed(1)+' m'
 }else $('#where').textContent='站内环境底声';
 $('#headset').textContent=focus+'　 /　 '+h.rooms[prod.section(t,l).zone];
}
function refresh(force=false){
 const t=c.t,l=c.lane,q=prod.section(t,l),tracks=routeEntries(l,true);
 if(document.activeElement!==$('#jump'))$('#jump').value=time(t);
 tape.paint();
 let grain=Math.floor(t*10)+'-'+l;if(stamp===grain&&!force)return;
 stamp=grain;
 floorNow();showRole();
 const index=at(tracks,t,r=>+r['秒']),m=playhead(routeEntries(l,false),t,r=>+r['起秒']);
 let key=[l,q.id,index,evFlag(),m?.['起秒']].join('|');
 function evFlag(){return +tracks[index]['秒']<=t}
 if(key===prior&&!force)return;prior=key;
 select('#sides button',l);playIcon($('#go'),c.run,false);
 $('#cycle').classList.toggle('active',!!c.loop);
 $('#now').textContent=q.title;$('#thisID').textContent=q.id+'　/　'+q.clock+' – '+time(q.end);
 $('#sceneDesc').textContent=q.player;$('#checkDB').textContent=s.profile[l].events+' 次拟音';
 $('#download').href=bus(l);$('#captions').href=folder+l+'_对词.vtt';
 let bars=m&&m['曲号']!=='M00';
 $('#score').innerHTML=bars?`<button class="tx" data-code="${m['曲号']}">${icon('wave')} ${m['曲号']}　${m['曲名']} ${icon('arrow')}</button><span class="note">${m['起']} – ${m['止']}</span>`:'<span class="note">配乐留白</span>';
 let visible=tracks.slice(cap(index-1,0,tracks.length-6),cap(index-1,0,tracks.length-6)+6);
 $('#listening').innerHTML=visible.map(x=>`<button data-t="${x['秒']}" class="${tracks[index]===x&&evFlag()?'hit':''}"><time>${x['分秒']}</time><b>${esc(x['名称'])}</b><code>${x['音效']} · ${x['遍']}</code></button>`).join('');
 $('#playPage').href=shref(t,l,'plan','贯通',{p:l==='A'?'P1':'P4'});
}
function stopSolo(){one.pause();cancelAnimationFrame(soloTask);playIcon($('#solo'),false,false)}
function halt(){live=false;c.pause();c.clear();stopSolo();vocal.stop();cancelAnimationFrame(voTask);$('#air').textContent='';$('#cycle').classList.remove('active');drawEdit()}
function locate(t,l=c.lane,listen=false){
 halt();c.route(l);c.seek(t);if(listen)c.play()
}
function route(k){
 if(k===c.lane)return;
 const go=c.run;locate(c.t,k,go)
}
c.update=(_,detail)=>{
 if(detail==='play'){stopSolo();if(!live)cancelAnimationFrame(voTask)}
 if(detail==='pause'&&live){live=false;$('#air').textContent='';drawEdit();c.clear()}
 if(detail==='seek'||detail==='route'||detail==='pause')memo();
 refresh(detail!=='frame')
};
function shift(m){
 let l=prod.lanes[c.lane],i=at(l,c.t,v=>v.start);
 c.clear();c.seek(l[cap(i+m,0,l.length-1)].start)
}
$('#back').onclick=()=>shift(-1);$('#next').onclick=()=>shift(1);
$('#sides').onclick=e=>{let k=e.target.closest('button')?.dataset.value;if(k)route(k)};
$('#go').onclick=()=>{if(!c.run){halt();c.play()}else halt()};
$('#mix').addEventListener('click',e=>{
 let b=e.target.closest('[data-t]'),m=e.target.closest('[data-code]');
 if(b)locate(+b.dataset.t,c.lane,true);if(m){pick(m.dataset.code);$('#fx').scrollIntoView()}
});
$('#jump').onchange=e=>{let k=seconds(e.target.value);if(Number.isFinite(k)){c.clear();c.seek(k)}e.target.value=time(c.t)};
$('#jump').onkeydown=e=>{if(e.key==='Enter')e.target.blur()};
$('#graph').onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();c.seek(c.t+(e.key==='ArrowRight'?1:-1)*(e.shiftKey?10:1))}};
$('#cycle').onclick=()=>{
 if(c.loop){c.clear();refresh(true);return}
 let q=prod.section(c.t,c.lane);halt();c.segment(q.start,q.end,true);refresh(true)
};
$('#monitor').oninput=e=>{c.volume(+e.target.value);autoRange(e.target)};
const extracts=[[0,'第四声'],[552,'下井'],[1170,'分路'],[1598,'百叶','A'],[1598,'枕头','B'],[2066,'回风'],[2471,'背影'],[3072,'照相'],[3550,'隔闸'],[3930,'片尾']];
$('#chapters').innerHTML=extracts.map(([t,k,l])=>`<button class="tx" data-t="${t}" data-l="${l||''}"><time>${time(t)}</time> ${l?l+' ':''}${k}</button>`).join('');
$('#chapters').onclick=e=>{let b=e.target.closest('button');if(b)locate(+b.dataset.t,b.dataset.l||c.lane,c.run)};
$('#playPage').onclick=e=>e.currentTarget.href=shref(c.t,c.lane,'plan','贯通',{p:c.lane==='A'?'P1':'P4'});

function envelope(g,w,h,levels,x0,x1,f1='#a4cfbd',f2='#4e615b'){
 if(!levels?.length)return;
 for(let i=0;i<levels.length;i++){
   let x=w*i/levels.length,a=Math.max(.8,levels[i]*h*.0046);
   g.fillStyle=(i+.5)/levels.length>=x0&&(i+.5)/levels.length<=x1?f1:f2;
   g.fillRect(x,h*.5-a,Math.max(1,w/levels.length*.73),a*2)
 }
}
function drawSolo(){
 const z=sizes(single);if(!z)return;
 let {g,w,h}=z,sec=one.currentTime||0,total=one.duration||current.seconds;
 let levels=current.traces?.[a]||s.contour[current.id];
 envelope(g,w,h,levels,0,sec/total);
 g.fillStyle='#fc815e';g.fillRect(w*sec/total,0,2,h);
 single.setAttribute('aria-valuenow',sec.toFixed(2));single.setAttribute('aria-valuemax',total.toFixed(2));
 $('#past').textContent=clock(sec);$('#total').textContent='/ '+clock(total)
}
function drawOne(){drawSolo();if(!one.paused)soloTask=requestAnimationFrame(drawOne)}
function listLibrary(){
 const q=homeCode($('#search').value);
 let items=library.filter(v=>v.id.startsWith(filter)&&(!q||homeCode([v.id,v.name,v.info].join(' ')).includes(q)));
 $('#scores').innerHTML=items.map(v=>`<button data-id="${v.id}"><code>${v.id}</code><span>${esc(v.name)}</span><small>${v.bars?v.bars+' 小节':v.calls+' 次'}</small><time>${v.seconds>=60?time(v.seconds):(+v.seconds).toFixed(1)+' s'}</time>${icon('right')}</button>`).join('')||'<div class="note">这组里没有匹配的声音。</div>';
 select('#catalog button',filter);select('#scores button',current.id,'id');
}
function centerPart(){
 let el=$('#scores button.active'),box=$('#scores');
 if(!el)return;
 let top=el.offsetTop;if(top<box.scrollTop||top+el.offsetHeight>box.scrollTop+box.clientHeight)box.scrollTop=top-90
}
function locations(){
 let v=current,fx=v.id[0]==='F';
 let slots=['A','B'].flatMap(l=>routeEntries(l,fx).filter(p=>fx?p['音效']===v.id:p['曲号']===v.id).map(p=>({t:+p[fx?'秒':'起秒'],l,version:fx?p['遍']:null,source:p['主点']||'音乐'}))).sort((p,q)=>p.t-q.t||p.l.localeCompare(q.l));
 $('#placeHelp').textContent=slots.length?'选一个落点，从前一秒开始听。'+(fx?'末位数字为该次取用的版本。':''):'仅用在介绍影片中，不进入七十分钟联排。';
 $('#atPoints').innerHTML=slots.map(p=>`<button data-t="${p.t}" data-l="${p.l}" class="${fx&&+p.version===a+1?'chosen':''}" title="${p.source}"><b>${p.l}</b> ${time(p.t)}${fx?' · '+p.version:''}</button>`).join('');
}
function pick(k,v=0,preview=false){
 if(!get(k))return;
 halt();current=get(k);a=v;
 if(k[0]!==filter){filter=k[0];$('#search').value='';listLibrary()}
 let slot=current,fx=slot.takes?.length;
 let src=slot.takes?.[a]||slot.file;
 one.src=src;$('#sourceFile').href=src;
 $('#cueName').textContent=k+'　 /　 '+(fx?'PCM WAV':k[0]==='M'?'配乐   FLAC':'介绍影片   FLAC');
 $('#effect').textContent=slot.name;$('#fxDesc').textContent=slot.info;
 $('#alternatives').innerHTML=fx?`<div class="seg sm">${[1,2,3,4].map(v=>'<button data-take="'+(v-1)+'">'+(v===1?'主声':'替声 '+v)+'</button>').join('')}</div>`:`<span class="micro">${slot.bars} 小节　/　${slot.bpm.toFixed(2)} BPM</span><a class="tx" download href="${slot.midi}">MIDI ${icon('download')}</a><a class="tx" download href="${slot.midi.replace('.mid','.csv')}">音符表 ${icon('download')}</a>`;
 select('#alternatives button',a,'take');
 select('#scores button',k,'id');centerPart();locations();drawSolo();memo();
 if(preview)startSolo()
}
function startSolo(){
 c.pause();vocal.stop();cancelAnimationFrame(voTask);$('#air').textContent='';
 one.play().catch(e=>{if(e.name!=='AbortError')toast('浏览器无法播放此格式，请下载音频后打开。')})
}
one.onplay=()=>{playIcon($('#solo'),true,false);cancelAnimationFrame(soloTask);drawOne()};
one.onpause=()=>{playIcon($('#solo'),false,false);drawSolo()};
one.onended=one.onloadedmetadata=one.onseeked=drawSolo;
$('#repeat').onclick=e=>{one.loop=!one.loop;e.currentTarget.classList.toggle('active',one.loop)};
$('#gain').oninput=e=>{one.volume=+e.target.value;autoRange(e.target)};
$('#scores').onclick=e=>{let k=e.target.closest('button')?.dataset.id;if(k)pick(k,0,false)};
$('#search').oninput=listLibrary;
$('#catalog').onclick=e=>{let k=e.target.closest('button')?.dataset.value;if(k){filter=k;$('#search').value='';listLibrary();pick(k+'01')}};
$('#solo').onclick=()=>one.paused?startSolo():stopSolo();
$('#alternatives').onclick=e=>{let b=e.target.closest('button');if(b)pick(current.id,+b.dataset.take,!one.paused)};
$('#atPoints').onclick=e=>{let b=e.target.closest('button');if(b){locate(+b.dataset.t-1,b.dataset.l,true);$('#mix').scrollIntoView()}};
single.onpointerdown=e=>{let r=single.getBoundingClientRect();one.currentTime=cap((e.clientX-r.left)/r.width)*(one.duration||current.seconds);drawSolo()};
single.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft')one.currentTime=cap(one.currentTime+(e.key==='ArrowRight'?1:-1),0,one.duration||current.seconds)};

function original(){return prim.find(t=>t.id===line.source)}
function setLevel(){
 const v=vocal.items[line.source];levels=[];
 if(!v)return;
 let a=v.buf.getChannelData(0),hz=v.buf.sampleRate,from=v.lo*hz,len=hz*original().seconds,out=360;
 for(let i=0;i<out;i++){
  let peak=0;
  for(let j=Math.floor(from+len*i/out);j<Math.min(v.buf.length,Math.floor(from+len*(i+1)/out));j+=2)peak=Math.max(peak,Math.abs(a[j]));
  levels.push(Math.pow(peak,.53)*99)
 }
}
function drawEdit(){
 const z=sizes(meter);if(!z)return;
 let [lo,hi]=vocal.span(line),max=original().seconds;
 let {g,w,h}=z,p=w/max,pos=vocal.get(line);
 g.fillStyle='#22423b';g.fillRect(p*lo,0,p*(hi-lo),h);
 if(pos){
    envelope(g,w,h-13,levels,lo/max,hi/max,'#a7dbcb','#5c736d');
    let edge=cap(pos.take.total-pos.take.lo,0,max)*p;
    if(edge<w-1){g.fillStyle='#e4775747';g.fillRect(edge,0,w-edge,h)}
 }else{
   g.font='13px system-ui';g.textAlign='center';g.fillStyle='#d5ded1';
   g.fillText('等待 '+line.source+' 主条',w/2,h*.5+2)
 }
 for(let j=0;j<=max;j++){
    let x=j*p;g.fillStyle='#c1c9b845';g.fillRect(x,0,1,h-16);
    g.fillStyle='#c0d2c2';g.font='10px monospace';g.textAlign=j===max?'right':'left';g.fillText(j+'s',x+(j===max?-2:2),h-4)
 }
 for(let [a,v]of[[lo,1],[hi,-1]]){
   let x=p*a;g.fillStyle='#ffd295';g.fillRect(x,0,2.1*v,h);g.fillRect(x,0,8*v,13)
 }
 if(vocal.fire?.id===line.id){
   let time=vocal.audio.currentTime-vocal.fire.t;if(time>=0&&time<=hi-lo){g.fillStyle='#ff7f59';g.fillRect(p*(lo+time),0,2,h)}
 }
}
function spans(){
 let [x,y]=vocal.span(line),m=original().seconds;
 $('#start').value=x;$('#end').value=y;$('#start').max=m;$('#end').max=m;
 let q=vocal.get(line);
 $('#timing').textContent=(y-x).toFixed(3)+' 秒'+(q&&q.b-q.a<y-x-.002?'　原条不足':'');
 drawEdit()
}
function adjust(t,v){
 vocal.stop();
 let [x,y]=vocal.span(line),m=original().seconds,round=n=>Math.round(n*1000)/1000;
 if(t==='start')x=round(cap(+v,Math.max(0,y-line.seconds),y-.05));else y=round(cap(+v,x+.05,Math.min(m,x+line.seconds)));
 if(!vocal.setSpan(line,x,y))toast('剪点超出窗口。');
 spans()
}
meter.onpointerdown=e=>{
 halt();let r=meter.getBoundingClientRect(),t=(e.clientX-r.left)/r.width*original().seconds,[x,y]=vocal.span(line);
 moving=Math.abs(t-x)<=Math.abs(t-y)?'start':'end';
 meter.setPointerCapture(e.pointerId);adjust(moving,t)
};
meter.onpointermove=e=>{if(moving){let r=meter.getBoundingClientRect();adjust(moving,(e.clientX-r.left)/r.width*original().seconds)}};
meter.onlostpointercapture=meter.onpointerup=()=>moving=false;
for(let el of [$('#start'),$('#end')])el.onchange=e=>{halt();adjust(e.target.id,e.target.value)};
function ready(){
 $('#loaded').textContent=Object.keys(vocal.items).length+' / 14　主条';
 $('#errorMsg').innerHTML=vocal.errors.map(x=>'<p>'+esc(x)+'</p>').join('');
 $('#takes').innerHTML=points.map(v=>`<button data-key="${v.id}" class="${vocal.items[v.source]?'has':''}"><code>${v.id}</code><time>${time(v.at)}</time><span>${v.voice}</span><small>${v.source===v.id?'原条':'取 '+v.source}</small></button>`).join('');
 select('#takes button',line.id,'key');
 $('#token').textContent=line.id+'　/　'+time(line.at)+'　'+(line.track==='ALL'?'两路':line.track+' 路');
 $('#lineID').textContent=line.voice+'　 /　 '+line.speaker+'　 /　 预留 '+line.seconds+' 秒';
 $('#speak').textContent=line.text;$('#direction').textContent=line.how;
 $('#assign span').textContent='载入 '+line.source;
 let v=vocal.items[line.source];
 $('#filename').textContent=v?v.name+' · '+v.total.toFixed(2)+' s':'尚未载入 '+line.source;
 $('#delete').disabled=!v;$('#alignment').disabled=!v;
 $('#alignment').value=v?.lo||0;$('#alignment').max=v?Math.max(.01,v.total-.06).toFixed(2):0;
 $('#uses').innerHTML=points.filter(t=>t.source===line.source&&t.id!==line.id).map(t=>`<button class="tx" data-key="${t.id}">同源 ${t.id} ${icon('arrow')}</button>`).join('');
 $('#sample').disabled=!v;
 setLevel();spans();memo();
 let top=$('#takes .active'),wrap=$('#takes');
 if(top&&(top.offsetTop<wrap.scrollTop||top.offsetTop+top.offsetHeight>wrap.scrollTop+wrap.clientHeight))wrap.scrollTop=top.offsetTop-48;
}
function choose(k){
 let v=points.find(t=>t.id===k);if(!v)return;
 halt();line=v;ready()
}
for(let k of ['#takes','#uses'])$(k).onclick=e=>choose(e.target.closest('button')?.dataset.key);
for(let [sel,d]of[['#earlier',-1],['#later',1]])$(sel).onclick=()=>choose(points[(points.indexOf(line)+d+points.length)%points.length].id);
$('#alignment').onchange=e=>{
 halt();let v=vocal.items[line.source];if(!v)return;
 v.lo=cap(+e.target.value,0,Math.max(0,v.total-.06));ready()
};
$('#default').onclick=()=>{halt();delete vocal.spans[line.id];spans()};
$('#file').onchange=async e=>{halt();await vocal.import(e.target.files,line.source);e.target.value=''};
$('#delete').onclick=()=>{halt();vocal.drop(line.source)};
$('#clear').onclick=()=>{halt();vocal.drop()};
$('#drop').addEventListener('drop',halt);$('#upload').addEventListener('change',halt);chooseDrop('#drop',vocal,'#upload');
function preview(){
 let firing=vocal.fire;
 if(!firing&&!live){$('#air').textContent='';drawEdit();return}
 $('#air').textContent=live?clock(c.t)+'　'+c.lane+' 路':line.id+'　单条';
 drawEdit();voTask=requestAnimationFrame(preview)
}
$('#sample').onclick=()=>{halt();if(vocal.play(line))preview();else toast('剪点落在录音末尾之外。')};
$('#mixplay').onclick=()=>{
 halt();live=true;c.route(line.track==='ALL'?c.lane:line.track);
 c.segment(Math.max(0,line.at-2),Math.min(4200,line.at+line.seconds+2));preview();
 if(!vocal.items[line.source])toast('先听配乐和拟音，录音位置留空。')
};
$('#reset').onclick=halt;
$('#cuts').onclick=()=>packTakes.save(packTakes.spans(vocal),'cuts.json');
$('#bundle').onclick=()=>{try{packTakes.save(packTakes.packageTakes(vocal),'ST12_Takes.zip')}catch(e){toast(e.message)}};
document.addEventListener('visibilitychange',()=>{if(document.hidden)halt()});
window.addEventListener('pagehide',halt);
redraw(()=>{refresh(true);drawSolo();drawEdit()},$('#graph'),$('#floor'),meter,single);
S.adjustInputs();one.volume=+$('#gain').value;c.volume(+$('#monitor').value);c.audible=true;
listLibrary();pick(current.id);ready();refresh(true);
window.SoundDesk={c,vocal,one,pick,locate,choose,adjust,ready,refresh,drawEdit,route,stop:halt};
})();
