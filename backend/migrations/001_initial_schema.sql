create extension if not exists pgcrypto;

create table if not exists lead_jobs (
  id uuid primary key default gen_random_uuid(),
  query text not null,
  niche_pack text,
  niche text,
  city text,
  country text,
  status text not null default 'queued',
  total_urls integer default 0,
  processed_urls integer default 0,
  qualified_count integer default 0,
  rejected_count integer default 0,
  needs_review_count integer default 0,
  error_message text,
  max_results integer default 50,
  min_score integer default 70,
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  constraint lead_jobs_status_check check (
    status in ('queued', 'searching', 'crawling', 'extracting', 'scoring', 'completed', 'failed')
  )
);

create table if not exists leads (
  id uuid primary key default gen_random_uuid(),
  job_id uuid references lead_jobs(id) on delete cascade,
  company_name text,
  niche_pack text,
  niche text,
  city text,
  country text,
  website_url text not null,
  domain text not null,
  core_offering text,
  email text,
  phone text,
  whatsapp text,
  instagram text,
  linkedin text,
  contact_page_url text,
  booking_page_url text,
  platform_signal text,
  chatbot_detected boolean default false,
  ai_detected boolean default false,
  whatsapp_detected boolean default false,
  email_detected boolean default false,
  phone_detected boolean default false,
  booking_detected boolean default false,
  contact_form_detected boolean default false,
  manual_workflow_signal text,
  conversion_issue text,
  ai_lead_score integer default 0,
  score_reason text,
  best_pitch_angle text,
  source_query text,
  source_url text,
  raw_text_preview text,
  quality_status text default 'needs_review',
  last_checked_at timestamp with time zone default now(),
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  constraint leads_quality_status_check check (
    quality_status in ('qualified', 'needs_review', 'rejected')
  ),
  constraint leads_domain_source_query_unique unique(domain, source_query)
);

create table if not exists dataset_packages (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  description text,
  niche_pack text,
  niche text,
  city text,
  country text,
  lead_count integer default 0,
  export_type text not null,
  min_score integer default 70,
  subscription_cta_url text,
  custom_request_url text,
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  constraint dataset_packages_export_type_check check (
    export_type in ('free_sample', 'starter_pack', 'growth_pack', 'subscription_pack', 'custom_pack')
  )
);

create table if not exists dataset_package_leads (
  id uuid primary key default gen_random_uuid(),
  dataset_package_id uuid references dataset_packages(id) on delete cascade,
  lead_id uuid references leads(id) on delete cascade,
  created_at timestamp with time zone default now(),
  constraint dataset_package_leads_unique unique(dataset_package_id, lead_id)
);

create index if not exists idx_lead_jobs_status on lead_jobs(status);
create index if not exists idx_leads_job_id on leads(job_id);
create index if not exists idx_leads_quality_score on leads(quality_status, ai_lead_score desc);
create index if not exists idx_leads_domain on leads(domain);
create index if not exists idx_dataset_package_leads_package on dataset_package_leads(dataset_package_id);

create or replace function set_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

drop trigger if exists set_lead_jobs_updated_at on lead_jobs;
create trigger set_lead_jobs_updated_at
before update on lead_jobs
for each row execute function set_updated_at();

drop trigger if exists set_leads_updated_at on leads;
create trigger set_leads_updated_at
before update on leads
for each row execute function set_updated_at();

drop trigger if exists set_dataset_packages_updated_at on dataset_packages;
create trigger set_dataset_packages_updated_at
before update on dataset_packages
for each row execute function set_updated_at();
