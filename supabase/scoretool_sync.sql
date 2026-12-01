-- ScoreTool cloud sync (1 Dec 2026). NOT applied to production until Nathe says "go live" on the PR.
-- One row per synced item for a signed-in archer. Opt-in from the app (Me > Sync my scores). Free for everyone.
-- Only the owner can read or change their rows (row level security). Lingkana tables, score_entries, scoretool_links and the
-- entitlement tables are not touched.
create table if not exists public.scoretool_sync (
  user_id    uuid        not null default auth.uid() references auth.users(id) on delete cascade,
  pid        text        not null check (char_length(pid) between 1 and 80),      -- which archer on the account
  type       text        not null check (char_length(type) between 1 and 60),     -- e.g. sessions, diary, bows, _profile
  rid        text        not null check (char_length(rid) between 1 and 200),     -- item id ("i:<id>"), "*" or "="
  data       jsonb,
  deleted    boolean     not null default false,                                 -- removed items keep their data 30 days for undo
  deleted_at timestamptz,
  device     text        check (device is null or char_length(device) <= 40),
  updated_at timestamptz not null default now(),
  primary key (user_id, pid, type, rid),
  constraint scoretool_sync_size check (data is null or pg_column_size(data) <= 1048576)
);
create index if not exists scoretool_sync_user_pid on public.scoretool_sync (user_id, pid);

create or replace function public.scoretool_sync_touch() returns trigger language plpgsql as $$
begin new.updated_at := now(); new.user_id := coalesce(old.user_id, new.user_id); return new; end $$;
drop trigger if exists scoretool_sync_touch on public.scoretool_sync;
create trigger scoretool_sync_touch before insert or update on public.scoretool_sync for each row execute function public.scoretool_sync_touch();

alter table public.scoretool_sync enable row level security;
drop policy if exists "own rows select" on public.scoretool_sync;
drop policy if exists "own rows insert" on public.scoretool_sync;
drop policy if exists "own rows update" on public.scoretool_sync;
drop policy if exists "own rows delete" on public.scoretool_sync;
create policy "own rows select" on public.scoretool_sync for select to authenticated using (user_id = auth.uid());
create policy "own rows insert" on public.scoretool_sync for insert to authenticated with check (user_id = auth.uid());
create policy "own rows update" on public.scoretool_sync for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "own rows delete" on public.scoretool_sync for delete to authenticated using (user_id = auth.uid());
revoke all on public.scoretool_sync from anon;
grant select, insert, update, delete on public.scoretool_sync to authenticated;

-- Removed items: their data is cleared after 30 days (the app does this on sync; this is the server-side backstop, run daily if pg_cron is on).
-- select cron.schedule('scoretool_sync_purge', '17 3 * * *', $$update public.scoretool_sync set data = null where deleted and deleted_at < now() - interval '30 days' and data is not null$$);
