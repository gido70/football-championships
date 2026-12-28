-- V0.45.0 — كأس منصور 2027: تعبئة الأدوار الإقصائية تلقائيًا
-- مراكز المجموعات (1A..4B) تُعبّأ عند اكتمال كل مباريات المجموعة، والفائز/الخاسر (W31/L35) عند انتهاء مباراته.
-- ترتيب المجموعة مطابق لصفحة البطولة: النقاط، فارق الأهداف، الأهداف له، المواجهة المباشرة، اللعب النظيف (إنذار=1، طرد=3)، الاسم.
-- لا تُلمس إلا مباريات لم تبدأ (scheduled). لا يعمل على دوري الأبطال.
create or replace function private.mz_group_table(p_tournament uuid, p_group text)
returns table(pos int, team_id uuid) language sql stable security definer set search_path to '' as $$
  with done as (
    select * from public.matches where tournament_id=p_tournament and round_name='group' and group_code=p_group and status='completed'
  ), t as (
    select id, coalesce(name_ar,name) nm from public.teams where tournament_id=p_tournament and group_code=p_group
  ), s as (
    select t.id, t.nm,
      coalesce(sum(case when (d.home_team_id=t.id and d.home_score>d.away_score) or (d.away_team_id=t.id and d.away_score>d.home_score) then 3
                        when d.id is not null and d.home_score=d.away_score then 1 else 0 end),0) pts,
      coalesce(sum(case when d.home_team_id=t.id then d.home_score-d.away_score when d.away_team_id=t.id then d.away_score-d.home_score end),0) gd,
      coalesce(sum(case when d.home_team_id=t.id then d.home_score when d.away_team_id=t.id then d.away_score end),0) gf,
      (select count(*) filter (where e.event_type='yellow_card')+3*count(*) filter (where e.event_type='red_card') from public.match_events e where e.tournament_id=p_tournament and e.team_id=t.id) fp
    from t left join done d on t.id in (d.home_team_id,d.away_team_id)
    group by t.id,t.nm
  ), h as ( -- نقاط المواجهة المباشرة بين المتساوين في النقاط والفارق والأهداف
    select a.id, coalesce(sum(case when (d.home_team_id=a.id and d.home_score>d.away_score) or (d.away_team_id=a.id and d.away_score>d.home_score) then 3
                                   when d.home_score=d.away_score then 1 else 0 end),0) h2h
    from s a join s b on b.id<>a.id and b.pts=a.pts and b.gd=a.gd and b.gf=a.gf
    left join done d on (d.home_team_id=a.id and d.away_team_id=b.id) or (d.home_team_id=b.id and d.away_team_id=a.id)
    group by a.id
  )
  select (row_number() over (order by s.pts desc, s.gd desc, s.gf desc, coalesce(h.h2h,0) desc, s.fp asc, s.nm))::int, s.id
  from s left join h on h.id=s.id;
$$;

create or replace function private.mz_advance_knockout(p_tournament uuid)
returns int language plpgsql security definer set search_path to '' as $$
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
end $$;

create or replace function private.trg_mz_advance()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if new.tournament_id='c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid
     and (new.status is distinct from old.status or new.home_score is distinct from old.home_score or new.away_score is distinct from old.away_score
          or new.home_penalties is distinct from old.home_penalties or new.away_penalties is distinct from old.away_penalties)
     and (new.status='completed' or old.status='completed') then
    perform private.mz_advance_knockout(new.tournament_id);
  end if;
  return null;
end $$;
drop trigger if exists trg_mz_advance on public.matches;
create trigger trg_mz_advance after update on public.matches for each row execute function private.trg_mz_advance();

-- زر يدوي للأدمن (مثلاً بعد تصحيح نتيجة)
create or replace function public.admin_advance_knockout(p_tournament_id uuid)
returns int language plpgsql security definer set search_path to '' as $$
begin
  if (select auth.uid()) is distinct from '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid then raise exception 'forbidden'; end if;
  return private.mz_advance_knockout(p_tournament_id);
end $$;
revoke all on function public.admin_advance_knockout(uuid) from public, anon;
grant execute on function public.admin_advance_knockout(uuid) to authenticated;
revoke all on function private.mz_group_table(uuid,text), private.mz_advance_knockout(uuid) from public, anon, authenticated;
