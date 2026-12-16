const path=require('path'),fs=require('fs');
const {pathToFileURL}=require('url');
const {chromium}=require('playwright');
const ROOT=path.resolve(__dirname,'../..'),dir=path.join(ROOT,'deliverables');
function verify(x,n){if(!x)throw new Error(n)}
async function main(){
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run','--enable-unsafe-swiftshader']});
 try{
  const p=await b.newPage({viewport:{width:1500,height:980},offline:true}),err=[];
  p.on('pageerror',e=>{console.log('Error',String(e));err.push(e.message)});
  p.on('console',e=>{if(e.type()==='warning'||e.type()==='error')console.log(e.text().slice(0,340))});
  await p.goto(pathToFileURL(path.join(dir,'05_机电/机关运动剖视.html')).toString());
  await p.waitForSelector('[data-ready=mesh]',{timeout:8000});
  const snap=async nm=>{await p.waitForTimeout(260);await p.screenshot({path:path.join(ROOT,'.build/mach-'+nm+'.png')})};
  const click=sel=>p.locator(sel).click({timeout:3500});
  for(const q of ['T1','T2','G1','G3','G6']){
    await click('[data-id='+q+']');await snap(q);
    if(process.argv.includes('final')||['T1','G1'].includes(q)){
      await p.waitForFunction(()=>clip.readyState>=2);
      const t0=await p.evaluate(()=>[tick,clip.currentTime]);verify(Math.abs(t0[0]/24-t0[1])<.085,'video position '+q+' '+t0[0]/24+' '+t0[1]);
    }
    await click('#detail');await snap(q+'Detail');
    const data=await p.evaluate(()=>{
      const now=tick,mask=objects().length;
      let c=document.createElement('canvas');c.width=120;c.height=120;let ctx=c.getContext('2d');ctx.drawImage(can,0,0,120,120);let a=ctx.getImageData(0,0,120,120).data;
      let px=0;for(let x=3;x<a.length;x+=4)if(a[x]>0)px++;
      return [now,mask,px,gl.getError(),document.documentElement.scrollWidth]
    });
    console.log(q,...data);verify(data[1]>1&&data[2]>150&&data[3]===0&&data[4]<=1500,'render '+q);
  }
  await p.evaluate(()=>jump(0));await click('#forth');verify(await p.evaluate(()=>tick===1),'one frame');
  await click('#back');verify(await p.evaluate(()=>tick===0),'back');
  await click('#play');await p.waitForTimeout(600);await click('#play');verify(await p.evaluate(()=>tick>8&&!playing),'playback');
  await p.evaluate(()=>jump(240));verify(await p.locator('#v2').textContent()==='770.0 mm','end value');
  await click('#wire');await click('#tags');await click('#iso');await click('#top');
  await p.setViewportSize({width:390,height:853});await snap('phone');verify(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile');
  verify(!err.length,'browser');console.log('Kinematic review OK')
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
