/* V0.58.0 خط Alexandria لكل البطولات (siteFont) · V0.57.0 · V0.52.4 — هوية 2027 من أول رسم للصفحة (كان اللون الداكن القديم يظهر لحظة ثم تتبدل الألوان) */
(function(){try{var M='c983ee0c-4434-470d-b0a2-6e6efe1ad650',r=document.documentElement,q=new URLSearchParams(location.search),pg=(location.pathname.split('/').pop()||'').toLowerCase();
  var ent={'team.html':1,'player.html':1,'match-live.html':1,'match-report.html':1};
  var t=q.get('scope_tid')||q.get('tid')||(ent[pg]?'':q.get('id'))||'';
  if(!t&&pg!=='index.html'&&pg!=='tournament.html'){try{t=sessionStorage.getItem('mz-last-tid')||''}catch(e){}}
  window.siteFont=function(){try{if(document.getElementById('siteFontCss'))return;document.documentElement.classList.add('sf');var h=document.head||document.documentElement,a=document.createElement('link');a.rel='stylesheet';a.href='https://fonts.googleapis.com/css2?family=Alexandria:wght@400;500;600;700;800&family=Amiri:wght@400;700&display=swap';h.appendChild(a);var c=document.createElement('link');c.id='siteFontCss';c.rel='stylesheet';c.href='assets/identity/site-font.css?v=58.0';h.appendChild(c)}catch(e){}};window.mz27Font=window.siteFont;window.siteFont();
  if(t===M){r.dataset.ed='mz27'}}catch(e){}})();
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
/* V0.53.2: حركة عبور الكرة عند التنقل أُوقفت بطلب المالك */
