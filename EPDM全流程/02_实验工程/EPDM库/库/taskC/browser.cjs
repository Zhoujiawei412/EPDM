const {chromium}=require('playwright'),{pathToFileURL}=require('url'),assert=require('assert/strict'),fs=require('fs');
(async()=>{
 let b=await chromium.launch({channel:'msedge',headless:true});
 try{
 let p=await b.newPage({viewport:{width:1160,height:900},offline:true}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(3500);
 await p.goto(pathToFileURL(process.cwd()+'/任务C选型与审阅.html').href);
 assert.deepEqual(errors,[]);
 await p.screenshot({path:'C1概览.png'});
 let results=JSON.parse(fs.readFileSync('C1实验与复算.json','utf8')).cases;
 for(let i=0;i<results.length;i++){
   await p.selectOption('#case',{index:i});
   assert.deepEqual(await p.evaluate(()=>JSON.parse(JSON.stringify(res))),results[i]);
 }
 await p.selectOption('#case',{index:0});
 await p.locator('#results').scrollIntoViewIfNeeded();
 await p.evaluate(()=>document.querySelector('#results').scrollIntoView());
 await p.screenshot({path:'C1排序.png'});
 await p.selectOption('#method','ideal');await p.click('#apply');
 assert.match(await p.innerText('#out tr:nth-child(3)'),/X-3012P/);
 await p.click('#flip');await p.fill('#bounds input:first-of-type >> nth=0','999');await p.click('#apply');
 assert.equal(await p.locator('#out .bad').count(),9);
 let down=p.waitForEvent('download');await p.click('#save');
 let doc=JSON.parse(fs.readFileSync(await (await down).path(),'utf8'));
 assert.equal(doc.history.at(-1).opts.bounds[0],999);
 assert(doc.history.at(-1).changes.length>0);
 await p.setViewportSize({width:390,height:820});
 for(let i of [0,2,10,12]){
 await p.selectOption('#case',{index:i});
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=390),'mobile '+i);
 }
 assert.deepEqual(errors,[]);console.log('Edge offline 14/14 + export + mobile PASS')
 }finally{await b.close()}
})()
