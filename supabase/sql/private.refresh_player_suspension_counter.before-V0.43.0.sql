CREATE OR REPLACE FUNCTION private.refresh_player_suspension_counter(p_player_id uuid)
 RETURNS void
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
  update public.players
     set suspended_matches_remaining = (
       select count(*)::integer
       from public.player_suspensions s
       where s.player_id = p_player_id
         and s.status = 'pending'
     ),
     updated_at = now()
   where id = p_player_id;
$function$
;
