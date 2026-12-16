/* Local smoke and route checks. Run using production/browsercheck.py. */
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const ROOT=path.resolve(__dirname,'../..'),dir=path.join(ROOT,'deliverables'),tmp=path.join(ROOT,'.build/walk-qc');
fs.mkdirSync(tmp,{recursive:true});
function ok(value,why){if(!value)throw Error(why)}
async function main(){
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run','--enable-unsafe-swiftshader']});
 try{
  const p=await b.newPage({viewport:{width:1420,height:928},offline:true}),errors=[];
  p.on('pageerror',e=>{console.log('Error',String(e),e.stack?.slice(0,460));errors.push(e.message)});
  p.on('console',e=>{if(e.type()==='warning'||e.type()==='error')console.log(e.type(),e.text().slice(-640))});
  const click=s=>p.locator(s).click({timeout:5100});
  const shot=async id=>{await p.waitForTimeout(195);await p.screenshot({path:path.join(tmp,id+'.jpg'),quality:93})};
  const set=async (time,guest='B1')=>p.evaluate(([q,u])=>{w=u;choose();reset(false);seek(q);return [clock.here,clock.pos,clock.cue[2],clock.seat,gaze,modeinfo]},[time,guest]);
  const url=pathToFileURL(path.join(dir,'04_Blender/逐人跟场.html')).toString();
  await p.goto(url+'#1775/7/B1');
  await p.waitForTimeout(960);await shot('open');
  await p.waitForSelector('#camera[data-ready="1"]',{timeout:6000});
  ok(await p.evaluate(()=>clock.here==='R4'&&t===1775&&clock.cue[2]==='Q2930B'),'start');
  console.log('initial',await p.evaluate(()=>[modeinfo,gaze]));
  if(process.argv.includes('first'))return;
  if(process.argv.includes('hands')){
    let i=0;
    for(let [q,u] of [[165,'B1'],[365,'A2'],[1472,'B1'],[2820,'B2'],[3762,'A2'],[3769,'B3'],[3779,'B3'],[3782,'B1'],[3814,'A1'],[3833,'B4'],[3836,'A3'],[3857,'A1'],[3881,'B1'],[3920,'A2'],[3926,'A3']]){
      await set(q,u);
      await p.waitForTimeout(85);
      await p.locator('#screen').screenshot({path:path.join(tmp,'hand-'+String(++i).padStart(2,'0')+'.jpg'),quality:91});
    }
    ok(!errors.length,errors.join());return
  }
  await click('[data-name=A1]');ok(await p.evaluate(()=>w==='A1'&&clock.cue[2]==='Q2930A'&&t===1775),'switch');
  await shot('opposite');
  if(process.argv.includes('sample')){
    let i=0;
    for(let [q,u] of [[.1,'B1'],[27,'A1'],[165,'B1'],[365,'A2'],[493,'B2'],[638,'A1'],[794,'B1'],[1080,'B2'],[1172,'A1'],[1386,'B1'],[1489,'B1'],[1586,'A1'],[1775,'B2'],[2042,'A1'],[2098,'B1'],[2435,'B3'],[2595,'A2'],[2955,'B2'],[3240,'B1'],[3610,'A2'],[3779,'B3'],[3862,'B1'],[3924,'A3'],[4131,'B1']]){
      const v=await set(q,u);console.log(q,u,v[0],v[2]);
      await p.waitForTimeout(125);
      await p.locator('#screen').screenshot({path:path.join(tmp,'frame-'+String(++i).padStart(2,'0')+'.jpg'),quality:91})
    }
    return
  }
  await set(1779.33,'A1');ok((await p.locator('#line').textContent()).includes('对讲 · 阿妮娅　〔半口笑〕'),'laugh relay');
  await set(1781,'A1');ok((await p.locator('#line').textContent())==='','A must not hear the private answer');
  await set(1781,'B1');ok((await p.locator('#line').textContent()).includes('她每次'),'B must hear it');
  await set(1785,'B1');ok((await p.locator('#line').textContent()).includes('对讲 · 马拉特'),'walkie talkie B');
  await set(1586,'A2');await shot('tin');
  await click('#friends');ok(await p.evaluate(()=>!mode.friends),'hide guests');
  await click('#shade');await shot('focus');
  await p.locator('#height').selectOption('1');
  ok(await p.evaluate(()=>clock.low&&Math.abs(clock.pos[2]-1.4)<.0001),'eye height');
  await click('#friends');await click('#shade');
  await set(2434.55,'A3');
  ok(await p.evaluate(()=>clock.seat===1&&clock.eq[1]>.0539&&Math.abs(clock.pos[2]-1.124)<1.e-4),'seat 1 heave');
  await click('#still');ok(await p.evaluate(()=>clock.eq[1]===0&&Math.abs(clock.pos[2]-1.07)<1.e-4),'still');
  await click('#still');await click('[data-name=B1]');
  ok(await p.evaluate(()=>clock.eq[1]>.0539&&Math.abs(clock.pos[2]-1.07)<1.e-4&&clock.m.T===7),'fixed seat');
  await set(1386,'B1');ok(await p.evaluate(()=>clock.here==='K'),'S3 to S4');await shot('K');
  await set(2044,'A1');ok(await p.evaluate(()=>clock.here==='K'),'S3 to S5');await shot('K2');
  await set(2595,'B1');await shot('back');
  let initial=await p.evaluate(()=>gaze[0]);
  await p.mouse.move(586,335);await p.mouse.down();await p.mouse.move(230,322,{steps:6});await p.mouse.up();await p.waitForTimeout(620);
  ok(Math.abs((await p.evaluate(()=>gaze[0]))-initial)>.45,'look');
  await click('#reset');ok(Math.abs((await p.evaluate(()=>gaze[0]))-initial)<.0001,'reset');
  await click('#pass');await p.keyboard.press('ArrowRight');
  ok(await p.evaluate(()=>t===2596&&frozen!==null),'fixed bearing');
  await click('#wide');await p.waitForTimeout(290);await shot('full');
  await p.keyboard.press('Escape');ok(await p.evaluate(()=>!document.body.classList.contains('big')),'restore');
  for(let n of [4,5,6,7]){
    await p.locator('#count').selectOption(String(n));ok(await p.locator('.routes button').count()===n,'size '+n)
  }
  await set(1800,'A1');await click('#sound');await click('#play');await p.waitForTimeout(1660);
  await p.waitForFunction(()=>sound.readyState>=2&&!sound.paused&&Math.abs(sound.currentTime+1380-t)<2,null,{timeout:7400});
  ok(await p.evaluate(()=>audioCode.endsWith('A.m4a')&&t>1800.4),'A sound');
  await click('[data-name=B1]');
  await p.waitForFunction(()=>audioCode.endsWith('B.m4a')&&sound.readyState>=2&&!sound.paused&&Math.abs(sound.currentTime+1380-t)<2,null,{timeout:7100});
  await p.locator('#speed').selectOption('4');ok(await p.evaluate(()=>sound.paused),'mute');
  await click('#play');await click('#sound');await p.locator('#speed').selectOption('1');
  await set(1775);await p.evaluate(()=>{mode.low=false;$('height').value='0';display(true)});
  for(let w of [1420,1110,908,778,650,482,393,360,320]){
   await p.setViewportSize({width:w,height:w>810?944:840});await p.waitForTimeout(135);
   const check=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]);
   ok(check[0]===check[1],'viewport '+w+' '+check);
   if(w===393||w===908)await shot('screen-'+w)
  }
  await set(4200);ok(await p.locator('#entry').isVisible(),'outside');
  await click('#entry');ok(await p.evaluate(()=>t<16&&clock.present),'place at entry');
  ok(errors.length===0,errors);
  console.log('Walk OK · 4–7 guests, both sides, sound, 2 crossings, dynamic / fixed and nine widths')
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
