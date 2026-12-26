-- V0.38.4: السماح بتعديل/حذف/إضافة الأحداث بعد نهاية المباراة أيضًا (للتصحيح)، مع إعادة حساب النتيجة
CREATE OR REPLACE FUNCTION public.save_live_match_event_admin(p_match_id uuid, p_event_id uuid DEFAULT NULL::uuid, p_team_id uuid DEFAULT NULL::uuid, p_player_id uuid DEFAULT NULL::uuid, p_event_type text DEFAULT NULL::text, p_minute integer DEFAULT 0, p_event_subtype text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare
  v_match public.matches%rowtype;
  v_old public.match_events%rowtype;
  v_event_id uuid;
  v_home_delta integer := 0;
  v_away_delta integer := 0;
  v_old_score_side text;
  v_new_score_side text;
begin
  if (select auth.uid()) is distinct from '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid then
    raise exception 'forbidden';
  end if;
  if p_event_type not in ('goal','yellow_card','red_card') then
    raise exception 'unsupported_event_type';
  end if;
  if p_minute is null or p_minute < 0 or p_minute > 180 then
    raise exception 'invalid_minute';
  end if;

  select * into v_match from public.matches
  where id=p_match_id for update;
  if not found then raise exception 'match_not_found'; end if;
  if lower(coalesce(v_match.status,'')) not in ('live','completed') then
    raise exception 'match_not_live';
  end if;
  if p_team_id is null or p_team_id not in (v_match.home_team_id,v_match.away_team_id) then
    raise exception 'invalid_team';
  end if;
  if p_player_id is null or not exists(
    select 1 from public.players p
    where p.id=p_player_id and p.team_id=p_team_id
      and p.tournament_id=v_match.tournament_id and coalesce(p.is_active,true)
  ) then
    raise exception 'invalid_player';
  end if;

  if p_event_id is not null then
    select * into v_old from public.match_events
    where id=p_event_id and match_id=p_match_id for update;
    if not found then raise exception 'event_not_found'; end if;
    if v_old.event_type='goal' then
      v_old_score_side := case
        when v_old.event_subtype='own_goal' and v_old.team_id=v_match.home_team_id then 'away'
        when v_old.event_subtype='own_goal' then 'home'
        when v_old.team_id=v_match.home_team_id then 'home'
        else 'away'
      end;
    end if;
  end if;

  if p_event_type='goal' then
    v_new_score_side := case
      when p_event_subtype='own_goal' and p_team_id=v_match.home_team_id then 'away'
      when p_event_subtype='own_goal' then 'home'
      when p_team_id=v_match.home_team_id then 'home'
      else 'away'
    end;
  end if;

  if v_old_score_side='home' then v_home_delta:=v_home_delta-1; end if;
  if v_old_score_side='away' then v_away_delta:=v_away_delta-1; end if;
  if v_new_score_side='home' then v_home_delta:=v_home_delta+1; end if;
  if v_new_score_side='away' then v_away_delta:=v_away_delta+1; end if;

  if p_event_id is null then
    insert into public.match_events(match_id,tournament_id,team_id,player_id,event_type,minute,event_subtype)
    values(p_match_id,v_match.tournament_id,p_team_id,p_player_id,p_event_type,p_minute,p_event_subtype)
    returning id into v_event_id;
  else
    update public.match_events set
      team_id=p_team_id,player_id=p_player_id,event_type=p_event_type,
      minute=p_minute,event_subtype=p_event_subtype
    where id=p_event_id
    returning id into v_event_id;
  end if;

  if v_home_delta<>0 or v_away_delta<>0 then
    update public.matches set
      home_score=greatest(0,coalesce(home_score,0)+v_home_delta),
      away_score=greatest(0,coalesce(away_score,0)+v_away_delta)
    where id=p_match_id
    returning home_score,away_score into v_match.home_score,v_match.away_score;
  else
    v_match.home_score:=coalesce(v_match.home_score,0);
    v_match.away_score:=coalesce(v_match.away_score,0);
  end if;

  return jsonb_build_object(
    'event_id',v_event_id,
    'home_score',v_match.home_score,
    'away_score',v_match.away_score
  );
end;
$function$;

CREATE OR REPLACE FUNCTION public.delete_live_match_event_admin(p_match_id uuid, p_event_id uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare
  v_match public.matches%rowtype;
  v_event public.match_events%rowtype;
  v_score_side text;
begin
  if (select auth.uid()) is distinct from '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid then
    raise exception 'forbidden';
  end if;
  select * into v_match from public.matches where id=p_match_id for update;
  if not found then raise exception 'match_not_found'; end if;
  if lower(coalesce(v_match.status,'')) not in ('live','completed') then raise exception 'match_not_live'; end if;
  select * into v_event from public.match_events where id=p_event_id and match_id=p_match_id for update;
  if not found then raise exception 'event_not_found'; end if;

  if v_event.event_type='goal' then
    v_score_side := case
      when v_event.event_subtype='own_goal' and v_event.team_id=v_match.home_team_id then 'away'
      when v_event.event_subtype='own_goal' then 'home'
      when v_event.team_id=v_match.home_team_id then 'home'
      else 'away'
    end;
  end if;
  delete from public.match_events where id=p_event_id;
  if v_score_side='home' then
    update public.matches set home_score=greatest(0,coalesce(home_score,0)-1) where id=p_match_id;
  elsif v_score_side='away' then
    update public.matches set away_score=greatest(0,coalesce(away_score,0)-1) where id=p_match_id;
  end if;
  select * into v_match from public.matches where id=p_match_id;
  return jsonb_build_object('deleted',true,'home_score',coalesce(v_match.home_score,0),'away_score',coalesce(v_match.away_score,0));
end;
$function$;
