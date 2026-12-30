/* V0.55.0 — تنسيق موحّد لكل ملفات Excel التي تصدرها المنصة (يتطلب vendor/xlsx-js-style.bundle.js):
   خط الأميري، الورقة تفتح من اليمين، شريط عنوان، رأس كحلي، صفوف متناوبة، عرض أعمدة مناسب. */
(function(){
  var NAVY='183A56',GOLD='F3CF6E',DARK='0F2A40',ALT='F4F7FA',LINE='C9D3DD',F='Amiri';
  var border={top:{style:'thin',color:{rgb:LINE}},bottom:{style:'thin',color:{rgb:LINE}},left:{style:'thin',color:{rgb:LINE}},right:{style:'thin',color:{rgb:LINE}}};
  function styleSheet(ws,title,noTitle){
    var X=window.XLSX;
    var aoa=X.utils.sheet_to_json(ws,{header:1,raw:true,defval:''});
    if(!aoa.length)return ws;
    var ncol=Math.max.apply(null,aoa.map(function(r){return r.length}))||1;
    var off=noTitle?0:1;
    var out=X.utils.aoa_to_sheet(noTitle?aoa:[[title]].concat(aoa));
    out['!merges']=(noTitle?[]:[{s:{r:0,c:0},e:{r:0,c:Math.max(0,ncol-1)}}]).concat((ws['!merges']||[]).map(function(m){return {s:{r:m.s.r+off,c:m.s.c},e:{r:m.e.r+off,c:m.e.c}}}));
    var rng=X.utils.decode_range(out['!ref']);var widths=[];
    for(var R=rng.s.r;R<=rng.e.r;R++){
      for(var C=0;C<ncol;C++){
        var ref=X.utils.encode_cell({r:R,c:C});var cell=out[ref];
        if(!cell){cell=out[ref]={t:'s',v:''};}
        var isNum=typeof cell.v==='number';
        if(R===0&&!noTitle){cell.s={font:{name:F,sz:16,bold:true,color:{rgb:GOLD}},fill:{fgColor:{rgb:DARK}},alignment:{horizontal:'center',vertical:'center',readingOrder:2}};continue;}
        if(R===off){cell.s={font:{name:F,sz:13,bold:true,color:{rgb:'FFFFFF'}},fill:{fgColor:{rgb:NAVY}},alignment:{horizontal:'center',vertical:'center',wrapText:true,readingOrder:2},border:border};}
        else{cell.s={font:{name:F,sz:12},alignment:{horizontal:isNum?'center':'right',vertical:'center',wrapText:true,readingOrder:2,indent:isNum?0:1},border:border};if((R-off)%2===1)cell.s.fill={fgColor:{rgb:ALT}};}
        var len=String(cell.v==null?'':cell.v).length;widths[C]=Math.max(widths[C]||6,Math.min(48,Math.ceil(len*1.15)+4));
      }
    }
    out['!cols']=widths.map(function(w){return {wch:w}});
    var rows=noTitle?[{hpt:30}]:[{hpt:36},{hpt:30}];for(var i=rows.length;i<=rng.e.r;i++)rows.push({hpt:24});out['!rows']=rows;
    if(ws['!cols']&&ws['!cols'].length)out['!cols']=ws['!cols'].map(function(c,i){return {wch:Math.max((c&&c.wch)||0,widths[i]||8)}});
    return out;
  }
  window.mzStyleWorkbook=function(wb,title,opt){
    try{
      if(!window.XLSX||!wb||!wb.SheetNames)return wb;
      title=title||'بطولة كأس منصور بن زايد لكرة القدم';
      var nt=!!(opt&&opt.noTitle);
      wb.SheetNames.forEach(function(n){wb.Sheets[n]=styleSheet(wb.Sheets[n],title+' — '+n,nt)});
      wb.Workbook=wb.Workbook||{};wb.Workbook.Views=[{RTL:true}];
    }catch(e){console.warn('excel-style',e)}
    return wb;
  };
})();
