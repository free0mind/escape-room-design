/* Screen rolls for the six minute partner cut.
 * Each frame comes from the offline deliverable. The cursor and sound are edited
 * separately to keep seeking, scrolls and chapter changes on the 24 Hz grid. */
const {page,rect,point,edit,width,height,dpr,run,href,check,out,assert,wait,fs,path}=require('./partnerlayout.cjs');
const limit=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=t=>{let k=limit(t);return k*k*(3-2*k)},lerp=(a,b,t)=>a+(b-a)*t;
function along(f,a,func=ease){
 let k=a.findIndex(z=>z[0]>=f);
 if(k<0)return a.at(-1)[1];if(!k)return a[0][1];
 const[x,s]=a[k-1],[y,e]=a[k];
 return lerp(s,e,func((f-x)/(y-x)));
}
const trace=(f,rows)=>[along(f,rows.map(v=>[v[0],v[1]])),along(f,rows.map(v=>[v[0],v[2]]))];
const dispatch=async(p,s)=>p.evaluate(s=>{let b=document.querySelector(s);if(!b)throw Error(s);b.click()},s);
const loc=async(p,k,i=0)=>{let z=await p.locator(k).nth(i).boundingBox();assert(z,k);return[z.x+z.width/2,z.y+z.height/2]};
const go=async(p,y)=>p.evaluate(y=>scrollTo(0,y),Math.round(y));
const takes=process.argv.slice(2);
const proof=takes.includes('test');
const exists=n=>fs.existsSync(n)&&fs.statSync(n).size>7000;
const bins={open:192,desk:456,rail:120,eye:288,log:144,story:144,rooms:240,orbit:144,cast:264,machine:384,library:312,tree:68};
class Roll{
 constructor(p,k,clicks=[],probes=[]){
   this.p=p;this.k=k;this.n=bins[k];this.note=[];this.clicks=clicks;this.idx=0;
   this.steps=new Set([0,Math.floor(this.n/2),this.n-1,...probes,...clicks]);this.files=[];
   this.dir=path.join(edit,(proof?'proof-':'')+k);fs.mkdirSync(this.dir,{recursive:true});
   this.before=Date.now()
 }
 want(i){return !proof||this.steps.has(i)}
 async shot(f,pt=null,state={},hold=0){
    assert(f>=0&&f<this.n,this.k);
    if(!this.want(f))return;
    let pulse=this.clicks.map(z=>f-z).find(z=>z>=0&&z<13)??-1;
    let xy=pt?pt.map(x=>+(x*dpr).toFixed(2)):null,uid=String(f-hold).padStart(4,'0')+'.jpg';
    if(!this.files.length||this.files.at(-1)!==uid){
      let dst=path.join(this.dir,uid);
      if(proof||!exists(dst)||takes.includes('overwrite')){
        let data=await this.p.screenshot({type:'jpeg',quality:97,scale:'device',omitBackground:false,timeout:30000});
        fs.writeFileSync(dst+'.part',data);fs.renameSync(dst+'.part',dst);
      }
    }
    this.files.push(uid);
    this.note.push({f,xy,pulse,file:uid,...state});
    if(this.note.length%72===0)console.log(this.k,f,'/',this.n,((Date.now()-this.before)*.001).toFixed(1))
 }
 async close(){
    assert.equal(this.p.bad.length,0,this.p.bad);
    if(!proof){assert.equal(this.note.length,this.n);this.note.forEach(({f,file},i)=>{assert(i===f);assert(exists(path.join(this.dir,file)))})}
    fs.writeFileSync(path.join(this.dir,'frames.json'),JSON.stringify(this.note));
    console.log('ROLL',this.k,this.note.length,new Set(this.files).size,Math.round((Date.now()-this.before)/1000))
 }
}
const today=f=>f<120?2065+f/24:f<180?2070+2.5*(f-120):f<240?403+2.5*(f-180):f<288?1864+2.5*(f-240):f<360?1411+2.5*(f-288):1591+(f-360)/24;
const eyed=[[0,1600],[120,1605],[140,556.4],[156,556.4],[183,2472],[201,2472],[221,3079.2],[242,3079.2],[260,3553],[269,3553],[283,2070],[287,2070]];
async function clockframe(p,t,v=1,live=true,play=true){
 return p.evaluate(({t,v,live,play})=>{
   let a=Rehearsal,c=a.c;
   c.capture=true;c.run=play;c.t=t;c.speed=v;c.audible=live;
   a.render(true);
   if(c.lane!=='A')throw Error('lane');
   return {t:+t.toFixed(5),mode:a.read().mode,v,audio:live&&v===1&&play?c.lane:'',cue:a.prod.section(t,c.lane).id}
 },{t,v,live,play})
}
async function rehearse(b,keys){
 let p=await page(b,'play','#t=2065&lane=A&v=贯通');
 let parts=await Promise.all(['#start','#speeds [data-value="60"]','#speeds [data-value="1"]','#enableSound','#views [data-value="player"]'].map(sel=>loc(p,sel)));
 const [btn,fast,slow,hear,eye]=parts;
 const mark=await p.evaluate(()=>{
    let el=document.querySelector('#progress'),{x,y,width,height}=el.getBoundingClientRect();return[x,y,width,height,Rehearsal.tape.inset]
 });
 const at=t=>[mark[0]+mark[4]+(mark[2]-2*mark[4])*t/4200,mark[1]+mark[3]*.63];
 const sheetpos=(await rect(p,'#score|#log')),sy=sheetpos['#score'][1],ty=sheetpos['#log'][1];
 if(keys.includes('desk')){
   const m=new Roll(p,'desk',[0,120,180,240,288,327,360],[99,119,150,359,365,412]);
   const path=[[0,...btn],[22,...btn],[56,531,327],[79,618,384],[113,...fast],[130,...fast],[170,...at(403)],[183,...at(403)],[234,...at(1864)],[244,...at(1864)],[279,...at(1411)],[297,...at(1411)],[327,...hear],[332,...hear],[359,...slow],[360,...slow],[375,...slow],[414,1168,647],[429,1161,648],[455,876,697]];
   for(let f=0;f<m.n;f++)if(m.want(f)){
     const v=f>=120&&f<360?60:1,t=today(f);
     const state=await clockframe(p,t,v,f>=327);
     await m.shot(f,trace(f,path),state);
   }
   await m.close();
 }
 if(keys.includes('rail')){
   await dispatch(p,'#scales [data-value="30"]');const m=new Roll(p,'rail',[],[25,72,109]);await go(p,sy-127);
   const path=[[0,874,494],[29,827,456],[71,674,333],[101,412,282],[119,330,199]];
   for(let f=0;f<m.n;f++)if(m.want(f)){
     const t=1595+f/24;
     const meta=await clockframe(p,t);
     await m.shot(f,trace(f,path),meta)
   }
   await m.close();
 }
 if(keys.includes('eye')){
   const m=new Roll(p,'eye',[0,120,156,201,242,269],[31,99,119,140,183,221,260,283]);
   await go(p,0);await clockframe(p,1600);
   await dispatch(p,'#views [data-value="player"]');await p.waitForSelector('#camera.ready');
   await wait(460);
   const pre=[[0,...eye],[20,...eye],[62,959,545],[86,964,554],[113,...at(1605)],[119,...at(1605)]];
   let last=-1;
   for(let f=0;f<m.n;f++)if(m.want(f)){
     let t=along(f,eyed),drag=f>=120;
     if(!drag)t=1600+f/24;
     const seek=drag&&t!==last;
     const meta=await clockframe(p,t,1,true,!drag);
     if(seek){
       await p.evaluate(async()=>{let o=Rehearsal.optical;if(o.v?.seeking)await new Promise(r=>{o.v.addEventListener('seeked',r,{once:true});setTimeout(r,130)})});
     }
     assert(meta.mode==='player');let hold=0;
     if(!proof&&drag&&t===last){hold=f-(+m.note.at(-1).file.split('.')[0])}
     await m.shot(f,drag?at(t):trace(f,pre),meta,hold);
     last=t
   }
   await m.close();
 }
 if(keys.includes('log')){
   await go(p,ty-85);await clockframe(p,2070,1,false,false);
   await dispatch(p,'#tabs [data-value="paths"]');await dispatch(p,'#favorites [data-path="7"]');
   const pts=await Promise.all(['paths','scene','sides'].map(k=>loc(p,`#tabs [data-value="${k}"]`)));
   const pin=await loc(p,'#favorites [data-path="7"]');
   const m=new Roll(p,'log',[0,48,96]);
   for(let j=0;j<3;j++){
      if(j===1)await dispatch(p,'#tabs [data-value="scene"]');
      if(j===2){await dispatch(p,'#tabs [data-value="sides"]');await dispatch(p,'#sideRole [data-value="V"]');await dispatch(p,'#goCurrent')}
      await wait(135);let src=await p.evaluate(()=>({tab:Rehearsal.read().currentPanel,role:Rehearsal.read().person,t:Rehearsal.c.t,title:document.querySelector('#cueTitle').innerText}));
      let v=j?pts[j]:pin,send=pts[j+1]||[634,279];
      for(let i=0;i<48;i++)await m.shot(i+48*j,trace(i,[[0,...v],[21,...v],[47,...send]]),src,i)
   }
   await m.close();
 }
 await p.close()
}
module.exports={page,rect,point,edit,width,height,dpr,run,href,check,out,assert,wait,fs,path,limit,ease,lerp,along,trace,dispatch,loc,go,takes,proof,bins,Roll,today,eyed};
if(require.main===module)run(b=>rehearse(b,takes)).catch(e=>{console.error(e);process.exitCode=1});
