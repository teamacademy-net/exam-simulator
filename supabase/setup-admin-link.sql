-- =====================================================================
-- ExamSim + Supabase: private admin link (no sign-in on the admin page)
-- Run this AFTER setup.sql, setup-exams.sql and setup-courses.sql:
--   SQL Editor -> New query -> paste -> Run.   Safe to run again.
-- If you ever run setup.sql or setup-courses.sql again, run this file again afterwards.
--
-- How it works
--   The admin page is opened with   admin.html#key=<20 letters and numbers>
--   (links made before Dec 2026 have 64 and keep working).
--   The browser keeps the key, removes it from the address bar and sends it
--   with every request (as the "x-admin-key" header). The database compares it
--   with a fingerprint (hash) stored below. Only requests that carry a valid key
--   can see or change admin data; without it the admin page shows "Page not found".
--   Students are not affected: they still sign in on the student link.
--
-- Make your admin link (run in a New query; copy the result):
--   select 'https://teamacademy-net.github.io/exam-simulator/admin.html#key=' || public.new_admin_key('Dinesh laptop') as admin_link;
-- Close every admin link at once (for example if one leaks):
--   delete from public.admin_keys;
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Admin keys: only a fingerprint (hash) of each key is stored.
--    No policies on purpose: the website can never read this table.
-- ---------------------------------------------------------------------
create table if not exists public.admin_keys (
  key_hash   text primary key check (key_hash ~ '^[0-9a-f]{64}$'),
  label      text not null default 'Admin device',
  created_at timestamptz not null default now()
);
alter table public.admin_keys enable row level security;
revoke all on public.admin_keys from anon, authenticated;

-- ---------------------------------------------------------------------
-- 2. Does this request carry a valid admin key?
-- ---------------------------------------------------------------------
create or replace function public.has_admin_key()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.admin_keys k
    where k.key_hash = encode(sha256(convert_to(coalesce(
            nullif(current_setting('request.headers', true), '')::json ->> 'x-admin-key', ''), 'UTF8')), 'hex')
  );
$$;

-- ---------------------------------------------------------------------
-- 3. Make a new key. Only for the SQL Editor: the website cannot call it.
-- ---------------------------------------------------------------------
create or replace function public.new_admin_key(p_label text default 'Admin device')
returns text
language plpgsql
set search_path = ''
as $$
declare
  -- 20 signs from 32 (a-z and 2-9 without l, o, 0, 1, so nothing looks alike): 100 random bits
  v_abc  constant text := 'abcdefghijkmnpqrstuvwxyz23456789';
  v_rand bytea := uuid_send(gen_random_uuid()) || uuid_send(gen_random_uuid());
  v_key  text := '';
  i      int;
begin
  -- random bytes of two UUIDs, skipping the fixed version/variant bytes (6, 8, 22, 24)
  foreach i in array array[0,1,2,3,4,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21] loop
    v_key := v_key || substr(v_abc, get_byte(v_rand, i) % 32 + 1, 1);
  end loop;
  insert into public.admin_keys (key_hash, label)
  values (encode(sha256(convert_to(v_key, 'UTF8')), 'hex'), coalesce(nullif(trim(p_label), ''), 'Admin device'));
  return v_key;
end;
$$;

-- ---------------------------------------------------------------------
-- 4. The existing admin checks also accept a valid key
--    (same as in setup.sql, plus "or public.has_admin_key()").
--    This is what lets "Block", "Enroll" etc. work from the admin link.
-- ---------------------------------------------------------------------
create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.profiles
    where id = (select auth.uid()) and role = 'admin' and is_active
  ) or public.has_admin_key();
$$;

create or replace function public.is_staff()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.profiles
    where id = (select auth.uid()) and role in ('admin', 'trainer') and is_active
  ) or public.has_admin_key();
$$;

-- ---------------------------------------------------------------------
-- 5. Who may do what. The admin page runs without a sign-in (as "anon"),
--    so these rules let anon through ONLY with a valid admin key.
--    Without the key, every table looks empty and nothing can be changed.
-- ---------------------------------------------------------------------
revoke all on function public.new_admin_key(text) from public, anon, authenticated;
revoke all on function public.has_admin_key() from public;
grant execute on function public.has_admin_key() to anon, authenticated;
grant execute on function public.is_admin() to anon;
grant execute on function public.is_staff() to anon;
grant execute on function public.admin_update_user(uuid, text, boolean) to anon;   -- checks is_admin() itself
grant execute on function public.admin_enroll(text, text[]) to anon;              -- checks is_admin() itself

grant select on public.profiles, public.attempts to anon;
grant select, insert, update, delete on public.exams, public.courses, public.course_exams, public.enrollments to anon;

drop policy if exists "Admin link reads profiles"      on public.profiles;
drop policy if exists "Admin link reads attempts"      on public.attempts;
drop policy if exists "Admin link manages exams"       on public.exams;
drop policy if exists "Admin link manages courses"     on public.courses;
drop policy if exists "Admin link manages course exams" on public.course_exams;
drop policy if exists "Admin link manages enrollments" on public.enrollments;

create policy "Admin link reads profiles" on public.profiles
  for select to anon using (public.has_admin_key());
create policy "Admin link reads attempts" on public.attempts
  for select to anon using (public.has_admin_key());
create policy "Admin link manages exams" on public.exams
  for all to anon using (public.has_admin_key()) with check (public.has_admin_key());
create policy "Admin link manages courses" on public.courses
  for all to anon using (public.has_admin_key()) with check (public.has_admin_key());
create policy "Admin link manages course exams" on public.course_exams
  for all to anon using (public.has_admin_key()) with check (public.has_admin_key());
create policy "Admin link manages enrollments" on public.enrollments
  for all to anon using (public.has_admin_key()) with check (public.has_admin_key());
