const {chromium}=require('playwright'),assert=require('assert/strict'),url=require('url');
(async()=>{
 let b=await chromium.launch({channel:'msedge',headless:true});
 try{
 let p=await b.newPage({offline:true,viewport:{width:1140,height:980}});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(url.pathToFileURL(process.cwd()+'/E1可视化审阅.html').href);
 await p.screenshot({path:'E1概览.png'});
 for(let k=1;k<=9;k++){await p.selectOption('#choose',String(k));assert.equal(await p.locator('.rank:visible').getAttribute('data-k'),String(k))}
 await p.selectOption('#choose','3');
 await p.evaluate(()=>document.querySelectorAll('section')[1].scrollIntoView());
 await p.screenshot({path:'E1消融.png'});
 await p.setViewportSize({width:390,height:840});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=390));
 assert.deepEqual(errors,[]);console.log('Visual QA PASS')
 }finally{await b.close()}
})()
