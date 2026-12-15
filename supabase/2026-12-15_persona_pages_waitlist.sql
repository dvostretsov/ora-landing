-- Persona test (ORA-docs #6): лендинги /a, /b, /c.
-- Применяется к прод-проекту Supabase nguokzrehrfnjagfmgyy (Supabase MCP apply_migration, имена persona_pages_waitlist + persona_pages_landing_events_page_grant). Применено 2026-12-15.
-- Только добавления: колонка page и два новых типа событий в landing_events, новая таблица waitlist.

alter table public.landing_events
  add column if not exists page text
  check (page is null or page ~ '^[a-z0-9_-]{1,20}$');

alter table public.landing_events drop constraint if exists landing_events_event_check;
alter table public.landing_events add constraint landing_events_event_check
  check (event = any (array['gplay_click','visit','appstore_click','waitlist_signup']));

-- anon пишет в landing_events только в перечисленные колонки: без этого гранта любое событие с page отклоняется.
-- (применено отдельной миграцией persona_pages_landing_events_page_grant)
grant insert (page) on public.landing_events to anon;

create table if not exists public.waitlist (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  email text not null check (char_length(email) <= 254 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  page text check (page is null or page ~ '^[a-z0-9_-]{1,20}$'),
  lang text check (lang is null or lang in ('ru','en')),
  ct text check (ct is null or (char_length(ct) <= 30 and ct ~ '^[a-z0-9_-]+$')),
  tz text check (tz is null or (char_length(tz) <= 40 and tz ~ '^[A-Za-z0-9_/+-]+$')),
  consent boolean not null check (consent),
  consent_text text not null check (char_length(consent_text) between 20 and 500),
  unsubscribed_at timestamptz
);
comment on table public.waitlist is 'English-version waitlist from persona pages /a /b /c (ORA-docs #6). GDPR: consent_text stores the exact checkbox wording shown.';

create unique index if not exists waitlist_email_uniq on public.waitlist (lower(email));

alter table public.waitlist enable row level security;
drop policy if exists waitlist_anon_insert on public.waitlist;
create policy waitlist_anon_insert on public.waitlist
  for insert to anon
  with check (consent and unsubscribed_at is null);

-- anon может только вставить строку; читать список может только service role (Dashboard / SQL).
revoke all on public.waitlist from anon, authenticated;
grant insert (email, page, lang, ct, tz, consent, consent_text) on public.waitlist to anon;
