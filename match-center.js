/* V0.47.0 — مركز المباراة: طبقة ترتيب فوق match-admin.html
   لا تغيّر أي منطق: تنقل الأقسام الموجودة (بمعرّفاتها) إلى أربعة تبويبات،
   وتضيف رأسًا ثابتًا بزر واحد ذكي، وناشر أخبار مباشرة.
   للرجوع للشكل القديم: زر «الشكل القديم» أسفل الصفحة (localStorage mz-mc-off=1). */
(function(){
'use strict';
const OFF='mz-mc-off';
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let off=false;try{off=localStorage.getItem(OFF)==='1'}catch(_){}
function switchLink(toOld){
  const b=document.createElement('button');b.type='button';b.className='mc-switch';
  b.textContent=toOld?'↩︎ الشكل القديم للصفحة':'✨ تفعيل «مركز المباراة» الجديد';
  b.onclick=()=>{try{toOld?localStorage.setItem(OFF,'1'):localStorage.removeItem(OFF)}catch(_){}location.reload()};
  document.querySelector('main.container')?.appendChild(b);
}
const G=()=>{try{return cur}catch(_){return null}};
const SB=()=>{try{return sb}catch(_){return null}};

const CSS=`
.mc-switch{display:block;margin:28px auto 40px;background:none;border:1px dashed rgba(255,255,255,.25);color:#8fa3c0;border-radius:12px;padding:8px 16px;font:inherit;font-size:13px;cursor:pointer}
html.mc #quickBar{display:none!important}
html.mc .mc-hide{display:none!important}
#mcPick{margin:0 0 14px}
.mc-pick-h{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 2px 8px;color:#b7c6dc;font-size:13px;font-weight:700}
.mc-chips-row{display:flex;gap:10px;overflow-x:auto;padding:4px 2px 10px;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch}
.mc-mchip{flex:0 0 auto;scroll-snap-align:start;min-width:200px;text-align:start;border:1px solid rgba(255,255,255,.12);background:linear-gradient(180deg,#132a4a,#0c1e38);color:#e8eef8;border-radius:16px;padding:10px 12px;font:inherit;cursor:pointer;box-shadow:0 1px 0 rgba(255,255,255,.08) inset,0 8px 18px rgba(0,0,0,.3);transition:transform .15s,box-shadow .15s}
.mc-mchip:active{transform:scale(.97)}
.mc-mchip.on{border-color:#c9a84c;box-shadow:0 0 0 2px rgba(201,168,76,.45),0 10px 22px rgba(0,0,0,.35)}
.mc-mchip b{display:block;font-size:14px}
.mc-mchip small{display:block;color:#9fb1c9;font-size:12px;margin-top:3px}
.mc-mchip .lv{color:#ff6b6b;font-weight:800}
.mc-more{margin-top:4px}
.mc-more>summary{cursor:pointer;color:#8fa3c0;font-size:12.5px;list-style:none;padding:4px 2px}
.mc-more>summary::-webkit-details-marker{display:none}
#mcHead{position:sticky;top:0;z-index:60;margin:0 0 12px;border-radius:20px;padding:12px 14px 12px;background:radial-gradient(120% 140% at 50% -20%,#1d3d68 0,#0d1f3a 55%,#081528 100%);border:1.5px solid rgba(201,168,76,.55);box-shadow:0 1px 0 rgba(255,255,255,.1) inset,0 16px 34px rgba(0,0,0,.45),0 3px 8px rgba(0,0,0,.3)}
.mc-sc{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:8px}
.mc-t{display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0}
.mc-t i{width:34px;height:5px;border-radius:9px;background:#58a6ff;box-shadow:0 2px 6px rgba(0,0,0,.4)}
.mc-t b{font-size:15px;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.mc-mid{text-align:center}
.mc-score{font-size:34px;font-weight:900;color:#fff;line-height:1;letter-spacing:1px;text-shadow:0 3px 10px rgba(0,0,0,.5)}
.mc-score em{font-style:normal;color:#c9a84c;margin:0 8px}
.mc-clock{margin-top:6px;display:inline-block;font-size:13px;font-weight:800;color:#ffd166;background:rgba(0,0,0,.3);border:1px solid rgba(255,209,102,.3);border-radius:99px;padding:3px 12px;min-width:64px}
.mc-clock.live{color:#ff6b6b;border-color:rgba(255,107,107,.45)}
.mc-ctl{display:flex;gap:8px;margin-top:12px}
.mc-ctl button{flex:1;min-height:52px;border-radius:15px;border:0;font:inherit;font-size:16px;font-weight:800;cursor:pointer;color:#071426;background:linear-gradient(180deg,#f0d483,#c9a84c 55%,#a8862f);box-shadow:0 1px 0 rgba(255,255,255,.45) inset,0 -3px 0 rgba(0,0,0,.2) inset,0 8px 18px rgba(0,0,0,.35);transition:transform .12s,box-shadow .12s,filter .12s;touch-action:manipulation}
.mc-ctl button:active{transform:translateY(2px) scale(.98);box-shadow:0 2px 6px rgba(0,0,0,.3)}
.mc-ctl button.go{background:linear-gradient(180deg,#5eead4,#22c55e 60%,#15803d);color:#03140a}
.mc-ctl button.stop{background:linear-gradient(180deg,#ff8a8f,#ef4444 60%,#b91c1c);color:#fff}
.mc-ctl button.pause{background:linear-gradient(180deg,#ffe08a,#f59e0b 60%,#b45309);color:#1a0f00}
.mc-ctl button.alt{flex:.7;background:linear-gradient(180deg,#2a466e,#1a3050);color:#e8eef8}
.mc-ctl button.armed{animation:mcPulse .8s infinite;outline:3px solid #fff;outline-offset:2px}
.mc-ctl button:disabled{opacity:.55;cursor:default}
@keyframes mcPulse{50%{filter:brightness(1.25)}}
.mc-note{margin-top:8px;font-size:12.5px;color:#b7c6dc;text-align:center;min-height:16px}
.mc-note b{color:#ffd166}
#mcHead #statusMsg{margin:8px 0 0;font-size:13px}
#mcHead #statusMsg:empty{display:none}
#mcTabs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:0 0 14px;padding:5px;border-radius:16px;background:rgba(0,0,0,.25);border:1px solid rgba(255,255,255,.08)}
#mcTabs button{border:0;background:none;color:#9fb1c9;font:inherit;font-size:13.5px;font-weight:700;padding:9px 4px;border-radius:12px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;touch-action:manipulation;transition:background .15s,color .15s,transform .12s}
#mcTabs button span{font-size:18px;line-height:1}
#mcTabs button:active{transform:scale(.95)}
#mcTabs button.on{background:linear-gradient(180deg,#1f3b63,#152a48);color:#fff;box-shadow:0 1px 0 rgba(255,255,255,.12) inset,0 6px 14px rgba(0,0,0,.35);outline:1px solid rgba(201,168,76,.5)}
#mcTabs button i{font-style:normal;background:#ef4444;color:#fff;border-radius:99px;font-size:10px;padding:0 6px;margin-top:1px}
.mc-pane{display:none}
.mc-pane.on{display:block;animation:mcIn .2s ease-out}
@keyframes mcIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.mc-card{background:linear-gradient(180deg,rgba(19,42,74,.9),rgba(12,30,56,.9));border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:14px;margin:0 0 14px;box-shadow:0 1px 0 rgba(255,255,255,.06) inset,0 10px 24px rgba(0,0,0,.3)}
.mc-card h4{margin:0 0 10px;font-size:15px;color:#fff}
.mc-card h4 small{color:#8fa3c0;font-weight:400;font-size:12px;margin-inline-start:6px}
.mc-tools{display:flex;gap:8px;flex-wrap:wrap}
.mc-tools button{flex:1 1 110px;min-height:48px;border-radius:14px;border:1px solid rgba(255,255,255,.14);background:linear-gradient(180deg,#22406a,#17304f);color:#fff;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;box-shadow:0 1px 0 rgba(255,255,255,.12) inset,0 6px 14px rgba(0,0,0,.3);touch-action:manipulation;transition:transform .12s}
.mc-tools button:active{transform:scale(.96)}
.mc-tools button.var{background:linear-gradient(180deg,#8b5cf6,#6d28d9);border-color:rgba(167,139,250,.6)}
.mc-tools button.inj{background:linear-gradient(180deg,#f87171,#b91c1c);border-color:rgba(248,113,113,.6)}
.mc-tools button.news{background:linear-gradient(180deg,#38bdf8,#0369a1);border-color:rgba(125,211,252,.6)}
.mc-added{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:10px;color:#b7c6dc;font-size:13px}
.mc-added button{min-width:46px;min-height:40px;border-radius:12px;border:1px solid rgba(255,209,102,.4);background:rgba(255,209,102,.1);color:#ffd166;font:inherit;font-weight:800;cursor:pointer}
.mc-added button:active{transform:scale(.94)}
html.mc .evt-grid{gap:12px;margin:0 0 14px}
html.mc .evt-panel{border-radius:18px;box-shadow:0 1px 0 rgba(255,255,255,.06) inset,0 10px 24px rgba(0,0,0,.3)}
html.mc .evt-title{font-size:16px}
html.mc .evt-btns{display:grid;grid-template-columns:1fr 1fr;gap:8px}
html.mc .evt-btn{min-height:56px;font-size:16px;font-weight:800;border-radius:14px;box-shadow:0 1px 0 rgba(255,255,255,.1) inset,0 5px 12px rgba(0,0,0,.28);touch-action:manipulation;transition:transform .12s}
html.mc .evt-btn:active{transform:scale(.96)}
html.mc .evt-btn.g{background:linear-gradient(180deg,rgba(52,211,153,.35),rgba(16,120,80,.35))}
html.mc .evt-form.show{position:fixed;z-index:95;left:50%;bottom:0;transform:translateX(-50%);width:min(680px,100%);max-height:86vh;overflow:auto;margin:0;border-radius:22px 22px 0 0;background:linear-gradient(180deg,#132a4a,#0b1a31);border:1.5px solid rgba(201,168,76,.5);border-bottom:0;box-shadow:0 -24px 60px rgba(0,0,0,.6);padding:18px 16px calc(18px + env(safe-area-inset-bottom));animation:mcSheet .22s ease-out}
html.mc .evt-form.show [id$=FormLbl]{font-size:16px!important;font-weight:800;color:#fff!important}
html.mc .evt-form.show input[type=number]{min-height:46px;font-size:17px;margin-top:10px}
html.mc .evt-form.show .ef-btns button{min-height:52px;font-size:16px;flex:1}
html.mc .evt-form.show .ef-btns{display:flex;gap:10px;position:sticky;bottom:-18px;background:#0b1a31;padding:10px 0 4px}
@keyframes mcSheet{from{transform:translate(-50%,40px);opacity:0}to{transform:translateX(-50%);opacity:1}}
html.mc .evt-form.show .event-player-grid{max-height:46vh}
@media (max-width:640px){html.mc .evt-form.show .event-player-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}}
.mc-crew-top{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}
.mc-crew-top button{flex:1 1 150px;min-height:46px;border-radius:14px;border:1px solid rgba(201,168,76,.5);background:linear-gradient(180deg,#2a466e,#1a3050);color:#fff;font:inherit;font-weight:800;font-size:14px;cursor:pointer;box-shadow:0 6px 14px rgba(0,0,0,.3)}
.mc-crew-top button.save{background:linear-gradient(180deg,#f0d483,#c9a84c 55%,#a8862f);color:#071426;border:0}
.mc-crew-top button:active,.mc-nm button:active{transform:scale(.96)}
.mc-nm{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.mc-nm button{border-radius:99px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#e8eef8;font:inherit;font-size:13px;padding:7px 12px;cursor:pointer;touch-action:manipulation}
.mc-nm button.on{background:#c9a84c;color:#071426;border-color:#c9a84c;font-weight:800}
html.mc #refPanel input{min-height:46px;font-size:15.5px}
html.mc .ev-add.mc-live-hide{display:none}
.mc-wake{display:block;margin:8px auto 0;border:1px solid rgba(255,255,255,.18);background:rgba(0,0,0,.2);color:#b7c6dc;border-radius:99px;font:inherit;font-size:12px;padding:5px 14px;cursor:pointer}
.mc-wake.on{background:#22c55e;color:#03140a;border-color:#22c55e;font-weight:800}
.mc-vid input[type=text],.mc-vid input[type=url]{width:100%;min-height:46px;border-radius:12px;padding:0 12px;font:inherit;font-size:15px;background:rgba(0,0,0,.3);color:#fff;border:1px solid rgba(255,255,255,.16);box-sizing:border-box;margin-bottom:8px}
.mc-vid .mc-file{display:flex;align-items:center;justify-content:center;gap:8px;min-height:64px;border:2px dashed rgba(201,168,76,.55);border-radius:14px;color:#ffd166;font-weight:800;cursor:pointer;margin-bottom:8px;text-align:center;padding:8px}
.mc-vid .mc-or{text-align:center;color:#8fa3c0;font-size:12px;margin:2px 0 8px}
.mc-prog{height:8px;border-radius:9px;background:rgba(255,255,255,.1);overflow:hidden;margin-top:8px}.mc-prog i{display:block;height:100%;width:0;background:linear-gradient(90deg,#c9a84c,#f0d483);transition:width .3s}
#mcDim{position:fixed;inset:0;z-index:94;background:rgba(3,10,22,.6);backdrop-filter:blur(2px)}
.mc-news textarea{width:100%;min-height:84px;border-radius:14px;padding:10px 12px;font:inherit;font-size:15px;background:rgba(0,0,0,.3);color:#fff;border:1px solid rgba(255,255,255,.16);resize:vertical;box-sizing:border-box}
.mc-news .mc-tpl{display:flex;gap:6px;overflow-x:auto;padding:2px 0 10px}
.mc-news .mc-tpl button{flex:0 0 auto;border-radius:99px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.06);color:#e8eef8;font:inherit;font-size:13px;padding:7px 12px;cursor:pointer}
.mc-news .mc-row{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:10px;flex-wrap:wrap}
.mc-news .mc-row label{color:#b7c6dc;font-size:13px;display:flex;gap:6px;align-items:center}
.mc-news .mc-pub{min-height:48px;padding:0 26px;border-radius:14px;border:0;font:inherit;font-size:16px;font-weight:800;color:#fff;cursor:pointer;background:linear-gradient(180deg,#38bdf8,#0369a1);box-shadow:0 1px 0 rgba(255,255,255,.35) inset,0 8px 18px rgba(3,105,161,.4)}
.mc-news .mc-pub:active{transform:scale(.97)}
.mc-nl{margin-top:12px;display:flex;flex-direction:column;gap:6px}
.mc-ni{display:flex;align-items:flex-start;gap:8px;padding:8px 10px;border-radius:12px;background:rgba(0,0,0,.2);font-size:13px;color:#dbe5f3}
.mc-ni.off{opacity:.45;text-decoration:line-through}
.mc-ni time{color:#8fa3c0;font-size:11.5px;white-space:nowrap}
.mc-ni p{margin:0;flex:1}
.mc-ni button{border:1px solid rgba(255,255,255,.18);background:none;color:#b7c6dc;border-radius:9px;font:inherit;font-size:11.5px;padding:3px 8px;cursor:pointer;white-space:nowrap}
.mc-msg{font-size:12.5px;margin-inline-start:8px}
.mc-fix>summary{cursor:pointer;list-style:none;color:#a78bfa;font-weight:800;font-size:14px;padding:12px 14px;border-radius:14px;background:rgba(167,139,250,.08);border:1px dashed rgba(167,139,250,.35)}
.mc-fix>summary::-webkit-details-marker{display:none}
.mc-fix[open]>summary{margin-bottom:10px}
html.mc #streamBox{margin:0 0 14px}
@media (max-width:640px){
 #mcHead{border-radius:0 0 18px 18px;margin:0 -12px 12px;padding:10px 12px}
 .mc-score{font-size:30px}.mc-t b{font-size:13.5px}
 #mcTabs button{font-size:12px}
 html.mc .evt-grid{grid-template-columns:1fr!important}
}
@media (prefers-reduced-motion:reduce){.mc-pane.on,html.mc .evt-form.show{animation:none}}
`;

if(off){document.addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent=CSS.split('\n').filter(l=>l.startsWith('.mc-switch')).join('');document.head.appendChild(st);switchLink(false)});return}

