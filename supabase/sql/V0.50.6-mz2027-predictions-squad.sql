CREATE OR REPLACE FUNCTION private.prediction_stage_key(p_stage text, p_round text)
 RETURNS text
 LANGUAGE plpgsql
 IMMUTABLE
 SET search_path TO 'pg_catalog', 'public', 'private'
AS $function$
declare
  s text:=lower(regexp_replace(coalesce(p_stage,''),'[ -]+','_','g'));
  r text:=lower(regexp_replace(coalesce(p_round,''),'[ -]+','_','g'));
begin
  -- V0.50.6: مرحلة الدوري (لائحة كأس منصور 2027)
  if s='league' then return 'league'; end if;
  if r in ('quarter_final','quarterfinal','ربع_النهائي') or s in ('quarter_final','quarterfinal','qf') then return 'quarterfinal';
  elsif r in ('semi_final','semifinal','نصف_النهائي') or s in ('semi_final','semifinal','sf') then return 'semifinal';
  elsif r in ('third_place','thirdplace','المركز_الثالث') or s in ('third_place','thirdplace','bronze') then return 'third_place';
  elsif r in ('final','النهائي') or s in ('final','f') then return 'final';
  elsif r in ('round_of_16','roundof16','last_16','دور_الـ16','دور_16','دور_الستة_عشر')
     or s in ('round_of_16','roundof16','last_16','r16') then return 'round_of_16';
  elsif r in ('group','groups','المجموعات','دور_المجموعات') and s ~ '^[a-z]$' then return 'group_'||s;
  elsif r in ('group','groups','المجموعات','دور_المجموعات') then return 'group';
  elsif s<>'' then return s;
  elsif r<>'' then return r;
  else return 'round';
  end if;
end
$function$
;

CREATE OR REPLACE FUNCTION private.sync_match_to_predictions()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'pg_catalog', 'public', 'private'
AS $function$
declare
  cfg public.prediction_sync_settings%rowtype; v_stage text; v_name text; v_round_id uuid;
  v_home uuid:=coalesce(new.home_team_id,new.team1_id); v_away uuid:=coalesce(new.away_team_id,new.team2_id);
  v_kickoff timestamptz; v_estimated boolean:=false; v_home_score integer:=coalesce(new.home_score,new.score1);
  v_away_score integer:=coalesce(new.away_score,new.score2); v_complete boolean; v_locked boolean; v_winner uuid; v_exact integer:=0; v_test boolean:=false;
