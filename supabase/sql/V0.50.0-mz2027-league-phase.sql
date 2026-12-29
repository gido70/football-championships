-- V0.50.0: كأس منصور 2027 بنظام مرحلة الدوري (اللائحة الرسمية). الدوال كما نُشرت:

CREATE OR REPLACE FUNCTION private.mz_advance_knockout(p_tournament uuid)
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
declare r record; v_team uuid; n int:=0; g text; complete boolean; league_done boolean; src record;
begin
  if p_tournament is distinct from 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid then return 0; end if;
  select not exists(select 1 from public.matches where tournament_id=p_tournament and round_name='group' and status<>'completed')
     and exists(select 1 from public.matches where tournament_id=p_tournament and round_name='group') into league_done;
  for r in select * from public.matches where tournament_id=p_tournament and status='scheduled' and coalesce(round_name,'')<>'group' and (home_slot is not null or away_slot is not null) loop
    for src in select 'home' side, r.home_slot slot union all select 'away', r.away_slot loop
      v_team:=null;
      if src.slot ~ '^P[0-9]+$' then
        if league_done then select lt.team_id into v_team from private.mz_league_table(p_tournament) lt where lt.pos=substr(src.slot,2)::int; end if;
      elsif src.slot ~ '^[1-9][A-Z]$' then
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

CREATE OR REPLACE FUNCTION private.mz_league_table(p_tournament uuid)
 RETURNS TABLE(pos integer, team_id uuid, played integer, w integer, pw integer, pl integer, l integer, gf integer, ga integer, gd integer, pts integer, fp integer)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
  with done as (
    select * from public.matches where tournament_id=p_tournament and round_name='group' and status='completed'
  ), t as (
    select id, coalesce(name_ar,name) nm from public.teams where tournament_id=p_tournament and coalesce(is_active,true)
  ), r as (
    select t.id, t.nm, d.id mid,
      case when d.home_team_id=t.id then d.home_score else d.away_score end f,
      case when d.home_team_id=t.id then d.away_score else d.home_score end a,
      case when d.home_team_id=t.id then d.home_penalties else d.away_penalties end pf,
      case when d.home_team_id=t.id then d.away_penalties else d.home_penalties end pa
    from t left join done d on t.id in (d.home_team_id,d.away_team_id)
  ), s as (
    select id, nm,
      count(mid)::int played,
      count(*) filter (where f>a)::int w,
      count(*) filter (where f=a and pf is not null and pa is not null and pf>pa)::int pw,
      count(*) filter (where f=a and pf is not null and pa is not null and pf<pa)::int pl,
      count(*) filter (where f=a and (pf is null or pa is null or pf=pa))::int dr,
      count(*) filter (where f<a)::int l,
      coalesce(sum(f),0)::int gf, coalesce(sum(a),0)::int ga
    from r group by id, nm
  ), x as (
    select s.*, (s.gf-s.ga) gd, (3*s.w+2*s.pw+1*s.pl+1*s.dr) pts,
      (select (count(*) filter (where e.event_type='yellow_card')+3*count(*) filter (where e.event_type='red_card'))::int
         from public.match_events e join done d on d.id=e.match_id where e.team_id=s.id) fp
    from s
  )
  select (row_number() over (order by x.pts desc, x.gd desc, x.gf desc, x.w desc, x.pw desc, x.fp asc, x.nm))::int,
         x.id, x.played, x.w, x.pw, x.pl, x.l+0, x.gf, x.ga, x.gd, x.pts, x.fp
  from x;
$function$
;

CREATE OR REPLACE FUNCTION private.recompute_yellow_accumulation(p_tournament_id uuid, p_player_id uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_triggers uuid[]; v_team uuid; r record; i int:=0; v_phase int:=-1;
begin
  if p_tournament_id is distinct from 'c983ee0c-4434-470d-b0a2-6e6efe1ad650'::uuid or p_player_id is null then return; end if;
  v_triggers:=array[]::uuid[];
  for r in
    select e.match_id, case when coalesce(m.round_name,'group')='group' then 0 else 1 end phase
      from public.match_events e join public.matches m on m.id=e.match_id
     where e.tournament_id=p_tournament_id and e.player_id=p_player_id and e.event_type in ('yellow_card','red_card')
     group by e.match_id,m.round_name,m.match_date,m.match_time,m.match_no,m.match_number,m.created_at
    having count(*) filter (where e.event_type='yellow_card')=1 and count(*) filter (where e.event_type='red_card')=0
     order by m.match_date nulls last,m.match_time nulls last,coalesce(m.match_no,m.match_number,0),m.created_at
  loop
    if r.phase<>v_phase then v_phase:=r.phase; i:=0; end if;
    i:=i+1;
    if i%2=0 then v_triggers:=v_triggers||r.match_id; end if;
  end loop;

  select team_id into v_team from public.players where id=p_player_id;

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
end $function$
;

-- بيانات 2027 (طُبّقت مرة واحدة):
-- خانات ربع النهائي: 31=P1×P8، 32=P4×P5، 33=P2×P7، 34=P3×P6 (نصف النهائي كما هو: W31×W32، W33×W34)
-- teams.group_code/group_id = null، ومباريات الدوري stage_code='league' وgroup_code/group_id = null
-- نسخة احتياطية قبل التعديل: المخطط backup_2027_v0500 (teams, matches, match_events, functions)
