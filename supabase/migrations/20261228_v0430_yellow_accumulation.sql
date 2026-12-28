-- V0.43.0 — كأس منصور 2027: إنذاران في مباراتين مختلفتين = إيقاف مباراة واحدة
-- (قرار المالك 28/12/2026). لا يمسّ دوري الأبطال.
-- المباراة التي فيها إنذاران (طرد) أو بطاقة حمراء لا تدخل في حساب التراكم لأنها تُعاقب وحدها.
alter table public.player_suspensions drop constraint if exists player_suspensions_reason_check;
alter table public.player_suspensions add constraint player_suspensions_reason_check
  check (reason = any (array['direct_red','second_yellow','yellow_accumulation']));

create or replace function private.recompute_yellow_accumulation(p_tournament_id uuid, p_player_id uuid)
returns void language plpgsql security definer set search_path to '' as $$
declare v_triggers uuid[]; v_team uuid; r record; i int:=0;
begin
  if p_tournament_id is distinct from 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid or p_player_id is null then return; end if;
  v_triggers:=array[]::uuid[];
  for r in
    select e.match_id
      from public.match_events e join public.matches m on m.id=e.match_id
     where e.tournament_id=p_tournament_id and e.player_id=p_player_id and e.event_type in ('yellow_card','red_card')
     group by e.match_id,m.match_date,m.match_time,m.match_no,m.match_number,m.created_at
    having count(*) filter (where e.event_type='yellow_card')=1 and count(*) filter (where e.event_type='red_card')=0
     order by m.match_date nulls last,m.match_time nulls last,coalesce(m.match_no,m.match_number,0),m.created_at
  loop
    i:=i+1;
    if i%2=0 then v_triggers:=v_triggers||r.match_id; end if;
  end loop;

  select team_id into v_team from public.players where id=p_player_id;

  -- إلغاء إيقافات تراكم معلّقة لم تعد صحيحة (مثلاً حُذف إنذار)
  update public.player_suspensions set status='cancelled',served_match_id=null,served_at=null
   where player_id=p_player_id and tournament_id=p_tournament_id and reason='yellow_accumulation'
     and status='pending' and not (source_match_id = any(v_triggers));

  if v_team is not null and array_length(v_triggers,1) is not null then
    insert into public.player_suspensions(tournament_id,player_id,team_id,source_match_id,reason,status)
    select p_tournament_id,p_player_id,v_team,x,'yellow_accumulation','pending' from unnest(v_triggers) x
    on conflict(player_id,source_match_id) do update
      set status=case when public.player_suspensions.status='cancelled' then 'pending' else public.player_suspensions.status end,
          served_match_id=case when public.player_suspensions.status='cancelled' then null else public.player_suspensions.served_match_id end,
          served_at=case when public.player_suspensions.status='cancelled' then null else public.player_suspensions.served_at end
      where public.player_suspensions.reason='yellow_accumulation';
  end if;
  perform private.refresh_player_suspension_counter(p_player_id);
end $$;
revoke all on function private.recompute_yellow_accumulation(uuid,uuid) from public, anon, authenticated;

-- يُستدعى بعد حساب إيقاف المباراة نفسها
create or replace function private.sync_card_suspension()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if tg_op in ('UPDATE','DELETE') and old.event_type in ('yellow_card','red_card') then
    perform private.recompute_player_suspension(old.tournament_id, old.match_id, old.player_id);
    perform private.recompute_yellow_accumulation(old.tournament_id, old.player_id);
  end if;
  if tg_op in ('INSERT','UPDATE') and new.event_type in ('yellow_card','red_card') then
    perform private.recompute_player_suspension(new.tournament_id, new.match_id, new.player_id);
    perform private.recompute_yellow_accumulation(new.tournament_id, new.player_id);
  end if;
  return coalesce(new,old);
end $$;
