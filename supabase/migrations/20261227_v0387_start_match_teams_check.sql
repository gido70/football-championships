-- V0.38.7: منع بدء مباراة بلا فريقين برسالة واضحة، وعدم فشل الخبر التلقائي بسبب اسم فارغ
CREATE OR REPLACE FUNCTION public.set_live_match_status_admin(p_match_id uuid, p_status text, p_half_length_minutes integer DEFAULT 20)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare
  v_match public.matches%rowtype;
  v_home_name text;
  v_away_name text;
  v_text text;
begin
  if (select auth.uid()) is distinct from '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid then
    raise exception 'forbidden';
  end if;
  select * into v_match from public.matches where id=p_match_id for update;
  if not found then raise exception 'match_not_found'; end if;
  if p_status='live' and lower(coalesce(v_match.status,''))<>'scheduled' then raise exception 'invalid_status_transition'; end if;
  if p_status='completed' and lower(coalesce(v_match.status,''))<>'live' then raise exception 'invalid_status_transition'; end if;
  if p_status not in ('live','completed') then raise exception 'unsupported_status'; end if;
  if p_status='live' and (v_match.home_team_id is null or v_match.away_team_id is null) then raise exception 'teams_not_set'; end if;

  select coalesce(name_ar,name,'الفريق الأول') into v_home_name from public.teams where id=v_match.home_team_id;
  select coalesce(name_ar,name,'الفريق الثاني') into v_away_name from public.teams where id=v_match.away_team_id;
  v_home_name:=coalesce(v_home_name,'الفريق الأول');
  v_away_name:=coalesce(v_away_name,'الفريق الثاني');

  if p_status='live' then
    update public.matches set
      status='live',live_status='live',home_score=coalesce(home_score,0),away_score=coalesce(away_score,0),
      live_started_at=now(),phase_started_at=now(),current_half=1,is_paused=false,
      half_length_minutes=greatest(1,least(coalesce(p_half_length_minutes,20),90)),
      clock_running=true,period_start_at=now(),current_period='first_half'
    where id=p_match_id
    returning * into v_match;
    v_text:='🟢 بدأت مباراة '||v_home_name||' × '||v_away_name;
  else
    update public.matches set
      status='completed',live_status='none',var_team_id=null,is_paused=false,
      clock_running=false,period_start_at=null,current_period='full_time'
    where id=p_match_id
    returning * into v_match;
    v_text:='🏁 انتهت المباراة: '||v_home_name||' '||coalesce(v_match.home_score,0)||' - '||coalesce(v_match.away_score,0)||' '||v_away_name;
  end if;

  insert into public.news_items(tournament_id,match_id,title,content)
  values(v_match.tournament_id,p_match_id,left(v_text,80),v_text);

  return jsonb_build_object(
    'status',v_match.status,'home_score',coalesce(v_match.home_score,0),
    'away_score',coalesce(v_match.away_score,0),'live_started_at',v_match.live_started_at,
    'phase_started_at',v_match.phase_started_at,'current_half',v_match.current_half,
    'is_paused',v_match.is_paused,'half_length_minutes',v_match.half_length_minutes,
    'live_status',v_match.live_status
  );
end;
$function$;
