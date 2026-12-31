// Pictures of the flowchart.   node draw.js outdir font.woff2 name:x,y,w,h[,scale] ...
const fs=require('fs'),{chromium}=require('playwright');const MAIN=require.main===module,[out,font,...crops]=MAIN?process.argv.slice(2):[0,__dirname+'/../preview/fonts/Inter-Variable.woff2'];
const A=JSON.parse(fs.readFileSync(__dirname+'/all.json')),M=Object.fromEntries(A.map(e=>[e.id,e]));
const F={gray:'#ece9e4',blue:'#bfdcf7',orange:'#ffc48a',yellow:'#ffe58a',green:'#b5e3b8'},Z={small:14,body:16,large:28,title:48,huge:96};
const md=t=>t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\*(.+?)\*/g,'<i>$1</i>').replace(/^- /gm,'•  ').replace(/\n/g,'<br>');
const c=e=>Array.isArray(e)?{x:e[0],y:e[1],w:0,h:0,p:1}:M[e],X=b=>b.x+b.w/2,Y=b=>b.y+b.h/2;
let sv='',lab='',h='',cn='';
for(const e of A){const s=`left:${e.x}px;top:${e.y}px;`;
 if(e.type=='container')cn+=`<div style="${s}width:${e.w}px;height:${e.h}px;border:1.5px solid #cfc8bd;border-radius:20px;background:rgba(255,255,255,.55);box-sizing:border-box"></div><div style="left:${e.x+4}px;top:${e.y-26}px;font-size:15px;color:#5d554a;white-space:nowrap">${md(e.text)}</div>`;
 if(e.type=='text'){const v=e.text||e.placeholder;h+=`<div style="${s}${e.wrap?`width:${e.wrap}px;`:'white-space:nowrap;'}font-size:${Z[e.size]}px;font-weight:${e.size=='body'?450:650};${e.text?'':'color:#8b8377;'}">${md(v)}</div>`}
 if(e.type=='shape'){const d=e.kind=='diamond';if(d)sv+=`<polygon points="${X(e)},${e.y} ${e.x+e.w},${Y(e)} ${X(e)},${e.y+e.h} ${e.x},${Y(e)}" fill="#ece9e4"/>`;
  h+=`<div class="b" style="${s}width:${e.w}px;height:${e.h}px;font-size:${Z[e.size]}px;${e.size=='title'?'font-weight:650;':''}${d?'':`background:${F[e.color]};border-radius:18px;`}text-align:${e.textAlign||'center'};justify-content:${e.textAlign=='left'?'flex-start':'center'}"><span>${md(e.text)}</span></div>`}
 if(e.type=='table'){const C=Object.values(e.cols),R=Object.values(e.rows);h+=`<table style="${s}width:${C.reduce((a,b)=>a+b.w,0)}px">${R.map((r,j)=>`<tr>${C.map((k,i)=>`<td style="width:${k.w}px;${j&&i?'':'font-weight:650'}">${md(r['c'+(i+1)])}</td>`).join('')}</tr>`).join('')}</table>`}
 if(e.type=='arrow'){const a=c(e.from),b=c(e.to);let p;
  if(e.bends){const [k,n]=e.bends;if(k=='v'){const l=Y(a)+n;p=[[X(a),n>0?a.y+a.h:a.y],[X(a),l],[X(b),l],[X(b),l<Y(b)?b.y:b.y+b.h]]}else{const l=X(a)+n;p=[[n>0?a.x+a.w:a.x,Y(a)],[l,Y(a)],[l,Y(b)],[l<X(b)?b.x:b.x+b.w,Y(b)]]}}
  else if(e.fromSide=='bottom'&&/left|right/.test(e.toSide))p=[[X(a),a.y+a.h],[X(a),Y(b)],[e.toSide=='left'?b.x:b.x+b.w,Y(b)]];else if(e.fromSide=='bottom')p=[[X(a),a.y+a.h],[X(b),b.y]];else if(e.fromSide=='top')p=[[X(a),a.y],[X(b),b.y+b.h]];
  else{const x0=a.x+a.w,x1=b.x,m=(x0+x1)/2;p=[[x0,Y(a)],[m,Y(a)],[m,Y(b)],[x1,Y(b)]]}
  sv+=`<polyline points="${p.map(q=>q.join()).join(' ')}" fill="none" stroke="#3a342c" stroke-width="2.2" stroke-linejoin="round" marker-end="url(#a)"/>`;
  if(e.label){let q=[p[0],p[1]],L=-1;for(let i=1;i<p.length;i++){const d=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);if(d>L){L=d;q=[p[i-1],p[i]]}}lab+=`<div style="left:${(q[0][0]+q[1][0])/2}px;top:${(q[0][1]+q[1][1])/2}px;transform:translate(-50%,-50%);background:#f7f4ee;padding:1px 7px;border-radius:8px;font-size:15px;font-weight:600;white-space:nowrap">${e.label}</div>`}}}
const html=`<style>@font-face{font-family:I;src:url(data:font/woff2;base64,${fs.readFileSync(font).toString('base64')});font-weight:100 900}body{margin:0;background:#f7f4ee;font-family:I;color:#1d1914;line-height:1.35}div,table{position:absolute}.b{display:flex;align-items:center;box-sizing:border-box;padding:8px 18px}td{padding:9px 12px;border-bottom:1px solid #d8d1c5;font-size:16px;vertical-align:top}table{border-collapse:collapse;background:#fff}</style><div id="w" style="width:5100px;height:5700px;left:80px;top:80px">
<div>${cn}</div><svg width="5100" height="5700" style="position:absolute;left:0;top:0" overflow="visible"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#3a342c"/></marker></defs>${sv}</svg><div>${h}</div><div>${lab}</div></div>`;
module.exports={html};
if(MAIN)(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1000,height:800},deviceScaleFactor:1});fs.mkdirSync(out,{recursive:true});
 await p.setContent(html);await p.evaluate(()=>document.fonts.ready);
 const bad=await p.evaluate(()=>[...document.querySelectorAll('.b')].filter(d=>d.firstChild.offsetHeight>d.clientHeight-14||d.firstChild.scrollWidth>d.clientWidth).map(d=>d.innerText.slice(0,40)));console.log('tight blocks:',bad);
 for(const k of crops){const [n,r]=k.split(':'),[x,y,w,H,s=1]=r.split(',').map(Number);const q=await b.newPage({viewport:{width:Math.round(w*s),height:Math.round(H*s)},deviceScaleFactor:1});await q.setContent(html+`<style>body{zoom:${s}}#w{left:${80-x}px!important;top:${80-y}px!important}</style>`);await q.evaluate(()=>document.fonts.ready);await q.screenshot({path:`${out}/${n}.png`});await q.close()}
 await b.close()})();
