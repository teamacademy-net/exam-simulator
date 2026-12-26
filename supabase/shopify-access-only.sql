-- 26 Dec 2026: every exam is paid, and students get access only from a Shopify order.
-- Run after setup-exam-simulators.sql (running that file again would bring back free and manual access).

-- 1. No free exams: new uploads are paid, and "free" is refused.
update public.exams set access_type = 'paid' where access_type <> 'paid';
alter table public.exams alter column access_type set default 'paid';
alter table public.exams drop constraint if exists exams_access_type;
alter table public.exams add constraint exams_access_type check (access_type = 'paid');

-- 2. No access given by an admin (by exam, or by the old courses).
drop function if exists public.admin_grant_exam(text, text[], integer);
drop function if exists public.admin_enroll(text, text[]);

-- 3. Students open an exam only with an active Shopify purchase. Staff can open every exam, for testing.
create or replace function public.can_open_exam(p_exam_id text)
returns boolean language sql stable security definer set search_path to '' as $$
  select public.is_staff()
      or exists (
           select 1 from public.exam_access a
           where a.exam_id = p_exam_id
             and a.email = public.my_email()
             and a.source = 'shopify'
             and now() >= a.starts_at and now() < a.expires_at)
$$;