function build(){
  const panel=$('matchPanel');if(!panel||$('mcHead'))return;
  document.documentElement.classList.add('mc');
  const st=document.createElement('style');st.id='mcCss';st.textContent=CSS;document.head.appendChild(st);

  /* ① اختيار المباراة: شرائح سريعة + الاختيار الكامل مطوي */
  const selPanel=$('selT')?.closest('section.panel');
  const pick=document.createElement('div');pick.id='mcPick';
  pick.innerHTML='<div class="mc-pick-h"><span>⚽ مباريات للإدارة</span><span id="mcPickT"></span></div><div class="mc-chips-row" id="mcChips"></div>';
  if(selPanel){selPanel.parentNode.insertBefore(pick,selPanel);const d=document.createElement('details');d.className='mc-more';d.innerHTML='<summary>🔽 تغيير البطولة أو اختيار أي مباراة أخرى</summary>';pick.appendChild(d);d.appendChild(selPanel);selPanel.style.marginBottom='0'}

  /* ② الرأس الثابت */
  const head=document.createElement('div');head.id='mcHead';
  head.innerHTML='<div class="mc-sc"><div class="mc-t"><i id="mcHC"></i><b id="mcHN">—</b></div><div class="mc-mid"><div class="mc-score" dir="ltr"><span id="mcHS">0</span><em>-</em><span id="mcAS">0</span></div><div class="mc-clock" id="mcClock">—</div></div><div class="mc-t"><i id="mcAC"></i><b id="mcAN">—</b></div></div><div class="mc-ctl"><button type="button" id="mcMain">…</button><button type="button" id="mcAlt" class="alt" hidden></button></div><div class="mc-note" id="mcNote"></div><button type="button" id="mcWake" class="mc-wake">📱 منع إطفاء الشاشة</button>';
  panel.insertBefore(head,panel.firstChild);
  const sm=$('statusMsg');if(sm)head.appendChild(sm);

  /* ③ التبويبات */
  const tabs=document.createElement('nav');tabs.id='mcTabs';
  const T=[['live','⚽','المباراة'],['prep','📋','التحضير'],['media','📺','البث والأخبار'],['end','🏁','الختام']];
  tabs.innerHTML=T.map(([k,i,t])=>`<button type="button" data-mc="${k}"><span>${i}</span>${t}</button>`).join('');
  const panes={};T.forEach(([k])=>{const d=document.createElement('section');d.className='mc-pane';d.dataset.pane=k;panes[k]=d});
  const anchor=$('rosterAlert')||$('suspensionAlert');
  const after=anchor||head;after.parentNode.insertBefore(tabs,after.nextSibling);
  let ref=tabs;T.forEach(([k])=>{ref.parentNode.insertBefore(panes[k],ref.nextSibling);ref=panes[k]});
  tabs.addEventListener('click',e=>{const b=e.target.closest('[data-mc]');if(b){userTab=true;show(b.dataset.mc)}});

  const card=(html)=>{const d=document.createElement('div');d.className='mc-card';d.innerHTML=html;return d};
  const mv=(el,pane)=>{if(el)panes[pane].appendChild(el)};

  /* المباراة */
  const tools=card('<div class="mc-tools"><button type="button" class="var" id="mcVar">📺 فار</button><button type="button" class="inj" id="mcInj">🩹 إصابة</button><button type="button" class="news" id="mcNewsGo2">📰 خبر</button><button type="button" id="mcSo" hidden>🥅 الترجيح</button><button type="button" id="mcReplay" title="يفتح غرفة الإعادة لهذه المباراة في تبويب جديد">🎬 إعادة</button></div><div class="mc-added"><span>⏱ بدل ضائع:</span>'+[1,2,3,4,5].map(n=>`<button type="button" data-add="${n}">+${n}</button>`).join('')+'<span id="mcAddedNow" style="color:#ffd166;font-weight:800"></span></div>');
  const grid=document.querySelector('#matchPanel .evt-grid');
  mv(grid,'live');panes.live.appendChild(tools);
  mv(document.querySelector('#matchPanel .evts-log'),'live');
  mv($('fvPanel'),'live');
  mv(document.querySelector('#matchPanel .var-panel'),'live');
  const so=document.querySelector('#matchPanel .var-box');if(so){so.id=so.id||'mcShootout';mv(so,'live')}
  mv($('injuryPanel'),'live');
  const board=document.querySelector('#matchPanel .match-board');
  if(board){const fix=document.createElement('details');fix.className='mc-fix';fix.innerHTML='<summary>🛠 أدوات التصحيح والطوارئ (النتيجة يدويًا، المرحلة، مدة الشوط، الدقيقة)</summary>';fix.appendChild(board);panes.live.appendChild(fix);
    const pc=$('phaseControlsBody');if(pc&&!pc.classList.contains('open'))toggleSection('phaseControlsBody')}

  /* التحضير */
  const refBody=$('refPanel');const refWrap=refBody?.closest('.match-meta-panel');
  const motm=document.querySelector('#refPanel .motm-picker');
  const votes=['voteResultBox','predictResultBox','reactResultBox'].map($);
  panes.prep.appendChild(card('<h4>📋 قبل صافرة البداية <small>الحكام والمعلق والملعب ← التشكيلة ← تقرير الحكم</small></h4><div class="mc-tools"><button type="button" onclick="printRefereeReport(\'pdf\')">⚖️ تقرير الحكم</button><button type="button" onclick="printCommentatorReport(\'pdf\')">🎙️ قائمتا المعلّق</button></div>'));
  mv(refWrap,'prep');if(refBody&&!refBody.classList.contains('open'))toggleSection('refPanel');
  crewHelper();
  mv($('lineupPanel'),'prep');
  const ra=$('rosterAlert');if(ra)panes.prep.insertBefore(ra,panes.prep.children[1]||null);
  $('matchLockBanner')?.classList.add('mc-hide');

  /* البث والأخبار */
  const sbx=$('streamBox');if(sbx){sbx.open=true;mv(sbx,'media')}
  const vid=$('videoPanel')?.closest('.match-meta-panel');if(vid)vid.classList.add('mc-hide');
  panes.media.appendChild(newsCard());
  panes.media.appendChild(videoCard());

  /* الختام */
  const endCard=card('<h4>⭐ نجم المباراة <small>قرار اللجنة — بعد مراجعة تصويت الجمهور</small></h4><div id="mcMotm"></div><div class="mc-row" style="display:flex;gap:10px;align-items:center;margin-top:12px"><button type="button" class="mc-pub" id="mcMotmSave" style="background:linear-gradient(180deg,#f0d483,#c9a84c 55%,#a8862f);color:#071426;min-height:48px;padding:0 22px;border:0;border-radius:14px;font:inherit;font-weight:800;font-size:15px;cursor:pointer">💾 حفظ نجم المباراة</button><span class="mc-msg" id="mcMotmMsg"></span></div>');
  panes.end.appendChild(endCard);
  if(motm)$('mcMotm').appendChild(motm);
  votes.forEach(v=>v&&$('mcMotm').appendChild(v));
  panes.end.appendChild(card('<h4>🎬 الإعادة والملخص</h4><div class="mc-tools"><button type="button" id="mcToMedia">📺 إضافة رابط الإعادة / الملخص</button></div>'));
  mv(document.querySelector('#reportsPanel')?.closest('.match-meta-panel'),'end');
  const rp=$('reportsPanel');if(rp&&!rp.classList.contains('open'))toggleSection('reportsPanel');

  $('mcMotmSave').onclick=async()=>{const m=$('mcMotmMsg');m.textContent='⏳';try{await saveMeta();m.style.color='#34d399';m.textContent='✅ حُفظ'}catch(e){m.style.color='#ff6b6b';m.textContent='⚠️ تعذّر الحفظ'}setTimeout(()=>m.textContent='',3000)};
  $('mcToMedia').onclick=()=>{userTab=true;show('media');$('hlUrlIn')?.focus()};
  $('mcVar').onclick=()=>{try{openVar()}catch(e){console.error(e)}};
  $('mcReplay').onclick=()=>{try{const id=(typeof cur!=='undefined'&&cur)?cur.id:'';window.open('replay-room.html'+(id?'?id='+id:''),'mzReplay')}catch(e){console.error(e)}};
  $('mcInj').onclick=()=>{const b=$('injuryBody');if(b&&!b.classList.contains('open'))toggleSection('injuryBody');$('injuryPanel')?.scrollIntoView({behavior:'smooth',block:'start'})};
  $('mcNewsGo2').onclick=()=>{userTab=true;show('media');setTimeout(()=>$('mcNewsTxt')?.focus(),250)};
  $('mcSo').onclick=()=>{const s=$('shootoutPanel');if(s&&!s.classList.contains('open'))toggleSection('shootoutPanel');so?.scrollIntoView({behavior:'smooth',block:'start'})};
  tools.querySelector('.mc-added').addEventListener('click',e=>{const b=e.target.closest('[data-add]');if(b)announceAdded(+b.dataset.add)});

  /* الورقة السفلية لنماذج الأحداث */
  const dim=document.createElement('div');dim.id='mcDim';dim.hidden=true;document.body.appendChild(dim);
  dim.onclick=()=>{['h','a'].forEach(s=>{try{closeEvt(s)}catch(_){}})};

  $('mcWake').onclick=wake;
  $('mcMain').onclick=()=>act('main');$('mcAlt').onclick=()=>act('alt');
  const gl=document.createElement('a');gl.href='admin-guide.html';gl.className='mc-switch';gl.style.textDecoration='none';gl.style.textAlign='center';gl.textContent='🧭 دليل الأدمن: أين أجد كل شيء';document.querySelector('main.container')?.appendChild(gl);
  switchLink(true);
  setInterval(tick,700);tick();
  loadChips();setInterval(loadChips,60000);
  autoPick();
}

