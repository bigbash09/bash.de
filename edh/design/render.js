// node render.js outdir imgdir font.woff2 [names]  -> one picture per screen
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const S=require('./board');const [,,O,IM,F,only]=process.argv;
(async()=>{const b=await chromium.launch();const names=Object.keys(S).filter(k=>!only||only.split(',').includes(k));fs.mkdirSync(O,{recursive:true});
 await Promise.all([0,1,2].map(async k=>{for(let i=k;i<names.length;i+=3){const n=names[i],s=S[n],w=s.w||1600,h=s.h||1000,p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:2});
 const html=`<!doctype html><meta charset=utf-8><style>@font-face{font-family:Inter;src:url(file://${F});font-weight:100 900}body{margin:0;font-family:Inter;-webkit-font-smoothing:antialiased}.t tbody tr:last-child>*{border-bottom:0!important}</style><div style="position:relative;width:${w}px;height:${h}px;overflow:hidden;color:#fff;font-family:Inter">${s.b().replace(/IMG:/g,'file://'+IM+'/')}</div>`;
 const f=path.join(O,n+'.html');fs.writeFileSync(f,html);await p.goto('file://'+f);await p.evaluate(()=>Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())]));await p.waitForTimeout(500);
 const bad=await p.evaluate(()=>[...document.querySelectorAll('div,button,span')].filter(e=>e.scrollHeight>e.clientHeight+3&&e.clientHeight>20&&getComputedStyle(e).overflow!='hidden'&&e.style.height).map(e=>e.scrollHeight-e.clientHeight+' '+e.textContent.slice(0,40)));if(bad.length)console.log(n,'OVER',bad.slice(0,4));
 await p.screenshot({path:path.join(O,n+'.png')});await p.close()}}));await b.close()})();
