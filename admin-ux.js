/* V0.37 — تسهيل رفع الملفات في صفحات الإدارة.
   يحوّل كل حقل ملف ظاهر إلى منطقة واضحة: اسحب الملف هنا أو اضغط للاختيار، ويعرض اسم الملف وحجمه.
   لا يغيّر منطق الرفع: الحقل الأصلي نفسه يبقى (فوق المنطقة وشفافًا) وأحداثه كما هي. */
(function(){
  'use strict';
  function kind(input){
    const a=(input.getAttribute('accept')||'').toLowerCase();
    if(/xls|sheet|csv/.test(a))return ['📊','ملف Excel'];
    if(/doc|word/.test(a))return ['📝','ملف Word'];
    if(/pdf/.test(a))return ['📄','ملف PDF'];
    if(/video/.test(a))return ['🎬','فيديو'];
    if(/image/.test(a))return [input.multiple?'🖼️':'🖼️',input.multiple?'صور':'صورة'];
    return ['📎','ملف'];
  }
  function size(n){return n>1048576?(n/1048576).toFixed(1)+' م.ب':Math.max(1,Math.round(n/1024))+' ك.ب'}
  function hidden(el){
    if(el.hidden||el.type!=='file')return true;
    const s=getComputedStyle(el);
    if(s.display==='none'||s.visibility==='hidden')return true;
    for(let p=el.parentElement;p&&p!==document.body;p=p.parentElement){
      if(/(^|\s)(upload-zone|v37-drop|drop|dropzone|drop-zone|dz|upload-box|file-drop)(\s|$)/.test(p.className||'')||p.hasAttribute('data-no-drop'))return true;
    }
    return false;
  }
  function enhance(input){
    if(input.dataset.v37drop||hidden(input))return;
    input.dataset.v37drop='1';
    const [ic,label]=kind(input);
    const zone=document.createElement('div');
    zone.className='v37-drop';
    zone.innerHTML='<span class="v37-drop-ic">'+ic+'</span><span><b>اسحب '+label+' هنا أو اضغط للاختيار</b><small>'+(input.multiple?'يمكن اختيار أكثر من ملف':'ملف واحد')+'</small></span>';
    input.parentNode.insertBefore(zone,input);
    zone.appendChild(input);
    const b=zone.querySelector('b'),sm=zone.querySelector('small');
    const show=()=>{const f=input.files;if(!f||!f.length){zone.classList.remove('has');return}
      zone.classList.add('has');
      b.textContent=f.length>1?('✓ تم اختيار '+f.length+' ملفات'):('✓ '+f[0].name);
      sm.textContent=f.length>1?Array.from(f).slice(0,3).map(x=>x.name).join('، ')+(f.length>3?' …':''):size(f[0].size)+' — اضغط لتغييره';};
    input.addEventListener('change',show);
    ['dragenter','dragover'].forEach(ev=>zone.addEventListener(ev,()=>zone.classList.add('over')));
    ['dragleave','drop'].forEach(ev=>zone.addEventListener(ev,()=>zone.classList.remove('over')));
  }
  function scan(root){(root||document).querySelectorAll('input[type=file]').forEach(enhance)}
  let t=null;
  function later(){clearTimeout(t);t=setTimeout(()=>scan(),120)}
  function start(){
    if(!document.body)return;
    document.body.classList.add('v37a');
    scan();
    new MutationObserver(later).observe(document.body,{childList:true,subtree:true});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
