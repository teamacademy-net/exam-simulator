-- 26 Dec 2026: offline payments.
-- Shopify buyers still get access automatically. For a student who paid offline (cash, bank
-- transfer, invoice), an admin gives access to one exam by email on the Admin page
-- (Exam Simulators -> Access). Exams stay paid; there are still no free exams.
-- Run after shopify-access-only.sql.

-- 1. An access row comes from Shopify or an offline payment ('manual' = older rows given by an admin).
alter table public.exam_access drop constraint if exists exam_access_source_check;
alter table public.exam_access add constraint exam_access_source_check
  check (source in ('manual', 'shopify', 'offline'));
alter table public.exam_access add column if not exists payment_ref text;
alter table public.exam_access drop constraint if exists exam_access_payment_ref_len;
alter table public.exam_access add constraint exam_access_payment_ref_len
  check (payment_ref is null or length(payment_ref) <= 120);

-- 2. Students open an exam with active access from a Shopify order or an offline payment.
--    Staff can open every exam, for testing.
create or replace function public.can_open_exam(p_exam_id text)
returns boolean language sql stable security definer set search_path to '' as $$
  select public.is_staff()
      or exists (
           select 1 from public.exam_access a
           where a.exam_id = p_exam_id
             and a.email = public.my_email()
             and a.source in ('shopify', 'offline')
             and now() >= a.starts_at and now() < a.expires_at)
$$;

-- 3. Admin page: give or renew offline-payment access to one exam for a list of emails.
--    Works before the student registers. Renewing adds the days to the current expiry.
create or replace function public.admin_grant_offline(p_exam_id text, p_emails text[],
                                                      p_days integer default null, p_payment_ref text default null)
returns table (added integer, renewed integer)
language plpgsql security definer set search_path = '' as $$
declare
  v_days integer;
  v_ref  text := nullif(trim(coalesce(p_payment_ref, '')), '');
  v_e    text;
  v_r    text;
  v_add  integer := 0;
  v_ren  integer := 0;
begin
  if not public.is_admin() then raise exception 'Only admins can give access.'; end if;
  if v_ref is not null and length(v_ref) > 120 then raise exception 'Payment reference: 120 characters at most.'; end if;
  select coalesce(p_days, x.access_days, 90) into v_days from public.exams x where x.id = p_exam_id;
  if not found then raise exception 'Unknown exam: %', p_exam_id; end if;
  foreach v_e in array coalesce(p_emails, '{}') loop
    if trim(v_e) = '' then continue; end if;
    v_r := public.grant_exam_access(p_exam_id, v_e, v_days, 'offline', null, auth.uid());
    update public.exam_access set payment_ref = coalesce(v_ref, payment_ref)
     where exam_id = p_exam_id and email = lower(trim(v_e));
    if v_r = 'added' then v_add := v_add + 1; else v_ren := v_ren + 1; end if;
  end loop;
  return query select v_add, v_ren;
end;
$$;

revoke all on function public.admin_grant_offline(text, text[], integer, text) from public;
grant execute on function public.admin_grant_offline(text, text[], integer, text) to anon, authenticated;  -- checks is_admin() itself
