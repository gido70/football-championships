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
NAVY, GOLD = '183A56', 'C9A84C'
F_H = Font(name='Arial', bold=True, color='FFFFFF', size=11)
F_B = Font(name='Arial', size=11)
F_T = Font(name='Arial', bold=True, size=16, color=NAVY)
FILL_H = PatternFill('solid', fgColor=NAVY)
FILL_IN = PatternFill('solid', fgColor='FFF8E1')   # خانات الإدخال اليدوي
FILL_F = PatternFill('solid', fgColor='EEF3F8')    # خانات المعادلات
thin = Side(style='thin', color='B8C4D0'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)

wb = Workbook()

def sheet(title, headers, widths, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title[:31]
    ws.sheet_view.rightToLeft = True
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=i, value=h); c.font = F_H; c.fill = FILL_H; c.alignment = CEN; c.border = BOX
        ws.column_dimensions[L(i)].width = widths[i - 1] if i - 1 < len(widths) else 14
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = 'A2'
    return ws

def put(ws, r, c, v, fill=None, bold=False):
    x = ws.cell(row=r, column=c, value=v); x.font = Font(name='Arial', size=11, bold=bold); x.alignment = CEN; x.border = BOX
    if fill: x.fill = fill
    return x

# ---------- 1) دليل النسخة ----------
ws = wb.active; ws.title = 'دليل النسخة'; ws.sheet_view.rightToLeft = True
ws.column_dimensions['A'].width = 34; ws.column_dimensions['B'].width = 70
ws['A1'] = 'بطولة كأس منصور بن زايد لكرة القدم 2027 — النسخة الاحتياطية'; ws['A1'].font = F_T
rows = [
    ('وقت إنشاء النسخة (توقيت الإمارات)', now.strftime('%Y-%m-%d %H:%M')),
    ('الفرق', len(teams)), ('اللاعبون', len(players)), ('المباريات', len(matches)),
    ('المباريات المنتهية', sum(1 for m in matches if done(m))),
    ('الأهداف', sum(1 for e in events if e['event_type'] == 'goal')),
    ('البطاقات الصفراء', sum(1 for e in events if e['event_type'] == 'yellow_card')),
    ('البطاقات الحمراء', sum(1 for e in events if e['event_type'] == 'red_card')),
    ('', ''),
    ('لمواصلة البطولة يدويًا عند توقف المنصة', ''),
    ('1) النتائج', 'ورقة «المباريات»: اكتب أهداف الفريقين في الخانتين الصفراوين، وركلات الترجيح إن وُجدت. النقاط تُحسب تلقائيًا.'),
    ('2) الترتيب', 'ورقة «الترتيب»: تتحدّث تلقائيًا من ورقة المباريات (فوز 3، فوز بالترجيح 2، خسارة بالترجيح 1، خسارة 0). عمود «المركز» يحسب الترتيب بالنقاط ثم الفارق ثم الأهداف.'),
    ('3) الأهداف والبطاقات', 'ورقة «اللاعبون»: لكل لاعب خانات لكل جولة (أهداف، صفراء، حمراء). المجاميع تُحسب تلقائيًا.'),
    ('4) الهدافون والبطاقات', 'أوراق «الهدافون» و«البطاقات» صورة لحظة إنشاء النسخة؛ المجاميع الحية في ورقة «اللاعبون».'),
    ('الخانات الصفراء', 'للإدخال اليدوي'), ('الخانات الرمادية الزرقاء', 'معادلات — لا تكتب فيها'),
    ('معايير التساوي في اللائحة', 'النقاط، الفارق، الأهداف المسجلة، عدد الانتصارات، الفوز بالترجيح، اللعب النظيف (صفراء 1، حمراء 3)، ثم القرعة.'),
]
for i, (a, b) in enumerate(rows, 3):
    ws.cell(row=i, column=1, value=a).font = Font(name='Arial', bold=True, size=11, color=NAVY)
    ws.cell(row=i, column=2, value=b).font = F_B
    ws.cell(row=i, column=2).alignment = Alignment(wrap_text=True, vertical='center', horizontal='right')
ws['A4'].fill = ws['B4'].fill = PatternFill('solid', fgColor='FBF3DC')
ws.cell(row=12, column=2).fill = FILL_IN; ws.cell(row=13, column=2).fill = FILL_F
ws['B17'].fill = FILL_IN; ws['B18'].fill = FILL_F

# ---------- 2) المباريات ----------
H = ['م', 'المرحلة', 'التاريخ', 'الوقت', 'الفريق الأول', 'أهداف الأول', 'أهداف الثاني', 'الفريق الثاني',
     'ترجيح الأول', 'ترجيح الثاني', 'الحالة', 'الملعب', 'الحكم الأول', 'الحكم الثاني', 'نجم المباراة',
     'نتيجة الأول', 'نتيجة الثاني', 'نقاط الأول', 'نقاط الثاني']
