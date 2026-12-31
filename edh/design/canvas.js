// node canvas.js outdir  -> the same screens as artboards for the review canvas
const fs=require('fs'),path=require('path');const S=require('./board'),U=require('./urls.json'),O=path.join(process.argv[2],'project');fs.mkdirSync(O,{recursive:true});
const R=[['The gallery',['welcome','welcome_light','signin','worlds']],['The lesson',['lesson','explore','make','check','results']],['The Adinkra lesson, from your video and paper',['ad_lesson','ad_discover','ad_understand','ad_make','ad_reflect']],['Adinkra: plan and fact check',['ad_plan','ad_facts']],['Mark, lesson plan and results',['logo','flow','teacher']]];
const N={welcome:'Main',welcome_light:'WelcomeLight',signin:'SignIn',worlds:'Worlds',lesson:'Lesson',explore:'Explore',make:'Make',check:'Check',results:'Results',ad_lesson:'AdinkraLesson',ad_discover:'Adinkra',ad_understand:'AdinkraUnderstand',ad_make:'AdinkraMake',ad_reflect:'AdinkraReflect',ad_plan:'AdinkraPlan',ad_facts:'AdinkraFacts',logo:'Mark',flow:'HowItWorks',teacher:'Teacher'};
const J={v:3,createdOnFiles:{v:1,at:new Date().toISOString().slice(0,19)+'Z'},title:'Experiential Design History: new UI and lesson flow',launch:{view:'canvas'},pages:[],boards:{},order:[],notes:{},designSystems:[]};let y=0;
R.forEach(([t,l],k)=>{let x=0,H=0;l.forEach(n=>{const s=S[n],w=s.w||1600,h=s.h||1000,f=N[n]+'.dc.html';J.boards[f]={x,y,w,h,title:s.t};J.order.push(f);x+=w+80;H=Math.max(H,h);
 const body=s.b().replace(/IMG:([\w.]+)/g,(_,i)=>{if(!U[i])throw i;return '/_blob/'+U[i]});
 fs.writeFileSync(path.join(O,f),`<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>${s.t}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,100..900&amp;display=swap">
<style>
body{margin:0}
a{color:#1f63b5}a:hover{color:#17498a}
.t{border-collapse:separate;border-spacing:0;overflow:clip}
.t tbody tr:last-child td,.t tbody tr:last-child th{border-bottom:0!important}
</style>
</helmet>
<div style="position:relative;width:${w}px;height:${h}px;overflow:hidden;color:#fff;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased">${body}</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":${w},"height":${h}}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
`)});J.notes['t'+k]={x:0,y:y-250,text:t,kind:'title1',maxW:x-80};y+=H+440});
fs.writeFileSync(path.join(O,'canvas.json'),JSON.stringify(J,null,1));
