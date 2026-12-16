const {chromium}=require('playwright');
const path=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert');
const root=path.join(__dirname,'../..');
(async()=>{
 const app=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--no-first-run']});
 try{
   const page=await app.newPage({offline:true,viewport:{width:1536,height:1000}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   const snap=async n=>{await page.locator('#view').evaluate(p=>p.decode());await page.screenshot({path:path.join(root,'.build/sight-'+n+'.png')})}
   await page.goto(pathToFileURL(path.join(root,'deliverables/03_CAD/排位与遮挡.html')).toString()+'#08H-7-1-6');
   assert(!errors.length,errors);await snap('desk');
   assert((await page.locator('.metric .num').first().innerText()).includes('7'));
   const q=s=>page.locator(s).click({timeout:4000});
   await q('[data-i="2"]');await q('[data-n="4"]');assert.equal(await page.locator('#map button').count(),2);
   await q('[data-i="3"]');await q('[data-n="7"]');await q('#map [data-k="1"]');
   if(await page.locator('#pan').isVisible())await q('#pan');
   await snap('pan');
   for(const w of [320,393,742,1000,1240,1650]){
     await page.setViewportSize({width:w,height:940});
     const report=await page.evaluate(()=>{
       let clips=[],over=[],views=0;
       for(team of [4,5,6,7])for(low of [1,0])for(idx=0;idx<test.length;idx++){
         let r=test[idx];show();const map=document.querySelector('#map');
         const bb=[...map.querySelectorAll('button')].map(e=>e.getBoundingClientRect());
         for(let i=0;i<bb.length;i++)for(let j=0;j<i;j++){
            const b=bb[i],a=bb[j];if(Math.hypot(a.x-b.x,a.y-b.y)<b.width+3)over.push([idx,team,i,j])
         }
         if(document.documentElement.scrollWidth>window.innerWidth)clips.push([r.id,document.documentElement.scrollWidth])
         views+=r.eyes.filter(i=>i.team===team&&i.h===low).length
       }
       idx=8;low=1;team=7;who=7;turn=false;show();
       return {clips,over,views}
     });
     if(w===393)await snap('phone');
     console.log(w,JSON.stringify(report));assert.equal(report.views,396);assert(!report.clips.length&&!report.over.length)
   }
   const decoded=await page.evaluate(async()=>{let n=0;for(const r of test)for(let e of r.eyes)for(const src of [e.image,e.other])if(src){
      let i=new Image();i.src='data:image/webp;base64,'+src;await i.decode();if(i.naturalWidth!==1216)throw Error('mesh view decode failed');n++}
      return n;
    });
   console.log(decoded,'pictures decoded');assert(!errors.length,errors.join(' '));
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