wm = sheet('المباريات', H, [6, 15, 12, 8, 24, 11, 11, 24, 11, 11, 11, 16, 16, 16, 24, 11, 11, 10, 10])
for r, m in enumerate(matches, 2):
    pom = PM.get(m.get('player_of_match_id'))
    vals = [m.get('match_no'), stage(m), m.get('match_date'), (m.get('match_time') or '')[:5],
            tname(m.get('home_team_id')) or (m.get('home_slot') or ''),
            m.get('home_score') if done(m) else None, m.get('away_score') if done(m) else None,
            tname(m.get('away_team_id')) or (m.get('away_slot') or ''),
            m.get('home_penalties') if done(m) else None, m.get('away_penalties') if done(m) else None,
            STATUS.get(m.get('status'), m.get('status') or ''), m.get('venue_name') or m.get('venue') or '',
            m.get('referee_1') or '', m.get('referee_2') or '', pname(pom)]
    for c, v in enumerate(vals, 1):
        put(wm, r, c, v, FILL_IN if c in (6, 7, 9, 10) else None)
    # نتيجة كل فريق: ف=فوز، فت=فوز بالترجيح، خت=خسارة بالترجيح، خ=خسارة، ت=تعادل بلا ترجيح
    f = f'=IF(OR(F{r}="",G{r}=""),"",IF(F{r}>G{r},"ف",IF(F{r}<G{r},"خ",IF(OR(I{r}="",J{r}=""),"ت",IF(I{r}>J{r},"فت",IF(I{r}<J{r},"خت","ت"))))))'
    g = f'=IF(OR(F{r}="",G{r}=""),"",IF(G{r}>F{r},"ف",IF(G{r}<F{r},"خ",IF(OR(I{r}="",J{r}=""),"ت",IF(J{r}>I{r},"فت",IF(J{r}<I{r},"خت","ت"))))))'
    put(wm, r, 16, f, FILL_F); put(wm, r, 17, g, FILL_F)
    pts = lambda col: f'=IF({col}{r}="","",IF({col}{r}="ف",3,IF({col}{r}="فت",2,IF({col}{r}="خ",0,1))))'
    put(wm, r, 18, pts('P'), FILL_F); put(wm, r, 19, pts('Q'), FILL_F)
NM = len(matches) + 1
dv = DataValidation(type='list', formula1='"انتهت,جارية,لم تُلعب"', allow_blank=True); wm.add_data_validation(dv); dv.add(f'K2:K{NM + 20}')

