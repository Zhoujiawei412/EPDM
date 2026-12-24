const {chromium}=require('playwright'),fs=require('fs'),cp=require('child_process'),assert=require('assert/strict'),{pathToFileURL}=require('url'),crypto=require('crypto');
const data=require('../taskD/D2快照.json'),engine=require('../taskD/engine.js'),file='../taskD/D2离线选型.html';
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const logs=[],checks=[];
function check(label,ok){assert(ok,label);checks.push(label)}
(async()=>{
let env={...process.env};delete env.OPENAI_API_KEY;delete env.EPDM_API_KEY;
const proc=cp.spawn(process.argv[2],['-m','epdm.manager','--port','0'],{cwd:'..',env,windowsHide:true});
proc.stderr.on('data',d=>console.log(String(d).slice(-300)));let b;
try{
 const url=await new Promise((ok,bad)=>{proc.stdout.once('data',s=>ok(String(s).match(/http:\/\/127\.0\.0\.1:\d+/)[0]));proc.once('exit',bad)});
 b=await chromium.launch({channel:'msedge',headless:true});
 const on=await b.newPage({viewport:{width:1200,height:920}}),off=await b.newPage({offline:true,viewport:{width:1200,height:920}});
 for(let p of [on,off]){p.setDefaultTimeout(4500);p.on('pageerror',e=>{console.log(e.message);logs.push(e.message)})}
 await on.goto(url+'/manage');await on.locator('[href="/selection"]').click();
 await off.goto(pathToFileURL(process.cwd()+'/'+file).href);
 check('页面初始化',!logs.length);
 check('独立下载字节一致',hash(await (await on.request.get(url+'/download/selection')).body())===hash(fs.readFileSync(file)));
 check('管理页拒绝跨站解析',(await on.request.post(url+'/api/selection/parse',{data:{text:'x'}})).status()===403);
 check('主表与A2口径',/176/.test(await off.innerText('#oldText'))&&/22.*154.*14/.test(await off.innerText('#oilKey')));
 check('同键零充油核对',Object.values(data.crosswalk).filter(v=>v==='明确零充油').length===14&&Object.values(data.crosswalk).filter(v=>v.includes('暂缓')).length===5&&Object.values(data.crosswalk).filter(v=>v.includes('别名')).length===3);
 check('离线不显示外发按钮',!(await off.isVisible('#network')));
 await on.screenshot({path:'D2在线.png'});await off.screenshot({path:'D2离线.png'});
 const values=p=>p.evaluate(()=>JSON.parse(JSON.stringify(res)));
 const stats=[];
 for(let i=0;i<data.cases.length;i++){
  let c=data.cases[i];
  for(let p of [on,off])await p.selectOption('#case',{index:i});
  let a=await values(on),z=await values(off);
  check('双端默认 · '+c.title,JSON.stringify(a)===JSON.stringify(z)&&JSON.stringify(a)===JSON.stringify(engine.evaluate(data,i)));
  for(let p of [on,off])await p.click('#commit');
  let x=await values(on),y=await values(off);
  if(JSON.stringify(x.rows)!==JSON.stringify(a.rows))console.log('difference',i,x.rows.length,a.rows.length,x.rules.map(r=>r.allowed.length),a.rules.map(r=>r.allowed.length),await on.innerText('#warnD'));
  check('重编译 · '+c.title,JSON.stringify(x.rows)===JSON.stringify(y.rows)&&JSON.stringify(x.rows)===JSON.stringify(a.rows)&&x.index>=16);
  stats.push({name:c.title,rows:x.rows.length,states:['逐项有据','科研待核','排除'].map(s=>x.rows.filter(r=>r.group===s).length),ranked:x.rows.filter(r=>r.rank).length,digest:hash(JSON.stringify(x.rows))})
 }
 await on.check('#apiD');
 for(let [text,i] of [['采煤机拉伸强度≥9 MPa，体积电阻率≥1e16 Ω·cm',1],['3722P 门尼 ML(1+4)125℃≤19',2],['必须零充油',11],['优先非充油',14]]){
   await on.fill('#request',text);await on.click('#parseD');await on.waitForFunction(()=>document.querySelector('#warnD').textContent.includes('本地'));
   await on.click('#commit');await off.selectOption('#case',{index:i});
   check('无密钥中文到结构化 · '+text,JSON.stringify((await values(on)).rows)===JSON.stringify((await values(off)).rows))
 }
 for(let p of [on,off]){
  await p.selectOption('#case',{index:1});await p.locator('[data-key=value]').first().fill('9000');await p.locator('[data-key=unit]').first().fill('kPa');await p.click('#commit');
  check('单位换算 '+(p===on?'在线':'离线'),(await values(p)).rows.filter(r=>r.group==='逐项有据').length===1);
  await p.selectOption('#case',{index:0});await p.selectOption('#method','ideal');await p.selectOption('#k','1');await p.locator('#weights input').first().fill('55');await p.click('#apply');
 }
 check('自定义权重与方法',JSON.stringify((await values(on)).rows)===JSON.stringify((await values(off)).rows));
 await off.selectOption('#case',{index:13});let ties=(await values(off)).rows.filter(r=>r.rank);
 check('同分共享名次与席位',ties.length===8&&ties.every(r=>r.rank===1&&r.stability===.375));
 await off.selectOption('#case',{index:5});
 check('未知效用上下界',(await values(off)).rows.some(r=>!r.rank&&String(r.intervalScore)==='0,1'));
 await off.selectOption('#case',{index:2});await off.locator('[data-key=ml]').selectOption('');await off.click('#commit');check('缺程序拦截',/补齐/.test(await off.innerText('#warnD')));
 await on.context().setOffline(true);await on.fill('#request','额外需求');await on.click('#parseD');await on.waitForFunction(()=>document.querySelector('#warnD').textContent.includes('不可用'));
 check('服务中断保留原文',await on.inputValue('#request')==='额外需求');
 await on.click('#plusD');await on.click('#commit');check('断网手动重算',await on.isVisible('#results'));
 let download=off.waitForEvent('download');await off.selectOption('#case',{index:1});await off.click('#save');let j=JSON.parse(fs.readFileSync(await (await download).path(),'utf8'));
 check('下载与证据回放',j.result.hash===data.hash&&!!j.evidence.A2599);
 async function restore(doc){
   await off.evaluate(()=>document.getElementById('restoreMsg').textContent='');
   await off.setInputFiles('#restoreD',{name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(doc))});
   await off.waitForFunction(()=>document.getElementById('restoreMsg').textContent.length>0);
   return await off.textContent('#restoreMsg')
 }
 await off.selectOption('#case',{index:6});
 check('导入复算',(await restore(j)).includes('复算一致')&&JSON.stringify((await values(off)).rows)===JSON.stringify(j.result.rows));
 let count=await off.locator('#case option').count();
 check('重复导入不增项',(await restore(j)).includes('一致')&&count===await off.locator('#case option').count());
 for(let [name,mutate] of [['快照',x=>x.result.hash='old'],['篡改得分',x=>x.result.rows[0].sum=99],['证据',x=>delete x.evidence.A2599],['非法字段',x=>x.card.rules[0].op='hack']]){
    let bad=structuredClone(j);mutate(bad);
    check(name+'异常恢复',(await restore(bad)).includes('保留')&&JSON.stringify((await values(off)).rows)===JSON.stringify(j.result.rows))
 }
 await off.selectOption('#case',{index:14});
 check('优先非充油与未知分开',(await values(off)).rows.every(r=>r.details[0].state!=='缺证据'||r.u[0]===null&&!r.rank));
 await off.selectOption('#case',{index:1});await off.locator('[data-key=value]').first().fill('999');await off.click('#commit');
 check('无解不自动放宽',(await values(off)).rows.every(r=>r.group==='排除'));
 await off.selectOption('#case',{index:1});await off.locator('[data-key=value]').first().fill('9');await off.locator('[data-key=unit]').first().fill('psi');await off.click('#commit');
 check('量纲不符拦截',/单位/.test(await off.innerText('#warnD')));
 await off.selectOption('#case',{index:13});
 await off.evaluate(()=>document.querySelector('#results').scrollIntoView());await off.screenshot({path:'D2并列.png'});
 await off.setViewportSize({width:390,height:840});check('手机宽度',await off.evaluate(()=>document.documentElement.scrollWidth<=390));
 check('页面无脚本错误',!logs.length);
 fs.writeFileSync('D2验收.json',JSON.stringify({snapshot:data.hash,engine:data.engine,html:hash(fs.readFileSync(file)),browser:b.version(),checks,stats},null,2));
 console.log('PASS',checks.length)
}finally{if(b)await b.close();proc.kill()}
})()
