-- النسخة السابقة قبل V0.59.0 (كان الحل الأخير عند التساوي التام: الاسم أبجديًا)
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
$function$;