# ---------- 3) الترتيب (مرحلة الدوري) — معادلات حية ----------
H = ['المركز', 'الفريق', 'لعب', 'فوز', 'فوز بالترجيح', 'خسارة بالترجيح', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط', 'مؤشر الترتيب']
wt = sheet('الترتيب', H, [8, 26, 7, 7, 12, 13, 8, 7, 7, 8, 9, 12])
order = [s['team_id'] for s in standings] if standings else [t['id'] for t in teams]
order += [t['id'] for t in teams if t['id'] not in order]
R = f'$B$2:$B${NM}'
for r, tid in enumerate(order, 2):
    put(wt, r, 2, tname(tid), bold=True)
    tm = f'$B{r}'
    home, away = f"'المباريات'!$E$2:$E${NM}", f"'المباريات'!$H$2:$H${NM}"
    st = f"'المباريات'!$B$2:$B${NM}"
    rh, ra = f"'المباريات'!$P$2:$P${NM}", f"'المباريات'!$Q$2:$Q${NM}"
    cnt = lambda code: f'COUNTIFS({st},"مرحلة الدوري",{home},{tm},{rh},"{code}")+COUNTIFS({st},"مرحلة الدوري",{away},{tm},{ra},"{code}")'
    put(wt, r, 3, f'=COUNTIFS({st},"مرحلة الدوري",{home},{tm},{rh},"<>")+COUNTIFS({st},"مرحلة الدوري",{away},{tm},{ra},"<>")', FILL_F)
    put(wt, r, 4, '=' + cnt('ف'), FILL_F)
    put(wt, r, 5, '=' + cnt('فت'), FILL_F)
    put(wt, r, 6, '=' + cnt('خت'), FILL_F)
    put(wt, r, 7, '=' + cnt('خ'), FILL_F)
    put(wt, r, 8, f"=SUMIFS('المباريات'!$F$2:$F${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS('المباريات'!$G$2:$G${NM},{st},\"مرحلة الدوري\",{away},{tm})", FILL_F)
    put(wt, r, 9, f"=SUMIFS('المباريات'!$G$2:$G${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS('المباريات'!$F$2:$F${NM},{st},\"مرحلة الدوري\",{away},{tm})", FILL_F)
    put(wt, r, 10, f'=H{r}-I{r}', FILL_F)
    put(wt, r, 11, f"=SUMIFS('المباريات'!$R$2:$R${NM},{st},\"مرحلة الدوري\",{home},{tm})+SUMIFS('المباريات'!$S$2:$S${NM},{st},\"مرحلة الدوري\",{away},{tm})", FILL_F).font = Font(name='Arial', bold=True, size=12)
    put(wt, r, 12, f'=K{r}*1000000+(J{r}+500)*1000+H{r}*10+D{r}', FILL_F)
NT = len(order) + 1
for r in range(2, NT + 1):
    put(wt, r, 1, f'=RANK(L{r},$L$2:$L${NT})', FILL_F).font = Font(name='Arial', bold=True, size=12, color=NAVY)
wt.cell(row=NT + 2, column=2, value='المراكز الثمانية الأولى تتأهل إلى ربع النهائي. عند التساوي التام يُرجع إلى اللائحة (اللعب النظيف ثم القرعة).').font = Font(name='Arial', italic=True, size=10)
if standings:
    wt.cell(row=NT + 3, column=2, value='ترتيب الصفوف = الترتيب الرسمي في المنصة لحظة إنشاء النسخة.').font = Font(name='Arial', italic=True, size=10)

# ---------- 4) اللاعبون — بنفس فكرة ملف 2026 (لكل جولة: أهداف/صفراء/حمراء) ----------
ROUNDS = ['الجولة 1', 'الجولة 2', 'الجولة 3', 'ربع النهائي', 'نصف النهائي', 'المركز الثالث / النهائي']
def round_of(m, team_id):
    s = m.get('round_name') or m.get('stage_code')
    if s in ('quarter_final',): return 3
    if s in ('semi_final',): return 4
    if s in ('third_place', 'final'): return 5
    league = [x for x in matches if (x.get('round_name') in ('group', 'league') or x.get('stage_code') == 'league') and team_id in (x.get('home_team_id'), x.get('away_team_id'))]
    league.sort(key=lambda x: (x.get('match_no') or 0))
    for i, x in enumerate(league):
        if x['id'] == m['id']: return min(i, 2)
    return 0
stat = defaultdict(lambda: [[0, 0, 0] for _ in ROUNDS])
for e in events:
    m = MM.get(e['match_id'])
    if not m or not e.get('player_id'): continue
    if e['event_type'] == 'goal' and e.get('event_subtype') == 'own_goal': continue
    k = {'goal': 0, 'yellow_card': 1, 'red_card': 2}[e['event_type']]
    stat[e['player_id']][round_of(m, e.get('team_id'))][k] += 1
H = ['م', 'الفريق', 'رقم اللاعب', 'اسم اللاعب', 'الجنسية', 'الصفة']
for rn in ROUNDS: H += [f'{rn} — أهداف', f'{rn} — صفراء', f'{rn} — حمراء']
H += ['مجموع الأهداف', 'مجموع الصفراء', 'مجموع الحمراء']
wp = sheet('اللاعبون', H, [5, 24, 9, 30, 14, 12] + [9] * 18 + [11, 11, 11])
wp.row_dimensions[1].height = 48
tsort = {tid: i for i, tid in enumerate(order)}
plist = sorted(players, key=lambda p: (tsort.get(p['team_id'], 99), pnum(p) if pnum(p) is not None else 999))
for r, p in enumerate(plist, 2):
    role = 'حارس' if p.get('is_goalkeeper') else (p.get('role') or p.get('position') or 'لاعب')
    for c, v in enumerate([r - 1, tname(p['team_id']), pnum(p), pname(p), p.get('nationality') or '', role], 1):
        put(wp, r, c, v)
    s = stat.get(p['id'])
    for i in range(len(ROUNDS)):
        for k in range(3):
            v = s[i][k] if s else 0
            put(wp, r, 7 + i * 3 + k, v if v else None, FILL_IN)
    base = 7
    for k, col in enumerate((25, 26, 27)):
        cells = ','.join(f'{L(base + i * 3 + k)}{r}' for i in range(len(ROUNDS)))
        put(wp, r, col, f'=SUM({cells})', FILL_F).font = Font(name='Arial', bold=True, size=11)
wp.auto_filter.ref = f'A1:{L(27)}{len(plist) + 1}'

# ---------- 5) الهدافون (صورة لحظية) ----------
gc = defaultdict(int)
for e in events:
    if e['event_type'] == 'goal' and e.get('event_subtype') != 'own_goal':
        gc[(e.get('player_id') or ('m:' + (e.get('manual_player_name') or '')), e.get('team_id'))] += 1
wsct = sheet('الهدافون', ['الترتيب', 'اللاعب', 'الرقم', 'الفريق', 'الأهداف'], [9, 30, 8, 26, 10])
rank, prev = 0, None
for i, ((pid, tid), n) in enumerate(sorted(gc.items(), key=lambda x: (-x[1], pname(PM.get(x[0][0]))))):
    if n != prev: rank, prev = i + 1, n
    p = PM.get(pid)
    for c, v in enumerate([rank, pname(p) or str(pid)[2:], pnum(p), tname(tid), n], 1): put(wsct, i + 2, c, v)

# ---------- 6) البطاقات (صورة لحظية) ----------
cc = defaultdict(lambda: [0, 0])
for e in events:
    if e['event_type'] in ('yellow_card', 'red_card'):
        cc[(e.get('player_id') or ('m:' + (e.get('manual_player_name') or '')), e.get('team_id'))][0 if e['event_type'] == 'yellow_card' else 1] += 1
wc = sheet('البطاقات', ['#', 'اللاعب', 'الرقم', 'الفريق', 'صفراء', 'حمراء'], [6, 30, 8, 26, 9, 9])
for i, ((pid, tid), (y, rr)) in enumerate(sorted(cc.items(), key=lambda x: (-x[1][1], -x[1][0])), 2):
    p = PM.get(pid)
    for c, v in enumerate([i - 1, pname(p) or str(pid)[2:], pnum(p), tname(tid), y or None, rr or None], 1): put(wc, i, c, v)

# ---------- 7) سجل الأهداف والبطاقات ----------
we = sheet('سجل الأحداث', ['م المباراة', 'المرحلة', 'التاريخ', 'الدقيقة', 'الحدث', 'اللاعب', 'الرقم', 'الفريق'], [10, 15, 12, 9, 14, 30, 8, 26])
for i, e in enumerate(sorted(events, key=lambda e: ((MM.get(e['match_id']) or {}).get('match_no') or 0, e.get('minute') or 0)), 2):
    m = MM.get(e['match_id']) or {}; p = PM.get(e.get('player_id'))
    ev = 'هدف عكسي' if (e['event_type'] == 'goal' and e.get('event_subtype') == 'own_goal') else EV[e['event_type']]
    for c, v in enumerate([m.get('match_no'), stage(m) if m else '', m.get('match_date'), e.get('minute'), ev, pname(p) or e.get('manual_player_name') or '', pnum(p), tname(e.get('team_id'))], 1):
        put(we, i, c, v)

# ---------- 8) الفرق ----------
wtm = sheet('الفرق', ['م', 'الفريق', 'رمز القرعة', 'المدرب', 'الإداري', 'اللون الأساسي', 'اللون الاحتياطي', 'عدد اللاعبين'], [5, 26, 11, 22, 22, 13, 13, 12])
npl = defaultdict(int)
for p in players: npl[p['team_id']] += 1
for i, tid in enumerate(order, 2):
    t = TM.get(tid) or {}
    for c, v in enumerate([i - 1, tname(tid), t.get('team_code') or t.get('group_code') or '', t.get('coach_name') or '', t.get('submitted_by_name') or t.get('manager_name') or '', t.get('primary_color') or '', t.get('secondary_color') or '', npl[tid]], 1):
        put(wtm, i, c, v)

os.makedirs(OUT, exist_ok=True)
latest = os.path.join(OUT, 'mz2027-latest.xlsx')
wb.save(latest)
# بصمة البيانات: لا تُسجَّل نسخة جديدة إلا إذا تغيّرت البيانات فعلًا
import hashlib
digest = hashlib.sha256(json.dumps([teams, players, matches, events, standings], ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
open(os.path.join(OUT, 'mz2027-latest.hash'), 'w').write(digest + '\n')
# نسخة مؤرخة لكل يوم لُعبت فيه مباريات (اليوم أو الأمس بتوقيت الإمارات)
days = {now.strftime('%Y-%m-%d'), (now - datetime.timedelta(days=1)).strftime('%Y-%m-%d')}
played = sorted({m.get('match_date') for m in matches if m.get('match_date') in days})
for d in played:
    wb.save(os.path.join(OUT, f'mz2027-{d}.xlsx'))
print('saved', latest, 'dated', played, 'matches', len(matches), 'events', len(events), 'players', len(players), 'hash', digest[:12])
