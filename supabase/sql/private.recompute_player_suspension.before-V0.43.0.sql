CREATE OR REPLACE FUNCTION private.recompute_player_suspension(p_tournament_id uuid, p_match_id uuid, p_player_id uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_red integer;
  v_yellow integer;
  v_team_id uuid;
  v_reason text;
begin
  if p_player_id is null
     or p_tournament_id not in (
       'eee33333-5d2a-4f3b-a981-d4b8f5f86143'::uuid,
       'c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid
     ) then
    return;
  end if;

  select
    count(*) filter (where event_type = 'red_card')::integer,
    count(*) filter (where event_type = 'yellow_card')::integer,
    (array_agg(team_id order by created_at desc) filter(where team_id is not null))[1]
  into v_red, v_yellow, v_team_id
  from public.match_events
  where tournament_id = p_tournament_id
    and match_id = p_match_id
    and player_id = p_player_id
    and event_type in ('yellow_card','red_card');

  if coalesce(v_red,0) > 0 then
    v_reason := 'direct_red';
  elsif coalesce(v_yellow,0) >= 2 then
    v_reason := 'second_yellow';
  else
    v_reason := null;
  end if;

  if v_reason is not null and v_team_id is not null then
    insert into public.player_suspensions(
      tournament_id, player_id, team_id, source_match_id, reason, status
    )
    values(
      p_tournament_id, p_player_id, v_team_id, p_match_id, v_reason, 'pending'
    )
    on conflict(player_id, source_match_id) do update
      set reason = excluded.reason,
          team_id = excluded.team_id,
          tournament_id = excluded.tournament_id,
          status = case
            when public.player_suspensions.status = 'cancelled' then 'pending'
            else public.player_suspensions.status
          end,
          served_match_id = case
            when public.player_suspensions.status = 'cancelled' then null
            else public.player_suspensions.served_match_id
          end,
          served_at = case
            when public.player_suspensions.status = 'cancelled' then null
            else public.player_suspensions.served_at
          end;
  else
    update public.player_suspensions
       set status = 'cancelled',
           served_match_id = null,
           served_at = null
     where player_id = p_player_id
       and source_match_id = p_match_id
       and status = 'pending';
  end if;

  perform private.refresh_player_suspension_counter(p_player_id);
end;
$function$
;
