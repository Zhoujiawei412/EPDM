const d=require('../taskD/D2快照.json'),compile=require('../taskD/compiler.cjs'),c=require('../taskD/engine.js');
let items=JSON.parse(require('fs').readFileSync(0,'utf8'));
let output=items.map(({card,hide=[]})=>{
 try{
 let a=compile(d,card),rows=c.evaluate({...d,cases:[a]},0,{hide}).rows;
 return {out:[...new Set(rows.filter(t=>t.group==='逐项有据').map(t=>t.grade))].sort(),status:Object.fromEntries(rows.map(t=>[t.grade,t.group==='排除'?'N':t.group==='逐项有据'?'Y':'U']))}
 }catch(e){return {out:[],error:e.message}}
});
process.stdout.write(JSON.stringify(output))
