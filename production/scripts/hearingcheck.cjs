const {chromium}=require('playwright'),{pathToFileURL}=require('url'),assert=require('node:assert'),path=require('path'),fs=require('fs');
const root=path.resolve(__dirname,'../..');
function tone(name,n=.48,amp=3900){
 const rate=24000,num=Math.round(n*rate),f=Buffer.alloc(44+num*2);
 f.write('RIFF');f.writeUInt32LE(f.length-8,4);f.write('WAVEfmt ',8);
 f.writeUInt32LE(16,16);f.writeUInt16LE(1,20);f.writeUInt16LE(1,22);f.writeUInt32LE(rate,24);f.writeUInt32LE(rate*2,28);
 f.writeUInt16LE(2,32);f.writeUInt16LE(16,34);f.write('data',36);f.writeUInt32LE(num*2,40);
 for(let i=0;i<num;i++)f.writeInt16LE(Math.round(Math.sin(2*Math.PI*390*i/rate)*amp),44+i*2);
 return {name:name+'.wav',buffer:f,mimeType:'audio/wav'}
}
;(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking']});
 try{
 const p=await b.newPage({offline:true,acceptDownloads:true,viewport:{width:1460,height:920}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.join(root,'deliverables/02_时间轴/分线听排.html')).href+'#1779/A/7');
 const click=id=>p.locator(id).click({timeout:3600});
 const snap=n=>p.screenshot({path:path.join(root,'.build/hearing-'+n+'.png')});
 const current=()=>p.evaluate(()=>[path,t,line?.id||'-',head?.id||'-',track.code]);
 assert.deepEqual(await current(),['A',1779,'F-2939-X','F-2939-X','A']);await snap('desktop');
 assert.equal(await p.locator('#queue button').count(),154);
 await p.evaluate(()=>seek(1780.25));assert.equal((await current())[2],'-');
 await click('#b');assert.deepEqual(await current(),['B',1780.25,'F-2939','F-2939','B']);
 assert.equal(await p.locator('#queue button').count(),159);
 await p.evaluate(()=>seek(2037));assert.equal((await current())[2],'V-3357');
 await click('#a');assert.equal((await current())[2],'-');
 await p.evaluate(()=>seek(1784));await click('#b');assert.equal((await current())[2],'P-2944');
 const proof=await p.evaluate(()=>{
    let locs=[];
    for(const k of ['A','B']){
     path=k;course();
     for(let t=0;t<4200;t+=.25){
       if(sheet.filter(q=>q.from_s<=t&&t<q.to_s).length!==1)throw Error('bed '+t);
       if(cast.filter(q=>q.a<=t&&t<q.b).length>1)throw Error('line '+t);
     }
     locs.push(cast.filter(q=>q.via==='对讲').length)
    }return locs
 });
 assert.deepEqual(proof,[3,4]);
 await click('#load summary');
 const files=[tone('VO01'),tone('P-0046-N7'),tone('P-0046-N5'),tone('F-2939-X',.86),tone('F-2939',.44),tone('VO02',7.1),tone('VO03',.4,0),tone('missing')];
 await p.locator('#imports').setInputFiles(files);
 await p.waitForFunction(()=>!loading&&clips.size===5,null,{timeout:6500});
 assert.equal(await p.evaluate(()=>bad.size),3);
 await p.evaluate(()=>seek(46));assert.equal(await p.evaluate(()=>fileFor(line)),'P-0046-N7');
 assert((await p.locator('#voice').textContent()).includes('七个'));
 await p.locator('#group').selectOption('4');assert((await p.locator('#voice').textContent()).includes('四个'));assert(await p.locator('#export').isDisabled());
 await p.locator('#group').selectOption('5');assert(!await p.locator('#export').isDisabled());
 await click('#export');await p.waitForFunction(()=>solo.readyState>1&&solo.duration>.3);
 await click('#hideText');assert(!(await p.locator('#queue').innerText()).includes('莉达'));
 await click('#hideText');
 const event=p.waitForEvent('download');await click('#report');
 const item=await event;const csv=fs.readFileSync(await item.path(),'utf8');
 assert.equal(csv.trim().split(/\r?\n/).length,182);assert(csv.includes('P-0046-N4'));
 await click('#clear');assert.equal(await p.evaluate(()=>clips.size),0);
 await click('#load summary');
 await p.evaluate(()=>seek(2129.7));await click('#play');await p.waitForFunction(()=>t>2130.3);await click('#play');assert.equal((await current())[4],'R5');
 await p.evaluate(()=>seek(1780.5));await p.locator('#who').selectOption('F');
 for(let w of [1140,920,820,680,460,393,360,320]){
    await p.setViewportSize({width:w,height:880});
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),w);
    if(w===393)await snap('mobile')
 }
 assert(!errors.length,errors.join(' '));console.log('Timed beds, 313 audible events, 7 cross-room cues, file import, QC export, group variants and mobile layouts OK')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
