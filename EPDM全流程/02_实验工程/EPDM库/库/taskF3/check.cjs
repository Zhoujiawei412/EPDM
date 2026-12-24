const {chromium}=require('playwright'),assert=require('assert/strict'),url=require('url');
(async()=>{let b=await chromium.launch({channel:'msedge',headless:true})
try{let p=await b.newPage({offline:true,viewport:{width:1170,height:960}}),errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(url.pathToFileURL(process.cwd()+'/F3研究看板.html').href)
console.log(errors);assert.match(await p.innerText('#data'),/71.73%/)
await p.screenshot({path:'F3概览.png',fullPage:true})
await p.setViewportSize({width:390,height:800})
await p.evaluate(()=>{
for(let s1 of s.options){s.value=s1.value;setup();for(let b1 of b.options)for(let k1 of k.options){b.value=b1.value;k.value=k1.value;draw();if(data.rows.length!=5||/NaN|undefined/.test(document.body.innerText)||document.documentElement.scrollWidth>390)throw Error('chart')}}
for(let g1 of g.options){g.value=g1.value;group();for(let q1 of q.options){q.value=q1.value;question();if(!document.querySelector('#case').innerText.includes(q1.value)||document.documentElement.scrollWidth>390)throw Error('question')}}
});assert.deepEqual(errors,[]);console.log('PASS')
}finally{await b.close()}})()
