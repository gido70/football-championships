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
FONT = 'Tahoma'
FILL_H = PatternFill('solid', fgColor=NAVY)
FILL_T = PatternFill('solid', fgColor='0F2A40')
FILL_IN = PatternFill('solid', fgColor='FFF6D6')   # خانات تكتب فيها
FILL_ALT = PatternFill('solid', fgColor='F4F7FA')
FILL_Q = PatternFill('solid', fgColor='FBF0CC')
thin = Side(style='thin', color='C9D3DD'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
RIGHT = Alignment(horizontal='right', vertical='center', wrap_text=True, indent=1, readingOrder=2)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True, readingOrder=2)

wb = Workbook()
TITLE = 'بطولة كأس منصور بن زايد لكرة القدم 2027'

def sheet(title, sub, cols, first=False):
    """cols = [(عنوان, عرض, 'r' لمحاذاة يمين أو 'c' للوسط)]"""
    ws = wb.active if first else wb.create_sheet()
    ws.title = title[:31]
    ws.sheet_view.rightToLeft = True
    ws.sheet_view.zoomScale = 115
    ws.sheet_properties.tabColor = NAVY
    n = len(cols)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
    c = ws.cell(row=1, column=1, value=f'{TITLE} — {title}')
    c.font = Font(name=FONT, bold=True, size=15, color=GOLD); c.fill = FILL_T; c.alignment = CEN
    ws.row_dimensions[1].height = 34
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
    c = ws.cell(row=2, column=1, value=sub)
    c.font = Font(name=FONT, size=10.5, color='4A5D72'); c.alignment = RIGHT
    ws.row_dimensions[2].height = 22
    for i, (h, w, a) in enumerate(cols, 1):
        c = ws.cell(row=3, column=i, value=h)
        c.font = Font(name=FONT, bold=True, size=11.5, color='FFFFFF'); c.fill = FILL_H; c.alignment = CEN; c.border = BOX
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[3].height = 30
    ws.freeze_panes = 'A4'
    ws._aligns = [a for _, _, a in cols]
    return ws

def put(ws, r, c, v, fill=None, bold=False, size=11.5, color=None):
    x = ws.cell(row=r, column=c, value=v)
    x.font = Font(name=FONT, size=size, bold=bold, color=color)
    x.alignment = RIGHT if ws._aligns[c - 1] == 'r' else CEN
    x.border = BOX
    if fill: x.fill = fill
    elif r % 2 == 1: x.fill = FILL_ALT
    ws.row_dimensions[r].height = 22
    return x

# ---------- 1) اقرأني ----------
ws = wb.active; ws.title = 'اقرأني'; ws.sheet_view.rightToLeft = True; ws.sheet_view.zoomScale = 120
ws.sheet_properties.tabColor = 'C9A84C'
ws.column_dimensions['A'].width = 30; ws.column_dimensions['B'].width = 78
ws.merge_cells('A1:B1'); c = ws['A1']; c.value = TITLE + ' — النسخة الاحتياطية'
c.font = Font(name=FONT, bold=True, size=16, color=GOLD); c.fill = FILL_T; c.alignment = CEN; ws.row_dimensions[1].height = 40
info = [
    ('آخر تحديث للنسخة', now.strftime('%Y-%m-%d  الساعة %H:%M') + ' (بتوقيت الإمارات)'),
    ('المباريات المنتهية', f'{sum(1 for m in matches if done(m))} من {len(matches)}'),
    ('الأهداف', sum(1 for e in events if e['event_type'] == 'goal')),
    ('البطاقات', f"{sum(1 for e in events if e['event_type'] == 'yellow_card')} صفراء — {sum(1 for e in events if e['event_type'] == 'red_card')} حمراء"),
    ('', ''),
    ('إذا توقفت المنصة — ثلاث خطوات فقط', ''),
    ('1) النتيجة', 'ورقة «المباريات»: اكتب أهداف الفريقين (والترجيح إن وُجد) في الخانات الصفراء.'),
    ('2) الهدف والبطاقة', 'ورقة «الأهداف والبطاقات»: سطر جديد لكل هدف أو بطاقة (رقم المباراة، الفريق، اللاعب، النوع، الدقيقة).'),
    ('3) الباقي تلقائي', 'الترتيب، ومجاميع كل لاعب في ورقة «اللاعبون»، تُحسب وحدها.'),
    ('', ''),
    ('الخانات الصفراء', 'تكتب فيها. باقي الخانات تُحسب تلقائيًا فلا تغيّرها.'),
    ('نقاط مرحلة الدوري', 'فوز 3 — فوز بالترجيح 2 — خسارة بالترجيح 1 — خسارة 0.'),
    ('عند تساوي النقاط', 'الفارق، ثم الأهداف المسجلة، ثم عدد الانتصارات، ثم الفوز بالترجيح، ثم اللعب النظيف، ثم القرعة.'),
]
for i, (a, b) in enumerate(info, 3):
    x = ws.cell(row=i, column=1, value=a); x.font = Font(name=FONT, bold=True, size=12, color=NAVY); x.alignment = RIGHT
    y = ws.cell(row=i, column=2, value=b); y.font = Font(name=FONT, size=12); y.alignment = RIGHT
    ws.row_dimensions[i].height = 26
    if a and b != '': x.border = y.border = BOX
