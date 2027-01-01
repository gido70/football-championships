import json,sys
FONT='''@font-face{font-family:Alx;font-weight:400;src:url(file:///tmp/fnt/node_modules/@fontsource/alexandria/files/alexandria-arabic-400-normal.woff2);unicode-range:U+0600-06FF,U+FB50-FEFF}
@font-face{font-family:Alx;font-weight:400;src:url(file:///tmp/fnt/node_modules/@fontsource/alexandria/files/alexandria-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+2190-21FF,U+00D7,U+2022}
@font-face{font-family:Alx;font-weight:700;src:url(file:///tmp/fnt/node_modules/@fontsource/alexandria/files/alexandria-arabic-700-normal.woff2);unicode-range:U+0600-06FF,U+FB50-FEFF}
@font-face{font-family:Alx;font-weight:700;src:url(file:///tmp/fnt/node_modules/@fontsource/alexandria/files/alexandria-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2190-21FF,U+00D7,U+2022}
@font-face{font-family:Alx;font-weight:800;src:url(file:///tmp/fnt/node_modules/@fontsource/alexandria/files/alexandria-arabic-800-normal.woff2);unicode-range:U+0600-06FF,U+FB50-FEFF}
@font-face{font-family:Alx;font-weight:800;src:url(file:///tmp/fnt/node_modules/@fontsource/alexandria/files/alexandria-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+2190-21FF,U+00D7,U+2022}
@font-face{font-family:Ami;font-weight:700;src:url(file:///tmp/fnt/node_modules/@fontsource/amiri/files/amiri-arabic-700-normal.woff2)}
@font-face{font-family:Ami;font-weight:700;src:url(file:///tmp/fnt/node_modules/@fontsource/amiri/files/amiri-latin-700-normal.woff2);unicode-range:U+0000-00FF}'''
CSS='''*{box-sizing:border-box;margin:0}
html,body{width:1920px;height:1080px;overflow:hidden;background:#081a2b}
#stage{position:fixed;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:radial-gradient(ellipse at 30% 0%,#2a6a9c 0,#164a72 40%,#0c2c48 75%,#071a2c 100%)}
body{font-family:Alx,sans-serif;color:#f4f7fb;background:radial-gradient(ellipse at 30% 0%,#2a6a9c 0,#164a72 40%,#0c2c48 75%,#071a2c 100%)}
.rays{position:absolute;inset:-40%;background:repeating-conic-gradient(from 0deg at 30% 45%,#ffffff06 0 6deg,transparent 6deg 14deg)}
.wm{position:absolute;right:-120px;bottom:-160px;width:760px;opacity:.05}
.brand{position:absolute;top:42px;right:70px;display:flex;align-items:center;gap:16px;z-index:5}
.brand img{height:78px}.brand b{font-family:Ami;font-size:32px;color:#f6e3a6;display:block}.brand small{font-size:18px;color:#a9c0d6}
.sc{position:absolute;inset:0;opacity:0}
.phone{position:absolute;left:360px;top:46px;transform:scale(.86);transform-origin:top left;width:446px;height:934px;border-radius:64px;background:linear-gradient(145deg,#2b3440,#0c1117);padding:20px;box-shadow:0 40px 90px #000a,inset 0 0 0 2px #ffffff22}
.phone:after{content:"";position:absolute;top:30px;left:50%;width:120px;height:30px;margin-left:-60px;border-radius:20px;background:#05080c}
.scr{position:relative;width:406px;height:894px;border-radius:46px;overflow:hidden;background:#123}
.scr img.p{position:absolute;left:0;top:0;width:406px;will-change:transform}
.scr img.nav{position:absolute;left:0;bottom:0;width:406px}
.tap{position:absolute;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:5px solid #fff;background:#ffffff40;box-shadow:0 0 0 4px #e4ba63;opacity:0}
.zoom{position:absolute;border:5px solid #e4ba63;border-radius:18px;box-shadow:0 0 0 2000px #0006,0 0 30px #e4ba63;opacity:0}
.txt{position:absolute;right:130px;top:250px;width:860px;text-align:right}
.k{display:inline-block;font-size:24px;font-weight:800;color:#0c2c48;background:#e4ba63;border-radius:30px;padding:6px 22px;margin-bottom:26px}
.t{font-size:78px;font-weight:800;line-height:1.25;color:#fff;text-shadow:0 4px 0 #0006}
.t em{font-style:normal;color:#f6e3a6}
.pts{margin-top:34px;display:flex;flex-direction:column;gap:18px}
.pt{font-size:34px;color:#dce8f3;display:flex;gap:16px;align-items:center;opacity:0}
.pt b{display:inline-grid;place-items:center;min-width:52px;height:52px;border-radius:50%;background:#ffffff18;border:2px solid #e4ba63;color:#f6e3a6;font-size:26px}
.cap{position:absolute;left:210px;right:210px;bottom:40px;margin:0 auto;width:fit-content;max-width:1500px;padding:18px 40px;border-radius:22px;background:#04101cd9;border:1px solid #ffffff22;font-size:36px;line-height:1.55;text-align:center;color:#fff;opacity:0}
.prog{position:absolute;bottom:0;right:0;height:7px;background:linear-gradient(90deg,#e4ba63,#f6e3a6);z-index:9}
.center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.cup{height:330px;filter:drop-shadow(0 20px 40px #000a)}
.h1{font-family:Ami;font-size:104px;color:#f6e3a6;text-shadow:0 5px 0 #0008;line-height:1.3}
.h2{font-size:52px;font-weight:800;color:#fff;margin-top:10px}
.h3{font-size:32px;color:#bcd2e4;margin-top:18px}
.cards{display:flex;gap:60px;margin-top:40px}
.bc{width:520px;padding:44px 36px;border-radius:36px;background:#fff;color:#0c2c48;box-shadow:0 30px 60px #0008;text-align:center;opacity:0}
.bc .ic{font-size:96px}.bc b{display:block;font-size:46px;margin:10px 0}.bc span{font-size:28px;color:#4b6a85}
.bc .tag{display:inline-block;margin-top:16px;background:#2fae6e;color:#fff;border-radius:20px;padding:6px 20px;font-size:24px;font-weight:800}
.paper{position:absolute;left:300px;top:50px;transform:scale(.9);transform-origin:top left;width:600px;height:849px;background:#fff;border-radius:10px;box-shadow:0 40px 90px #000a;overflow:hidden}
.paper img{width:600px}
.rule{display:flex;gap:26px;align-items:center;width:1100px;padding:28px 40px;border-radius:28px;background:#ffffff14;border:1.5px solid #e4ba6366;margin:14px 0;opacity:0}
.rule .ic{font-size:60px}.rule b{font-size:44px;font-weight:800;text-align:right}.rule span{display:block;font-size:28px;color:#bcd2e4;font-weight:400}
.center.rl{justify-content:flex-start;padding-top:120px}
.rl .rule{padding:22px 40px;margin:10px 0}
'''
JS=r'''
const E=x=>x<0?0:x>1?1:x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2;
const cl=(x,a,b)=>Math.max(a,Math.min(b,x));
function kf(arr,t){if(!arr||!arr.length)return 0;if(t<=arr[0][0])return arr[0][1];for(let i=1;i<arr.length;i++){if(t<=arr[i][0]){const[a,va]=arr[i-1],[b,vb]=arr[i];return va+(vb-va)*E((t-a)/(b-a))}}return arr[arr.length-1][1]}
let starts=[],T=0;SC.forEach(s=>{starts.push(T);T+=s.d});const TOTAL=T;
const K=406/390;
function build(){const root=document.getElementById('root');
 SC.forEach((s,i)=>{const d=document.createElement('div');d.className='sc';d.id='s'+i;let h='';
  if(s.type==='phone'){
   h+=`<div class="phone"><div class="scr">`+s.imgs.map((m,j)=>`<img class="p" id="s${i}i${j}" src="${m[1]}">`).join('')+(s.nav?`<img class="nav" src="nav.png">`:'')+
    (s.taps||[]).map((tp,j)=>`<div class="tap" id="s${i}t${j}" style="left:${tp[1]*K}px;top:${tp[2]*K}px"></div>`).join('')+
    (s.zoom||[]).map((z,j)=>`<div class="zoom" id="s${i}z${j}" style="left:${z[2]*K}px;top:${z[3]*K}px;width:${z[4]*K}px;height:${z[5]*K}px"></div>`).join('')+`</div></div>`;
  }else if(s.type==='paper'){
   h+=`<div class="paper"><img src="${s.img}">`+(s.zoom||[]).map((z,j)=>`<div class="zoom" id="s${i}z${j}" style="left:${z[2]}px;top:${z[3]}px;width:${z[4]}px;height:${z[5]}px"></div>`).join('')+`</div>`;
  }
  if(s.html)h+=s.html;
  if(s.title)h+=`<div class="txt"><div class="k">${s.k}</div><div class="t" id="s${i}T">${s.title}</div><div class="pts">`+(s.pts||[]).map((p,j)=>`<div class="pt" id="s${i}p${j}"><b>${j+1}</b>${p}</div>`).join('')+`</div></div>`;
  if(s.vo)h+=`<div class="cap" id="s${i}C">${s.vo}</div>`;
  d.innerHTML=h;root.appendChild(d)});}
function render(t){SC.forEach((s,i)=>{const el=document.getElementById('s'+i),lt=t-starts[i];
  const op=lt<-0.5||lt>s.d+0.5?0:cl(Math.min((lt+0.5)/0.5,(s.d+0.5-lt)/0.5),0,1);
  el.style.opacity=i===0?cl((s.d+0.5-lt)/0.5,0,1)*(lt>=0?1:0):(i===SC.length-1?cl((lt+0.5)/0.5,0,1):op);
  if(el.style.opacity==0)return;
  if(s.type==='phone'){const y=kf(s.scroll,lt);
   s.imgs.forEach((m,j)=>{const im=document.getElementById(`s${i}i${j}`);const nx=s.imgs[j+1];let o=lt>=m[0]?1:0;if(nx&&lt>=nx[0])o=cl(1-(lt-nx[0])/0.35,0,1);if(j===0&&lt<m[0])o=1;im.style.opacity=o;im.style.transform=`translateY(${-y*K}px)`});
   (s.taps||[]).forEach((tp,j)=>{const e=document.getElementById(`s${i}t${j}`),u=(lt-tp[0])/0.8;e.style.opacity=u<0||u>1?0:(1-u);e.style.transform=`scale(${0.6+u*0.9})`});}
  (s.zoom||[]).forEach((z,j)=>{const e=document.getElementById(`s${i}z${j}`);e.style.opacity=lt<z[0]||lt>z[1]?0:cl(Math.min((lt-z[0])/0.4,(z[1]-lt)/0.4),0,1)});
  const T=document.getElementById(`s${i}T`);if(T){const u=E(cl((lt-0.2)/0.7,0,1));T.style.opacity=u;T.style.transform=`translateX(${(1-u)*-60}px)`}
  (s.pts||[]).forEach((p,j)=>{const e=document.getElementById(`s${i}p${j}`),u=E(cl((lt-(s.pt0||1.2)-j*(s.ptg||1.4))/0.6,0,1));e.style.opacity=u;e.style.transform=`translateY(${(1-u)*20}px)`});
  const C=document.getElementById(`s${i}C`);if(C){C.style.opacity=cl(Math.min((lt-0.4)/0.4,(s.d-0.2-lt)/0.4),0,1)}
  if(s.anim)window[s.anim](lt,el,s);
 });document.getElementById('prog').style.width=(t/TOTAL*100)+'%';}
'''
def page(scenes,extra_js=''):
    return f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>{FONT}{CSS}</style></head><body>
<div id="stage"><div class="rays"></div><img class="wm" src="cup.png"><div class="brand"><img src="cup.png"><div><b>كأس منصور بن زايد 2027</b><small>بطولة كرة القدم الرمضانية</small></div></div>
<div id="root"></div><div class="prog" id="prog"></div></div>
<script>const SC={json.dumps(scenes,ensure_ascii=False)};{JS}{extra_js};build();</script></body></html>'''
