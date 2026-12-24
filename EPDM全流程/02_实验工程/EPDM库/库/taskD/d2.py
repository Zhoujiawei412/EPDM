from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
def read(name):return (P/name).read_text(encoding='utf-8-sig')
def write(name,s):(P/name).write_text(s,encoding='utf8')
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
page=read('D1离线选型.html')
d=json.loads(read('snapshot.json'))
assert hashlib.sha256((P/'D1离线选型.html').read_bytes()).hexdigest()==json.loads(read('D1验收.json'))['html']
def edit(old,new):
    global page
    if old not in page:raise ValueError(old)
    page=page.replace(old,new)
form=read('form.js')
new=form.replace('const m=r.metric,op=r.op,u=D.metrics[m][1];',"""const m=r.metric,op=r.op,u=D.metrics[m][1];
   if(m==='mooney_value'&&r.ml&&!['1+4','1+8'].includes(r.ml)||m!=='mooney_value'&&r.ml)throw Error('门尼程序不适用');
   if((r.ageC||r.hours)&&!m.startsWith('aged')||r.pressure&&!['breakdown','delta_v'].includes(m))throw Error('工况与指标不匹配');
   if(op==='目标'&&r.kind!=='偏好'||op!=='区间'&&r.upper||!D.ops.slice(1,8).includes(op)&&r.value)throw Error('请检查比较符和数值');
""").replace("if(!Number.isFinite(value))","if(!Number.isFinite(value)||value===0&&+a!==0)")
new=new.replace("try{\n  let c=compileD(D,draftD);","try{\n  let c=compileD(D,draftD);")
edit(form,new)
compiler=new[new.index('const onlineD='):new.index('function editD()')].replace("location.protocol==='http:'","false")
write('compiler.cjs','module.exports=(D,input)=>{\n'+compiler+'\nreturn compileD(D,input)};\n')
d['compiler']=sha(new)
d['version']='C2 / D2'
edit(read('snapshot.json'),json.dumps(d,ensure_ascii=False).replace('</','<\\/'))
edit('D1　','D2　')
edit('JSON.stringify({result:res,card:', 'JSON.stringify({compiler:D.compiler,result:res,card:')
edit('<div id="warnD"',"""<details><summary>导入 D2 结果并在本地重新计算</summary><p>只读取本版导出的 JSON。核对快照、样品、证据与分数后恢复条件。请先保存未导出的修改。</p><input type="file" accept=".json" id="restoreD" style="width:100%"><p id="restoreMsg" role="status"></p></details><div id="warnD" """)
edit('</script></html>',read('replay.js')+'</script></html>')
write('D2离线选型.html',page)
write('D2快照.json',json.dumps(d,ensure_ascii=False))
print(hashlib.sha256((P/'D2离线选型.html').read_bytes()).hexdigest())
