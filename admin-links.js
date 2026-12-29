/* V0.54.4 — صفحات الأدمن لا ترجع أبدًا إلى صفحة «كل البطولات» (index.html).
   «الموقع العام» يفتح صفحة البطولة التي تعمل عليها، و«العودة» ترجع إلى لوحة الأدمن. */
(function(){
  function tid(){
    try{var q=new URLSearchParams(location.search);return q.get('tid')||q.get('tournament')||localStorage.getItem('adminTournamentId')||'c983ee0c-4434-470d-b0a2-6e6efe1ad650'}catch(_){return 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'}
  }
  function fix(root){
    (root||document).querySelectorAll('a[href]').forEach(function(a){
      var h=a.getAttribute('href')||'';
      if(!/^(\.\/)?index\.html(\?.*)?$/.test(h))return;
      if(/العودة/.test(a.textContent)){a.setAttribute('href','./admin-home.html');a.textContent='العودة إلى لوحة الأدمن';a.removeAttribute('target');}
      else a.setAttribute('href','./tournament.html?id='+encodeURIComponent(tid()));
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){fix()});else fix();
  try{new MutationObserver(function(){fix()}).observe(document.documentElement,{childList:true,subtree:true})}catch(_){}
})();
