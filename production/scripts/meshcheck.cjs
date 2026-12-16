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
  await p.goto(pathToFileURL(path.join(dir,'04_Blender/三维图鉴.html')).toString());
  await p.waitForSelector('[data-ready]',{timeout:8000});
  const snap=async nm=>{await p.waitForTimeout(320);await p.screenshot({path:path.join(ROOT,'.build/'+nm+'.png')})};
  await snap('mesh-main');
  const status=await p.locator('#stage').getAttribute('data-ready');
  console.log(status);verify(status==='mesh','fallback');
  const click=k=>p.locator(k).click({timeout:5000});
  verify(await p.locator('.row').count()===83,'count');
  await click('[data-id=M1]');await click('#skeleton');await snap('mesh-rig');
  await click('#spot');await p.locator('#slice').fill('1.3');await click('#ortho');await snap('mesh-slice');
  await click('#assembly');await click('#ortho');await p.waitForTimeout(250);
  const go=await p.evaluate(()=>{const f=frame();const [x,y]=mul(f.cam.m,[7.4,9,.93]);return [Math.round((x+1)*can.clientWidth*.5),Math.round((1-y)*can.clientHeight*.5)]});
  await p.locator('#model').click({position:{x:go[0],y:go[1]}});
  console.log('Picked',await p.evaluate(()=>sel));
  verify((await p.evaluate(()=>sel))==='T2B','pick seat');
  await p.locator('#room').selectOption('R3');
  await p.locator('#q').fill('监视器');verify(await p.locator('.row').count()===1,'search');
  await click('[data-id=P14]');await snap('mesh-prop');
  await p.locator('#room').selectOption('');await p.locator('#q').fill('');
  await p.setViewportSize({width:390,height:860});await click('[data-id=H10]');await snap('mesh-mobile');
  verify(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'mobile');
  await p.setViewportSize({width:1016,height:740});
  if(process.argv.includes('all')){
    for(let n of await p.evaluate(()=>ids)){
      await p.evaluate(v=>choose(v),n);
      await p.waitForSelector('[data-view="'+n+'"]',{timeout:5500});
      const ok=await p.evaluate(()=>{
        let img=document.createElement('canvas');img.width=100;img.height=100;let ctx=img.getContext('2d');ctx.drawImage(can,0,0,100,100);
        let d=ctx.getImageData(0,0,100,100).data,pixels=0;
        for(let i=3;i<d.length;i+=4)if(d[i]>0)pixels++;
        return pixels>10&&gl.getError()===0;
      });
      verify(ok,'empty object '+n);
    }
  }
  verify(!err.length,'runtime');console.log('Mesh OK');
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
