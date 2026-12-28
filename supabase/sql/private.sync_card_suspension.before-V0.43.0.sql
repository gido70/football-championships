CREATE OR REPLACE FUNCTION private.sync_card_suspension()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
  if tg_op in ('UPDATE','DELETE')
     and old.event_type in ('yellow_card','red_card') then
    perform private.recompute_player_suspension(
      old.tournament_id, old.match_id, old.player_id
    );
  end if;

  if tg_op in ('INSERT','UPDATE')
     and new.event_type in ('yellow_card','red_card') then
    perform private.recompute_player_suspension(
      new.tournament_id, new.match_id, new.player_id
    );
  end if;

  return coalesce(new,old);
end;
$function$
;
