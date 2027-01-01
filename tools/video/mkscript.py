import json,re
S=json.load(open('scenes.json'))
def ts(x): return f"{int(x//60):02d}:{int(x%60):02d}"
def tsr(x): return f"00:{int(x//60):02d}:{int(x%60):02d},{int(round((x%1)*1000)):03d}"
strip=lambda h: re.sub('<[^>]+>','',h or '')
names={'v1':('فيديو المنصة للجمهور','«البطولة كلها في جوالك» — أعلى الصفحة الرئيسية للمنصة'),'v2':('فيديو الإداريين','«قائمة فريقك في دقائق» — للإداريين ولحفل القرعة')}
H={'introA':None}
out=['سيناريو فيديوهي المنصة والإداريين — مسودة 2 (1 يناير 2027)','اللقطات من صفحات المنصة الحقيقية ببيانات وهمية، والدائرة البيضاء تُظهر مكان الضغط في كل خطوة.','']
for v in ('v1','v2'):
    t=0;srt=[];n=1;tt,sub=names[v];tot=sum(s['d'] for s in S[v])
    out+=[f'═══ {tt} ({tot//60}:{tot%60:02d}) ═══',sub,'']
    for i,s in enumerate(S[v]):
        if s.get('title'): head=f"{s.get('k','')} — {strip(s['title'].replace('<br>',' '))}"
        elif i==0: head='الافتتاح'
        elif i==len(S[v])-1: head='الختام'
        else: head=strip(re.search(r'class="h2"[^>]*>(.*?)</div>',s['html']).group(1))
        out.append(f'{ts(t)}–{ts(t+s["d"])}  المشهد {i+1}: {head}')
        if s.get('taps'): out.append(f'   ضغطات على الشاشة: {len(s["taps"])}')
        if s.get('pts'): out.append('   على الشاشة: '+' · '.join(strip(p) for p in s['pts']))
        if s.get('vo'): out.append('   التعليق: «'+s['vo']+'»');srt+=[str(n),f'{tsr(t+0.4)} --> {tsr(t+s["d"]-0.2)}',s['vo'],''];n+=1
        out.append('');t+=s['d']
    open(f'out/{tt.replace(" ","-")}.srt','w').write('\n'.join(srt))
    out+=[f'كلمات التعليق: {sum(len(s.get("vo","").split()) for s in S[v])} كلمة تقريبًا','']
out+=['ملاحظات:','- التعليق مكتوب على الشاشة لأن فيديو الموقع يعمل غالبًا بلا صوت.','- إطار يوتيوب في مشهد البث صورة تمثيلية؛ يظهر البث الحقيقي عند التصوير النهائي.','- تُعاد اللقطات بالأسماء الحقيقية والهوية النهائية بعد دخول الفرق.']
open('out/سيناريو-الفيديوهين.txt','w').write('\n'.join(out))
