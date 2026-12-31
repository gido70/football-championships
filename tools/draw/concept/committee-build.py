import json,base64,sys
R=json.load(open('/home/claude/repo/tools/draw/schedules-2027.json'))
L='ABCD'
D={}
for key,n in (('18A',18),('19C',19),('20A',20)):
    o=R[key];sch=o['sch']
    D[n]=dict(sizes={18:[3]*6,19:[4,4,4,4,3],20:[4]*5}[n],
      sch=[[d,[[f"{a[0]}{L[a[1]]}",f"{b[0]}{L[b[1]]}"] for a,b in sch[d]]] for d in sorted(sch)],
      ko=o['ko'],per=3 if n!=19 else 4)
real = False  # الأسماء الحقيقية لا توضع في المستودع العام
NAMES=[f'فريق {i}' for i in range(1,21)]
cup=base64.b64encode(open('/home/claude/repo/assets/brand/mz27-cup-gold.png','rb').read()).decode()
html=open('tpl.html').read().replace('__DATA__',json.dumps(dict(D=D,NAMES=NAMES),ensure_ascii=False)).replace('__CUP__',cup)
open('index.html' if real else 'index_neutral.html','w').write(html)
print('ok',len(html)//1024,'KB')
