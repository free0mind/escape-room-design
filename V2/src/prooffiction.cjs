const {run,wait,assert,check,out}=require('./proofsites.cjs'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const pub=path.join(out,'01_剧本'),text=fs.readFileSync(path.join(pub,'十二号站_玩家视角完整剧情.md'),'utf8').split('\n').filter(l=>l.trim().length>0&&!l.startsWith('#')).map(v=>v.trim());
const url=pathToFileURL(path.join(pub,'玩家故事.html')).toString();
run(async b=>{
 for(let [width,height] of [[1450,940],[390,841],[1024,662],[320,647],[1890,1212]]){
  let p=await b.newPage({offline:true,viewport:{width,height},reducedMotion:'reduce'}),err=[],net=[];
  p.on('pageerror',e=>err.push(String(e)));
  p.on('request',q=>{if(q.url()!==url&&!q.url().startsWith('data:')&&!q.url().startsWith(url+'#'))net.push(q.url().slice(0,80))});
  p.setDefaultTimeout(8000);
  await p.goto(url);await wait(220);
  const cmd=sel=>p.locator(sel).first().click();
  const inspect=async(tag,idx,route='ab')=>{
    await wait(112);
    const [size,active,k,bad,mode,seen]=await p.evaluate(()=>[document.documentElement.scrollWidth,document.querySelector('[aria-current]')?.dataset.page,document.querySelector('#pageTo').value,[...document.images].filter(a=>!a.complete||!a.naturalWidth).length,document.documentElement.dataset.mode,[...document.querySelectorAll('p')].filter(p=>p.offsetHeight>0).length]);
    if(size>width+1||idx!=active||idx!=k||bad||route!==mode)console.log(width,tag,size,active,k,bad,mode,seen);
    assert(size<=width+1&&idx==active&&idx==k&&!bad&&route===mode);
    assert.equal(seen,({a:66,b:65,ab:76})[route]);
    if([390,1450,1024].includes(width)&&tag)await p.screenshot({path:path.join(check,'fic'+width+'_'+tag+'.jpg'),type:'jpeg',quality:88})
  };
  await inspect('start',1);assert.deepEqual(await p.locator('p').allTextContents(),text);
  if(width>900)await cmd('nav [data-page="4"]');else await p.selectOption('#pageTo','4');
  await inspect('split',4);
  await cmd('[data-go="a"]');await inspect('a',4,'a');
  await cmd('#other');await inspect('',4,'b');
  await p.reload({waitUntil:'load'});await inspect('b',4,'b');await cmd('.nightkey');
  await cmd('.switch a');await inspect('night',5,'b');
  if(width>900)await cmd('nav [data-page="9"]');else await p.selectOption('#pageTo','9');
  await inspect('',9,'b');await cmd('#lg');await cmd('#lg');await inspect('',9,'b');
  await cmd('#rewatch');await inspect('again',4);await cmd('footer a');await inspect('',1);
  await p.close();console.log('STORY',width,text.length,err,net);assert.deepEqual(err,[]);assert.deepEqual(net,[])
 }
}).catch(e=>{console.error(e);process.exitCode=1})
