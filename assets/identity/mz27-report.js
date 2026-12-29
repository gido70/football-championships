/* V0.54.2 — هوية التقارير المطبوعة لبطولة كأس منصور 2027 فقط
   (تقرير الحكم، قائمتا المعلّق، محضر المباراة، وتقارير صفحة الإحصائيات).
   لا يؤثر على أي بطولة أخرى: كل صفحة تستدعيه فقط عندما تكون البطولة 2027. */
(function(){
  var TID='c983ee0c-4434-470d-b0a2-6e6efe1ad650';
  var base=(function(){try{var s=document.currentScript&&document.currentScript.src;return s?s.replace(/assets\/identity\/mz27-report\.js.*$/,''):''}catch(_){return ''}})();
  var cup=base+'assets/brand/mz27-cup-gold.png';
  var css=[
    '*{font-family:"Amiri",serif!important}',
    'body{color:#14212f}',
    'h1,.report-title{color:#183a56!important;font-weight:700}',
    'h2,.report-section-title{color:#183a56!important}',
    'th{font-weight:700}',
    'td{font-size:inherit}',
    'table{font-size:1.08em}',
    '.mz27-lh{background:linear-gradient(120deg,#183a56 0%,#234b66 55%,#28658d 100%);color:#fff;padding:4mm 8mm 3.5mm;display:grid;grid-template-columns:22mm 1fr 22mm;align-items:center;border-bottom:3px solid #c9a84c;margin:0 0 3mm;-webkit-print-color-adjust:exact;print-color-adjust:exact}',
    '.mz27-lh img{width:19mm;height:23mm;object-fit:contain;border:0!important;background:none!important}',
    '.mz27-lh .t{text-align:center}',
    '.mz27-lh .t b{display:block;font-size:22pt;color:#f3cf6e;line-height:1.25;text-shadow:-1px -1px 0 #000,1px -1px 0 #000,-1px 1px 0 #000,1px 1px 0 #000}',
    '.mz27-lh .t span{display:block;font-size:13pt;font-weight:700;margin-top:.5mm;color:#fff}',
    '.report-letterhead,.report-letterhead-fallback{margin:0!important}',
    '.full-score-card .score-value{direction:rtl!important}',
    '*{-webkit-print-color-adjust:exact;print-color-adjust:exact}',
    '@page{@bottom-right{content:"صادر عن اللجنة المنظمة — بطولة كأس منصور بن زايد لكرة القدم 2027";font-family:"Amiri",serif;font-size:9pt;color:#5d6f83}@bottom-left{content:"صفحة " counter(page) " من " counter(pages);font-family:"Amiri",serif;font-size:9pt;color:#5d6f83}}'
  ].join('\n');
  window.MZ27Report={
    TID:TID,
    primary:'#183a56',
    is:function(id){return id===TID},
    letterhead:function(){
      return '<div class="mz27-lh"><img src="'+cup+'" alt=""><div class="t"><b>بطولة كأس منصور بن زايد</b><span>لكرة القدم — النسخة 2027</span></div><span></span></div>';
    },
    head:function(){
      return '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&display=swap" rel="stylesheet"><style id="mz27-report">'+css+'</style>';
    },
    round:function(code){return ({group:'مرحلة الدوري',league:'مرحلة الدوري',quarter_final:'ربع النهائي',semi_final:'نصف النهائي',third_place:'مباراة المركز الثالث',final:'المباراة النهائية'})[code]||code||''},
    status:function(s){return ({completed:'انتهت',finished:'انتهت',ended:'انتهت',live:'جارية',scheduled:'لم تُلعب بعد'})[s]||s||''}
  };
})();
