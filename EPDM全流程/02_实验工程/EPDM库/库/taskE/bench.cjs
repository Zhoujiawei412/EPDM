'use strict';
const {performance}=require('perf_hooks'),t0=performance.now(),fs=require('fs'),os=require('os');
const d=require('../taskD/D2快照.json'),e=require('../taskD/engine.js'),compile=require('../taskD/compiler.cjs');
const run=(card,opt={})=>{
 let c=compile(d,card);
 let result=e.evaluate({...d,cases:[c]},0,opt);
 return result.rows
}
function test(card){
 try{
 let rows=run(card);
 if(!card.rules.length)return {stop:'缺指标'};
 return {rows:rows.map(r=>({g:r.grade,group:r.group,states:r.details.map(t=>t.state),ids:r.details.flatMap(t=>t.ids),rank:r.rank})),out:rows.filter(r=>r.group==='逐项有据').map(r=>r.grade)}
 }catch(err){return {stop:err.message,out:[]}}
}
const clock=()=>performance.now();
const req=require('./输入.json');
let t1=clock();run(req[0].card);let t2=clock();
let latency=[];
for(let i=0;i<100;i++){let a=clock();run(req[0].card);latency.push(clock()-a)}
let perf={node:process.version,platform:os.platform(),cpu:os.cpus()[0].model,load_ms:t1-t0,first_ms:t2-t1,latency,rss:process.memoryUsage().rss,peakKiB:process.resourceUsage().maxRSS};
let all=[];
for(let q of req){
 let card=q.card,parsed=q.parsed.map(test),base=test(card),obj={code:q.code,parsed,base};
 if(q.split!=='挑战'){
  const full={...card,rules:card.rules.map(t=>({...t,op:'查值',value:'',upper:''}))};
  const keep=rows=>rows.filter(r=>r.group==='逐项有据').map(r=>r.grade);
  const pool=run(full),raw=pool.map(r=>r.grade);
  obj.ranks={'B3 联查':q.b3,'仅加权':raw,'仅理想点':keep(run(full,{method:'ideal'})),'硬筛加权':base.out,'硬筛理想点':keep(run(card,{method:'ideal'}))};
  let rows=run(card);obj.sensitivity=rows.filter(r=>r.rank).map(r=>[r.grade,r.rank,r.stability,r.front]);
  let scene=d.ids.filter(i=>d.evidence[i].场景===card.scene);
  const metric=card.rules[0].metric;
  let known=scene.filter(i=>d.evidence[i].指标===metric);
  let cases={单条:[known[0]],整维:scene.filter(i=>d.evidence[i].维度===d.evidence[known[0]].维度),整来源:d.ids.filter(i=>d.evidence[i].来源===q.source)};
  obj.mask={};
  for(let [name,hide] of Object.entries(cases)){
    let x=run(card,{hide});
    obj.mask[name]={hide,strict:keep(x),ignore:x.filter(r=>r.group!=='排除').map(r=>r.grade),missing:x.filter(r=>r.details.some(t=>t.state==='缺证据')).map(r=>r.grade)};
  }
 }
 all.push(obj)
}
fs.writeFileSync('执行.json',JSON.stringify({all,perf},null,1))
