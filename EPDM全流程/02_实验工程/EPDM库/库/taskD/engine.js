'use strict';
const C2=(()=>{
const profiles={
 '采煤机':[['strength',40,5,15],['rho',40,14,17,'log'],['elongation',20,200,600]],
 '潜油泵':[['strength',40,10,18],['rho',40,15,17,'log'],['elongation',20,250,350]],
 '充电电缆':[['strength',25,12,18],['rho',30,15,17,'log'],['elongation',15,200,350],['tan',30,.0004,.0008,'min']]
};
const clip=x=>Math.max(0,Math.min(1,x));
function utility(x,a,b,mode='max',width=10){
 if(!Number.isFinite(x))return null;
 if(mode==='band')return clip(1-Math.max(a-x,0,x-b)/width);
 if(mode==='log')x=Math.log10(x);
 return clip(mode==='min'?(b-x)/(b-a):(x-a)/(b-a));
}
function pass(o,r){
 let x=+o.标准值,v=+r.value;
 switch(r.op){
 case '查值':case '目标':return true;
 case '非充油':return o.指标==='oil_status'||x===0;
 case '零phr':return o.指标==='oil_phr'&&x===0;
 case '充油':return x>0;
 case '>':return x>v;case '<':return x<v;case '>=':return x>=v;case '<=':return x<=v;case '=':return x===v;
 case '区间':return x>=v&&x<=+r.upper;
 default:throw Error('关系未支持')
 }
}
const round=x=>Math.round(x*1e9)/1e9;
function score(u,w){
 const total=w.reduce((a,b)=>a+b,0);
 if(!total||w.length!==u.length||w.some(x=>!Number.isFinite(x)||x<0))throw Error('请保留至少一个正权重');
 let parts=u.map((v,i)=>v===null?null:v*w[i]/total);
 const distance=t=>Math.sqrt(parts.reduce((a,x,i)=>a+((x??0)-t*w[i]/total)**2,0));
 let plus=distance(1),minus=distance(0);
 return {weightsPart:parts,sum:round(parts.reduce((a,b)=>a+(b??0),0)),ideal:round(minus/(plus+minus))};
}
function objectives(c){
 let p=(profiles[c.card.scene]||[]).map(t=>[...t]);
 c.rules.forEach((r,i)=>{
  if(r.kind==='偏好'&&(r.op!=='查值'||['aging','local'].includes(r.metric)))
    p.push([r.metric,20,+r.value,+r.value,r.op==='目标'?'band':'binary',i]);
 });
 return p;
}
function rank(rows,w,method,seed,trials,k){
 function cmp(a,b){return b[method]-a[method]||(a.key<b.key?-1:a.key>b.key?1:0)}
 for(let a of rows){
   Object.assign(a,score(a.u,w));
   a.front=!rows.some(b=>b.u.every((x,i)=>x>=a.u[i])&&b.u.some((x,i)=>x>a.u[i]));
   a.top=0;
 }
 rows.sort(cmp);
 function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 for(let j=0;j<trials;j++){
   let v=w.map(x=>x*(.7+.6*random()));
   const ordered=rows.map(a=>({key:a.key,a,...score(a.u,v)})).sort(cmp);
   const cut=ordered[Math.min(k,ordered.length)-1][method];
   const higher=ordered.filter(t=>t[method]>cut).length;
   const share=Math.min(1,(k-higher)/ordered.filter(t=>t[method]===cut).length);
   for(const t of ordered)t.a.top+=t[method]>cut?1:t[method]===cut?share:0;
 }
 rows.forEach((a,i)=>{a.rank=1+rows.findIndex(b=>b[method]===a[method]);a.tied=rows.filter(b=>b[method]===a[method]).length;a.stability=round(a.top/trials)});
}
function evaluate(d,index,opts={}){
 const c=d.cases[index],scene=c.card.scene,mask=new Set(opts.hide||[]);
 const active=d.ids.filter(i=>!mask.has(i)).map(i=>d.evidence[i]);
 const rules=c.rules.map((r,j)=>{
   let v=opts.bounds?.[j];
   if(v===undefined||v===Number(r.value))return r;
   if(!['>','<','>=','<=','=','目标'].includes(r.op)||!Number.isFinite(v))throw Error('边界无效');
   return {...r,value:String(v)};
 });
 let p=objectives({...c,rules}),w=opts.weights||p.map(t=>t[1]),method=opts.method||'sum',k=opts.k??3;
 if(!['sum','ideal'].includes(method)||![1,2,3].includes(k))throw Error('排序参数无效');
 if(p.length)score(p.map(()=>0),w);
 
 const rawMetrics=['oil','oil_status','oil_phr','mooney_value','diene_wt','diene_type','ethylene_wt'];
 const raw=r=>r.layer==='原胶'||(!r.layer&&rawMetrics.includes(r.metric));
 const targets=rules.some(r=>r.kind==='必须')?rules.filter(r=>r.kind==='必须'):rules;
 const allRaw=targets.length&&targets.every(raw);
 const data=active.filter(o=>c.grades.includes(o.牌号键));
 const pool=d.ids.map(i=>d.evidence[i]).filter(o=>c.grades.includes(o.牌号键));
 let samples=new Map();
 for(let o of pool){
   if(scene&&o.场景!==scene&&!(o.场景==='商品原胶'&&rules.some(raw)))continue;
   if(allRaw&&o.层级!=='原胶')continue;
   if(o.层级==='原胶'&&scene&&scene!=='商品原胶'&&!allRaw)continue;
   if(!allRaw&&o.层级==='原胶')continue;
   samples.set(o.样品键,o.牌号键);
 }
 for(let grade of c.grades)if(![...samples.values()].includes(grade)&&(c.reviews.some(t=>t.grade===grade)||allRaw))samples.set(grade+'|待查',grade);
 if(!samples.size)for(let g of c.grades)samples.set(g+'|待查',g);
 let rows=[];
 for(let [key,g] of samples){
   const same=data.filter(o=>o.样品键===key);
   let anchor=same[0],isRaw=anchor?.层级==='原胶';
   let details=rules.map((r,j)=>{
     let obs=data.filter(o=>r.allowed.includes(o.编号)&&o.牌号键===g&&
       (o.样品键===key||(!isRaw&&raw(r)&&o.层级==='原胶')));
     const notes=c.reviews.filter(t=>t.grade===g&&t.rule===j);
     let held=notes.flatMap(t=>t.ids).map(i=>d.evidence[i]).filter(o=>!mask.has(o.编号)&&o.核对==='原文已核'&&o.用途==='暂缓');
     let state='缺证据',reason='无同条件记录';
     if(held.length){
       if(new Set(held.map(o=>o.标准值)).size>1){
         state='来源冲突';reason=new Set(held.map(o=>pass(o,r))).size>1?'跨阈值，版本待核':'数值不同，同侧仍待核';
       }else reason='单方暂缓，须核对其他版本';
     }else if(obs.length){
       const flags=obs.map(o=>pass(o,r));
       if(flags.every(Boolean)){state='满足';reason=['查值','目标'].includes(r.op)?'仅证实存在观测':'通过条件'}
       else if(flags.every(x=>!x)){state='违反';reason='未通过条件'}
       else {state='来源冲突';reason='同键记录跨阈值'}
     }
     return {state,reason,ids:[...obs,...held].map(o=>o.编号),reviews:notes,hard:r.kind==='必须'};
   });
   let hard=details.filter(t=>t.hard),failed=hard.some(t=>t.state==='违反');
   let reasons=details.flatMap((t,j)=>t.hard&&t.state!=='满足'?[d.metrics[rules[j].metric][0]+' · '+t.reason]:[]);
   if(scene&&!same.some(o=>o.场景===scene))reasons.push('缺指定场景证据');
   if(c.unresolved.length||c.unknown)reasons.push('原需求有未映射或超范围事项');
   if(!hard.length)reasons.push('仅偏好，无硬约束');
   const rawSets=rules.flatMap((r,j)=>raw(r)&&details[j].hard?[details[j].ids.map(i=>d.evidence[i].样品键)]:[]);
   if(rawSets.length>1&&!rawSets[0].some(v=>rawSets.every(a=>a.includes(v))))reasons.push('原胶无共同样品');
   const group=failed?'排除':reasons.length?'科研待核':'逐项有据';
   let parts=p.map(([m,weight,a,b,type,j])=>{
     let obs=j===undefined?same.filter(o=>o.指标===m):details[j].ids.map(i=>d.evidence[i]);
     let x=obs.length===1?+obs[0].标准值:null;
     let u=j!==undefined&&['来源冲突','缺证据'].includes(details[j].state)?null:
       type==='binary'?Number(details[j].state==='满足'):utility(x,a,b,type,m==='mooney_value'?20:Math.abs(a)*.2||1);
     return {metric:m,ids:obs.map(o=>o.编号),x:Number.isFinite(x)?x:null,u};
   });
   let u=parts.map(t=>t.u);
   let intervalScore=null;
   if(p.length&&!failed){
     intervalScore=[0,1].map(z=>score(u.map(x=>x??z),w).sum);
   }
   let coverage=details.length?details.filter(t=>['满足','违反'].includes(t.state)).length/details.length:0;
   let cohort=anchor&&[anchor.场景,anchor.来源,anchor.层级,anchor.配方,anchor.处理历史,...parts.map(t=>t.ids.map(id=>{
     let o=d.evidence[id];return [o.方法,o.测试温度,o.场强,o.单位].join('/')
   }).join())].join('|');
   let can=(group==='逐项有据'||(!hard.length&&reasons.length===1&&reasons[0].startsWith('仅偏好')))&&p.length>0&&u.every(v=>v!==null)&&!!anchor;
   if((group==='逐项有据'||!hard.length)&&!can)reasons.push(!p.length?'未设效用，不排序':'目标有缺项，不重分权重');
   rows.push({key,intervalScore,grade:g,cohort,group,reasons,details,coverage,parts,u,can,source:anchor?.来源,formula:anchor?.配方,history:anchor?.处理历史});
 }
 let cohorts=[...new Set(rows.filter(x=>x.can).map(x=>x.cohort))];
 for(let id of cohorts){
   let a=rows.filter(x=>x.can&&x.cohort===id);
   if(a.length>1)rank(a,w,method,d.seed,d.trials,k);
   else {Object.assign(a[0],score(a[0].u,w));a[0].reasons.push('同组仅一项，不定名次')}
 }
 const order={'逐项有据':0,'科研待核':1,'排除':2};
 rows.sort((a,b)=>order[a.group]-order[b.group]||(a.rank??999)-(b.rank??999)||(a.key<b.key?-1:1));
 return {index,title:c.title,rules,objectives:p,weights:w,method,k,rows,seed:d.seed,trials:d.trials,hash:d.hash,engine:d.engine,version:d.version,interval:null};
}
return {evaluate,utility,score,rank,profiles};
})();
if(typeof module!=='undefined')module.exports=C2;

