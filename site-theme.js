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
