const {chromium}=require('playwright'),cp=require('child_process'),fs=require('fs'),url=require('url'),assert=require('assert/strict')
const children=[],log={}
async function server(args){
 let p=cp.spawn(process.argv[2],args,{windowsHide:true});children.push(p)
 p.stderr.on('data',()=>{})
 return await new Promise((ok,no)=>{p.stdout.once('data',s=>ok(String(s).match(/http:\/\/127\.0\.0\.1:\d+/)[0]));p.once('exit',()=>no(Error('本机服务未能启动，请检查端口')))})
}
;(async()=>{let b
try{
 b=await chromium.launch({channel:'msedge',headless:true})
 let host=await server(['-m','epdm.manager','--port','0'])
 cp.execFileSync(process.argv[2],['-c','from epdm.web import build_static;build_static(out_path="再导出.html")'])
 for(let mode of ['离线','本机','再导出','含需求匹配']){
 let offline=mode!=='本机',file=({'再导出':'再导出.html','含需求匹配':'research/results/EPDM检索器_含需求匹配.html'})[mode]||'EPDM检索器.html'
 let p=await b.newPage({offline});p.setDefaultTimeout(6500)
 await p.goto(offline?url.pathToFileURL(process.cwd()+'/'+file).href:host+'/')
 await p.waitForSelector('.gridbox tbody tr')
 await p.click('.switch button:last-child');await p.waitForSelector('.card-grade')
 await p.click('.switch button:first-child');await p.waitForSelector('.gridbox tbody tr')
 await p.fill('#fKeyword','3722P');await p.click('#btnCatalogue')
 await p.waitForFunction(()=>document.querySelector('.card-grade')?.innerText.includes('3722P')&&document.querySelectorAll('.card-grade').length<5)
 let v={total:await p.innerText('#stats'),hits:await p.innerText('#count'),names:await p.locator('.card-grade').allTextContents()}
 await p.locator('.gridbox tbody tr').filter({hasText:'3722P'}).first().click();await p.waitForFunction(()=>document.querySelector('#drawerBody').innerText.includes('3722P'))
 v.detail=(await p.innerText('#drawerBody')).slice(0,500)
 assert.deepEqual(v.names,['NORDEL IP 3722P']);console.log(v.names);log[mode]=v
 await p.close()
 }
 let u=await server(['taskB/service.py']),p=await b.newPage();p.setDefaultTimeout(6500)
 await p.goto(u);await p.waitForFunction(()=>!document.querySelector('#go').disabled)
 await p.fill('#text','采煤机拉伸强度≥9 MPa，体积电阻率≥1e16 Ω·cm')
 const parse=p.waitForResponse(r=>r.url().endsWith('/parse'))
 await p.click('#parse');await parse;await p.waitForFunction(()=>!document.querySelector('#go').disabled)
 await p.click('#go');await p.waitForFunction(()=>document.body.innerText.includes('2032PM'))
 log.B=(await p.innerText('body')).slice(-1800);console.log(log.B.slice(-350))
 fs.writeFileSync('检索实测.json',JSON.stringify(log,null,1))
}finally{if(b)await b.close();for(let c of children)c.kill()}
})()