/* ===== تسجيل الطاقم بسهولة ===== */
const CREW=[['referee1','r'],['referee2','r'],['commentator','c'],['venueName','v']];
let crewNames={r:[],c:[],v:[]},lastCrew='';
async function crewHelper(){
  const box=$('refPanel');if(!box)return;
  const top=document.createElement('div');top.className='mc-crew-top';
  top.innerHTML='<button type="button" id="mcCrewCopy">↺ نفس طاقم المباراة السابقة</button><button type="button" class="save" id="mcCrewSave">💾 حفظ الطاقم</button><span class="mc-msg" id="mcCrewMsg"></span>';
  box.insertBefore(top,box.firstChild);
  box.querySelectorAll(':scope > .meta-save-row').forEach(r=>r.classList.add('mc-hide'));
  CREW.forEach(([id])=>{const i=$(id);if(!i)return;const f=i.closest('.meta-field');const d=document.createElement('div');d.className='mc-nm';d.dataset.for=id;f.appendChild(d);i.addEventListener('input',markCrew)});
  box.addEventListener('click',e=>{const b=e.target.closest('.mc-nm button');if(!b)return;const i=$(b.parentNode.dataset.for);i.value=i.value===b.dataset.v?'':b.dataset.v;markCrew()});
  $('mcCrewSave').onclick=async()=>{const m=$('mcCrewMsg');m.style.color='';m.textContent='⏳';try{await saveMeta();m.style.color='#34d399';m.textContent='✅ حُفظ';loadCrew()}catch(_){m.style.color='#ff6b6b';m.textContent='⚠️ تعذّر'}setTimeout(()=>m.textContent='',3000)};
  $('mcCrewCopy').onclick=async()=>{const c=G(),db=SB(),m=$('mcCrewMsg');if(!c||!db)return;
    const {data}=await db.from('matches').select('referee_1,referee_2,commentator,venue_name,match_date,match_time').eq('tournament_id',c.tournament_id).neq('id',c.id).not('referee_1','is',null).order('match_date',{ascending:false}).order('match_time',{ascending:false}).limit(1);
    const p=data&&data[0];if(!p){m.textContent='لا توجد مباراة سابقة مسجّل فيها طاقم';return}
    $('referee1').value=p.referee_1||'';$('referee2').value=p.referee_2||'';$('commentator').value=p.commentator||'';$('venueName').value=p.venue_name||'';markCrew();m.style.color='#ffd166';m.textContent='عُبّئ — اضغط «حفظ الطاقم»'};
  loadCrew();
}
async function loadCrew(){
  const db=SB();if(!db)return;
  const [mm,rr,cc]=await Promise.all([db.from('matches').select('referee_1,referee_2,commentator,venue_name,match_date').neq('tournament_id','eee33333-5d2a-4f3b-a981-d4b8f5f86143').order('match_date',{ascending:false}).limit(400),db.from('referees').select('full_name').eq('is_active',true),db.from('commentators').select('full_name').eq('is_active',true)]);
  const cnt={r:new Map(),c:new Map(),v:new Map()};const add=(k,n)=>{n=String(n||'').replace(/[\u200e\u200f]/g,'').trim();if(n.length>1)cnt[k].set(n,(cnt[k].get(n)||0)+1)};
  (rr.data||[]).forEach(x=>add('r',x.full_name));(cc.data||[]).forEach(x=>add('c',x.full_name));
  (mm.data||[]).forEach(x=>{add('r',x.referee_1);add('r',x.referee_2);add('c',x.commentator);add('v',x.venue_name)});
  for(const k in cnt)crewNames[k]=[...cnt[k].entries()].sort((a,b)=>b[1]-a[1]).slice(0,10).map(e=>e[0]);
  CREW.forEach(([id,k])=>{const d=document.querySelector('.mc-nm[data-for="'+id+'"]');if(d)d.innerHTML=crewNames[k].map(n=>`<button type="button" data-v="${esc(n)}">${esc(n)}</button>`).join('')});
  markCrew();
}
function markCrew(){CREW.forEach(([id])=>{const v=($(id)?.value||'').trim();document.querySelectorAll('.mc-nm[data-for="'+id+'"] button').forEach(b=>b.classList.toggle('on',b.dataset.v===v))})}

