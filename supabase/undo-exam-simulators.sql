-- ExamSim – UNDO for setup-exam-simulators.sql (emergency use only).
-- Puts the database back exactly as it was before the exam-simulator upgrade (23 Dec 2026):
-- the original access rule, no exam_access / shopify_orders tables, no new exam columns.
-- WARNING: this deletes every access record given by Shopify orders or the Access panel,
-- and the Shopify order log. Exams, users, results, courses and enrolments are not touched.
-- Run it in Supabase -> SQL Editor only if you need to roll back.

begin;

-- 1. Original access rule (as it was before the upgrade)
create or replace function public.can_open_exam(p_exam_id text)
returns boolean
language sql
stable security definer
set search_path to ''
as $function$
  select public.is_staff()
      or not exists (select 1 from public.course_exams ce where ce.exam_id = p_exam_id)
      or exists (
           select 1
           from public.course_exams ce
           join public.enrollments e on e.course_id = ce.course_id
           where ce.exam_id = p_exam_id
             and e.email = public.my_email()
             and now() >= e.starts_at and now() < e.expires_at)
$function$;
revoke execute on function public.can_open_exam(text) from anon;
revoke execute on function public.my_email() from anon;

-- 2. New functions
drop function if exists public.admin_retry_order(text);
drop function if exists public.process_shopify_cancel(text);
drop function if exists public.process_shopify_order(text, text, text, jsonb);
drop function if exists public.admin_remove_exam_access(text, text);
drop function if exists public.admin_grant_exam(text, text[], integer);
drop function if exists public.grant_exam_access(text, text, integer, text, text, uuid);
drop function if exists public.my_expired_exams();
drop function if exists public.my_exam_access();

-- 3. New tables
drop table if exists public.shopify_orders;
drop table if exists public.exam_access;

-- 4. New exam columns, checks and index
drop index if exists public.exams_sku_unique;
alter table public.exams
  drop constraint if exists exams_certification_len,
  drop constraint if exists exams_poster_https,
  drop constraint if exists exams_duration_range,
  drop constraint if exists exams_pass_range,
  drop constraint if exists exams_access_type,
  drop constraint if exists exams_access_days,
  drop constraint if exists exams_mode,
  drop constraint if exists exams_sku_format,
  drop constraint if exists exams_shop_url_https;
alter table public.exams
  drop column if exists certification,
  drop column if exists poster_url,
  drop column if exists duration_minutes,
  drop column if exists passing_score,
  drop column if exists access_type,
  drop column if exists access_days,
  drop column if exists mode,
  drop column if exists shopify_sku,
  drop column if exists shop_url;

commit;
