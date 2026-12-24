process.chdir(require('path').resolve(__dirname,'..'))
const fs=require('fs'),path=require('path'),{pathToFileURL,fileURLToPath}=require('url'),{chromium}=require('playwright')
;(async()=>{
const {marked}=await import(pathToFileURL(require.resolve('marked')))
const md=f=>marked.parse(fs.readFileSync(f,'utf8'))
let nav='',i=0
const body=md('实验总报告.md').replace(/<h([23])>(.*?)<\/h\1>/g,(_,n,h)=>{
 i++;nav+='<a class="l'+n+'" href="#s'+i+'">'+h+'</a>';return '<h'+n+' id="s'+i+'">'+h+'</h'+n+'>'})
const out='实验总报告.html'
fs.writeFileSync(out,`<!doctype html><html lang="zh"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>EPDM 实验总报告</title><style>body{font:16px/1.85 "Microsoft YaHei",sans-serif;color:#1a3148;margin:0}main{max-width:980px;margin:0 auto;padding:3vw 5vw 6vw 330px;overflow-wrap:anywhere}aside{position:fixed;inset:0 auto 0 0;width:255px;background:#f1f6fa;padding:18px;overflow:auto}aside a{display:block;padding:5px;font-size:14px;line-height:1.5}.l2{font-weight:bold;color:#193854;margin-top:1em}a{color:#056b7c;text-decoration:none}a:hover{text-decoration:underline}img{max-width:100%;max-height:78vh;display:block;margin:auto}table{border-collapse:collapse;font-size:14px}th,td{border:1px solid #ccdbe5;padding:7px}th,blockquote,pre{background:#eff6fa}blockquote,pre{padding:16px;margin:1em 0;white-space:pre-wrap}h2{border-bottom:2px solid #248595;margin-top:2em}h3{margin-top:2em}h1,h2,h3{line-height:1.45}li{margin-bottom:8px}@media(max-width:900px),print{aside{display:none}main{padding:4vw}table{display:block;overflow:auto}}</style><aside><a href="打开检索工具.html">打开检索工具 ↗</a>${nav}</aside><main>${body}</main></html>`)
const b=await chromium.launch({channel:'msedge',headless:true})
try{
const p=await b.newPage()
for(const f of [out,'打开检索工具.html']){
await p.goto(pathToFileURL(path.resolve(f)).href)
console.log(f,await p.evaluate(()=>[document.images.length,[...document.images].filter(i=>!i.naturalWidth).length,document.body.scrollWidth,innerWidth]))
const links=await p.evaluate(()=>[...document.links].map(a=>a.href))
console.log(links.length,links.filter(l=>l.startsWith('file:')&&!fs.existsSync(fileURLToPath(l))).slice(0,10))
}
}finally{await b.close()}
})()