/* ===== التبويبات ===== */
let userTab=false,lastKey='',curTab='';
function show(k){curTab=k;document.querySelectorAll('#mcTabs [data-mc]').forEach(b=>b.classList.toggle('on',b.dataset.mc===k));document.querySelectorAll('.mc-pane').forEach(p=>p.classList.toggle('on',p.dataset.pane===k))}
function autoTab(m){const s=String(m.status||'').toLowerCase();return s==='live'?'live':s==='completed'?'end':'prep'}

/* ===== حالة المباراة والزر الذكي ===== */
const isKO=m=>!/^group/i.test(m.round_name||'group');
/* V0.50.0 — كأس منصور 2027 حسب اللائحة: لا تعادل في مرحلة الدوري (ترجيح 3 ركلات)، وكل الإقصاء وقت إضافي 5+5 ثم ترجيح */
const LP27=m=>m&&m.tournament_id==='c983ee0c-4434-470d-b0a2-6e6efe1ad650';
const pensDecided=m=>m.home_penalties!=null&&m.away_penalties!=null&&m.home_penalties!==m.away_penalties;
function plan(m){
  const s=String(m.status||'').toLowerCase(),h=m.current_half||1,p=!!m.is_paused,draw=(m.home_score??0)===(m.away_score??0),ko=isKO(m);
  const noTeams=!m.home_team_id||!m.away_team_id;
  if(s==='scheduled')return{main:noTeams?['⏳ بانتظار تحديد الفريقين',null,'']:['▶ ابدأ المباراة الآن',()=>setMatchStatus('live'),'go',true]};
  if(s==='completed')return{main:['✅ انتهت المباراة',null,''],alt:['🏁 الختام',()=>{userTab=true;show('end')}]};
  if(s!=='live')return{main:['—',null,'']};
  const END=['⏹ إنهاء المباراة',()=>setMatchStatus('completed'),'stop',false];
  if(h===5)return LP27(m)&&draw&&!pensDecided(m)?{main:['🥅 سجّل نتيجة الترجيح أولًا',()=>$('mcSo').click(),'go',false],alt:END}:{main:END,alt:['🥅 الترجيح',()=>$('mcSo').click()]};
  const names={1:'الشوط الأول',2:'الشوط الثاني',3:'الإضافي الأول',4:'الإضافي الثاني'};
  if(!p)return{main:['⏸ نهاية '+names[h],pauseHalf,'pause',true]};
  if(h===1)return{main:['▶ بدء الشوط الثاني',()=>setHalf(2),'go',true]};
  if(h===2&&LP27(m)&&draw)return ko?{main:['▶ الوقت الإضافي الأول (5 د)',()=>setHalf(3),'go',true]}:{main:['🎯 ركلات الترجيح (3 لكل فريق)',()=>setHalf(5),'go',true]};
  if(h===2)return ko&&draw?{main:['▶ الوقت الإضافي الأول',()=>setHalf(3),'go',true],alt:['🎯 ترجيح مباشرة',()=>setHalf(5),'',true]}:{main:END};
  if(h===3)return{main:['▶ بدء الإضافي الثاني',()=>setHalf(4),'go',true]};
  if(h===4)return draw?(LP27(m)?{main:['🎯 بدء ركلات الترجيح (5 لكل فريق)',()=>setHalf(5),'go',true]}:{main:['🎯 بدء ركلات الترجيح',()=>setHalf(5),'go',true],alt:['⏹ إنهاء',END[1],'',false]}):{main:END};
  return{main:END};
}
let armed=null,armT=0,P={};
function act(which){
  const d=P[which];if(!d||!d[1])return;
  if(d[3]){ // تأكيد بلمستين للإجراءات غير القابلة للتراجع
    if(armed!==which||Date.now()-armT>3500){armed=which;armT=Date.now();const b=$(which==='main'?'mcMain':'mcAlt');b.classList.add('armed');b.textContent='✓ اضغط مرة أخرى للتأكيد';setTimeout(()=>{if(armed===which&&Date.now()-armT>=3400){armed=null;paint(true)}},3500);return}
  }
  armed=null;$('mcMain').classList.remove('armed');$('mcAlt').classList.remove('armed');
  try{d[1]()}catch(e){console.error(e)}
  setTimeout(()=>paint(true),400);
}
function kickoff(m){if(!m.match_date)return null;const t=String(m.match_time||'00:00').slice(0,5);const d=new Date(m.match_date+'T'+t+':00+04:00');return isNaN(d)?null:d}
const hm=d=>d.toLocaleTimeString('ar-AE',{hour:'numeric',minute:'2-digit',timeZone:'Asia/Dubai'});
function paint(force){
  const m=G();if(!m)return;
  const pl=plan(m);P=pl;
  if(armed&&!force)return;
  [['mcMain',pl.main],['mcAlt',pl.alt]].forEach(([id,d])=>{const b=$(id);if(!d){b.hidden=true;return}b.hidden=false;b.textContent=d[0];b.disabled=!d[1];b.className=(id==='mcAlt'?'alt ':'')+(d[2]||'');});
}
function tick(){
  const m=G();const head=$('mcHead');if(!head)return;
  const open=document.querySelector('.evt-form.show');$('mcDim').hidden=!open;
  if(!m)return;
  const key=m.id+'|'+String(m.status||'');
  if(key!==lastKey){if(lastKey.split('|')[0]!==m.id)userTab=false;lastKey=key;if(!userTab)show(autoTab(m));armed=null;paint(true);markChip(m.id)}
  else paint(false);
  $('mcHN').textContent=m.ht?.name_ar||m.ht?.name||$('hName')?.textContent||'—';
  $('mcAN').textContent=m.at?.name_ar||m.at?.name||$('aName')?.textContent||'—';
  $('mcHS').textContent=$('hScore')?.textContent??(m.home_score??0);
  $('mcAS').textContent=$('aScore')?.textContent??(m.away_score??0);
  const hb=$('hBar'),ab=$('aBar');if(hb)$('mcHC').style.background=getComputedStyle(hb).backgroundColor;if(ab)$('mcAC').style.background=getComputedStyle(ab).backgroundColor;
  const s=String(m.status||'').toLowerCase(),ck=$('mcClock'),note=$('mcNote');
  ck.classList.toggle('live',s==='live'&&!m.is_paused);
  if(s==='live'){
    ck.textContent=($('mMin')?.textContent||'').trim()||'مباشر';
    const ph={1:'الشوط الأول',2:'الشوط الثاني',3:'الوقت الإضافي الأول',4:'الوقت الإضافي الثاني',5:'ركلات الترجيح'}[m.current_half||1];
    note.innerHTML=m.is_paused?'⏸ استراحة — العداد متوقف حتى تضغط الزر':('🔴 '+ph+(m.added_minutes?' · بدل ضائع <b>+'+m.added_minutes+'</b>':''));
    const pens=(m.home_penalties!=null||m.away_penalties!=null)?` · ترجيح ${m.home_penalties??0}-${m.away_penalties??0}`:'';if(pens)note.innerHTML+=pens;
  }else if(s==='scheduled'){
    const k=kickoff(m);ck.textContent=k?hm(k):'مجدولة';
    if(k){const diff=Math.round((Date.now()-k)/60000);
      note.innerHTML=diff<0?('الانطلاق '+hm(k)+' · بعد <b>'+fmtM(-diff)+'</b> — أدوات الأحداث تُفتح بعد البدء'):('الموعد '+hm(k)+' · متأخرة <b>'+fmtM(diff)+'</b> — العداد يبدأ لحظة ضغطك، لا من الموعد')}
    else note.textContent='';
  }else{ck.textContent='انتهت';note.textContent=(m.home_penalties!=null?`ترجيح ${m.home_penalties}-${m.away_penalties}`:'')}
  const an=$('mcAddedNow');if(an)an.textContent=m.added_minutes?('معلن: +'+m.added_minutes):'';
  document.querySelectorAll('.ev-add').forEach(b=>{b.classList.toggle('mc-live-hide',s==='live');b.textContent=s==='live'?'➕ إضافة حدث':'➕ إضافة حدث متأخر / تصحيح'});
  if(lastCrew!==m.id){lastCrew=m.id;markCrew()}
  const soB=$('mcSo');if(soB)soB.hidden=!(isKO(m)||LP27(m));
  const so=document.querySelector('.mc-pane .var-box');if(so)so.style.display=(isKO(m)||LP27(m))?'':'none';
  // شارة «مباشر» على تبويب المباراة
  const lb=document.querySelector('#mcTabs [data-mc=live]');if(lb){const has=lb.querySelector('i');if(s==='live'&&!has)lb.insertAdjacentHTML('beforeend','<i>مباشر</i>');if(s!=='live'&&has)has.remove()}
  if(curTab==='media')loadNews(false);
}
const fmtM=n=>n>=60?(Math.floor(n/60)+' س '+(n%60)+' د'):(n+' د');

