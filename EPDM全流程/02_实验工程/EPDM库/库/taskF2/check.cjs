const {chromium}=require('playwright'),assert=require('assert/strict'),url=require('url');
(async()=>{let b=await chromium.launch({channel:'msedge',headless:true})
try{let p=await b.newPage({offline:true,viewport:{width:1140,height:970}}),errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(url.pathToFileURL(process.cwd()+'/F2研究看板.html').href)
console.log(errors);assert.match(await p.innerText('#note'),/21.31/)
await p.screenshot({path:'F2概览.png',fullPage:true})
await p.setViewportSize({width:390,height:800})
await p.evaluate(()=>{
for(let mode of m.options)for(let cost of c.options){m.value=mode.value;c.value=cost.value;budget()
for(let amt of b.options){b.value=amt.value;draw();if(results.rows.length!=4||/undefined|NaN/.test(document.body.innerText)||document.documentElement.scrollWidth>390)throw Error('render')}}
for(let v of q.options){q.value=v.value;query();if(document.documentElement.scrollWidth>390)throw Error('width')}
for(let j of [0,1,2]){t.value=j;temp();if(!pass.innerText.includes([5,1,0][j]+' / 7'))throw Error(pass.innerText)}
});assert.deepEqual(errors,[]);console.log('PASS')
}finally{await b.close()}})()
