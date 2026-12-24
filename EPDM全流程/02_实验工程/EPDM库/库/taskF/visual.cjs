const {chromium}=require('playwright'),assert=require('assert/strict'),url=require('url');
(async()=>{
let b=await chromium.launch({channel:'msedge',headless:true});
try{
 const p=await b.newPage({offline:true,viewport:{width:1140,height:980}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));await p.goto(url.pathToFileURL(process.cwd()+'/F1研究看板.html').href);
 assert.match(await p.innerText('#gain'),/176/);
 await p.screenshot({path:'F1概览.png'});
 for(let s of ['M','C','P','all'])for(let m of ['10%','30%','50%','70%','低值偏缺','整维','整来源'])for(let k of ['0','1','2','3']){
   await p.selectOption('#scene',s);await p.selectOption('#mode',m);await p.selectOption('#budget',k);
   assert.equal(await p.locator('#dynamic tr').count(),6);
   assert(!/NaN|undefined/.test(await p.innerText('#dynamic')))
 }
 await p.selectOption('#example','105');assert.match(await p.innerText('#sentence'),/GPT/);
 await p.setViewportSize({width:390,height:800});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=390));assert.deepEqual(errors,[]);console.log('PASS 112 views')
}finally{await b.close()}
})()
