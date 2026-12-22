// node compose.mjs [n ...]  : art/<n>.png + slides.json -> out/<nn>.png (2160x2700)
// node compose.mjs --samples: mock-ups on existing Lights Out frames -> samples/
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const D=path.dirname(fileURLToPath(import.meta.url)), F=path.join(D,'../../assets/fonts');
const slides=JSON.parse(fs.readFileSync(D+'/slides.json'));
// bubble placement per picture, tuned once the art exists: x,y = bubble centre, tx,ty = tail tip (1080x1350 space)
const place=fs.existsSync(D+'/place.json')?JSON.parse(fs.readFileSync(D+'/place.json')):{};
const uri=p=>`data:${p.endsWith('png')?'image/png':p.endsWith('ttf')?'font/ttf':'image/jpeg'};base64,${fs.readFileSync(p).toString('base64')}`;
const font=(n,f)=>`@font-face{font-family:'${n}';src:url(${uri(path.join(F,f))});font-weight:300 900}`;
const css=font('Fig','Figtree.ttf')+font('Young','YoungSerif-Regular.ttf')+font('AQ','AmiriQuran-Regular.ttf')+`
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Fig;background:#111}
.art{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.shade{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(transparent,rgba(16,10,4,.86) 45%)}
.cap{position:absolute;left:80px;right:80px;bottom:70px;color:#fff6e4;font-size:44px;line-height:1.28;font-weight:600;text-align:center;text-wrap:balance}
.bub{position:absolute;transform:translate(-50%,-50%);max-width:640px;width:max-content;padding:34px 48px;font-size:50px;line-height:1.18;font-weight:700;text-align:center;text-wrap:balance;color:#2a1a0c}
svg{position:absolute;inset:0}
.verse{position:absolute;left:70px;right:70px;bottom:64px;text-align:center;color:#fff}
.ar{font-family:AQ;direction:rtl;font-size:66px;line-height:1.95;color:#ffe9b8;text-wrap:balance}
.en{font-size:40px;line-height:1.3;font-weight:600;margin-top:10px;text-wrap:balance}
.ref{font-size:27px;font-weight:600;color:#f0d79e;margin-top:14px}
.ans{position:absolute;left:80px;right:80px;top:64px;background:#fff4d6;border:4px solid #d6a23c;border-radius:26px;padding:28px 40px 24px;text-align:center;color:#4a2f08}
.ans b{font-family:Young;font-weight:400;font-size:46px;line-height:1.22;display:block;text-wrap:balance}.ans i{font-style:normal;font-size:26px;font-weight:600;color:#7d5715;display:block;margin-top:12px}
.lead{font-size:28px;font-weight:700;color:#7d5715;margin-bottom:8px}
.ttl{position:absolute;top:80px;left:60px;right:60px;text-align:center;font-family:Young;font-size:118px;line-height:1.02;color:#fff4d6;text-shadow:0 4px 30px rgba(0,0,0,.6)}`;
function html(s,art,pos){
 let h=`<style>${css}</style><img class="art" style="object-position:${pos.crop||'center'}" src="${uri(art)}">`;
 if(s.n===1) h+=`<div class="ttl">He Answers You</div>`;
 if(s.answer) h+=`<div class="ans"><div class="lead">${s.verse?'Allah says:':'Allah says in a hadith qudsi:'}</div><b>${s.answer.text}</b><i>${s.answer.src}</i></div>`;
 if(s.verse) h+=`<div class="shade" style="height:${s.caption?700:620}px"></div><div class="verse"><div class="ar" lang="ar">${s.verse.ar}</div><div class="en">${s.verse.en}</div><div class="ref">Al-Fatihah 1:${s.verse.num}${s.caption?`</div><div class="en" style="font-size:34px;color:#ffe9b8">${s.caption}`:''}</div></div>`;
 else if(s.caption) h+=`<div class="shade" style="height:380px"></div><div class="cap">${s.caption}</div>`;
 if(s.bubble){const p={x:540,y:210,tx:540,ty:480,...pos};
  h+=`<svg id="bs" width="1080" height="1350"></svg><div class="bub" id="b" style="left:${p.x}px;top:${p.y}px;${s.bubble.kind==='whisper'?'font-style:italic;color:#fff':''}">${s.bubble.text}</div>
  <script>{const b=document.getElementById('b'),bs=document.getElementById('bs'),r=b.getBoundingClientRect(),k='${s.bubble.kind}',f=k==='whisper'?'#6b3fa0':'#fffdf7',st=k==='whisper'?'#d9c2ff':'#2a1a0c';
  const cx=${p.x},cy=${p.y},tx=${p.tx},ty=${p.ty},rx=Math.min(48,r.height/2);let o='';
  if(k==='thought'){o=[[.55,24],[.78,15],[.96,9]].map(([t,q])=>{const ey=cy+(ty>cy?1:-1)*r.height/2;return \`<circle cx="\${cx+(tx-cx)*t}" cy="\${ey+(ty-ey)*t}" r="\${q}" fill="\${f}" stroke="\${st}" stroke-width="5"/>\`}).join('')+\`<rect x="\${r.x}" y="\${r.y}" width="\${r.width}" height="\${r.height}" rx="\${r.height/2}" fill="\${f}" stroke="\${st}" stroke-width="5"/>\`}
  else{const e=ty>cy?r.bottom:r.top,d=ty>cy?-4:4,bx=Math.max(r.x+90,Math.min(r.right-90,cx+(tx-cx)*.35));
   o=\`<rect x="\${r.x}" y="\${r.y}" width="\${r.width}" height="\${r.height}" rx="\${rx}" fill="\${f}" stroke="\${st}" stroke-width="5"/><path d="M\${bx-30} \${e} L\${tx} \${ty} L\${bx+30} \${e}" fill="\${f}" stroke="\${st}" stroke-width="5" stroke-linejoin="round"/><path d="M\${bx-34} \${e+2*d} L\${bx-28} \${e+.6} L\${bx+28} \${e+.6} L\${bx+34} \${e+2*d}Z" fill="\${f}"/>\`}
  bs.innerHTML=o}</script>`}
 return h}
const a=process.argv.slice(2); let jobs;
if(a[0]==='--samples'){const L=path.join(D,'../../assets/episodes/lights-out/');const S=n=>slides[n-1];
 jobs=[[S(5),L+'p9.png',{x:400,y:170,tx:560,ty:330,crop:'top'},'sample-speech'],[S(12),L+'p10.png',{crop:'top'},'sample-verse']]}
else{jobs=slides.filter(s=>(!a.length||a.includes(String(s.n)))&&fs.existsSync(`${D}/art/${s.n}.png`)).map(s=>[s,`${D}/art/${s.n}.png`,place[s.n]||{},String(s.n).padStart(2,'0')])}
const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
for(const [s,art,pos,name] of jobs){await pg.setContent(html(s,art,pos));await pg.evaluate(()=>document.fonts.ready);
 const o=`${D}/${a[0]==='--samples'?'samples':'out'}/${name}.png`;await pg.screenshot({path:o});console.log(o)}
await b.close();
