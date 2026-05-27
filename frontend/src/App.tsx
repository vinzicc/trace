import { useEffect, useMemo, useState } from "react";
import { Boxes, Database, Factory, History, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import { JobForm } from "./components/dashboard/JobForm";
import { JobProgress } from "./components/dashboard/JobProgress";
import { DataProducts, type PackageForm } from "./components/datasets/DataProducts";
import { LeadsTable } from "./components/leads/LeadsTable";
import { Badge } from "./components/ui/Badge";
import { ErrorBoundary } from "./components/ui/ErrorBoundary";
import { apiClient } from "./lib/api";
import type { DatasetPackage, Job, JobCreateInput, Lead, NichePack } from "./lib/types";
import { formatDate } from "./lib/utils";

const activeStatuses = new Set(["queued", "searching", "crawling", "extracting", "scoring"]);

const defaultJobInput: JobCreateInput = {
  query: '"klinik kecantikan" "Surabaya" "WhatsApp" "konsultasi" -lowongan -career -loker',
  niche_pack: "high_ticket_local",
  niche: "aesthetic clinic",
  city: "Surabaya",
  country: "Indonesia",
  max_results: 50,
  min_score: 70
};

const defaultPackageForm: PackageForm = {
  name: "100 AI-Qualified Aesthetic Clinic Leads - Indonesia",
  description: "A clean lead dataset for agencies selling websites, ads, SEO, or automation.",
  export_type: "starter_pack",
  min_score: 70,
  lead_limit: 100,
  subscription_cta_url: "",
  custom_request_url: ""
};

export default function App() {
  const [packs, setPacks] = useState<NichePack[]>([]);
  const [jobInput, setJobInput] = useState<JobCreateInput>(defaultJobInput);
  const [currentJob, setCurrentJob] = useState<Job | null>(null);
  const [recentJobs, setRecentJobs] = useState<Job[]>([]);
  const [leads, setLeads] = useState<Lead[]>([]);
  const [totalLeads, setTotalLeads] = useState(0);
  const [qualityFilter, setQualityFilter] = useState("qualified");
  const [exportPreset, setExportPreset] = useState("agency_sales");
  const [packages, setPackages] = useState<DatasetPackage[]>([]);
  const [packageForm, setPackageForm] = useState(defaultPackageForm);
  const [loadingJob, setLoadingJob] = useState(false);
  const [loadingLeads, setLoadingLeads] = useState(false);
  const [loadingPackages, setLoadingPackages] = useState(false);

  useEffect(() => {
    apiClient
      .getNichePacks()
      .then((data) => setPacks(data.packs))
      .catch((error) => toast.error(error.message));
    refreshPackages();
  }, []);

  useEffect(() => {
    if (!currentJob) return;
    if (!activeStatuses.has(currentJob.status)) return;
    const intervalMs = 3500;
    const timer = window.setInterval(() => {
      refreshJob(currentJob.id, false);
      refreshLeads(currentJob.id, false);
    }, intervalMs);
    return () => window.clearInterval(timer);
  }, [currentJob?.id, currentJob?.status, qualityFilter]);

  useEffect(() => {
    if (currentJob?.status === "completed") toast.success("Job completed");
    if (currentJob?.status === "failed") toast.error("Job failed");
  }, [currentJob?.status]);

  const exportUrl = useMemo(() => {
    if (!currentJob) return undefined;
    return apiClient.jobExportUrl(currentJob.id, "csv", exportPreset, currentJob.min_score);
  }, [currentJob, exportPreset]);

  async function startJob() {
    setLoadingJob(true);
    try {
      const created = await apiClient.createJob(jobInput);
      toast.success("Job started");
      await refreshJob(created.job_id, true);
      await refreshLeads(created.job_id, true);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Failed to start job");
    } finally {
      setLoadingJob(false);
    }
  }

  async function refreshJob(jobId: string, showErrors = true) {
    try {
      const job = await apiClient.getJob(jobId);
      setCurrentJob(job);
      setRecentJobs((jobs) => [job, ...jobs.filter((item) => item.id !== job.id)].slice(0, 5));
    } catch (error) {
      if (showErrors) toast.error(error instanceof Error ? error.message : "Failed to refresh job");
    }
  }

  async function refreshLeads(jobId = currentJob?.id, showErrors = true) {
    if (!jobId) return;
    setLoadingLeads(true);
    try {
      const data = await apiClient.getJobLeads(jobId, { quality_status: qualityFilter, limit: 100 });
      setLeads(data.leads);
      setTotalLeads(data.total);
    } catch (error) {
      if (showErrors) toast.error(error instanceof Error ? error.message : "Failed to load leads");
    } finally {
      setLoadingLeads(false);
    }
  }

  async function createPackage() {
    if (!currentJob) return;
    setLoadingPackages(true);
    try {
      const result = await apiClient.createDatasetPackage({
        ...packageForm,
        job_id: currentJob.id,
        subscription_cta_url: packageForm.subscription_cta_url || undefined,
        custom_request_url: packageForm.custom_request_url || undefined
      });
      toast.success(`Dataset package created with ${result.lead_count} leads`);
      await refreshPackages();
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Failed to create package");
    } finally {
      setLoadingPackages(false);
    }
  }

  async function refreshPackages() {
    setLoadingPackages(true);
    try {
      const data = await apiClient.listPackages();
      setPackages(data.packages);
    } catch {
      setPackages([]);
    } finally {
      setLoadingPackages(false);
    }
  }

  return (
    <ErrorBoundary>
      <main className="min-h-screen bg-[#09090b] text-zinc-50">
        <div className="mx-auto flex w-full max-w-[1380px] flex-col gap-5 px-3 py-4 sm:gap-6 sm:px-6 sm:py-6 lg:px-8">
          <header className="flex flex-col gap-4 border-b border-white/10 pb-5 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md border border-white/10 bg-zinc-900">
                <Factory size={20} className="text-violet-300" />
              </div>
              <div>
                <h1 className="text-xl font-semibold tracking-normal text-zinc-50 sm:text-2xl">Trace</h1>
                <p className="text-sm text-zinc-400">AI-powered B2B lead factory</p>
              </div>
            </div>
            <div className="flex flex-wrap gap-2 sm:justify-end">
              <Badge tone="emerald">Public business data</Badge>
              <Badge tone="violet">Gemini or Groq</Badge>
              <Badge tone="zinc">Supabase Free Tier</Badge>
            </div>
          </header>

          <section className="grid min-w-0 gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">
            <JobForm packs={packs} value={jobInput} loading={loadingJob} onChange={setJobInput} onSubmit={startJob} />
            <RecentJobs jobs={recentJobs} onSelect={(job) => refreshJob(job.id, true)} />
          </section>

          <section className="grid min-w-0 gap-5 lg:grid-cols-[minmax(0,1fr)_300px]">
            <JobProgress job={currentJob} />
            <CompliancePanel />
          </section>

          <LeadsTable
            leads={leads}
            total={totalLeads}
            loading={loadingLeads}
            quality={qualityFilter}
            preset={exportPreset}
            onQualityChange={(value) => {
              setQualityFilter(value);
              if (currentJob) window.setTimeout(() => refreshLeads(currentJob.id), 0);
            }}
            onPresetChange={setExportPreset}
            onRefresh={() => refreshLeads()}
            exportUrl={exportUrl}
          />

          <DataProducts
            job={currentJob}
            form={packageForm}
            packages={packages}
            loading={loadingPackages}
            onFormChange={setPackageForm}
            onCreate={createPackage}
            onRefresh={refreshPackages}
          />
        </div>
      </main>
    </ErrorBoundary>
  );
}

function RecentJobs({ jobs, onSelect }: { jobs: Job[]; onSelect: (job: Job) => void }) {
  return (
    <div className="min-w-0 rounded-lg border border-white/10 bg-zinc-900 p-4 sm:p-5">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-zinc-100">Recent jobs</h2>
        <History size={16} className="text-zinc-500" />
      </div>
      <div className="space-y-2">
        {jobs.map((job) => (
          <button key={job.id} onClick={() => onSelect(job)} className="w-full min-w-0 rounded-md border border-white/10 bg-zinc-950 p-3 text-left transition hover:bg-white/5">
            <div className="flex items-center justify-between gap-3">
              <span className="truncate text-sm text-zinc-200">{job.query}</span>
              <Badge tone={job.status === "completed" ? "emerald" : job.status === "failed" ? "red" : "amber"}>{job.status}</Badge>
            </div>
            <div className="mt-2 text-xs text-zinc-500">{formatDate(job.created_at)}</div>
          </button>
        ))}
        {jobs.length === 0 ? <div className="rounded-md border border-white/10 bg-zinc-950 p-4 text-sm text-zinc-500">No jobs started in this session.</div> : null}
      </div>
    </div>
  );
}

function CompliancePanel() {
  return (
    <div className="rounded-lg border border-white/10 bg-zinc-900 p-4 sm:p-5">
      <div className="flex items-center gap-2 text-sm font-semibold text-zinc-100">
        <ShieldCheck size={17} className="text-emerald-300" />
        Collection rules
      </div>
      <div className="mt-4 space-y-3 text-sm text-zinc-400">
        <div className="flex gap-2">
          <Database size={15} className="mt-0.5 shrink-0 text-zinc-600" />
          <span>Only public business websites and public contact details.</span>
        </div>
        <div className="flex gap-2">
          <Boxes size={15} className="mt-0.5 shrink-0 text-zinc-600" />
          <span>Exports include score, reason, issue, pitch angle, and metadata.</span>
        </div>
      </div>
    </div>
  );
}
