-- =====================================================================
-- ExamSim + Supabase: exam simulators without courses, and Shopify access
-- Run this ONCE, AFTER setup.sql, setup-exams.sql, setup-courses.sql and
-- setup-admin-link.sql:  SQL Editor -> New query -> paste -> Run.
-- Safe to run again. Additive only: existing exams, courses, enrolments and
-- results keep working exactly as before (every new setting starts empty).
--
-- What it adds
--   1. Settings per exam: certification name, poster link, duration and pass-mark
--      overrides, Free or Paid, access period (days), mode, Shopify SKU and product link.
--   2. exam_access: who may open which exam, by email, until when (manual or Shopify).
--   3. shopify_orders: every exam-simulator order received from Shopify, once.
--   4. The exam rule: a Paid exam opens only for students with access
--      (a course enrolment, as before, or an exam_access row).
--   5. Functions for the student page, the admin page and the Shopify order function.
--
-- Shopify link: a product's SKU must equal the exam's SKU, and every exam-simulator
-- SKU ends in "-SIM" (for example PMP-SIM). Orders without a "-SIM" item are ignored.
-- =====================================================================

-- ---------------------------------------------------------------- 1. exam settings
alter table public.exams add column if not exists certification    text;
alter table public.exams add column if not exists poster_url       text;
alter table public.exams add column if not exists duration_minutes integer;
alter table public.exams add column if not exists passing_score    integer;
alter table public.exams add column if not exists access_type      text not null default 'free';
alter table public.exams add column if not exists access_days      integer not null default 90;
alter table public.exams add column if not exists mode             text;
alter table public.exams add column if not exists shopify_sku      text;
alter table public.exams add column if not exists shop_url         text;

alter table public.exams drop constraint if exists exams_certification_len;
alter table public.exams add constraint exams_certification_len check (certification is null or length(certification) <= 160);
alter table public.exams drop constraint if exists exams_poster_https;
alter table public.exams add constraint exams_poster_https check (poster_url is null or poster_url ~ '^https://[^\s"''<>`\\]+$');
alter table public.exams drop constraint if exists exams_duration_range;
alter table public.exams add constraint exams_duration_range check (duration_minutes is null or duration_minutes between 1 and 1440);
alter table public.exams drop constraint if exists exams_pass_range;
alter table public.exams add constraint exams_pass_range check (passing_score is null or passing_score between 1 and 100);
alter table public.exams drop constraint if exists exams_access_type;
alter table public.exams add constraint exams_access_type check (access_type in ('free', 'paid'));
alter table public.exams drop constraint if exists exams_access_days;
alter table public.exams add constraint exams_access_days check (access_days between 1 and 3650);
alter table public.exams drop constraint if exists exams_mode;
alter table public.exams add constraint exams_mode check (mode is null or mode in ('exam', 'practice'));
alter table public.exams drop constraint if exists exams_sku_format;
alter table public.exams add constraint exams_sku_format check (shopify_sku is null or shopify_sku ~* '^[A-Za-z0-9._-]{1,60}-SIM$');
alter table public.exams drop constraint if exists exams_shop_url_https;
alter table public.exams add constraint exams_shop_url_https check (shop_url is null or shop_url ~ '^https://[^\s"''<>`\\]+$');
create unique index if not exists exams_sku_unique on public.exams (upper(shopify_sku)) where shopify_sku is not null;

