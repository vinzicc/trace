import { AlertTriangle, CheckCircle2, Clock3, Loader2 } from "lucide-react";
import type { Job } from "../../lib/types";
import { progressValue } from "../../lib/utils";
import { Badge } from "../ui/Badge";

const activeStatuses = new Set(["queued", "searching", "crawling", "extracting", "scoring"]);

export function JobProgress({ job }: { job: Job | null }) {
  if (!job) {
    return (
      <div className="rounded-lg border border-white/10 bg-zinc-900 p-4 sm:p-5">
        <div className="h-5 w-32 rounded bg-white/10" />
        <div className="mt-4 h-2 rounded bg-white/10" />
        <div className="mt-5 grid gap-3 sm:grid-cols-3">
          <div className="h-16 rounded-md bg-white/5" />
          <div className="h-16 rounded-md bg-white/5" />
          <div className="h-16 rounded-md bg-white/5" />
        </div>
      </div>
    );
  }
  const progress = progressValue(job.processed_urls, job.total_urls);
  const tone = job.status === "completed" ? "emerald" : job.status === "failed" ? "red" : "amber";
  const icon =
    job.status === "completed" ? <CheckCircle2 size={16} /> : job.status === "failed" ? <AlertTriangle size={16} /> : <Loader2 size={16} className="animate-spin" />;

  return (
    <div className="min-w-0 rounded-lg border border-white/10 bg-zinc-900 p-4 sm:p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex min-w-0 items-center gap-3">
          <span className="text-zinc-400">{icon}</span>
          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-zinc-100">{job.query}</p>
            <p className="text-xs text-zinc-500">
              {job.processed_urls} / {job.total_urls || 0} URLs processed
            </p>
          </div>
        </div>
        <Badge tone={tone}>{job.status}</Badge>
      </div>
      <div className="mt-5 h-2 overflow-hidden rounded bg-white/10">
        <div className="h-full bg-emerald-400 transition-all" style={{ width: `${activeStatuses.has(job.status) ? progress : job.status === "completed" ? 100 : progress}%` }} />
      </div>
      {job.error_message ? <p className="mt-3 text-sm text-amber-300">{job.error_message}</p> : null}
      <div className="mt-5 grid gap-3 sm:grid-cols-4">
        <Metric label="Qualified" value={job.qualified_count} tone="text-emerald-300" />
        <Metric label="Needs review" value={job.needs_review_count} tone="text-amber-300" />
        <Metric label="Rejected" value={job.rejected_count} tone="text-red-300" />
        <Metric label="Min score" value={job.min_score} tone="text-zinc-100" icon={<Clock3 size={15} />} />
      </div>
    </div>
  );
}

function Metric({ label, value, tone, icon }: { label: string; value: number; tone: string; icon?: React.ReactNode }) {
  return (
    <div className="rounded-md border border-white/10 bg-zinc-950 p-4">
      <div className="flex items-center gap-2 text-xs text-zinc-500">
        {icon}
        {label}
      </div>
      <div className={`mt-2 text-2xl font-semibold ${tone}`}>{value}</div>
    </div>
  );
}
