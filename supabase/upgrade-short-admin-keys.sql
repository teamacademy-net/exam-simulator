-- =====================================================================
-- ExamSim: shorter admin links (20 characters instead of 64)
-- Run once: Supabase -> SQL Editor -> New query -> paste -> Run.  Safe to run again.
-- Links made before keep working. New links look like
--   https://teamacademy-net.github.io/exam-simulator/admin.html#key=k7pq2mt9vr4bn8cw3yza
-- Make one (copy the result):
--   select 'https://teamacademy-net.github.io/exam-simulator/admin.html#key=' || public.new_admin_key('Team link') as admin_link;
-- =====================================================================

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

revoke all on function public.new_admin_key(text) from public, anon, authenticated;