/* ===== شرائح المباريات ===== */
let chipsFor='';
async function loadChips(){
  const tid=$('selT')?.value;const box=$('mcChips');if(!box)return;
  if(!tid){box.innerHTML='<small style="color:#8fa3c0">اختر البطولة من «تغيير البطولة» بالأسفل</small>';return}
  const c=SB();if(!c)return;
  const {data}=await c.from('matches').select('id,status,match_date,match_time,match_no,round_name,ht:home_team_id(name,name_ar),at:away_team_id(name,name_ar)').eq('tournament_id',tid).order('match_date').order('match_time');
  const L=data||[];chipsFor=tid;
  const live=L.filter(m=>String(m.status).toLowerCase()==='live');
  const next=L.filter(m=>String(m.status).toLowerCase()==='scheduled').slice(0,6);
  const done=L.filter(m=>String(m.status).toLowerCase()==='completed').slice(-2).reverse();
  const list=[...live,...next,...done];
  const opt=$('selT').selectedOptions[0];$('mcPickT').textContent=opt?opt.text:'';
  box.innerHTML=list.length?list.map(m=>{const s=String(m.status).toLowerCase();const k=kickoff(m);
    const tag=s==='live'?'<span class="lv">🔴 مباشر الآن</span>':s==='completed'?'✅ منتهية':('⏳ '+(k?k.toLocaleDateString('ar-AE',{weekday:'short',day:'numeric',month:'short',timeZone:'Asia/Dubai'})+' · '+hm(k):''));
    return `<button type="button" class="mc-mchip" data-mid="${m.id}"><b>${esc(m.ht?.name_ar||m.ht?.name||'؟')} × ${esc(m.at?.name_ar||m.at?.name||'؟')}</b><small>${m.match_no?'مباراة '+m.match_no+' · ':''}${tag}</small></button>`}).join(''):'<small style="color:#8fa3c0">لا مباريات</small>';
  const c2=G();if(c2)markChip(c2.id);
}
function markChip(id){document.querySelectorAll('.mc-mchip').forEach(b=>b.classList.toggle('on',b.dataset.mid===id))}
document.addEventListener('click',e=>{const b=e.target.closest('.mc-mchip');if(!b)return;const s=$('selM');if(!s)return;if(![...s.options].some(o=>o.value===b.dataset.mid))return;s.value=b.dataset.mid;s.dispatchEvent(new Event('change'));markChip(b.dataset.mid);window.scrollTo({top:0,behavior:'smooth'})});
document.addEventListener('change',e=>{if(e.target.id==='selT'){setTimeout(loadChips,300);try{localStorage.setItem('mz-mc-tid',e.target.value)}catch(_){}}});

