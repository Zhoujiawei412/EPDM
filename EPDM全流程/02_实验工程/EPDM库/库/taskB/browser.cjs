const {chromium}=require('playwright'),assert=require('node:assert'),cp=require('child_process');
(async()=>{
for(const k of ['EPDM_API_KEY','OPENAI_API_KEY'])delete process.env[k];
const proc=cp.spawn(process.argv[2],['service.py'],{windowsHide:true});
let b;
try{
await new Promise((ok,bad)=>{proc.stdout.once('data',ok);proc.once('exit',bad)});
b=await chromium.launch({channel:'msedge',headless:true});let p=await b.newPage();let errors=[];p.on('pageerror',e=>errors.push(e));p.setDefaultTimeout(3500);
await p.goto('http://127.0.0.1:8786/');
await p.waitForSelector('#rules article');await p.click('#go');await p.waitForSelector('#names, #out article');
assert.match(await p.innerText('#out'),/2032PM/);
let download=p.waitForEvent('download');await p.click('#save');await (await download).saveAs('示例查询.json');
await p.check('#online');await p.fill('#text','门尼不超过45');await p.click('#parse');await p.waitForSelector('#rules article');assert.match(await p.innerText('#status'),/本地/);
await p.click('#go');await p.waitForSelector('#warn:not(:empty)');assert.match(await p.innerText('#warn'),/补齐/);
await p.fill('[data-field=temp]','125');await p.selectOption('[data-field=ml]','1+4');await p.click('#go');await p.waitForSelector('#out article');assert.match(await p.innerText('#out'),/19 个/);
await p.goto('http://127.0.0.1:8786/report');assert.equal(await p.locator('#heat tr').count(),13);await p.selectOption('#set',{index:0});assert.match(await p.innerText('#slice'),/20\/20/);
await p.setViewportSize({width:390,height:850});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=390));
await p.goto('http://127.0.0.1:8786/');
await p.waitForSelector('#rules article');
await p.fill('#text','采煤机用的，抗张不能低于9兆帕。还有一条，体积电阻率也得至少达到10^14 Ω·m');
await p.click('summary');await p.click('#prompt');await p.waitForFunction(()=>document.querySelector('#promptText').value.includes('采煤机'));
await p.fill('#draft',require('fs').readFileSync('GPT示例.json','utf8').replace(/^\uFEFF/,''));
await p.click('#import');await p.waitForSelector('#rules article');await p.click('#go');await p.waitForSelector('#out article');assert.match(await p.innerText('#out'),/2032PM/);
assert.equal(await p.locator('#out details').first().locator('tr').count(),50);
await p.goto('http://127.0.0.1:8786/b3');
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=390));
await p.setViewportSize({width:1080,height:820});await p.screenshot({path:'B3预览.png'});
assert.deepEqual(errors,[]);console.log('browser PASS')
}finally{if(b)await b.close();proc.kill()}
})()
