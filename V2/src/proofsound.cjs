
const {run,checkPage,wait,assert,check,out}=require('./proofsites.cjs')
const path=require('path'),fs=require('fs');
run(async b=>{
 for(let w of [1440,390]){
  let {p,snap,press,input,finish}=await checkPage(b,'tape',w,w<500?844:955,'#t=1598&lane=A','tune'+w);
  await p.waitForFunction(()=>window.SoundDesk);
  await snap('top');await press('#go');
  await p.waitForFunction(()=>SoundDesk.c.source?.currentTime>1598.1&&!SoundDesk.c.source.paused);
  await press('#sides [data-value=B]');await p.waitForFunction(()=>SoundDesk.c.source?.currentTime>1598.3&&!SoundDesk.c.source.paused);
  await press('#go');await press('#cycle');await wait(330);await press('#go');
  await press('#catalog [data-value=M]');await press('#scores [data-id=M05]');await press('#solo');
  await p.waitForFunction(()=>SoundDesk.one.currentTime>.05);await snap('song','#fx');
  await press('#catalog button:first-child');await press('#scores [data-id=F12]');await press('#alternatives button:nth-child(3)');await press('#solo');
  await p.waitForFunction(()=>SoundDesk.one.currentTime>.04);await snap('foley','#fx');
  await press('#atPoints button');await wait(350);await press('#go');await snap('place','#mix');
  const file=fs.readFileSync(path.join(out,'06_素材','拟音','F01_板外风.wav'));
  await p.locator('#upload').setInputFiles([1,3,7,11].map(v=>({name:'R'+('0'+v).slice(-2)+'take.wav',buffer:file,mimeType:'audio/wav'})));
  await p.waitForFunction(()=>Object.keys(SoundDesk.vocal.items).length===4);
  await press('#takes [data-key=R17]');await input('#start',3.55);await input('#alignment',.22);await press('#sample');
  await p.waitForFunction(()=>SoundDesk.vocal.fire?.id==='R17');
  await snap('voice','#studio');await press('#mixplay');await wait(2420);
  console.log('VOICE',await p.evaluate(()=>[SoundDesk.c.t,SoundDesk.vocal.fire?.id,SoundDesk.vocal.spans.R17]));
  await press('#reset');
  const [file1]=await Promise.all([p.waitForEvent('download'),press('#bundle')]);
  await file1.saveAs(path.join(check,'cuts'+w+'.zip'));await press('#clear');
  await finish()
 }
}).catch(e=>{console.error(e);process.exitCode=1})
