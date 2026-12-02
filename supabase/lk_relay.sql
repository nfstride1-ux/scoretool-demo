-- Lingkana league relay on Supabase (2 Dec 2026, Nathe t1345u). ADDITIVE ONLY: one new table and two new functions.
-- Nothing existing is changed. Not applied by this PR: apply only after Nathe/Jarvis OK.
-- Why: league phones sync through the free public relay ntfy.sh, which rejects posts once an IP has sent 250 messages in a day
-- (HTTP 429 "daily message quota reached"). Phones on the same Wi-Fi or a mobile carrier's shared IP hit that, so scores stopped
-- reaching the other scorers. This table carries the same league messages. The app keeps using ntfy as well (dual relay).
-- Same trust model as the public relay it backs up: league messages (scores, names, PIN hashes) were already public on ntfy;
-- here the table itself is closed (RLS on, no policies) and is only reached through the two functions below, which only accept
-- ScoreTool league topics and only return messages from the last 60 days.
create table if not exists public.lk_relay (
  id bigint generated always as identity primary key,
  topic text not null check (topic ~ '^scoretool-h2h-q7m4-lg-[a-z0-9]{4,16}$'),
  body jsonb not null check (pg_column_size(body) <= 16000),
  created_at timestamptz not null default now()
);
create index if not exists lk_relay_topic_id on public.lk_relay (topic, id);
alter table public.lk_relay enable row level security;

create or replace function public.lk_relay_post(p_topic text, p_body jsonb)
returns bigint language plpgsql security definer set search_path = public as $$
declare n int; new_id bigint;
begin
  if p_topic !~ '^scoretool-h2h-q7m4-lg-[a-z0-9]{4,16}$' then raise exception 'bad topic'; end if;
  if p_body is null or jsonb_typeof(p_body) <> 'object' or pg_column_size(p_body) > 16000 then raise exception 'bad body'; end if;
  -- flood guard: at most 600 messages per topic per minute
  select count(*) into n from public.lk_relay where topic = p_topic and created_at > now() - interval '1 minute';
  if n >= 600 then raise exception 'slow down'; end if;
  insert into public.lk_relay (topic, body) values (p_topic, p_body) returning id into new_id;
  return new_id;
end $$;

create or replace function public.lk_relay_poll(p_topic text, p_since bigint default 0)
returns table (id bigint, body jsonb) language sql stable security definer set search_path = public as $$
  select r.id, r.body from public.lk_relay r
  where r.topic = p_topic and r.id > coalesce(p_since, 0) and r.created_at > now() - interval '60 days'
  order by r.id asc limit 2000;
$$;

revoke all on public.lk_relay from anon, authenticated;
revoke all on function public.lk_relay_post(text, jsonb) from public;
revoke all on function public.lk_relay_poll(text, bigint) from public;
grant execute on function public.lk_relay_post(text, jsonb) to anon, authenticated;
grant execute on function public.lk_relay_poll(text, bigint) to anon, authenticated;
