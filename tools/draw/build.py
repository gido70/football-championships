# V0.60.0 مولّد صفحة القرعة الحية. المدخلات: schedules-2027.json (جداول 18A و19C و20A) وخطوط @fontsource. الناتج: draw-live-2027.html
import json,base64
R=json.load(open('/home/claude/opts/res3.json'))
L='ABCD'
def code(t): return f"{t[0]}{L[t[1]]}"
T={}
for key,n in (('18A',18),('19C',19),('20A',20)):
    o=R[key]
    T[str(n)]=dict(sizes={'18':[3]*6,'19':[4,4,4,4,3],'20':[4]*5}[str(n)],
      league=[[d,[[code(a),code(b)] for a,b in ms]] for d,ms in sorted(o['sch'].items())],
      ko=o['ko'])
NAMES=[f'فريق {i}' for i in range(1,21)]  # أسماء محايدة: ترتيب الفرق الحقيقي سرّي ولا يوضع في المستودع العام
F='/tmp/fnt/node_modules/@fontsource/'
def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
fonts=f"""@font-face{{font-family:Alx;font-weight:400;src:url(data:font/woff2;base64,{b64(F+'alexandria/files/alexandria-arabic-400-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF}}
@font-face{{font-family:Alx;font-weight:400;src:url(data:font/woff2;base64,{b64(F+'alexandria/files/alexandria-latin-400-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF}}
@font-face{{font-family:Alx;font-weight:800;src:url(data:font/woff2;base64,{b64(F+'alexandria/files/alexandria-arabic-800-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF}}
@font-face{{font-family:Alx;font-weight:800;src:url(data:font/woff2;base64,{b64(F+'alexandria/files/alexandria-latin-800-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF}}
@font-face{{font-family:Ami;font-weight:700;src:url(data:font/woff2;base64,{b64(F+'amiri/files/amiri-arabic-700-normal.woff2')}) format('woff2')}}"""
ball=b64('/home/claude/repo/assets/brand/mz27-ball-flame.png')
cup=b64('/home/claude/repo/assets/brand/mz27-cup-gold.png')
html=open('template.html').read().replace('/*FONTS*/',fonts).replace('__DATA__',json.dumps(dict(T=T,NAMES=NAMES),ensure_ascii=False)).replace('__BALL__',ball).replace('__CUP__',cup)
open('/home/claude/draw/draw-live.html','w').write(html); print(len(html)//1024,'KB')
