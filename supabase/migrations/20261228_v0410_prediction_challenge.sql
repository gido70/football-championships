-- V0.41.0: صفحة «تحدي الترشيحات» العامة + إصلاح نقاط دور المجموعات (group_a/group_b)

-- 1) إصلاح: مراحل group_a / group_b كانت تُحسب بقاعدة الإقصاء فتعطي صفرًا
CREATE OR REPLACE FUNCTION private.score_fixture_predictions()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'pg_catalog', 'public', 'private'
AS $function$
declare v_participant uuid; v_tournament uuid; v_stage text; v_winner_points integer; v_bonus integer; v_hp integer; v_ap integer; v_has_pens boolean;
begin
  select tournament_id,lower(coalesce(stage_code,'')),winner_points,exact_bonus
    into v_tournament,v_stage,v_winner_points,v_bonus
  from public.prediction_rounds where id=new.round_id;
  select home_penalties,away_penalties into v_hp,v_ap from public.matches where id=new.match_id;
  v_has_pens:=v_hp is not null and v_ap is not null and v_hp<>v_ap;
  update public.participant_predictions pr set points=case when not new.is_scored then 0
    when v_stage like 'group%' or v_stage in ('round_of_16','round-of-16','last_16','r16')
      then case when ((pr.predicted_home>pr.predicted_away and new.result_home>new.result_away)
                       or (pr.predicted_home<pr.predicted_away and new.result_home<new.result_away)
                       or (pr.predicted_home=pr.predicted_away and new.result_home=new.result_away))
                then v_winner_points else 0 end
    else
      (case when pr.predicted_winner_team_id is not null and pr.predicted_winner_team_id=new.result_winner_team_id then v_winner_points else 0 end)
      +(case when pr.predicts_penalties and v_has_pens then v_bonus else 0 end)
      +(case when pr.predicts_penalties and v_has_pens and pr.predicted_home_penalties=v_hp and pr.predicted_away_penalties=v_ap then 2 else 0 end)
    end,updated_at=now()
  where pr.fixture_id=new.id;
  for v_participant in select participant_id from public.participant_predictions where fixture_id=new.id loop
    perform private.refresh_prediction_leaderboard(v_participant,v_tournament);
  end loop;
  return new;
end $function$;

-- 2) لوحة الترتيب العامة: أسماء ونقاط فقط (لا هواتف)، مع المركز قبل آخر يوم مباريات
CREATE OR REPLACE FUNCTION public.get_prediction_board(p_tournament_id uuid)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
with t as (select coalesce(test_mode,false) tm from public.tournaments where id=p_tournament_id),
rd as (select r.* from public.prediction_rounds r, t where r.tournament_id=p_tournament_id and r.is_test=t.tm),
fx as (select f.*, case when rd.stage_code like 'group%' then 'group' else rd.stage_code end phase, m.match_date
       from public.prediction_fixtures f join rd on rd.id=f.round_id left join public.matches m on m.id=f.match_id),
last_day as (select max(match_date) d from fx where is_scored),
pp as (select pr.participant_id, pr.points, fx.is_scored, fx.phase, fx.match_date,
         (fx.is_scored and ((pr.predicted_home>pr.predicted_away and fx.result_home>fx.result_away) or (pr.predicted_home<pr.predicted_away and fx.result_home<fx.result_away) or (pr.predicted_home=pr.predicted_away and fx.result_home=fx.result_away))) ok,
         (fx.is_scored and pr.predicted_home=fx.result_home and pr.predicted_away=fx.result_away) ex
       from public.participant_predictions pr join fx on fx.id=pr.fixture_id),
agg as (select participant_id, coalesce(sum(points),0)::int pts, count(*)::int preds, count(*) filter (where is_scored)::int scored,
          count(*) filter (where ok)::int correct, count(*) filter (where ex)::int exact,
          coalesce(sum(points) filter (where match_date < (select d from last_day)),0)::int pts_before,
          count(*) filter (where ok and match_date < (select d from last_day))::int correct_before
        from pp group by participant_id),
ph as (select participant_id, jsonb_object_agg(phase, jsonb_build_object('points',p,'correct',c)) phases
       from (select participant_id, phase, coalesce(sum(points),0)::int p, count(*) filter (where ok)::int c from pp group by 1,2) z group by participant_id),
board as (select a.*, ph.phases, trim(coalesce(pf.first_name,'')||' '||coalesce(pf.family_name,'')) nm,
            rank() over (order by a.pts desc, a.correct desc, a.exact desc) rk,
            rank() over (order by a.pts_before desc, a.correct_before desc) rk_before
          from agg a join public.participant_profiles pf on pf.user_id=a.participant_id
          left join ph on ph.participant_id=a.participant_id
          where coalesce(pf.status,'active')<>'blocked')
