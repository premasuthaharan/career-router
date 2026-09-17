-- AI Safety Career Router — schema
-- Source of truth: docs/spec.md § Data model. If you change scope there, change it here too.
--
-- Shared vocabularies (docs/spec.md:186-192):
--   track:     technical_research | lab_safety | governance | field_building | security
--   seniority: 0 = no experience/student, 1 = early (0-2 yrs or MS), 2 = mid (PhD or 3-5 yrs),
--              3 = senior (5+ yrs, independent research), 4 = lead/principal
--   skill:     controlled list, see catalog/skills.yaml — do not free-text new skills here.

create extension if not exists pgcrypto;
create extension if not exists vector;

create table profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid null,             -- null for anonymous sessions (no sign-in in v0, R9 is P1)
  persona text not null,
  years_experience int,
  seniority smallint not null,   -- derived from intake, user-editable
  skills text[] not null default '{}',
  target_track text not null,
  country text,
  needs_visa bool,
  remote_only bool,
  paid_only bool,
  commitment text,               -- full_switch | exploring
  embedding vector(1024),         -- unused in v0 (R11 semantic ranking is P1)
  created_at timestamptz not null default now()
);

create table opportunities (
  id uuid primary key default gen_random_uuid(),
  source text not null,          -- e.g. curated, 80k, aisafety_com
  source_url text unique not null,
  title text,
  org text,
  type text,                     -- job | fellowship | course | grant | event | volunteer
  tracks text[] not null default '{}',
  seniority_min smallint,
  seniority_max smallint,
  required_skills text[] not null default '{}',
  nice_skills text[] not null default '{}',
  location text,
  remote bool,
  visa_sponsorship bool,
  paid bool,
  deadline date,                 -- exact date, when known
  recurring bool not null default false,  -- repeats each cycle (SPAR, MATS, BlueDot)
  cycle_window text,             -- approximate, e.g. 'fall SPAR apps: early September'
  is_bridge bool not null default false,
  description text,
  embedding vector(1024),         -- unused in v0
  status text not null default 'active',  -- active | expired | needs_review
  first_seen timestamptz not null default now(),
  last_verified timestamptz not null default now(),
  tier_confidence real            -- from the normalizer; low -> admin review (R8)
);

create table roadmaps (
  id uuid primary key default gen_random_uuid(),
  persona text not null,
  track text not null,
  stages jsonb not null,          -- [{name, duration, actions:[{text, resource_url}]}]
  typical_skills text[] not null default '{}',  -- used for gap analysis
  version int not null default 1,
  updated_at timestamptz not null default now(),
  unique (persona, track, version)
);

create table interactions (
  id uuid primary key default gen_random_uuid(),
  profile_id uuid not null references profiles (id) on delete cascade,
  -- v0 has no ingestion pipeline (R4's daily ingest is skipped by design — see
  -- CLAUDE.md "Recurring programs first"), so `opportunities` is never populated;
  -- the catalog loads straight from YAML at request time, keyed by source_url.
  -- Reference that key directly instead of a DB row that doesn't exist.
  opportunity_source_url text not null,
  kind text not null,             -- view | click | save | not_relevant | applied
  reason text,
  created_at timestamptz not null default now()
);

create table stories (
  id uuid primary key default gen_random_uuid(),
  from_persona text not null,
  to_track text not null,
  summary text,
  steps jsonb,
  consented bool not null default false,
  published bool not null default false
);

create index opportunities_status_idx on opportunities (status);
create index opportunities_tracks_idx on opportunities using gin (tracks);
create index opportunities_deadline_idx on opportunities (deadline);
create index interactions_profile_idx on interactions (profile_id);
create index interactions_opportunity_idx on interactions (opportunity_source_url);
