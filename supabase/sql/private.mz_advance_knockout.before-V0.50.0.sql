CREATE OR REPLACE FUNCTION private.mz_advance_knockout(p_tournament uuid)
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare r record; v_team uuid; n int:=0; g text; complete boolean; src record;
begin
  if p_tournament is distinct from 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid then return 0; end if;
  for r in select * from public.matches where tournament_id=p_tournament and status='scheduled' and coalesce(round_name,'')<>'group' and (home_slot is not null or away_slot is not null) loop
    for src in select 'home' side, r.home_slot slot union all select 'away', r.away_slot loop
      v_team:=null;
      if src.slot ~ '^[1-9][A-Z]$' then
        g:=substr(src.slot,2,1);
        select not exists(select 1 from public.matches where tournament_id=p_tournament and round_name='group' and group_code=g and status<>'completed')
           and exists(select 1 from public.matches where tournament_id=p_tournament and round_name='group' and group_code=g) into complete;
        if complete then select gt.team_id into v_team from private.mz_group_table(p_tournament,g) gt where gt.pos=substr(src.slot,1,1)::int; end if;
      elsif src.slot ~ '^[WL][0-9]+$' then
        select case
          when m.home_score>m.away_score or (m.home_score=m.away_score and coalesce(m.home_penalties,-1)>coalesce(m.away_penalties,-1)) then
            case when left(src.slot,1)='W' then m.home_team_id else m.away_team_id end
          when m.away_score>m.home_score or (m.home_score=m.away_score and coalesce(m.away_penalties,-1)>coalesce(m.home_penalties,-1)) then
            case when left(src.slot,1)='W' then m.away_team_id else m.home_team_id end
          end into v_team
        from public.matches m where m.tournament_id=p_tournament and m.status='completed' and coalesce(m.match_no,m.match_number)=substr(src.slot,2)::int;
      end if;
      if src.side='home' and v_team is distinct from r.home_team_id and (v_team is not null) then
        update public.matches set home_team_id=v_team where id=r.id; n:=n+1;
      elsif src.side='away' and v_team is distinct from r.away_team_id and (v_team is not null) then
        update public.matches set away_team_id=v_team where id=r.id; n:=n+1;
      end if;
    end loop;
  end loop;
  return n;
end $function$
;
