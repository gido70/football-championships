import re,json,random,uuid
s=open('/home/claude/qa/stub_m27.js').read();m=re.search(r'const DB=(\{.*?\});\n',s,re.S);db=json.loads(m.group(1))
R=json.load(open('/home/claude/repo/tools/draw/schedules-2027.json'))['20A']
NM=['الصقور','الفرسان','النجوم','الشعلة','الرمال','الواحة','البرق','الأمواج','النخبة','الجوارح','السيف','الدانة','الريم','الشاهين','الظفرة','الهامور','القلعة','المجد','الريان','الوثبة']
CO=['خالد','سالم','محمد','ماجد','سعيد','راشد','حمد','عمر','يوسف','علي']
for i,(t,n) in enumerate(zip(db['teams'],NM)):
    t.update(name=n,name_ar=n,short_name=n,logo_url=None,logo=None,coach_name='المدرب '+CO[i%10],manager_name=None,submitted_by_name=None)
random.seed(11)
FN=['أحمد','محمد','سالم','خالد','سعيد','راشد','حمد','عبدالله','يوسف','مبارك','علي','ماجد','سيف','عمر','فهد','منصور','حميد','جاسم']
LN=['الكعبي','المنصوري','الظاهري','النعيمي','الشامسي','المزروعي','الهاملي','العامري','السويدي','الكتبي','البلوشي','الحمادي','المهيري','الفلاسي']
POS=['حارس مرمى','مدافع','مدافع','مدافع','وسط','وسط','وسط','وسط','مهاجم','مهاجم','وسط','مدافع']
P=[];BT={}
for t in db['teams']:
    used=set()
    for k in range(12):
        while True:
            nm=random.choice(FN)+' '+random.choice(LN)
            if nm not in used: used.add(nm);break
        num=[1,2,3,4,5,6,7,8,9,10,11,14][k]
        p=dict(id=str(uuid.uuid4()),team_id=t['id'],tournament_id=t['tournament_id'],name=nm,full_name_ar=nm,number=num,shirt_number=num,position=POS[k],nationality='إماراتي',is_goalkeeper=k==0,is_active=True,is_injured=False,role='player',jersey_photo_url=None,submission_status='approved')
        P.append(p);BT.setdefault(t['id'],[]).append(p)
db['players']=P
# schedule slots from 20A
slots=[]
for d in sorted(R['sch']):
    n=len(R['sch'][d]);tt={1:['21:30'],2:['21:30','22:30'],3:['21:00','22:00','23:00']}[n]
    for k in range(n): slots.append((d,tt[k]))
ko=R['ko'];slots+= [(ko[0],'21:30'),(ko[0],'22:30'),(ko[1],'21:30'),(ko[1],'22:30'),(ko[2],'21:30'),(ko[2],'22:30'),(ko[3],'21:00'),(ko[3],'22:30')]
ms=sorted(db['matches'],key=lambda x:x['match_no'])
dates=sorted(R['sch']);LIVE_DATE=dates[6]
T={t['id']:t for t in db['teams']}
live=None
for x,(d,tm) in zip(ms,slots):
    x['match_date']=d;x['match_time']=tm+':00'
for x in ms:
    if x['match_date']<LIVE_DATE: x['status']='completed';x['player_of_match_id']=random.choice(BT[x['home_team_id']][5:11])['id']
    elif live is None and x['match_date']==LIVE_DATE:
        live=x;x['status']='live';x['current_half']=1;x['is_paused']=False;hh,mm=x['match_time'][:5].split(':');x['phase_started_at']=f"{LIVE_DATE}T{int(hh)-4:02d}:{mm}:00+00:00";x['player_of_match_id']=None
    else:
        x['status']='scheduled';x['home_score']=x['away_score']=None;x['player_of_match_id']=None;x['home_penalties']=x['away_penalties']=None
        if x['stage_code']!='league': x['home_team_id']=x['away_team_id']=None
    x['ht']=T.get(x['home_team_id']);x['at']=T.get(x['away_team_id'])
ids={x['id']:x for x in ms}
ev=[]
for e in db['match_events']:
    x=ids.get(e['match_id'])
    if not x: continue
    if x['status']=='completed' or (x is live and (e.get('minute') or 99)<=14):
        pl=BT[e['team_id']];e['player_id']=random.choice(pl[5:11] if e['event_type']=='goal' else pl)['id'];ev.append(e)
db['match_events']=ev
sc=[0,0]
for e in ev:
    if e['match_id']==live['id'] and e['event_type']=='goal': sc[0 if e['team_id']==live['home_team_id'] else 1]+=1
if sc==[0,0]:
    ev.append(dict(id=str(uuid.uuid4()),tournament_id=live['tournament_id'],match_id=live['id'],team_id=live['home_team_id'],player_id=BT[live['home_team_id']][9]['id'],minute=9,event_type='goal',event_subtype=None,manual_player_name=None));sc=[1,0]
live['home_score'],live['away_score']=sc
open('stub_vid.js','w').write(s[:m.start(1)]+json.dumps(db,ensure_ascii=False)+s[m.end(1):])
hh,mm=live['match_time'][:5].split(':')
now=f"{LIVE_DATE}T{int(hh)-4:02d}:{int(mm)+14:02d}:30Z"
json.dump({'live':live['id'],'team':db['teams'][0]['id'],'T':live['tournament_id'],'now':now},open('ids.json','w'))
print('live',LIVE_DATE,live['match_time'],sc,'now',now,'completed',sum(x['status']=='completed' for x in ms))