/* فتح تلقائي: المباراة المباشرة، وإلا الأقرب موعدًا */
async function autoPick(){
  const q=new URLSearchParams(location.search);if(q.get('match'))return;
  const wait=async f=>{for(let i=0;i<40;i++){if(f())return true;await new Promise(r=>setTimeout(r,250))}return false};
  const sT=$('selT');if(!await wait(()=>sT&&sT.options.length>1))return;
  if(!sT.value){let t=q.get('tournament');try{t=t||localStorage.getItem('mz-mc-tid')}catch(_){}
    t=t||'c983ee0c-4434-470d-b0a2-6e6efe1ad650';
    if(![...sT.options].some(o=>o.value===t))return;sT.value=t;sT.dispatchEvent(new Event('change'))}
  const sM=$('selM');if(!await wait(()=>sM&&sM.options.length>1))return;
  if(sM.value)return;
  await loadChips();
  const first=document.querySelector('.mc-mchip');if(first&&!/منتهية/.test(first.textContent))first.click();
}

/* ===== منع إطفاء الشاشة ===== */
let wl=null;
async function wake(){const b=$('mcWake');
  if(!('wakeLock' in navigator)){b.textContent='📱 جهازك لا يدعم منع إطفاء الشاشة';return}
  try{if(wl){await wl.release();wl=null;return}
    wl=await navigator.wakeLock.request('screen');b.classList.add('on');b.textContent='📱 الشاشة لن تنطفئ ✓ (اضغط للإلغاء)';
    wl.addEventListener('release',()=>{wl=null;b.classList.remove('on');b.textContent='📱 منع إطفاء الشاشة'})}catch(_){b.textContent='📱 تعذّر — جرّب مرة أخرى'}}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&$('mcWake')?.classList.contains('on')&&!wl)wake()});

