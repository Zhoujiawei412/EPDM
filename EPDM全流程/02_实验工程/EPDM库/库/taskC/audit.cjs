const e=require('./engine.js'),d=require('./snapshot.json'),fs=require('fs'),assert=require('assert/strict'),crypto=require('crypto');
const report={snapshot:d.hash,engine:d.engine,node:process.version,checks:[],cases:[]};
function test(label,x,y){assert.deepEqual(x,y,label);report.checks.push({label,actual:x})}
const run=(i,o)=>e.evaluate(d,i,o).rows;
test('引擎指纹',crypto.createHash('sha256').update(fs.readFileSync('engine.js')).digest('hex'),d.engine);
for(let i=0;i<d.cases.length;i++){
 let c=d.cases[i],a=run(i);
 test('B3共同牌号 · '+c.title,[...new Set(a.filter(x=>x.group==='逐项有据').map(x=>x.grade))].sort(),[...c.joint].sort());
 for(let r of a){
   assert(!r.rank||r.can&&r.u.every(x=>x!==null));
   assert(!r.rank||!r.details.some(t=>t.hard&&t.state!=='满足'));
   assert(!r.rank||Math.abs(r.weightsPart.reduce((a,b)=>a+b)-r.sum)<1e-9);
 }
 report.cases.push(e.evaluate(d,i))
}
test('两项硬条件',run(1).filter(x=>x.group==='逐项有据').map(x=>x.details.flatMap(v=>v.ids)),[['A2597','A2599']]);
test('跨阈值来源',run(2)[0].details[0].ids.sort(),['A2637','A2690']);
test('冲突暂缓',run(2).every(r=>r.details[0].state==='来源冲突'&&!r.rank),true);
test('同侧差异保守暂缓',run(2,{bounds:{0:22}})[0].details[0].reason,'数值不同，同侧仍待核');
test('未知温度',run(3).every(x=>x.details[0].state==='缺证据'),true);
test('不拼试样',run(4).every(x=>!x.rank&&x.group!=='逐项有据'),true);
test('非充油证据',run(5).filter(x=>x.group==='逐项有据').length,16);
test('明确零',run(11).filter(x=>x.group==='逐项有据').length,14);
test('目标不作硬筛',run(12).some(x=>x.group==='排除'),false);
test('门尼上限',run(13).filter(x=>x.group==='逐项有据').length,19);
test('未注明油含量不加分',run(13).some(x=>x.u[0]===null&&x.rank),false);
test('偏好不抵违例',run(13).some(x=>x.group==='排除'&&x.rank),false);
test('阈值过高无解',run(1,{bounds:{0:999}}).every(x=>x.group==='排除'),true);
test('遮蔽A2599',run(1,{hide:['A2599']}).find(x=>x.grade.endsWith('2032PM')).group,'科研待核');
test('遮蔽伸长率不重分权重',run(0,{hide:['A2598']}).find(x=>x.grade.endsWith('2032PM')).sum,undefined);
test('整来源遮蔽',run(0,{hide:d.ids.filter(i=>d.evidence[i].来源==='M')}).every(x=>!x.rank&&x.group==='科研待核'),true);
test('负向',e.utility(.0005,.0004,.0008,'min'),.75);
test('区间', [20,35,45,55,70].map(x=>e.utility(x,40,50,'band',10)),[0,.5,1,.5,0]);
test('归一加权',e.score([1,.5,0],[4,4,2]).sum,.6);
test('理想点中值',e.score([.5,.5],[1,2]).ideal,.5);
test('可重复扰动',run(0).map(x=>x.top),run(0).map(x=>x.top));
test('Top3 次数守恒',run(0).reduce((s,x)=>s+x.top,0),1500);
test('权重触发名次变化',run(0,{weights:[0,0,100]})[0].grade,'文献待定|4110M');
test('Pareto前沿',run(0).filter(x=>x.front).length,4);
test('并列样品键',run(13).filter(x=>x.rank).map(t=>t.key),run(13).filter(x=>x.rank).map(t=>t.key).sort());
test('方法触发第二名变化',run(0,{method:'ideal'})[1].grade,'文献待定|X-3012P');
assert.throws(()=>run(0,{weights:[0,0,0]}));assert.throws(()=>run(0,{weights:[1,-1,1]}));
report.experiments=['sum','ideal'].flatMap(method=>[0,6,7].map(i=>e.evaluate(d,i,{method,k:1})));
fs.writeFileSync('C1实验与复算.json',JSON.stringify(report,null,2));console.log('PASS',report.checks.length)
