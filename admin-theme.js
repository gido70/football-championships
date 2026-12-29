/* V0.48.0 — الوضع النهاري/الليلي لصفحات الإدارة (الافتراضي: نهاري مضيء)
   المفتاح mz-admin-theme مستقل عن وضع الجمهور. */
(function(){
  var K='mz-admin-theme',t='light';
  try{t=localStorage.getItem(K)||'light'}catch(_){}
  var h=document.documentElement;h.setAttribute('data-admin-theme',t);
  var l=document.createElement('link');l.rel='stylesheet';l.href='admin-light.css?v=48.0';document.head.appendChild(l);
  var d=document.createElement('link');d.rel='stylesheet';d.href='admin-dark.css?v=54.4';document.head.appendChild(d); /* V0.54.4: ليلي أفتح */
  function btn(){
    if(document.getElementById('mzAdminTheme'))return;
    var b=document.createElement('button');b.type='button';b.id='mzAdminTheme';b.className='mz-at';
    var paint=function(){var d=h.getAttribute('data-admin-theme')==='dark';b.textContent=d?'☀️ نهاري':'🌙 ليلي';b.title=d?'التحويل إلى الوضع النهاري المضيء':'التحويل إلى الوضع الليلي'};
    b.onclick=function(){var n=h.getAttribute('data-admin-theme')==='dark'?'light':'dark';h.setAttribute('data-admin-theme',n);try{localStorage.setItem(K,n)}catch(_){}paint()};
    paint();
    var host=document.querySelector('.nav-actions')||document.querySelector('.toptools')||document.querySelector('.topbar-inner')||document.querySelector('header');
    if(host){host.insertBefore(b,host.firstChild)}else{b.classList.add('float');document.body.appendChild(b)}
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',btn);else btn();
})();
