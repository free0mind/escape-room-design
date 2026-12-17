
/* Both plates share a frame count. The audible plate is the clock master. */
(()=>{
'use strict';
const {R,h,here,$,all,icon,pad,cap,select,seconds,stop,time,clock,shref,addr,allfiles,param,writeHash,playIcon,autoRange,toast,file}=S;
const A=$('#day'),B=$('#night'),v=[A,B],slider=$('#slider'),picture=$('#picture'),credits=R.vid,init=param();
const frames=240,fps=24,modes=['wipe','light','shadow','sides','fork'];
let fmt='wipe',id=7,selected,usable=0,startAt=0,bar=47,light=init.grade==='dark'?'dark':'bright',frame=0,loop=false,muted=false,playing=false,schedule,stamp=0,busy=false,need=0,proof=0;
const leader=()=>fmt==='fork'&&id===4?B:A,slave=()=>leader()===A?B:A,path=(k,l)=>credits[k-1][l];
function silent(){
 $('#sound').innerHTML=icon(muted?'mute':'volume');
 $('#sound').setAttribute('aria-pressed',String(!muted));
 for(let c of v){c.muted=c!==leader()||muted;c.volume=.66}
}
function mark(){writeHash({id,layout:fmt,...(fmt==='fork'?{grade:light}:{})})}
function line(n){
 bar=cap(n,0,100);picture.style.setProperty('--bar',bar.toFixed(2)+'%');$('#blade').setAttribute('aria-valuenow',Math.round(bar))
}
function readings(){
 $('#tc').textContent=pad(frame+1,3)+' / 240';autoRange(slider,frame);$('#wall').textContent=clock(startAt+frame/fps)
}
function updateUI(){
 playIcon($('#play'),playing,false);
 $('#central').hidden=playing||frame>0&&frame<239;
 $('#loop').classList.toggle('active',loop);$('#loop').setAttribute('aria-pressed',loop)
}
function paint(t){
 if(!playing)return;
 const e=leader(),s=slave();let f=cap(Math.floor(e.currentTime*fps+.018),0,239);
 if(e.readyState>=2&&usable===2&&s.readyState>=2&&!e.seeking&&!s.seeking){
   const dt=s.currentTime-e.currentTime,base=+$('#rate').value;
   if(Math.abs(dt)>.076)s.currentTime=e.currentTime;
   else if(Math.abs(dt)>.014)s.playbackRate=cap(base-dt*.7,.25,1.15);
   else if(s.playbackRate!==base)s.playbackRate=base;
   if(s.paused&&!s.ended&&!e.paused)s.play().catch(()=>{})
 }
 if(f!==frame){frame=f;readings()}
 schedule=requestAnimationFrame(paint)
}
function pause(sync=true){
 stamp++;playing=false;cancelAnimationFrame(schedule);for(let c of v)c.pause();
 if(sync&&usable)seek(Math.min(239,Math.round(leader().currentTime*fps)));
 else updateUI()
}
function seek(z){
 if(playing)pause(false);
 frame=cap(Math.round(z),0,239);need=(frame+.06)/fps;
 for(let c of v.slice(0,usable))if(c.readyState>0)c.currentTime=need;
 readings();updateUI()
}
function play(){
 if(!usable)return toast('当前包内没有此段预演。');
 if(playing)return;
 if(frame>=239)seek(0);
 const key=++stamp;playing=true;silent();
 for(let el of v)el.playbackRate=+$('#rate').value;
 let promises=v.slice(0,usable).map(el=>el.play());
 updateUI();paint();
 Promise.all(promises).then(()=>{if(key===stamp)updateUI()}).catch(e=>{
   if(key===stamp){pause(false);if(e.name!=='AbortError')toast('短片无法播放，可从片名下方单独打开。')}
 })
}
function toggle(){if(playing)pause();else play()}
for(let el of v){
 el.addEventListener('loadedmetadata',()=>{if(need>0&&el.currentTime<.03)el.currentTime=need});
 el.addEventListener('ended',()=>{if(el===leader()&&playing){pause(false);seek(239);if(loop)play()}});
 el.addEventListener('error',()=>{if(el.getAttribute('src')){let a=$('#warning');a.hidden=false;a.textContent='此视频读取失败，请查看下方 MP4 原片。';if(playing)pause(false)}});
}
function summary(){
 const [label,window,target,focus]=h.plot.view[id-1],v=selected;
 $('#meta').textContent=pad(id)+'　 /　 '+v.clock+'　 /　 '+v.zone+'　'+h.rooms[v.zone]+'　 /　 '+v.machine;
 $('#name').textContent=v.name;$('#summary').textContent=v.desc;
 $('#downloads').innerHTML=[['bright','工作光 MP4'],['dark','演出光 MP4']].filter(([l])=>allfiles.has(v[l])).map(([l,x])=>`<a download class="tx" href="${file(v[l])}">${x} ${icon('download')}</a>`).join('');
 $('#review').innerHTML=`<div class="micro">${window}　 /　 ${label}　主焦点</div><button id="gesture" title="跳到主焦点">${focus} ${icon('right')}</button><p class="note">${R.cards.notes[id-1][0]}</p><div class="row">
 <a class="tx" href="${file('04_Blender/玩家眼位全景.html')}#id=${id}&view=D">环顾四周 ${icon('arrow')}</a><a class="tx" href="${addr('走位检查')}#id=${id}">边座视线 ${icon('arrow')}</a><a class="tx" href="${shref(v.start,v.lane,'player','贯通',{p:v.lane==='A'?'P1':'P4'})}">联排位置 ${icon('arrow')}</a></div>`;
 proof=Math.round((seconds(label)-v.start)*24);
 $('#gesture').onclick=()=>seek(proof);$('#proof').style.left=(proof/239*100)+'%';
 select('#strip button',id);
}
function layout(mode){
 fmt=mode;
 if(usable===1)fmt='light';
 $('#theatre').dataset.mode=fmt;
 select('#formats button',fmt);
 $('#forkBar').hidden=fmt!=='fork';$('#fork').classList.toggle('active',fmt==='fork');
 $('#dayLabel').textContent=fmt==='fork'?'A　洗印室':'工作光';
 $('#nightLabel').textContent=fmt==='fork'?'B　病房':'演出光';
 select('#forkLight button',light);select('#ear button',id);
 $('#blade').tabIndex=fmt==='wipe'?0:-1;
 mark();silent()
}
function load(i,mode=fmt,f=0){
 let start=playing;
 pause(false);id=cap(Math.floor(+i)||1,1,8);
 if(mode==='fork'&&![3,4].includes(id))mode='wipe';
 selected=credits[id-1];startAt=selected.start;
 let list=mode==='fork'?[path(3,light),path(4,light)]:[selected.bright,selected.dark];
 let files=list.filter(p=>allfiles.has(p));
 if(mode==='fork'&&files.length===1){
   light='bright';files=[path(3,light),path(4,light)].filter(p=>allfiles.has(p))
 }
 usable=files.length;
 for(let [j,v0]of v.entries()){
   if(files[j]){let src=file(files[j]);if(v0.getAttribute('src')!==src){v0.src=src;v0.load()}}
   else{v0.removeAttribute('src');v0.load()}
 }
 $('#warning').hidden=usable===2;$('#warning').textContent=usable?'压光片未收在当前包，只显示工作光。':'请核对目录内的预演短片。';
 layout(mode);summary();seek(f);if(start)play()
}
function both(){
 let q=[3,4].includes(id);if(fmt!=='fork')load(q?id:3,'fork',q?frame:0);else load(id,'wipe',frame)
}
$('#strip').innerHTML=credits.map(a=>`<button data-value="${a.id}"><img src="选帧/${pad(a.id)}.jpg" alt=""><small>${pad(a.id)}　${a.clock}${[3,4].includes(a.id)?' '+a.lane:''}</small><b>${a.name}</b></button>`).join('');
const buttons=(el,f)=>$(el).onclick=e=>{let k=e.target.closest('button')?.dataset.value;if(k)f(k)};
buttons('#formats',v=>{if(fmt==='fork')load(id,v,frame);else layout(v)});
buttons('#strip',i=>load(+i,fmt==='fork'?'wipe':fmt,0));
buttons('#ear',v=>{id=+v;selected=credits[id-1];silent();summary();select('#ear button',id);mark()});
buttons('#forkLight',v=>{light=v;load(id,'fork',frame)});
$('#fork').onclick=both;
$('#play').onclick=$('#central').onclick=toggle;
$('#plus').onclick=()=>seek(frame+1);$('#minus').onclick=()=>seek(frame-1);
$('#proof').onclick=()=>seek(proof);
$('#loop').onclick=()=>{loop=!loop;updateUI()};
$('#sound').onclick=()=>{muted=!muted;silent()};
$('#rate').onchange=e=>{for(let a of v)a.playbackRate=+e.target.value};
slider.onpointerdown=()=>{busy=playing;pause(false)};
slider.oninput=e=>seek(+e.target.value);
slider.onchange=slider.onpointerup=()=>{if(busy){busy=false;play()}};
let drag=null;
picture.onpointerdown=e=>{
 if(e.target.closest('button'))return;
 let {x,width}=picture.getBoundingClientRect(),a=(e.clientX-x)/width*100;
 drag={id:e.pointerId,start:e.clientX,moved:false,pick:fmt==='wipe'&&Math.abs(bar-a)*width/100<28};picture.setPointerCapture(e.pointerId)
};
picture.onpointermove=e=>{
 if(drag?.id!==e.pointerId||fmt!=='wipe')return;
 if(!drag.pick&&Math.abs(e.clientX-drag.start)<4)return;
 let box=picture.getBoundingClientRect();drag.moved=true;line((e.clientX-box.x)/box.width*100)
};
picture.onpointerup=e=>{if(drag&&e.pointerId===drag.id&&!drag.moved&&!drag.pick)toggle();drag=null};
picture.onlostpointercapture=picture.onpointercancel=()=>drag=null;
$('#blade').onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){stop(e);line(bar+(e.key==='ArrowRight'?3:-3))}};
document.addEventListener('keydown',e=>{
 if(e.target.closest('input,select,button,a,#blade')||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.code==='Space'){stop(e);toggle()}
 else if(['ArrowLeft','ArrowRight'].includes(e.key)){stop(e);seek(frame+(e.key==='ArrowRight'?1:-1))}
});
window.addEventListener('pagehide',()=>pause(false));
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause(false)});
line(bar);load(+init.id||3,modes.includes(init.layout)?init.layout:'wipe');
window.Pair={load,play,pause,seek,line,both,get:()=>({frame,id,playing,fmt,light,bar,usable})}
})();
