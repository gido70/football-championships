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
  if lower(coalesce(v_match.status,'')) <> 'live' then raise exception 'match_not_live'; end if;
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
