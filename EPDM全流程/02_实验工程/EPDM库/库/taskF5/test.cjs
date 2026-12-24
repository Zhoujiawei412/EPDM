const {chromium}=require('playwright'),assert=require('assert/strict'),url=require('url'),fs=require('fs'),cp=require('child_process')
const qs=require('../taskF4/逐题.json'),file='F5智能选型.html',errors=[]
;(async()=>{
let env={...process.env};delete env.OPENAI_API_KEY;delete env.EPDM_API_KEY
let proc=cp.spawn(process.argv[2],['-m','epdm.manager','--port','0'],{cwd:'..',env,windowsHide:true}),browser
proc.stderr.on('data',()=>{})
try{
let host=await new Promise((ok,no)=>{proc.stdout.once('data',s=>ok(String(s).match(/http:\/\/127\.0\.0\.1:\d+/)[0]));proc.once('exit',no)})
browser=await chromium.launch({channel:'msedge',headless:true})
let p=await browser.newPage({offline:true}),on=await browser.newPage()
for(let x of [p,on]){x.setDefaultTimeout(4500);x.on('pageerror',e=>errors.push(e.message))}
await on.goto(host+'/manage');await on.locator('[href="/f5"]').click();await on.waitForSelector('#joint tr')
assert.deepEqual(await (await on.request.get(host+'/download/f5')).body(),fs.readFileSync(file))
await on.evaluate(()=>tab(2));await on.fill('#text','采煤机拉伸强度至少 9 MPa');await on.click('#parse');await on.waitForSelector('#left button')
await on.click('#left button');await on.check('#checked');await on.click('#run')
assert(await on.evaluate(()=>!!result));console.log('本地联调通过')
let bench=[]
for(let q of require('../taskE/分组需求与参考答案.json').filter(x=>x.split=='测试')){
 for(let [i,t] of q.texts.entries()){
    await on.fill('#text',t);await on.click('#parse');await on.waitForFunction(()=>!document.getElementById('info').textContent.includes('正在解析'))
    let v=await on.evaluate(()=>{let button=document.querySelector('#left button');if(button&&!button.disabled)button.click();$('checked').checked=true;$('run').click()
    return {state:lock||$('out').textContent.slice(0,50),card:result?.card??null,grades:result?.grades??null}})
    bench.push({id:q.code,style:i,question:t,...v,expected:q.truth.满足.slice().sort()})
 }
}
fs.writeFileSync('本机回归.json',JSON.stringify(bench,null,1))
console.log('本机 24 句',bench.filter(x=>JSON.stringify(x.grades)==JSON.stringify(x.expected)).length)
await p.goto(url.pathToFileURL(process.cwd()+'/'+file).href)
let log=await p.evaluate(()=>{
let checks=[]
function test(label,b){if(!b)throw Error(label);checks.push(label)}
function fill(id,v){$(id).value=v;$(id).dispatchEvent(new Event('input'))}
for(let [t,n] of [[30,5],[50,1],[70,0]]){fill('temp',t);test('接头 '+t,$('jointMsg').innerText.includes(n+' / 7'))}
fill('temp',40);test('未知温度暂缓',!$('joint').rows.length);fill('temp',50);fill('lam',0.25);test('不混入终端数据',$('jointMsg').innerText.includes('0 / 7'))
fill('lam',0.17);$('more').click();test('附加要求待核',$('joint').innerText.includes('暂缓'));$('more').click()
tab(1);for(let i=0;i<3;i++){fill('ratio',i);test('终端 '+i,$('term').rows.length==4)}
fill('tt',70);test('错误工况',!$('term').rows.length);fill('tt',50);$('geom').click();test('几何不符',!$('term').rows.length);$('geom').click()
tab(2)
function choose(id){$('pick').value=id;loadCase()}
function attempt(){if($('run').disabled)return; $('checked').checked=true;$('run').click()}
choose('J31');$('run').click();test('未确认无输出',!result);attempt();test('闭区间',result?.grades.length==3)
document.querySelector('#entries input').value='12';document.querySelector('#entries input').dispatchEvent(new Event('input'));test('清空旧结果',!result&&!$('checked').checked&&!$('out').textContent)
attempt();test('冲突拦截',!result)
choose('J11');document.querySelector('#right button').click();attempt();test('纠正上下限',result?.card.rules[1].op=='<=')
document.querySelector('#entries button').click();test('删除失效',!result&&state.length==1)
$('add').click();test('添加条件',state.length==2)
choose('J16');document.querySelector('#left button').click();attempt();test('GPa 转换',result?.card.rules[0].value=='9')
for(let id of ['J10','J28','J37','J15']){choose(id);attempt();test(id+' 追问',!result&&$('run').disabled)}
choose('J33');$('transfer').click();test('严格大于不改写为闭下限',val('temp')=='50'&&!val('field')&&!$('joint').rows.length)
tab(2);choose('J34');$('transfer').click();test('终端缺几何暂缓',!$('term').rows.length);tab(2)
fill('text','直流中间接头 50 ℃ 击穿场强至少 100 kV/mm，导热率不低于 0.17 W/(m·K)');$('transfer').click()
test('专项原句待确认',val('field')=='100'&&val('lam')=='0.17'&&$('more').checked)
$('more').click();test('专项核实后复算',$('jointMsg').innerText.includes('1 / 7'));tab(2)
let runs=[]
for(let x of Q){
 choose(x.id);attempt();let auto=result?.grades??null
 choose(x.id);if(x.model)document.querySelector('#right button').click();attempt()
 runs.push({id:x.id,auto,grades:result?.grades??null,card:result?.card??null,blocked:lock||$('out').textContent.slice(0,60)})
}
choose('J31');attempt();test('证据展示',$('out').querySelectorAll('.evidence p').length>0)
return {checks,runs}})
let dl=p.waitForEvent('download');await p.click('#save');let path=await(await dl).path();assert.equal(JSON.parse(fs.readFileSync(path)).grades.length,3)
await p.setViewportSize({width:390,height:850});await p.evaluate(()=>{for(let i=0;i<3;i++){tab(i);if(document.documentElement.scrollWidth>390)throw Error('mobile '+i)}})
assert.deepEqual(errors,[]);assert.equal(log.runs.length,96)
log.browser=browser.version();log.checks.push('本机入口','解析执行','下载同版','结果导出','窄屏三页','无脚本异常')
fs.writeFileSync('浏览器回归.json',JSON.stringify(log,null,1));console.log('PASS',log.checks.length,log.runs.length)
}finally{if(browser)await browser.close();proc.kill()}
})()