begin
  select * into cfg from public.prediction_sync_settings where tournament_id=new.tournament_id and enabled=true;
  if not found or v_home is null or v_away is null then return new; end if;
  -- V0.40.4: في وضع التجربة تُنشأ جولات «تجريبية» (is_test=true) تُحذف عند الإطلاق، بدل التوقف التام
  select coalesce(t.test_mode,false) into v_test from public.tournaments t where t.id=new.tournament_id;
  v_stage:=private.prediction_stage_key(new.stage_code,new.round_name);
  if v_stage like 'group_%' and exists(select 1 from public.prediction_rounds r where r.tournament_id=new.tournament_id and r.stage_code='group' and r.is_test=v_test) then v_stage:='group'; end if;
  if cfg.start_mode='knockout_from_r16' and v_stage not in ('round_of_16','quarterfinal','semifinal','third_place','final') then return new; end if;
  select r.id into v_round_id from public.prediction_rounds r where r.tournament_id=new.tournament_id and r.stage_code=v_stage and r.is_test=v_test limit 1;
  if new.match_date is not null and new.match_time is not null then v_kickoff:=(new.match_date+new.match_time) at time zone 'Asia/Dubai';
  else v_estimated:=true; select r.closes_at into v_kickoff from public.prediction_rounds r where r.id=v_round_id; v_kickoff:=coalesce(v_kickoff,now()+interval '1 year'); end if;
  v_name:=case when v_stage='round_of_16' then 'دور الـ16' when v_stage='quarterfinal' then 'ربع النهائي' when v_stage='semifinal' then 'نصف النهائي' when v_stage='third_place' then 'المركز الثالث' when v_stage='final' then 'النهائي' when v_stage like 'group_%' then 'المجموعة '||upper(substr(v_stage,7)) when v_stage='group' then 'دور المجموعات' when v_stage='league' then 'مرحلة الدوري' else coalesce(nullif(new.round_name,''),nullif(new.stage_code,''),'الجولة') end;
  v_exact:=case when v_stage in ('league','quarterfinal','semifinal','third_place','final') then 2 else 0 end;
  v_complete:=lower(coalesce(new.status,'')) in ('completed','finished','ended') and v_home_score is not null and v_away_score is not null;
  v_locked:=lower(coalesce(new.status,'')) in ('live','completed','finished','ended');
  if v_test then
    if v_round_id is null then
      insert into public.prediction_rounds(tournament_id,name,stage_code,opens_at,closes_at,status,is_test,winner_points,exact_bonus,lock_minutes)
      values(new.tournament_id,v_name,v_stage,now(),v_kickoff+case when v_estimated then interval '0' else interval '1 day' end,'open',true,2,v_exact,cfg.lock_minutes) returning id into v_round_id;
    else
      update public.prediction_rounds set name=v_name,
        closes_at=case when v_estimated then closes_at else greatest(closes_at,v_kickoff+interval '1 day') end,
        winner_points=2,exact_bonus=v_exact,lock_minutes=cfg.lock_minutes where id=v_round_id;
    end if;
  else
  insert into public.prediction_rounds(tournament_id,name,stage_code,opens_at,closes_at,status,is_test,winner_points,exact_bonus,lock_minutes)
  values(new.tournament_id,v_name,v_stage,now(),v_kickoff+case when v_estimated then interval '0' else interval '1 day' end,'open',false,2,v_exact,cfg.lock_minutes)
  on conflict (tournament_id,stage_code) where is_test=false do update set name=excluded.name,
    closes_at=case when v_estimated then public.prediction_rounds.closes_at else greatest(public.prediction_rounds.closes_at,excluded.closes_at) end,
    winner_points=excluded.winner_points,exact_bonus=excluded.exact_bonus,lock_minutes=excluded.lock_minutes returning id into v_round_id;
  end if;
  v_winner:=case when not v_complete then null when v_home_score>v_away_score then v_home when v_away_score>v_home_score then v_away when new.home_penalties is not null and new.away_penalties is not null and new.home_penalties>new.away_penalties then v_home when new.home_penalties is not null and new.away_penalties is not null and new.away_penalties>new.home_penalties then v_away else null end;
  insert into public.prediction_fixtures(round_id,match_id,home_team_id,away_team_id,kickoff_at,kickoff_is_estimated,result_home,result_away,result_winner_team_id,is_scored,is_locked)
  values(v_round_id,new.id,v_home,v_away,v_kickoff,v_estimated,case when v_complete then v_home_score end,case when v_complete then v_away_score end,v_winner,v_complete,v_locked)
  on conflict (match_id) where match_id is not null do update set round_id=excluded.round_id,home_team_id=excluded.home_team_id,away_team_id=excluded.away_team_id,kickoff_at=excluded.kickoff_at,kickoff_is_estimated=excluded.kickoff_is_estimated,result_home=excluded.result_home,result_away=excluded.result_away,result_winner_team_id=excluded.result_winner_team_id,is_scored=excluded.is_scored,is_locked=excluded.is_locked;
  return new;
end $function$
;

create or replace function private.enforce_mz2027_squad_limit() returns trigger language plpgsql security definer set search_path to '' as $f$
declare v_count int;
begin
  -- V0.50.6: اللائحة 2027 — 13 لاعبًا كحد أقصى لكل فريق (يُفحص عند الإضافة أو إعادة لاعب مستبعد)
  if new.tournament_id is distinct from 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid or coalesce(new.is_active,true)=false then return new; end if;
  if tg_op='UPDATE' and coalesce(old.is_active,true)=true and old.team_id is not distinct from new.team_id then return new; end if;
  select count(*) into v_count from public.players p where p.team_id=new.team_id and coalesce(p.is_active,true) and p.id<>new.id;
  if v_count>=13 then raise exception 'SQUAD_LIMIT_13' using hint='اللائحة: 13 لاعبًا كحد أقصى لكل فريق'; end if;
  return new;
end $f$;
drop trigger if exists trg_mz2027_squad_limit on public.players;
create trigger trg_mz2027_squad_limit before insert or update of is_active, team_id on public.players for each row execute function private.enforce_mz2027_squad_limit();

update public.prediction_rounds set stage_code='league', name='مرحلة الدوري', exact_bonus=2
 where tournament_id='c983ee0c-4434-470d-b0a2-6e6efe1ad650' and stage_code='group';
update public.prediction_rounds set status='draft'
 where tournament_id='c983ee0c-4434-470d-b0a2-6e6efe1ad650' and stage_code in ('group_a','group_b')
   and not exists(select 1 from public.prediction_fixtures f where f.round_id=prediction_rounds.id);
