// The panels as one web page, for Figma.   node panel_page.js out.html name name ...
const fs=require('fs'),U=require('../build/make_ui.js');const [out,...names]=process.argv.slice(2);
const css=U.css.replace('font-family:I;','font-family:Inter;').replace('body{font-family:I','body{font-family:Inter');
const strip=h=>h.replace(/ data-(off|on|cls|still)="[^"]*"| data-still=1/g,'').replace(/ data-id="([^"]*)"/g,' aria-label="$1"');
fs.writeFileSync(out,`<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Panels</title><style>${css}.gl svg{width:100%;height:100%}.gl svg *{fill:#fff}.g i{border:3.5px solid rgba(255,255,255,.6);box-shadow:none!important;box-sizing:border-box}.g.on i{border:0}body{display:flex;flex-direction:column;gap:80px;padding:80px;background:#fff}.p{flex:none}</style></head><body>${names.map(n=>strip(U.html(U.C.panels[n]).replace('<div class=p>',`<div class="p" id="${n}" aria-label="${n}">`))).join('\n')}</body></html>`);
