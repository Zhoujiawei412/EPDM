const {chromium}=require('playwright'),assert=require('assert');
(async()=>{const b=await chromium.launch({channel:'msedge',headless:true});try{
const p=await b.newPage({offline:true});let errs=[];p.on('pageerror',e=>errs.push(e));
await p.goto(require('url').pathToFileURL(require('path').resolve('任务A证据图谱.html')).href);
console.log(await p.locator('#heat').innerText());
assert.equal(await p.locator('#heat button').count(),35);
for(let i=0;i<35;i++)await p.locator('#heat button').nth(i).click();
for(const v of ['elongation','hardness','m100','strength']){await p.selectOption('#metric',v);assert.equal(await p.locator('.line').count(),13)}
assert.deepEqual(errs,[]);await p.locator('#heat button').nth(1).click();
await p.setViewportSize({width:390,height:844});assert(await p.evaluate(()=>document.body.scrollWidth<=390));
await p.setViewportSize({width:1150,height:860});await p.evaluate(()=>scrollTo(0,0));
await p.pdf({path:'任务A图表汇报.pdf',format:'A4',printBackground:true,margin:{top:'12mm',bottom:'10mm',left:'12mm',right:'12mm'}});
console.log('PASS')
}finally{await b.close()}})()
