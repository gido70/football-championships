(function(){
  'use strict';
  const params=new URLSearchParams(location.search);
  const currentPage=location.pathname.split('/').pop()||'index.html';
  const rootTournamentId=params.get('scope_tid')||(currentPage==='tournament.html'?params.get('id'):params.get('tid'));
  try{if(currentPage==='tournament.html'&&params.get('id'))sessionStorage.setItem('mz-last-tid',params.get('id'))}catch(_){}
  const fromPortal=currentPage==='tournament.html'&&params.get('portal')==='1'&&params.get('standalone')!=='1'&&!params.get('scope_tid');
  // A tournament identifier is itself an isolation boundary. Do not depend on
  // callers remembering to append standalone=1 to keep visitors in one cup.
  // Only the explicit portal route may return to the all-tournaments index.
  const isolated=!fromPortal&&(params.get('standalone')==='1'||Boolean(rootTournamentId));
  let manifestUrl='';
  const EUROPE_TOURNAMENT_ID='eee33333-5d2a-4f3b-a981-d4b8f5f86143';
  const STATIC_MANIFESTS={
    'aaaaaaaa-0000-0000-0000-000000000001':'manifest-mansour-2026.webmanifest?v=20260915-1',
    'c983ee0c-4434-470d-b0a2-6e6efe1ad650':'manifest-mansour-2027.webmanifest?v=20260914-5',
    'eee33333-5d2a-4f3b-a981-d4b8f5f86143':'manifest-uefa-2027.webmanifest?v=20260914-5'
  };
  const STATIC_INSTALL_ICONS={
    'aaaaaaaa-0000-0000-0000-000000000001':'logo-cup-2026-black-v3-512.png',
    'c983ee0c-4434-470d-b0a2-6e6efe1ad650':'logo-cup-2027-512.png?v=20260914-5',
    'eee33333-5d2a-4f3b-a981-d4b8f5f86143':'uefa-champions-app-512.png?v=20260914-5'
  };
  const STATIC_APP_NAMES={
    'aaaaaaaa-0000-0000-0000-000000000001':'كأس منصور 2026',
    'c983ee0c-4434-470d-b0a2-6e6efe1ad650':'كأس منصور 2027',
    'eee33333-5d2a-4f3b-a981-d4b8f5f86143':'دوري أبطال أوروبا'
  };
  function scopedUrl(href){
    if(!isolated||!href||href.startsWith('#')||href.startsWith('javascript:')||href.startsWith('mailto:')||href.startsWith('tel:'))return href;
    let url;try{url=new URL(href,location.href);}catch(_error){return href;}
    if(url.origin!==location.origin)return href;
    const page=url.pathname.split('/').pop()||'index.html';
    if(page==='index.html'){
      if(currentPage==='tournament.html'||!rootTournamentId)return '';
      return 'tournament.html?id='+encodeURIComponent(rootTournamentId)+'&standalone=1';
    }
    url.searchParams.set('standalone','1');
    if(rootTournamentId)url.searchParams.set('scope_tid',rootTournamentId);
    return page+(url.search?'?'+url.searchParams.toString():'')+url.hash;
  }
  function decorateLink(link){
    if(!isolated||!link||!link.getAttribute)return;
    const href=link.getAttribute('href');if(!href)return;
    const next=scopedUrl(href);
    if(next===''){link.hidden=true;link.setAttribute('aria-hidden','true');link.setAttribute('tabindex','-1');}
    else if(next!==href)link.setAttribute('href',next);
  }
  function decorate(root){
    if(!isolated)return;
    if(root&&root.matches&&root.matches('a[href]'))decorateLink(root);
    if(root&&root.querySelectorAll)root.querySelectorAll('a[href]').forEach(decorateLink);
  }
  function contrastText(hex){
    const raw=String(hex||'').replace('#','');if(!/^[0-9a-f]{6}$/i.test(raw))return '#ffffff';
    const rgb=[0,2,4].map(i=>parseInt(raw.slice(i,i+2),16)/255).map(v=>v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4));
    return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]>.5?'#10233c':'#ffffff';
  }
  function normalizeHex(hex,fallback='#0b4f7c'){
    let raw=String(hex||'').trim().replace('#','');
    if(/^[0-9a-f]{3}$/i.test(raw))raw=raw.split('').map(c=>c+c).join('');
    return /^[0-9a-f]{6}$/i.test(raw)?'#'+raw.toLowerCase():fallback;
  }
  function mixColor(color,target,weight){
    const a=normalizeHex(color).slice(1),b=normalizeHex(target,'#000000').slice(1),w=Math.max(0,Math.min(1,Number(weight)||0));
    const channel=i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-w)+parseInt(b.slice(i,i+2),16)*w).toString(16).padStart(2,'0');
    return '#'+channel(0)+channel(2)+channel(4);
  }
  function themePalette(t){
    const colors=themeColors(t),primary=normalizeHex(colors.primary),secondary=normalizeHex(colors.secondary,'#d7b348');
    return {
      primary,secondary,
      deep:mixColor(primary,'#04111d',.72),
      dark:mixColor(primary,'#061b2a',.5),
      mid:mixColor(primary,'#ffffff',.16),
      soft:mixColor(primary,'#ffffff',.86),
      accent:secondary,
      accentSoft:mixColor(secondary,'#ffffff',.72),
      onPrimary:contrastText(primary),
      onAccent:contrastText(secondary)
    };
  }
  function themeColors(t){
    let primary=t?.primary_color||'#0b4f7c',secondary=t?.secondary_color||'#d7b348';
    if(primary.toLowerCase()==='#a31971'&&secondary.toLowerCase()==='#0bd0cd'){
      primary='#153B5B';secondary='#7FAFC4';
    }
    return {primary,secondary};
  }
  function applyTournamentTheme(t){
    if(!t)return;
    const palette=themePalette(t),{primary,secondary}=palette;
    document.documentElement.style.setProperty('--theme-primary',primary);
    document.documentElement.style.setProperty('--theme-secondary',secondary);
    document.documentElement.style.setProperty('--theme-primary-deep',palette.deep);
    document.documentElement.style.setProperty('--theme-primary-dark',palette.dark);
    document.documentElement.style.setProperty('--theme-primary-mid',palette.mid);
    document.documentElement.style.setProperty('--theme-primary-soft',palette.soft);
    document.documentElement.style.setProperty('--theme-secondary-soft',palette.accentSoft);
    document.documentElement.style.setProperty('--theme-on-primary',palette.onPrimary);
    document.documentElement.style.setProperty('--theme-on-secondary',palette.onAccent);
    document.body?.classList.add('tournament-themed');
    /* V0.50.4 — هوية كأس منصور 2027 (درجات الإعلان الزرقاء الأفتح) في كل الصفحات العامة */
    try{const tid=t.id||rootTournamentId||'';if(tid==='c983ee0c-4434-470d-b0a2-6e6efe1ad650'){document.documentElement.dataset.ed='mz27';if(window.mz27Font)window.mz27Font();}else if(tid)delete document.documentElement.dataset.ed;if(tid)sessionStorage.setItem('mz-last-tid',tid)}catch(_){}
    const meta=document.querySelector('meta[name="theme-color"]');if(meta)meta.content=primary;
    decorateTournamentNav(t);
  }
  function escHtml(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  function decorateTournamentNav(t){
    if(!isolated||!t||currentPage==='tournament.html')return;
    const nav=document.querySelector('.nav');if(!nav)return;
    /* V0.52.3: لا نستبدل إلا عنوانًا صريحًا — كان يلتقط الحاوية التي فيها زر الرجوع فيحوّلها إلى صورة ثابتة */
    const target=nav.querySelector('#navTName,.nav-title');if(!target||target.querySelector('a,button'))return;
    const name=t.name_ar||t.name||'البطولة';
    const tid=t.id||rootTournamentId||'';
    const logo=t.cup_logo_url||t.logo_url||'';void tid;
    target.classList.add('tournament-nav-brand');
    target.innerHTML=(logo?'<img class="tournament-nav-logo" src="'+escHtml(logo)+'" alt="">':'<span class="tournament-nav-cup">🏆</span>')+'<span>'+escHtml(name)+'</span>';
  }
  function addPlatformBrand(){
    if(document.querySelector('[data-platform-brand]'))return;
    const mark=document.createElement('div');mark.className='tournament-platform-mark';mark.dataset.platformBrand='';
    mark.innerHTML='<img src="icon-app.png" alt=""><span>منصة البطولات الاحترافية</span>';document.body.prepend(mark);
  }
  function configureApp(t,tournamentId){
    if(!t||!tournamentId)return;
    applyTournamentTheme(t);
    const name=t.name_ar||t.name||'البطولة',appName=STATIC_APP_NAMES[tournamentId]||name,base=new URL('.',location.href),start=new URL('tournament.html',base);
    start.searchParams.set('id',tournamentId);start.searchParams.set('standalone','1');
    const icon=t.cup_logo_url||t.logo_url||new URL('icon-app.png',base).href;
    const isEurope=tournamentId===EUROPE_TOURNAMENT_ID;
    const staticInstallIcon=STATIC_INSTALL_ICONS[tournamentId];
    const installIcon=staticInstallIcon?new URL(staticInstallIcon,base).href:(isEurope?new URL('uefa-champions-app-512.png',base).href:icon);
    const colors=themeColors(t);
    const icons=isEurope
      ? [{src:new URL('uefa-champions-app-192.png',base).href,sizes:'192x192',type:'image/png',purpose:'any'},{src:installIcon,sizes:'512x512',type:'image/png',purpose:'any maskable'}]
      : [{src:icon,sizes:'any',purpose:'any'},{src:new URL('icon-app.png',base).href,sizes:'192x192',type:'image/png',purpose:'any maskable'},{src:new URL('icon-app-512.png',base).href,sizes:'512x512',type:'image/png',purpose:'any maskable'}];
    const manifest={id:base.pathname+'tournament-'+tournamentId,name:appName,short_name:appName.slice(0,28),description:'التطبيق الرسمي لمتابعة '+name,lang:'ar',dir:'rtl',display:'standalone',orientation:'any',start_url:start.href,scope:base.pathname,background_color:colors.primary,theme_color:colors.primary,icons};
    let link=document.querySelector('link[rel="manifest"]');if(!link){link=document.createElement('link');link.rel='manifest';document.head.appendChild(link);}
    const staticManifest=STATIC_MANIFESTS[tournamentId];
    if(staticManifest)link.href=new URL(staticManifest,base).href;
    else{if(manifestUrl)URL.revokeObjectURL(manifestUrl);manifestUrl=URL.createObjectURL(new Blob([JSON.stringify(manifest)],{type:'application/manifest+json'}));link.href=manifestUrl;}
    const touch=document.querySelector('link[rel="apple-touch-icon"]');if(touch)touch.href=installIcon;
    let appleTitle=document.querySelector('meta[name="apple-mobile-web-app-title"]');
    if(!appleTitle){appleTitle=document.createElement('meta');appleTitle.name='apple-mobile-web-app-title';document.head.appendChild(appleTitle);}
    appleTitle.content=appName.slice(0,28);
    document.title=appName;return manifest;
  }
  if(isolated)document.documentElement.classList.add('tournament-isolated');
  document.addEventListener('DOMContentLoaded',function(){
    if(!isolated)return;document.body.classList.add('tournament-isolated');decorate(document);
    document.addEventListener('click',event=>{
      const link=event.target.closest?.('a[href]');if(!link)return;
      const next=scopedUrl(link.getAttribute('href'));
      if(next===''){event.preventDefault();event.stopPropagation();return;}
      if(next!==link.getAttribute('href'))link.setAttribute('href',next);
    },true);
    new MutationObserver(records=>records.forEach(record=>{
      if(record.type==='attributes')decorateLink(record.target);
      else record.addedNodes.forEach(decorate);
    })).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['href']});
  });
  window.TournamentScope={isIsolated:isolated,rootTournamentId,scopedUrl,decorate,themeColors,themePalette,applyTournamentTheme,decorateTournamentNav,configureApp,contrastText,mixColor,normalizeHex};
})();
