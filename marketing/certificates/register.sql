-- Certificate register: course, internship and internship-project certificates that carry a certificate number + QR code.
-- Safe to re-run. make_certificates.py puts this in front of each batch's rows, so the owner pastes ONE file into
-- Supabase → SQL Editor → Run. The portal's own "certificates" table and verify_certificate() are not touched.
create table if not exists public.issued_certificates (
  cert_no     text primary key,                       -- e.g. DSA/IC/ML/2701/001-K7Q4M (the last 5 characters are random)
  lookup_key  text generated always as (upper(regexp_replace(cert_no, '[^A-Za-z0-9]', '', 'g'))) stored unique,
  kind        text not null check (kind in ('course', 'internship', 'project')),
  holder_name text not null,
  title       text not null,                          -- course, internship role or project title
  programme   text,                                   -- project certificates: the internship it belongs to
  start_on    date,
  end_on      date,
  issued_on   date not null,
  revoked     boolean not null default false,
  created_at  timestamptz not null default now()
);
alter table public.issued_certificates enable row level security;       -- no policies: never read directly
revoke all on public.issued_certificates from anon, authenticated;

-- Public check by the exact, complete number only: no listing, no search. The random code stops people guessing numbers.
create or replace function public.verify_issued_certificate(p_no text)
returns json language sql stable security definer set search_path = '' as $$
  select case when c.revoked
    then json_build_object('status', 'withdrawn', 'cert_no', c.cert_no)
    else json_build_object('status', 'valid', 'cert_no', c.cert_no, 'kind', c.kind, 'holder_name', c.holder_name,
                           'title', c.title, 'programme', c.programme, 'start_on', c.start_on, 'end_on', c.end_on,
                           'issued_on', c.issued_on) end
  from public.issued_certificates c
  where length(p_no) <= 80 and c.lookup_key = upper(regexp_replace(p_no, '[^A-Za-z0-9]', '', 'g'));
$$;
revoke all on function public.verify_issued_certificate(text) from public;
grant execute on function public.verify_issued_certificate(text) to anon, authenticated;
