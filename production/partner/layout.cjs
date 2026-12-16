/* Projection framing in the temporary browser, never written into the offline show files. */
const {until,check}=require('./stage.cjs');
const styles={
 home: '.keyart{max-width:696px!important;gap:46px!important}.keyart figcaption{margin-top:10px!important} .keyart figcaption b{font-size:17px!important} #posters .head{margin-bottom:20px} .shots{grid-template-columns:repeat(8,minmax(0,1fr))!important;gap:10px!important;margin-top:17px}.shots button{gap:7px;font-size:12px}.shots button .line{font-size:13px;gap:5px}.shots button .line time{font-size:10px} #music button.playing{background:#28463e!important;color:#9af5d6!important} .shots button img{width:100%} #library #tapes{row-gap:10px} #library .head{margin-bottom:16px;} .flag{font-size:13px!important} .shots button[aria-pressed=true] img{outline-width:3px!important}',
 desk:'main{padding-top:16px} .desk{height:474px;grid-template-rows:100%} .right,.left,#cards,.card{min-height:0} #plan{max-height:397px} #signal{min-height:94px} #work{height:55px} .card{padding:12px 16px}.card .word{font-size:18px;line-height:1.35}.card .word.passive{font-size:14px} .card .out{line-height:1.42} #cards .guest{margin-block:4px} #signal>div{margin-block:2px} .rail,#ledger{display:none} body.takeRail .desk{display:none}body.takeRail .rail{display:block;margin-top:30px}body.takeRail #work{border-top:1px solid var(--rule)}body.takeRail #strip{height:352px}body.takeRail #seek{margin-top:15px} .rail>details{display:none}',
 eye:'body{overflow:hidden}',
 script:'body{margin:0} header{padding:17px 24px 14px} header h1{font-size:31px;margin:5px 0} header p,header .description{display:none} #view{height:65vh!important} #live{font-size:16px}',
 plan:'main{padding-top:10px!important} header{padding-bottom:7px!important;margin-bottom:8px!important} #plan{max-height:60.7vh} .deck{padding-top:5px} #legend{padding-top:6px;padding-bottom:6px}body{overflow:hidden}.box{padding:12px 16px} .top{padding:9px 16px}',
 set:'body{overflow:hidden}',
 mech:'body{overflow:hidden}header{padding-block:7px}nav button{padding:7px 8px}article{height:490px;flex:none}#stage{min-height:0;height:100%}aside{padding:12px 22px}aside h2{font-size:22px;margin:3px 0 6px}aside #caption{margin:5px 0;font-size:14px;line-height:1.5}#values{padding:9px 0;margin:8px 0}#clip{width:100%;height:166px;object-fit:contain}#state{font-size:12px;line-height:1.45}section.transport{padding:10px 28px 9px}#graph{height:68px}footer{display:none}'
};
async function project(p,k){
 await p.addStyleTag({content:styles[k]});await until(p);
 if(k==='mech'||k==='set')await p.evaluate(()=>{draw(true)});
 if(k==='script')await p.evaluate(()=>{move(2070);window.scrollTo(0,0)});
 await until(p);
}
async function main(){
 const {tmp,pages,withChrome,open,probe,coords}=require('./stage.cjs'),fs=require('node:fs'),path=require('node:path');
 const keys=process.argv.slice(2);await withChrome(async b=>{
  for(const k of (keys.length?keys:Object.keys(styles))){
   const p=await open(b,k,{eye:'#1583/7/A1',desk:'#1775/7',script:'#Q3430A',plan:'#2070/7',mech:'#T1'}[k]||'');
   await project(p,k);
   const snap=async key=>{let data=await coords(p,['header','nav a','.hero a','header .brand','#play','#speed','#sound','#track','#ruler','#strip','#view','#go','#goEye','#feature','#jump','#size','#plan','#steps','#zoom','.desk','#cards','#work','.rail','#seek','#range','#clip','#camera','#model','#graph','article','#rate','#scrub','#time','#top','#posters','#story','#experiences','#space','#machines','#library','#index','#zones button','.shots button','#compare','#litImage','#darkImage','#swipe','#castlist','#blocking','#moment','#machineEntries a','#music button','#amusic','.smallnav a','a[href*="三维图鉴"]','a[href*="全程人员调度"]','#detail','[data-id="G6"]']);
    fs.writeFileSync(path.join(tmp,'probe',key+'.json'),JSON.stringify(Object.fromEntries(Object.entries(data).filter(([_,v])=>v.length))));await probe(p,key)
   };
   await snap('edit-'+k);
   if(k==='home'){
    for(const [i,offset] of [['posters',10],['experiences',4],['library',4],['castlist',361],['story',4]]){
     await p.evaluate(([i,offset])=>window.scrollTo(0,document.getElementById(i).getBoundingClientRect().y+scrollY-offset),[i,offset]);await snap('edit-'+i)
    }
   }
   if(k==='desk'){
    const result=await p.evaluate(()=>{
     let min=1000,res=null,extent=[];
     for(let i=0;i<456;i++){
      t=i<120?1775+i/24:i<180?1780+(i-120)*2.5:i<240?2860+(i-180)*2.5:i<288?355+(i-240)*2.5:i<360?1391+(i-288)*2.5:1571+(i-360)/24;update(true);
      let floor=$('signal').getBoundingClientRect().top;
      for(let q of document.querySelectorAll('#cards .card .nextline')){
        let z=floor-q.getBoundingClientRect().bottom;if(z<min){min=z;res=[i,t,q.textContent]}
      }
      extent.push($('work').getBoundingClientRect().bottom)
     }
     return [min,res,Math.min(...extent),Math.max(...extent)]
    });
    console.log(k,'gap',JSON.stringify(result));await p.evaluate(()=>{document.body.classList.add('takeRail');$('zoom').value='60';span=60;$('sound').value='A';seek(1576)});await snap('edit-rail')
   }
   console.log('framed',k);await p.close()
  }
 });
}
module.exports={project};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1});
