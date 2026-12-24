const {chromium}=require('playwright'),assert=require('assert/strict'),url=require('url'),rows=require('./逐题.json')
;(async()=>{let browser=await chromium.launch({channel:'msedge',headless:true})
try{let p=await browser.newPage({offline:true,viewport:{width:1180,height:920}}),errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(url.pathToFileURL(process.cwd()+'/F4研究看板.html').href)
console.log(errors);assert.match(await p.innerText('#data'),/78.37%/)
for(let [i,f] of ['F4概览','附件对比','需求确认'].entries()){await p.evaluate(n=>tab(n),i);if(i==2)await p.click('#confirm',{timeout:2000});await p.screenshot({path:f+'.png',fullPage:true})}
await p.setViewportSize({width:390,height:800})
let a=await p.evaluate(()=>{
const check=()=>{if(document.documentElement.scrollWidth>390||/NaN|undefined/.test(document.body.innerText))throw Error('layout '+document.documentElement.scrollWidth)}
tab(0)
for(let g of el('g').options){el('g').value=g.value;language();check()}
for(let s of el('s').options){el('s').value=s.value;for(let d of el('d').options)for(let k of el('k').options)for(let b of el('b').options){el('d').value=d.value;el('k').value=k.value;el('b').value=b.value;draw();check()}}
tab(1);for(let [j,t] of [30,50,70].entries()){el('temp').value=t;joint();if(!el('pass').innerText.includes([5,1,0][j]+' / 7'))throw Error('temp');check()}
el('field').value='';joint();if(el('joint').rows.length)throw Error('stale')
tab(2);return Q.map(x=>{el('q').value=x.id;question();if(el('out').innerText)throw Error('previous result');el('confirm').click();check();return el('out').innerText})})
for(let [i,v] of a.entries()){let r=rows[i];if(r.route=='待确认'){assert(v.endsWith(r.ref.join('、'))&&v.length>0)}else assert.equal(v,'')}
assert.deepEqual(errors,[]);console.log('PASS',a.filter(Boolean).length)
}finally{await browser.close()}})()
