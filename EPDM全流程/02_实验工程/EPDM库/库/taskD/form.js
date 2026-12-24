// Both modes use this compiler and C2. Only the optional parser needs the network.
const onlineD=location.protocol==='http:',normD=s=>s.toUpperCase().replace(/[\s|_-]/g,'');
let draftD,revisionD=0;
function normalCard(card){
 const limits=new Map(),q=structuredClone(card);
 if(!q.rules.length||q.rules.length>24)throw Error('请设置 1 至 24 项条件');
 if(/或|任选|二选一|不能不|不要非|不是不|并非|不允许非|不需要不/.test(q.text))throw Error('请拆开或选和多重否定条件后重新解析');
 for(const r of q.rules){
   const m=r.metric,op=r.op,u=D.metrics[m][1];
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
       if(!Number.isFinite(value))throw Error('单位转换溢出');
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
function editD(){
 revisionD++;dirty();$('err').textContent='上方需求有改动，请先点击“确认需求并选型”';$('apply').disabled=true;
}
function rowD(p,r,k,name,opts,change){
 let n=add(add(p,'label',name),opts?'select':'input');
 if(opts)for(let v of opts)n.add(new Option(k==='metric'?D.metrics[v][0]:v||'不限',v));
 n.value=r[k];n.dataset.key=k;
 n.oninput=()=>{editD();r[k]=n.value;if(change){change();paintD()}}
}
function paintD(){
 $('sceneD').value=draftD.scene;$('gradeD').value=draftD.grade;
 let root=clear('itemsD');
 draftD.rules.forEach((r,j)=>{
  let box=add(root,'div','','line');
  if(r.quote)add(box,'small',r.quote);
  let p=add(box,'div','','row');
  rowD(p,r,'kind','性质',['必须','偏好'],()=>{if(r.op==='目标')r.kind='偏好'});
  rowD(p,r,'metric','指标',Object.keys(D.metrics),()=>{let m=r.metric;Object.assign(r,D.fields,{metric:m,kind:r.kind,unit:D.metrics[m][1],op:m==='oil'?'非充油':'查值'})});
  rowD(p,r,'op','关系',r.metric==='oil'?D.ops.slice(-3):D.ops.slice(0,-3),()=>{if(r.op==='目标')r.kind='偏好';if(r.op!=='区间')r.upper='';if(r.op==='查值')r.value=''});
  if(D.ops.slice(1,8).includes(r.op))rowD(p,r,'value','数值 / 下限');
  if(r.op==='区间')rowD(p,r,'upper','上限');
  rowD(p,r,'unit','单位');rowD(p,r,'temp','测试 ℃');
  if(r.metric==='mooney_value')rowD(p,r,'ml','ML',['','1+4','1+8']);
  if(r.metric.startsWith('aged')){rowD(p,r,'ageC','空气老化 ℃');rowD(p,r,'hours','老化 h')}
  if(['breakdown','delta_v'].includes(r.metric))rowD(p,r,'pressure','压力 MPa');
  rowD(p,r,'layer','层级',['','原胶','配方试样','交联试片','界面']);rowD(p,r,'condition','工况词');
  add(p,'button','删除').onclick=()=>{editD();draftD.rules.splice(j,1);paintD()}
 })
}
function setD(card,msg){
 editD();draftD=structuredClone(card);$('request').value=card.text;paintD();$('warnD').textContent=[msg,...card.questions].join('\n')
}
$('sceneD').add(new Option('不限',''));D.scenes.forEach(s=>$('sceneD').add(new Option(s,s)));
$('sceneD').oninput=()=>{editD();draftD.scene=$('sceneD').value};
$('gradeD').oninput=()=>{editD();draftD.grade=$('gradeD').value};
$('plusD').onclick=()=>{editD();draftD.rules.push({...D.fields});paintD()};
$('newD').onclick=()=>setD({scene:'',grade:'',text:'',questions:[],mode:'混合',rules:[{...D.fields}]},'请直接填写结构化条件');
$('copyD').onclick=()=>setD(D.cases[idx].card,'已载入下方原始卡，请核对');
$('request').oninput=()=>{editD();let v=$('request').value;draftD={scene:'',grade:'',text:v,questions:[],mode:'混合',rules:[]};paintD();$('warnD').textContent='请解析新原句或手工添加条件'};
$('parseD').onclick=async()=>{
 editD();let id=revisionD;
 try{
  $('warnD').textContent='正在解析…';
  let r=await fetch('/api/selection/parse',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:$('request').value,online:$('apiD').checked})});
  let x=await r.json();if(id!==revisionD)return;if(x.error)throw Error(x.error);
  setD(x.card,x.status+'，请核对原句和条件')
 }catch(e){if(id===revisionD)$('warnD').textContent='服务不可用，保留原句，请手动填写。'+e.message}
};
function presetD(){revisionD++;$('apply').disabled=false;load();draftD=structuredClone(D.cases[idx].card);$('request').value=draftD.text;paintD();$('warnD').textContent=draftD.questions.join('　')}
$('case').onchange=$('reset').onclick=presetD;
$('flip').onclick=()=>{$('case').selectedIndex=D.cases.findIndex(c=>c.title===(D.cases[idx].title==='B3 · 矿缆'?'采煤机 · 同组探索':'B3 · 矿缆'));presetD()};
$('commit').onclick=()=>{
 try{
  let c=compileD(D,draftD);
  if(!c.grades.length)throw Error('快照中无该牌号，请核对关键词');
  let j=D.cases.push(c)-1;$('case').add(new Option(c.title+' #'+(j+1),j));$('case').selectedIndex=j;
  presetD();$('warnD').textContent='已计算，下方可查证和重排。'+c.card.questions.join('　');$('controls').scrollIntoView()
 }catch(e){editD();$('warnD').textContent=e.message}
};
$('badge').textContent=onlineD?'本机服务 · 共享规则':'离线快照 · 结构化输入';
$('network').hidden=!onlineD;
$('metaD').textContent='规则 '+D.version+'　快照 '+D.hash.slice(0,16)+'　原句和匹配条件请逐条确认';
$('findD').oninput=()=>{let p=clear('docsD'),q=$('findD').value.trim().toLowerCase();for(let o of D.docs.filter(t=>(t.keywords+t.summary).toLowerCase().includes(q))){let z=add(p,'p',o.summary+'　');let a=add(z,'a',o.source+' '+o.position);a.href=o.url;a.target='_blank';a.rel='noopener'}if(!p.childElementCount)add(p,'p','未知，未命中摘要')};
$('findD').oninput();
let oldD=D.catalog.filter(([,g,c,t,o])=>c&&c!=='EPM'&&t==='ENB'&&(o===null||o===0)&&!c.includes('充油')),zeroD=oldD.filter(r=>r[4]===0).length;
$('oldText').textContent='主表 '+D.catalog.length+' 条　→　宽松筛选 '+oldD.length+' 条';
for(let [label,count,color] of [['明确零充油',zeroD,'#007c70'],['未披露',oldD.length-zeroD,'#cd9142']]){
 let z=add($('oilBar'),'i');z.style.width=pct(count/oldD.length);z.style.background=color;add($('oilKey'),'b',label+' '+count+'　').style.color=color
}
add($('oilKey'),'span','A2 明确零充油 '+D.ids.filter(i=>E[i].指标==='oil_phr'&&+E[i].标准值===0).length+' 条');
const pendingD=Object.entries(D.crosswalk).filter(([g,v])=>v!=='明确零充油');
let gapD=add($('old'),'details');add(gapD,'summary','查看 '+pendingD.length+' 个未进入 A2 明确零集合的牌号键');for(let [g,v] of pendingD)add(gapD,'p',g+'　'+v);
for(let a of [['厂家与牌号键','牌号','类别','第三单体','充油 phr','A2 同键复核'],...oldD.map(r=>[...r,D.crosswalk[r[0]]||'主表未披露'])]){let tr=$('oldTable').insertRow();for(let v of a)tr.insertCell().textContent=v??'未知'}
presetD();
