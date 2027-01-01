import re,json,random,uuid
s=open('/home/claude/vid2/stub_base.js').read();m=re.search(r'const DB=(\{.*?\});\n',s,re.S);db=json.loads(m.group(1))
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
        if x.get('stage_code','league' if x['match_no']<=30 else 'ko')!='league': x['home_team_id']=x['away_team_id']=None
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
# --- PlayStation (structure from real comp, fictional first names) ---
PSR=json.load(open('ps_real.json'))
PN=['حمدان','زايد','سلطان','منصور','هزاع','ذياب','خليفة','محمد','سيف','راشد','عبدالله','حمد','مكتوم','سعود','فيصل','طحنون','ماجد','عمر','يوسف','علي','سالم','خالد','أحمد','مبارك','سعيد','جاسم','حميد','نهيان','عيسى','بطي']
comp=PSR['comp'];comp['title']='بطولة البلايستيشن للناشئين';db['playstation_competitions']=[comp]
parts=sorted(PSR['parts'],key=lambda p:(p['group_code'],p['sort_order'] or 0))
for i,p in enumerate(parts): p.update(name=PN[i%len(PN)],nickname=None,photo_url=None,photo_public=False,photo_path=None)
db['playstation_participants']=parts
pm=sorted(PSR['matches'],key=lambda m:m['match_order'] or 0)
random.seed(5)
for k,x in enumerate(pm):
    x['scheduled_at']=f"{LIVE_DATE}T{16+k//12:02d}:{(k%12)*5:02d}:00+00:00"
    if k<22: x['status']='completed';x['score1']=random.randint(0,4);x['score2']=random.randint(0,3)
    elif k<28: x['status']='live';x['score1']=random.randint(0,2);x['score2']=random.randint(0,2)
    else: x['status']='scheduled';x['score1']=x['score2']=None
db['playstation_matches']=pm
# --- predictions ---
RID='01210c0b-8d6e-45bf-8387-01f4fb54b43d'
db['prediction_rounds']=[dict(id=RID,tournament_id=live['tournament_id'],name='مرحلة الدوري',stage_code='league',opens_at='2026-12-29T09:00:00+00:00',closes_at='2027-02-23T18:00:00+00:00',status='open',is_test=True,created_at='2026-12-29T09:00:00+00:00',winner_points=2,exact_bonus=2,lock_minutes=0)]
fx=[];pp=[]
for x in ms:
    if x.get('home_team_id') is None or x['match_no']>30: continue
    hh,mm=x['match_time'][:5].split(':');ko=f"{x['match_date']}T{int(hh)-4:02d}:{mm}:00+00:00"
    done=x['status']=='completed';f=dict(id=str(uuid.uuid4()),round_id=RID,match_id=x['id'],home_team_id=x['home_team_id'],away_team_id=x['away_team_id'],kickoff_at=ko,result_home=x['home_score'] if done else None,result_away=x['away_score'] if done else None,is_scored=done,is_locked=x['status']!='scheduled',kickoff_is_estimated=False,created_at='2026-12-27T19:00:00+00:00',result_winner_team_id=None)
    fx.append(f)
    if done and random.random()<.7:
        ph=x['home_score']+random.choice([0,0,1,-1]);pa=x['away_score']+random.choice([0,0,1]);ph=max(ph,0);pa=max(pa,0)
        pts=(2 if (ph>pa)==(x['home_score']>x['away_score']) and (ph==pa)==(x['home_score']==x['away_score']) else 0)+(2 if (ph,pa)==(x['home_score'],x['away_score']) else 0)
        pp.append(dict(id=str(uuid.uuid4()),participant_id='u-me',fixture_id=f['id'],predicted_home=ph,predicted_away=pa,points=pts,submitted_at='2027-02-08T10:00:00+00:00',updated_at=None,predicted_winner_team_id=None,predicts_penalties=False,predicted_home_penalties=None,predicted_away_penalties=None))
db['prediction_fixtures']=fx;db['participant_predictions']=pp
db['participant_profiles']=[dict(user_id='u-me',first_name='محمد',family_name='الكعبي',participant_code='K7M2')]
db['participant_tournament_memberships']=[dict(participant_id='u-me',tournament_id=live['tournament_id'])]
LB=[('نورة الكعبي',14,7,3),('أحمد الكعبي',12,6,2),('سالم المنصوري',12,6,1),('مريم الظاهري',10,5,0),('محمد الكعبي',sum(p['points'] for p in pp),0,0),('خالد الشامسي',8,4,0)]
db['prediction_leaderboard']=[dict(tournament_id=live['tournament_id'],participant_id=('u-me' if n=='محمد الكعبي' else 'x%d'%i),display_name=n,points=p,predictions_count=10,correct_winners=c,exact_scores=e,updated_at=None,phase_points=None) for i,(n,p,c,e) in enumerate(LB)]
live['stream_url']='https://www.youtube.com/watch?v=dQw4w9WgXcQ'
out=s[:m.start(1)]+json.dumps(db,ensure_ascii=False)+s[m.end(1):]
out=out.replace("auth:{getSession:()=>Promise.resolve({data:{session:null","auth:{signInAnonymously:()=>Promise.resolve({data:{session:{user:{id:'u-me'}},user:{id:'u-me'}},error:null}),getSession:()=>Promise.resolve({data:{session:{user:{id:'u-me'}}")
hp=BT[live['home_team_id']];ap=BT[live['away_team_id']]
vs={'open':True,'total_votes':126,'my_player_id':None,'counts':[{'player_id':hp[9]['id'],'votes':48},{'player_id':ap[8]['id'],'votes':31},{'player_id':hp[6]['id'],'votes':22},{'player_id':ap[5]['id'],'votes':14},{'player_id':hp[0]['id'],'votes':11}]}
out=out.replace('(({"get_prediction_board"','(({"get_match_vote_state": '+json.dumps(vs)+', "cast_match_vote_public": {"ok": true}, "get_prediction_board"')
open('stub_vid.js','w').write(out)
hh,mm=live['match_time'][:5].split(':')
now=f"{LIVE_DATE}T{int(hh)-4:02d}:{int(mm)+14:02d}:30Z"
json.dump({'live':live['id'],'team':db['teams'][0]['id'],'T':live['tournament_id'],'now':now},open('ids.json','w'))
print('live',LIVE_DATE,live['match_time'],sc,'now',now,'completed',sum(x['status']=='completed' for x in ms))
