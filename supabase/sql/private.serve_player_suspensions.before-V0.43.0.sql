CREATE OR REPLACE FUNCTION private.serve_player_suspensions()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_player_id uuid;
begin
  if new.status <> 'completed'
     or old.status is not distinct from new.status then
    return new;
  end if;

  for v_player_id in
    update public.player_suspensions s
       set status = 'served',
           served_match_id = new.id,
           served_at = now()
     where s.status = 'pending'
       and s.source_match_id <> new.id
       and s.team_id in (new.home_team_id,new.away_team_id,new.team1_id,new.team2_id)
       and exists (
         select 1
         from public.matches src
         where src.id = s.source_match_id
           and (
             coalesce(new.match_date,'0001-01-01'::date),
             coalesce(new.match_time,'00:00:00'::time),
             coalesce(new.match_no,new.match_number,0),
             new.created_at
           ) > (
             coalesce(src.match_date,'0001-01-01'::date),
             coalesce(src.match_time,'00:00:00'::time),
             coalesce(src.match_no,src.match_number,0),
             src.created_at
           )
       )
     returning s.player_id
  loop
    perform private.refresh_player_suspension_counter(v_player_id);
  end loop;

  return new;
end;
$function$
;