/* ===== فيديو سريع إلى شريط الفيديوهات ===== */
function videoCard(){
  const d=document.createElement('div');d.className='mc-card mc-vid';
  d.innerHTML='<h4>🎬 فيديو سريع إلى شريط الفيديوهات <small>يظهر في الصفحة الرئيسية وصفحة الفيديوهات ويُشاهَد داخل المنصة</small></h4><input type="text" id="mcVidTitle" maxlength="90" placeholder="العنوان (يُكتب تلقائيًا إن تركته فارغًا)"><label class="mc-file">📹 اختر مقطعًا من الجوال أو صوّر الآن<input type="file" id="mcVidFile" accept="video/*" hidden></label><div class="mc-or">— أو —</div><input type="url" id="mcVidUrl" dir="ltr" inputmode="url" placeholder="رابط يوتيوب أو mp4"><div class="mc-row" style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap"><span class="mc-msg" id="mcVidMsg"></span><button type="button" class="mc-pub" id="mcVidPub" style="min-height:48px;padding:0 24px;border:0;border-radius:14px;font:inherit;font-weight:800;font-size:15px;color:#071426;cursor:pointer;background:linear-gradient(180deg,#f0d483,#c9a84c 55%,#a8862f)">🎬 نشر الفيديو</button></div><div class="mc-prog" id="mcVidProg" hidden><i></i></div>';
  setTimeout(()=>{$('mcVidFile').onchange=e=>{const f=e.target.files[0];d.querySelector('.mc-file').firstChild.textContent=f?('✅ '+f.name+' · '+(f.size/1048576).toFixed(1)+' م.ب'):'📹 اختر مقطعًا من الجوال أو صوّر الآن'};$('mcVidPub').onclick=publishVideo},0);
  return d;
}
async function publishVideo(){
  const m=G(),c=SB(),msg=$('mcVidMsg'),btn=$('mcVidPub');if(!m||!c){msg.textContent='اختر المباراة أولًا';return}
  const f=$('mcVidFile').files[0],url=$('mcVidUrl').value.trim();
  if(!f&&!url){msg.textContent='اختر مقطعًا أو الصق رابطًا';return}
  if(f&&f.size>48*1048576){msg.style.color='#ff6b6b';msg.textContent='⚠️ المقطع أكبر من 48 م.ب — قصّه أو ارفعه على يوتيوب والصق الرابط';return}
  if(!f&&!/^https?:\/\//i.test(url)){msg.textContent='الرابط يجب أن يبدأ بـ https://';return}
  const hn=m.ht?.name_ar||m.ht?.name||'',an=m.at?.name_ar||m.at?.name||'';
  const title=$('mcVidTitle').value.trim()||('لقطة من مباراة '+hn+' × '+an);
  btn.disabled=true;msg.style.color='';msg.textContent='⏳ جاري الرفع…';const pr=$('mcVidProg');pr.hidden=false;const bar=pr.querySelector('i');bar.style.width='15%';
  let video_url=url,video_type=/youtu\.?be/i.test(url)?'youtube':'mp4',source_type=video_type==='youtube'?'youtube':'internal';
  try{
    if(f){const ext=(f.name.split('.').pop()||'mp4').toLowerCase().replace(/[^a-z0-9]/g,'')||'mp4';const path='media/'+m.tournament_id+'/clip_'+Date.now()+'.'+ext;
      const t=setInterval(()=>{const w=parseFloat(bar.style.width)||15;if(w<85)bar.style.width=(w+5)+'%'},700);
      const up=await c.storage.from('tournament-assets').upload(path,f,{contentType:f.type||'video/mp4',upsert:false});clearInterval(t);
      if(up.error)throw up.error;video_url=c.storage.from('tournament-assets').getPublicUrl(path).data.publicUrl;video_type='mp4';source_type='internal'}
    bar.style.width='92%';
    const {error}=await c.from('videos').insert({tournament_id:m.tournament_id,title,video_type,video_url,content_category:'highlights',media_orientation:'auto',source_type,source_name:'البطولة',description:'مباراة '+(m.match_no??'')+' — '+hn+' × '+an,updated_at:new Date().toISOString()});
    if(error)throw error;
    bar.style.width='100%';msg.style.color='#34d399';msg.textContent='✅ نُشر في شريط الفيديوهات';$('mcVidFile').value='';$('mcVidUrl').value='';$('mcVidTitle').value='';d0();
  }catch(e){msg.style.color='#ff6b6b';msg.textContent='⚠️ '+(e.message||'تعذّر الرفع')}
  btn.disabled=false;setTimeout(()=>{pr.hidden=true;bar.style.width='0'},2500);
  function d0(){const l=document.querySelector('.mc-vid .mc-file');if(l)l.firstChild.textContent='📹 اختر مقطعًا من الجوال أو صوّر الآن'}
}

/* ===== الأخبار المباشرة ===== */
function newsCard(){
  const d=document.createElement('div');d.className='mc-card mc-news';
  const T=['🔥 فرصة خطيرة','🧤 تصدٍّ رائع من الحارس','🚑 توقف اللعب لإصابة','📣 أجواء جماهيرية رائعة','⏸️ توقف مؤقت','🎙️ تصريح','📸 من المدرجات'];
  d.innerHTML='<h4>📰 خبر مباشر للجمهور <small>يظهر فورًا في صفحة المباراة</small></h4><div class="mc-tpl">'+T.map(t=>`<button type="button">${t}</button>`).join('')+'</div><textarea id="mcNewsTxt" maxlength="300" placeholder="اكتب الخبر هنا… مثال: تبديل تكتيكي لفريق 14"></textarea><div class="mc-row"><label><input type="checkbox" id="mcNewsMin" checked> أضف الدقيقة الحالية</label><span><span class="mc-msg" id="mcNewsMsg"></span><button type="button" class="mc-pub" id="mcNewsPub">📣 نشر الآن</button></span></div><div class="mc-nl" id="mcNewsList"></div>';
  d.querySelector('.mc-tpl').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const t=$('mcNewsTxt');t.value=b.textContent+' — ';t.focus();t.setSelectionRange(t.value.length,t.value.length)});
  setTimeout(()=>{$('mcNewsPub').onclick=publish;$('mcNewsList').addEventListener('click',toggleNews)},0);
  return d;
}
async function publish(){
  const m=G(),c=SB(),msg=$('mcNewsMsg');if(!m||!c){msg.textContent='اختر المباراة أولًا';return}
  let t=$('mcNewsTxt').value.trim();if(t.length<3){msg.textContent='اكتب الخبر أولًا';return}
  const minute=String(m.status).toLowerCase()==='live'?($('mMin')?.textContent||'').trim():'';
  if($('mcNewsMin').checked&&minute&&!/استراحة|ترجيح/.test(minute))t=minute+' '+t;
  const b=$('mcNewsPub');b.disabled=true;msg.textContent='⏳';
  const {error}=await c.from('news_items').insert({tournament_id:m.tournament_id,match_id:m.id,title:t.slice(0,80),content:t});
  b.disabled=false;
  if(error){msg.style.color='#ff6b6b';msg.textContent='⚠️ '+error.message;return}
  msg.style.color='#34d399';msg.textContent='✅ نُشر';$('mcNewsTxt').value='';setTimeout(()=>msg.textContent='',2500);loadNews(true);
}
let newsAt=0,newsFor='';
async function loadNews(force){
  const m=G(),c=SB(),box=$('mcNewsList');if(!m||!c||!box)return;
  if(!force&&newsFor===m.id&&Date.now()-newsAt<15000)return;newsAt=Date.now();newsFor=m.id;
  const {data}=await c.from('news_items').select('id,content,created_at,is_visible').eq('match_id',m.id).order('created_at',{ascending:false}).limit(12);
  box.innerHTML=(data||[]).length?'<small style="color:#8fa3c0">آخر الأخبار في هذه المباراة (الأخبار التلقائية من الأحداث تظهر هنا أيضًا):</small>'+data.map(n=>`<div class="mc-ni${n.is_visible===false?' off':''}"><time>${new Date(n.created_at).toLocaleTimeString('ar-AE',{hour:'numeric',minute:'2-digit',timeZone:'Asia/Dubai'})}</time><p>${esc(n.content)}</p><button type="button" data-nid="${n.id}" data-v="${n.is_visible===false?1:0}">${n.is_visible===false?'إظهار':'إخفاء'}</button></div>`).join(''):'<small style="color:#8fa3c0">لا أخبار لهذه المباراة بعد.</small>';
}
async function toggleNews(e){
  const b=e.target.closest('[data-nid]');if(!b)return;const c=SB();b.disabled=true;
  const {error}=await c.from('news_items').update({is_visible:b.dataset.v==='1'}).eq('id',b.dataset.nid);
  if(error){b.textContent='⚠️';return}loadNews(true);
}

if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',build);else build();
})();
