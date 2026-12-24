const {chromium}=require('playwright'),assert=require('assert');
(async()=>{let b=await chromium.launch({channel:'msedge',headless:true});try{
const p=await b.newPage({offline:true});let errors=[];p.on('pageerror',e=>errors.push(e));await p.goto(require('url').pathToFileURL(require('path').resolve('需求与证据检索.html')).href);
let idx=0;async function test(q,rx){await p.fill('#q',q);await p.click('#parse');await p.click('#go');let s=await p.innerText('#out');console.log(q,s);assert.match(s,rx);
if(/条组内观测|无可用结果/.test(s)){
const wait=p.waitForEvent('download');await p.click('#save');await (await wait).saveAs('cases/q'+(++idx)+'.json')
}}
await test('吉林4045 拉伸强度不低于18MPa',/^3 条/);
await test('中间接头 4725P 30℃ 导热率',/^4 条/);
await test('门尼 ML(1+4)125℃ 不超过 45，必须非充油',/^8 条/);
await test('3722P 门尼 ML(1+4)125℃≤19',/冲突/);
assert.equal(await p.locator('#records a').count(),2);
await test('矿缆拉伸强度不低于9000 kPa',/^4 条/);
await test('门尼不超过45',/补齐/);
await test('门尼 ML(1+4)125℃至少50不超过30',/冲突/);
await test('矿缆拉伸≥100 MPa',/无可用/);
await test('必须非充油',/^16 条/);
await test('明确充油，只要充油',/^4 条/);
await test('直流终端，优先耐热老化',/^12 条/);
assert.match(await p.innerText('#note'),/介质/);
await test('直流附件界面 击穿电压增量',/^1 条/);
await test('3760P 热氧老化研究 接触角',/^12 条/);
await test('门尼小于45',/严格|边界/);
await test('拉伸强度≥9 MPa，门尼不超过50',/多个指标/);
await test('3722P 门尼 ML(1+4) 125℃ ≤19',/冲突/);
for(let b of await p.locator('#counts button').all()){await b.click();assert(await p.locator('#records a').count()>0)}
assert.deepEqual(errors,[]);
}finally{await b.close()}})()
