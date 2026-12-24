const {chromium}=require('playwright'),path=require('path'),cp=require('child_process'),{pathToFileURL}=require('url')
const dir=path.resolve(__dirname,'../02_实验工程/EPDM库/库')
;(async()=>{
const b=await chromium.launch({channel:'msedge'}),p=await b.newPage({viewport:{width:1340,height:840},deviceScaleFactor:1.5})
let srv
const shot=async name=>p.screenshot({path:path.join(__dirname,'figures',name+'.png')})
try{
await p.goto(pathToFileURL(path.join(dir,'EPDM检索器.html')).href)
await p.waitForSelector('.gridbox tbody tr');await shot('ui')
await p.fill('#fKeyword','3722P');await p.click('#btnCatalogue')
await p.locator('.gridbox tbody tr').filter({hasText:'3722P'}).first().click()
await p.waitForSelector('.drawer-panel .kv');await p.waitForTimeout(350);await shot('detail')
await p.goto(pathToFileURL(path.join(dir,'taskF5/F5智能选型.html')).href)
await p.waitForSelector('#joint tr');console.log(await p.innerText('#jointMsg'));await shot('joint')
for(let t of ['30','70','40']){await p.fill('#temp',t);console.log(t,await p.innerText('#jointMsg'))}
srv=cp.spawn(process.argv[2],['taskB/service.py'],{cwd:dir,windowsHide:true,env:{...process.env,OPENAI_API_KEY:'',EPDM_API_KEY:''}})
const u=await new Promise((ok,no)=>{srv.stdout.once('data',s=>ok(String(s).match(/http:\/\/127\.0\.0\.1:\d+/)[0]));srv.once('exit',no)})
await p.goto(u);await p.waitForFunction(()=>!document.querySelector('#go').disabled)
await p.fill('#text','采煤机拉伸强度≥9 MPa，体积电阻率≥1e16 Ω·cm')
const r=p.waitForResponse(r=>r.url().endsWith('/parse'));await p.click('#parse');await r;await p.waitForFunction(()=>!document.querySelector('#go').disabled)
await p.click('#go');await p.waitForFunction(()=>document.body.innerText.includes('2032PM'));await shot('query')
}finally{if(srv)srv.kill();await b.close()}
})()