for r in (8,):
    ws.cell(row=r, column=1).font = Font(name=FONT, bold=True, size=13, color='B23A3A')
ws.cell(row=13, column=1).fill = FILL_IN; ws.cell(row=13, column=2).fill = FILL_IN

# ---------- 2) المباريات ----------
wm = sheet('المباريات', 'اكتب النتيجة في الخانات الصفراء. الترجيح فقط في مباريات التعادل.',
           [('م', 6, 'c'), ('المرحلة', 15, 'r'), ('التاريخ', 13, 'c'), ('الوقت', 8, 'c'), ('الفريق الأول', 22, 'r'),
            ('أهداف الأول', 10, 'c'), ('أهداف الثاني', 10, 'c'), ('الفريق الثاني', 22, 'r'), ('ترجيح الأول', 10, 'c'), ('ترجيح الثاني', 10, 'c'),
            ('نجم المباراة', 24, 'r'), ('ن1', 5, 'c'), ('ن2', 5, 'c'), ('ق1', 5, 'c'), ('ق2', 5, 'c')])
for r, m in enumerate(matches, 4):
    pom = PM.get(m.get('player_of_match_id'))
    vals = [m.get('match_no'), stage(m), m.get('match_date'), (m.get('match_time') or '')[:5],
            tname(m.get('home_team_id')) or (m.get('home_slot') or ''),
            m.get('home_score') if done(m) else None, m.get('away_score') if done(m) else None,
            tname(m.get('away_team_id')) or (m.get('away_slot') or ''),
            m.get('home_penalties') if done(m) and (m.get('home_penalties') or m.get('away_penalties')) else None,
            m.get('away_penalties') if done(m) and (m.get('home_penalties') or m.get('away_penalties')) else None,
            pname(pom)]
    for c, v in enumerate(vals, 1):
        put(wm, r, c, v, FILL_IN if c in (6, 7, 9, 10) else None, bold=c in (6, 7), size=13 if c in (6, 7) else 11.5)
    f = f'=IF(OR(F{r}="",G{r}=""),"",IF(F{r}>G{r},"ف",IF(F{r}<G{r},"خ",IF(OR(I{r}="",J{r}=""),"ت",IF(I{r}>J{r},"فت",IF(I{r}<J{r},"خت","ت"))))))'
    g = f'=IF(OR(F{r}="",G{r}=""),"",IF(G{r}>F{r},"ف",IF(G{r}<F{r},"خ",IF(OR(I{r}="",J{r}=""),"ت",IF(J{r}>I{r},"فت",IF(J{r}<I{r},"خت","ت"))))))'
    put(wm, r, 12, f); put(wm, r, 13, g)
    pts = lambda col: f'=IF({col}{r}="","",IF({col}{r}="ف",3,IF({col}{r}="فت",2,IF({col}{r}="خ",0,1))))'
    put(wm, r, 14, pts('L')); put(wm, r, 15, pts('M'))
for col in ('L', 'M', 'N', 'O'):
    wm.column_dimensions[col].hidden = True   # أعمدة حساب مخفية
NM = len(matches) + 3

# ---------- 3) الترتيب ----------
wt = sheet('الترتيب', 'يُحسب تلقائيًا من ورقة «المباريات». المظلّل: المتأهلون الثمانية إلى ربع النهائي.',
           [('المركز', 8, 'c'), ('الفريق', 24, 'r'), ('لعب', 7, 'c'), ('فوز', 7, 'c'), ('فوز بالترجيح', 11, 'c'),
            ('خسارة بالترجيح', 12, 'c'), ('خسارة', 8, 'c'), ('له', 7, 'c'), ('عليه', 7, 'c'), ('الفارق', 8, 'c'), ('النقاط', 9, 'c'), ('م', 4, 'c')])