-- ---------------------------------------------------------------- 2. exam_access
create table if not exists public.exam_access (
  exam_id    text not null references public.exams (id) on delete cascade,
  email      text not null check (email = lower(email) and email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  starts_at  timestamptz not null default now(),
  expires_at timestamptz not null,
  source     text not null default 'manual' check (source in ('manual', 'shopify')),
  order_ref  text,
  granted_by uuid references public.profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  primary key (exam_id, email)
);
create index if not exists exam_access_email_idx on public.exam_access (email);
create index if not exists exam_access_order_idx on public.exam_access (order_ref);
alter table public.exam_access enable row level security;

-- ---------------------------------------------------------------- 3. shopify_orders
create table if not exists public.shopify_orders (
  order_id     text primary key,
  order_name   text,
  email        text,
  items        jsonb not null default '[]',     -- [{ "sku": "PMP-SIM", "title": "...", "quantity": 1 }]
  status       text not null default 'received' check (status in ('received', 'granted', 'unknown_sku', 'no_email', 'cancelled')),
  detail       text,
  received_at  timestamptz not null default now(),
  processed_at timestamptz
);
create index if not exists shopify_orders_received_idx on public.shopify_orders (received_at desc);
alter table public.shopify_orders enable row level security;

-- ---------------------------------------------------------------- 4. the exam rule
-- May the signed-in user open this exam?
--   staff: always
--   a Free exam that is in no course: yes (as before)
--   an active course enrolment that includes it: yes (as before)
--   an active exam_access row: yes (new)
create or replace function public.can_open_exam(p_exam_id text)
returns boolean language sql stable security definer set search_path = '' as $$
  select public.is_staff()
      or (not exists (select 1 from public.course_exams ce where ce.exam_id = p_exam_id)
          and coalesce((select x.access_type from public.exams x where x.id = p_exam_id), 'free') <> 'paid')
      or exists (
           select 1
           from public.course_exams ce
           join public.enrollments e on e.course_id = ce.course_id
           where ce.exam_id = p_exam_id
             and e.email = public.my_email()
             and now() >= e.starts_at and now() < e.expires_at)
      or exists (
           select 1 from public.exam_access a
           where a.exam_id = p_exam_id
             and a.email = public.my_email()
             and now() >= a.starts_at and now() < a.expires_at)
$$;

-- ---------------------------------------------------------------- 5. functions
-- Student page: my exam access (also expired rows, so the card can say "Expired").
create or replace function public.my_exam_access()
returns table (exam_id text, starts_at timestamptz, expires_at timestamptz, source text)
language sql stable security definer set search_path = '' as $$
  select a.exam_id, a.starts_at, a.expires_at, a.source
  from public.exam_access a
  where a.email = public.my_email()
  order by a.expires_at desc
$$;

-- Student page: exams whose access has ended and that the student can no longer open,
-- with just enough to draw an "Expired" card and a Renew link (no questions).
create or replace function public.my_expired_exams()
returns table (id text, title text, certification text, poster_url text, question_count integer,
               duration_minutes integer, shop_url text, expired_at timestamptz)
language sql stable security definer set search_path = '' as $$
  with ended as (
    select a.exam_id, a.expires_at
    from public.exam_access a
    where a.email = public.my_email() and a.expires_at <= now()
    union all
    select ce.exam_id, e.expires_at
    from public.enrollments e join public.course_exams ce on ce.course_id = e.course_id
    where e.email = public.my_email() and e.expires_at <= now()
  )
  select x.id, x.title, x.certification, x.poster_url, x.question_count,
         coalesce(x.duration_minutes, nullif(x.definition ->> 'durationMinutes', '')::integer),
         x.shop_url, max(ended.expires_at)
  from ended join public.exams x on x.id = ended.exam_id
  where x.published and not public.can_open_exam(x.id)
  group by x.id
  order by max(ended.expires_at) desc
$$;

-- Internal: give (or extend) access. Extends from the later of today or the current
-- expiry, so an early renewal loses no days.
create or replace function public.grant_exam_access(p_exam_id text, p_email text, p_days integer,
                                                    p_source text, p_order_ref text, p_by uuid)
returns text language plpgsql security definer set search_path = '' as $$
declare
  v_email text := lower(trim(p_email));
  v_old   public.exam_access%rowtype;
begin
  if v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then raise exception 'Not an email address: %', p_email; end if;
  if p_days is null or p_days < 1 or p_days > 3650 then raise exception 'Access days must be from 1 to 3650.'; end if;
  select * into v_old from public.exam_access where exam_id = p_exam_id and email = v_email;
  if not found then
    insert into public.exam_access (exam_id, email, starts_at, expires_at, source, order_ref, granted_by)
    values (p_exam_id, v_email, now(), now() + make_interval(days => p_days), p_source, p_order_ref, p_by);
    return 'added';
  end if;
  update public.exam_access
     set starts_at  = case when v_old.expires_at > now() then v_old.starts_at else now() end,
         expires_at = greatest(v_old.expires_at, now()) + make_interval(days => p_days),
         source = p_source, order_ref = coalesce(p_order_ref, v_old.order_ref),
         granted_by = coalesce(p_by, v_old.granted_by), updated_at = now()
   where exam_id = p_exam_id and email = v_email;
  return 'renewed';
end;
$$;

-- Admin page: grant or renew access for a list of emails.
create or replace function public.admin_grant_exam(p_exam_id text, p_emails text[], p_days integer default null)
returns table (added integer, renewed integer)
language plpgsql security definer set search_path = '' as $$
declare
  v_days integer;
  v_e    text;
  v_r    text;
  v_add  integer := 0;
  v_ren  integer := 0;
begin
  if not public.is_admin() then raise exception 'Only admins can give access.'; end if;
  select coalesce(p_days, x.access_days) into v_days from public.exams x where x.id = p_exam_id;
  if v_days is null then raise exception 'Unknown exam: %', p_exam_id; end if;
  foreach v_e in array coalesce(p_emails, '{}') loop
    if trim(v_e) = '' then continue; end if;
    v_r := public.grant_exam_access(p_exam_id, v_e, v_days, 'manual', null, auth.uid());
    if v_r = 'added' then v_add := v_add + 1; else v_ren := v_ren + 1; end if;
  end loop;
  return query select v_add, v_ren;
end;
$$;

-- Admin page: remove one person's access to one exam.
create or replace function public.admin_remove_exam_access(p_exam_id text, p_email text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then raise exception 'Only admins can remove access.'; end if;
  delete from public.exam_access where exam_id = p_exam_id and email = lower(trim(p_email));
end;
$$;

-- Shopify order function (and Retry): give access for every "-SIM" item of an order.
-- Each order is processed once; a repeated delivery of a granted order changes nothing.
create or replace function public.process_shopify_order(p_order_id text, p_order_name text, p_email text, p_items jsonb)
returns text language plpgsql security definer set search_path = '' as $$
declare
  v_email   text := lower(trim(coalesce(p_email, '')));
  v_status  text;
  v_item    jsonb;
  v_sku     text;
  v_exam    public.exams%rowtype;
  v_done    text[] := '{}';
  v_unknown text[] := '{}';
begin
  if coalesce(trim(p_order_id), '') = '' then raise exception 'Order id missing.'; end if;
  select status into v_status from public.shopify_orders where order_id = p_order_id;
  if v_status in ('granted', 'cancelled') then return 'already ' || v_status; end if;

  insert into public.shopify_orders (order_id, order_name, email, items)
  values (p_order_id, p_order_name, nullif(v_email, ''), coalesce(p_items, '[]'))
  on conflict (order_id) do update set order_name = excluded.order_name,
    email = coalesce(excluded.email, public.shopify_orders.email), items = excluded.items;

  if v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then
    update public.shopify_orders set status = 'no_email', detail = 'The order has no email address.', processed_at = now()
     where order_id = p_order_id;
    return 'no_email';
  end if;

  for v_item in select * from jsonb_array_elements(coalesce(p_items, '[]')) loop
    v_sku := upper(trim(coalesce(v_item ->> 'sku', '')));
    if v_sku !~ '-SIM$' then continue; end if;
    select * into v_exam from public.exams where upper(shopify_sku) = v_sku;
    if not found then v_unknown := v_unknown || v_sku; continue; end if;
    perform public.grant_exam_access(v_exam.id, v_email, v_exam.access_days, 'shopify', p_order_id, null);
    v_done := v_done || v_sku;
  end loop;

  update public.shopify_orders
     set status = case when cardinality(v_unknown) > 0 then 'unknown_sku' else 'granted' end,
         detail = concat_ws(' ',
                    case when cardinality(v_done) > 0 then 'Access given: ' || array_to_string(v_done, ', ') || '.' end,
                    case when cardinality(v_unknown) > 0 then 'No exam has SKU ' || array_to_string(v_unknown, ', ') || '.' end),
         processed_at = now()
   where order_id = p_order_id
  returning status into v_status;
  return v_status;
end;
$$;

-- Shopify "Order cancellation": end the access that this order gave.
create or replace function public.process_shopify_cancel(p_order_id text)
returns text language plpgsql security definer set search_path = '' as $$
declare v_n integer;
begin
  update public.exam_access set expires_at = least(expires_at, now()), updated_at = now()
   where order_ref = p_order_id and source = 'shopify';
  get diagnostics v_n = row_count;
  update public.shopify_orders set status = 'cancelled', detail = concat('Cancelled in Shopify; access ended for ', v_n, ' exam(s).'),
         processed_at = now()
   where order_id = p_order_id;
  return 'cancelled ' || v_n;
end;
$$;

-- Admin page: process a stored order again (after fixing an exam's SKU).
create or replace function public.admin_retry_order(p_order_id text)
returns text language plpgsql security definer set search_path = '' as $$
declare v_o public.shopify_orders%rowtype;
begin
  if not public.is_admin() then raise exception 'Only admins can retry orders.'; end if;
  select * into v_o from public.shopify_orders where order_id = p_order_id;
  if not found then raise exception 'Order not found.'; end if;
  if v_o.status in ('granted', 'cancelled') then return 'already ' || v_o.status; end if;
  return public.process_shopify_order(v_o.order_id, v_o.order_name, v_o.email, v_o.items);
end;
$$;

-- ---------------------------------------------------------------- 6. who may do what
revoke all on public.exam_access, public.shopify_orders from anon, authenticated;
grant select on public.exam_access, public.shopify_orders to anon, authenticated;   -- narrowed by the policies below

drop policy if exists "Staff read all access, students their own" on public.exam_access;
create policy "Staff read all access, students their own" on public.exam_access
  for select to anon, authenticated
  using (public.is_staff() or email = public.my_email());

drop policy if exists "Staff read Shopify orders" on public.shopify_orders;
create policy "Staff read Shopify orders" on public.shopify_orders
  for select to anon, authenticated
  using (public.is_staff());

-- Exam settings are saved from the admin page (anon + admin key): the existing exam rules
-- already allow admins to update the exams table.

revoke all on function public.grant_exam_access(text, text, integer, text, text, uuid) from public, anon, authenticated;
revoke all on function public.process_shopify_order(text, text, text, jsonb) from public, anon, authenticated;
revoke all on function public.process_shopify_cancel(text) from public, anon, authenticated;
grant execute on function public.process_shopify_order(text, text, text, jsonb) to service_role;
grant execute on function public.process_shopify_cancel(text) to service_role;

revoke all on function public.my_exam_access() from public, anon;
revoke all on function public.my_expired_exams() from public, anon;
grant execute on function public.my_exam_access() to authenticated;
grant execute on function public.my_expired_exams() to authenticated;
grant execute on function public.can_open_exam(text) to anon, authenticated;
grant execute on function public.my_email() to anon;   -- used by the access rule; returns nothing without a sign-in

revoke all on function public.admin_grant_exam(text, text[], integer) from public;
revoke all on function public.admin_remove_exam_access(text, text) from public;
revoke all on function public.admin_retry_order(text) from public;
grant execute on function public.admin_grant_exam(text, text[], integer) to anon, authenticated;        -- each checks is_admin() itself
grant execute on function public.admin_remove_exam_access(text, text) to anon, authenticated;
grant execute on function public.admin_retry_order(text) to anon, authenticated;
