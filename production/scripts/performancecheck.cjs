/* Optional 1x playback pass. Read timing from the actual DOM and media element clocks.
   Does not simulate operators, people, venues or playback equipment. No network, no recording. */
const fs=require('node:fs'), path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const {createHash}=require('node:crypto');
const root=path.resolve(__dirname,'../..'),folder=path.join(root,'deliverables/02_时间轴');
const args=process.argv.slice(2).map(Number),first=args[0]||0,end=args[1]||4200;
if(!(first>=0&&first<end&&end<=4200))throw Error('start and end in seconds');
const report=path.join(root,'.build','st12-run-'+first+'-'+end+'.json');
fs.mkdirSync(path.dirname(report),{recursive:true});
function digest(name){return createHash('sha256').update(fs.readFileSync(path.join(folder,name))).digest('hex')}
const inputs=['全场联排.html','并轨排练本.html','show.json'].map(f=>[f,digest(f)]);
function playbackNote(rows){
 const windows=JSON.parse(fs.readFileSync(path.join(folder,'show.json'),'utf8')).review_windows;
 const labels=Object.fromEntries(windows.map(w=>[w.key,w.title]));
 const lines=['# 十二号站 · 七十分钟原速连播记录','',
 '同机同时运行两个静音、断网的 Chrome 页面。从 00:00 正向连续走到 70:00，不拖拽、不倍速、不向任何设备发送指令。A 页跟随全场联排和 A 声场。B 页在并轨排练本中显示两线画面，跟随 B 声场，同时开启 G6F 备用影像。','',
 '| 页面 | 实际用时（秒） | 采样 | 时钟差 P95（毫秒） | 结束显示 | 音频 | 剩余画面 | 页面报错 |',
 '|---|---:|---:|---:|---|---|---:|---:|'];
 for(const r of rows){
  lines.push('| '+[r.side,r.wallTime.toFixed(3),r.clock.n,r.clock.p95_ms,r.atStop.time,r.stopped?'已停':'继续',r.atStop.video,r.errors.length].join(' | ')+' |')
 }
 lines.push('','每 200 毫秒采样一次。时钟差为滑条显示与单调时钟的绝对差，滑条只显示到十分之一秒。P95 表示按从小到大排序的第 95 百分位。','',
 '## 逐段核对','',
 '媒体差以滑条为参考，补偿了源片起点。声画差直接比较画面和当前排演声场的浏览器播放时钟，仅计两者都有数据、正在播放且不在跳转中的样本。等待包括片头解码及切换时没有足够数据的采样。近停指相邻两次采样间，媒体游标变化少于 5 毫秒。空项表示不适用。','',
 '| 页 | 片段 | 有效样本 | 媒体差 P95（毫秒） | 声画样本 | 声画差 P95（毫秒） | 声画差最大（毫秒） | 等待 | 近停 |',
 '|---|---|---:|---:|---:|---:|---:|---:|---:|');
 for(const {side,clips} of rows)for(const [key,c] of Object.entries(clips)){
  lines.push('| '+[side,key+' '+(labels[key]||'排演声场'),c.time.n,c.time.p95_ms,c.av?.n,c.av?.p95_ms,c.av?.max_ms,c.waiting,c.stalls].join(' | ')+' |')
 }
 lines.push('','## 复查','',
 '测试使用 Chromium 内核 '+rows[0].browser+'。在仓库根目录以 node production/scripts/performancecheck.cjs 重跑，输出在 .build 内。以下 SHA-256 对应本次测试的文件。重新出片或调整脚本后需再测。','',
 '| 测试输入 | SHA-256 |','|---|---|');
 for(const [f,d] of inputs){
  if(d!==digest(f))throw Error('input changed while playing '+f);
  lines.push('| '+f+' | '+d+' |')
 }
 lines.push('','本记录只覆盖浏览器播放时钟。未采集声压、投影输出、演员反应、现场话路或机械动作，不能据此设定现场延迟。','');
 fs.writeFileSync(path.join(root,'.build','原速连播.md'),lines.join('\n'))
}
const runtest=async(name,side)=>{
 const sheet=side==='B',cid=sheet?'bar':'track',sid=sheet?'listen':'sound';
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--no-first-run','--disable-background-networking','--disable-sync','--mute-audio','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const errors=[];
 try {
  const p=await b.newPage({offline:true,viewport:{width:1320,height:850}});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',e=>{if(e.text().startsWith('ST12 '))console.log(side,e.text())});
  await p.goto(pathToFileURL(path.join(folder,name+'.html')).toString());
  if(sheet){await p.check('#visual');await p.check('#shadow')}
  await p.evaluate(({cid,first})=>{const bar=document.getElementById(cid);bar.value=first;bar.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('audio').muted=true}, {cid,first});
  await p.selectOption('#'+sid,side);
  await p.evaluate(({cid,side,first,end})=>{
    const by=id=>document.getElementById(id);
    const data=window.STATS={side,first,end,clips:{},clock:[],total:0,errors:[]};
    const audio=document.querySelector('audio');
    const beds={R1:0,R2:540,R3:1140,A:1380,B:1380,R5:2130,R6:3120};
    let since,last,printed=first-60,nowAt=first;
    const mk=(k,m,t,local)=>{
      if(!data.clips[k])data.clips[k]={time:[],first:t,latest:t,moving:0,waiting:0,stalls:0};
      const a=data.clips[k];a.latest=t;
      const pos=m.currentTime;
      if(m.error&&data.errors.length<8)data.errors.push(k+' '+m.error.message);
      if(m.readyState>=2&&!m.paused){
        if(Number.isFinite(local))a.time.push(Math.abs(pos-local));
        if(a.last!==undefined&&pos>a.last+.015)a.moving++;
        else if(a.last!==undefined&&Math.abs(pos-a.last)<.005)a.stalls++;
      }else a.waiting++;
      a.last=pos;
    };
    by('play').addEventListener('click',()=>{
      if(since!==undefined)return;
      since=performance.now();
      let id=setInterval(()=>{
        const ts=+by(cid).value,dt=(performance.now()-since)/1000;
        if(ts<nowAt)data.errors.push('rewind '+ts);
        nowAt=ts;data.total++;data.clock.push(Math.abs(ts-first-dt));
        const a=audio.src.split('/').at(-1).split('.')[0];
        if(a&&ts<end)mk(a,audio,ts,ts-beds[a]);
        for(const clip of document.querySelectorAll('#preview video')){
          const k=clip.closest('figure').dataset.key;
          const src=refs.find(r=>r.key===k);
          const local=ts-src.from_s+src.source_frame0/src.fps;
          mk(k,clip,ts,local);
          if(audio.readyState>=2&&clip.readyState>=2&&!clip.paused&&!audio.paused&&!clip.seeking&&!audio.seeking){
            const av=data.clips[k].av??=[];
            av.push(Math.abs(clip.currentTime-local-(audio.currentTime+beds[a]-ts)))
          }
        }
        if(ts>=printed+60){
          console.info('ST12 '+ts.toFixed(1)+' / '+(ts-first-dt).toFixed(3)+' / '+a+' / '+(audio.currentTime-ts+beds[a]).toFixed(3));
          printed=ts;
        }
        if(ts>=end){
          clearInterval(id);data.tEnd=ts;data.wallTime=dt;
          if(end<4200)by('play').click();
          data.stopped=audio.paused;
          data.atStop={label:by('play').textContent,time:by(side==='A'?'time':'tm').textContent,video:document.querySelectorAll('#preview video').length};
          if(end===4200&&(!data.atStop.time.startsWith('70:00')||data.atStop.video!==0||/暂停/.test(data.atStop.label)))data.errors.push('inconsistent end state '+JSON.stringify(data.atStop));
          window.done=true;
        }
      },200);
    },{once:true});
  },{cid,side,first,end});
  await p.click('#play');
  await p.waitForFunction(()=>window.done,null,{timeout:(end-first+30)*1000,polling:300});
  const result=await p.evaluate(()=>window.STATS);
  result.browser=b.version();
  result.errors.push(...errors);
  const summarize=arr=>{
    arr.sort((a,b)=>a-b);
    const stat=p=>Math.round((arr[Math.floor((arr.length-1)*p)]||0)*1000);
    return {n:arr.length,median_ms:stat(.50),p95_ms:stat(.95),p99_ms:stat(.99),max_ms:stat(1)}
  };
  result.clock=summarize(result.clock);
  for(const clip of Object.values(result.clips)){
    clip.time=summarize(clip.time);if(clip.av)clip.av=summarize(clip.av)
  }
  return result
 }finally{await b.close()}
};
Promise.all([runtest('全场联排','A'),runtest('并轨排练本','B')]).then(rows=>{
 fs.writeFileSync(report,JSON.stringify(rows,null,2));
 for(const r of rows){
  console.log(r.side,r.clock,r.wallTime,'s',Object.keys(r.clips).length,'sources',r.errors);
  if(r.errors.length||!r.stopped||r.clock.p95_ms>500)throw Error('check clock '+r.side);
  if(first===0&&end===4200){
    if(Object.keys(r.clips).length!==(r.side==='A'?6:24))throw Error('missing sources '+r.side);
    for(const [k,v] of Object.entries(r.clips))if(v.moving<4||v.time.p95_ms>580)throw Error(k+' review '+JSON.stringify(v))
    if(r.side==='B')for(const spec of JSON.parse(fs.readFileSync(path.join(folder,'show.json'),'utf8')).review_windows){
      const av=r.clips[spec.key]?.av;
      if(!av||av.n<4||av.p95_ms>250)throw Error('check AV '+spec.key+' '+JSON.stringify(av))
    }
  }
 }
 if(first===0&&end===4200)playbackNote(rows);
}).catch(e=>{console.error(e);process.exitCode=1})
