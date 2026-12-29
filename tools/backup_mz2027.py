#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
النسخة الاحتياطية اليومية لبطولة كأس منصور 2027 (ملف Excel يمكن مواصلة البطولة به يدويًا).
- يقرأ البيانات العامة فقط (نفس ما يراه الجمهور) بالمفتاح العام الموجود أصلًا في supabase-config.js.
- لا يكتب أي مفاتيح ولا وثائق شخصية (لا صور هوية ولا جوازات ولا رموز دخول).
- الناتج: backups/mz2027-latest.xlsx ونسخة مؤرخة backups/mz2027-YYYY-MM-DD.xlsx
"""
import json, os, re, sys, urllib.request, urllib.parse, datetime
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

TID = 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'backups')

cfg = open(os.path.join(ROOT, 'supabase-config.js'), encoding='utf-8').read()
URL = re.search(r'SUPABASE_URL\s*=\s*"([^"]+)"', cfg).group(1)
KEY = re.search(r'SUPABASE_ANON_KEY\s*=\s*"([^"]+)"', cfg).group(1)

def get(path, params):
    q = urllib.parse.urlencode(params, safe='(),.*:')
    req = urllib.request.Request(f'{URL}/rest/v1/{path}?{q}', headers={'apikey': KEY, 'Authorization': 'Bearer ' + KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))

def rpc(fn, body):
    req = urllib.request.Request(f'{URL}/rest/v1/rpc/{fn}', data=json.dumps(body).encode(), method='POST',
                                 headers={'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))

FIX = os.environ.get('BACKUP_FIXTURES')  # للاختبار المحلي فقط
if FIX:
    _f = lambda n: json.load(open(os.path.join(FIX, n + '.json'), encoding='utf-8'))
    get = lambda path, params: {'tournaments': [], 'teams': _f('teams'), 'players': _f('players'), 'matches': _f('matches'), 'match_events': _f('events')}[path]
    rpc = lambda fn, body: _f('standings')

T = get('tournaments', {'id': f'eq.{TID}', 'select': 'id,name,season_label'})
teams = get('teams', {'tournament_id': f'eq.{TID}', 'select': 'id,name,name_ar,team_code,group_code,sort_order,coach_name,submitted_by_name,manager_name,primary_color,secondary_color,is_active', 'order': 'sort_order.asc,name.asc'})
players = get('players', {'tournament_id': f'eq.{TID}', 'select': 'id,team_id,full_name_ar,name,number,shirt_number,nationality,role,position,is_goalkeeper,is_active', 'order': 'team_id.asc,number.asc'})
matches = get('matches', {'tournament_id': f'eq.{TID}', 'select': 'id,match_no,round_name,stage_code,match_date,match_time,venue,venue_name,status,home_team_id,away_team_id,home_score,away_score,home_penalties,away_penalties,referee_1,referee_2,commentator,player_of_match_id,home_slot,away_slot', 'order': 'match_no.asc'})
events = get('match_events', {'tournament_id': f'eq.{TID}', 'select': 'id,match_id,team_id,player_id,event_type,event_subtype,minute,manual_player_name,created_at', 'event_type': 'in.(goal,yellow_card,red_card)', 'order': 'minute.asc,created_at.asc'})
try:
    standings = rpc('mz_league_standings', {'p_tournament': TID})
except Exception:
    standings = []

TM = {t['id']: t for t in teams}
PM = {p['id']: p for p in players}
MM = {m['id']: m for m in matches}
tname = lambda i: (TM.get(i) or {}).get('name_ar') or (TM.get(i) or {}).get('name') or ''
pname = lambda p: (p or {}).get('full_name_ar') or (p or {}).get('name') or ''
pnum = lambda p: (p or {}).get('number') if (p or {}).get('number') is not None else (p or {}).get('shirt_number')
done = lambda m: m.get('status') in ('completed', 'finished', 'ended')
STAGE = {'group': 'مرحلة الدوري', 'league': 'مرحلة الدوري', 'quarter_final': 'ربع النهائي', 'semi_final': 'نصف النهائي', 'third_place': 'المركز الثالث', 'final': 'النهائي'}
STATUS = {'completed': 'انتهت', 'finished': 'انتهت', 'ended': 'انتهت', 'live': 'جارية', 'scheduled': 'لم تُلعب'}
stage = lambda m: STAGE.get(m.get('round_name')) or STAGE.get(m.get('stage_code')) or 'مرحلة الدوري'
EV = {'goal': 'هدف', 'yellow_card': 'بطاقة صفراء', 'red_card': 'بطاقة حمراء'}

now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=4)
NAVY, GOLD = '183A56', 'F3CF6E'
FONT = 'Amiri'
FILL_H = PatternFill('solid', fgColor=NAVY)
FILL_T = PatternFill('solid', fgColor='0F2A40')
FILL_IN = PatternFill('solid', fgColor='FFF6D6')   # خانات تكتب فيها
FILL_ALT = PatternFill('solid', fgColor='F4F7FA')
FILL_Q = PatternFill('solid', fgColor='FBF0CC')
FILL_SC = PatternFill('solid', fgColor='EAF1F7')
thin = Side(style='thin', color='C9D3DD'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
RIGHT = Alignment(horizontal='right', vertical='center', wrap_text=True, indent=1, readingOrder=2)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True, readingOrder=2)
LOGMAX = 2000           # آخر سطر يمكن استخدامه في سجل الأهداف والبطاقات
LOG = "'الأهداف والبطاقات'"
MAT = "'المباريات'"
PLY = "'اللاعبون'"
SEL = "'إدارة مباراة'!$C$4"

wb = Workbook()
TITLE = 'بطولة كأس منصور بن زايد لكرة القدم 2027'

def sheet(title, sub, cols, first=False, at=None):
    """cols = [(عنوان, عرض, 'r' يمين أو 'c' وسط)]"""
    ws = wb.active if first else (wb.create_sheet(index=at) if at is not None else wb.create_sheet())
    ws.title = title[:31]
    ws.sheet_view.rightToLeft = True
    ws.sheet_view.zoomScale = 110
    ws.sheet_properties.tabColor = NAVY
    n = len(cols)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
    c = ws.cell(row=1, column=1, value=f'{TITLE} — {title}')
    c.font = Font(name=FONT, bold=True, size=17, color=GOLD); c.fill = FILL_T; c.alignment = CEN
    ws.row_dimensions[1].height = 40
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
    c = ws.cell(row=2, column=1, value=sub)
    c.font = Font(name=FONT, size=12.5, color='4A5D72'); c.alignment = RIGHT
    ws.row_dimensions[2].height = 28
    for i, (h, w, a) in enumerate(cols, 1):
        c = ws.cell(row=3, column=i, value=h)
        c.font = Font(name=FONT, bold=True, size=13, color='FFFFFF'); c.fill = FILL_H; c.alignment = CEN; c.border = BOX
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[3].height = 34
    ws.freeze_panes = 'A4'
    ws._aligns = [a for _, _, a in cols]
    return ws

def put(ws, r, c, v, fill=None, bold=False, size=13, color=None):
    x = ws.cell(row=r, column=c, value=v)
    x.font = Font(name=FONT, size=size, bold=bold, color=color)
    al = ws._aligns[c - 1] if c - 1 < len(ws._aligns) else 'c'
    x.alignment = RIGHT if al == 'r' else CEN
    x.border = BOX
    if fill: x.fill = fill
    elif r % 2 == 1: x.fill = FILL_ALT
    ws.row_dimensions[r].height = 26
    return x

# ---------- 1) اقرأني ----------
ws = wb.active; ws.title = 'اقرأني'; ws.sheet_view.rightToLeft = True; ws.sheet_view.zoomScale = 115
ws.sheet_properties.tabColor = 'C9A84C'
ws.column_dimensions['A'].width = 30; ws.column_dimensions['B'].width = 84
ws.merge_cells('A1:B1'); c = ws['A1']; c.value = TITLE + ' — النسخة الاحتياطية'
c.font = Font(name=FONT, bold=True, size=18, color=GOLD); c.fill = FILL_T; c.alignment = CEN; ws.row_dimensions[1].height = 44
info = [
    ('آخر تحديث للنسخة', now.strftime('%Y-%m-%d  الساعة %H:%M') + ' (بتوقيت الإمارات)'),
    ('المباريات المنتهية', f'{sum(1 for m in matches if done(m))} من {len(matches)}'),
    ('الأهداف', sum(1 for e in events if e['event_type'] == 'goal')),
    ('البطاقات', f"{sum(1 for e in events if e['event_type'] == 'yellow_card')} صفراء — {sum(1 for e in events if e['event_type'] == 'red_card')} حمراء"),
    ('', ''),
    ('إذا توقفت المنصة يوم مباراة', ''),
    ('1) أثناء المباراة', 'ورقة «الأهداف والبطاقات»: في أول سطر فارغ اختر رقم المباراة، ثم الفريق (يظهر فريقا المباراة فقط)، ثم اللاعب (تظهر قائمة لاعبي الفريق)، ثم النوع والدقيقة. رقم القميص يظهر وحده.'),
    ('2) لمتابعة المباراة', 'ورقة «إدارة مباراة»: اختر رقم المباراة في الخانة الصفراء فتظهر النتيجة والهدافون والبطاقات مرتبة.'),
    ('3) عند نهاية المباراة', 'ورقة «المباريات»: غيّر «الحالة» إلى «انتهت». النتيجة تُحسب من الأهداف المسجلة، واكتب الترجيح إن وُجد.'),
    ('4) الباقي تلقائي', 'الترتيب، ومجاميع كل لاعب في ورقة «اللاعبون».'),
    ('', ''),
    ('الخانات الصفراء', 'تكتب فيها أو تختار منها. باقي الخانات تُحسب تلقائيًا فلا تغيّرها.'),
    ('نقاط مرحلة الدوري', 'فوز 3 — فوز بالترجيح 2 — خسارة بالترجيح 1 — خسارة 0.'),
    ('عند تساوي النقاط', 'الفارق، ثم الأهداف المسجلة، ثم عدد الانتصارات، ثم الفوز بالترجيح، ثم اللعب النظيف، ثم القرعة.'),
    ('الخط', 'الملف بخط الأميري. إن ظهر بخط آخر فثبّت خط Amiri المجاني على الجهاز.'),
]
for i, (a, b) in enumerate(info, 3):
    x = ws.cell(row=i, column=1, value=a); x.font = Font(name=FONT, bold=True, size=14, color=NAVY); x.alignment = RIGHT
    y = ws.cell(row=i, column=2, value=b); y.font = Font(name=FONT, size=14); y.alignment = RIGHT
    ws.row_dimensions[i].height = 44 if len(str(b)) > 80 else 30
    if a and b != '': x.border = y.border = BOX
ws.cell(row=8, column=1).font = Font(name=FONT, bold=True, size=15, color='B23A3A')
ws.cell(row=14, column=1).fill = FILL_IN; ws.cell(row=14, column=2).fill = FILL_IN

# ---------- 2) المباريات ----------
wm = sheet('المباريات', 'عند انتهاء مباراة اختر «انتهت» في عمود الحالة؛ النتيجة تُحسب من الأهداف المسجلة. الترجيح يُكتب يدويًا.',
           [('م', 6, 'c'), ('المرحلة', 16, 'r'), ('التاريخ', 14, 'c'), ('الوقت', 9, 'c'), ('الفريق الأول', 22, 'r'),
            ('أهداف الأول', 11, 'c'), ('أهداف الثاني', 11, 'c'), ('الفريق الثاني', 22, 'r'), ('ترجيح الأول', 11, 'c'), ('ترجيح الثاني', 11, 'c'),
            ('الحالة', 11, 'c'), ('نجم المباراة', 24, 'r'), ('ن1', 5, 'c'), ('ن2', 5, 'c'), ('ق1', 5, 'c'), ('ق2', 5, 'c'), ('ف1', 5, 'c'), ('ف2', 5, 'c')])
lg = lambda col: f"{LOG}!${col}$4:${col}${LOGMAX}"
for r, m in enumerate(matches, 4):
    pom = PM.get(m.get('player_of_match_id'))
    hn = tname(m.get('home_team_id')) or (m.get('home_slot') or '')
    an = tname(m.get('away_team_id')) or (m.get('away_slot') or '')
    pens = done(m) and (m.get('home_penalties') or m.get('away_penalties'))
    for c, v in enumerate([m.get('match_no'), stage(m), m.get('match_date'), (m.get('match_time') or '')[:5], hn, None, None, an,
                           m.get('home_penalties') if pens else None, m.get('away_penalties') if pens else None,
                           'انتهت' if done(m) else 'لم تُلعب', pname(pom)], 1):
        put(wm, r, c, v, FILL_IN if c in (9, 10, 11, 12) or (c in (5, 8) and not tname(m.get('home_team_id' if c == 5 else 'away_team_id'))) else None)
    if done(m):   # نتيجة رسمية من المنصة
        put(wm, r, 6, m.get('home_score'), bold=True, size=15); put(wm, r, 7, m.get('away_score'), bold=True, size=15)
    else:         # تُحسب من سجل الأهداف عند اختيار «انتهت»
        gh = f'COUNTIFS({lg("A")},$A{r},{lg("F")},$E{r},{lg("C")},"هدف")+COUNTIFS({lg("A")},$A{r},{lg("F")},$H{r},{lg("C")},"هدف عكسي")'
        ga = f'COUNTIFS({lg("A")},$A{r},{lg("F")},$H{r},{lg("C")},"هدف")+COUNTIFS({lg("A")},$A{r},{lg("F")},$E{r},{lg("C")},"هدف عكسي")'
        put(wm, r, 6, f'=IF($K{r}="انتهت",{gh},"")', FILL_SC, bold=True, size=15)
        put(wm, r, 7, f'=IF($K{r}="انتهت",{ga},"")', FILL_SC, bold=True, size=15)
    f = f'=IF(OR(F{r}="",G{r}=""),"",IF(F{r}>G{r},"ف",IF(F{r}<G{r},"خ",IF(OR(I{r}="",J{r}=""),"ت",IF(I{r}>J{r},"فت",IF(I{r}<J{r},"خت","ت"))))))'
    g = f'=IF(OR(F{r}="",G{r}=""),"",IF(G{r}>F{r},"ف",IF(G{r}<F{r},"خ",IF(OR(I{r}="",J{r}=""),"ت",IF(J{r}>I{r},"فت",IF(J{r}<I{r},"خت","ت"))))))'
    put(wm, r, 13, f); put(wm, r, 14, g)
    pts = lambda col: f'=IF({col}{r}="","",IF({col}{r}="ف",3,IF({col}{r}="فت",2,IF({col}{r}="خ",0,1))))'
    put(wm, r, 15, pts('M')); put(wm, r, 16, pts('N'))
    put(wm, r, 17, f'=E{r}'); put(wm, r, 18, f'=H{r}')     # فريقا المباراة متجاوران لقائمة الاختيار
for col in ('M', 'N', 'O', 'P', 'Q', 'R'):
    wm.column_dimensions[col].hidden = True
NM = len(matches) + 3
dv = DataValidation(type='list', formula1='"انتهت,لم تُلعب"', allow_blank=True); wm.add_data_validation(dv); dv.add(f'K4:K{NM}')

# ---------- 3) الترتيب ----------
wt = sheet('الترتيب', 'يُحسب تلقائيًا من ورقة «المباريات». المظلّل: المتأهلون الثمانية إلى ربع النهائي.',
           [('المركز', 9, 'c'), ('الفريق', 24, 'r'), ('لعب', 7, 'c'), ('فوز', 7, 'c'), ('فوز بالترجيح', 12, 'c'),
            ('خسارة بالترجيح', 13, 'c'), ('خسارة', 8, 'c'), ('له', 7, 'c'), ('عليه', 7, 'c'), ('الفارق', 8, 'c'), ('النقاط', 9, 'c'), ('م', 4, 'c')])
order = [s['team_id'] for s in standings] if standings else [t['id'] for t in teams]
order += [t['id'] for t in teams if t['id'] not in order]
st, home, away = f"{MAT}!$B$4:$B${NM}", f"{MAT}!$E$4:$E${NM}", f"{MAT}!$H$4:$H${NM}"
rh, ra = f"{MAT}!$M$4:$M${NM}", f"{MAT}!$N$4:$N${NM}"
NT = len(order) + 3
for r, tid in enumerate(order, 4):
    q = FILL_Q if r - 3 <= 8 else None
    put(wt, r, 2, tname(tid), q, bold=True)
    tm = f'$B{r}'
    cnt = lambda code: f'COUNTIFS({st},"مرحلة الدوري",{home},{tm},{rh},"{code}")+COUNTIFS({st},"مرحلة الدوري",{away},{tm},{ra},"{code}")'
    put(wt, r, 3, f'=COUNTIFS({st},"مرحلة الدوري",{home},{tm},{rh},"<>")+COUNTIFS({st},"مرحلة الدوري",{away},{tm},{ra},"<>")', q)
    put(wt, r, 4, '=' + cnt('ف'), q); put(wt, r, 5, '=' + cnt('فت'), q); put(wt, r, 6, '=' + cnt('خت'), q); put(wt, r, 7, '=' + cnt('خ'), q)
    put(wt, r, 8, f"=SUMIFS({MAT}!$F$4:$F${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS({MAT}!$G$4:$G${NM},{st},\"مرحلة الدوري\",{away},{tm})", q)
    put(wt, r, 9, f"=SUMIFS({MAT}!$G$4:$G${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS({MAT}!$F$4:$F${NM},{st},\"مرحلة الدوري\",{away},{tm})", q)
    put(wt, r, 10, f'=H{r}-I{r}', q)
    put(wt, r, 11, f"=SUMIFS({MAT}!$O$4:$O${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS({MAT}!$P$4:$P${NM},{st},\"مرحلة الدوري\",{away},{tm})", q, bold=True, size=15, color=NAVY)
    put(wt, r, 12, f'=K{r}*1000000+(J{r}+500)*1000+H{r}*10+D{r}')
    put(wt, r, 1, f'=RANK(L{r},$L$4:$L${NT})', q, bold=True, size=15, color=NAVY)
wt.column_dimensions['L'].hidden = True

# ---------- 4) الأهداف والبطاقات (السجل الذي يُكتب فيه) ----------
EVN = {'goal': 'هدف', 'yellow_card': 'صفراء', 'red_card': 'حمراء'}
we = sheet('الأهداف والبطاقات', 'سطر لكل هدف أو بطاقة. اختر بالترتيب: رقم المباراة ← الفريق ← اللاعب ← النوع، واكتب الدقيقة. الرقم يظهر وحده.',
           [('م المباراة', 11, 'c'), ('الدقيقة', 9, 'c'), ('النوع', 12, 'c'), ('اللاعب', 30, 'r'), ('الرقم', 8, 'c'), ('الفريق', 22, 'r'), ('ت هدف', 4, 'c'), ('ت بطاقة', 4, 'c')])
evs = sorted(events, key=lambda e: ((MM.get(e['match_id']) or {}).get('match_no') or 0, e.get('minute') or 0))
for r, e in enumerate(evs, 4):
    m = MM.get(e['match_id']) or {}; p = PM.get(e.get('player_id'))
    kind = 'هدف عكسي' if (e['event_type'] == 'goal' and e.get('event_subtype') == 'own_goal') else EVN[e['event_type']]
    for c, v in enumerate([m.get('match_no'), e.get('minute'), kind, pname(p) or e.get('manual_player_name') or '', pnum(p), tname(e.get('team_id'))], 1):
        put(we, r, c, v)
NE = len(evs) + 3
EVR = min(LOGMAX, NE + 400)
for r in range(NE + 1, EVR + 1):
    for c in (1, 2, 3, 4, 6): put(we, r, c, None, FILL_IN)
    put(we, r, 5, f'=IF(D{r}="","",IFERROR(INDEX({PLY}!$B$4:$B$1500,MATCH(F{r}&"|"&D{r},{PLY}!$H$4:$H$1500,0)),""))')
for r in range(4, EVR + 1):   # أعمدة مساعدة مخفية لورقة «إدارة مباراة»
    we.cell(row=r, column=7, value=f'=IF(AND(A{r}<>"",A{r}={SEL},LEFT(C{r},3)="هدف"),COUNTIFS($A$4:A{r},{SEL},$C$4:C{r},"هدف*"),"")')
    we.cell(row=r, column=8, value=f'=IF(AND(A{r}<>"",A{r}={SEL},OR(C{r}="صفراء",C{r}="حمراء")),COUNTIFS($A$4:A{r},{SEL},$C$4:C{r},"صفراء")+COUNTIFS($A$4:A{r},{SEL},$C$4:C{r},"حمراء"),"")')
we.column_dimensions['G'].hidden = True; we.column_dimensions['H'].hidden = True
dvm = DataValidation(type='list', formula1=f"={MAT}!$A$4:$A${NM}", allow_blank=True); we.add_data_validation(dvm); dvm.add(f'A4:A{EVR}')
dvk = DataValidation(type='list', formula1='"هدف,هدف عكسي,صفراء,حمراء"', allow_blank=True); we.add_data_validation(dvk); dvk.add(f'C4:C{EVR}')
dvt = DataValidation(type='list', formula1=f"=OFFSET({MAT}!$Q$3,MATCH($A4,{MAT}!$A$4:$A${NM},0),0,1,2)", allow_blank=True); we.add_data_validation(dvt); dvt.add(f'F4:F{EVR}')
dvp = DataValidation(type='list', formula1=f"=OFFSET({PLY}!$C$3,MATCH($F4,{PLY}!$A$4:$A$1500,0),0,COUNTIF({PLY}!$A$4:$A$1500,$F4),1)", allow_blank=True); we.add_data_validation(dvp); dvp.add(f'D4:D{EVR}')

# ---------- 5) اللاعبون ----------
wp = sheet('اللاعبون', 'المجاميع تُحسب تلقائيًا من ورقة «الأهداف والبطاقات». استخدم زر التصفية لترتيب الهدافين.',
           [('الفريق', 22, 'r'), ('الرقم', 8, 'c'), ('اللاعب', 30, 'r'), ('الجنسية', 14, 'r'), ('الأهداف', 10, 'c'), ('صفراء', 9, 'c'), ('حمراء', 9, 'c'), ('م', 4, 'c')])
tsort = {tid: i for i, tid in enumerate(order)}
plist = sorted(players, key=lambda p: (tsort.get(p['team_id'], 99), pnum(p) if pnum(p) is not None else 999))
for r, p in enumerate(plist, 4):
    for c, v in enumerate([tname(p['team_id']), pnum(p), pname(p), p.get('nationality') or ''], 1): put(wp, r, c, v)
    for c, kind in ((5, 'هدف'), (6, 'صفراء'), (7, 'حمراء')):
        put(wp, r, c, f'=COUNTIFS({lg("D")},C{r},{lg("F")},A{r},{lg("C")},"{kind}")', bold=(c == 5))
    wp.cell(row=r, column=8, value=f'=A{r}&"|"&C{r}')
wp.column_dimensions['H'].hidden = True
wp.auto_filter.ref = f'A3:G{len(plist) + 3}'

# ---------- 6) إدارة مباراة (لوحة المباراة) ----------
wd = wb.create_sheet(index=1); wd.title = 'إدارة مباراة'; wd.sheet_view.rightToLeft = True; wd.sheet_view.zoomScale = 110
wd.sheet_properties.tabColor = 'B23A3A'
for col, w in zip('ABCDEFG', (4, 14, 30, 10, 13, 13, 16)): wd.column_dimensions[col].width = w
def cell(ref, v, size=14, bold=False, color=None, fill=None, align=CEN):
    x = wd[ref]; x.value = v; x.font = Font(name=FONT, size=size, bold=bold, color=color); x.alignment = align
    if fill: x.fill = fill
    return x
wd.merge_cells('B1:G1'); cell('B1', TITLE + ' — إدارة مباراة', 18, True, GOLD, FILL_T); wd.row_dimensions[1].height = 44
wd.merge_cells('B2:G2'); cell('B2', 'اختر رقم المباراة في الخانة الصفراء. الأحداث تُسجَّل في ورقة «الأهداف والبطاقات» وتظهر هنا مرتبة.', 12.5, color='4A5D72', align=RIGHT)
cell('B4', 'رقم المباراة', 15, True, NAVY, align=RIGHT)
nxt = next((m for m in matches if not done(m)), matches[-1] if matches else {})
cell('C4', nxt.get('match_no'), 20, True, NAVY, FILL_IN); wd['C4'].border = Border(left=Side('medium', color=GOLD), right=Side('medium', color=GOLD), top=Side('medium', color=GOLD), bottom=Side('medium', color=GOLD))
dvs = DataValidation(type='list', formula1=f"={MAT}!$A$4:$A${NM}", allow_blank=False); wd.add_data_validation(dvs); dvs.add('C4')
mrow = f'MATCH($C$4,{MAT}!$A$4:$A${NM},0)'
ix = lambda col: f'=IFERROR(INDEX({MAT}!${col}$4:${col}${NM},{mrow}),"")'
cell('D4', 'المرحلة', 13, True, NAVY); wd.merge_cells('F4:G4'); cell('F4', ix('B'), 14)
cell('B5', 'التاريخ والوقت', 13, True, NAVY, align=RIGHT); wd.merge_cells('C5:G5')
cell('C5', f'=IFERROR(TEXT(INDEX({MAT}!$C$4:$C${NM},{mrow}),"yyyy-mm-dd")&"   —   "&INDEX({MAT}!$D$4:$D${NM},{mrow}),"")', 13)
for r in (4, 5): wd.row_dimensions[r].height = 34
# لوحة النتيجة (من السجل)
cnt = lambda team_ref, own_team_ref: (f'COUNTIFS({lg("A")},$C$4,{lg("F")},{team_ref},{lg("C")},"هدف")'
                                       f'+COUNTIFS({lg("A")},$C$4,{lg("F")},{own_team_ref},{lg("C")},"هدف عكسي")')
wd.merge_cells('B7:C7'); cell('B7', ix('E'), 20, True, 'FFFFFF', FILL_H)
wd.merge_cells('D7:E7'); cell('D7', 'النتيجة', 13, True, NAVY, FILL_SC)
wd.merge_cells('F7:G7'); cell('F7', ix('H'), 20, True, 'FFFFFF', FILL_H)
wd.merge_cells('B8:C8'); cell('B8', f'={cnt("$B$7","$F$7")}', 30, True, NAVY, FILL_SC)
wd.merge_cells('D8:E8'); cell('D8', '-', 26, True, NAVY, FILL_SC)
wd.merge_cells('F8:G8'); cell('F8', f'={cnt("$F$7","$B$7")}', 30, True, NAVY, FILL_SC)
wd.row_dimensions[7].height = 40; wd.row_dimensions[8].height = 52
wd.merge_cells('B9:G9')
cell('B9', f'=IFERROR(IF(INDEX({MAT}!$I$4:$I${NM},{mrow})="","","ركلات الترجيح: "&INDEX({MAT}!$I$4:$I${NM},{mrow})&" - "&INDEX({MAT}!$J$4:$J${NM},{mrow})),"")', 14, True, '8A6A12')
# جدولا الأهداف والبطاقات
def table(top, title, key_col, kind_label):
    wd.merge_cells(f'B{top}:G{top}'); cell(f'B{top}', title, 15, True, 'FFFFFF', FILL_H)
    for col, h in zip('BCDEF', ('الدقيقة', 'اللاعب', 'الرقم', kind_label, 'الفريق')):
        cell(f'{col}{top + 1}', h, 13, True, NAVY, FILL_SC)
    wd.merge_cells(f'F{top + 1}:G{top + 1}')
    for k in range(1, 16):
        r = top + 1 + k
        m_ = f'MATCH({k},{LOG}!${key_col}$4:${key_col}${LOGMAX},0)'
        g = lambda col: f'=IFERROR(INDEX({LOG}!${col}$4:${col}${LOGMAX},{m_}),"")'
        wd.merge_cells(f'F{r}:G{r}')
        for col, src, al in (('B', 'B', CEN), ('C', 'D', RIGHT), ('D', 'E', CEN), ('E', 'C', CEN), ('F', 'F', RIGHT)):
            x = cell(f'{col}{r}', g(src), 13, col == 'C', align=al)
            x.border = BOX
            if k % 2 == 0: x.fill = FILL_ALT
        wd[f'G{r}'].border = BOX
        wd.row_dimensions[r].height = 24
table(11, '⚽ الأهداف', 'G', 'النوع')
table(29, '🟨🟥 البطاقات', 'H', 'البطاقة')
wd.freeze_panes = 'A6'

# ---------- 7) الهدافون (حتى تاريخ النسخة) ----------
gc = defaultdict(int)
for e in events:
    if e['event_type'] == 'goal' and e.get('event_subtype') != 'own_goal':
        gc[(e.get('player_id') or ('m:' + (e.get('manual_player_name') or '')), e.get('team_id'))] += 1
wsct = sheet('الهدافون', 'حتى وقت النسخة. المجاميع الحية في ورقة «اللاعبون».',
             [('الترتيب', 9, 'c'), ('اللاعب', 30, 'r'), ('الرقم', 8, 'c'), ('الفريق', 22, 'r'), ('الأهداف', 10, 'c')])
rank, prev = 0, None
for i, ((pid, tid), n) in enumerate(sorted(gc.items(), key=lambda x: (-x[1], pname(PM.get(x[0][0])))), 4):
    if n != prev: rank, prev = i - 3, n
    p = PM.get(pid)
    for c, v in enumerate([rank, pname(p) or str(pid)[2:], pnum(p), tname(tid), n], 1): put(wsct, i, c, v, bold=c == 5)

# ---------- 8) البطاقات ----------
cc = defaultdict(lambda: [0, 0])
for e in events:
    if e['event_type'] in ('yellow_card', 'red_card'):
        cc[(e.get('player_id') or ('m:' + (e.get('manual_player_name') or '')), e.get('team_id'))][0 if e['event_type'] == 'yellow_card' else 1] += 1
wc = sheet('البطاقات', 'حتى وقت النسخة. المجاميع الحية في ورقة «اللاعبون».',
           [('#', 6, 'c'), ('اللاعب', 30, 'r'), ('الرقم', 8, 'c'), ('الفريق', 22, 'r'), ('صفراء', 9, 'c'), ('حمراء', 9, 'c')])
for i, ((pid, tid), (y, rr)) in enumerate(sorted(cc.items(), key=lambda x: (-x[1][1], -x[1][0])), 4):
    p = PM.get(pid)
    for c, v in enumerate([i - 3, pname(p) or str(pid)[2:], pnum(p), tname(tid), y or None, rr or None], 1): put(wc, i, c, v)

# ---------- 9) الفرق ----------
npl = defaultdict(int)
for p in players: npl[p['team_id']] += 1
wtm = sheet('الفرق', 'بيانات الفرق المسجلة.',
            [('م', 5, 'c'), ('الفريق', 24, 'r'), ('رمز القرعة', 12, 'c'), ('المدرب', 22, 'r'), ('الإداري', 22, 'r'), ('عدد اللاعبين', 13, 'c')])
for i, tid in enumerate(order, 4):
    t = TM.get(tid) or {}
    for c, v in enumerate([i - 3, tname(tid), t.get('team_code') or t.get('group_code') or '', t.get('coach_name') or '', t.get('submitted_by_name') or t.get('manager_name') or '', npl[tid]], 1):
        put(wtm, i, c, v)

for w in wb.worksheets:
    w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.sheet_properties.pageSetUpPr.fitToPage = True; w.page_setup.fitToHeight = 0

os.makedirs(OUT, exist_ok=True)
latest = os.path.join(OUT, 'mz2027-latest.xlsx')
wb.save(latest)
# بصمة البيانات: لا تُسجَّل نسخة جديدة إلا إذا تغيّرت البيانات فعلًا
import hashlib
digest = hashlib.sha256(json.dumps(['layout-3', teams, players, matches, events, standings], ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
open(os.path.join(OUT, 'mz2027-latest.hash'), 'w').write(digest + '\n')
# نسخة مؤرخة لكل يوم لُعبت فيه مباريات (اليوم أو الأمس بتوقيت الإمارات)
days = {now.strftime('%Y-%m-%d'), (now - datetime.timedelta(days=1)).strftime('%Y-%m-%d')}
played = sorted({m.get('match_date') for m in matches if m.get('match_date') in days})
for d in played:
    wb.save(os.path.join(OUT, f'mz2027-{d}.xlsx'))
print('saved', latest, 'dated', played, 'matches', len(matches), 'events', len(events), 'players', len(players), 'hash', digest[:12])
