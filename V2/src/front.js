(()=>{'use strict';
const {h,R,$,all,esc,pad,time,cap,at,unit,icon,select,roomImg,cover,playIcon,roles,shref,slots,hydrate,View,stage,plan,observe,redraw,tick,Rig,tools,details,autoRange,adjustInputs,paths,file,addr,allfiles,modalPic,homeCode,playback,toast}=S;
const links=all('.homeHead nav a'),sections=links.map(a=>$(a.hash));
function mark(){
 let num=sections.filter(s=>s.getBoundingClientRect().top<Math.min(320,.35*innerHeight)).length-1;
 links.forEach((a,i)=>a.classList.toggle('active',num===i));
}
window.addEventListener('scroll',mark,{passive:true});mark();

const fList=[
 ['剧情与台本','01_剧本/全程台本.pdf','场次、对白与演出提示','53 P'],
 ['导演手册','01_剧本/导演手册.pdf','场监、交接和异常处理','25 P'],
 ['演员分本','01_剧本/演员分本.pdf','按角色抽取，带进退场','V – U'],
 ['联排工作簿','02_时间轴/联排工作簿.xlsx','七张表，按时间或角色筛选','XLSX'],
 ['边座复排','01_剧本/边座复排.pdf','七人场的四十九个视角','49 POV'],
 ['换装时间预算','01_剧本/换装时间预算.pdf','更衣、卸件与休息窗口','COSTUME']
];
$('#scripts').innerHTML=fList.map(([s,path,txt,i])=>`<a href="${file(path)}" target="_blank" rel="noopener"><div><span class="micro">${i}</span><b>${s}</b><small>${txt}</small></div>${icon('arrow')}</a>`).join('');
$('#chapters').innerHTML=[[0,'棉衣交班'],[390,'升降井'],[720,'遇见阿妮亚'],[1170,'A　洗印室','B　隔离病房'],[1890,'回风口'],[2160,'拐角之后'],[2640,'照张相'],[3450,'上井'],[3930,'无声尾声']].map(([t,title,b])=>`<div class="step ${b?'parallel':''}"><time>${time(t)}</time><a href="${shref(t)}">${title}</a>${b?'<a href="'+shref(t,'B')+'">'+b+'</a>':''}</div>`).join('');
const photos=R.photos.map(src=>({src,title:src.split('/').pop().slice(0,-4).replaceAll('_','   ')}));
$('#photo').onclick=()=>modalPic(photos,photos.findIndex(a=>a.src.includes('1983_合影')));
const posters=['A_铝罐','B_镜头里的人'].map(t=>({src:'07_海报/'+t+'.png',title:t.replace('_','   ')}));
for(let i=0;i<2;i++)$('#poster'+'AB'[i]).onclick=()=>modalPic(posters,i);
const keys=Object.keys(R.rooms);
const roomText=[
 '棉衣背后留一块容得下手掌的黑。','上下井共用一间小舱，三联座分为两组。','在井壁后看那一扇砌起来的门。','值班台、交接点和一扇贯穿长廊的观察窗。','答录机的机械键先弹起来。','A 路在这里看到最早的试坐记录。','白场撤掉以后，铝盔就在百叶后。','晾片夹和没有剪完的一卷胶片。','B 路在同一时间听见床垫回弹。','枕头在没有人的床上移动。','同一块玻璃的两面，各站一个女儿。','没有人再按快门，相机却还在拍。','折角把下一处灯光藏到最后一步。','东廊的岔口连着病房与放映厅。','两次转向，把门外的光留在身后。','经过井舱时听到的风来自这里。','一条后台长廊，经过三扇不同的窗。','靠闸影遮去队伍看不到的退场。','快门合上的瞬间，第四件棉衣被带走。','回拨的号码还在，答录机里的声音更短。','同一个动作隔了七年，女孩已经变了模样。'];
let ri=0;
const wall=$('#locations'),slider=$('#compare');
wall.innerHTML=keys.map((k,i)=>`<button data-room="${k}" title="${R.rooms[k].name}"><img loading="lazy" src="${roomImg(k)}" alt=""><span><small>${pad(i+1)}</small>${R.rooms[k].name}</span></button>`).join('');
function look(idx){
 ri=(idx+keys.length)%keys.length;let k=keys[ri],v=R.rooms[k];
 $('#day').src=roomImg(k);$('#night').src=roomImg(k,'dark');$('#locName').textContent=v.name;$('#locNo').textContent=pad(ri+1)+' / 21';$('#locText').textContent=roomText[ri];
 select('button[data-room]',k,'room',wall);
 let el=$('button.active',wall);
 if(el.offsetTop-wall.scrollTop<0||el.offsetTop+el.offsetHeight>wall.scrollTop+wall.clientHeight)wall.scrollTop=el.offsetTop-30;
 if(el.offsetLeft-wall.scrollLeft<0||el.offsetLeft+el.offsetWidth>wall.scrollLeft+wall.clientWidth)wall.scrollLeft=el.offsetLeft-wall.clientWidth/2+el.offsetWidth/2;
}
function light(v){slider.value=v;$('#shutter').style.setProperty('--line',v+'%');select('#exposure button',+v===100?100:+v===0?0:58)}
for(let b of all('button[data-room]',wall))b.onclick=()=>look(keys.indexOf(b.dataset.room));
$('#roomPrev').onclick=()=>look(ri-1);$('#roomNext').onclick=()=>look(ri+1);
$('#roomZoom').onclick=()=>modalPic(['bright','dark'].map((mode,i)=>({src:roomImg(keys[ri],mode),title:R.rooms[keys[ri]].name+'   /   '+(i?'体验光':'工作光'),note:roomText[ri]})),slider.value<50?1:0);
slider.oninput=()=>light(slider.value);
for(let b of all('#exposure button'))b.onclick=()=>light(b.dataset.value);
look(0);light(58);
const prod=plan(),main=new View($('#table')),slice=new View($('#slice'));
const lenses={iso:{yaw:-29,elev:54,zoom:1.13},roof:{yaw:0,elev:89.92,ortho:true,span:12.1},cut:{yaw:-34,elev:51,clip:1.38,zoom:1.12},wing:{yaw:156,elev:46,clip:2.36,zoom:1.45,center:[7.46,6.86,1.18]}};
let cam='iso',spin=false,loaded=false,automatic=false;
const wide=el=>cap(el.clientWidth/Math.max(1,el.clientHeight),.59,2.6);
function draw(){
 if(!loaded)return;
 const opts={...main.opts};
 if(opts.ortho)opts.span=Math.max(11.7,16.64/wide(main.c));
 if(wide(main.c)<1.18&&!opts.ortho)opts.zoom*=.9;
 $('#azimuth').textContent='方位 '+pad((3600+Math.round(opts.yaw)%360)%360,3)+'°';
 main.drawEx(opts)
}
main.refresh=draw;
function table(k){
 cam=k;select('#cams button',k,'view');
 main.opts={zoom:1,...lenses[k]};draw()
}
function turn(v){
 if(v&&cam==='roof')table('iso');spin=v;
 $('#spinToggle').innerHTML=icon(spin?'stop':'repeat')+(spin?'停止自转':'自动旋转');$('#spinToggle').setAttribute('aria-pressed',v)
}
main.user=()=>turn(false);tools(main,'#turntable .pins',()=>table(cam));redraw(draw,main.c);
$('#spinToggle').onclick=()=>turn(!spin);
for(let b of all('#cams button'))b.onclick=()=>{turn(false);table(b.dataset.view)};
turn(false);table(cam);
observe(main.c,async()=>{
 try{await main.setup();loaded=true;draw();
 if(!matchMedia('(prefers-reduced-motion:reduce)').matches&&!automatic&&cam==='iso'&&!spin){automatic=true;turn(true)}
 }catch{}
},'210px');
let last=0;tick(main.c,t=>{if(loaded&&spin&&t-last>=31){main.opts.yaw=(main.opts.yaw+Math.min(110,t-last)*.012)%360;draw();last=t}else if(!spin)last=0});
const names=['教授 · 父亲','姐姐 · 归来的人','妹妹 · 窗后的手','铅灰防护服','低位错觉'];
$('#castList').innerHTML=roles.map((k,i)=>`<a href="${addr('三维图鉴')}#id=${k}"><img loading="lazy" src="${cover(k)}" alt="${h.roles[k]}"><div><b>${h.roles[k]}</b><small>${names[i]}</small></div>${icon('arrow')}</a>`).join('');
const slices=[[67,'一排衣服'],[557,'在井舱里'],[1604,'同刻，两边的窗'],[2070,'围巾被抓住'],[2472,'背对玩家'],[3079,'七人看照片'],[3553,'隔窗的手心'],[3892,'相机留下']];
let sliceIdx=2;
$('#sliceStops').innerHTML=slices.map(([t,name],j)=>`<button data-i="${j}"><time>${time(t)}</time>${name}</button>`).join('');
function cutRedraw(){
 if(!slice.engine)return;
 const opt={...stage(prod,slices[sliceIdx][0],7),...slice.opts,ortho:true,span:Math.max(11.22,15.77/wide(slice.c)),clip:2.74,cast:true};
 const frame=slice.drawEx(opt);if(frame)S.pointers(slice.c,frame,opt.positions,{tiny:true})
}
function cutShow(idx){
 sliceIdx=idx;select('#sliceStops button',idx,'i');
 let t=slices[idx][0];
 $('#sliceTime').textContent=time(t);$('#sliceMore').href=shref(t,'A','world');
 cutRedraw()
}
function resetSlice(){slice.opts={yaw:0,elev:89.92,zoom:1};cutRedraw()}
slice.refresh=cutRedraw;resetSlice();cutShow(sliceIdx);tools(slice,'.castBoard .pins',resetSlice);
observe(slice.c,()=>slice.setup().then(cutRedraw).catch(()=>{}));
redraw(cutRedraw,slice.c);
for(let b of all('#sliceStops button'))b.onclick=()=>cutShow(+b.dataset.i);
let rigs=[];
$('#mechanics').innerHTML=['T1','T2'].map((k,i)=>{
 let d=details[k];
 return `<article class="seat"><div class="pair"><div><span class="eyebrow">${k}   /   ${d.title}</span><h3>${d.name}</h3></div><a class="tx" href="${shref(i?3072:552,'A','player')}"><time>${d.at}</time> ${icon('arrow')}</a></div>
 <p class="text">${d.how}</p><div id="rig${k}" class="rig"></div>
 <p class="note">${d.note}　名义动作 ${d.value}。</p>
 <div class="pair"><a href="${addr('机电推演')}#unit=${k}" class="tx">检查 ${i?19:21} 组部件 ${icon('arrow')}</a><button data-movie="${k}" class="tx">${icon('play')} 机构动画 00:20</button></div></article>`
}).join('');
for(let k of ['T1','T2'])rigs.push(new Rig($('#rig'+k),k,{initial:k==='T1'?90:262}));
const sounds=['F04','F31','F23','F25','M03','M06','M09','S01'].map(k=>R.sound.fx.concat(R.sound.music).find(x=>x.id===k));
const audio=$('#player');audio.volume=.58;
$('#listenList').innerHTML=sounds.map((q,i)=>`<button data-sound="${i}"><small>${q.id}</small><b>${q.name}</b><i class="signal"></i><time>${time(q.seconds)}</time><span>${icon('play')}</span></button>`).join('');
for(let [i,q] of sounds.entries()){
 const d=R.sound.contour?.[q.id];if(!d)continue;
 const v=all('.signal')[i];v.classList.add('measured');v.innerHTML=d.filter((x,j)=>j%2===0).map(x=>'<i style="height:'+Math.max(6,x)+'%"></i>').join('');
}
let ai=0;
function face(b){
 playIcon($('#audioPlay'),b,false);$('.listening').classList.toggle('on',b);
 for(let [i,el] of all('#listenList span').entries())el.innerHTML=icon(b&&i===ai?'stop':'play')
}
function startAudio(){
 audio.play().catch(e=>{if(e.name!=='AbortError')toast('请打开声音页或使用支持本地音频的浏览器。')})
}
function cue(s,go){
 if(s!==ai||!audio.getAttribute('src')){
    ai=s;audio.pause();
    let v=sounds[s];$('#audioNo').textContent=v.id;$('#audioName').textContent=v.name;$('#audioNote').textContent=v.info;$('#audioEnd').textContent=time(v.seconds);
    $('#audioSeek').max=v.seconds;autoRange($('#audioSeek'),0);audio.src='06_素材/'+v.file;
    select('#listenList button',ai,'sound');
 }
 if(go&&audio.paused)startAudio();else if(!audio.paused)audio.pause()
}
for(let b of all('#listenList button'))b.onclick=()=>cue(+b.dataset.sound,true);
$('#audioPlay').onclick=()=>cue(ai,true);
audio.onplay=()=>face(true);audio.onpause=()=>face(false);
audio.ontimeupdate=()=>{$('#audioPos').textContent=time(audio.currentTime);autoRange($('#audioSeek'),audio.currentTime)};
$('#audioSeek').oninput=e=>{audio.currentTime=+e.target.value};
cue(0,false);face(false);
document.addEventListener('visibilitychange',()=>{if(document.hidden)audio.pause()});
const samples=$('#samples'),types={
 film:'原始放映画面按时间码剪接，单独播放无声。联排中与空间音响同步，录音由开店演员另录。',
 print:'信件、号牌和登记页按实物比例另有打印版。点击预览，打开原图可单独查看。',
 pic:'家庭照与实验档案均为本剧虚构影像，人物与历史照片无关。'
};
function sampleMode(k){
 select('#sampleModes button',k,'type');$('#materialsNote').textContent=types[k];samples.className=k;
 let group;
 if(k==='film')group=R.media.map((m,i)=>({title:m.title,src:allfiles.has('06_素材/放映/选帧/'+m.id+'.jpg')?'06_素材/放映/选帧/'+m.id+'.jpg':R.stills[['BUS','OUT','EAR','TIN','CAL','LET','MAT','PAL','REC','TAG','SHT','VNT','HLD','CRL','RIM','END'][i]].file,pre:m.id,small:time(m.duration),path:m.path}));
 else if(k==='pic')group=photos.map((q,i)=>({...q,title:q.title.split('   ').pop(),pre:q.title.slice(0,4),small:''}));
 else group=R.cards.cards.map(v=>({title:v['印件'],src:'06_素材/凭证/底图/'+v['编号']+'.jpg',note:v['内容与位置'],pre:v['编号'],small:'',pdf:'06_素材/凭证/'+v['单张 PDF']}));
 samples.innerHTML=group.map((q,i)=>`<figure><button class="sample" data-ix="${i}"><div><img loading="lazy" alt="${esc(q.title)}" src="${q.src}">${k==='film'?'<i>'+icon('play')+'</i>':''}</div>
 <figcaption><span>${q.pre}</span> ${esc(q.title)}<small>${q.small}</small></figcaption></button>${q.pdf?'<a href="'+file(q.pdf)+'" target="_blank" class="tx miniPDF" title="单张 PDF">PDF '+icon('arrow')+'</a>':''}</figure>`).join('');
 for(let b of all('button',samples))b.onclick=()=>{
  const i=+b.dataset.ix,q=group[i];
  if(q.path){if(!allfiles.has(q.path))return toast('请保留完整放映目录。');playback(file(q.path),q.pre+'   /   '+q.title,{text:types.film,muted:true})}
  else modalPic(group,i)
 };
}
for(let b of all('#sampleModes button'))b.onclick=()=>sampleMode(b.dataset.type);
sampleMode('film');
$('#films').innerHTML=R.vid.map(q=>`<figure><button class="sample" data-watch="${q.id}"><div><img loading="lazy" src="08_预演/选帧/${pad(q.id)}.jpg" alt="${q.name}"><i>${icon('play')}</i></div><figcaption><span>${q.clock}</span>${q.name}<small>${q.id===3?'A 路':q.id===4?'B 路':''}</small></figcaption></button></figure>`).join('');
for(let b of all('#films button'))b.onclick=()=>{
 const m=R.vid[+b.dataset.watch-1];playback(file(m.bright),m.clock+'   /   '+m.name,{text:m.desc})
};
const packs=[
 ['玩家故事','01_剧本/玩家故事.html'],['剧情 PDF','01_剧本/十二号站_玩家视角完整剧情.pdf'],
 ['全场联排','02_时间轴/全场联排.html'],['CAD 总装','03_CAD/AX3_native_mesh.dxf'],['Blender 总工程','04_Blender/十二号站_制作总工程.blend'],
 ['自由走场','04_Blender/空场踏勘.html'],['模型图录','04_Blender/十二号站_模型摄影集.pdf'],['眼位全景','04_Blender/玩家眼位全景.html'],['逐人跟场','04_Blender/逐人跟场.html'],['三维交换模型','04_Blender/通用模型/ST12_全站与八段演出.glb'],['机关原理','05_机电/机电推演.html'],['声音与录制','06_素材/听排与录制.html'],
 ['预演对照','08_预演/两版对照.html'],['完整介绍',S.shortcuts.full[0]]];
$('#downloads').innerHTML=packs.map(([name,path])=>`<a class="tx" href="${file(path)}" ${path.endsWith('.html')?'':(path.endsWith('.pdf')?'target="_blank"':'download')}>${name} ${icon(path.endsWith('.pdf')||path.endsWith('.html')?'arrow':'download')}</a>`).join('');
const ext=p=>p.split('.').pop().toUpperCase(),folders=$('#catalogue'),kind=$('#ft'),query=$('#find');
kind.insertAdjacentHTML('beforeend',Array.from(new Set(paths.map(([p])=>ext(p)))).sort().map(k=>`<option>${esc(k)}</option>`).join(''));
const size=g=>unit(g.reduce((s,[,v])=>s+v,0));
const total=paths.length.toLocaleString()+' 份  /  '+size(paths);
$('#total').textContent=total;
$('#summary').innerHTML='交付目录　'+paths.length.toLocaleString()+' 份 '+icon('down');
let folded=true;
const filenames={
 '01_剧本':'剧情、导演、演员与场监','02_时间轴':'场次、声光和走位','03_CAD':'平面、剖面、系统和三维图元','04_Blender':'场景、人物与独立道具库',
 '05_机电':'机构详模、动作与信号','06_素材':'展映、录音、拟音、配乐与印刷','07_海报':'主视觉与先导片','08_预演':'工作光与体验光','09_介绍片':'正片与字幕','界面':'离线页面资源','根目录':'入口和交付说明'};
function group(p){
 let list=p.split('/');return list.length>1?list[0]:'根目录'
}
function fileRow([p,v],g){
 let n=p.slice(g==='根目录'?0:g.length+1),i=n.lastIndexOf('/')+1,k=ext(p);
 let br=['HTML','MD','TXT','PDF','PNG','JPG','SVG','JSON'].includes(k),av=['MP4','WAV','FLAC','M4A'].includes(k);
 return `<div class="fItem"><a href="${file(p)}" ${br||av?'target="_blank" rel="noopener"':'download'}><span>${esc(k)}</span><div><small>${esc(n.slice(0,i))}</small>${esc(n.slice(i))}</div><code>${unit(v)}</code></a><a href="${file(p)}" download class="tx" title="下载 ${esc(n)}">${icon('download')}</a></div>`
}
function listing(){
 let words=homeCode(query.value),k=kind.value;
 let rows=paths.filter(([p])=>(!words||homeCode(p).includes(words))&&(!k||k===ext(p)));
 let groups=new Map();
 for(let row of rows){let g=group(row[0]);if(!groups.has(g))groups.set(g,[]);groups.get(g).push(row)}
 let auto=Boolean(k||words);
 $('#searchCount').textContent=auto?(rows.length+' 份  /  '+size(rows)):'';
 folders.innerHTML=Array.from(groups,([g,a])=>`<details ${auto?'open':''}><summary><b>${esc(g.replace('_','    '))}</b><span>${filenames[g]||''}</span><em>${a.length} 份</em><code>${size(a)}</code>${icon('plus')}</summary>${a.map(x=>fileRow(x,g)).join('')}</details>`).join('')||'<p class="empty">没有符合的文件，试试其他编号。</p>';
 folded=!auto;$('#fold').textContent=folded?'全部展开':'全部收起'
}
let defer;
query.oninput=()=>{clearTimeout(defer);defer=setTimeout(listing,75)};
kind.onchange=listing;
$('#resetFilter').onclick=()=>{query.value='';kind.value='';listing()};
$('#fold').onclick=()=>{for(let b of all('details',folders))b.open=folded;folded=!folded;$('#fold').textContent=folded?'全部展开':'全部收起'};
function anchor(){
 if(location.hash.startsWith('#files=')){query.value=decodeURIComponent(location.hash.slice(7));kind.value='';listing();$('#files').scrollIntoView()}
}
listing();anchor();window.addEventListener('hashchange',anchor);
hydrate();adjustInputs();
window.House={main,slice,rigs,cutShow,redraw:draw,turn,table,look,light,play:cue,sampleMode};
})();
