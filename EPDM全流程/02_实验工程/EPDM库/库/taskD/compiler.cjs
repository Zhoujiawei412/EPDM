module.exports=(D,input)=>{
const onlineD=false,normD=s=>s.toUpperCase().replace(/[\s|_-]/g,'');
let draftD,revisionD=0;
function normalCard(card){
 const limits=new Map(),q=structuredClone(card);
 if(!q.rules.length||q.rules.length>24)throw Error('请设置 1 至 24 项条件');
 if(/或|任选|二选一|不能不|不要非|不是不|并非|不允许非|不需要不/.test(q.text))throw Error('请拆开或选和多重否定条件后重新解析');
 for(const r of q.rules){
   const m=r.metric,op=r.op,u=D.metrics[m][1];
   if(m==='mooney_value'&&r.ml&&!['1+4','1+8'].includes(r.ml)||m!=='mooney_value'&&r.ml)throw Error('门尼程序不适用');
   if((r.ageC||r.hours)&&!m.startsWith('aged')||r.pressure&&!['breakdown','delta_v'].includes(m))throw Error('工况与指标不匹配');
   if(op==='目标'&&r.kind!=='偏好'||op!=='区间'&&r.upper||!D.ops.slice(1,8).includes(op)&&r.value)throw Error('请检查比较符和数值');

   if((m==='oil')!==D.ops.slice(-3).includes(op))throw Error('充油关系错误');
   if(['local','aging','diene_type','oil_status'].includes(m)&&op!=='查值')throw Error('该项只可查值');
   if(m==='mooney_value'&&(!r.ml||!r.temp))throw Error('请补齐门尼程序与测试温度');
   if(op==='查值'&&/[<>≤≥]|低于|高于|至少|大于|小于|不超过|上限|下限/.test(r.quote))throw Error('请确认原句中的比较边界');
   let factor={[u.toLowerCase()]:1};
   if(u==='MPa')Object.assign(factor,{kpa:.001,pa:.000001});
   if(m==='rho')Object.assign(factor,{'ωm':100,'ω·m':100,'ωcm':1});
   const k=r.unit.toLowerCase().replaceAll('.','·');
   if(!Object.hasOwn(factor,k))throw Error('单位不匹配，标准单位 '+u);
   for(let field of ['value','upper','ageC','hours','pressure','temp']){
     let v=r[field];
     if(!v)continue;
     if(!/^-?\d+(\.\d+)?(e[+-]?\d+)?$/i.test(v)||!Number.isFinite(+v)||(['hours','pressure'].includes(field)&&+v<0))throw Error('数值或工况无效');
     if(['value','upper'].includes(field)){
       let [a,b='0']=v.toLowerCase().split('e');
       let value=Number(a+'e'+(+b+Math.log10(factor[k])));
       if(!Number.isFinite(value)||value===0&&+a!==0)throw Error('单位转换溢出');
       r[field]=String(value)
     }
   }
   r.unit=u;
   if(D.ops.slice(1,8).includes(op)&&!r.value||op==='区间'&&(!r.upper||+r.value>+r.upper))throw Error('请核对边界与区间');
   if(r.kind==='偏好')continue;
   const key=JSON.stringify([m,r.ml,...['temp','ageC','hours','pressure'].map(t=>r[t]?+r[t]:null),r.layer,r.condition]);
   let [a,b,al,bl]=limits.get(key)||[-Infinity,Infinity,false,false];
   let v=+r.value,z=+(r.upper||r.value);
   if(m==='oil'){if(op==='充油')a=1;else b=0}
   if(['>','>=','=','区间'].includes(op)&&v>=a){al=op==='>'||v===a&&al;a=v}
   if(['<','<=','=','区间'].includes(op)&&z<=b){bl=op==='<'||z===b&&bl;b=z}
   if(a>b||a===b&&(al||bl))throw Error('上下限或充油条件冲突');
   limits.set(key,[a,b,al,bl])
 }
 return q
}
function compileD(d,input){
 const card=normalCard(input),grade=g=>normD(g).includes(normD(card.grade)),reviews=[];
 const grades=new Set(d.ids.map(i=>d.evidence[i].牌号键).filter(grade));
 const rules=card.rules.map((r,j)=>{
   function method(o){return (!r.ml||o.方法.includes('ML('+r.ml+')'))&&normD(o.方法+o.处理历史+o.配方+o.场强).includes(normD(r.condition))}
   for(let [g,m,t,ids] of d.diffs){
      if(!grade(g)||r.metric!==m||!['','原胶'].includes(r.layer)||r.temp&&(!t||parseFloat(t)!==+r.temp))continue;
      let list=ids.split(',').filter(i=>method(d.evidence[i]));
      if(!list.length)continue;
      let held=list.map(i=>d.evidence[i]).filter(o=>o.用途==='暂缓'&&o.核对==='原文已核');
      grades.add(g);reviews.push({grade:g,rule:j,status:new Set(held.map(o=>o.标准值)).size>1?'冲突':held.length?'暂缓待核':'待核差异',ids:list});
   }
   let allowed=d.ids.filter(i=>{
     let o=d.evidence[i];
     if(!grade(o.牌号键)||r.layer&&o.层级!==r.layer||card.scene&&o.场景!==card.scene&&!(o.层级==='原胶'&&o.场景==='商品原胶'))return false;
     if(r.metric==='oil'){
       if(o.指标!=='oil_phr'&&!(r.op!=='零phr'&&o.指标==='oil_status'&&o.标准值==='Non‐Oil Grade'))return false
     }else if(r.metric!==o.指标)return false;
     if(!method(o)||r.temp&&(!/^-?\d+(\.\d+)?℃$/.test(o.测试温度)||parseFloat(o.测试温度)!==+r.temp))return false;
     let a=o.处理历史.match(/空气\s*(-?[\d.]+)℃\s*([\d.]+)h/),p=o.方法.match(/压力\s*([\d.]+)\s*MPa/);
     return (!r.ageC||a&&+a[1]===+r.ageC)&&(!r.hours||a&&+a[2]===+r.hours)&&(!r.pressure||p&&+p[1]===+r.pressure)
   }).sort();
   return {...r,allowed}
 });
 return {title:'已确认 · '+(card.scene||'自定义'),card,rules,reviews,grades:[...grades].sort(),unknown:/价格|单价|报价|成本|供货|采购|交期|碳足迹|保质期|寿命|使用年限|臭氧|阻燃/.test(card.text),unresolved:card.questions.filter(s=>s.startsWith('未识别的要求')&&!rules.some(r=>r.quote&&s.includes(r.quote)))}
}

return compileD(D,input)};
