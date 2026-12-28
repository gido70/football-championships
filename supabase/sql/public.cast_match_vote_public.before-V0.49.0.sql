CREATE OR REPLACE FUNCTION public.cast_match_vote_public(p_match_id uuid, p_player_id uuid, p_session_key text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_tournament_id uuid;
  v_old_player uuid;
begin
  if p_session_key is null or p_session_key !~ '^[a-z0-9]{16,80}$' then
    return jsonb_build_object('status','invalid_device');
  end if;

  select m.tournament_id into v_tournament_id
  from public.matches m
  join public.players p on p.id=p_player_id
  where m.id=p_match_id
    and p.tournament_id=m.tournament_id
    and p.team_id in(m.home_team_id,m.away_team_id);

  if v_tournament_id is null then
    return jsonb_build_object('status','invalid_player');
  end if;

  if not private.match_vote_is_open(p_match_id) then
    return jsonb_build_object('status','closed');
  end if;

  select v.player_id into v_old_player from public.match_votes v where v.match_id=p_match_id and v.session_key=p_session_key;

  if not found then
    insert into public.match_votes(match_id,tournament_id,player_id,session_key)
    values(p_match_id,v_tournament_id,p_player_id,p_session_key)
    on conflict(match_id,session_key) do update set player_id=excluded.player_id;
    return jsonb_build_object('status','recorded','player_id',p_player_id);
  end if;

  if v_old_player is not distinct from p_player_id then
    return jsonb_build_object('status','unchanged','player_id',p_player_id);
  end if;

  update public.match_votes set player_id=p_player_id where match_id=p_match_id and session_key=p_session_key;
  return jsonb_build_object('status','changed','player_id',p_player_id,'previous_player_id',v_old_player);
end;
$function$;
