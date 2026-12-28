-- V0.43.1 — بوابة إداري الفريق لكأس منصور 2027: رموز الدخول، سجل تغييرات القائمة
create table if not exists public.team_roster_changes(
  id uuid primary key default gen_random_uuid(),
  tournament_id uuid not null references public.tournaments(id) on delete cascade,
  team_id uuid not null references public.teams(id) on delete cascade,
  player_id uuid references public.players(id) on delete set null,
  action text not null check (action in ('added','updated','renamed','removed','restored')),
  summary text,
  created_at timestamptz not null default now(),
  seen_at timestamptz
);
create index if not exists team_roster_changes_team_idx on public.team_roster_changes(team_id, created_at desc);
alter table public.team_roster_changes enable row level security;
drop policy if exists trc_admin_all on public.team_roster_changes;
create policy trc_admin_all on public.team_roster_changes for all to authenticated
  using ((select auth.uid()) = '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid)
  with check ((select auth.uid()) = '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid);
revoke all on public.team_roster_changes from anon;

-- إصدار رمز دخول (5 أرقام) لفريق؛ الرابط ثابت (submit_token) والرمز يتجدد. لا يعمل على دوري الأبطال.
create or replace function public.admin_issue_team_code(p_team_id uuid)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare v_team public.teams%rowtype; v_code text;
begin
  if (select auth.uid()) is distinct from '674ed5de-14c3-47db-b88f-68cb5f50005d'::uuid then raise exception 'forbidden'; end if;
  select * into v_team from public.teams where id=p_team_id;
  if not found then raise exception 'team_not_found'; end if;
  if v_team.tournament_id='eee33333-5d2a-4f3b-a981-d4b8f5f86143'::uuid then raise exception 'not_allowed_for_this_tournament'; end if;
  if v_team.submit_token is null then
    update public.teams set submit_token=gen_random_uuid() where id=p_team_id returning * into v_team;
  end if;
  v_code:=lpad(((('x'||encode(extensions.gen_random_bytes(4),'hex'))::bit(32)::bigint) % 100000)::text,5,'0');
  insert into public.team_submission_credentials(team_id,token_hash,code_hash,updated_at)
  values(p_team_id,encode(extensions.digest(v_team.submit_token::text,'sha256'),'hex'),encode(extensions.digest(v_code,'sha256'),'hex'),now())
  on conflict(team_id) do update set token_hash=excluded.token_hash,code_hash=excluded.code_hash,updated_at=now();
  return jsonb_build_object('team_id',p_team_id,'team',coalesce(v_team.name_ar,v_team.name),'token',v_team.submit_token::text,'code',v_code);
end $$;
revoke all on function public.admin_issue_team_code(uuid) from public, anon;
grant execute on function public.admin_issue_team_code(uuid) to authenticated;
