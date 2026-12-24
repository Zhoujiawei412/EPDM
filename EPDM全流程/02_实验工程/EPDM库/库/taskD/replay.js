// Verify the decision against local evidence before replacing the visible card.
function replayD(doc){
 const {result:t,card:c}=doc;
 if(!t||t.hash!==D.hash||t.engine!==D.engine||t.version!==D.version||doc.compiler!==D.compiler)throw Error('快照或程序版本不同，请用原版复算');
 if(!c||typeof c.text!=='string'||typeof c.grade!=='string'||!['',...D.scenes].includes(c.scene)||!Array.isArray(c.questions)||!c.questions.every(x=>typeof x==='string')||!Array.isArray(c.rules))throw Error('需求卡无效');
 for(const r of c.rules){
  if(Object.keys(r).sort().join()!==Object.keys(D.fields).sort().join()||!Object.values(r).every(v=>typeof v==='string')||!Object.hasOwn(D.metrics,r.metric)||!D.ops.includes(r.op)||!['必须','偏好'].includes(r.kind)||!['','原胶','配方试样','交联试片','界面'].includes(r.layer))throw Error('条件字段无效');
 }
 const cc=compileD(D,c),bounds={};
 if(t.rules.length!==cc.rules.length||!Array.isArray(t.weights)||!['ideal','sum'].includes(t.method)||![1,2,3].includes(t.k))throw Error('参数不匹配');
 cc.rules.forEach((r,i)=>{if(['>','>=','<','<=','=','目标'].includes(r.op))bounds[i]=Number(t.rules[i].value)});
 let check=C2.evaluate({...D,cases:[cc]},0,{bounds,k:t.k,method:t.method,weights:t.weights});
 const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 if(!same(check.rows,t.rows)||!same(check.objectives,t.objectives)||!same(check.rules.map(r=>r.allowed),t.rules.map(r=>r.allowed))||check.trials!==t.trials||check.seed!==t.seed)throw Error('样品、得分或证据复算不一致');
 for(let [i,r] of Object.entries(doc.evidence||{}))if(!Object.hasOwn(E,i)||!same(r,E[i]))throw Error('证据记录变化');
 const ids=new Set(check.rows.flatMap(r=>[...r.details.flatMap(v=>[...v.ids,...v.reviews.flatMap(q=>q.ids)]),...r.parts.flatMap(v=>v.ids)]));
 if([...ids].some(i=>!doc.evidence?.[i]))throw Error('证据附件不全');
 let j=D.cases.findIndex(x=>same(x.card,c));
 if(j<0){j=D.cases.push(cc)-1;$('case').add(new Option(cc.title+' · 回放',j))}
 $('case').selectedIndex=j;presetD();
 $('method').value=t.method;$('k').value=t.k;
 for(let n of document.querySelectorAll('#bounds input'))n.value=bounds[n.dataset.i];
 for(let n of document.querySelectorAll('#weights input'))n.value=t.weights[n.dataset.i];
 compute();return j;
}
$('restoreD').onchange=async function(){
 let file=this.files[0];this.value='';if(!file)return;
 const rev=revisionD;
 try{
 if(file.size>12000000)throw Error('文件超过 12 MB');
 let doc=JSON.parse(await file.text());if(rev!==revisionD)throw Error('当前需求已修改，请重新选择文件');
 replayD(doc);$('restoreMsg').textContent='复算一致，已恢复条件和排序参数。历史日志不合并。';
 }catch(e){$('restoreMsg').textContent='未载入，保留当前结果。'+e.message}
};
