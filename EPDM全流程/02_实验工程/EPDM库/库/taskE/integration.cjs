const {chromium}=require('playwright'),fs=require('fs'),cp=require('child_process'),assert=require('assert/strict');
const qs=require('./分组需求与参考答案.json');
(async()=>{
 const env={...process.env};delete env.OPENAI_API_KEY;delete env.EPDM_API_KEY;
 const proc=cp.spawn(process.argv[2],['-m','epdm.manager','--port','0'],{cwd:'..',env,windowsHide:true});
 let b;
 try{
  const url=await new Promise((ok,no)=>{proc.stdout.once('data',d=>ok(String(d).match(/http:\/\/127\.0\.0\.1:\d+/)[0]));proc.once('exit',no)});
  b=await chromium.launch({channel:'msedge',headless:true});let p=await b.newPage();
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  let t=performance.now();await p.goto(url+'/selection');let load=performance.now()-t;
  let rows=[];
  for(let q of qs.filter(q=>q.split==='测试'))for(let text of q.texts){
    let a=await p.evaluate(async text=>{
      let start=performance.now();
      $('request').value=text;$('request').oninput();await $('parseD').onclick();$('commit').click();
      if($('results').hidden)throw Error($('warnD').textContent);
      return {ms:performance.now()-start,original:draftD.text,card:draftD,out:res.rows.filter(r=>r.group==='逐项有据').map(r=>r.grade).sort()}
    },text);
    assert.equal(a.original,text);assert.deepEqual(a.out,[...q.truth.满足].sort());rows.push(a)
  }
  assert.deepEqual(errors,[]);
  let times=rows.map(x=>x.ms).sort((a,b)=>a-b);
  fs.writeFileSync('修复回归.json',JSON.stringify({edge:b.version(),load,rows,median:(times[11]+times[12])/2,p95:times[22],qps:24000/times.reduce((a,b)=>a+b),errors},null,1));console.log('post-fix regression',rows.length)
 }finally{if(b)await b.close();proc.kill()}
})()
