/* V0.52.4 — هوية 2027 من أول رسم للصفحة (كان اللون الداكن القديم يظهر لحظة ثم تتبدل الألوان) */
(function(){try{var M='c983ee0c-4434-470d-b0a2-6e6efe1ad650',r=document.documentElement,q=new URLSearchParams(location.search),pg=(location.pathname.split('/').pop()||'').toLowerCase();
  var ent={'team.html':1,'player.html':1,'match-live.html':1,'match-report.html':1};
  var t=q.get('scope_tid')||q.get('tid')||(ent[pg]?'':q.get('id'))||'';
  if(!t&&pg!=='index.html'&&pg!=='tournament.html'){try{t=sessionStorage.getItem('mz-last-tid')||''}catch(e){}}
  if(t===M)r.dataset.ed='mz27';}catch(e){}})();
/* V0.42.0 — سمة موحّدة لكل الصفحات العامة: تقرأ اختيار الزائر (ليلي/نهاري) من الرئيسية
   المفتاح نفسه الذي تحفظه tournament.html: mz-theme3 = 'dark' | 'light' (الافتراضي ليلي) */
(function(){
  var r=document.documentElement;
  function read(){var t='dark';try{var s=localStorage.getItem('mz-theme3');if(s==='light'||s==='dark')t=s}catch(e){}return t}
  function apply(t){r.setAttribute('data-theme',t);r.style.colorScheme=t;
    var m=document.querySelector('meta[name=theme-color]');if(m&&!m.dataset.keep)m.setAttribute('content',t==='light'?'#0d1e35':'#0b1c28')}
  apply(read());
  window.MZTheme={get:read,set:function(t){try{localStorage.setItem('mz-theme3',t)}catch(e){}apply(t)},toggle:function(){this.set(read()==='dark'?'light':'dark')}};
  window.addEventListener('storage',function(e){if(e.key==='mz-theme3')apply(read())});
  window.addEventListener('pageshow',function(){apply(read())});
  document.addEventListener('visibilitychange',function(){if(!document.hidden)apply(read())});
})();
/* V0.42.1 — زر ☀️/🌙 في ترويسة الصفحات الداخلية (الرئيسية لها زرها الخاص #themeBtn) */
(function(){
  function icon(){return (window.MZTheme.get()==='dark')?'☀️':'🌙'}
  function label(){return (window.MZTheme.get()==='dark')?'الوضع النهاري':'الوضع الليلي'}
  function mount(){
    if(document.getElementById('themeBtn')||document.getElementById('mzThemeBtn'))return;
    var b=document.createElement('button');b.type='button';b.id='mzThemeBtn';
    b.style.cssText='display:inline-grid;place-items:center;width:40px;height:40px;min-width:40px;padding:0;border-radius:12px;border:1px solid rgba(201,168,76,.75);background:rgba(255,255,255,.12);color:inherit;font-size:18px;line-height:1;cursor:pointer;flex:none;-webkit-tap-highlight-color:transparent';
    function sync(){b.textContent=icon();b.title=label();b.setAttribute('aria-label',label())}
    sync();
    b.addEventListener('click',function(e){e.preventDefault();window.MZTheme.toggle();sync()});
    window.addEventListener('pageshow',sync);window.addEventListener('storage',sync);
    var anchor=document.querySelector('.nav .nav-back, .nav a.back, .nav #backLink, header .back, .top .back, .top .return, .nav-back, .return, #backLink');
    if(anchor&&anchor.parentNode){
      var wrap=document.createElement('span');wrap.style.cssText='display:inline-flex;align-items:center;gap:8px;flex:none';
      anchor.parentNode.insertBefore(wrap,anchor);wrap.appendChild(anchor);wrap.appendChild(b);
      if(getComputedStyle(anchor).position==='absolute'){ // مثل صفحة البلايستيشن: الزر الأصلي مثبّت بموضع
        b.style.position='absolute';b.style.top=anchor.offsetTop+'px';b.style.right=(anchor.offsetWidth+8+(parseFloat(getComputedStyle(anchor).right)||0))+'px';b.style.zIndex='2';
        anchor.parentNode.parentNode.insertBefore(anchor,wrap);anchor.parentNode.insertBefore(b,wrap);wrap.remove();
      }
      return;
    }
    var tb=document.querySelector('.topbar-inner');
    if(tb){if(getComputedStyle(tb).position==='static')tb.style.position='relative';b.style.position='absolute';b.style.left='12px';b.style.top='50%';b.style.transform='translateY(-50%)';b.style.color='#fff';tb.appendChild(b);return;}
    b.style.position='fixed';b.style.left='12px';b.style.bottom='calc(14px + env(safe-area-inset-bottom,0px))';b.style.zIndex='60';
    b.style.background='#0d1e35';b.style.color='#fff';b.style.boxShadow='0 6px 16px rgba(0,0,0,.25)';
    document.body.appendChild(b);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount);else mount();
})();
/* V0.44.0 — إطار ذهبي رفيع حول الشاشة في الجوال، داخل الهامش الآمن (لا يلتصق بشريط الساعة ولا بحواف الجهاز) */
(function(){
  if(document.getElementById('mzFrameCss'))return;
  var st=document.createElement('style');st.id='mzFrameCss';
  st.textContent='@media (max-width:760px){html::after{content:"";position:fixed;z-index:9999;pointer-events:none;'+
    'top:calc(env(safe-area-inset-top,0px) + 3px);bottom:calc(env(safe-area-inset-bottom,0px) + 3px);left:calc(env(safe-area-inset-left,0px) + 3px);right:calc(env(safe-area-inset-right,0px) + 3px);'+
    'border-radius:26px;border:1.5px solid rgba(201,168,76,.75);box-shadow:inset 0 0 0 1px rgba(255,236,170,.18),0 0 10px rgba(201,168,76,.25)}}';
  (document.head||document.documentElement).appendChild(st);
})();
/* V0.53.1 — شعلة الكرة عند التنقل (كأس منصور 2027 فقط): تعبر الشاشة عند فتح أي صفحة وعند تبديل أقسام الرئيسية */
(function(){
  var r=document.documentElement;
  function on(){return r.dataset.ed==='mz27'&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)}
  function css(){if(document.getElementById('mz27FlyCss'))return;var s=document.createElement('style');s.id='mz27FlyCss';
    s.textContent='.mz27-fly{position:fixed;z-index:9999;pointer-events:none;width:min(46vw,260px);aspect-ratio:718/618;top:44%;left:-60vw;background:url(assets/brand/mz27-ball-flame.png?v=53.1) center/contain no-repeat;filter:drop-shadow(0 0 18px rgba(127,219,232,.45));animation:mz27sweep .85s cubic-bezier(.3,.6,.3,1) forwards}'+
      '@keyframes mz27sweep{0%{transform:translate(0,10vh) scale(.7);opacity:0}12%{opacity:1}100%{transform:translate(170vw,-14vh) scale(1.05);opacity:0}}';
    document.head.appendChild(s)}
  var last=0;
  function fly(){if(!on())return;var n=Date.now();if(n-last<700)return;last=n;css();var e=document.createElement('div');e.className='mz27-fly';e.setAttribute('aria-hidden','true');document.body.appendChild(e);setTimeout(function(){e.remove()},950)}
  window.MZ27Fly=fly;
  function arrive(){try{var k='mz27-arrived';if(sessionStorage.getItem(k))fly();sessionStorage.setItem(k,'1')}catch(e){}}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',arrive);else arrive();
  window.addEventListener('pageshow',function(ev){if(ev.persisted)fly()});
  document.addEventListener('click',function(ev){var t=ev.target.closest&&ev.target.closest('[data-go],.tabbar button,.dnav button');if(t&&!t.classList.contains('on'))fly()},true);
})();
