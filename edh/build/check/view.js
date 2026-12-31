// Look at the assembled Unity files the way the headset shaders draw them (same formulas, WebGL).   node view.js Room out.jpg x y z yaw pitch [fov] [dim] [hide,parts] [w h]
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const A=path.resolve(__dirname,'../../unity/Assets/EDH'),T=process.env.THREE_DIR;
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const page_=`<!doctype html><body style="margin:0;background:#000"><script type="importmap">{"imports":{"three":"/three/three.module.js"}}</script><script type="module">
import * as THREE from 'three';
const common=\`uniform samplerCube cube;uniform float cubeRange,exposure,ambient;
vec3 lin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 Cube(vec3 d,float l){return lin(textureLod(cube,d,l).rgb)*cubeRange;} float Lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 Tone(vec3 c){c=max(c*exposure,vec3(0.));mat3 a=transpose(mat3(.842479,.0784336,.0792237,.0423282,.878468,.0791661,.0423757,.0784336,.879143));mat3 b=transpose(mat3(1.19688,-.0980209,-.0990297,-.0528969,1.15190,-.0989612,-.0529716,-.0980435,1.15107));
vec3 x=clamp((log2(max(a*c,vec3(1e-6)))+12.47393)/16.5,0.,1.),x2=x*x,x4=x2*x2;x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;x=pow(max(x,vec3(0.)),vec3(1.18));float l=Lum(x);x=l+1.12*(x-l);return clamp(b*x,0.,1.);}
vec3 Spec(vec3 N,vec3 V,vec3 f0,float r,float o){float nv=clamp(dot(N,V),0.,1.);vec4 q=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;vec2 ab=vec2(-1.04,1.04)*a+q.zw;return Cube(reflect(-V,N),r*6.)*(f0*ab.x+ab.y)*o;}\`;
const vs='in vec3 position;in vec3 normal;in vec4 tangent;in vec2 uv;in vec2 lm;in float ao;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;out vec3 w,n;out vec4 t;out vec2 u,l;out float o;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=mat3(modelMatrix)*normal;t=vec4(mat3(modelMatrix)*tangent.xyz,tangent.w);u=uv;l=lm;o=ao;gl_Position=projectionMatrix*viewMatrix*p;}';
const fs_=\`precision highp float;in vec3 w,n;in vec4 t;in vec2 u,l;in float o;out vec4 frag;uniform vec3 cameraPosition;uniform sampler2D baseMap,bumpMap,bakedMap;uniform vec3 baseColor;uniform float rough,metal,bakedRange,strength;uniform vec4 lampPos;uniform vec3 lampCol;uniform vec3 sunDir,sunCol;\${common}
void main(){vec4 B=texture(baseMap,u);vec3 base=lin(B.rgb)*lin(baseColor);vec3 V=normalize(cameraPosition-w);
#ifdef UNLIT
frag=vec4(Tone(base*strength),1.);return;
#endif
#ifdef GLASS
vec3 g=normalize(n);g=dot(g,V)<0.?-g:g;float f=.04+.96*pow(1.-clamp(dot(g,V),0.,1.),5.);frag=vec4(Tone(Cube(reflect(-V,g),1.))*f+baseColor*.025,(.1+f)*.8);return;
#endif
#ifdef CUT
if(B.a<.5)discard;
#endif
vec3 G=normalize(n),N=G;
#ifdef BUMP
vec3 m=texture(bumpMap,u).xyz*2.-1.;vec3 bt=cross(G,t.xyz)*t.w;N=normalize(m.x*t.xyz+m.y*bt+m.z*G);
#endif
#ifdef BAKED
vec3 irr=lin(texture(bakedMap,l).rgb)*bakedRange;float oc=clamp(Lum(irr)/max(Lum(Cube(G,7.)),.02)*1.2,0.,1.);
#ifdef BUMP
irr*=clamp(Lum(Cube(N,6.))/max(Lum(Cube(G,6.)),.01),.5,1.6);
#endif
#else
vec3 irr=(Cube(N,7.)*ambient+sunCol*clamp(dot(N,sunDir),0.,1.))*o;float oc=o;
#endif
vec3 ld=lampPos.xyz-w;float r2=dot(ld,ld);irr+=lampCol*(lampPos.w*clamp(dot(N,ld)*inversesqrt(max(r2,1e-6)),0.,1.)/(.03+r2))*o;
frag=vec4(Tone(base*(1.-metal)*irr+Spec(N,V,mix(vec3(.04),base,metal),rough,oc)),1.);}\`;
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.outputColorSpace=THREE.LinearSRGBColorSpace;document.body.appendChild(R.domElement);
const L=new THREE.TextureLoader();async function tex(p,rep){for(const e of (p.includes('.')?['']:[p.includes('Normal')||p.includes('Tones')?'.png':'.jpg','.png'])){try{const t=await L.loadAsync(p+e);t.wrapS=t.wrapT=rep?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.anisotropy=8;t.premultiplyAlpha=false;return t}catch(e_){}}throw Error('no '+p)}
const white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
// three.js is right-handed: mirror z
const rooms={};
async function room(name,look){const b=await(await fetch('/A/Rooms/'+name+'.edhroom')).arrayBuffer(),dv=new DataView(b),n=dv.getInt32(8,true),d=JSON.parse(new TextDecoder().decode(new Uint8Array(b,12,n))),st=12+n;
 let U=look;if(!U){const c=await(await fetch('/A/Light/'+name+'.edhcube')).arrayBuffer(),cv=new DataView(c),N=cv.getInt32(4,true),M=cv.getInt32(8,true);let at=16;const faces=[];for(let f=0;f<6;f++)faces.push([]);for(let m=0;m<M;m++)for(let f=0;f<6;f++){const s=Math.max(N>>m,1);faces[f].push({data:new Uint8Array(c,at,s*s*4),width:s,height:s});at+=s*s*4}
  const C=new THREE.CubeTexture(faces.map(m=>{const t=new THREE.DataTexture(m[0].data,N,N);t.needsUpdate=true;return t}));C.mipmaps=[];for(let m=1;m<M;m++)C.mipmaps.push({image:faces.map(f=>({image:f[m]}))});C.format=THREE.RGBAFormat;C.type=THREE.UnsignedByteType;C.minFilter=THREE.LinearMipmapLinearFilter;C.magFilter=THREE.LinearFilter;C.generateMipmaps=false;C.flipY=false;C.colorSpace=THREE.NoColorSpace;C.needsUpdate=true;
  U={cube:{value:C},cubeRange:{value:cv.getFloat32(12,true)},exposure:{value:d.exposure},ambient:{value:d.ambient},lampPos:{value:new THREE.Vector4()},lampCol:{value:new THREE.Color()},sunDir:{value:new THREE.Vector3(...(d.sun||[0,0,0]).slice(0,3))},sunCol:{value:new THREE.Vector3(...(d.sun||[0,0,0,0,0,0]).slice(3))}};U.light=await(await fetch('/A/Light/'+name+'_light.json')).json()}
 const mats={},md=Object.fromEntries(d.materials.map(m=>[m.name,m]));
 async function mat(k,lm){const id=k+lm;if(mats[id])return mats[id];const m=md[k],df={};if(m.kind=='unlit')df.UNLIT=1;if(m.kind=='glass')df.GLASS=1;if(m.kind=='cutout')df.CUT=1;if(m.normal)df.BUMP=1;if(lm)df.BAKED=1;const s=x=>'/A/Textures/'+x.replace(/\\.[^.]+$/,'');
  return mats[id]=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:vs,fragmentShader:fs_,defines:df,transparent:m.kind=='glass',depthWrite:m.kind!='glass',side:m.kind=='glass'?THREE.DoubleSide:THREE.FrontSide,uniforms:{...U,baseMap:{value:m.base?await tex(s(m.base),1):white},bumpMap:{value:m.normal?await tex(s(m.normal),1):white},bakedMap:{value:lm?await tex('/A/Light/'+lm+'.png',0):white},bakedRange:{value:lm?U.light.maps.find(x=>x.name==lm).range:1},baseColor:{value:new THREE.Vector3(...m.color)},rough:{value:m.rough+(0.12-m.rough)*Math.min(m.coat||0,1)},metal:{value:m.metal},strength:{value:m.emission}}})}
 const g=new THREE.Group();g.info=d;g.U=U;let tri=0,calls=0;
 for(const m of d.meshes){const ib=new THREE.InterleavedBuffer(new Float32Array(b.slice(st+m.vo,st+m.vo+m.verts*44)),11),ge=new THREE.BufferGeometry();ge.setAttribute('position',new THREE.InterleavedBufferAttribute(ib,3,0));ge.setAttribute('normal',new THREE.InterleavedBufferAttribute(ib,3,3));ge.setAttribute('uv',new THREE.InterleavedBufferAttribute(ib,2,6));ge.setAttribute('lm',new THREE.InterleavedBufferAttribute(ib,2,8));ge.setAttribute('ao',new THREE.InterleavedBufferAttribute(ib,1,10));
  const I=[];for(const s of m.subs){ge.addGroup(I.length,s.count,ge.groups.length);const a=new Uint32Array(b.slice(st+s.io,st+s.io+s.count*4));for(const x of a){if(x>=m.verts)throw Error('bad index '+m.name);I.push(x)}tri+=s.count/3;calls++}ge.setIndex(I);
  const f=ib.array,V=m.verts,ta=new Float32Array(V*3),bi=new Float32Array(V*3),tg=new Float32Array(V*4);for(let i=0;i<I.length;i+=3){const [p,q,r]=[I[i]*11,I[i+1]*11,I[i+2]*11];const e1=[0,1,2].map(k=>f[q+k]-f[p+k]),e2=[0,1,2].map(k=>f[r+k]-f[p+k]),a=f[q+6]-f[p+6],b_=f[q+7]-f[p+7],c=f[r+6]-f[p+6],h=f[r+7]-f[p+7],D=a*h-c*b_;if(Math.abs(D)<1e-12)continue;for(const v of[I[i],I[i+1],I[i+2]])for(let k=0;k<3;k++){ta[v*3+k]+=(e1[k]*h-e2[k]*b_)/D;bi[v*3+k]+=(e2[k]*a-e1[k]*c)/D}}
  for(let i=0;i<V;i++){const N=new THREE.Vector3(f[i*11+3],f[i*11+4],f[i*11+5]),t=new THREE.Vector3(ta[i*3],ta[i*3+1],ta[i*3+2]);t.addScaledVector(N,-t.dot(N)).normalize();const w=new THREE.Vector3().crossVectors(N,t).dot(new THREE.Vector3(bi[i*3],bi[i*3+1],bi[i*3+2]))<0?-1:1;tg.set([t.x,t.y,t.z,w],i*4)}ge.setAttribute('tangent',new THREE.BufferAttribute(tg,4));
  const o=new THREE.Mesh(ge,await Promise.all(m.subs.map(s=>mat(s.mat,m.lightmap||''))));o.name=m.name;o.position.set(...m.pos);o.quaternion.set(...m.rot);o.frustumCulled=false;g.add(o)}
 g.stats=name+': '+d.meshes.length+' parts, '+tri+' triangles, '+calls+' draw calls';return g}
window.shot=async j=>{let g=rooms[j.room]||(rooms[j.room]=await room(j.room));const s=new THREE.Scene();s.add(g);s.background=new THREE.Color(...(j.room=='Hub'?[.80,.86,.92]:[.72,.79,.87]));const keep=[];
 for(const o of g.children){keep.push([o,o.visible,o.position.clone(),o.quaternion.clone()]);if((j.hide||[]).some(h=>o.name.startsWith(h)))o.visible=false}
 if(j.common){const c=rooms['C'+j.room]||(rooms['C'+j.room]=await room('Common',g.U));s.add(c);window.common=c;for(const o of c.children)o.visible=false}
 if(j.code)new Function('g','c','THREE',j.code)(Object.assign(g,{part:n=>g.children.find(o=>o.name==n),point:n=>g.info.points.find(p=>p.name==n)}),window.common,THREE);
 for(const p of j.panels||[]){const t=await tex('/A/Resources/EDH/ui/'+p.img+'.png',0);t.colorSpace=THREE.NoColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(p.w,p.w*t.image.height/t.image.width),new THREE.MeshBasicMaterial({map:t,transparent:true,side:THREE.DoubleSide,depthTest:!p.top,color:p.tint?new THREE.Color(...p.tint):0xffffff,opacity:p.alpha||1}));const h=new THREE.Group();h.position.set(...p.pos);h.rotation.y=(p.yaw||0)*Math.PI/180;if(p.flat)m.rotation.x=-Math.PI/2;if(p.turn)m.rotation.z=p.turn*Math.PI/180;if(p.h)m.scale.y=p.h/(p.w*t.image.height/t.image.width);m.renderOrder=p.flat?1:2;h.add(m);s.add(h)}
 const root=new THREE.Group();const c=new THREE.PerspectiveCamera(j.fov||70,j.w/j.h,.05,200);c.position.set(...j.pos);
 // unity camera looks +Z; three looks -Z: turn the camera round and mirror the picture instead
 c.rotation.order='YXZ';c.rotation.set(-(j.pitch||0)*Math.PI/180,(j.yaw+180)*Math.PI/180,0);c.updateMatrixWorld();c.updateProjectionMatrix();
 g.U.lampPos.value.set(...(j.lamp?[...j.lamp.pos,j.lamp.strength]:[0,0,0,0]));if(j.lamp)g.U.lampCol.value.setRGB(...j.lamp.colour,THREE.LinearSRGBColorSpace);const old=g.U.exposure.value;g.U.exposure.value=old*(j.dim||1);R.setPixelRatio(2);R.setSize(j.w,j.h);R.render(s,c);R.domElement.style.transform='scaleX(-1)';g.U.exposure.value=old;for(const [o,v,p,q] of keep){o.visible=v;o.position.copy(p);o.quaternion.copy(q)}return g.stats};
window.ready=1;</script>`;
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1000,height:640}});p.on('console',m=>{if(m.type()=='error'||m.text().includes('THREE'))console.log(m.text().slice(0,600))});p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));
await p.route('**/*',r=>{const u=new URL(r.request().url()).pathname;const f=u=='/'?null:u.startsWith('/three/')?T+u.slice(6):u.startsWith('/A/')?A+decodeURIComponent(u.slice(2)):0;if(f===null)return r.fulfill({contentType:'text/html',body:page_});if(!f||!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({body:fs.readFileSync(f),contentType:f.endsWith('.js')?'text/javascript':f.endsWith('.png')?'image/png':f.endsWith('.jpg')?'image/jpeg':'application/octet-stream'})});
await p.goto('http://localhost/');await p.waitForFunction('window.ready',null,{timeout:20000});
for(const j of jobs){j.w=j.w||1000;j.h=j.h||640;const s=await p.evaluate(j=>window.shot(j),j);await p.locator('canvas').screenshot({path:j.out,type:'jpeg',quality:88});console.log(j.out.split('/').pop(),s)}await b.close()})().catch(e=>{console.log('FAILED',e.message.slice(0,500));process.exit(1)});
