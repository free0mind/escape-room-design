/* Camera passes through the released index page. All imagery, flip comparisons,
   audio controls and labels come from the page itself. */
const {Take,tick,setup,trace,route,box,ramp,mix,curve}=require('./record.cjs');
const {check,images,withChrome,tmp,until}=require('./stage.cjs');
const path=require('node:path'),fs=require('node:fs');
const lanes={tour:192,story:144,swipe:240,showset:72,cast:84,tools:72,sound:312,index:48};
async function shoot(b){
 const p=await setup(b,'home');
 const book=await p.evaluate(()=>book);
 fs.writeFileSync(path.join(tmp,'site.json'),JSON.stringify(book));
 check(book.files.length===397&&book.music.length===7,'unexpected catalogue');
 const go=async y=>{await p.evaluate(y=>window.scrollTo({top:y,left:0,behavior:'instant'}),y)};
 const pageY=async(sel,offset=0)=>Math.round(await p.evaluate(s=>document.querySelector(s).getBoundingClientRect().top+window.scrollY,sel)-offset);
 const pt=async(s,k=0)=> (await box(p,s,k)).slice(0,2);
 const pos={top:0,posters:await pageY('#posters',11),story:await pageY('#story',6),swipe:await pageY('#experiences',6),set:await pageY('#space',8),cast:await pageY('#castlist',358),tools:await pageY('#machines',15),sound:await pageY('#library',3),index:await pageY('#index',4)};
 const jobs=process.argv.length>2?process.argv.slice(2):Object.keys(lanes);
 const visit=async sel=>{await p.evaluate(s=>document.querySelector(s).click(),sel);await images(p);await until(p)};
 for(const job of jobs){
  const F=new Take(job,lanes[job],p);
  let point=[],clicks=[],yAt=i=>0,action,notice,stage='',music='',playing=-1,elapsed=0;
  await go(0);
  if(job==='tour'){
    const menu=await pt('nav a[href="#posters"]'),top=await pt('.brand'),desk=await pt('.hero a');
    point=[[0,1067,492],[12,1067,492],[34,994,181],[53,...menu],[63,...menu],[79,943,234],[93,767,328],[103,767,328],[122,...top],[129,...top],[149,241,231],[175,...desk],[191,...desk]];
    clicks=[60,126,188];yAt=i=>i<60?0:i<126?pos.posters:0;
    notice=i=>i>=60&&i<126?'posters':'entry';
  }
  if(job==='story'){
   await p.evaluate(()=>station(2));await images(p);await go(pos.story);
   const south=await pt('#zones button',1),east=await pt('#zones button',3);
   point=[[0,1138,406],[21,1140,446],[38,802,317],[59,...south],[69,...south],[80,474,287],[102,...east],[107,...east],[128,868,398],[143,865,436]];
   clicks=[63,105];yAt=i=>ramp(i,8,36,0,pos.story);
   action=async i=>{if(i===63||i===105)await visit('#zones button:nth-child('+(i===63?2:4)+')')};
   notice=i=>i<63?'R3':i<105?'R2':'R4';
  }
  if(job==='swipe'){
   await p.evaluate(()=>{station(3);eye(2);slider.value=62;slider.oninput()});await images(p);await go(pos.swipe);
   const first=await pt('.shots button',0),next=await pt('.shots button',5);
   const [mx,my,mw]=await box(p,'#compare'),at=q=>[mx+mw*(q/100-.5),my];
   const split=[[0,62],[67,62],[91,8],[98,8],[124,91],[158,91],[187,91],[212,9],[218,9],[237,68],[239,68]];
   const cursor=[[0,865,436],[23,850,443],[47,...first],[53,...first],[67,...at(62)],[91,...at(8)],[98,...at(8)],[124,...at(91)],[135,...at(91)],[160,...next],[165,...next],[187,...at(91)],[212,...at(9)],[218,...at(9)],[237,...at(68)],[239,...at(68)]];
   point=cursor;clicks=[50,67,162,187];yAt=i=>ramp(i,1,27,pos.story,pos.swipe);
   action=async i=>{
    if(i===50||i===162)await visit('.shots button:nth-child('+(i===50?1:6)+')');
    const value=Math.round(route(i,split));
    if(i===67||i===187||i===135||i===237)await p.evaluate(f=>f===67||f===187?slider.focus({preventScroll:true}):slider.blur(),i);
    if((i>=67&&i<=135)||(i>=187&&i<=238)){
      await p.evaluate(v=>{slider.value=v;slider.dispatchEvent(new Event('input',{bubbles:true}))},value);
    }
    return {value,down:(i>=67&&i<135)||(i>=187&&i<237)};
   };
   notice=i=>i<50?'03':i<162?'01':'06'
  }
  if(job==='showset'){
   await p.evaluate(()=>{eye(5);slider.value=68;slider.oninput()});await images(p);await go(pos.set);
   const a=await pt('a[href="04_Blender/三维图鉴.html"]');
   point=[[0,598,354],[25,646,354],[41,709,315],[63,...a],[71,...a]];
   clicks=[68];yAt=i=>ramp(i,1,28,pos.swipe,pos.set);
   notice=i=>'assembly'
  }
  if(job==='cast'){
   await go(pos.cast);const link=await pt('a[href="03_CAD/全程人员调度.html"]');
   point=[[0,899,368],[22,916,383],[43,857,472],[56,681,413],[76,...link],[83,...link]];
   clicks=[81];yAt=i=>ramp(i,4,40,pos.set,pos.cast);notice=i=>'cast'
  }
  if(job==='tools'){
   await go(pos.tools);const T=await pt('#machineEntries a',1);
   point=[[0,1106,428],[23,978,415],[36,945,395],[62,...T],[71,...T]];
   clicks=[68];yAt=i=>ramp(i,6,33,pos.cast,pos.tools);notice=i=>'tools'
  }
  if(job==='sound'){
   await go(pos.sound);const one=await pt('#music button',2),two=await pt('#music button',5);
   one[0]+=85;two[0]+=85;
   point=[[0,412,318],[26,726,332],[54,...one],[67,...one],[89,1242,316],[120,1242,316],[151,1239,349],[179,...two],[193,...two],[218,1258,458],[249,1258,458],[289,1255,463],[311,1255,463]];
   clicks=[60,186];yAt=i=>ramp(i,6,32,pos.tools,pos.sound);
   action=async i=>{
    if(i<60)return {};
    const music=i<186?2:5,elapsed=(i<186?(i-60)/24+7.5:(i-186)/24+22.5);
    if(i===60||i===186){
     await p.evaluate(async ([idx,sec])=>{
      sample.muted=false;sounds[idx].click();
      if(sample.readyState<1)await new Promise(r=>sample.addEventListener('loadedmetadata',r,{once:true}));
      sample.currentTime=sec;await sample.play();
     },[music,elapsed]);
     await p.waitForFunction(()=>sample.readyState>=2&&!sample.paused);
    }
    // Keep native media controls on the same player time used for the mix.
    const name=await p.evaluate(([f,v])=>{sample.currentTime=v;return [sounds[f].classList.contains('playing'),book.music[f].src]},[music,elapsed]);
    check(name[0],'music active '+music);
    return {file:name[1],elapsed,level:'music'}
   };
   notice=i=>i<60?'library':i<186?'M03':'M06'
  }
  if(job==='index'){
   await p.evaluate(()=>{sample.pause();jump('','','',false)});await go(pos.index);
   let r=await p.evaluate(()=>[document.querySelectorAll('.indexrow').length,found.scrollTop]);check(r[0]===397&&r[1]===0,'index unfiltered');
   point=[[0,896,264],[20,1011,328],[47,1034,347]];yAt=i=>pos.index;
   action=async i=>{const y=Math.round(ramp(i,15,48,0,262));await p.evaluate(y=>found.scrollTop=y,y);return {archive:y}};
   notice=i=>'index'
  }
  check(point.length>0,'unknown '+job);
  let py=-1;
  for(let i=0;i<F.len;i++){
   const y=Math.round(yAt(i)),cursor=trace(i,point);
   if(y!==py){await go(y);py=y}
   const ext=(action?await action(i):null)||{},state=notice(i);
   const touch=clicks.some(j=>i>=j-4&&i<j),key=[y,state,touch,ext.value,ext.down,ext.elapsed??null,ext.archive].join('|');
   if(!F.pics.has(key)){
    await p.mouse.move(cursor[0],cursor[1]);
    await p.evaluate(()=>highlights());
   }
   await F.snap(i,{y,cursor,pulse:tick(i,clicks),state,...ext},key)
  }
  if(job==='sound')await p.evaluate(()=>sample.pause());
  F.done()
 }
 await p.close()
}
withChrome(shoot).catch(e=>{console.error(e);process.exitCode=1})