select jsonb_build_object(
  'participants',(select count(*) from board),
  'scored_fixtures',(select count(*) from fx where is_scored),
  'total_fixtures',(select count(*) from fx),
  'last_day',(select d from last_day),
  'rows',coalesce((select jsonb_agg(jsonb_build_object('id',participant_id,'name',nm,'points',pts,'predictions',preds,'scored',scored,
     'correct',correct,'wrong',scored-correct,'exact',exact,'rank',rk,'prev_rank',case when (select d from last_day) is null then null else rk_before end,'phases',coalesce(phases,'{}'::jsonb))
     order by rk, nm) from board),'[]'::jsonb));
$function$;

-- 3) بطاقة المتنافس: المباريات المغلقة أو المحسومة فقط (لا تُكشف ترشيحات قادمة)
CREATE OR REPLACE FUNCTION public.get_participant_card(p_tournament_id uuid, p_participant_id uuid)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
with t as (select coalesce(test_mode,false) tm from public.tournaments where id=p_tournament_id),
rd as (select r.* from public.prediction_rounds r, t where r.tournament_id=p_tournament_id and r.is_test=t.tm),
fx as (select f.*, rd.stage_code, rd.name round_name from public.prediction_fixtures f join rd on rd.id=f.round_id)
select jsonb_build_object(
 'name',(select trim(coalesce(first_name,'')||' '||coalesce(family_name,'')) from public.participant_profiles where user_id=p_participant_id and coalesce(status,'active')<>'blocked'),
 'items',coalesce((select jsonb_agg(jsonb_build_object('fixture_id',fx.id,'round',fx.round_name,'stage',fx.stage_code,'kickoff',fx.kickoff_at,
     'home',ht.name_ar,'away',at.name_ar,'home_id',fx.home_team_id,'away_id',fx.away_team_id,
     'result_home',fx.result_home,'result_away',fx.result_away,'scored',fx.is_scored,
     'pick_home',pr.predicted_home,'pick_away',pr.predicted_away,'pick_winner',pr.predicted_winner_team_id,'points',pr.points) order by fx.kickoff_at desc)
   from public.participant_predictions pr join fx on fx.id=pr.fixture_id
   left join public.teams ht on ht.id=fx.home_team_id left join public.teams at on at.id=fx.away_team_id
   where pr.participant_id=p_participant_id and (fx.is_scored or fx.is_locked or fx.kickoff_at<=now())),'[]'::jsonb),
 'upcoming_hidden',(select count(*) from public.participant_predictions pr join fx on fx.id=pr.fixture_id
   where pr.participant_id=p_participant_id and not (fx.is_scored or fx.is_locked or fx.kickoff_at<=now())));
$function$;

-- 4) رأي المشاركين: نسب الترشيح لكل مباراة بعد إغلاقها فقط
CREATE OR REPLACE FUNCTION public.get_prediction_crowd(p_tournament_id uuid)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
with t as (select coalesce(test_mode,false) tm from public.tournaments where id=p_tournament_id),
rd as (select r.* from public.prediction_rounds r, t where r.tournament_id=p_tournament_id and r.is_test=t.tm),
fx as (select f.* from public.prediction_fixtures f join rd on rd.id=f.round_id where f.is_scored or f.is_locked or f.kickoff_at<=now())
select coalesce(jsonb_agg(x order by x->>'kickoff' desc),'[]'::jsonb) from (
 select jsonb_build_object('fixture_id',fx.id,'kickoff',fx.kickoff_at,'home',ht.name_ar,'away',at.name_ar,'home_id',fx.home_team_id,'away_id',fx.away_team_id,
   'result_home',fx.result_home,'result_away',fx.result_away,'scored',fx.is_scored,
   'h',count(*) filter (where pr.predicted_home>pr.predicted_away),'d',count(*) filter (where pr.predicted_home=pr.predicted_away),'a',count(*) filter (where pr.predicted_home<pr.predicted_away),
   'total',count(pr.id)) x
 from fx left join public.participant_predictions pr on pr.fixture_id=fx.id
 left join public.teams ht on ht.id=fx.home_team_id left join public.teams at on at.id=fx.away_team_id
 group by fx.id,fx.kickoff_at,ht.name_ar,at.name_ar,fx.home_team_id,fx.away_team_id,fx.result_home,fx.result_away,fx.is_scored
 order by fx.kickoff_at desc limit 12) z;
$function$;

revoke all on function public.get_prediction_board(uuid), public.get_participant_card(uuid,uuid), public.get_prediction_crowd(uuid) from public;
grant execute on function public.get_prediction_board(uuid), public.get_participant_card(uuid,uuid), public.get_prediction_crowd(uuid) to anon, authenticated;
