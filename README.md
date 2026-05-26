# Trace

Trace is a zero-budget MVP for building sellable B2B lead datasets from public business information. It is a lead intelligence factory: search, crawl, extract, score, package, and export AI-qualified leads for agencies, freelancers, and B2B vendor teams.

Core positioning:

> AI-qualified public business leads with contact details, buying signals, lead scores, conversion issues, and suggested outreach angles.

## Features

- FastAPI backend with Supabase persistence.
- DuckDuckGo public web search with domain deduplication and low-value URL filtering.
- Lightweight crawler with limited secondary page visits for contact, about, and booking pages.
- Public contact extraction for business emails, phone numbers, WhatsApp links, Instagram, LinkedIn, contact pages, and booking pages.
- Signal detection for platform, chatbot, AI assistant, booking, contact form, WhatsApp, and manual workflow signals.
- Gemini or Groq AI abstraction for structured lead extraction and scoring.
- Rule-based fallback when AI keys are missing, rate limited, or failing.
- Data Product Mode for free samples, starter packs, growth packs, subscriptions, and custom datasets.
- CSV export with metadata comments and spreadsheet-injection-safe cells.
- XLSX export with README / Upgrade Info sheet and Leads sheet.
- Vite React dashboard with dark minimal UI, polling progress, lead table, filters, exports, and package cards.
- Optional GitHub Actions cron workflow for triggering a hosted backend.

## Tech Stack

Backend:

- Python, FastAPI, Pydantic
- httpx, BeautifulSoup4, duckduckgo-search
- Supabase REST/PostgREST API through httpx
- Gemini or Groq for AI extraction

Frontend:

- React, TypeScript, Vite
- Tailwind CSS
- Lucide icons
- Sonner toasts

Database:

- Supabase PostgreSQL Free Tier

## Architecture

The frontend calls the local FastAPI API. The backend creates a Supabase `lead_jobs` row, returns immediately, then runs the lead generation job as a FastAPI background task. The job searches DuckDuckGo, filters and deduplicates domains, crawls public pages with low concurrency, extracts contact details and signals, optionally asks Gemini or Groq for structured enrichment, falls back to rule-based scoring, and stores leads in Supabase.

Exports are generated on demand from Supabase rows. Rejected leads are excluded from paid exports by default.

## Niche Packs

Trace ships with:

- High-Ticket Local Appointment Leads
- AI Automation Opportunity Leads
- Fresh Startup Vendor Leads

Each pack includes examples, buyer use cases, and starter query patterns.

## Data Product Business Model

Supported package types:

- Free Sample Pack: 10-25 top leads for cold distribution.
- Starter Pack: 100 qualified leads.
- Growth Pack: 300 qualified leads.
- Subscription Pack: 500+ fresh leads.
- Custom Niche Pack: custom lead datasets for agencies or vendors.

Export presets include free sample, agency sales, AI automation outreach, local business, startup vendor, starter, and subscription CSV/XLSX formats.

## Supabase Setup

1. Create a Supabase project on the free tier.
2. Open SQL Editor.
3. Run [backend/migrations/001_initial_schema.sql](backend/migrations/001_initial_schema.sql).
4. Copy your project URL.
5. Copy the service role key for backend use only.

Do not expose the service role key to the frontend.

## Environment Variables

Backend: copy `backend/.env.example` to `backend/.env`.

```env
SUPABASE_URL=
SUPABASE_SERVICE_ROLE_KEY=
GEMINI_API_KEY=
GROQ_API_KEY=
AI_PROVIDER=gemini
GEMINI_MODEL=gemini-2.5-flash
GROQ_MODEL=llama-3.1-8b-instant
MAX_SEARCH_RESULTS=50
CRAWL_CONCURRENCY=3
REQUEST_TIMEOUT_SECONDS=10
DEFAULT_MIN_SCORE=70
APP_BASE_URL=http://localhost:8000
```

Frontend: copy `frontend/.env.example` to `frontend/.env`.

```env
VITE_API_BASE_URL=http://localhost:8000
```

At least one AI key is recommended. If no AI key is configured, Trace still runs using rule-based extraction and scoring.

## Run Backend Locally

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Health check:

```bash
curl http://localhost:8000/api/health
```

## Run Frontend Locally

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Start a Lead Generation Job

From the dashboard:

1. Select a niche pack.
2. Select a niche template to auto-fill the query, niche, city, country, max results, and minimum score.
3. Adjust any field if needed.
4. Click Start job.
5. Watch progress update through polling.

Templates are defined in [backend/app/services/niche_packs.py](backend/app/services/niche_packs.py). Add more templates there when you want one-click presets for new cities, niches, or dataset products.

API example:

```bash
curl -X POST http://localhost:8000/api/jobs \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"\\\"klinik kecantikan\\\" \\\"Surabaya\\\" \\\"WhatsApp\\\" \\\"konsultasi\\\" -lowongan\",\"niche_pack\":\"high_ticket_local\",\"niche\":\"aesthetic clinic\",\"city\":\"Surabaya\",\"country\":\"Indonesia\",\"max_results\":50,\"min_score\":70}"
```

## Create Dataset Packages

After leads are collected, use Data Product Mode in the frontend:

1. Enter a dataset name.
2. Choose package type.
3. Set minimum score and lead limit.
4. Add subscription and custom request URLs if you have them.
5. Click Create package.

The backend selects top non-rejected leads from the job and stores the package metadata.

## Export CSV/XLSX

Job export:

```bash
curl -L "http://localhost:8000/api/jobs/{job_id}/export?format=csv&export_preset=agency_sales&min_score=70&quality_status=qualified" -o trace-leads.csv
```

Package export:

```bash
curl -L "http://localhost:8000/api/dataset-packages/{package_id}/export?format=xlsx" -o trace-package.xlsx
```

CSV exports include metadata rows at the top. XLSX exports include a README / Upgrade Info sheet.

## GitHub Actions Automation

An optional workflow exists at [.github/workflows/scheduled-lead-job.yml](.github/workflows/scheduled-lead-job.yml).

It can trigger a hosted backend on a weekly cron or manual dispatch. Configure:

- `BACKEND_API_URL`
- Backend hosting environment variables such as `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and either `GEMINI_API_KEY` or `GROQ_API_KEY`

The workflow does not require paid infrastructure, but it does require a reachable backend if used on cron.

## Compliance Notes

This tool is designed for collecting and organizing public business information. Users are responsible for complying with applicable laws, platform terms, and outreach regulations. Data should be verified before use.

Allowed data includes public business name, website, business email, business phone or WhatsApp, public social links, contact pages, and business service descriptions.

Avoid login-only data, private groups, bypassing anti-bot systems, aggressive crawling, sensitive personal information, and claims that data is guaranteed valid.

## Known Limitations

- Public web data can become outdated.
- Contact details should be verified before outreach.
- Search results may include irrelevant pages.
- AI extraction may make mistakes.
- Free-tier API limits may slow processing.
- The tool does not guarantee deliverability or sales results.
- Background jobs run inside the FastAPI process; this is fine for MVP use but not durable like a queue.
- GitHub Actions scheduling needs a hosted backend URL to trigger.

## Future Improvements

- Durable job queue for hosted deployments.
- More robust robots.txt handling and crawl audit logs.
- Lead review/edit workflow before packaging.
- Package detail page with included leads.
- Optional local SQLite development mode.
- More export presets and price guidance.
- Better duplicate detection across related domains and brands.