order = [s['team_id'] for s in standings] if standings else [t['id'] for t in teams]
order += [t['id'] for t in teams if t['id'] not in order]
st, home, away = f"'المباريات'!$B$4:$B${NM}", f"'المباريات'!$E$4:$E${NM}", f"'المباريات'!$H$4:$H${NM}"
rh, ra = f"'المباريات'!$L$4:$L${NM}", f"'المباريات'!$M$4:$M${NM}"
NT = len(order) + 3
for r, tid in enumerate(order, 4):
    q = FILL_Q if r - 3 <= 8 else None
    put(wt, r, 2, tname(tid), q, bold=True)
    tm = f'$B{r}'
    cnt = lambda code: f'COUNTIFS({st},"مرحلة الدوري",{home},{tm},{rh},"{code}")+COUNTIFS({st},"مرحلة الدوري",{away},{tm},{ra},"{code}")'
    put(wt, r, 3, f'=COUNTIFS({st},"مرحلة الدوري",{home},{tm},{rh},"<>")+COUNTIFS({st},"مرحلة الدوري",{away},{tm},{ra},"<>")', q)
    put(wt, r, 4, '=' + cnt('ف'), q); put(wt, r, 5, '=' + cnt('فت'), q); put(wt, r, 6, '=' + cnt('خت'), q); put(wt, r, 7, '=' + cnt('خ'), q)
    put(wt, r, 8, f"=SUMIFS('المباريات'!$F$4:$F${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS('المباريات'!$G$4:$G${NM},{st},\"مرحلة الدوري\",{away},{tm})", q)
    put(wt, r, 9, f"=SUMIFS('المباريات'!$G$4:$G${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS('المباريات'!$F$4:$F${NM},{st},\"مرحلة الدوري\",{away},{tm})", q)
    put(wt, r, 10, f'=H{r}-I{r}', q)
    put(wt, r, 11, f"=SUMIFS('المباريات'!$N$4:$N${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS('المباريات'!$O$4:$O${NM},{st},\"مرحلة الدوري\",{away},{tm})", q, bold=True, size=13, color=NAVY)
    put(wt, r, 12, f'=K{r}*1000000+(J{r}+500)*1000+H{r}*10+D{r}')
    put(wt, r, 1, f'=RANK(L{r},$L$4:$L${NT})', q, bold=True, size=13, color=NAVY)
wt.column_dimensions['L'].hidden = True

# ---------- 4) الأهداف والبطاقات (سجل يُكتب فيه) ----------
EVN = {'goal': 'هدف', 'yellow_card': 'صفراء', 'red_card': 'حمراء'}
we = sheet('الأهداف والبطاقات', 'لكل هدف أو بطاقة سطر واحد. للإضافة اكتب في أول سطر فارغ (الخانات الصفراء).',
           [('م المباراة', 10, 'c'), ('الدقيقة', 8, 'c'), ('النوع', 11, 'c'), ('اللاعب', 28, 'r'), ('الرقم', 7, 'c'), ('الفريق', 22, 'r')])
evs = sorted(events, key=lambda e: ((MM.get(e['match_id']) or {}).get('match_no') or 0, e.get('minute') or 0))
for r, e in enumerate(evs, 4):
    m = MM.get(e['match_id']) or {}; p = PM.get(e.get('player_id'))
    kind = 'هدف عكسي' if (e['event_type'] == 'goal' and e.get('event_subtype') == 'own_goal') else EVN[e['event_type']]
    for c, v in enumerate([m.get('match_no'), e.get('minute'), kind, pname(p) or e.get('manual_player_name') or '', pnum(p), tname(e.get('team_id'))], 1):
        put(we, r, c, v)
NE = len(evs) + 3
for r in range(NE + 1, NE + 121):   # 120 سطرًا فارغًا جاهزًا للإدخال اليدوي
    for c in range(1, 7): put(we, r, c, None, FILL_IN)
dv = DataValidation(type='list', formula1='"هدف,هدف عكسي,صفراء,حمراء"', allow_blank=True); we.add_data_validation(dv); dv.add(f'C4:C{NE + 120}')
dvt = DataValidation(type='list', formula1=f"='الترتيب'!$B$4:$B${NT}", allow_blank=True); we.add_data_validation(dvt); dvt.add(f'F4:F{NE + 120}')
EVR = NE + 120

# ---------- 5) اللاعبون (المجاميع تلقائية من السجل) ----------
wp = sheet('اللاعبون', 'المجاميع تُحسب تلقائيًا من ورقة «الأهداف والبطاقات». استخدم زر التصفية لترتيب الهدافين.',
           [('الفريق', 22, 'r'), ('الرقم', 7, 'c'), ('اللاعب', 28, 'r'), ('الجنسية', 13, 'r'), ('الأهداف', 9, 'c'), ('صفراء', 8, 'c'), ('حمراء', 8, 'c')])
tsort = {tid: i for i, tid in enumerate(order)}
plist = sorted(players, key=lambda p: (tsort.get(p['team_id'], 99), pnum(p) if pnum(p) is not None else 999))
lg = lambda col: f"'الأهداف والبطاقات'!${col}$4:${col}${EVR}"
for r, p in enumerate(plist, 4):
    for c, v in enumerate([tname(p['team_id']), pnum(p), pname(p), p.get('nationality') or ''], 1): put(wp, r, c, v)
    for c, kind in ((5, 'هدف'), (6, 'صفراء'), (7, 'حمراء')):
        put(wp, r, c, f'=COUNTIFS({lg("D")},C{r},{lg("F")},A{r},{lg("C")},"{kind}")', bold=(c == 5))
wp.auto_filter.ref = f'A3:G{len(plist) + 3}'

# ---------- 6) الهدافون (حتى تاريخ النسخة) ----------
gc = defaultdict(int)
for e in events:
    if e['event_type'] == 'goal' and e.get('event_subtype') != 'own_goal':
        gc[(e.get('player_id') or ('m:' + (e.get('manual_player_name') or '')), e.get('team_id'))] += 1
wsct = sheet('الهدافون', 'حتى وقت النسخة. المجاميع الحية في ورقة «اللاعبون».',
             [('الترتيب', 9, 'c'), ('اللاعب', 28, 'r'), ('الرقم', 7, 'c'), ('الفريق', 22, 'r'), ('الأهداف', 9, 'c')])
rank, prev = 0, None
for i, ((pid, tid), n) in enumerate(sorted(gc.items(), key=lambda x: (-x[1], pname(PM.get(x[0][0])))), 4):
    if n != prev: rank, prev = i - 3, n
    p = PM.get(pid)
    for c, v in enumerate([rank, pname(p) or str(pid)[2:], pnum(p), tname(tid), n], 1): put(wsct, i, c, v, bold=c == 5)

# ---------- 7) البطاقات (حتى تاريخ النسخة) ----------
cc = defaultdict(lambda: [0, 0])
for e in events:
    if e['event_type'] in ('yellow_card', 'red_card'):
        cc[(e.get('player_id') or ('m:' + (e.get('manual_player_name') or '')), e.get('team_id'))][0 if e['event_type'] == 'yellow_card' else 1] += 1
wc = sheet('البطاقات', 'حتى وقت النسخة. المجاميع الحية في ورقة «اللاعبون».',
           [('#', 6, 'c'), ('اللاعب', 28, 'r'), ('الرقم', 7, 'c'), ('الفريق', 22, 'r'), ('صفراء', 8, 'c'), ('حمراء', 8, 'c')])
for i, ((pid, tid), (y, rr)) in enumerate(sorted(cc.items(), key=lambda x: (-x[1][1], -x[1][0])), 4):
    p = PM.get(pid)
    for c, v in enumerate([i - 3, pname(p) or str(pid)[2:], pnum(p), tname(tid), y or None, rr or None], 1): put(wc, i, c, v)

# ---------- 8) الفرق ----------
npl = defaultdict(int)
for p in players: npl[p['team_id']] += 1
wtm = sheet('الفرق', 'بيانات الفرق المسجلة.',
            [('م', 5, 'c'), ('الفريق', 24, 'r'), ('رمز القرعة', 11, 'c'), ('المدرب', 22, 'r'), ('الإداري', 22, 'r'), ('عدد اللاعبين', 12, 'c')])
for i, tid in enumerate(order, 4):
    t = TM.get(tid) or {}
    for c, v in enumerate([i - 3, tname(tid), t.get('team_code') or t.get('group_code') or '', t.get('coach_name') or '', t.get('submitted_by_name') or t.get('manager_name') or '', npl[tid]], 1):
        put(wtm, i, c, v)

for w in wb.worksheets:
    w.sheet_view.selection[0].activeCell = 'A4'; w.sheet_view.selection[0].sqref = 'A4'
    w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.sheet_properties.pageSetUpPr.fitToPage = True; w.page_setup.fitToHeight = 0

os.makedirs(OUT, exist_ok=True)
latest = os.path.join(OUT, 'mz2027-latest.xlsx')
wb.save(latest)
# بصمة البيانات: لا تُسجَّل نسخة جديدة إلا إذا تغيّرت البيانات فعلًا
import hashlib
digest = hashlib.sha256(json.dumps(['layout-2', teams, players, matches, events, standings], ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
open(os.path.join(OUT, 'mz2027-latest.hash'), 'w').write(digest + '\n')
# نسخة مؤرخة لكل يوم لُعبت فيه مباريات (اليوم أو الأمس بتوقيت الإمارات)
days = {now.strftime('%Y-%m-%d'), (now - datetime.timedelta(days=1)).strftime('%Y-%m-%d')}
played = sorted({m.get('match_date') for m in matches if m.get('match_date') in days})
for d in played:
    wb.save(os.path.join(OUT, f'mz2027-{d}.xlsx'))
print('saved', latest, 'dated', played, 'matches', len(matches), 'events', len(events), 'players', len(players), 'hash', digest[:12])
